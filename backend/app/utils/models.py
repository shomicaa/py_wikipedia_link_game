from pydantic import BaseModel, Field
from datetime import datetime


class Reference(BaseModel):
    link: str
    page_name: str


class Game(BaseModel):
    id: str
    created_at: datetime
    starting_url: str
    goal_url: str
    step_count: int = 0
    steps: list[Reference] = Field(default_factory=list)
    complete: bool = False
