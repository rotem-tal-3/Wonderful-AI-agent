# Wonderful AI Agent 

Home task for Wonderful AI Agent Engineer position.

## Table of contents

- [Running the app](#running-the-app)
- [Architecture](#architecture)
- [Tools in-depth overview](#tools-in-depth-overview)

## Running the app

#### uvicorn direct run

To run the app using uvicorn, use the following command:

```bash
uvicorn backend.server.main:app --reload --port 8000
```

#### Docker run

To run the app using docker, use the following command:

```bash
docker compose up --build
```


After running any of these commands the app can be accessed at http://localhost:8000


## Architecture 


### High level architecture

```mermaid
graph TD
    User((User)) <--> Frontend[Message window UI]
    Frontend <--> Backend[API Gateway]
    subgraph "App Backend"
        Backend --"User messages"--> ChatManager[Chat Manager - Manages history & summarization]
        ChatManager --"Agent replies"--> Backend
        ChatManager --"User messages"--> SimpleAIProvider[Simple AI Provider - Summarizes conversations & previous tool calls]
        SimpleAIProvider --"Summaries"--> ChatManager
        ChatManager --"User messages + summaries"--> AIProvider[OpenAI Provider - Tool mitigation to model]
        AIProvider --"Replies and tool outputs"--> ChatManager
    end
    AIProvider <--> OpenAI((OpenAI API))
    SimpleAIProvider <--> OpenAI((OpenAI API))
    AIProvider --"Tool calls"--> ToolManager[Tool Manager - Invokes business logic]
    ToolManager --"Tool results"--> AIProvider
    subgraph "Data & Tools"
        ToolManager <--> Tools[Tools - Inventory, Medications, Reservations, Locations]
        Tools <--> Database
    end
```

### Components overview

#### 1. Database (`backend/db/`)

The database layer offers abstractions detaching the chosen database from the rest of the application. Replacing the database would require implementing the following interfaces:

- *ConnectionPool* (`backend/db/connection_pool.py`): Interface exposing a pool of database connections. Default implementation is *SingleInstancePool* (`backend/db/single_instance_pool.py`).
- *DatabaseConnection* (`backend/db/database_connection.py`): Represents a connection to the database. Default implementation is *SQLiteWrapper* (`backend/db/sqlite_connection.py`).
- *IDictCursor* (`backend/db/database_connection.py`): Represents a cursor to the database. Default implementation is *DictCursor* (`backend/db/dict_cursor.py`).
- *Models* (`backend/db/db_models.py`): Pydantic models that reflect the database schema, used for data validation and serialization.

Currently the app uses sqlite3 for simplicity and ease of deployment. There exist some static files exposing utility functions in their specialized domain (initialize db, execute sql script, etc.) The schema and seed are defined in the `/db/` section.

#### 2. Tools (`backend/tools/`)

A more detailed explanation follows after the overview.

- *Inventory* (`backend/tools/inventory.py`): Exposes the phramacy locations and their inventory.
- *Medications* (`backend/tools/medications.py`): Exposes the medications table, allow searching for medication by name or by active ingredient.
- *Prescriptions* (`backend/tools/reserve_prescription.py`): Exposes the functionality to reserve prescriptions and view reservations in the database.
- *Reservations* (`backend/tools/reservations.py`): Exposes the reservations in the database.
- *Tickets* (`backend/tools/ticket.py`): Exposes the support ticket system, allowing the agent to open a support ticket if it cannot resolve the user's request directly.
- *Models* (`backend/tools/models.py`): Exposes the returned models from the database queries, using dataclasses for parsing.
- *Schemas* (`backend/tools/schemas.py`): Exposes the request schemas for the tools, using pydantic models for data validation and serialization.

The return type of the tools is a *CallOutput* data class, with the field "status" set to "success" and the query result in the data field. On error or invalid input, the returned value is a *CallOutput* with the field "status" set to "error" and the error message.

#### 3. Model (`backend/model/`)

Using an underlying AsyncOpenAI, this module contains classes that encapsulate the openAI usage (in the module `backend/model/openai/`) and are exposed to the rest of the app via interfaces, detaching the current implementation from the logic as much as possible.

**Model(`backend/model/`)**:
- *ChatEvent* (`backend/model/chat_event_factory.py`): A simple data class defining the events schema that are sent to the frontend. Containing a `ChatEventType` enum member and a `data` field, to distinguish between different types of chat events.
- *Message* (`backend/model/message.py`): A simple data class encapsulating messages (role, content and metadata like tokens).
- *ResponseProvider* (`backend/model/response_provider.py`): Interface for Async generators, receiving a list of messages and an instructions string, returning a list of chat events.
- *ToolManager* (`backend/model/tool_manager.py`): A class responsible for invoking the tools, mapping a tool name to it's function and arguments, returning the results.
- *`ChatManager`*: Wraps a given *ResponseProvider* and manages the history of the conversation by truncating the given messages array upon reaching the messages or tokens limit, summarizing both the conversation and the previous tool calls if necessary by a separate AI call.

**OpenAI Integration (`backend/model/openai/`)**:
- *OpenAIResponseProvider* (`backend/model/openai/client.py`): Contains 2 classes: One who creates the tool calls, streaming the agent responses as deltas and exposing the tool calls, and a simpler one used for summarization, providing only full texts when the response is finished.

#### 4. Server

The server runs using FastAPI, defines the `/chat/stream` endpoint, transforms the ChatEvents given by model into SSEs manageable by the frontend, and mediates the messages given by the user to the model.

- *app*(`backend/server/main.py`): Defines the `/chat/stream` endpoint, transforms the AI and tool responses into SSEs manageable by the frontend, and mediates the messages given by the user to the model.
- *lifespan*(`backend/server/lifespan.py`): Sets up the database pool and response provider in the app lifespan.

#### 5. Frontend

For simplicity and ease of deployment, the frontend files are served as static (located in the 
'static' folder). The frontend allows the patching of existing partial sentence (built dynamically from given delta events), showing customized placeholder text while waiting for the agent response, and a tool logs panel as per the assignments instructions.

#### State management

This module is comprised mostly of stateless components, with the exception of the chat history kept in the *app.lifespan.state*, and tool usage kept and summaries kept in the *ChatManager* class for future summarization.

## Tools in-depth overview

### Inventory

The inventory tool set exposes the pharmacy locations and their inventory. It provides 2 tools:

*list_locations*:
<pre>
    Lists all locations.
    Arguments: 
        ListLocationsRequest - Currently empty.
    Returned data:
        The list of locations, addresses, phone numbers and opening hours.
</pre>
*check_inventory*: 
<pre>
    Checks the inventory at a location for a specific medication.
    Arguments:
        InventoryRequest - Contains the location id and the medication id.
    Returned data:
        The list of medications at the location, their names, quantities and quantities reserved.
</pre>

### Medications

The medications tool set exposes the medications in the database. Allowing searching for medications by name or by active ingredients. It provides 2 tools:

*get_medication_by_name*: 
<pre>
    Searches for medications by name.
    Arguments:
        MedicationSearchArgs - Contains the query field which represents the medication name to search for, and limit field which represents the maximum number of results to return.
    Returned data:
        The list of medications matching the search query, alongside all available data about them.
</pre>
*find_medications_by_ingredient*:
<pre>
    Searches for medications by active ingredient.
    Arguments:
        IngredientSearchArgs - Contains the ingredient name to search for, and limit field which represents the maximum number of results to return.
    Returned data:
        The list of medications containing the ingredient, alongside all available data about them.
</pre>

### Reservations

The reservations tool set exposes the reservation handling, reserving prescription medication from a pharmacy location, including specified quantity and hold time in minutes. It also provides tools for viewing previous reservations.

*request_reservation*: 
<pre>
    Reserves a prescription medication from a pharmacy location, including specified quantity and hold time in minutes.
    Arguments:
        ReservationRequestArgs - Contains the prescription id, quantity, location id and hold time in minutes.
    Returned data:
        Details about the reservation, including the reservation id, quantity, location id, expiration time and status.
</pre>
*get_reservation*:
<pre>
    Gets a reservation by id.
    Arguments:
        GetByIDRequest - Contains the reservation id.
    Returned data:
        Details about the reservation, including the reservation id, quantity, location id, expiration time and status.
</pre>
### Tickets

The tickets tool set exposes the creation and retrival of support tickets. It provides 2 tools:

*create_support_ticket*: 
<pre>
    Creates a new support ticket.
    Arguments:
        TicketRequest - Contains the ticket topic, details and user id.
    Returned data:
        The ticket ID and status.
</pre>
*get_ticket*:
<pre>
    Gets a ticket by id.
    Arguments:
        GetByIDRequest - Contains the ticket id.
    Returned data:
        All the information about the ticket, status, topic, details and user id.
</pre>

### Output schema

All tools return a *CallOutput* object, with the following schema:

```json
{
    "status": "success" | "error",
    "data": Dict[str, Union[Dict[str, str], List[Dict[str, str]], str]]
}
```
### Error schema

On foreseeable errors, the tool returns a *CallOutput* object with the following schema:

```json
{
    "status": "error",
    "message": str
}
```

The tool do not raise exception as part of flow control, but rather return the error as a *CallOutput* object with the status set to "error" and the error message in the data field, to notify the agent of the error. Due to the construction of the *ResponseProvider*, the agent can try and overcome these errors by trying another tool call without prompting the user to take action. 

Some exceptions that may rise due to unforeseen errors are not caught nor handled by the tool, and are instead propagated upwards.

### Tools mapping

The tools are mapped to their functions in the `TOOL_FUNCS` dictionary in the `backend/model/tool_manager.py` file. The dictionary is a mapping of tool names to functions and argument types. The tool schemas are defined in the `backend/model/openai/tool_schema.py` file, as they are consturcted according to the OpenAI tool schema format.
