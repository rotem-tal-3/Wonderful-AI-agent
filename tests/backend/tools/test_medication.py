
import pytest
from unittest.mock import MagicMock
from backend.tools.medication import get_medication_by_name, find_medications_by_ingredient
from backend.tools.schemas import MedicationSearchArgs, IngredientSearchArgs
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

def test_get_medication_by_name_success(mock_conn, mock_cursor):
    args = MedicationSearchArgs(query="aspirin")
    
    mock_cursor.execute.return_value.fetchall.return_value = [
        {
            "id": 1, "brand_name": "Aspirin", "generic_name": "Acetylsalicylic acid",
            "instructions": "Take one", "form": "Tablet", "strength": "500mg",
            "prescription_required": 0, "active_ingredients": "Acetylsalicylic acid",
            "info_leaflet_url": "http://example.com"
        }
    ]
    
    result = get_medication_by_name(args, mock_conn)
    
    assert result["status"] == "success"
    assert "matches" in result
    assert result["matches"][0]["brand_name"] == "Aspirin"
    assert "Acetylsalicylic acid" in result["matches"][0]["active_ingredients"]

def test_get_medication_by_name_no_results(mock_conn, mock_cursor):
    args = MedicationSearchArgs(query="unknown")
    mock_cursor.execute.return_value.fetchall.return_value = []
    
    result = get_medication_by_name(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Medication with name unknown not found"

def test_get_medication_by_name_empty_query(mock_conn):
    # Depending on how logic handles it, stripped empty details should fail
    args = MedicationSearchArgs(query="   ")
    
    result = get_medication_by_name(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "query is required"

def test_find_medications_by_ingredient_success(mock_conn, mock_cursor):
    args = IngredientSearchArgs(ingredient_name="Ibuprofen")
    
    def side_effect(query, params=None):
        res = MagicMock()
        if "FROM ingredients" in query:
             res.fetchone.return_value = {"id": 5, "name": "Ibuprofen", "description": "Painkiller"}
        elif "FROM medications" in query or "FROM medication_ingredients" in query:
             res.fetchall.return_value = [
                 {
                    "id": 2, "brand_name": "Advil", "generic_name": "Ibuprofen",
                    "instructions": "Take one", "form": "Tablet", "strength": "200mg",
                    "prescription_required": 0, "active_ingredients": "Ibuprofen",
                    "info_leaflet_url": "http://example.com"
                }
             ]
        return res
    
    mock_cursor.execute.side_effect = side_effect
    
    result = find_medications_by_ingredient(args, mock_conn)
    
    assert result.status == "success"
    assert result.data["ingredient"] == "Ibuprofen"
    assert len(result.data["matches"]) == 1
    assert result.data["matches"][0]["brand_name"] == "Advil"

def test_find_medications_by_ingredient_not_found(mock_conn, mock_cursor):
    args = IngredientSearchArgs(ingredient_name="Unobtainium")
    
    # Mock ingredient not found
    mock_res = MagicMock()
    mock_res.fetchone.return_value = None
    mock_cursor.execute.return_value = mock_res
    
    result = find_medications_by_ingredient(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Ingredient with name Unobtainium not found"

def test_find_medications_by_ingredient_no_medications(mock_conn, mock_cursor):
    args = IngredientSearchArgs(ingredient_name="Ibuprofen")
    
    def side_effect(query, params=None):
        res = MagicMock()
        if "FROM ingredients" in query:
             res.fetchone.return_value = {"id": 5, "name": "Ibuprofen"}
        elif "FROM medications" in query or "FROM medication_ingredients" in query:
             res.fetchall.return_value = []
        return res
    
    mock_cursor.execute.side_effect = side_effect
    
    result = find_medications_by_ingredient(args, mock_conn)
    assert result.status == "error"
    assert result.data["message"] == "Medication with ingredient Ibuprofen not found"
