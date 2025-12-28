"""
This module exposes the tools schema for the OpenAI model call.
"""

# List of tools available to the model in the schema form expected by OpenAI
OPEN_AI_TOOL_SCHEMA = [
    {
        "type": "function",
        "name": "get_medication_by_name",
        "description": "Find about medication by name, return information about it (supports "
                       "Hebrew/English)",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 10, "default": 5},
            },
            "required": ["query"],
            "additionalProperties": False,
        }
    },
    {
        "type": "function",
        "name": "find_medications_by_ingredient",
        "description": "Find all medications that contain a given active ingredient, "
                       "returns information about the found medications"
                       " (supports Hebrew/English).",
        "parameters": {
            "type": "object",
            "properties": {
                "ingredient_name": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 10},
            },
            "required": ["ingredient_name"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "check_inventory",
        "description": "Check medication if a medication is in stock in a location.",
        "parameters": {
            "type": "object",
            "properties": {
                "medication_id": {"type": "integer"},
                "location_id": {"type": "integer", "default": 1},
            },
            "required": ["medication_id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "list_locations",
        "description": "List all pharmacy locations.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "type": "function",
        "name": "create_support_ticket",
        "description": "Create a support ticket for a user.",
        "parameters": {
            "type": "object",
            "properties": {
                "user_id": {"type": "integer"},
                "topic": {
                    "type": "string",
                    "enum": ["callback", "billing", "delivery", "question"],
                },
                "details": {"type": "string"},
            },
            "required": ["topic", "details"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "request_reservation",
        "description": "Request a reservation for a prescription.",
        "parameters": {
            "type": "object",
            "properties": {
                "prescription_id": {"type": "integer"},
                "quantity": {"type": "integer"},
                "location_id": {"type": "integer"},
                "hold_time_in_minutes": {"type": "integer", "default": 120}
            },
            "required": ["prescription_id", "quantity", "location_id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_ticket",
        "description": "Get a support ticket by ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
            },
            "required": ["id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_reservation",
        "description": "Get a reservation by ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
            },
            "required": ["id"],
            "additionalProperties": False,
        },
    }
]
