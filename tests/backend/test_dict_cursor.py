import pytest
from unittest.mock import MagicMock
from backend.db.wrappers import DictCursor

@pytest.fixture
def mock_raw_cursor():
    """
    Provides a mocked PEP 249 cursor.
    """
    cursor = MagicMock()
    cursor.description = (
        ('id', None, None, None, None, None, None),
        ('name', None, None, None, None, None, None)
    )
    return cursor

@pytest.fixture
def dict_cursor(mock_raw_cursor):
    """
    Provides a DictCursor wrapping the mock.
    """
    return DictCursor(mock_raw_cursor)

# --- Tests ---

def test_fetchone_converts_to_dict(dict_cursor, mock_raw_cursor):
    """
    Tests that fetchone converts a tuple to a dictionary.
    """
    mock_raw_cursor.fetchone.return_value = (1, 'Avi')
    
    result = dict_cursor.fetchone()
    
    assert result == {'id': 1, 'name': 'Avi'}
    mock_raw_cursor.fetchone.assert_called_once()

def test_fetchone_returns_none_on_empty(dict_cursor, mock_raw_cursor):
    """
    Tests that fetchone returns None when the cursor is empty.
    """
    mock_raw_cursor.fetchone.return_value = None
    
    result = dict_cursor.fetchone()
    
    assert result is None

def test_fetchall_converts_list(dict_cursor, mock_raw_cursor):
    """
    Tests that fetchall converts a list of tuples to a list of dictionaries.
    """
    mock_raw_cursor.fetchall.return_value = [(1, 'Avi'), (2, 'Ben')]
    
    result = dict_cursor.fetchall()
    
    assert len(result) == 2
    assert result[0] == {'id': 1, 'name': 'Avi'}
    assert result[1] == {'id': 2, 'name': 'Ben'}

def test_iteration_works(dict_cursor, mock_raw_cursor):
    """
    Tests that iteration works.
    """
    mock_raw_cursor.__iter__.return_value = iter([(1, 'Avi'), (2, 'Ben')])
    
    results = [row for row in dict_cursor]
    
    assert len(results) == 2
    assert results[0] == {'id': 1, 'name': 'Avi'}

def test_execute_returns_self_for_chaining(dict_cursor, mock_raw_cursor):
    """
    Tests that execute returns itself to allow .execute().fetchall().
    """
    result = dict_cursor.execute("SELECT 1")
    
    assert result is dict_cursor
    mock_raw_cursor.execute.assert_called_with("SELECT 1", ())

def test_getattr_delegation(dict_cursor, mock_raw_cursor):
    """
    Tests that non-standard attributes (like lastrowid) are passed through.
    """
    mock_raw_cursor.lastrowid = 42
    
    assert dict_cursor.lastrowid == 42

def test_rowcount_property(dict_cursor, mock_raw_cursor):
    """
    Tests that the rowcount property is delegated to the raw cursor.
    """
    mock_raw_cursor.rowcount = 5
    assert dict_cursor.rowcount == 5
