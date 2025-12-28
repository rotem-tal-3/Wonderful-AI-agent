"""
This module exposes the output models for different tool calls.

Classes:
    CallOutput: Class that represents the output of a tool call.
    Medication: Class that represents a medication.
    Location: Class that represents a location.
    InventoryStatus: Class that represents the inventory status.
    Reservation: Class that represents a reservation.
"""
from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class CallOutput:
    """
    Base model for tool call output.
    """
    status: str
    data: Dict[str, Any]


@dataclass
class Medication:
    """
    Base model for medication.
    """
    medication_id: int
    brand_name: str
    generic_name: str
    form: str
    strength: str
    instructions: str
    prescription_required: bool
    info_leaflet_url: str
    active_ingredients: List[str]


@dataclass
class Location:
    """
    Base model for location.
    """
    location_id: int
    name: str
    city: str


@dataclass
class InventoryStatus:
    """
    Base model for inventory status.
    """
    location_id: int
    medication_id: int
    on_hand: int
    reserved: int
    available: int
    in_stock: bool


@dataclass
class Reservation:
    """
    Base model for reservation.
    """
    id: str
    location_id: int
    medication_id: int
    prescription_id: int
    quantity: int
    status: str
    expires_at: str
