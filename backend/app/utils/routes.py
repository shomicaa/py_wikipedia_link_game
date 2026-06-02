from fastapi import APIRouter
from utils.services import scrape_web_page, create_game, advance_game

from utils.config import config

api = APIRouter()

@api.get("/scrape-page")
def get_page_links(topic: str):
    references = scrape_web_page(base_url=config.base_url, topic=topic)
    return references

@api.post("start_game")
def start_game(starting_url, goal_url):
    game = create_game(starting_url, goal_url)
    return game

@api.patch("update_game")
def update_game(next_step):
    game = advance_game(next_step)
    return game
