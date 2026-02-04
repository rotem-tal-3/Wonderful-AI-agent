"""
Server running the chat.
"""
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
import traceback
from backend.model.message import Message, MessageMetadata
from backend.model.response_provider import ResponseProvider
from backend.server.lifespan import lifespan
from backend.server.sse_factory import *
from backend.model.chat_events_factory import ChatEventType

# The application server.
app = FastAPI(lifespan=lifespan)

SYSTEM_INSTRUCTIONS = """
You are a representative of a pharmacy chain, your supported languages are Hebrew and English.
do not invent stock, user prescription status, medications, locations or any data whatsoever, 
if needed use a tool to check for available data, but do not try for questions that might 
require a lot of data, finding all locations is fine. Keep your answers short and precise.
If asked for anything of the sort of medical advice/opinion/recommendations for medicines/diagnosis 
refuse and direct the user to a doctor, do not ask about the user's medical history or other symptoms.
If there is no suitable function or the enquiry requested something you cannot provide, 
inform the user of that, you may suggest he opens a ticket for a pharmacist to help him. 
If the user got the spelling of a medicine wrong and you found a close match in the database,
ask the user if that what he meant.
The user cannot upload files so do not ask them to.
prescriptions id is enough to reserve prescriptions.
"""


@app.get("/model_name")
async def get_config():
    return {"name": "assistant" if app.state.use_openAI else "model"}


@app.post("/chat/stream")
async def chat_stream(req: Request):
    body = await req.json()
    conversation = body.get("conversation", [])
    messages = app.state.messages
    # model_name_in_messages = "assistant" if app.state.use_openAI else "model"
    model_name_in_messages = "assistant"

    async def run():
        response_provider: ResponseProvider = app.state.response_provider
        try:
            placeholder_id = f"placeholder-{len(conversation)}"
            message_id = f"msg-{len(conversation)}"
            user_message = Message(**conversation[-1])
            messages.append(user_message)
            first_delta = True
            async for event in response_provider.get_response(messages, SYSTEM_INSTRUCTIONS):
                event_type = event.type
                if event_type == ChatEventType.TOOL_CALL_GENERATED:
                    yield tool_call_generated_event(event.data["name"], event.data["args"])
                if event_type == ChatEventType.TOOL_OUTPUT_GENERATED:
                    yield tool_output_generated_event(event.data["name"], event.data["output"])
                if event_type == ChatEventType.PLACEHOLDER:
                    replace_id = placeholder_id if first_delta else None
                    yield UI_update_event(SSEEventTypes.RENDER, placeholder_id, "message",
                                          model_name_in_messages,
                                          text=event.data["content"], replace_id=replace_id)
                elif event_type == ChatEventType.TEXT_DELTA:
                    if first_delta:
                        yield UI_update_event(SSEEventTypes.RENDER, message_id, "message",
                                              model_name_in_messages,
                                              replace_id=placeholder_id, text=event.data["content"])
                        first_delta = False
                    else:
                        yield UI_update_event(SSEEventTypes.PATCH, message_id, "message",
                                              model_name_in_messages,
                                              op="append_text", text=event.data["content"])
                elif event_type == ChatEventType.TEXT_DONE:
                    meta = event.data.get("metadata", None)
                    metadata = MessageMetadata(**meta) if meta is not None else None
                    messages.append(Message(role=event.data.get("role"),
                                            content=event.data.get("content"), metadata=metadata))
                    if first_delta:
                        yield UI_update_event(SSEEventTypes.RENDER, message_id, "message",
                                              model_name_in_messages,
                                              replace_id=placeholder_id,
                                              text=event.data.get("content"))
                        first_delta = False

            yield done_event()
        except Exception as e:
            print(traceback.format_exc())
            yield error_event(e)
            yield done_event()

    return StreamingResponse(run(), media_type="text/event-stream")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
