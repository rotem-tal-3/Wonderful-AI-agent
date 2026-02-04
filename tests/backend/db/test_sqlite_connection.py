import os
import sqlite3
import pytest
from backend.db.sqlite_connection import SQLiteWrapper, get_db


def test_sqlite_wrapper_row_factory():
    """
    Verify that row_factory=True allows column name access.
    """
    with SQLiteWrapper(":memory:") as db:
        cursor = db.cursor()
        cursor.execute("SELECT 1 as id, 'Alice' as name")
        row = cursor.fetchone()
        
        # It should allow dictionary-like access
        assert row["id"] == 1
        assert row["name"] == 'Alice'

def test_sqlite_wrapper_auto_commit_on_success():
    """
    Verify changes are committed if no exception occurs.
    """
    db_path = "test_commit.db"
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except OSError:
            pass

    db = None
    try:
        with SQLiteWrapper(db_path) as db:
            db.cursor().execute("CREATE TABLE test (val TEXT)")
            db.cursor().execute("INSERT INTO test VALUES ('saved')")
        
        # Explicitly close! wrapper doesn't close on exit.
        db.close()

        # Re-open to check if data persisted
        conn = sqlite3.connect(db_path)
        res = conn.execute("SELECT val FROM test").fetchone()
        assert res[0] == 'saved'
        conn.close()
    finally:
        if db:
            try:
                db.close()
            except:
                pass
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except OSError:
                pass # PID lock might persist briefly

def test_sqlite_wrapper_rollback_on_error():
    """
    Verify changes are rolled back if an exception is raised.
    """
    db_path = "test_rollback.db"
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except OSError:
            pass

    # Create table first
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE test (val TEXT)")
    conn.commit()
    conn.close()

    db = None
    try:
        try:
            with SQLiteWrapper(db_path) as db:
                db.cursor().execute("INSERT INTO test VALUES ('failed')")
                raise RuntimeError("Force crash")
        except RuntimeError:
            pass 
        finally:
            if db:
                db.close()

        # Verify data was NOT saved
        conn = sqlite3.connect(db_path)
        res = conn.execute("SELECT COUNT(*) FROM test").fetchone()
        assert res[0] == 0
        conn.close()
    finally:
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except OSError:
                pass

def test_get_db_defaults_if_no_env(monkeypatch):
    """
    Verify get_db uses default if SQLITE_PATH is missing.
    """
    monkeypatch.delenv("SQLITE_PATH", raising=False)
    db = get_db()
    db.close()

def test_get_db_initializes_correctly(monkeypatch):
    """
    Verify get_db sets up foreign keys and returns connection.
    """
    monkeypatch.setenv("SQLITE_PATH", ":memory:")
    db = get_db()
    
    # Verify foreign_keys PRAGMA is actually ON
    cursor = db.cursor()
    cursor.execute("PRAGMA foreign_keys")
    res = cursor.fetchone()
    assert res['foreign_keys'] == 1 
    
    db.close()
