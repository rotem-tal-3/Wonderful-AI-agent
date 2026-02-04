"""
This module exposes functions to interact with the database and to acquire 
information about the inventory at locations.

Functions:
    list_locations: Lists all locations.
    check_inventory: Checks the inventory at a location for a specific medication.
"""
from typing import Any
from dataclasses import asdict
from backend.db.database_connection import DatabaseConnection
from backend.tools.schemas import ListLocationsRequest, InventoryRequest
from backend.tools.models import InventoryStatus, CallOutput
from db.queries import *
from backend.db.db_models import LocationEntry, InventoryEntry
from backend.tools.error_dict_factory import *


def list_locations(_: ListLocationsRequest,
                   conn: DatabaseConnection) -> CallOutput:
    """
    Lists all locations.

    :param _: The arguments for the list locations request, currently no arguments may be given.
    :param conn: The database connection.
    :return: A dictionary containing the entry 'locations' with a list of locations.
    """
    cursor = conn.cursor()
    rows = cursor.execute(GET_LOCATIONS).fetchall()
    for r in rows:
        r["aliases"] = r["aliases"].split("|")
    return CallOutput(status="success",
                      data={"locations": [LocationEntry(**r).model_dump() for r in rows]})


def check_inventory(args: InventoryRequest,
                    conn: DatabaseConnection) -> CallOutput:
    """
    Checks the inventory at a location for a specific medication.

    :param args: The arguments for the check inventory request.
    :param conn: The database connection.
    :return: A dictionary containing the entry 'inventory' with the inventory status.
    """
    medication_id = args.medication_id
    if medication_id is None:
        return error_output_with_message("medication_id is required")
    cursor = conn.cursor()
    loc = cursor.execute(GET_LOCATION_BY_ID, (args.location_id,)).fetchone()
    if not loc:
        return error_output_with_message(f"Location with id {args.location_id} not found")

    inv_entry = cursor.execute(GET_INVENTORY_BY_LOCATION_AND_MEDICATION,
                               (args.location_id, medication_id)).fetchone()

    if not inv_entry:
        return error_output_with_message(
            f"Inventory record not found for location {args.location_id} and "
            f"medication {medication_id}")
    inv = InventoryEntry(location_id=args.location_id, medication_id=medication_id,
                         on_hand=inv_entry["on_hand"], reserved=inv_entry["reserved"])
    available = inv.on_hand - inv.reserved
    return CallOutput(status="success",
                      data={"inventory": asdict(InventoryStatus(location_id=args.location_id,
                                                                medication_id=medication_id,
                                                                on_hand=inv.on_hand,
                                                                reserved=inv.reserved,
                                                                available=available,
                                                                in_stock=available > 0))})
