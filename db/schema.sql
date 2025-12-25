PRAGMA foreign_keys = ON;

-- TABLES --

-- USERS
CREATE TABLE IF NOT EXISTS users (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name       TEXT NOT NULL,
  phone           TEXT NOT NULL UNIQUE,
  email           TEXT UNIQUE
);

-- MEDICATIONS
CREATE TABLE IF NOT EXISTS medications (
  id                 INTEGER PRIMARY KEY AUTOINCREMENT,
  brand_name         TEXT NOT NULL,
  generic_name       TEXT NOT NULL,
  form               TEXT NOT NULL,
  strength           TEXT NOT NULL,
  instructions       TEXT NOT NULL,
  prescription_required        INTEGER NOT NULL CHECK (prescription_required IN (0,1)),
  info_leaflet_url   TEXT
);

-- INGREDIENTS
CREATE TABLE IF NOT EXISTS ingredients (
  id   INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

-- MEDICATION INGREDIENTS
CREATE TABLE IF NOT EXISTS medication_ingredients (
  medication_id INTEGER NOT NULL,
  ingredient_id INTEGER NOT NULL,

  PRIMARY KEY (medication_id, ingredient_id),
  FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE,
  FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE CASCADE
);

-- LOCATIONS
CREATE TABLE IF NOT EXISTS locations (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  name       TEXT NOT NULL UNIQUE,
  city       TEXT NOT NULL,
  address    TEXT,
  phone      TEXT,
  hours      TEXT
);

-- INVENTORY
CREATE TABLE IF NOT EXISTS inventory (
  location_id   INTEGER NOT NULL,
  medication_id INTEGER NOT NULL,
  on_hand       INTEGER NOT NULL CHECK (on_hand >= 0),
  reserved      INTEGER NOT NULL CHECK (reserved >= 0),

  PRIMARY KEY (location_id, medication_id),
  FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE,
  FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE
);

-- PRESCRIPTIONS
CREATE TABLE IF NOT EXISTS prescriptions (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id           INTEGER NOT NULL,
  medication_id     INTEGER NOT NULL,
  directions        TEXT NOT NULL,
  prescriber_name   TEXT NOT NULL,
  issued_date       TEXT NOT NULL,
  expires_date      TEXT NOT NULL,
  refills_remaining INTEGER NOT NULL CHECK (refills_remaining >= 0),
  status            TEXT NOT NULL CHECK (status IN ('active','expired','cancelled')),
  created_at        TEXT NOT NULL DEFAULT (datetime('now')),

  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE
);

-- SUPPORT TICKETS
CREATE TABLE IF NOT EXISTS support_tickets (
  id          TEXT PRIMARY KEY,
  user_id     INTEGER,
  topic       TEXT NOT NULL CHECK (topic IN ('pharmacist_callback','billing','delivery','general_question')),
  details     TEXT NOT NULL,
  status      TEXT NOT NULL CHECK (status IN ('open','in_progress','closed')),
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at  TEXT NOT NULL DEFAULT (datetime('now')),

  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- INVENTORY RESERVATIONS 
CREATE TABLE IF NOT EXISTS inventory_reservations (
  id              TEXT PRIMARY KEY,
  location_id     INTEGER NOT NULL,
  medication_id   INTEGER NOT NULL,
  prescription_id INTEGER,
  quantity        INTEGER NOT NULL CHECK (quantity > 0),
  status          TEXT NOT NULL CHECK (status IN ('active','fulfilled','cancelled','expired')),
  expires_at      TEXT NOT NULL,
  created_at      TEXT NOT NULL DEFAULT (datetime('now')),

  FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE,
  FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE,
  FOREIGN KEY (prescription_id) REFERENCES prescriptions(id) ON DELETE SET NULL
);

-- MEDICATION ALIASES
CREATE TABLE IF NOT EXISTS medication_aliases (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  medication_id INTEGER NOT NULL,
  alias         TEXT NOT NULL,
  lang          TEXT NOT NULL CHECK (lang IN ('he','en')),
  is_primary    INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),

  FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE
);

-- INGREDIENT ALIASES
CREATE TABLE IF NOT EXISTS ingredient_aliases (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  ingredient_id INTEGER NOT NULL,
  alias         TEXT NOT NULL,
  lang          TEXT NOT NULL CHECK (lang IN ('he','en')),
  is_primary    INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),

  FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE CASCADE
);

-- LOCATION ALIASES
CREATE TABLE IF NOT EXISTS location_aliases (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  location_id INTEGER NOT NULL,
  alias       TEXT NOT NULL,
  lang        TEXT NOT NULL CHECK (lang IN ('he','en')),
  is_primary  INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),

  FOREIGN KEY (location_id) REFERENCES locations(id) ON DELETE CASCADE
);


-- INDICES --

-- MEDICATIONS
CREATE INDEX IF NOT EXISTS idx_medications_brand  ON medications(brand_name);
CREATE INDEX IF NOT EXISTS idx_medications_generic ON medications(generic_name);

-- MEDICATION INGREDIENTS
CREATE INDEX IF NOT EXISTS idx_med_ing_ingredient ON medication_ingredients(ingredient_id);

-- PRESCRIPTIONS
CREATE INDEX IF NOT EXISTS idx_prescriptions_user ON prescriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_prescriptions_med  ON prescriptions(medication_id);
CREATE INDEX IF NOT EXISTS idx_prescriptions_status ON prescriptions(status);

-- SUPPORT TICKETS
CREATE INDEX IF NOT EXISTS idx_tickets_user_status ON support_tickets(user_id, status);

-- INVENTORY RESERVATIONS
CREATE INDEX IF NOT EXISTS idx_reservations_status_expires ON inventory_reservations(status, expires_at);
CREATE INDEX IF NOT EXISTS idx_reservations_loc_med ON inventory_reservations(location_id, medication_id);


-- LOCATION ALIASES
CREATE UNIQUE INDEX idx_loc_alias_unique ON location_aliases(lang, alias);
CREATE INDEX idx_loc_alias_loc_id ON location_aliases(location_id);

-- MEDICATION ALIASES
CREATE UNIQUE INDEX idx_med_alias_unique ON medication_aliases(lang, alias);
CREATE INDEX idx_med_alias_med_id ON medication_aliases(medication_id);

-- INGREDIENT ALIASES
CREATE UNIQUE INDEX idx_ing_alias_unique ON ingredient_aliases(lang, alias);
CREATE INDEX idx_ing_alias_ing_id ON ingredient_aliases(ingredient_id);
