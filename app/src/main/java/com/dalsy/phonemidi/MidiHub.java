package com.dalsy.phonemidi;

import android.annotation.SuppressLint;
import android.bluetooth.BluetoothDevice;
import android.content.Context;
import android.media.midi.MidiDevice;
import android.media.midi.MidiDeviceInfo;
import android.media.midi.MidiInputPort;
import android.media.midi.MidiOutputPort;
import android.media.midi.MidiReceiver;
import android.media.midi.MidiManager;
import android.os.Handler;
import android.os.Looper;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/**
 * Fans every MIDI message out to:
 *  - the phone's own BLE MIDI peripheral (for Ableton / DAWs connecting to the phone)
 *  - any opened outputs: BLE MIDI synths the phone connects to, USB MIDI devices,
 *    or the phone's own USB-MIDI port when USB mode is set to "MIDI".
 */
public class MidiHub {
    public interface Listener {
        void onChanged();
    }

    public static class Out {
        public String name;
        public MidiDevice dev;
        public MidiInputPort port;
        public MidiOutputPort in;   // what the keyboard on that device plays (notes, controls)
    }

    public final BlePeripheral ble;
    public final CopyOnWriteArrayList<Out> outs = new CopyOnWriteArrayList<>();
    /** Receives every message the connected keyboard sends (one complete message per call). */
    public volatile Consumer<byte[]> onIn;

    private final Context ctx;
    private final Listener listener;
    private final MidiManager mm;
    private final Handler main = new Handler(Looper.getMainLooper());

    public MidiHub(Context c, Listener l) {
        ctx = c;
        listener = l;
        mm = (MidiManager) c.getSystemService(Context.MIDI_SERVICE);
        ble = new BlePeripheral(c, () -> listener.onChanged());
        ble.onIn = m -> { Consumer<byte[]> cb = onIn; if (cb != null) cb.accept(m); };
    }

    public synchronized void send(byte[] msg) {
        ble.send(msg);
        for (Out o : outs) {
            try {
                o.port.send(msg, 0, msg.length);
            } catch (Exception e) {
                // Device went away: drop it and free its resources.
                if (outs.remove(o)) {
                    try { o.port.close(); } catch (Exception ignored) { }
                    if (o.in != null) { try { o.in.close(); } catch (Exception ignored) { } }
                    try { o.dev.close(); } catch (Exception ignored) { }
                    main.post(listener::onChanged);
                }
            }
        }
    }

    public List<MidiDeviceInfo> listDevices() {
        ArrayList<MidiDeviceInfo> r = new ArrayList<>();
        if (mm == null) return r;
        for (MidiDeviceInfo i : mm.getDevices()) {
            if (i.getInputPortCount() > 0) r.add(i);
        }
        return r;
    }

    public static String nameOf(MidiDeviceInfo i) {
        String n = i.getProperties().getString(MidiDeviceInfo.PROPERTY_NAME);
        return n == null ? "MIDI device " + i.getId() : n;
    }

    public void openInfo(final MidiDeviceInfo info) {
        if (mm == null) return;
        final String label = nameOf(info);
        mm.openDevice(info, dev -> {
            if (dev == null) {
                Toast.makeText(ctx, "Couldn't open " + label, Toast.LENGTH_SHORT).show();
                return;
            }
            register(dev, label);
        }, main);
    }

    @SuppressLint("MissingPermission")
    public void openBle(final BluetoothDevice d) {
        if (mm == null) return;
        String nm = null;
        try { nm = d.getName(); } catch (Exception ignored) { }
        final String label = nm == null ? d.getAddress() : nm;
        mm.openBluetoothDevice(d, dev -> {
            if (dev == null) {
                Toast.makeText(ctx, "Couldn't connect to " + label, Toast.LENGTH_SHORT).show();
                return;
            }
            register(dev, label);
        }, main);
    }

    private void register(MidiDevice dev, String label) {
        MidiInputPort p = dev.openInputPort(0);
        if (p == null) {
            try { dev.close(); } catch (Exception ignored) { }
            Toast.makeText(ctx, label + " has no MIDI input", Toast.LENGTH_SHORT).show();
            return;
        }
        Out o = new Out();
        o.name = label;
        o.dev = dev;
        o.port = p;
        listenTo(dev, o);
        outs.add(o);
        Toast.makeText(ctx, "Connected: " + label, Toast.LENGTH_SHORT).show();
        listener.onChanged();
    }

    /** Opens the device's output port (its keyboard) and forwards complete messages to {@link #onIn}. */
    private void listenTo(MidiDevice dev, Out o) {
        try {
            if (dev.getInfo().getOutputPortCount() < 1) return;
            MidiOutputPort op = dev.openOutputPort(0);
            if (op == null) return;
            op.connect(new MidiReceiver() {
                private int running = 0;
                @Override
                public void onSend(byte[] d, int off, int count, long ts) {
                    Consumer<byte[]> cb = onIn;
                    if (cb == null) return;
                    int i = off, end = off + count;
                    while (i < end) {
                        int b = d[i] & 0xFF;
                        if (b >= 0xF8) { i++; continue; }          // clock and other real-time bytes
                        if (b >= 0xF0) { running = 0; i++; continue; } // system messages: ignored
                        if (b >= 0x80) { running = b; i++; }
                        if (running == 0) { i++; continue; }
                        int need = ((running & 0xF0) == 0xC0 || (running & 0xF0) == 0xD0) ? 1 : 2;
                        if (i + need > end) break;
                        byte[] m = new byte[need + 1];
                        m[0] = (byte) running;
                        for (int k = 0; k < need; k++) m[k + 1] = d[i + k];
                        i += need;
                        cb.accept(m);
                    }
                }
            });
            o.in = op;
        } catch (Exception ignored) {
            // output-only device
        }
    }

    public void close(Out o) {
        outs.remove(o);
        try { o.port.close(); } catch (Exception ignored) { }
        if (o.in != null) { try { o.in.close(); } catch (Exception ignored) { } }
        try { o.dev.close(); } catch (Exception ignored) { }
        listener.onChanged();
    }

    public void shutdown() {
        ble.stop();
        for (Out o : outs) close(o);
    }
}
