"""Self-signed certificate in pure Python (no openssl, no packages).

Used by relay.py when `openssl` is not installed (typical on Windows). The certificate is only for the
local network: the phone shows a warning once ("Advanced -> continue") and then trusts it.
"""
import base64, datetime, ipaddress, secrets, hashlib


# ---------------------------------------------------------------- RSA
def _is_prime(n, k=40):
    if n < 4:
        return n in (2, 3)
    if n % 2 == 0:
        return False
    for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _prime(bits):
    while True:
        c = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if _is_prime(c):
            return c


def _rsa(bits=2048):
    e = 65537
    while True:
        p, q = _prime(bits // 2), _prime(bits // 2)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if phi % e == 0:
            continue
        n = p * q
        if n.bit_length() != bits:
            continue
        d = pow(e, -1, phi)
        return n, e, d, p, q


# ---------------------------------------------------------------- DER
def _len(n):
    if n < 128:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, 'big')
    return bytes([0x80 | len(b)]) + b


def _tlv(tag, body):
    return bytes([tag]) + _len(len(body)) + body


def _int(n):
    b = n.to_bytes(max(1, (n.bit_length() + 8) // 8), 'big')
    return _tlv(0x02, b)


def _seq(*parts):
    return _tlv(0x30, b''.join(parts))


def _oid(dotted):
    a = [int(x) for x in dotted.split('.')]
    out = bytes([40 * a[0] + a[1]])
    for v in a[2:]:
        chunk = [v & 0x7F]
        v >>= 7
        while v:
            chunk.append(0x80 | (v & 0x7F))
            v >>= 7
        out += bytes(reversed(chunk))
    return _tlv(0x06, out)


def _utc(dt):
    return _tlv(0x17, dt.strftime('%y%m%d%H%M%SZ').encode())


def _pem(label, der):
    b = base64.b64encode(der).decode()
    return '-----BEGIN %s-----\n%s\n-----END %s-----\n' % (label, '\n'.join(b[i:i + 64] for i in range(0, len(b), 64)), label)


SHA256_RSA = _seq(_oid('1.2.840.113549.1.1.11'), _tlv(0x05, b''))
RSA_ENC = _seq(_oid('1.2.840.113549.1.1.1'), _tlv(0x05, b''))
DIGEST_PREFIX = bytes.fromhex('3031300d060960864801650304020105000420')


def make_self_signed(cert_path, key_path, ips=(), names=('localhost',), days=825):
    n, e, d, p, q = _rsa(2048)
    key_der = _seq(_int(0), _int(n), _int(e), _int(d), _int(p), _int(q),
                   _int(d % (p - 1)), _int(d % (q - 1)), _int(pow(q, -1, p)))
    name = _seq(_tlv(0x31, _seq(_oid('2.5.4.3'), _tlv(0x0C, b'PhoneMIDI'))))
    now = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)
    validity = _seq(_utc(now), _utc(now + datetime.timedelta(days=days)))
    spki = _seq(RSA_ENC, _tlv(0x03, b'\x00' + _seq(_int(n), _int(e))))
    san = b''.join(_tlv(0x82, nm.encode()) for nm in names)
    for ip in ips:
        san += _tlv(0x87, ipaddress.ip_address(ip).packed)
    ext = lambda oid, body, crit=False: _seq(_oid(oid), *( [_tlv(0x01, b'\xff')] if crit else [] ), _tlv(0x04, body))
    exts = _tlv(0xA3, _seq(
        ext('2.5.29.17', _seq(san)),                                  # subjectAltName
        ext('2.5.29.19', _seq(), True),                               # basicConstraints: not a CA
        ext('2.5.29.15', _tlv(0x03, b'\x05\xa0'), True),              # keyUsage: digitalSignature + keyEncipherment
        ext('2.5.29.37', _seq(_oid('1.3.6.1.5.5.7.3.1')))))           # extendedKeyUsage: serverAuth
    serial = secrets.randbits(63) | (1 << 62)
    tbs = _seq(_tlv(0xA0, _int(2)), _int(serial), SHA256_RSA, name, validity, name, spki, exts)
    digest = DIGEST_PREFIX + hashlib.sha256(tbs).digest()
    k = (n.bit_length() + 7) // 8
    em = b'\x00\x01' + b'\xff' * (k - len(digest) - 3) + b'\x00' + digest
    sig = pow(int.from_bytes(em, 'big'), d, n).to_bytes(k, 'big')
    cert_der = _seq(tbs, SHA256_RSA, _tlv(0x03, b'\x00' + sig))
    open(cert_path, 'w').write(_pem('CERTIFICATE', cert_der))
    open(key_path, 'w').write(_pem('RSA PRIVATE KEY', key_der))
