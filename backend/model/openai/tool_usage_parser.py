"""
This module exposes a function to parse the tool usage dictionary into a string describing
the usage.

Functions:
    parse_tool_usage: Parses the given tool usage dictionary into a string describing the usage.
"""
from typing import Dict, List
import json


def parse_tool_usage(tools_outputs: List[Dict[str, str]]) -> str:
    """
    Parses the given tool usage dictionary into a string describing the usage. Expect each tool
    call to be immediately followed by the output.
    :param tools_outputs: array containing tool output dictionaries as given to the model,
    either describing a function call or output.
    :return: A string parsing the string into a sentence explaining the call.
    """
    res = ""
    for output in tools_outputs:
        call_type = output.get("type", "")
        if call_type == "function_call":
            if len(output["arguments"]) > 0:
                arguments = ",".join([f"{k} with value {v}" for
                                      k, v in json.loads(output["arguments"]).items()])
            else:
                arguments = ""
            res += f"The agent called the tool {output['name']} with the arguments: {arguments}\n"
        elif call_type == "function_call_output":
            res += f"and got as output: {output['output']}"
        else:
            raise ValueError(f"The given tool_usage did not contain a valid type. Got {call_type} "
                             f"expected function_call or function_cal_output")
    return res
