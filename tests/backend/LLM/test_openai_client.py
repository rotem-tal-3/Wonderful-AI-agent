
import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.model.openai.client import OpenAIToolResponseProvider
from backend.model.chat_events_factory import ChatEventType
from backend.model.openai.event_types import OpenAIEventType

@pytest.fixture(scope="function")
def event_loop():
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def mock_tool_manager():
    return MagicMock()

@pytest.fixture
def mock_async_client():
    client = MagicMock()
    client.responses.create = AsyncMock()
    return client

@pytest.mark.asyncio
async def test_get_response_empty_message(mock_tool_manager, mock_async_client):
    provider = OpenAIToolResponseProvider(mock_tool_manager, "fake-key")
    provider.client = mock_async_client
    
    messages = [{"role": "user", "content": "   "}]
    
    events = []
    async for event in provider.get_response(messages, "instr"):
        events.append(event)
        
    assert len(events) == 1
    assert events[0]["type"] == "error"
    assert events[0]["data"]["code"] == "empty_message"

@pytest.mark.asyncio
async def test_get_response_simple_flow(mock_tool_manager, mock_async_client):
    provider = OpenAIToolResponseProvider(mock_tool_manager, "fake-key")
    provider.client = mock_async_client
    
    # Mock stream events
    mock_event_delta = MagicMock()
    mock_event_delta.type = OpenAIEventType.RESPONSE_OUTPUT_TEXT_DELTA.value
    mock_event_delta.delta = "Hello"
    
    mock_event_done = MagicMock()
    mock_event_done.type = OpenAIEventType.RESPONSE_OUTPUT_TEXT_DONE.value
    mock_event_done.text = "Hello"

    mock_event_completed = MagicMock()
    mock_event_completed.type = OpenAIEventType.RESPONSE_COMPLETED.value
    
    # Mocking the async stream iterator
    async def stream_iterator():
        yield mock_event_delta
        yield mock_event_done
        yield mock_event_completed

    mock_async_client.responses.create.return_value = stream_iterator()

    messages = [{"role": "user", "content": "Hi"}]
    events = []
    async for event in provider.get_response(messages, "instr"):
        events.append(event)
    
    # Expect: Placeholder -> Delta -> Done(text) -> Status -> Done(overall)
    # The code implementation yields:
    # 1. placeholder_event
    # 2. handle_stream_value(delta) -> chat_event (text_delta)
    # 3. handle_stream_value(done) -> chat_event (text_done)
    # 4. handle_stream_value(completed) -> None (state_event is yielded internally in iterate_on_stream but handle_stream_value doesn't return it)
    
    # Wait, let's look at `iterate_on_stream` and `get_response` interaction.
    # `iterate_on_stream` YIELDS events (like state_event).
    # `get_response` loop: `async for value in self.iterate_on_stream...`
    #   `yield self.handle_stream_value(value)`
    
    # `handle_stream_value` handles standard dicts yielded by `state_event`.
    # `state_event` returns `{'type': ..., 'state': ...}`.
    # `handle_stream_value` checks `value.get("type")`.
    
    # `state_event(ChatEventType.TEXT_DELTA, ...)` -> type='text_delta'
    # `handle_stream_value` checks `TEXT_DELTA.value` ('text_delta'). Returns `chat_event_from_state`.
    
    # `state_event(ChatEventType.STATUS, ...)` -> type='status'
    # `handle_stream_value` does NOT match 'status'. It returns None implicitly?
    # No, it returns None. And `yield None` happens. We should check that.
    
    types = [e["type"] for e in events if e]
    assert "placeholder" in types
    assert "text_delta" in types
    assert "text_done" in types
    assert "done" in types

