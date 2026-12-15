"""Public prediction inputs for the original Ames archive."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

NEIGHBORHOODS = (
    "Blmngtn", "Blueste", "BrDale", "BrkSide", "ClearCr", "CollgCr", "Crawfor",
    "Edwards", "Gilbert", "Greens", "GrnHill", "IDOTRR", "Landmrk", "MeadowV",
    "Mitchel", "NAmes", "NPkVill", "NWAmes", "NoRidge", "NridgHt", "OldTown",
    "SWISU", "Sawyer", "SawyerW", "Somerst", "StoneBr", "Timber", "Veenker",
)
SCHEMA_VERSION = "1"


class PredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    GrLivArea: Annotated[float, Field(ge=334, le=5642, title="Above-ground living area (ft²)")]
    OverallQual: Annotated[int, Field(ge=1, le=10, title="Overall quality")]
    YearBuilt: Annotated[int, Field(ge=1872, le=2010, title="Year built")]
    BedroomAbvGr: Annotated[int, Field(ge=0, le=8, title="Above-ground bedrooms")]
    FullBath: Annotated[int, Field(ge=0, le=4, title="Full bathrooms")]
    GarageCars: Annotated[int, Field(ge=0, le=5, title="Garage capacity (cars)")]
    Neighborhood: Annotated[str, Field(title="Neighborhood")]
    LotArea: Annotated[float, Field(ge=1300, le=215245, title="Lot area (ft²)")]
    TotalBsmtSF: Annotated[float, Field(ge=0, le=6110, title="Basement area (ft²)")]

    @field_validator("Neighborhood")
    @classmethod
    def known_neighborhood(cls, value: str) -> str:
        if value not in NEIGHBORHOODS:
            raise ValueError("Choose a supported Ames neighborhood")
        return value


def input_metadata() -> dict:
    fields = PredictionInput.model_json_schema()["properties"]
    fields["Neighborhood"]["enum"] = list(NEIGHBORHOODS)
    return fields
