
import pytest
from unittest.mock import MagicMock
from datetime import datetime, timedelta
from backend.tools.reserve_prescription import request_reservation, get_reservation
from backend.tools.schemas import ReservationRequestArgs, GetByIDRequest
from backend.tools.error_dict_factory import error_output_with_message
@pytest.fixture
def mock_conn():
    conn = MagicMock()
    cursor = MagicMock()
    conn.cursor.return_value = cursor
    return conn

@pytest.fixture
def mock_cursor(mock_conn):
    return mock_conn.cursor.return_value

def test_request_reservation_success(mock_conn, mock_cursor):
    args = ReservationRequestArgs(prescription_id=10, quantity=1, location_id=1)
    
    future_date = (datetime.utcnow().date() + timedelta(days=30)).strftime("%Y-%m-%d")
    
    def side_effect(query, params=None):
        res = MagicMock()
        if "FROM prescriptions" in query:
            res.fetchone.return_value = {
                "id": 10, "medication_id": 5, "status": "active",
                "expires_date": future_date, "refills_remaining": 3,
                "user_id": 1, "prescriber_name": "Dr. Smith", "issued_date": "2023-01-01",
                "directions": "Take daily", "created_at": "2022-12-31"
            }
        elif "FROM inventory" in query:
            res.fetchone.return_value = {
                "location_id": 1, "medication_id": 5, "on_hand": 100, "reserved": 10
            }
        return res
    
    mock_cursor.execute.side_effect = side_effect
    
    result = request_reservation(args, mock_conn)
    
    assert result.status == "success"
    assert "reservation" in result.data
    mock_conn.commit.assert_called()
    mock_conn.rollback.assert_not_called()

def test_request_reservation_expired(mock_conn, mock_cursor):
    args = ReservationRequestArgs(prescription_id=10, quantity=1, location_id=1)
    
    past_date = (datetime.utcnow().date() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    # Mock prescription found but expired
    mock_res = MagicMock()
    mock_res.fetchone.return_value = {
        "id": 10, "medication_id": 5, "status": "active",
        "expires_date": past_date, "refills_remaining": 3,
        "user_id": 1, "prescriber_name": "Dr. Smith", "issued_date": "2023-01-01",
        "directions": "Take daily", "created_at": "2022-12-31"
    }
    mock_cursor.execute.return_value = mock_res
    
    result = request_reservation(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Prescription with id 10 is expired"

def test_request_reservation_insufficient_inventory(mock_conn, mock_cursor):
    args = ReservationRequestArgs(prescription_id=10, quantity=50, location_id=1)
    future_date = (datetime.utcnow().date() + timedelta(days=30)).strftime("%Y-%m-%d")
    
    def side_effect(query, params=None):
        res = MagicMock()
        if "FROM prescriptions" in query:
            res.fetchone.return_value = {
                "id": 10, "medication_id": 5, "status": "active",
                "expires_date": future_date, "refills_remaining": 3,
                "user_id": 1, "prescriber_name": "Dr. Smith", "issued_date": "2023-01-01",
                "directions": "Take daily", "created_at": "2022-12-31"
            }
        elif "FROM inventory" in query:
            res.fetchone.return_value = {
                "location_id": 1, "medication_id": 5, "on_hand": 40, "reserved": 10
                # Available = 30, Requesting 50
            }
        return res
    
    mock_cursor.execute.side_effect = side_effect
    
    result = request_reservation(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Not enough inventory for location 1 and medication 5"

def test_get_reservation_success(mock_conn, mock_cursor):
    args = GetByIDRequest(id="RES123")
    
    mock_cursor.execute.return_value.fetchone.return_value = {
        "id": "RES123", "location_id": 1, "medication_id": 5, "prescription_id": 10, "quantity": 1, "status": "active", "expires_at": "2023-12-31"
    }
    
    result = get_reservation(args, mock_conn)
    
    assert result.status == "success"
    assert result.data["reservation"]["id"] == "RES123"
    assert result.data["reservation"]["status"] == "active"

def test_get_reservation_not_found(mock_conn, mock_cursor):
    args = GetByIDRequest(id="UNKNOWN")
    
    mock_cursor.execute.return_value.fetchone.return_value = None
    
    result = get_reservation(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Reservation with id UNKNOWN not found"

def test_request_reservation_invalid_quantity(mock_conn):
    args = ReservationRequestArgs(prescription_id=10, quantity=0, location_id=1)
    result = request_reservation(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "quantity must be > 0"
