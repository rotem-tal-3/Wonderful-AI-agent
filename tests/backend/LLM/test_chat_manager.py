
import pytest
from unittest.mock import MagicMock, AsyncMock
from typing import AsyncGenerator, Dict, Any, List
from backend.model.chat_manager import ChatManager
from backend.model.response_provider import ResponseProvider
from backend.model.chat_events_factory import ChatEventType

class MockResponseProvider(ResponseProvider):
    def __init__(self, responses=None):
        self.responses = responses or []
        self.call_args = []

    async def get_response(self, messages: List[Dict[str, Any]], instructions: str) -> AsyncGenerator[ChatEvent, None]:
        self.call_args.append({"messages": messages, "instructions": instructions})
        
        response_text = "Mock response"
        if self.responses:
            response_text = self.responses.pop(0)

        # Simulate streaming events
        yield {
            "type": ChatEventType.TEXT_DELTA.value,
            "data": {"text": response_text}
        }
        yield {
            "type": ChatEventType.TEXT_DONE.value,
            "data": {"text": response_text}
        }

@pytest.mark.asyncio
async def test_chat_manager_no_summary():
    main_provider = MockResponseProvider()
    summary_provider = MockResponseProvider()
    manager = ChatManager(main_provider, summary_provider, messages_limit=5)
    
    messages = [{"role": "user", "content": "Hi"} for _ in range(3)]
    
    events = []
    async for event in manager.get_response(messages, "instr"):
        events.append(event)
    
    assert len(main_provider.call_args) == 1
    assert len(summary_provider.call_args) == 0
    assert len(main_provider.call_args[0]["messages"]) == 3

@pytest.mark.asyncio
async def test_chat_manager_triggers_summary():
    main_provider = MockResponseProvider(["Final response"])
    summary_provider = MockResponseProvider(["Summary of old"])
    
    limit = 4
    manager = ChatManager(main_provider, summary_provider, messages_limit=limit)
    
    # Create 6 messages (over limit of 4)
    # logic: keep limit//2 = 2. Summarize 6-2=4.
    messages = [{"role": "user", "content": f"msg{i}"} for i in range(6)]
    
    events = []
    async for event in manager.get_response(messages, "instr"):
        events.append(event)
        
    # Check summary provider called
    assert len(summary_provider.call_args) == 1
    summary_msgs = summary_provider.call_args[0]["messages"]
    # Should contain concatenated text of first 4 messages
    assert len(summary_msgs) == 1 
    assert "msg0" in summary_msgs[0]["content"]
    assert "msg3" in summary_msgs[0]["content"]
    assert "msg4" not in summary_msgs[0]["content"]

    # Check main provider called with new history
    assert len(main_provider.call_args) == 1
    new_history = main_provider.call_args[0]["messages"]
    # Expect: [System(Summary), msg4, msg5] -> 3 messages
    assert len(new_history) == 3
    assert new_history[0]["role"] == "system"
    assert "Summary of previous conversation" in new_history[0]["content"]
    assert "Summary of old" in new_history[0]["content"]
    assert new_history[1]["content"] == "msg4"
    assert new_history[2]["content"] == "msg5"

