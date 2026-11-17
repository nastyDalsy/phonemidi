package com.dalsy.phonemidi;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

/** Serves the PC page (assets/manos.html, which also runs on a computer) so the app can share it as a file. */
public class PcPageProvider extends ContentProvider {
    public static final String AUTHORITY = "com.dalsy.phonemidi.pcpage";
    public static final String NAME = "PhoneMIDI-PC.html";
    public static final Uri URI = Uri.parse("content://" + AUTHORITY + "/" + NAME);

    private File file() throws Exception {
        File f = new File(getContext().getCacheDir(), NAME);
        try (InputStream in = getContext().getAssets().open("manos.html");
             FileOutputStream out = new FileOutputStream(f)) {
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
        }
        return f;
    }

    @Override
    public boolean onCreate() {
        return true;
    }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws java.io.FileNotFoundException {
        try {
            return ParcelFileDescriptor.open(file(), ParcelFileDescriptor.MODE_READ_ONLY);
        } catch (java.io.FileNotFoundException e) {
            throw e;
        } catch (Exception e) {
            throw new java.io.FileNotFoundException(String.valueOf(e.getMessage()));
        }
    }

    @Override
    public Cursor query(Uri uri, String[] projection, String selection, String[] args, String sort) {
        long size = 0;
        try {
            size = file().length();
        } catch (Exception ignored) {
        }
        MatrixCursor c = new MatrixCursor(new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE});
        c.addRow(new Object[]{NAME, size});
        return c;
    }

    @Override
    public String getType(Uri uri) {
        return "text/html";
    }

    @Override
    public Uri insert(Uri uri, ContentValues values) {
        return null;
    }

    @Override
    public int delete(Uri uri, String selection, String[] args) {
        return 0;
    }

    @Override
    public int update(Uri uri, ContentValues values, String selection, String[] args) {
        return 0;
    }
}
