-- Vult de tabel `leverancier` met de vaste lijst leveranciers van DGS.
-- Plak dit in Supabase → SQL Editor → New query → Run.
--
-- Veilig om opnieuw te draaien: bestaande namen worden overgeslagen
-- (leverancier.naam heeft een unique-constraint).

insert into leverancier (naam) values
  ('Ameco'),
  ('Ashbourne'),
  ('Best Star Meat'),
  ('Best Star Meat Beef'),
  ('De Groene Weg'),
  ('De Keyser'),
  ('Elings'),
  ('Esbro'),
  ('Foyle'),
  ('Groothedde'),
  ('Hemelaer'),
  ('Hogeslag'),
  ('Hutten'),
  ('Kepak'),
  ('Kouwenhoven'),
  ('Liffey Meats'),
  ('Lodewijks'),
  ('Lommers'),
  ('Luiten'),
  ('Nollens'),
  ('P vd Berg'),
  ('Plukom Ommel'),   -- mogelijk typo voor "Plukon Ommel" (zie Plukon Belgie/Blokker) — corrigeer indien nodig via Beheer → Leveranciers
  ('Plukon Belgie'),
  ('Plukon Blokker'),
  ('Proviande Beef'),
  ('Rooi Meat'),
  ('Rundvlees&Co'),
  ('Shannon'),
  ('Storteboom'),
  ('Van den Bogaerd'),
  ('Vion Groenlo'),
  ('Vion Tilburg'),
  ('Wilms Vlees')
on conflict (naam) do nothing;
