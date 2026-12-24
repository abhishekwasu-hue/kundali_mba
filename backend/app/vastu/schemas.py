"""Request bodies of the Vastu routes. The plan is also the plan facts of engine.vastu (docs/modules/vastu.md)."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from engine.vastu import geometry

PropertyType = Literal["house", "flat", "plot", "shop", "office", "factory"]
Direction = Literal["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
RoomType = Literal[
    "entrance", "kitchen", "puja", "master_bedroom", "bedroom", "toilet", "bathroom", "living", "dining", "store",
    "staircase", "overhead_tank", "underground_tank", "septic_tank", "balcony", "open_space", "parking", "study",
    "guest_room", "utensil_store", "treasury",
]  # fmt: skip
Obstruction = Literal["tree", "road", "corner", "well", "pillar", "temple", "water_drain", "mud", "crossroad"]
DoorFault = Literal[
    "self_opening", "self_closing", "too_large", "too_low", "door_over_door", "narrow", "not_closing", "crooked",
    "bent_in", "bent_out", "centre",
]  # fmt: skip
Species = Literal["peepal", "banyan", "udumbara", "plaksha", "thorny", "milky", "fruit"]
Coordinate = Annotated[float, Field(ge=-100_000, le=100_000, allow_inf_nan=False)]
Point = tuple[Coordinate, Coordinate]
Polygon = Annotated[list[Point], Field(min_length=3, max_length=60)]
Unit = Literal["ft", "m"]
SiteTest = Literal["pit_refill", "pit_water", "lamp", "flower", "soil_colour", "soil_smell"]
Floor = Annotated[int, Field(ge=-5, le=100)]
PlanFloor = Annotated[int, Field(ge=0, le=5)]  # the floors the app draws


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PropertyIn(Strict):
    type: PropertyType
    name: str = Field(min_length=1, max_length=100)
    address: str = Field("", max_length=300)
    place_name: str = Field("", max_length=200)
    latitude: float | None = Field(None, ge=-66.5, le=66.5)
    longitude: float | None = Field(None, ge=-180, le=180)
    owner_profile_id: str | None = Field(None, max_length=32)
    spouse_profile_id: str | None = Field(None, max_length=32)
    year: int | None = Field(None, ge=1700, le=2200)
    floor: Floor | None = None
    entrance_facing: Direction | None = None


class NewPropertyIn(PropertyIn):
    consent: bool = False  # needed with the first property


class Room(Strict):
    type: RoomType
    polygon: Polygon


class Spot(Strict):
    point: Point


class Tree(Spot):
    species: Species


class Plan(Strict):
    units: Unit = "ft"
    north_deg: float | None = Field(None, ge=0, lt=360)
    outline: list[Point] | None = Field(None, max_length=60)  # empty while nothing is drawn
    rooms: list[Room] | None = Field(None, max_length=40)
    entrance: Spot | None = None
    obstructions: list[Obstruction] | None = Field(None, max_length=20)
    door_faults: list[DoorFault] | None = Field(None, max_length=20)
    water: list[Spot] | None = Field(None, max_length=10)
    trees: list[Tree] | None = Field(None, max_length=40)
    slope_down: Literal["N", "NE", "E", "SE", "S", "SW", "W", "NW", "level"] | None = None
    site_tests: dict[SiteTest, Annotated[str, Field(max_length=20)]] | None = None
    entrance_obstruction_distance: float | None = Field(None, ge=0, le=100_000)
    building_height: float | None = Field(None, gt=0, le=10_000)

    @field_validator("outline")
    @classmethod
    def a_shape_or_nothing(cls, value):
        if value and len(value) < 3:
            raise ValueError("an outline has at least three corners")
        points = geometry.clean(value or [])
        if len(points) > 3 and not geometry.is_simple(points):
            raise ValueError("the sides of an outline must not cross")
        return value


class PlanIn(Strict):
    version: int = Field(ge=0)  # the version the change was made on; 0 for a first drawing
    plan: Plan


class Reading(Strict):
    heading: float = Field(ge=0, le=360)
    accuracy: float | None = Field(None, ge=0, le=360)


class CompassIn(Strict):
    readings: list[Reading] = Field(min_length=1, max_length=20)


class AyadiIn(Strict):
    length: float = Field(gt=0, le=100_000, allow_inf_nan=False)
    breadth: float = Field(gt=0, le=100_000, allow_inf_nan=False)
    unit: Literal["hasta", "prajapatya", "dhanurmushti", "dhanurgraha", "ft", "m"] = "hasta"
    nakshatra: int | None = Field(None, ge=1, le=27)  # 1 = Ashwini; or take it from `profile_id`
    profile_id: str | None = Field(None, max_length=32)
    spouse_profile_id: str | None = Field(None, max_length=32)


class MuhurtaIn(Strict):
    kind: Literal["bhoomi_puja", "door_fixing", "griha_pravesh", "griha_pravesh_renovation"]
    start: date = Field(alias="from")
    end: date = Field(alias="to")
    utc_offset_minutes: float | None = Field(None, ge=-840, le=900)


class ShareIn(Strict):
    session_id: str = Field(min_length=1, max_length=32)
    consent: bool = False


class NotesIn(Strict):
    text: str = Field(min_length=1, max_length=4000)
