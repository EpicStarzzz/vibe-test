-- Jalankan KETIGA. Kategori selalu di-seed; barang demo hanya jika sudah ada minimal 1 user
-- terdaftar dan belum ada barang sama sekali.
insert into public.categories (name, icon, sort_order) values
  ('Buku & Diktat','📚',1), ('Elektronik','💻',2), ('Perlengkapan Kos','🛏️',3),
  ('Alat Praktikum','🔬',4), ('Pakaian & Almamater','🎓',5), ('Olahraga & Hobi','🏸',6), ('Lainnya','📦',7)
on conflict (name) do nothing;

do $$
declare uid uuid;
begin
  select id into uid from public.profiles order by created_at limit 1;
  if uid is null or exists (select 1 from public.items) then
    raise notice 'Seed barang dilewati (belum ada user atau barang sudah ada).'; return;
  end if;
  insert into public.items (owner_id, category_id, title, description, condition, listing_type, sale_price, rent_price_per_day) values
   (uid,(select id from public.categories where name='Buku & Diktat'),'Diktat Kalkulus 1','Diktat lengkap dengan catatan, sedikit coretan.','GOOD','SALE',45000,null),
   (uid,(select id from public.categories where name='Elektronik'),'Kalkulator Scientific','Casio fx-991, baterai baru.','LIKE_NEW','BOTH',120000,5000),
   (uid,(select id from public.categories where name='Perlengkapan Kos'),'Kipas Angin Meja','Cocok untuk kos, 3 kecepatan.','GOOD','RENT',null,3000),
   (uid,(select id from public.categories where name='Alat Praktikum'),'Jas Lab Ukuran M','Bisa dipinjam gratis untuk praktikum.','GOOD','LEND',null,null);
  insert into public.item_contacts (item_id, contact, is_public)
    select id, 'WA: 0812-0000-0000 (contoh)', false from public.items;
end $$;
