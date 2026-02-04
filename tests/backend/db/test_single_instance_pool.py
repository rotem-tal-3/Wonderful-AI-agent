
import pytest
from unittest.mock import MagicMock
from backend.db.single_instance_pool import SingleInstancePool
import threading
import time

def test_get_connection_returns_same_instance():
    mock_conn = MagicMock()
    factory = MagicMock(return_value=mock_conn)
    pool = SingleInstancePool(factory)
    
    conn1 = pool.get_connection()
    conn2 = pool.get_connection()
    
    assert conn1 is mock_conn
    assert conn2 is mock_conn
    factory.assert_called_once()

def test_connection_context_manager():
    mock_conn = MagicMock()
    factory = MagicMock(return_value=mock_conn)
    pool = SingleInstancePool(factory)
    
    with pool.connection() as conn:
        assert conn is mock_conn
        
    # return_connection does nothing in SingleInstancePool
    
def test_locking_mechanism():
    # Verify lock is acquired. This is hard to test deterministically without slow mocks.
    # We can check if `_lock` is used.
    
    mock_conn = MagicMock()
    pool = SingleInstancePool(lambda: mock_conn)
    
    # Spy on lock
    pool._lock = MagicMock()
    pool._lock.__enter__ = MagicMock()
    pool._lock.__exit__ = MagicMock()
    
    with pool.connection() as conn:
        pass
        
    pool._lock.__enter__.assert_called_once()
    pool._lock.__exit__.assert_called_once()
