# ♻️ CampusCycle

Marketplace jual, sewa, dan pinjam barang antarmahasiswa. Stack: **Python + Streamlit + Supabase** (Auth, Postgres, Storage, RLS).

## Fitur (status jujur: lihat `TEST_REPORT.md`)
Beranda, Jelajahi (search, filter kategori/tipe, sort), Detail barang, Tambah/Edit/Hapus listing (+foto), Request beli/sewa/pinjam (terima/tolak/batal), Borrowing Tracker (jatuh tempo, OVERDUE, konfirmasi pengembalian), Login/Register, Profil.
**Belum dibuat:** wishlist, rating/review, reminder, chat, cart, notifikasi.

## 1. Setup Supabase
1. Buat project di https://supabase.com.
2. *SQL Editor* → jalankan berurutan: `sql/01_schema.sql`, `sql/02_rls_and_storage.sql`, `sql/03_seed.sql`.
   (Seed barang demo hanya terisi bila sudah ada user; bisa dijalankan ulang setelah mendaftar.)
3. *Authentication → Providers → Email*: untuk demo/testing cepat, matikan **Confirm email** (atau biarkan aktif; user harus konfirmasi email dulu).
4. *Project Settings → API*: salin **Project URL** dan **anon public key**. **Jangan pakai `service_role` key** (aplikasi menolaknya).
5. *Storage*: bucket `item-photos` dibuat otomatis oleh `02_rls_and_storage.sql`; cek bahwa bucket tampil dan berstatus public.

## 2. Jalankan lokal
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # isi url & anon_key
streamlit run app.py
```

## 3. Deploy ke Streamlit Community Cloud
1. `git init && git add . && git commit -m "CampusCycle MVP"` lalu push ke GitHub (`secrets.toml` sudah di-`.gitignore`).
2. https://share.streamlit.io → *New app* → pilih repo, branch, main file `app.py`.
3. *Advanced settings → Secrets*: tempel isi `secrets.toml.example` dengan nilai asli.
4. Deploy, lalu uji dari 2 perangkat.

## Struktur
`app.py` (navigasi) · `pages/` (UI) · `components/` (kartu, filter, form) · `services/` (akses data) · `database/` (client) · `utils/` (validator, helper) · `sql/` (schema, RLS, seed) · `tests/`

## Keputusan desain
- Tipe listing: `SALE`, `RENT`, `BOTH`, `LEND` (LEND = pinjam gratis). Request: `BUY`, `RENT`, `BORROW`.
- Semua perubahan status lewat fungsi RPC Postgres (`respond_request`, `cancel_request`, `complete_sale`, `confirm_return`, ...) yang memeriksa kepemilikan dengan `auth.uid()` dan mengunci baris (`for update`). Index unik parsial mencegah transaksi ganda per barang.
- Saat satu request diterima, request pending lain untuk barang itu otomatis ditolak.
- Kontak pemilik disimpan di tabel terpisah; hanya terlihat publik jika pemilik mengizinkan, atau oleh pengaju yang requestnya diterima.
- Keterbatasan: sesi login hilang saat halaman di-refresh/ditutup (Streamlit session_state); pembayaran tidak ada (transaksi hanya dicatat, pembayaran dilakukan langsung antar mahasiswa).
