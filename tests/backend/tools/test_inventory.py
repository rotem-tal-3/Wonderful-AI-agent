
import pytest
from unittest.mock import MagicMock
from backend.tools.inventory import list_locations, check_inventory
from backend.tools.schemas import ListLocationsRequest, InventoryRequest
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

def test_list_locations(mock_conn, mock_cursor):
    # Setup
    mock_cursor.execute.return_value.fetchall.return_value = [
        {"id": 1, "name": "Pharmacy A", "address": "123 St", "phone": "555-0100", "city": "City A", "hours": "9-5"},
        {"id": 2, "name": "Pharmacy B", "address": "456 Ave", "phone": "555-0101", "city": "City B", "hours": "9-5"}
    ]
    
    # Execute
    result = list_locations(ListLocationsRequest(), mock_conn)
    
    # Verify
    assert result.status == "success"
    assert "locations" in result.data
    assert len(result.data["locations"]) == 2
    assert result.data["locations"][0]["name"] == "Pharmacy A"
    mock_cursor.execute.assert_called()

def test_check_inventory_success(mock_conn, mock_cursor):
    # Setup
    args = InventoryRequest(medication_id=101, location_id=1)
    
    # Mock location check
    # The code calls:
    # 1. loc = cursor.execute(GET_LOCATION_BY_ID, ...).fetchone()
    # 2. inv_entry = cursor.execute(GET_INVENTORY_BY_LOCATION_AND_MEDICATION, ...).fetchone()
    
    # We need execute to return a mock that has fetchone customized per call.
    
    query_results = {
        "SELECT * FROM locations WHERE id = ?": {"id": 1, "name": "Loc 1"},
        "SELECT * FROM inventory WHERE location_id = ? AND medication_id = ?": {
            "location_id": 1, "medication_id": 101, "on_hand": 50, "reserved": 10
        }
    }
    
    def side_effect(query, args=None):
        result_mock = MagicMock()
        # Simple heuristic to match query type for this test
        if "FROM locations" in query:
            result_mock.fetchone.return_value = {"id": 1, "name": "Loc 1", "city": "City A", "address": "Addr", "phone": "123", "hours": "9-5"}
        elif "FROM inventory" in query:
            result_mock.fetchone.return_value = {
            "location_id": 1, "medication_id": 101, "on_hand": 50, "reserved": 10
        }
        return result_mock
        
    mock_cursor.execute.side_effect = side_effect

    # Execute
    result = check_inventory(args, mock_conn)

    # Verify
    assert result.status == "success"
    inv = result.data["inventory"]
    assert inv["medication_id"] == 101
    assert inv["available"] == 40  # 50 - 10
    assert inv["in_stock"] is True

def test_check_inventory_location_not_found(mock_conn, mock_cursor):
    args = InventoryRequest(medication_id=101, location_id=999)
    
    result_mock = MagicMock()
    result_mock.fetchone.return_value = None
    mock_cursor.execute.return_value = result_mock
    
    result = check_inventory(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Location with id 999 not found"

def test_check_inventory_record_not_found(mock_conn, mock_cursor):
    args = InventoryRequest(medication_id=101, location_id=1)
    
    def side_effect(query, args=None):
        result_mock = MagicMock()
        if "FROM locations" in query:
            result_mock.fetchone.return_value = {"id": 1}
        elif "FROM inventory" in query:
            result_mock.fetchone.return_value = None
        return result_mock
        
    mock_cursor.execute.side_effect = side_effect
    
    result = check_inventory(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Inventory record not found for location 1 and medication 101"
