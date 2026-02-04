"""
This module exposes the tools schema for the Gemini model call.
"""

# List of tools available to the model in the schema form expected by Gemini
GEMINI_TOOL_SCHEMA = [
    {
        "type": "function_declarations",
        "name": "get_medication_by_name",
        "description": "Find about medication by name, return information about it (supports "
                       "Hebrew/English)",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "The name of the medication"},
                "limit": {"type": "INTEGER", "minimum": 1, "maximum": 10, "default": 5, "description": "The number of results to return"},
            },
            "required": ["query"],
            "additionalProperties": False,
        }
    },
    {
        "type": "function_declarations",
        "name": "find_medications_by_ingredient",
        "description": "Find all medications that contain a given active ingredient, "
                       "returns information about the found medications"
                       " (supports Hebrew/English).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "ingredient_name": {"type": "STRING", "description": "The name of the ingredient"},
                "limit": {"type": "INTEGER", "minimum": 1, "maximum": 20, "default": 10, "description": "The number of results to return"},
            },
            "required": ["ingredient_name"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function_declarations",
        "name": "check_inventory",
        "description": "Check if a medication is in stock in a location.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "medication_id": {"type": "INTEGER", "description": "The ID of the medication"},
                "location_id": {"type": "INTEGER", "default": 1, "description": "The ID of the location"},
            },
            "required": ["medication_id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function_declarations",
        "name": "list_locations",
        "description": "List all pharmacy locations.",
        "parameters": {"type": "OBJECT", "properties": {}},
    },
    {
        "type": "function_declarations",
        "name": "create_support_ticket",
        "description": "Create a support ticket for a user.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "user_id": {"type": "INTEGER", "description": "The ID of the user"},
                "topic": {
                    "type": "STRING",
                    "enum": ["callback", "billing", "delivery", "question"],
                },
                "details": {"type": "STRING", "description": "The details of the ticket"},
            },
            "required": ["topic", "details"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function_declarations",
        "name": "request_reservation",
        "description": "Request a reservation for a prescription.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "prescription_id": {"type": "INTEGER", "description": "The ID of the prescription"},
                "quantity": {"type": "INTEGER", "description": "The quantity of the medication"},
                "location_id": {"type": "INTEGER", "default": 1, "description": "The ID of the location"},
                "hold_time_in_minutes": {"type": "INTEGER", "default": 120, "description": "The number of minutes to hold the reservation"}
            },
            "required": ["prescription_id", "quantity", "location_id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function_declarations",
        "name": "get_ticket",
        "description": "Get a support ticket by ID.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "id": {"type": "STRING", "description": "The ID of the ticket"},
            },
            "required": ["id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function_declarations",
        "name": "get_reservation",
        "description": "Get a reservation by ID.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "id": {"type": "STRING", "description": "The ID of the reservation"},
            },
            "required": ["id"],
            "additionalProperties": False,
        },
    }
]
