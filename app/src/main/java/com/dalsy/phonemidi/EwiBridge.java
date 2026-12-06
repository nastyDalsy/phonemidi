package com.dalsy.phonemidi;

import android.content.Context;
import android.content.SharedPreferences;
import android.media.midi.MidiDevice;
import android.media.midi.MidiDeviceInfo;
import android.media.midi.MidiManager;
import android.media.midi.MidiOutputPort;
import android.media.midi.MidiReceiver;
import android.os.Bundle;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.os.Process;
import android.os.SystemClock;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;

/**
 * Wind controller input (Akai EWI USB or any USB MIDI controller) → translated MIDI out.
 *
 * The EWI plugs into the phone with a USB-C OTG cable (the phone is the USB host), and the
 * translated messages go out through {@link MidiHub} to the FM-1 (Skiff over Bluetooth) and
 * to anything else connected.
 *
 * Translation:
 *  - notes: moved to the chosen channel (Skiff track), transposed, velocity as chosen
 *  - breath (CC2, or channel aftertouch): rescaled with a gain and sent as the chosen CC
 *    (CC11 expression by default, which Skiff understands), optionally also to CC74
 *  - pitch bend and other CCs: passed through on the chosen channel
 * Breath is coalesced (at most one message every few ms) so Bluetooth is not flooded.
 */
public class EwiBridge {

    public static final String[] DEST_NAMES = {
            "CC11 Expresión (volumen que respira) — recomendado",
            "CC74 Brillo / filtro",
            "CC7 Volumen de la pista",
            "CC1 Rueda de modulación",
            "CC2 tal cual (para MIDI LEARN)",
            "Nada (ignorar el soplido)"};
    public static final int[] DEST_CC = {11, 74, 7, 1, 2, -1};

    public static final String[] VEL_NAMES = {
            "La del EWI", "Según la fuerza del soplido", "Fija (100)"};

    // ---- settings (saved)
    public int channel = 0;          // 0 = MIDI channel 1 = Skiff track 1
    public int transpose = 0;        // semitones
    public int dest = 0;             // index in DEST_CC
    public boolean alsoBright = false;
    public int gain = 100;           // % breath gain
    public int floor = 0;            // minimum breath value sent while playing
    public int velMode = 0;
    public boolean passBend = true;
    public boolean autoConnect = true;

    // ---- live state (read by the screen)
    public volatile String deviceName = null;
    public volatile int breathIn = 0, breathOut = 0;
    public volatile int lastNote = -1;
    public volatile long lastMsgAt = 0;

    private final Context ctx;
    private final MidiHub hub;
    private final Runnable onChanged;
    private final MidiManager mm;
    private final Handler main = new Handler(Looper.getMainLooper());
    private final HandlerThread thread;
    private final Handler h;

    private MidiDevice dev;
    private MidiOutputPort port;
    private int devId = -1;
    private boolean opening = false;

    /** incoming note → note actually sent (so transpose changes never leave notes hanging) */
    private final HashMap<Integer, Integer> held = new HashMap<>();
    private int heldChannel = 0;

    // running-status parser
    private int status = 0, need = 0, have = 0;
    private final int[] data = new int[2];
    private boolean inSysex = false;

    // breath coalescing
    private int pendingBreath = -1;
    private int sentBreath = -1;
    private long lastBreathAt = 0;
    private static final long BREATH_MS = 6;

    public EwiBridge(Context c, MidiHub hub, Runnable onChanged) {
        ctx = c;
        this.hub = hub;
        this.onChanged = onChanged;
        mm = (MidiManager) c.getSystemService(Context.MIDI_SERVICE);
        thread = new HandlerThread("ewi", Process.THREAD_PRIORITY_URGENT_AUDIO);
        thread.start();
        h = new Handler(thread.getLooper());
        if (mm != null) {
            mm.registerDeviceCallback(new MidiManager.DeviceCallback() {
                @Override
                public void onDeviceAdded(MidiDeviceInfo info) {
                    if (autoConnect && dev == null && !opening && looksLikeEwi(info)) open(info);
                }

                @Override
                public void onDeviceRemoved(MidiDeviceInfo info) {
                    if (info.getId() == devId) {
                        close();
                        toast("EWI desconectado");
                    }
                }
            }, main);
        }
    }

    // ------------------------------------------------------------ settings

    public void load(SharedPreferences p) {
        channel = p.getInt("ewi_ch", 0);
        transpose = p.getInt("ewi_tr", 0);
        dest = Math.max(0, Math.min(DEST_CC.length - 1, p.getInt("ewi_dest", 0)));
        alsoBright = p.getBoolean("ewi_bright", false);
        gain = p.getInt("ewi_gain", 100);
        floor = p.getInt("ewi_floor", 0);
        velMode = p.getInt("ewi_vel", 0);
        passBend = p.getBoolean("ewi_bend", true);
        autoConnect = p.getBoolean("ewi_auto", true);
    }

    public void save(SharedPreferences p) {
        p.edit().putInt("ewi_ch", channel).putInt("ewi_tr", transpose).putInt("ewi_dest", dest)
                .putBoolean("ewi_bright", alsoBright).putInt("ewi_gain", gain).putInt("ewi_floor", floor)
                .putInt("ewi_vel", velMode).putBoolean("ewi_bend", passBend)
                .putBoolean("ewi_auto", autoConnect).apply();
    }

    // ------------------------------------------------------------ devices

    public boolean isConnected() {
        return dev != null;
    }

    public int deviceId() {
        return devId;
    }

    /** True if the device is (probably) an Akai EWI. */
    public static boolean looksLikeEwi(MidiDeviceInfo i) {
        Bundle b = i.getProperties();
        String s = (b.getString(MidiDeviceInfo.PROPERTY_NAME, "") + " "
                + b.getString(MidiDeviceInfo.PROPERTY_PRODUCT, "") + " "
                + b.getString(MidiDeviceInfo.PROPERTY_MANUFACTURER, "")).toUpperCase(Locale.ROOT);
        return s.contains("EWI") || s.contains("AKAI");
    }

    /** Devices that send MIDI (have an output port). EWI-looking ones first. */
    public List<MidiDeviceInfo> listSources() {
        ArrayList<MidiDeviceInfo> ewi = new ArrayList<>(), other = new ArrayList<>();
        if (mm == null) return ewi;
        for (MidiDeviceInfo i : mm.getDevices()) {
            if (i.getOutputPortCount() == 0) continue;
            if (i.getType() == MidiDeviceInfo.TYPE_BLUETOOTH) continue; // the FM-1 & co.
            if (looksLikeEwi(i)) ewi.add(i); else other.add(i);
        }
        ewi.addAll(other);
        return ewi;
    }

    /** Look for an already plugged-in EWI (called when the app starts). */
    public void autoFind() {
        if (!autoConnect || dev != null || opening || mm == null) return;
        for (MidiDeviceInfo i : mm.getDevices()) {
            if (i.getOutputPortCount() > 0 && looksLikeEwi(i)) {
                open(i);
                return;
            }
        }
    }

    public void open(final MidiDeviceInfo info) {
        if (mm == null) return;
        if (dev != null) close();
        opening = true;
        final String label = MidiHub.nameOf(info);
        mm.openDevice(info, d -> {
            opening = false;
            if (d == null) {
                toast("No se pudo abrir " + label);
                return;
            }
            MidiOutputPort p = d.openOutputPort(0);
            if (p == null) {
                try { d.close(); } catch (Exception ignored) { }
                toast(label + " no envía MIDI (¿lo usa otra app?)");
                return;
            }
            dev = d;
            port = p;
            devId = info.getId();
            deviceName = label;
            h.post(this::resetParser);
            p.connect(receiver);
            toast("EWI conectado: " + label);
            changed();
        }, main);
    }

    public void close() {
        final MidiOutputPort p = port;
        final MidiDevice d = dev;
        port = null;
        dev = null;
        devId = -1;
        deviceName = null;
        if (p != null) {
            try { p.disconnect(receiver); } catch (Exception ignored) { }
            try { p.close(); } catch (Exception ignored) { }
        }
        if (d != null) {
            try { d.close(); } catch (Exception ignored) { }
        }
        h.post(() -> {
            releaseNotes();
            // Leave the synth audible for the other modes.
            int cc = DEST_CC[dest];
            if (cc == 11 || cc == 7) sendCc(cc, 127);
            breathIn = breathOut = 0;
            sentBreath = -1;
            pendingBreath = -1;
        });
        changed();
    }

    /** Note-offs for everything the EWI is holding (panic, channel change, unplug). */
    public void releaseNotes() {
        h.post(() -> {
            for (int out : held.values()) send(0x80 | heldChannel, out, 0);
            held.clear();
        });
    }

    // ------------------------------------------------------------ MIDI in

    private final MidiReceiver receiver = new MidiReceiver() {
        @Override
        public void onSend(byte[] msg, int offset, int count, long timestamp) {
            final byte[] copy = new byte[count];
            System.arraycopy(msg, offset, copy, 0, count);
            h.post(() -> parse(copy));
        }
    };

    private void resetParser() {
        status = 0;
        need = 0;
        have = 0;
        inSysex = false;
    }

    private static int dataLen(int st) {
        switch (st & 0xF0) {
            case 0xC0:
            case 0xD0:
                return 1;
            default:
                return 2;
        }
    }

    private void parse(byte[] b) {
        for (byte x : b) {
            int v = x & 0xFF;
            if (v >= 0xF8) continue;               // realtime (clock, active sensing): ignore
            if (v == 0xF0) { inSysex = true; continue; }
            if (v == 0xF7) { inSysex = false; continue; }
            if (inSysex) continue;
            if (v >= 0xF1) { status = 0; continue; } // other system common: not needed
            if (v >= 0x80) {
                status = v;
                need = dataLen(v);
                have = 0;
                continue;
            }
            if (status == 0) continue;
            data[have++] = v;
            if (have == need) {
                handle(status, data[0], need == 2 ? data[1] : 0);
                have = 0; // running status
            }
        }
    }

    private void handle(int st, int d1, int d2) {
        lastMsgAt = SystemClock.uptimeMillis();
        switch (st & 0xF0) {
            case 0x90:
                if (d2 > 0) { noteOn(d1, d2); break; }
                // fall through: note-on with velocity 0 is a note-off
            case 0x80:
                noteOff(d1);
                break;
            case 0xB0:
                if (d1 == 2) breath(d2);
                else sendCc(d1, d2);
                break;
            case 0xD0:
                breath(d1);                          // EWI set to send breath as aftertouch
                break;
            case 0xE0:
                if (passBend) send(0xE0 | channel, d1, d2);
                break;
            case 0xC0:
                hub.send(new byte[]{(byte) (0xC0 | channel), (byte) d1});
                break;
            default:
                break;                               // poly aftertouch: not used
        }
    }

    private void noteOn(int n, int vel) {
        Integer prev = held.remove(n);
        if (prev != null) send(0x80 | heldChannel, prev, 0);
        flushBreath();
        int out = Math.max(0, Math.min(127, n + transpose));
        int v;
        if (velMode == 1) v = Math.max(1, breathOut > 0 ? breathOut : vel);
        else if (velMode == 2) v = 100;
        else v = vel;
        if (held.isEmpty()) heldChannel = channel;
        held.put(n, out);
        lastNote = out;
        send(0x90 | heldChannel, out, Math.max(1, Math.min(127, v)));
    }

    private void noteOff(int n) {
        Integer out = held.remove(n);
        if (out != null) send(0x80 | heldChannel, out, 0);
    }

    private void breath(int raw) {
        breathIn = raw;
        int v = Math.round(raw * gain / 100f);
        if (raw > 0 && v < floor) v = floor;
        v = Math.max(0, Math.min(127, v));
        breathOut = v;
        if (DEST_CC[dest] < 0 && !alsoBright) return;
        pendingBreath = v;
        long now = SystemClock.uptimeMillis();
        if (now - lastBreathAt >= BREATH_MS || v == 0) {
            flushBreath();
        } else {
            h.removeCallbacks(flushRunnable);
            h.postDelayed(flushRunnable, BREATH_MS - (now - lastBreathAt));
        }
    }

    private final Runnable flushRunnable = this::flushBreath;

    private void flushBreath() {
        h.removeCallbacks(flushRunnable);
        int v = pendingBreath;
        pendingBreath = -1;
        if (v < 0 || v == sentBreath) return;
        sentBreath = v;
        lastBreathAt = SystemClock.uptimeMillis();
        int cc = DEST_CC[dest];
        if (cc >= 0) sendCc(cc, v);
        if (alsoBright && cc != 74) sendCc(74, v);
    }

    private void sendCc(int cc, int v) {
        send(0xB0 | channel, cc, v);
    }

    private void send(int st, int d1, int d2) {
        hub.send(new byte[]{(byte) st, (byte) (d1 & 0x7F), (byte) (d2 & 0x7F)});
    }

    // ------------------------------------------------------------ helpers

    private void changed() {
        main.post(onChanged);
    }

    private void toast(String s) {
        main.post(() -> Toast.makeText(ctx, s, Toast.LENGTH_SHORT).show());
    }

    public void shutdown() {
        close();
        h.post(thread::quitSafely);
    }
}
