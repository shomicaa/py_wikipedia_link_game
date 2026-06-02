from pydantic import BaseModel

class Reference(BaseModel):
    link: str
    page_name: str

class Game(BaseModel):
    starting_url: str
    end_url: str
    step_count: int = 0
    steps : list[str] = None
    complete = bool = False
