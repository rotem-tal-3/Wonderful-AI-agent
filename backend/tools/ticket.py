"""
This module exposes functions required for handling support tickets creation and retrieval.

Functions:
    create_support_ticket: Creates a new support ticket.
    get_ticket: Retrieves a support ticket by id.
"""

from backend.db.database_connection import DatabaseConnection
import uuid
from db.queries import POST_TICKET, GET_USER_BY_ID, GET_TICKET_BY_ID
from backend.tools.schemas import TicketRequest, GetByIDRequest
from backend.tools.error_dict_factory import *
from backend.tools.models import CallOutput


def create_support_ticket(args: TicketRequest, conn: DatabaseConnection) -> CallOutput:
    topic = args.topic
    details = (args.details or "").strip()
    user_id = args.user_id
    if not topic or not details:
        return error_output_with_message("topic and details are required")

    ticket_id = str(uuid.uuid4()).replace('-', '')[:8].upper()
    try:
        cursor = conn.cursor()
        if user_id is not None:
            u = cursor.execute(GET_USER_BY_ID, (user_id,)).fetchone()
            if not u:
                return error_output_with_message(f"User with id {user_id} not found")
        cursor.execute(POST_TICKET, (ticket_id, user_id, topic, details))
        conn.commit()
        return CallOutput(status="success", data={"ticket_id": ticket_id, "ticket_status": "open"})

    except Exception as e:
        conn.rollback()
        return error_output_with_message(str(e))


def get_ticket(args: GetByIDRequest, conn: DatabaseConnection) -> CallOutput:
    ticket_id = args.id
    if not ticket_id:
        return error_output_with_message("id is required")

    cursor = conn.cursor()
    row = cursor.execute(GET_TICKET_BY_ID, (ticket_id,)).fetchone()
    if not row:
        return error_output_with_message(f"Ticket with id {ticket_id} not found")
    return CallOutput(status="success", data={"ticket": row})
