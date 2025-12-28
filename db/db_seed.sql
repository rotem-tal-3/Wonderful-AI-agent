
PRAGMA foreign_keys = ON;

INSERT INTO users (id, full_name, phone, email) VALUES
  (1, 'Orel Cohen',   '+972501111111', 'orel.cohen@example.com'),
  (2, 'Noa Levi',     '+972502222222', 'noa.levi@example.com'),
  (3, 'Daniel Green', '+972503333333', 'dan.green@example.com'),
  (4, 'Maya Azulay',  '+972504444444', 'maya.a@example.com'),
  (5, 'Yonatan Bar',  '+972505555555', 'yonatan.b@example.com'),
  (6, 'Sarah Klein',  '+972506666666', 'sarah.k@example.com'),
  (7, 'Shani Hacmon',  '+972507777777', 'shani.h@example.com'),
  (8, 'Shaked Bahar',   '+972508888888', 'shaked.b@example.com'),
  (9, 'Rina Adler',   '+972509999999', 'rina.a@example.com'),
  (10,'Avi Shahar',   '+972501010101', 'avi.s@example.com');

INSERT INTO medications
(id, brand_name, generic_name, form, strength, instructions, prescription_required, info_leaflet_url)
VALUES
  (1, 'Acamol',      'Paracetamol',   'tablet', '500 mg', "Follow the dosage instructions on the package label. Do not exceed the maximum daily dose stated on the label. Avoid combining with other products containing paracetamol.", 0, 'https://mohpublic.z6.web.core.windows.net/IsraelDrugs/Rishum01_3_730867922.pdf'),
  (2, 'Nurofen',     'Ibuprofen',     'tablet', '200 mg', "Follow the dosage instructions on the package label. Do not exceed the maximum daily dose stated on the label. It is recommended to take with food to reduce stomach irritation.", 0, 'https://assets.hpra.ie/products/Human/31960/e85a0e17-6d21-4463-ae8a-daa300810383.pdf'),
  (3, 'Augmentin',   'Amoxicillin/Clavulanate', 'tablet', '875/125 mg', "Follow your prescription label or consult your doctor. Often recommended to take at the start of a meal to reduce stomach discomfort. Complete the full prescribed course, even if symptoms improve. Do not skip doses or stop early unless instructed by a healthcare professional.", 1, 'https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/050564s060,050575s051,050597s052,050720s037,050725s036,050726s027lbl.pdf'),
  (4, 'Ventolin',    'Salbutamol',    'inhaler', '100 mcg/dose', "Follow your prescription label or consult your doctor.  Inhale the medication through the mouth using proper inhaler technique.", 1, 'https://assets.gskstatic.com/pharma/PM-PI_portal/Mauritius/ventolin_inhaler_pi_mu.pdf'),
  (5, 'Lipitor',     'Atorvastatin',  'tablet', '20 mg', "Follow your prescription label or consult your doctor.  Usually taken once daily. Can be taken with or without food. Take at the same time each day if possible. Continue taking even if you feel well, unless instructed otherwise by your doctor.", 1, 'https://assets.hpra.ie/products/Human/33829/2194616.PPA1562_099_001.ee722a43-ec1f-4b0e-9b80-e4729a1d7a78.000001Lipitor10mgPIL.170802.pdf');

INSERT INTO ingredients (id, name) VALUES
  (1, 'paracetamol'),
  (2, 'ibuprofen'),
  (3, 'amoxicillin'),
  (4, 'clavulanic acid'),
  (5, 'salbutamol'),
  (6, 'atorvastatin');

  INSERT INTO medication_ingredients (medication_id, ingredient_id) VALUES
    (1, 1),
    (2, 2),
    (3, 3),
    (3, 4),
    (4, 5),
    (5, 6);

INSERT INTO locations (id, name, city, address, phone, hours) VALUES
  (1, 'Jerusalem City Center Branch', 'Jerusalem', '1 King George St', '+972501111111', "09:00 - 18:00"),
  (2, 'Tel Aviv Dizengoff Branch', 'Tel Aviv', 'Dizengoff Center', '+972502222222', "09:30 - 20:00");


INSERT INTO inventory (location_id, medication_id, on_hand, reserved) VALUES
  -- Jerusalem City Center Branch
  (1, 1, 120, 10), 
  (1, 2,  60,  5), 
  (1, 3,  12,  2), 
  (1, 4,   0,  0), 
  (1, 5,  25,  5), 

  -- Tel Aviv Dizengoff Branch
  (2, 1,  80,  0),
  (2, 2,  10,  0), 
  (2, 3,   0,  0), 
  (2, 4,   8,  1),
  (2, 5,  40,  0);

INSERT INTO prescriptions
(id, user_id, medication_id, directions, prescriber_name, issued_date, expires_date, refills_remaining, status)
VALUES
  (123, 1, 5, 'Take 1 tablet once daily', 'Dr. Abudi', '2025-08-01', '2026-08-01', 2, 'active'),
  (234, 2, 4, 'Inhale 1-2 puffs as directed', 'Dr. Abudi', '2025-01-10', '2025-12-01', 1, 'expired'),
  (345, 3, 3, 'Take 1 tablet twice daily for 7 days', 'Dr. Tal', '2025-11-01', '2026-02-01', 0, 'active'),
  (456, 4, 4, 'Inhale 2 puffs every 4-6 hours as needed', 'Dr. Tal', '2025-10-05', '2026-10-05', 3, 'active'),
  (567, 6, 5, 'Take 1 tablet nightly', 'Dr. Tal', '2024-05-01', '2025-05-01', 0, 'expired'),
  (678, 7, 3, 'Take 1 tablet twice daily for 7 days', 'Dr. Aronhime', '2025-12-10', '2026-03-10', 1, 'active'),
  (789, 8, 5, 'Take 1 tablet once daily', 'Dr. Aronhime', '2025-07-15', '2026-07-15', 1, 'cancelled');

INSERT INTO medication_aliases (medication_id, alias, lang, is_primary) VALUES
(1, 'Acamol', 'en', 1),
(1, 'Akamol', 'en', 0),
(1, 'אקמול', 'he', 1),
(1, 'אקמולי', 'he', 0),
(1, 'אקמול פורטה', 'he', 0),

(2, 'Nurofen', 'en', 1),
(2, 'Neurofen', 'en', 0),
(2, 'Noorofen', 'en', 0),
(2, 'Nurufen', 'en', 0),
(2, 'נורופן', 'he', 1),
(2, 'נוירופן', 'he', 0),
(2, 'נורופן פורטה', 'he', 0),
(2, 'נוירופן פורטה', 'he', 0),

(3, 'Augmentin', 'en', 1),
(3, 'אוגמנטין', 'he', 1),

(4, 'Ventolin', 'en', 1),
(4, 'ונטולין', 'he', 1),
(4, 'וונטולין', 'he', 0),

(5, 'Lipitor', 'en', 1),
(5, "Atorvastatin", "en", 0),
(5, 'ליפיטור', 'he', 1),
(5, 'אטורבסטטין', 'he', 0),
(5, 'ליטורבה', 'he', 0),
(5, 'ליתורבה', 'he', 0);

INSERT INTO ingredient_aliases (ingredient_id, alias, lang, is_primary) VALUES
(1, 'paracetamol', 'en', 1),
(1, 'acetaminophen', 'en', 0),
(1, 'פאראצטמול', 'he', 1),
(1, 'פרצטמול', 'he', 0),
(1, 'פארצטמול', 'he', 0),
(1, 'פראצטמול', 'he', 0),
(1, 'פרצתמול', 'he', 0),

(2, 'ibuprofen', 'en', 1),
(2, 'איבופרופן', 'he', 1),
(2, 'איבופרופאן', 'he', 0),

(3, 'amoxicillin', 'en', 1),
(3, 'אמוקסיצילין', 'he', 1),
(3, 'אמוקסי', 'he', 0),

(4, 'clavulanic acid', 'en', 1),
(4, 'clavulanate', 'en', 0),
(4, 'חומצה קלוולנית', 'he', 1),
(4, 'חומצה כלוולנית', 'he', 0),
(4, 'קלוונאט', 'he', 0),
(4, 'כלוונאט', 'he', 0),

(5, 'salbutamol', 'en', 1),
(5, 'albuterol', 'en', 0),
(5, 'סלבוטאמול', 'he', 1),
(5, 'סלבוטמול', 'he', 0),
(5, 'סלבותאמול', 'he', 0),
(5, 'סלבותמול', 'he', 0),
(5, 'אלבוטרול', 'he', 0),

(6, 'atorvastatin', 'en', 1),
(6, 'אטורבסטטין', 'he', 1);


INSERT INTO location_aliases (location_id, alias, lang, is_primary) VALUES
(1, 'Jerusalem City Center', 'en', 1),
(1, 'Jerusalem', 'en', 0),
(1, 'מרכז העיר ירושלים', 'he', 1),
(1, 'ירושלים', 'he', 0),
(1, 'קינג גורג ירושלים', 'he', 0),

(2, 'Tel Aviv Dizengoff', 'en', 1),
(2, 'Tel Aviv', 'en', 0),
(2, 'דיזנגוף', 'he', 1),
(2, 'תל אביב', 'he', 0),
(2, 'סנטר', 'he', 0),
(2, 'דיזינגוף סנטר', 'he', 0),
(2, 'תל אביב דיזנגוף', 'he', 0);