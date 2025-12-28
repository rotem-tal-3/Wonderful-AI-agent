"""
This module exposes the argument schemas for the tool calls as pydantic models.

Classes:
    AppRequestArgsBaseModel: Base model for all tool arguments.
    MedicationSearchArgs: Base model for medication search arguments.
    IngredientSearchArgs: Base model for ingredient search arguments.
    InventoryRequest: Base model for inventory request arguments.
    ListLocationsRequest: Base model for list locations request arguments.
    ReservationRequestArgs: Base model for reservation request arguments.
    TicketRequest: Base model for ticket request arguments.
    GetByIDRequest: Base model for get by ID request arguments.
"""
from pydantic import BaseModel, Field
from typing import Optional


class AppRequestArgsBaseModel(BaseModel):
    """
    App-wide base model, used for encapsulation.
    """
    ...


class MedicationSearchArgs(AppRequestArgsBaseModel):
    """
    Base model for medication search arguments.
    """
    query: str = Field(..., description="The medication name to search for")
    limit: int = Field(default=5, ge=1, le=50, description="Max results to return")


class IngredientSearchArgs(AppRequestArgsBaseModel):
    """
    Base model for ingredient search arguments.
    """
    ingredient_name: str = Field(..., description="The ingredient name to search for")
    limit: int = Field(default=10, ge=1, le=50, description="Max results to return")


class InventoryRequest(AppRequestArgsBaseModel):
    """
    Base model for inventory request arguments.
    """
    medication_id: int = Field(..., description="The unique ID of the medication.")
    location_id: int = Field(default=1, description="The ID of the pharmacy location.")


class ListLocationsRequest(AppRequestArgsBaseModel):
    """
    Base model for list locations request arguments.
    Empty for now, but having a schema allows for future filters (e.g., by city)
    """
    ...


class ReservationRequestArgs(AppRequestArgsBaseModel):
    """
    Base model for reservation request arguments.
    """
    prescription_id: int = Field(..., description="The unique ID of the prescription.")
    quantity: int = Field(..., description="The quantity of the medication.")
    location_id: int = Field(..., description="The ID of the pharmacy location.")
    hold_time_in_minutes: int = Field(default=120,
                                      description="The number of minutes to hold the reservation.")


class TicketRequest(AppRequestArgsBaseModel):
    """
    Base model for ticket request arguments.
    """
    topic: str = Field(..., description="The topic of the ticket")
    details: str = Field(..., description="The details of the ticket")
    user_id: Optional[int] = Field(default=None, description="The ID of the user")


class GetByIDRequest(AppRequestArgsBaseModel):
    """
    Arguments for retrieving an entity by ID.
    """
    id: str = Field(..., description="The ID of the entity to retrieve")
