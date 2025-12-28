"""
This module exposes SQL queries for the pharmacy chatbot API calls to the database.
"""

GET_INGREDIENTS_FOR_MEDICATION = """
SELECT i.name
FROM ingredients i
JOIN medication_ingredients mi ON mi.ingredient_id = i.id
WHERE mi.medication_id = ?
ORDER BY i.name ASC
"""

GET_INGREDIENT_BY_NAME = """
SELECT i.id, i.name
FROM ingredients i
LEFT JOIN ingredient_aliases ia ON ia.ingredient_id = i.id
WHERE LOWER(i.name) = LOWER(?) OR LOWER(ia.alias) = LOWER(?)
LIMIT 1
"""

GET_MEDICATION_BY_INGREDIENT = """
SELECT DISTINCT
    m.id,
    m.brand_name,
    m.generic_name,
    m.form,
    m.strength,
    m.instructions,
    m.prescription_required,
    m.info_leaflet_url
FROM medication_ingredients mi
JOIN medications m ON m.id = mi.medication_id
WHERE mi.ingredient_id = ?
LIMIT ?
"""

GET_MEDICATION_BY_NAME = """
SELECT DISTINCT
    m.id,
    m.brand_name,
    m.generic_name,
    m.form,
    m.strength,
    m.instructions,
    m.info_leaflet_url,
    m.prescription_required,
    REPLACE(GROUP_CONCAT(DISTINCT i.name), ',', '|') AS active_ingredients
FROM medications m
LEFT JOIN medication_ingredients mi
    ON m.id = mi.medication_id
LEFT JOIN ingredients i
    ON mi.ingredient_id = i.id
LEFT JOIN medication_aliases ma
    ON ma.medication_id = m.id
LEFT JOIN ingredient_aliases ia
    ON ia.ingredient_id = i.id
WHERE
    LOWER(m.brand_name) LIKE LOWER(?) OR
    LOWER(m.generic_name) LIKE LOWER(?) OR
    LOWER(ma.alias) LIKE LOWER(?) OR
    LOWER(i.name) LIKE LOWER(?) OR
    LOWER(ia.alias) LIKE LOWER(?)
GROUP BY m.id
LIMIT ?;
"""

GET_LOCATIONS = """
SELECT 
    l.id, l.name, l.city, l.address, l.phone, l.hours,
    GROUP_CONCAT(sub.alias, '|') AS aliases
FROM locations l
LEFT JOIN (
    SELECT DISTINCT location_id, alias 
    FROM location_aliases
) sub ON sub.location_id = l.id
GROUP BY l.id
ORDER BY l.id ASC;
"""

GET_LOCATION_BY_ID = "SELECT id FROM locations WHERE id=?"

GET_INVENTORY_BY_LOCATION_AND_MEDICATION = """
SELECT on_hand, reserved
FROM inventory
WHERE location_id=? AND medication_id=?
"""

GET_USER_BY_ID = "SELECT id FROM users WHERE id=?"

POST_TICKET = """
INSERT INTO support_tickets (id, user_id, topic, details, status)
VALUES (?, ?, ?, ?, 'open')
"""

GET_PRESCRIPTION = """
SELECT
    id,
    user_id,
    medication_id,
    directions,
    prescriber_name,
    issued_date,
    status,
    expires_date,
    refills_remaining,
    created_at
FROM prescriptions
WHERE id = ?
"""

UPDATE_PRESCRIPTION_STATUS = "UPDATE prescriptions SET status='expired' WHERE id=?"

GET_INVENTORY = """
SELECT on_hand, reserved
FROM inventory
WHERE location_id = ? AND medication_id = ?
"""

INSERT_RESERVATION = """
INSERT INTO inventory_reservations
    (id, location_id, medication_id, prescription_id, quantity, status, expires_at)
VALUES (?, ?, ?, ?, ?, 'active', ?)
"""

UPDATE_INVENTORY_RESERVED = """
UPDATE inventory
SET reserved = reserved + ?
WHERE location_id = ? AND medication_id = ?
"""

DECREMENT_PRESCRIPTION_REFILLS = """
UPDATE prescriptions
SET refills_remaining = refills_remaining - 1
WHERE id = ?
"""

GET_TICKET_BY_ID = "SELECT id, user_id, topic, details, status FROM support_tickets WHERE id = ?"

GET_RESERVATION_BY_ID = """
SELECT id, location_id, medication_id, prescription_id, quantity, status, expires_at
FROM inventory_reservations
WHERE id = ?
"""

CHECK_DB_EXISTS = "SELECT name FROM sqlite_master WHERE type='table' AND name='users';"
