
import pytest
from backend.model.chat_events_factory import (
    chat_event, chat_event_from_agent, placeholder_event, error_event,
    state_event, done_event, ChatEventType
)

def test_chat_event_structure():
    event = chat_event(ChatEventType.TEXT_DELTA, "id1", "message", "assistant", "Hello")
    assert event["type"] == "text_delta"
    assert event["data"]["id"] == "id1"
    assert event["data"]["text"] == "Hello"

def test_chat_event_from_state():
    state = {"type": "text_delta", "state": "World"}
    event = chat_event_from_agent(state, "id2")
    assert event["type"] == "text_delta"
    assert event["data"]["id"] == "id2"
    assert event["data"]["text"] == "World"

def test_placeholder_event():
    event = placeholder_event("id3", "Thinking...")
    assert event["type"] == "placeholder"
    assert event["data"]["text"] == "Thinking..."

def test_error_event():
    event = error_event("500", "Internal Error")
    assert event["type"] == "error"
    assert event["data"]["code"] == "500"
    assert event["data"]["message"] == "Internal Error"

def test_state_event():
    event = state_event(ChatEventType.STATUS, "completed")
    assert event["type"] == "status"
    assert event["state"] == "completed"

def test_done_event():
    event = done_event()
    assert event["type"] == "done"
    assert event["data"] == {}
