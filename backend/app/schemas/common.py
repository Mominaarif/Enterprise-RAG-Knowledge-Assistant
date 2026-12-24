from typing import Annotated

from bson import ObjectId
from pydantic import BeforeValidator, Field


def validate_object_id(value):
    if isinstance(value, ObjectId):
        return str(value)

    if not ObjectId.is_valid(value):
        raise ValueError("Invalid MongoDB ObjectId")

    return str(value)


MongoId = Annotated[
    str,
    BeforeValidator(validate_object_id)
]


class MessageResponse:
    pass