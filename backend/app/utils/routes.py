from fastapi import APIRouter, HTTPException, Request

from app.utils import services
from app.utils.config import config

api = APIRouter()

@api.get("/scrape-page")
def get_page_links(topic: str):
    return services.scrape_web_page(base_url=config.base_url, topic=topic)

@api.post("/start-game")
async def start_game(starting_url: str, goal_url: str, request: Request):
    db = request.app.state.db
    return await services.create_game(starting_url, goal_url, db)

@api.patch("/advance-game")
async def advance_game(game_id: str, next_link: str, request: Request):
    db = request.app.state.db
    result = await services.advance_game(game_id, next_link, db)
    if result is None:
        raise HTTPException(status_code=404, detail="Game not found")
    return result