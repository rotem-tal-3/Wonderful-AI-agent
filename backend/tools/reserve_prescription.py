"""
This module exposes functions required for handling prescription medication reservations.
Functions:
    request_reservation: Requests a reservation for a prescription.
"""
import uuid
from datetime import datetime, timedelta
from dataclasses import asdict
from backend.db.database_connection import DatabaseConnection
from db.queries import *
from backend.tools.models import *
from backend.tools.schemas import *
from backend.tools.error_dict_factory import error_output_with_message
from backend.db.db_models import PrescriptionEntry, InventoryEntry


def request_reservation(args: ReservationRequestArgs, conn: DatabaseConnection) -> CallOutput:
    """
    Request a reservation for a prescription.

    :param conn: The database connection.
    :param args: Arguments needed for the call
    :return: A dictionary containing the reservation ID and expiration time.
    """
    if args.quantity <= 0:
        return error_output_with_message("quantity must be > 0")
    cursor = conn.cursor()
    try:
        conn.begin()
        prescription_entry = cursor.execute(GET_PRESCRIPTION,
                                            (args.prescription_id,)).fetchone()
        if not prescription_entry:
            return error_output_with_message(
                f"Prescription with id {args.prescription_id} not found")

        prescription = PrescriptionEntry(**prescription_entry)
        if prescription.status != "active":
            return error_output_with_message(
                f"Prescription with id {args.prescription_id} is not active")

        expires = datetime.strptime(prescription.expires_date, "%Y-%m-%d").date()
        if expires < datetime.utcnow().date():
            return error_output_with_message(
                f"Prescription with id {args.prescription_id} is expired")

        if prescription.refills_remaining <= 0:
            return error_output_with_message(
                f"Prescription with id {args.prescription_id} has no refills remaining")

        med_id = prescription.medication_id
        inv_entry = cursor.execute(GET_INVENTORY, (args.location_id, med_id)).fetchone()
        if not inv_entry:
            return error_output_with_message(
                f"Inventory row not found for location {args.location_id} and medication {med_id}")

        inv = InventoryEntry(**inv_entry, location_id=args.location_id, medication_id=med_id)
        available = inv.on_hand - inv.reserved
        if available < args.quantity:
            return error_output_with_message(
                f"Not enough inventory for location {args.location_id} and medication {med_id}")

        # Create a user friendly, shorter ID so the user could use it in the future.
        reservation_id = str(uuid.uuid4())[:8].upper()
        expires_at = (
                datetime.utcnow() + timedelta(minutes=args.hold_time_in_minutes)).strftime(
            "%Y-%m-%d %H:%M:%S")

        cursor.execute(INSERT_RESERVATION,
                       (reservation_id, args.location_id, med_id, args.prescription_id,
                        args.quantity, expires_at))
        cursor.execute(UPDATE_INVENTORY_RESERVED, (args.quantity, args.location_id, med_id))
        cursor.execute(DECREMENT_PRESCRIPTION_REFILLS, (args.prescription_id,))

    except Exception as e:
        conn.rollback()
        return error_output_with_message(str(e))
    else:
        conn.commit()
        return CallOutput(status="success", data={
            "reservation": asdict(Reservation(id=reservation_id,
                                              location_id=args.location_id,
                                              medication_id=med_id,
                                              prescription_id=args.prescription_id,
                                              quantity=args.quantity,
                                              status="active",
                                              expires_at=expires_at))})


def get_reservation(args: GetByIDRequest, conn: DatabaseConnection) -> CallOutput:
    reservation_id = args.id
    if not reservation_id:
        return error_output_with_message("id is required")

    cursor = conn.cursor()
    row = cursor.execute(GET_RESERVATION_BY_ID, (reservation_id,)).fetchone()
    if not row:
        return error_output_with_message(f"Reservation with id {reservation_id} not found")

    return CallOutput(status="success", data={"reservation": asdict(Reservation(**row))})
