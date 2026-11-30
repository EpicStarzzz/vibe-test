# Test Report CampusCycle

Lingkungan pembuatan: sandbox tanpa internet, tanpa Streamlit/Supabase terpasang. **Karena itu aplikasi BELUM pernah dijalankan end-to-end.**

## Sudah diverifikasi
| Item | Hasil |
|---|---|
| Seluruh file Python ter-compile (`python -m compileall`) | Lulus |
| 12 unit test: validator listing/foto/register/request, format rupiah, label harga, status OVERDUE/ONGOING/RETURNED, escape HTML, pemrosesan gambar (resize, konversi JPEG, tolak file bukan gambar) | Lulus |

## BELUM diuji (wajib kamu uji; checklist dari brief)
1. `streamlit run app.py` tanpa error import/runtime (import `streamlit`/`supabase` belum pernah dieksekusi)
2. SQL: jalankan 01→03 di Supabase (belum dieksekusi di PostgreSQL; kemungkinan perlu penyesuaian kecil)
3. Registrasi & login; trigger pembuatan profil
4. Buat listing + upload foto ke Storage; tampil di Jelajahi
5. Search/filter/sort
6. Edit listing sendiri; **uji bahwa listing orang lain tidak bisa diedit/dihapus** (RLS + cek service)
7. Request beli/sewa/pinjam; terima/tolak/batal; status konsisten; anti-transaksi ganda
8. Borrowing tracker: deadline, OVERDUE, konfirmasi pengembalian
9. Akses dari dua perangkat berbeda (setelah deploy)

## Fitur belum dibuat
Wishlist, rating/review, reminder, chat, cart, notifikasi.

## Tindakan yang membutuhkan kamu
Buat project Supabase, jalankan SQL, isi secrets, push ke GitHub, deploy di Streamlit Cloud, lalu jalankan checklist di atas dan laporkan error yang muncul.
