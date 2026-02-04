from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

from backend.model.generic_tool_client import GenericToolClient
from backend.model.response_provider import ResponseProvider
from backend.model.tool_manager import ToolManager
from backend.model.gemini.tool_schema import GEMINI_TOOL_SCHEMA
from typing import Any, AsyncGenerator, List
from backend.model.chat_events_factory import *
import json


class SimpleGeminiResponseProvider(ResponseProvider):
    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model_name

    async def get_response(self, messages: List[Message],
                           instructions: str) -> AsyncGenerator[ChatEvent, None]:
        input_messages = [m.to_gemini_input_dict() for m in messages]
        response = await self.client.models.generate_content(model=self.model,
                                                             contents=input_messages,
                                                             config=types.GenerateContentConfig(
                                                                 system_instruction=instructions))
        yield chat_event(ChatEventType.TEXT_DONE, "model", response.text)


class GeminiToolUsageClient(ResponseProvider):
    """
    Object implementing the ResponseProvider interface for Gemini API response creations and tool
    usage.
    """

    def __init__(self, tool_manager: ToolManager, api_key: str,
                 model_name: str = "gemini-2.0-flash", tool_call_limit: int = 100):
        """
        Initialize the object with the given arguments.

        :param tool_manager: Object that manage tool calls and return an output.
        :param api_key: API Key used to create the AsyncOpenAI object used to make API calls.
        :param model_name: Name of the LLM model to use.
        :param tool_call_limit: Limit on the number of tool calls that can be made for a single
            user prompt. Needed to prevent queries that could make the token usage explode.
        """
        self.tool_manager = tool_manager
        self.client = genai.Client(api_key=api_key)
        self.model = model_name
        self.tool_client = GenericToolClient(self._iterate_on_stream, self._create_tool_output,
                                             tool_call_limit)

    async def get_response(self, messages: List[Message],
                           instructions: str) -> AsyncGenerator[ChatEvent, None]:
        """
        Generate a response for the given messages and instructions.

        :param messages: List of messages to generate a response for.
        :param instructions: Instructions to generate a response for.
        :return: AsyncGenerator of ChatEvents.
        """
        input_messages = [m.to_gemini_input_dict() for m in messages]
        async def stream_generator(tools_output: List[Dict[str, Any]], in_messages):
            print("CREATING STREAM")
            stream = await self.client.aio.models.generate_content_stream(model=self.model,
                                                              contents=in_messages + tools_output,
                                                              config=types.GenerateContentConfig(
                                                                  system_instruction=instructions,
                                                                  tools=GEMINI_TOOL_SCHEMA,
                                                              automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)))
            print(stream)
            return stream

        try:
            async for value in self.tool_client.run_tool_calls_from_stream(stream_generator,
                                                                           input_messages):
                yield value
        except ClientError as e:
            yield error_event("Client Error",e.message)
        except ServerError as e:
            yield error_event("Server Error", e.message)
        except Exception as e:
            yield error_event(str(e), "Unknown error")

    def _create_tool_output(self, name: str, args_json: str, item_id: str) -> List[Dict[str, Any]]:
        """
        Creates a tool output array according to Gemini schema for the given tool 
        call as outputed by the model.

        :param name: The name of the tool.
        :param args_json: The arguments of the tool.
        :param item_id: The id of the item (Unused, accepted for completeness).
        :return: The tool output array.
        """
        result = self.tool_manager.call_tool(name, args_json)
        return [{
            "role": "model",
            "parts": [{
                "function_call": {
                    "name": name,
                    "args": args_json
                }
            }]
        }, {
            "role": "user",
            "parts": [{
                "function_response": {
                    "name": name,
                    "response": {"result": json.dumps(result, ensure_ascii=False)}
                }
            }]
        }]

    async def _iterate_on_stream(self, stream) -> AsyncGenerator[ChatEvent, None]:
        """
        Iterate over the stream, converting the Gemini responses into chat events.

        :param stream: The stream to iterate over.
        """
        async for chunk in stream:
            print(chunk)
            if chunk.text:
                yield chat_event(ChatEventType.TEXT_DELTA, "model", chunk.text)
            for candidate in chunk.candidates:
                for part in candidate.content.parts:
                    if part.function_call:
                        print(part.function_call)
                        yield chat_event(ChatEventType.TOOL_CALL_GENERATED, "model",
                                         part.function_call)

            if chunk.candidates[0].finish_reason:
                reason = chunk.candidates[0].finish_reason
                if reason == "STOP":
                    yield state_event(ChatEventType.STATUS, "model_completed")
                if reason == "MAX_TOKENS":
                    yield error_event(reason, "Max tokens reached")
                if reason == "SAFETY":
                    for rating in chunk.candidates[0].safety_ratings:
                        if rating.blocked:
                            yield error_event(reason, f"Blocked due to: {rating.category}")
                else:
                    yield error_event(reason, "Unknown reason")
