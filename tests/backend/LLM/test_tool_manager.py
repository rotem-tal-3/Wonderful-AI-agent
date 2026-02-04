
import pytest
from unittest.mock import MagicMock
from backend.model.tool_manager import ToolManager
from backend.tools.error_dict_factory import ToolError
import json

@pytest.fixture
def mock_db_pool():
    pool = MagicMock()
    pool.connection.return_value.__enter__.return_value = MagicMock()
    return pool

@pytest.fixture
def tool_manager(mock_db_pool):
    return ToolManager(mock_db_pool)

def test_call_tool_valid(tool_manager, mock_db_pool):
    # Mocking a specific tool is hard because TOOL_FUNCS is global and imports actual functions.
    # However, we can mock the actual function being called if we patch TOOL_FUNCS or rely on side effects.
    # Better yet, since we are doing integration-like unit test, we can check if it tries to call the real function.
    # But real functions need real DB connections usually. 
    # Let's mock the tool function entry in TOOL_FUNCS using pytest.patch if possible, 
    # but TOOL_FUNCS is imported.
    # A cleaner way is to rely on existing tools but mock the DB connection behavior, 
    # OR we can assume tool_manager just dispatches.
    
    # Let's test dispatch logic by mocking the function dict in tool_manager module
    
    mock_func = MagicMock(return_value={"status": "ok"})
    mock_args_model = MagicMock()
    mock_args_model.side_effect = lambda **kwargs: kwargs # Mock model constructor
    
    with pytest.MonkeyPatch().context() as m:
        m.setattr(
            'backend.model.tool_manager.TOOL_FUNCS',
            {"test_tool": (mock_func, mock_args_model)}
        )
        
        args = json.dumps({"arg1": "val1"})
        result = tool_manager.call_tool("test_tool", args)
        
        assert result == {"status": "ok"}
        mock_func.assert_called_once()
        # Verify DB connection was used
        mock_db_pool.connection.assert_called()

def test_call_tool_not_found(tool_manager):
    with pytest.raises(ToolError) as exc:
        tool_manager.call_tool("invalid_tool", "{}")
    assert "Tool not found" in str(exc.value)

def test_call_tool_invalid_json(tool_manager):
    # Mock a valid tool existing so we pass the first check
    with pytest.MonkeyPatch().context() as m:
        m.setattr(
            'backend.model.tool_manager.TOOL_FUNCS',
            {"test_tool": (MagicMock(), MagicMock())}
        )
        
        with pytest.raises(ToolError) as exc:
            tool_manager.call_tool("test_tool", "{invalid_json")
        assert "Invalid JSON" in str(exc.value)

