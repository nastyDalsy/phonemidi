"""Builds the PC link folder (relay + 3D viewer + the hand page) into tools/pc-link/dist.

    python tools/pc-link/build_link.py

Then on the PC: run dist/PhoneMIDI-iniciar.bat, open http://localhost:8080/ (viewer) and, on the phone,
https://<PC IP>:8443/manos or the app's "Enlace con el PC" button.
"""
import os, shutil

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, '..', '..'))
dist = os.path.join(here, 'dist')
os.makedirs(dist, exist_ok=True)

phone3d = open(os.path.join(root, 'tools', 'web-build', 'phone3d.js'), encoding='utf-8').read()
tpl = open(os.path.join(here, 'viewer.tpl.html'), encoding='utf-8').read()
qrlib = open(os.path.join(here, 'qrcode.min.js'), encoding='utf-8').read()
open(os.path.join(dist, 'viewer.html'), 'w', encoding='utf-8').write(tpl.replace('__QRLIB__', qrlib).replace('__PHONE3D__', phone3d))
shutil.copy(os.path.join(here, 'relay.py'), dist)
shutil.copy(os.path.join(here, 'selfcert.py'), dist)
shutil.copy(os.path.join(root, 'web', 'manos.html'), dist)
shutil.copy(os.path.join(here, 'PhoneMIDI-iniciar.bat'), dist)
print('listo:', dist)
