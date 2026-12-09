from datetime import date
from typing import Annotated, Optional

from bson import ObjectId
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

PyObjectId = Annotated[str, BeforeValidator(str)]

class Project(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    client: str
    name: str
    requirement: str
    start_date: Optional[date] = None
    status: str = "active"

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
    )
