
import pytest
from unittest.mock import MagicMock
from backend.tools.ticket import create_support_ticket, get_ticket
from backend.tools.schemas import TicketRequest, GetByIDRequest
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

def test_create_support_ticket_success_with_user(mock_conn, mock_cursor):
    args = TicketRequest(topic="billing", details="Cannot login", user_id=123)
    
    # Mock user exists
    mock_cursor.execute.return_value.fetchone.return_value = {
        "id": 123, "full_name": "User Name", "phone": "555-1234", "email": "user@example.com"
    }
    
    result = create_support_ticket(args, mock_conn)
    
    assert "ticket_id" in result.data
    assert result.status == "success"
    mock_conn.commit.assert_called()

def test_create_support_ticket_user_not_found(mock_conn, mock_cursor):
    args = TicketRequest(topic="billing", details="Cannot login", user_id=999)
    
    # Mock user not found
    mock_cursor.execute.return_value.fetchone.return_value = None
    
    result = create_support_ticket(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "User with id 999 not found"

def test_create_support_ticket_empty_details(mock_conn):
    # Depending on how logic handles it, stripped empty details should fail
    args = TicketRequest(topic="billing", details="   ")
    
    result = create_support_ticket(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "topic and details are required"

def test_get_ticket_success(mock_conn, mock_cursor):
    args = GetByIDRequest(id="TICKET123")
    
    mock_cursor.execute.return_value.fetchone.return_value = {
        "id": "TICKET123", "user_id": 123, "topic": "billing", "details": "Detail", "status": "open"
    }
    
    result = get_ticket(args, mock_conn)
    
    assert result.status == "success"
    assert result.data["ticket"]["id"] == "TICKET123"
    assert result.data["ticket"]["status"] == "open"

def test_get_ticket_not_found(mock_conn, mock_cursor):
    args = GetByIDRequest(id="UNKNOWN")
    
    mock_cursor.execute.return_value.fetchone.return_value = None
    
    result = get_ticket(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Ticket with id UNKNOWN not found"

def test_create_support_ticket_db_error(mock_conn, mock_cursor):
    args = TicketRequest(topic="billing", details="Cannot login", user_id=123)
    # Mock user exists
    mock_cursor.execute.return_value.fetchone.return_value = {"id": 123}
    # Mock insert failure
    mock_cursor.execute.side_effect = [MagicMock(fetchone=MagicMock(return_value={"id": 123})), Exception("DB Error")]
    
    result = create_support_ticket(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "DB Error"
    mock_conn.rollback.assert_called()
