# Panel Lisensi Subway Surfers — Nezlan Store

Panel: https://alangamingofficial.github.io/subway-surf-license/
Data lisensi: `devices.json` (dibaca game lewat GitHub Contents API).

## Aktivasi device + key
1. Buka panel, isi **GitHub Classic PAT** (scope `repo`, atau `public_repo` untuk repo publik) milik akun `AlanGamingOfficial`, lalu **Simpan Token** → **Muat Daftar**.
2. Isi **Device ID** (16 digit hex), nama pemilik, key (kosong = **Buat Key** otomatis).
3. Isi **Kadaluarsa key** (tanggal + jam) atau klik **Tanpa Batas**.
4. Klik **Simpan / Aktifkan**. Pastikan status berubah **AKTIF**.
5. Klik **Kirim WA** atau salin key, kirim ke user.
6. Di game: tekan **CEK ULANG**, masukkan key, **VERIFIKASI & MASUK**.

## Hapus / perpanjang
- **Hapus Key**: menghapus `key` dan otomatis menonaktifkan device.
- **Aktifkan / Nonaktifkan**: mengubah `active`.
- **Salin JSON / Unduh JSON**: fallback jika PUT API gagal (scope/token). Edit `devices.json` langsung di GitHub.
- Ubah kolom `expires` untuk perpanjang. Format ISO: `2027-12-31T23:59:00Z`. Kosong = tanpa batas.

## Catatan
Token hanya tersimpan di `localStorage` browser, tidak dikirim ke server lain.
WA Owner: 089510293489 — Telegram: https://t.me/Hack_Gamers
