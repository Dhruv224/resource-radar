import json
from typing import Any, List, Union

from pydantic import BaseModel

def to_json(data: Union[BaseModel, dict, List[Union[BaseModel, dict]], None]) -> str:
    """Serialize a repository result (a Pydantic model, a dict, a list of
    either, or None) into a JSON string suitable for tool output."""
    if data is None:
        return json.dumps(None)
    if isinstance(data, list):
        items = [item.model_dump(mode="json") if isinstance(item, BaseModel) else item for item in data]
        return json.dumps(items, default=str)
    if isinstance(data, BaseModel):
        return json.dumps(data.model_dump(mode="json"), default=str)
    return json.dumps(data, default=str)
