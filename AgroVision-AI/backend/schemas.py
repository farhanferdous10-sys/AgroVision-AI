from typing import Literal
from uuid import UUID
from pydantic import BaseModel, Field


class AdvisorRequest(BaseModel):
    detection_id: UUID
    language: Literal['en', 'bn'] = 'en'
    question: str = Field(default='Explain these findings and suggest next steps.', min_length=1, max_length=1500)
