from bs4 import BeautifulSoup
import requests
from utils.models import Reference, Game

def get_pagename_from_url(base_url:str) -> str:
    last_path = base_url.split('/')[-1]
    pagename = last_path.replace('_', " ")
    return pagename

def scrape_web_page(base_url:str, topic:str) -> list[Reference]:
    url = f"{base_url}/{topic}"
    headers = {"User-Agent": "Mozilla/5.0"}
    soup = BeautifulSoup(requests.get(url, headers=headers).content, "html.parser")
    
    references = []
    for a in soup.select("p a[href^='/wiki/']"):
        ref = Reference(link=a.text, page_name=get_pagename_from_url(a.text))
        references.append(ref)

    return references[:16]

def create_game(starting_url, goal_url) -> Game:
    game = Game(starting_url=starting_url, goal_url = goal_url)
    return game

def advance_game(next_step: str, game: Game) -> Game:
    game.step_count = game.step_count + 1
    game.steps.append(next_step)

    if game.end_url == next_step:
        game.complete = True
    
    return game
