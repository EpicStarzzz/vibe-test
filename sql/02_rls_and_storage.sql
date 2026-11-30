-- Jalankan KEDUA, setelah 01_schema.sql.
alter table public.profiles enable row level security;
alter table public.categories enable row level security;
alter table public.items enable row level security;
alter table public.item_contacts enable row level security;
alter table public.requests enable row level security;
alter table public.borrowings enable row level security;

-- profiles: nama publik; hanya pemilik yang boleh mengubah.
create policy profiles_select on public.profiles for select to anon, authenticated using (true);
create policy profiles_update on public.profiles for update to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

create policy categories_select on public.categories for select to anon, authenticated using (true);

-- items: semua boleh melihat; hanya pemilik yang boleh menulis.
-- Status RESERVED/ON_LOAN/SOLD hanya bisa diubah lewat RPC, dan barang yang sedang
-- dalam transaksi tidak bisa diedit/dihapus langsung oleh pemilik.
create policy items_select on public.items for select to anon, authenticated using (true);
create policy items_insert on public.items for insert to authenticated
  with check (owner_id = auth.uid() and status = 'AVAILABLE');
create policy items_update on public.items for update to authenticated
  using (owner_id = auth.uid() and status in ('AVAILABLE','UNLISTED'))
  with check (owner_id = auth.uid() and status in ('AVAILABLE','UNLISTED'));
create policy items_delete on public.items for delete to authenticated
  using (owner_id = auth.uid() and status in ('AVAILABLE','UNLISTED'));

-- item_contacts: publik jika is_public, selain itu hanya pemilik & pemohon yang requestnya diterima.
create policy item_contacts_select on public.item_contacts for select to anon, authenticated using (
  is_public
  or exists (select 1 from public.items i where i.id = item_contacts.item_id and i.owner_id = auth.uid())
  or exists (select 1 from public.requests r where r.item_id = item_contacts.item_id
             and r.requester_id = auth.uid() and r.status in ('ACCEPTED','COMPLETED')));
create policy item_contacts_insert on public.item_contacts for insert to authenticated
  with check (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()));
create policy item_contacts_update on public.item_contacts for update to authenticated
  using (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()))
  with check (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()));
create policy item_contacts_delete on public.item_contacts for delete to authenticated
  using (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()));

-- requests: hanya pengaju & pemilik barang yang bisa melihat. INSERT oleh pengaju
-- (divalidasi trigger). UPDATE/DELETE tidak diizinkan langsung; gunakan RPC.
create policy requests_select on public.requests for select to authenticated using (
  requester_id = auth.uid()
  or exists (select 1 from public.items i where i.id = requests.item_id and i.owner_id = auth.uid()));
create policy requests_insert on public.requests for insert to authenticated
  with check (requester_id = auth.uid());

-- borrowings: read-only untuk pemilik & peminjam; ditulis hanya lewat RPC.
create policy borrowings_select on public.borrowings for select to authenticated
  using (owner_id = auth.uid() or borrower_id = auth.uid());

-- ---------- Storage ----------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('item-photos', 'item-photos', true, 3145728, array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = true, file_size_limit = 3145728,
  allowed_mime_types = array['image/jpeg','image/png','image/webp'];

create policy item_photos_read on storage.objects for select to anon, authenticated
  using (bucket_id = 'item-photos');
-- User hanya boleh menulis ke folder bernama user-id miliknya.
create policy item_photos_insert on storage.objects for insert to authenticated
  with check (bucket_id = 'item-photos' and (storage.foldername(name))[1] = auth.uid()::text);
create policy item_photos_update on storage.objects for update to authenticated
  using (bucket_id = 'item-photos' and (storage.foldername(name))[1] = auth.uid()::text);
create policy item_photos_delete on storage.objects for delete to authenticated
  using (bucket_id = 'item-photos' and (storage.foldername(name))[1] = auth.uid()::text);
