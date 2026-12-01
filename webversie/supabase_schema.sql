-- Supabase-schema voor het specificatiesysteem ingangscontrole.
-- Plak dit in Supabase → SQL Editor → New query → Run.
--
-- Dit script is VEILIG OM MEERDERE KEREN TE DRAAIEN: bestaande tabellen blijven
-- staan en policies worden eerst verwijderd en opnieuw aangemaakt. Krijg je
-- eerder "policy ... already exists", dan draai je dit script gewoon opnieuw.
--
-- LET OP: de policies hieronder geven de anonieme (browser) sleutel volledige
-- lees- en schrijfrechten. Dat past bij één interne computer zonder inlog, net
-- als de eerste versie. Wil je afscherming, vervang de policies door Supabase
-- Auth + strengere Row Level Security.

create table if not exists artikel (
  artikelnummer text primary key,
  interne_artikelnaam text default '',
  diersoort text default 'overig',
  actieve_specversie_id bigint
);

create table if not exists specversie (
  id bigint generated always as identity primary key,
  artikelnummer text not null references artikel(artikelnummer),
  versienummer text default '',
  versiedatum text default '',
  herkomst text default '',
  claim text default '',
  ingredientendeclaratie text default '',
  gewicht_afmeting_tolerantie text default '',
  spekdikte_vettrim text default '',
  kleur text default '',
  snitomschrijving text default '[]',
  temperatuur_eis text default '',
  tht_dagen_na_slachting text default '',
  verpakkingsvorm text default '',
  inhoud_per_eenheid text default '',
  palletopbouw text default '',
  documenteisen text default '[]',
  extra_controlepunten text default '[]',
  microbiologische_criteria text default '[]',
  fotos text default '[]',            -- lijst van {type, bestand(dataURL)}
  status text default 'concept',      -- concept | actief | gearchiveerd
  aangemaakt_op timestamptz default now()
);

create table if not exists leverancier (
  id bigint generated always as identity primary key,
  naam text unique not null
);

create table if not exists registratie (
  id bigint generated always as identity primary key,
  datum_tijd text not null,
  artikelnummer text not null,
  specversie_id bigint,
  leverancier text default '',
  batch_pakbon text default '',
  temperatuur_gemeten double precision,
  tht_slachtdatum text default '',
  oordeel_product text default '',
  oordeel_verpakking text default '',
  oordeel_documenten text default '',
  afwijking_omschrijving text default '',
  eindoordeel text not null,
  controleur text default '',          -- batchnummer van de controleur
  aangemaakt_op timestamptz default now()
);

-- Row Level Security aanzetten en de anon-sleutel volledige toegang geven
alter table artikel      enable row level security;
alter table specversie   enable row level security;
alter table leverancier  enable row level security;
alter table registratie  enable row level security;

drop policy if exists "anon volledig artikel"     on artikel;
drop policy if exists "anon volledig specversie"  on specversie;
drop policy if exists "anon volledig leverancier" on leverancier;
drop policy if exists "anon volledig registratie" on registratie;

create policy "anon volledig artikel"     on artikel      for all using (true) with check (true);
create policy "anon volledig specversie"  on specversie   for all using (true) with check (true);
create policy "anon volledig leverancier" on leverancier  for all using (true) with check (true);
create policy "anon volledig registratie" on registratie  for all using (true) with check (true);

-- Toegang voor de browsersleutel (anon/publishable key). Nieuwere Supabase-projecten geven die
-- niet meer automatisch op nieuwe tabellen ("Grant API access to new tables automatically" staat
-- standaard uit). Zonder deze regels krijg je "permission denied for table ...".
grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on artikel, specversie, leverancier, registratie to anon, authenticated;
grant usage, select on all sequences in schema public to anon, authenticated;
