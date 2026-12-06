# PhoneMIDI — notes for Claude

## The user's setup (remember this)
- Synth: **M-VAVE FM-1 running the Skiff firmware** (custom, github.com/illuminus5/skiff), a
  six-track groovebox. Earlier it ran the official V15 firmware.
- Skiff MIDI: track *n* listens on channel *n* (T1–T6 = ch 1–6, FM-1 menu MIDI IN = CH1-6).
  CC map: 1 mod wheel, 5 glide, 7 track level, 10 pan, 11 expression, 71 resonance, 72 release,
  73 attack, 74 brightness/cutoff, 75 decay, 91 reverb, 93 chorus, 94 delay. Pitch bend ±2 st.
  Program Change = engine preset. Drum engine DRUM: GM keys, 8 lanes (kick 36, rim 37, snare 38,
  clap 39, closed hat 42, tom 45, open hat 46, bell 56). Clock in via USB or TRS (menu MIDI CLOCK).
  USB MIDI port is named "Felucca". Skiff does not document Bluetooth MIDI: prefer USB-C cable.
- Default part layout used by the app for Skiff: T1 strings/melody, T2 pad/chords, T3 bass,
  T4 arpeggio, T6 drums.
- Also uses Ableton (phone as BLE MIDI device, or the web page through IAC/loopMIDI).
- Talks in Spanish (sometimes Catalan): answer and write the UI in Spanish.

## Git: where the current code is (read this first)
- Repository: `nastyDalsy/phonemidi` (https://github.com/nastyDalsy/phonemidi).
- **The up-to-date app is on branch `claude/pensive-goldberg-q6rd9q`**, not on `main`.
  `main` still has only the original upload (8 Nov 2026, commit ca27f5a) and is far behind.
  The old branch `claude/intelligent-planck-s5xi9v` is already included in it.
- Before changing anything in a new conversation:
  `git fetch origin claude/pensive-goldberg-q6rd9q` and start from it
  (`git checkout -B <your-branch> origin/claude/pensive-goldberg-q6rd9q`), or merge it into your
  branch. Starting from `main` gives the old app and loses all later work.
- The `latest` release (APK + manos.html) is rebuilt from whichever branch was pushed last, so a
  push from a branch based on `main` would replace the release with the old app.

## How to build and ship
- No Android SDK in the cloud container: the APK is built by GitHub Actions
  (`.github/workflows/build.yml`) on every push and published to the `latest` release
  (`PhoneMIDI.apk` and `manos.html`). Check the run and the release body for the commit.
- The hand page `web/manos.html` is also bundled into the APK (`ManosActivity`, WebView) with
  MediaPipe from the npm tarball and the hand model, both fetched at build time.
- To test `web/manos.html` here: jsdelivr is blocked, so serve the npm package
  (`npm pack @mediapipe/tasks-vision@0.10.14`) and the model locally and open
  `manos.html?mp=<local package>&model=<local model>` in Playwright with fake camera flags.


## Web page pipeline (read before editing web/manos.html)
- `web/manos.html` is **generated**. Do not edit it by hand: edit `tools/web-build/manos_base.html`
  (the original hand page) or the patch files `tools/web-build/patch_*.py` / `new.css`, then run
  `python tools/web-build/build.py` (writes `web/manos.html`). Each patch is a list of exact-string
  replacements (`sub1(old, new, s)`) that fail loudly when the base changes.
- Layers: `new.css` (mobile-first layout: full-screen camera + bottom sheet), `patch_fm.py` (FM-1 keyboard
  mode), `patch_motion.py` (Sensores tab: 3D phone, telemetry, sensors → MIDI, PC link), `patch_arp.py`
  (advanced arpeggiator, "Teléfono" mode without camera, +32 scales), `patch_bridge.py` (phone → PC → synth
  MIDI bridge). `?tab=motion` opens the Sensores tab (used by the app's "Enlace con el PC" button).
- PC side: `tools/pc-link/relay.py` (stdlib HTTP/HTTPS + WebSocket relay) and `viewer.tpl.html`;
  `python tools/pc-link/build_link.py` makes a ready-to-copy folder in `tools/pc-link/dist`.
- The app's WebView allows mixed content and cleartext (`usesCleartextTraffic`) so the page can open
  `ws://<PC>:8080/ws` from its https origin. `MidiHub.onIn` forwards the keyboard's notes to the page
  (`window.pmMidiIn`).

## Native screen (MainActivity)
- Four tabs, same vocabulary everywhere: **Tocar** (scenes, melody, camera), **Gestos** (gestures → sound,
  advanced mapping editor), **Conexión** (synth / computer / PC viewer), **Más** (background, notes,
  camera, audio). A connection pill is always visible in the top bar. No option was removed: see
  `docs/inventario-opciones.html`.
- Mappings gained `invert` and `curve` (0 linear, 1 exponential, 2 logarithmic).
- Local build without Android Studio: JDK 17 + SDK (platform 35, build-tools 34.0.0) and
  `./gradlew assembleDebug` (needs `local.properties` with `sdk.dir`; it is git-ignored).

- `patch_pcphone.py`: on a computer the page also connects "my phone" over BLE (phone = BLE MIDI peripheral):
  phone notes -> synth output, synth keyboard -> phone, and CC 20-23 on channel 16 = tilt/movement telemetry
  for the 3D phone (sent by `Core.sendTelemetry`). `patch_cam.py`: "Efectos" tab = camera/hand/phone sources
  -> MIDI rows, destination Sintetizador or Visuales (own port: loopMIDI/IAC; Trail Editor and Esfir read it with
  their MIDI learn). "Todas las salidas" excludes the visual port. The share button of the app sends this same page
  (`PcPageProvider` serves assets/manos.html) for use on a PC.
- `patch_perf.py`: camera quality presets (default 640x480@30, capped 960px canvas, `alpha:false` context,
  adaptive frame skipping), recognition presets via `det.setOptions`, "Botones aéreos" size/visibility/outline
  (mutates `OMNI_BOX`/`PLATE`, auto-scales with the stage width), on-screen hints (low light, no hand, hand far)
  and fullscreen (`body.fs`; in the app `ManosActivity.applyFullscreen` hides the bars and forces landscape,
  `Bridge.setFullscreen`, back button leaves it). Native camera now picks the size closest to 640x480 with
  continuous AF/AE at 30 fps and detector confidences 0.4.
- `patch_hands.py`: `S.hand` = right/left/both (both = two independent voices in Mano Pro: `proSecond`), `handFx`,
  `omniSwap` (left-handed Omnichord, mirrors the boxes in `applyAB`), per-side sources (`hL*`/`hR*`) in the
  Efectos mapper, rows with curve/steps/smoothing and destination "a un parámetro de la app" (`INT_T`, `AX.ext`, bpm),
  a livelier arpeggiator (euclidean rhythm, pattern evolution, ratchet, octave jumps, ghost notes, velocity
  shapes, gate wobble) and settings export/import/reset (`#cfgBox`).
- `patch_phys.py`: mode **phys** (balls with gravity from the phone's tilt: own sensors in the app, `TEL` Bluetooth
  telemetry on a PC; walls/ball-ball/pads/orbit rings/rain keyboard trigger scale notes; sources `pbx/pby/pbspd/pbhit`
  for the Efectos mapper; `draw()` and `nocamLoop()` return early while it is active) and **phone location**
  (`PD` = MediaPipe ObjectDetector "cell phone", model fetched from storage.googleapis.com on a PC; draws a box and
  the 3D phone with its tilt over the camera image; sources `plx/ply/pls`). `window.__mp`/`__mpFiles` are set in
  `initDetector`.
- `patch_ewi.py`: "Entrada MIDI · modo EWI" card in the Conexión tab of the web page: choose the MIDI input (auto = the EWI if
  seen), and in EWI mode translate it like `EwiBridge.java` (breath CC2/aftertouch → CC11/74/7/1, channel, transpose, velocity
  mode, bend). Settings are `S.ewi*`. Inside the app the card only points to the native Conexión tab.
