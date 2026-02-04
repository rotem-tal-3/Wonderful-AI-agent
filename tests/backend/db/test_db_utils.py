import pytest
from unittest.mock import MagicMock
from backend.db.db_utils import execute_sql_script
from backend.db.sqlite_connection import SQLiteWrapper


def test_execute_sql_script_calls_correct_methods():
    """
    Verify the function interacts with the connection/cursor correctly.
    """
    mock_conn = MagicMock()
    mock_cursor = mock_conn.cursor.return_value
    
    script = "CREATE TABLE test; INSERT INTO test VALUES (1);"
    
    execute_sql_script(mock_conn, script, commit=True)
    
    # It should call execute twice (once for each statement)
    assert mock_cursor.execute.call_count == 2
    mock_conn.commit.assert_called_once()

def test_execute_sql_script_no_commit():
    """
    Verify commit=False prevents the connection from committing.
    """
    mock_conn = MagicMock()
    script = "SELECT 1;"
    
    execute_sql_script(mock_conn, script, commit=False)
    
    mock_conn.commit.assert_not_called()

@pytest.fixture
def temp_db():
    """
    Provides a fresh, in-memory SQLite connection for each test.
    """
    with SQLiteWrapper(":memory:") as db:
        yield db

def test_execute_sql_script_real_execution(temp_db):
    """
    Verify that the script actually creates tables and inserts data.
    """
    script = """
    CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);
    INSERT INTO users (name) VALUES ('Alice');
    INSERT INTO users (name) VALUES ('Bob');
    """
    
    execute_sql_script(temp_db, script)

    cursor = temp_db.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM users")
    count = cursor.fetchone()["cnt"]
    assert count == 2

def test_execute_sql_script_handles_empty_lines(temp_db):
    """
    Verify that extra whitespace or empty lines don't crash the parser.
    """
    script = """
    
    SELECT 1;
    
    SELECT 2;
    
    """
    # Should run without raising an error
    execute_sql_script(temp_db, script)