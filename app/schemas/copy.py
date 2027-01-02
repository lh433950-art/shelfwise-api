from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.copy import CopyStatus


class CopyCreate(BaseModel):
    barcode: str | None = Field(default=None, max_length=64)
    condition: str = Field(default="good", min_length=2, max_length=50)
    status: CopyStatus = Field(default=CopyStatus.AVAILABLE)

    @field_validator("barcode")
    @classmethod
    def normalize_barcode(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().upper()
        if not cleaned:
            return None
        if len(cleaned) < 3:
            raise ValueError("Barcode must be at least 3 characters.")
        return cleaned

    @field_validator("condition")
    @classmethod
    def normalize_condition(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if len(cleaned) < 2:
            raise ValueError("Condition must be at least 2 characters.")
        return cleaned


class CopyUpdate(BaseModel):
    condition: str | None = Field(default=None, min_length=2, max_length=50)
    status: CopyStatus | None = None

    @field_validator("condition")
    @classmethod
    def normalize_condition(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        if len(cleaned) < 2:
            raise ValueError("Condition must be at least 2 characters.")
        return cleaned


class CopyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    barcode: str
    condition: str
    status: CopyStatus
