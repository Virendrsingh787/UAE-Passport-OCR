
from pydantic import BaseModel
from typing import Optional


class PassportSchema(BaseModel):
    document_type: Optional[str] = None
    name: Optional[str] = None
    passport_number: Optional[str] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    place_of_birth: Optional[str] = None
    date_of_issue: Optional[str] = None
    date_of_expiry: Optional[str] = None
    issuing_authority: Optional[str] = None
