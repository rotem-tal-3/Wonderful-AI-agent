"""
This module exposes the database entries as pydantic models.

Classes:
    UserEntry: User model that reflects the users table.
    MedicationEntry: Medication model that reflects the medications table.
    IngredientEntry: Ingredient entry model that reflects the ingredients table.
    LocationEntry: Location entry model that reflects the locations table.
    InventoryEntry: Inventory entry model that reflects the inventory table.
    PrescriptionEntry: Prescription entry model that reflects the prescriptions table.
    SupportTicketEntry: SupportTicket entry model that reflects the support_tickets table.
    InventoryReservationEntry: InventoryReservation entry model that reflects the
    inventory_reservations table.
    MedicationAliasEntry: MedicationAlias entry model that reflects the medication_aliases table.
    IngredientAliasEntry: IngredientAlias entry model that reflects the ingredient_aliases table.
    LocationAliasEntry: LocationAlias entry model that reflects the location_aliases table.
"""
from pydantic import BaseModel, ConfigDict
from typing import List


class UserEntry(BaseModel):
    """
    User model that reflects the users table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    phone: str
    email: str


class MedicationEntry(BaseModel):
    """
    Medication model that reflects the medications table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    brand_name: str
    generic_name: str
    form: str
    strength: str
    instructions: str
    prescription_required: bool
    info_leaflet_url: str


class IngredientEntry(BaseModel):
    """
    Ingredient entry model that reflects the ingredients table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class LocationEntry(BaseModel):
    """
    Location entry model that reflects the locations table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    city: str
    address: str
    phone: str
    hours: str
    aliases: List[str]


class InventoryEntry(BaseModel):
    """
    Inventory entry model that reflects the inventory table.
    """
    model_config = ConfigDict(from_attributes=True)
    location_id: int
    medication_id: int
    on_hand: int
    reserved: int


class PrescriptionEntry(BaseModel):
    """
    Prescription entry model that reflects the prescriptions table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    medication_id: int
    directions: str
    prescriber_name: str
    issued_date: str
    expires_date: str
    refills_remaining: int
    status: str
    created_at: str


class SupportTicketEntry(BaseModel):
    """
    SupportTicket entry model that reflects the support_tickets table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: int
    topic: str
    details: str
    status: str
    created_at: str
    updated_at: str


class InventoryReservationEntry(BaseModel):
    """
    InventoryReservation entry model that reflects the inventory_reservations table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: str
    location_id: int
    medication_id: int
    prescription_id: int
    quantity: int
    status: str
    expires_at: str
    created_at: str


class MedicationAliasEntry(BaseModel):
    """
    MedicationAlias entry model that reflects the medication_aliases table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    medication_id: int
    alias: str
    lang: str
    is_primary: bool


class IngredientAliasEntry(BaseModel):
    """
    IngredientAlias entry model that reflects the ingredient_aliases table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    ingredient_id: int
    alias: str
    lang: str
    is_primary: bool


class LocationAliasEntry(BaseModel):
    """
    LocationAlias entry model that reflects the location_aliases table.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    location_id: int
    alias: str
    lang: str
    is_primary: bool
