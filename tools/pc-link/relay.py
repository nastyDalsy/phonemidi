#!/usr/bin/env python3
"""PhoneMIDI · enlace móvil ↔ PC.

Un único servidor (solo librería estándar de Python) que:
  · sirve el visor 3D para el PC            →  http://localhost:8080/
  · sirve la web de Manos al móvil (HTTPS)  →  https://<IP del PC>:8443/manos
  · retransmite los sensores del móvil (WebSocket /ws?role=phone) a los visores (/ws?role=viewer)

HTTPS hace falta porque Chrome solo da el giroscopio y la cámara en páginas seguras.
El certificado es autofirmado: en el móvil, "Avanzado → continuar".
"""
import asyncio, base64, hashlib, json, mimetypes, os, socket, ssl, struct, subprocess, sys
from urllib.parse import urlsplit, parse_qs

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
HERE = os.path.dirname(os.path.abspath(__file__))
HTTP_PORT, HTTPS_PORT = int(os.environ.get('PM_HTTP', 8080)), int(os.environ.get('PM_HTTPS', 8443))
GUID = b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
ROUTES = {'/': 'viewer.html', '/viewer': 'viewer.html', '/manos': 'manos.html'}
HTTPS_STATE = {'on': True}
viewers = set()
phones = set()
stats = {'phones': 0}


def lan_ips():
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('10.255.255.255', 1)); ips.add(s.getsockname()[0]); s.close()
    except OSError:
        pass
    return sorted(i for i in ips if not i.startswith('127.'))


def best_ips():
    """LAN addresses, the most likely Wi-Fi/Ethernet one first (virtual adapters last)."""
    def score(ip):
        if ip.startswith('192.168.56.') or ip.startswith('172.') or ip.startswith('169.254.'):
            return 2
        return 0 if ip.startswith(('192.168.', '10.')) else 1
    return sorted(lan_ips(), key=score)


def ensure_cert():
    cert, key = os.path.join(HERE, 'cert.pem'), os.path.join(HERE, 'key.pem')
    if os.path.exists(cert) and os.path.exists(key):
        return cert, key
    ips = lan_ips()
    san = ','.join(['DNS:localhost', 'IP:127.0.0.1'] + ['IP:' + i for i in ips])
    cmd = ['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', key, '-out', cert, '-days', '825',
           '-subj', '/CN=phonemidi', '-addext', 'subjectAltName=' + san]
    if not os.environ.get('PM_NO_OPENSSL'):
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return cert, key
        except Exception:
            pass   # no openssl (usual on Windows): use the built-in generator
    try:
        sys.path.insert(0, HERE)
        import selfcert
        print('  Creando el certificado (unos segundos)...')
        selfcert.make_self_signed(cert, key, ['127.0.0.1'] + ips, ['localhost'])
        return cert, key
    except Exception as e:
        print('No pude crear el certificado:', e)
        return None, None


def ws_frame(payload: bytes, opcode=0x1):
    n = len(payload)
    head = bytes([0x80 | opcode])
    if n < 126:
        head += bytes([n])
    elif n < 65536:
        head += bytes([126]) + struct.pack('>H', n)
    else:
        head += bytes([127]) + struct.pack('>Q', n)
    return head + payload


async def read_frame(reader):
    h = await reader.readexactly(2)
    opcode, masked, n = h[0] & 0x0F, h[1] & 0x80, h[1] & 0x7F
    if n == 126:
        n = struct.unpack('>H', await reader.readexactly(2))[0]
    elif n == 127:
        n = struct.unpack('>Q', await reader.readexactly(8))[0]
    if n > 1 << 20:
        raise ConnectionError('frame too large')
    mask = await reader.readexactly(4) if masked else b''
    data = await reader.readexactly(n)
    if masked:
        data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
    return opcode, data


async def ws_session(reader, writer, headers, query):
    key = headers.get('sec-websocket-key', '')
    accept = base64.b64encode(hashlib.sha1(key.encode() + GUID).digest()).decode()
    writer.write(('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                  f'Sec-WebSocket-Accept: {accept}\r\n\r\n').encode())
    await writer.drain()
    role = (query.get('role') or ['phone'])[0]
    peer = writer.get_extra_info('peername')
    if role == 'viewer':
        viewers.add(writer)
        print('visor conectado', peer)
    else:
        stats['phones'] += 1
        phones.add(writer)
        print('móvil conectado', peer)
        notice = ws_frame(b'{"k":"phone","on":true}')
        for v in list(viewers):
            v.write(notice)
    try:
        while True:
            opcode, data = await read_frame(reader)
            if opcode == 0x8:
                break
            if opcode == 0x9:
                writer.write(ws_frame(data, 0xA)); continue
            if opcode in (0x1, 0x2):
                frame = ws_frame(data, opcode)
                targets = phones if role == 'viewer' else viewers
                for v in list(targets):
                    try:
                        v.write(frame)
                    except Exception:
                        targets.discard(v)
    except (asyncio.IncompleteReadError, ConnectionError, OSError):
        pass
    finally:
        viewers.discard(writer)
        phones.discard(writer)
        if role != 'viewer':
            stats['phones'] -= 1
            print('móvil desconectado', peer)
            gone = ws_frame(b'{"k":"phone","on":false}')
            for v in list(viewers):
                try:
                    v.write(gone)
                except Exception:
                    pass


async def handle(reader, writer):
    try:
        raw = await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'), 10)
        lines = raw.decode('latin-1').split('\r\n')
        method, target, _ = lines[0].split(' ', 2)
        headers = {k.strip().lower(): v.strip() for k, v in (l.split(':', 1) for l in lines[1:] if ':' in l)}
        url = urlsplit(target)
        if url.path == '/ws' and headers.get('upgrade', '').lower() == 'websocket':
            await ws_session(reader, writer, headers, parse_qs(url.query))
            return
        if url.path == '/info':
            body = json.dumps({'ips': best_ips(), 'http': HTTP_PORT, 'https': HTTPS_PORT if HTTPS_STATE['on'] else None, 'phones': stats['phones']}).encode()
            head = ('HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n'
                    'Cache-Control: no-store\r\nConnection: close\r\n\r\n' % len(body))
            writer.write(head.encode() + body)
            await writer.drain()
            return
        name = ROUTES.get(url.path)
        path = os.path.join(HERE, name) if name else None
        if method not in ('GET', 'HEAD') or not path or not os.path.exists(path):
            body = b'No encontrado'
            writer.write(b'HTTP/1.1 404 Not Found\r\nContent-Length: %d\r\nConnection: close\r\n\r\n' % len(body) + body)
        else:
            body = open(path, 'rb').read()
            ctype = mimetypes.guess_type(path)[0] or 'text/html'
            writer.write(('HTTP/1.1 200 OK\r\nContent-Type: %s; charset=utf-8\r\nContent-Length: %d\r\n'
                          'Cache-Control: no-store\r\nConnection: close\r\n\r\n' % (ctype, len(body))).encode() + (b'' if method == 'HEAD' else body))
        await writer.drain()
    except Exception:
        pass
    finally:
        if writer not in viewers:
            try:
                writer.close()
            except Exception:
                pass


async def main():
    cert, key = ensure_cert()
    try:
        servers = [await asyncio.start_server(handle, '0.0.0.0', HTTP_PORT)]
    except OSError as e:
        print()
        print('  ERROR: el puerto %d ya está en uso. Seguramente ya hay otra ventana de PhoneMIDI abierta:' % HTTP_PORT)
        print('  ciérrala (o reinicia el PC) y vuelve a abrir este archivo.')
        print('  Detalle: %s' % e)
        print()
        return
    if cert:
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(cert, key)
            servers.append(await asyncio.start_server(handle, '0.0.0.0', HTTPS_PORT, ssl=ctx))
        except Exception as e:
            print('ERROR: no pude abrir el puerto HTTPS %d: %s' % (HTTPS_PORT, e))
            HTTPS_STATE['on'] = False
    else:
        HTTPS_STATE['on'] = False
    ips = best_ips()
    print('\n  PhoneMIDI · enlace móvil ↔ PC\n')
    print(f'  1) En el PC abre el visor:   http://localhost:{HTTP_PORT}/')
    for ip in ips:
        print(f'  2) En el móvil (misma Wi-Fi): https://{ip}:{HTTPS_PORT}/manos   (acepta el aviso del certificado)')
    print(f'  3) En Manos → pestaña Sensores → "Conectar" (en la app escribe: {ips[0] if ips else "IP-del-PC"}:{HTTP_PORT})\n')
    print('  Ctrl+C para parar.\n')
    await asyncio.gather(*(s.serve_forever() for s in servers))


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
