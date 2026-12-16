from typing import Annotated, Optional

from bson import ObjectId
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

PyObjectId = Annotated[str, BeforeValidator(str)]

class Assignment(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    project_id: PyObjectId
    employee_id: PyObjectId
    project_role: str
    allocation: int = Field(default=0, ge=0, le=100)
    reason: Optional[str] = None

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
    )
