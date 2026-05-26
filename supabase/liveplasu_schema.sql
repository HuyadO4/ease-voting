-- LivePlasu custom app schema for Supabase Postgres
-- Paste this into the Supabase SQL editor.
--
-- Important:
-- 1. This file creates the CUSTOM app tables from your project.
-- 2. Your Django built-in tables (auth_user, django_session, admin, permissions, etc.)
--    should still be created by pointing Django to Supabase Postgres and running:
--       python manage.py migrate
-- 3. This script assumes auth_user already exists before foreign keys are added.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------------------
-- Helper functions
-- ---------------------------------------------------------------------------

create or replace function public.generate_verification_code(code_length integer default 10)
returns text
language plpgsql
as $$
declare
  chars text := 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
  output text := '';
  i integer;
begin
  if code_length < 1 then
    raise exception 'code_length must be greater than 0';
  end if;

  for i in 1..code_length loop
    output := output || substr(chars, floor(random() * length(chars) + 1)::int, 1);
  end loop;

  return output;
end;
$$;

-- ---------------------------------------------------------------------------
-- user app
-- ---------------------------------------------------------------------------

create table if not exists public.user_profile (
  id uuid primary key default gen_random_uuid(),
  user_id integer unique,
  name varchar(200),
  username varchar(200),
  election_id varchar(200),
  email varchar(500),
  receipt varchar(100),
  is_admin boolean not null default false,
  accept boolean not null default false,
  decline boolean not null default false,
  created timestamptz not null default now(),
  constraint user_profile_user_id_fk
    foreign key (user_id) references public.auth_user(id) on delete cascade
);

create index if not exists user_profile_name_idx on public.user_profile(name);
create index if not exists user_profile_username_idx on public.user_profile(username);
create index if not exists user_profile_election_id_idx on public.user_profile(election_id);
create index if not exists user_profile_email_idx on public.user_profile(email);

-- ---------------------------------------------------------------------------
-- election app
-- ---------------------------------------------------------------------------

create table if not exists public.election_election (
  id uuid primary key default gen_random_uuid(),
  name_of_election varchar(200),
  owner_id uuid,
  created timestamptz not null default now(),
  constraint election_election_owner_id_fk
    foreign key (owner_id) references public.user_profile(id) on delete set null
);

create index if not exists election_election_owner_id_idx on public.election_election(owner_id);
create index if not exists election_election_created_idx on public.election_election(created desc);

create table if not exists public.election_electionitem (
  id uuid primary key default gen_random_uuid(),
  election_id uuid,
  position varchar(200),
  constraint election_electionitem_election_id_fk
    foreign key (election_id) references public.election_election(id) on delete cascade
);

create index if not exists election_electionitem_election_id_idx on public.election_electionitem(election_id);

create table if not exists public.election_choose (
  id bigserial primary key,
  owner_id uuid,
  name varchar(200),
  constraint election_choose_owner_id_fk
    foreign key (owner_id) references public.election_electionitem(id) on delete cascade
);

create index if not exists election_choose_owner_id_idx on public.election_choose(owner_id);

create table if not exists public.election_vote (
  id bigserial primary key,
  user_id integer not null,
  item_id bigint,
  constraint election_vote_user_id_fk
    foreign key (user_id) references public.auth_user(id) on delete cascade,
  constraint election_vote_item_id_fk
    foreign key (item_id) references public.election_choose(id) on delete cascade,
  constraint election_vote_user_item_unique unique (user_id, item_id)
);

create index if not exists election_vote_user_id_idx on public.election_vote(user_id);
create index if not exists election_vote_item_id_idx on public.election_vote(item_id);

create table if not exists public.election_accredated (
  id bigserial primary key,
  owner_id uuid,
  name varchar(200),
  election_id varchar(200),
  constraint election_accredated_owner_id_fk
    foreign key (owner_id) references public.election_election(id) on delete cascade
);

create index if not exists election_accredated_owner_id_idx on public.election_accredated(owner_id);
create index if not exists election_accredated_name_idx on public.election_accredated(name);
create index if not exists election_accredated_election_id_idx on public.election_accredated(election_id);

create table if not exists public.election_accredatedemail (
  id bigserial primary key,
  owner_id uuid,
  email varchar(200),
  constraint election_accredatedemail_owner_id_fk
    foreign key (owner_id) references public.election_election(id) on delete cascade
);

create index if not exists election_accredatedemail_owner_id_idx on public.election_accredatedemail(owner_id);
create index if not exists election_accredatedemail_email_idx on public.election_accredatedemail(email);

create table if not exists public.election_importedemail (
  id bigserial primary key,
  owner_id uuid,
  email_id bigint,
  code varchar(10) unique,
  constraint election_importedemail_owner_id_fk
    foreign key (owner_id) references public.election_election(id) on delete cascade,
  constraint election_importedemail_email_id_fk
    foreign key (email_id) references public.election_accredatedemail(id) on delete cascade
);

create index if not exists election_importedemail_owner_id_idx on public.election_importedemail(owner_id);
create index if not exists election_importedemail_email_id_idx on public.election_importedemail(email_id);
create unique index if not exists election_importedemail_owner_email_unique
  on public.election_importedemail(owner_id, email_id);

create table if not exists public.election_freeelection (
  id uuid primary key default gen_random_uuid(),
  name_of_election varchar(200),
  created timestamptz not null default now()
);

create index if not exists election_freeelection_created_idx on public.election_freeelection(created desc);

create table if not exists public.election_freeelectionitem (
  id uuid primary key default gen_random_uuid(),
  election_id uuid,
  position varchar(200),
  constraint election_freeelectionitem_election_id_fk
    foreign key (election_id) references public.election_freeelection(id) on delete cascade
);

create index if not exists election_freeelectionitem_election_id_idx on public.election_freeelectionitem(election_id);

create table if not exists public.election_freechoose (
  id bigserial primary key,
  owner_id uuid,
  name varchar(200),
  constraint election_freechoose_owner_id_fk
    foreign key (owner_id) references public.election_freeelectionitem(id) on delete cascade
);

create index if not exists election_freechoose_owner_id_idx on public.election_freechoose(owner_id);

create table if not exists public.election_freevote (
  id bigserial primary key,
  user_id integer not null,
  item_id bigint,
  constraint election_freevote_user_id_fk
    foreign key (user_id) references public.auth_user(id) on delete cascade,
  -- Preserved to match the current Django model, which points FreeVote.item to Choose.
  constraint election_freevote_item_id_fk
    foreign key (item_id) references public.election_choose(id) on delete cascade,
  constraint election_freevote_user_item_unique unique (user_id, item_id)
);

create index if not exists election_freevote_user_id_idx on public.election_freevote(user_id);
create index if not exists election_freevote_item_id_idx on public.election_freevote(item_id);

-- ---------------------------------------------------------------------------
-- Trigger: keep ImportedEmail in sync and generate per-email verification codes
-- ---------------------------------------------------------------------------

create or replace function public.set_imported_email_code()
returns trigger
language plpgsql
as $$
begin
  if new.code is null or btrim(new.code) = '' then
    loop
      new.code := public.generate_verification_code(10);
      exit when not exists (
        select 1
        from public.election_importedemail existing_code
        where existing_code.code = new.code
      );
    end loop;
  end if;

  return new;
end;
$$;

drop trigger if exists trg_set_imported_email_code on public.election_importedemail;
create trigger trg_set_imported_email_code
before insert on public.election_importedemail
for each row
execute function public.set_imported_email_code();

create or replace function public.create_imported_email_from_accredatedemail()
returns trigger
language plpgsql
as $$
begin
  insert into public.election_importedemail (owner_id, email_id)
  values (new.owner_id, new.id)
  on conflict (owner_id, email_id) do nothing;

  return new;
end;
$$;

drop trigger if exists trg_create_imported_email_from_accredatedemail on public.election_accredatedemail;
create trigger trg_create_imported_email_from_accredatedemail
after insert on public.election_accredatedemail
for each row
execute function public.create_imported_email_from_accredatedemail();

-- ---------------------------------------------------------------------------
-- sug app
-- ---------------------------------------------------------------------------

create table if not exists public.sug_votingitem (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_secgen (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_vicepresident (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_asstsecgen (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_finsec (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_social (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_treasurer (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_welfare (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_pro (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_provost (
  id bigserial primary key,
  title varchar(200),
  description text,
  faculty varchar(200),
  level integer,
  department varchar(200)
);

create table if not exists public.sug_elect (
  id bigserial primary key,
  election_type varchar(20) not null default 'None'
);

-- ---------------------------------------------------------------------------
-- ppv app
-- ---------------------------------------------------------------------------

create table if not exists public.ppv_paidelection (
  id uuid primary key default gen_random_uuid(),
  name varchar(200) not null,
  owner_id uuid not null,
  amount_per_vote integer not null check (amount_per_vote >= 0),
  subaccount_code varchar(100),
  bank_code varchar(10) not null,
  account_number varchar(20) not null,
  created timestamptz not null default now(),
  constraint ppv_paidelection_owner_id_fk
    foreign key (owner_id) references public.user_profile(id) on delete cascade
);

create index if not exists ppv_paidelection_owner_id_idx on public.ppv_paidelection(owner_id);
create index if not exists ppv_paidelection_created_idx on public.ppv_paidelection(created desc);

create table if not exists public.ppv_position (
  id uuid primary key default gen_random_uuid(),
  election_id uuid not null,
  title varchar(200) not null,
  constraint ppv_position_election_id_fk
    foreign key (election_id) references public.ppv_paidelection(id) on delete cascade
);

create index if not exists ppv_position_election_id_idx on public.ppv_position(election_id);

create table if not exists public.ppv_candidate (
  id uuid primary key default gen_random_uuid(),
  position_id uuid not null,
  name varchar(200) not null,
  constraint ppv_candidate_position_id_fk
    foreign key (position_id) references public.ppv_position(id) on delete cascade
);

create index if not exists ppv_candidate_position_id_idx on public.ppv_candidate(position_id);

create table if not exists public.ppv_paidvote (
  id bigserial primary key,
  user_id integer not null,
  candidate_id uuid not null,
  votes integer not null default 1 check (votes >= 0),
  created timestamptz not null default now(),
  constraint ppv_paidvote_user_id_fk
    foreign key (user_id) references public.auth_user(id) on delete cascade,
  constraint ppv_paidvote_candidate_id_fk
    foreign key (candidate_id) references public.ppv_candidate(id) on delete cascade
);

create index if not exists ppv_paidvote_user_id_idx on public.ppv_paidvote(user_id);
create index if not exists ppv_paidvote_candidate_id_idx on public.ppv_paidvote(candidate_id);
create index if not exists ppv_paidvote_created_idx on public.ppv_paidvote(created desc);
