
import pytest
import json
from unittest.mock import MagicMock, AsyncMock
from backend.model.chat_manager import ChatManager
from backend.model.message import Message, MessageMetadata
from backend.model.chat_events_factory import ChatEventType, ChatEvent, chat_event, chat_event_for_message

@pytest.fixture
def main_provider():
    provider = MagicMock()
    provider.get_response = MagicMock()
    return provider

@pytest.fixture
def summary_provider():
    provider = MagicMock()
    provider.get_response = MagicMock()
    return provider

@pytest.fixture
def tool_output_parser():
    return lambda tools: f"Parsed: {len(tools)} tools"

@pytest.fixture
def token_counter():
    return lambda text: len(text.split())

@pytest.fixture
def chat_manager(main_provider, summary_provider, tool_output_parser, token_counter):
    return ChatManager(
        main_provider=main_provider,
        summary_provider=summary_provider,
        tool_output_parser=tool_output_parser,
        messages_limit=5,
        keep_count=2,
        token_limit=100,
        token_keep_count=50,
        token_counter=token_counter
    )

@pytest.mark.asyncio
async def test_get_response_basic(chat_manager, main_provider):
    # Setup
    messages = [Message(role="user", content="Hello", metadata=MessageMetadata(tokens=1))]
    instructions = "Be helpful"
    
    async def mock_response(msgs, instr):
        yield chat_event(ChatEventType.TEXT_DELTA, "assistant", "Hi")
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "Hi there!")

    main_provider.get_response.side_effect = mock_response

    # Execute
    events = []
    async for event in chat_manager.get_response(messages, instructions):
        events.append(event)

    # Verify
    assert events[0].type == ChatEventType.PLACEHOLDER
    assert events[1].type == ChatEventType.TEXT_DELTA
    assert events[2].type == ChatEventType.TEXT_DONE
    assert events[2].data["content"] == "Hi there!"
    main_provider.get_response.assert_called_once()

@pytest.mark.asyncio
async def test_manage_messages_by_length(chat_manager, main_provider, summary_provider):
    # Setup: messages_limit is 5. We provide 6 messages.
    messages = [
        Message(role="user", content=f"msg {i}", metadata=MessageMetadata(tokens=1))
        for i in range(6)
    ]
    
    async def mock_summary_response(msgs, instr):
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "Summary of msg 0 to 3")

    summary_provider.get_response.side_effect = mock_summary_response
    
    async def mock_main_response(msgs, instr):
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "OK")

    main_provider.get_response.side_effect = mock_main_response

    # Execute
    async for _ in chat_manager.get_response(messages, "instr"):
        pass

    # Verify
    # messages_limit=5, keep_count=2
    # Last message is index 5. total 6 messages.
    # len(messages) > 5. Truncate messages[0:6-2] = messages[0:4]
    # last_kept_index should be 6-2=4
    assert chat_manager.last_kept_index == 4
    assert chat_manager.previous_summary == "Summary of msg 0 to 3"
    
    # Check that main_provider was called with truncated messages
    call_args = main_provider.get_response.call_args
    sent_messages = call_args[0][0]
    assert len(sent_messages) == 2 # msgs[4], msgs[5]
    assert sent_messages[0].content == "msg 4"
    assert sent_messages[1].content == "msg 5"

@pytest.mark.asyncio
async def test_manage_token_amount(chat_manager, main_provider, summary_provider):
    # Setup: token_limit=100, token_keep_count=50
    # Each word is 1 token (simple split counter)
    long_msg = " ".join(["word"] * 60) # 60 tokens
    messages = [
        Message(role="user", content=long_msg, metadata=MessageMetadata(tokens=60)),
        Message(role="assistant", content=long_msg, metadata=MessageMetadata(tokens=60))
    ]
    
    async def mock_summary_response(msgs, instr):
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "Token summary")

    summary_provider.get_response.side_effect = mock_summary_response
    
    async def mock_main_response(msgs, instr):
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "OK")

    main_provider.get_response.side_effect = mock_main_response

    # Execute
    async for _ in chat_manager.get_response(messages, "instr"):
        pass

    # Verify
    # Total tokens = 120 > 100.
    # index where total > 50 is 1 (last message is 60).
    # So it should summarize messages[:1]
    assert chat_manager.last_kept_index == 1
    assert chat_manager.previous_summary == "Token summary"

@pytest.mark.asyncio
async def test_token_limit_exceeded_by_last_message(chat_manager):
    # token_limit=100. Last message has 110 tokens.
    huge_msg = " ".join(["word"] * 110)
    messages = [Message(role="user", content=huge_msg)]
    
    events = []
    async for event in chat_manager.get_response(messages, "instr"):
        events.append(event)
    
    assert events[1].type == ChatEventType.TEXT_DONE
    assert "exceeded the allowed limit" in events[1].data["content"]

@pytest.mark.asyncio
async def test_tools_used_tracking(chat_manager, main_provider, summary_provider):
    messages = [Message(role="user", content="Show tools", metadata=MessageMetadata(tokens=1))]
    
    async def mock_response_with_tools(msgs, instr):
        yield ChatEvent(ChatEventType.TOOLS_OUTPUT_STATE, {"state": json.dumps([{"name": "test_tool"}])})
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "Done")

    main_provider.get_response.side_effect = mock_response_with_tools

    async for _ in chat_manager.get_response(messages, "instr"):
        pass
    
    assert len(chat_manager.tools_used) == 1
    assert chat_manager.tools_used[0]["name"] == "test_tool"

    # Now trigger summarization to see if tools are included
    chat_manager.messages_length_limit = 1
    chat_manager.keep_count = 1
    messages.append(Message(role="assistant", content="Done", metadata=MessageMetadata(tokens=1)))
    messages.append(Message(role="user", content="Next", metadata=MessageMetadata(tokens=1)))

    summary_captured_msgs = []
    async def mock_summary_response(msgs, instr):
        nonlocal summary_captured_msgs
        summary_captured_msgs = msgs
        yield chat_event(ChatEventType.TEXT_DONE, "assistant", "Summary with tools")

    summary_provider.get_response.side_effect = mock_summary_response
    
    async for _ in chat_manager.get_response(messages, "instr"):
        pass
        
    # _get_summary formats conversation and tools.
    # Since we can't easily check the internal string, we check that tools_used was cleared
    assert len(chat_manager.tools_used) == 0
