from typing import List, Dict, Optional, Tuple

from backend.model.message import Message


def create_gemini_summary_format(tools_used: List[Dict[str, str]],
                                 messages: List[Message],
                                 previous_summary: Optional[str] = None) -> Tuple[List[Message], str]:
    """
    Creates and returns the summary format needed to create a summary for the given messages.
    For Gemini API.

    :param tools_used: List of tool usage dictionaries as given to the model.
    :param messages: List of messages to create a summary for.
    :param previous_summary: Optional previous summary to include in the summary.
    :return: Tuple containing the summary messages and the summary instruction.
    """
    new_messages = []
    if previous_summary is not None:
        new_messages.append(Message("user", "Summary of previous context: " + previous_summary))
    summary_instruction = "Summarize the following conversation concisely, preserving key " \
                              "information."

    return new_messages + messages, summary_instruction
