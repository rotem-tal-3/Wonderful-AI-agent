"""
This module exposes functions to interact with the database and to acquire 
information about medications and ingredients.

Functions:
    get_medication_by_name: Returns a list of medications that match a given query.
    find_medications_by_ingredient: Returns a list of medications that contain a given ingredient.
"""
from typing import Any
from dataclasses import asdict
from backend.db.database_connection import DatabaseConnection
from db.queries import *
from backend.tools.models import *
from backend.tools.schemas import *
from backend.tools.error_dict_factory import *
from backend.db.db_models import MedicationEntry, IngredientEntry


def get_medication_by_name(args: MedicationSearchArgs, conn: DatabaseConnection) -> CallOutput:
    """
    Returns a list of medications that match a given query.
    Arguments expected in the given args:
        query: str = The medication name to search for
        limit: int = Max results to return

    :param conn: Database connection.
    :param args: Arguments needed for the call.
    :return: Dictionary of results.
    """
    query = args.query.strip()
    limit = args.limit
    if not query:
        return error_output_with_message("query is required")
    like = f"%{query}%"
    cursor = conn.cursor()
    rows = cursor.execute(GET_MEDICATION_BY_NAME,
                          (like, like, like, like, like, limit)).fetchall()
    matches = [asdict(_medication_from_row(r)) for r in rows]
    if len(matches) == 0:
        return error_output_with_message(f"Medication with name {query} not found")
    return CallOutput(status="success", data={"matches": matches})


def find_medications_by_ingredient(args: IngredientSearchArgs,
                                   conn: DatabaseConnection) -> CallOutput:
    """
    :param conn: Database connection.
    :param args: Arguments needed for the call.
    :return: Dictionary of results.
    """
    name = args.ingredient_name.strip()
    limit = args.limit
    if not name:
        return error_output_with_message("ingredient_name is required")
    cursor = conn.cursor()
    ing_entry = cursor.execute(GET_INGREDIENT_BY_NAME,
                               (name, name)).fetchone()
    if not ing_entry:
        return error_output_with_message(f"Ingredient with name {name} not found")
    ing = IngredientEntry(**ing_entry)
    rows = cursor.execute(GET_MEDICATION_BY_INGREDIENT,
                          (ing.id, limit)).fetchall()

    matches = [asdict(_medication_from_row(r)) for r in rows]

    if not matches:
        return error_output_with_message(f"Medication with ingredient {name} not found")

    return CallOutput(status="success", data={"ingredient": ing.name, "matches": matches})


def _medication_from_row(r: Dict[str, Any]) -> Medication:
    """
    :param r: Row in the Medication table.
    :return: A medication object created with the given row r.
    """
    active_ing = r.get("active_ingredients").split("|") if r.get("active_ingredients") else []
    medication = MedicationEntry(**r)
    return Medication(medication_id=medication.id, brand_name=medication.brand_name,
                      generic_name=medication.generic_name, instructions=medication.instructions,
                      form=medication.form, strength=medication.strength, info_leaflet_url=
                      medication.info_leaflet_url,
                      prescription_required=bool(medication.prescription_required),
                      active_ingredients=active_ing)
