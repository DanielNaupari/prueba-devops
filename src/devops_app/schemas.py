from pydantic import BaseModel, Field, field_validator


class DevOpsRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10_000)
    to: str = Field(..., min_length=1, max_length=500)
    from_: str = Field(..., alias="from", min_length=1, max_length=500)
    timeToLifeSec: int = Field(..., ge=1, le=86_400)

    model_config = {"populate_by_name": True}

    @field_validator("message", "to", "from_", mode="before")
    @classmethod
    def strip_strings(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip()
        return v


class DevOpsResponse(BaseModel):
    message: str
