
import sqlite3
import os
import sys
import unittest
from datetime import datetime, timedelta

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Backend.tools.reserve_prescription import request_reservation, ReservationError

class TestReservation(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(':memory:')
        self.conn.row_factory = sqlite3.Row
        
        # Create tables based on schema.sql
        self.conn.executescript("""
        CREATE TABLE medications (
          id                 INTEGER PRIMARY KEY AUTOINCREMENT,
          brand_name         TEXT NOT NULL,
          generic_name       TEXT NOT NULL
        );
        CREATE TABLE locations (
          id         INTEGER PRIMARY KEY AUTOINCREMENT,
          name       TEXT NOT NULL
        );
        CREATE TABLE inventory (
          location_id   INTEGER NOT NULL,
          medication_id INTEGER NOT NULL,
          on_hand       INTEGER NOT NULL,
          reserved      INTEGER NOT NULL
        );
        CREATE TABLE prescriptions (
          id                INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id           INTEGER NOT NULL,
          medication_id     INTEGER NOT NULL,
          expires_date      TEXT NOT NULL,
          refills_remaining INTEGER NOT NULL,
          status            TEXT NOT NULL
        );
        CREATE TABLE inventory_reservations (
          id              TEXT PRIMARY KEY,
          location_id     INTEGER NOT NULL,
          medication_id   INTEGER NOT NULL,
          prescription_id INTEGER,
          quantity        INTEGER NOT NULL,
          status          TEXT NOT NULL,
          expires_at      TEXT NOT NULL
        );
        """)
        
        # Insert test data
        self.conn.execute("INSERT INTO medications (id, brand_name, generic_name) VALUES (1, 'Tylenol', 'Acetaminophen')")
        self.conn.execute("INSERT INTO locations (id, name) VALUES (1, 'Downtown')")
        self.conn.execute("INSERT INTO inventory (location_id, medication_id, on_hand, reserved) VALUES (1, 1, 100, 0)")
        
        # Insert active prescription
        expires_next_year = (datetime.utcnow().date() + timedelta(days=365)).isoformat()
        self.conn.execute("""
            INSERT INTO prescriptions (id, user_id, medication_id, expires_date, refills_remaining, status)
            VALUES (101, 1, 1, ?, 3, 'active')
        """, (expires_next_year,))
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_reservation_success(self):
        result = request_reservation(self.conn, prescription_id=101, quantity=10, location_id=1)
        self.assertTrue(result['approved'])
        self.assertIn('reservation_id', result)
        
        # Check database updates
        # Inventory
        inv = self.conn.execute("SELECT on_hand, reserved FROM inventory WHERE location_id=1 AND medication_id=1").fetchone()
        self.assertEqual(inv['on_hand'], 100)
        self.assertEqual(inv['reserved'], 10)
        
        # Prescription refills
        rx = self.conn.execute("SELECT refills_remaining FROM prescriptions WHERE id=101").fetchone()
        self.assertEqual(rx['refills_remaining'], 2)
        
        # Reservation record
        res = self.conn.execute("SELECT * FROM inventory_reservations WHERE id=?", (result['reservation_id'],)).fetchone()
        self.assertEqual(res['quantity'], 10)
        self.assertEqual(res['status'], 'active')

    def test_reservation_insufficient_stock(self):
        result = request_reservation(self.conn, prescription_id=101, quantity=101, location_id=1)
        self.assertFalse(result['approved'])
        self.assertEqual(result['error']['code'], "OUT_OF_STOCK")

if __name__ == '__main__':
    unittest.main()
