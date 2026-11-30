-- CampusCycle schema. Jalankan PERTAMA di Supabase SQL Editor.
create extension if not exists "pgcrypto";

-- Profil publik; kredensial/password dikelola Supabase Auth (auth.users).
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text not null check (char_length(trim(full_name)) between 1 and 100),
  faculty text check (char_length(faculty) <= 100),
  bio text check (char_length(bio) <= 500),
  created_at timestamptz not null default now()
);

create table if not exists public.categories (
  id serial primary key,
  name text not null unique,
  icon text not null default '📦',
  sort_order int not null default 0
);

create table if not exists public.items (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references public.profiles(id) on delete cascade,
  category_id int not null references public.categories(id),
  title text not null check (char_length(trim(title)) > 0 and char_length(title) <= 120),
  description text not null check (char_length(trim(description)) > 0),
  condition text not null check (condition in ('NEW','LIKE_NEW','GOOD','FAIR')),
  listing_type text not null check (listing_type in ('SALE','RENT','BOTH','LEND')),
  sale_price numeric(12,0) check (sale_price >= 0),
  rent_price_per_day numeric(12,0) check (rent_price_per_day >= 0),
  image_url text,
  image_path text,
  status text not null default 'AVAILABLE'
    check (status in ('AVAILABLE','RESERVED','ON_LOAN','SOLD','UNLISTED')),
  display_price numeric generated always as (coalesce(sale_price, rent_price_per_day, 0)) stored,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint items_price_matches_type check (
    (listing_type = 'SALE' and sale_price is not null) or
    (listing_type = 'RENT' and rent_price_per_day is not null) or
    (listing_type = 'BOTH' and sale_price is not null and rent_price_per_day is not null) or
    (listing_type = 'LEND'))
);

-- Kontak dipisah dari items agar bisa dibatasi aksesnya (privasi).
create table if not exists public.item_contacts (
  item_id uuid primary key references public.items(id) on delete cascade,
  contact text not null check (char_length(trim(contact)) > 0),
  is_public boolean not null default false
);

create table if not exists public.requests (
  id uuid primary key default gen_random_uuid(),
  item_id uuid not null references public.items(id) on delete cascade,
  requester_id uuid not null references public.profiles(id) on delete cascade,
  request_type text not null check (request_type in ('BUY','RENT','BORROW')),
  status text not null default 'PENDING'
    check (status in ('PENDING','ACCEPTED','REJECTED','CANCELLED','COMPLETED')),
  message text check (char_length(message) <= 500),
  requester_contact text not null check (char_length(trim(requester_contact)) > 0),
  start_date date,
  due_date date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint requests_dates_ok check (due_date is null or start_date is null or due_date >= start_date)
);
-- Satu user hanya boleh punya 1 request PENDING per barang.
create unique index if not exists uq_requests_one_pending_per_user_item
  on public.requests(item_id, requester_id) where status = 'PENDING';
-- Satu barang hanya boleh punya 1 request ACCEPTED aktif (anti transaksi ganda).
create unique index if not exists uq_requests_one_accepted_per_item
  on public.requests(item_id) where status = 'ACCEPTED';

create table if not exists public.borrowings (
  id uuid primary key default gen_random_uuid(),
  request_id uuid not null unique references public.requests(id) on delete cascade,
  item_id uuid not null references public.items(id) on delete cascade,
  owner_id uuid not null references public.profiles(id),
  borrower_id uuid not null references public.profiles(id),
  start_date date not null,
  due_date date not null,
  returned_at timestamptz,
  status text not null default 'ONGOING' check (status in ('ONGOING','OVERDUE','RETURNED')),
  created_at timestamptz not null default now(),
  constraint borrowings_dates_ok check (due_date >= start_date)
);

create index if not exists idx_items_status_created on public.items(status, created_at desc);
create index if not exists idx_items_category on public.items(category_id);
create index if not exists idx_items_owner on public.items(owner_id);
create index if not exists idx_requests_item on public.requests(item_id);
create index if not exists idx_requests_requester on public.requests(requester_id);
create index if not exists idx_borrowings_owner on public.borrowings(owner_id);
create index if not exists idx_borrowings_borrower on public.borrowings(borrower_id);
create index if not exists idx_borrowings_due on public.borrowings(due_date) where status <> 'RETURNED';

-- ---------- Triggers ----------
create or replace function public.set_updated_at() returns trigger language plpgsql as $$
begin new.updated_at = now(); return new; end $$;
drop trigger if exists trg_items_updated on public.items;
create trigger trg_items_updated before update on public.items
  for each row execute function public.set_updated_at();

-- Buat profil otomatis saat user mendaftar via Supabase Auth.
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles(id, full_name)
  values (new.id, coalesce(nullif(trim(new.raw_user_meta_data->>'full_name'), ''), split_part(new.email, '@', 1)))
  on conflict (id) do nothing;
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Validasi request di sisi database (tidak bisa dilewati dari client).
create or replace function public.validate_request() returns trigger
language plpgsql security definer set search_path = public as $$
declare it public.items%rowtype;
begin
  select * into it from public.items where id = new.item_id;
  if not found then raise exception 'Barang tidak ditemukan'; end if;
  if it.owner_id = new.requester_id then raise exception 'Kamu tidak bisa mengajukan request ke barang sendiri'; end if;
  if it.status <> 'AVAILABLE' then raise exception 'Barang sedang tidak tersedia'; end if;
  if new.request_type = 'BUY' and it.listing_type not in ('SALE','BOTH') then
    raise exception 'Barang ini tidak dijual'; end if;
  if new.request_type = 'RENT' and it.listing_type not in ('RENT','BOTH') then
    raise exception 'Barang ini tidak disewakan'; end if;
  if new.request_type = 'BORROW' and it.listing_type <> 'LEND' then
    raise exception 'Barang ini tidak dipinjamkan'; end if;
  if new.request_type in ('RENT','BORROW') then
    if new.start_date is null or new.due_date is null or new.due_date < new.start_date then
      raise exception 'Tanggal mulai dan jatuh tempo wajib diisi dengan benar'; end if;
  else
    new.start_date := null; new.due_date := null;
  end if;
  new.status := 'PENDING';
  return new;
end $$;
drop trigger if exists trg_validate_request on public.requests;
create trigger trg_validate_request before insert on public.requests
  for each row execute function public.validate_request();

-- ---------- RPC: seluruh perubahan status lewat fungsi ini ----------
create or replace function public.respond_request(p_request_id uuid, p_accept boolean) returns void
language plpgsql security definer set search_path = public as $$
declare r public.requests%rowtype; it public.items%rowtype;
begin
  if auth.uid() is null then raise exception 'Silakan login terlebih dahulu'; end if;
  select * into r from public.requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  select * into it from public.items where id = r.item_id for update;
  if it.owner_id <> auth.uid() then raise exception 'Hanya pemilik barang yang dapat menanggapi request'; end if;
  if r.status <> 'PENDING' then raise exception 'Request ini sudah diproses'; end if;
  if not p_accept then
    update public.requests set status = 'REJECTED', updated_at = now() where id = r.id;
    return;
  end if;
  if it.status <> 'AVAILABLE' then raise exception 'Barang sudah tidak tersedia'; end if;
  update public.requests set status = 'ACCEPTED', updated_at = now() where id = r.id;
  -- request pending lain untuk barang yang sama otomatis ditolak
  update public.requests set status = 'REJECTED', updated_at = now()
    where item_id = r.item_id and status = 'PENDING' and id <> r.id;
  if r.request_type = 'BUY' then
    update public.items set status = 'RESERVED' where id = it.id;
  else
    insert into public.borrowings(request_id, item_id, owner_id, borrower_id, start_date, due_date)
      values (r.id, it.id, it.owner_id, r.requester_id, r.start_date, r.due_date);
    update public.items set status = 'ON_LOAN' where id = it.id;
  end if;
end $$;

create or replace function public.cancel_request(p_request_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r public.requests%rowtype;
begin
  if auth.uid() is null then raise exception 'Silakan login terlebih dahulu'; end if;
  select * into r from public.requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  if r.requester_id <> auth.uid() then raise exception 'Bukan request milikmu'; end if;
  if r.status <> 'PENDING' then raise exception 'Hanya request PENDING yang dapat dibatalkan'; end if;
  update public.requests set status = 'CANCELLED', updated_at = now() where id = r.id;
end $$;

create or replace function public.complete_sale(p_request_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r public.requests%rowtype; it public.items%rowtype;
begin
  if auth.uid() is null then raise exception 'Silakan login terlebih dahulu'; end if;
  select * into r from public.requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  select * into it from public.items where id = r.item_id for update;
  if it.owner_id <> auth.uid() then raise exception 'Hanya pemilik barang yang dapat menyelesaikan penjualan'; end if;
  if r.request_type <> 'BUY' or r.status <> 'ACCEPTED' then raise exception 'Request tidak valid untuk diselesaikan'; end if;
  update public.requests set status = 'COMPLETED', updated_at = now() where id = r.id;
  update public.items set status = 'SOLD' where id = it.id;
end $$;

-- Pemilik membatalkan reservasi penjualan yang sudah diterima (barang kembali tersedia).
create or replace function public.cancel_accepted_sale(p_request_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r public.requests%rowtype; it public.items%rowtype;
begin
  if auth.uid() is null then raise exception 'Silakan login terlebih dahulu'; end if;
  select * into r from public.requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  select * into it from public.items where id = r.item_id for update;
  if it.owner_id <> auth.uid() then raise exception 'Hanya pemilik barang yang dapat membatalkan reservasi'; end if;
  if r.request_type <> 'BUY' or r.status <> 'ACCEPTED' then raise exception 'Request tidak valid'; end if;
  update public.requests set status = 'CANCELLED', updated_at = now() where id = r.id;
  update public.items set status = 'AVAILABLE' where id = it.id;
end $$;

create or replace function public.confirm_return(p_borrowing_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare b public.borrowings%rowtype;
begin
  if auth.uid() is null then raise exception 'Silakan login terlebih dahulu'; end if;
  select * into b from public.borrowings where id = p_borrowing_id for update;
  if not found then raise exception 'Data peminjaman tidak ditemukan'; end if;
  if b.owner_id <> auth.uid() then raise exception 'Hanya pemilik barang yang dapat mengonfirmasi pengembalian'; end if;
  if b.status = 'RETURNED' then raise exception 'Barang sudah dikonfirmasi kembali'; end if;
  update public.borrowings set status = 'RETURNED', returned_at = now() where id = b.id;
  update public.requests set status = 'COMPLETED', updated_at = now() where id = b.request_id;
  update public.items set status = 'AVAILABLE' where id = b.item_id;
end $$;

-- Menandai peminjaman lewat jatuh tempo (zona waktu WIB) sebagai OVERDUE.
create or replace function public.refresh_overdue() returns void
language sql security definer set search_path = public as $$
  update public.borrowings set status = 'OVERDUE'
  where status = 'ONGOING' and due_date < (now() at time zone 'Asia/Jakarta')::date;
$$;

revoke all on function public.respond_request(uuid, boolean), public.cancel_request(uuid),
  public.complete_sale(uuid), public.cancel_accepted_sale(uuid), public.confirm_return(uuid),
  public.refresh_overdue() from public, anon;
grant execute on function public.respond_request(uuid, boolean), public.cancel_request(uuid),
  public.complete_sale(uuid), public.cancel_accepted_sale(uuid), public.confirm_return(uuid),
  public.refresh_overdue() to authenticated;
