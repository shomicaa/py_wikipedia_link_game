from bs4 import BeautifulSoup
from datetime import datetime, timezone
from urllib.parse import unquote
import uuid
import requests

from app.utils.models import Reference, Game
from app.utils.db import DatabaseEngine
from app.utils.config import config


def _get_pagename_from_url(href: str) -> str:
    last_path = href.split("/")[-1]
    return unquote(last_path).replace("_", " ")


_EXCLUDED_NAMESPACES = (
    "/wiki/File:", "/wiki/Help:", "/wiki/Wikipedia:",
    "/wiki/Special:", "/wiki/Talk:", "/wiki/Template:", "/wiki/Category:",
)


def scrape_web_page(base_url: str, topic: str) -> list[Reference]:
    url = f"{base_url}/{topic}"
    headers = {"User-Agent": "Mozilla/5.0"}
    soup = BeautifulSoup(requests.get(url, headers=headers).content, "html.parser")

    seen = set()
    references = []
    for a in soup.select("p a[href^='/wiki/']"):
        href = a.get("href")
        if not href or href in seen:
            continue
        if any(href.startswith(ns) for ns in _EXCLUDED_NAMESPACES):
            continue
        seen.add(href)
        ref = Reference(link=href, page_name=_get_pagename_from_url(href))
        references.append(ref)

    return references[:config.reference_count]


async def create_game(starting_url: str, goal_url: str, db: DatabaseEngine) -> dict:
    game = Game(
        id=str(uuid.uuid4()),
        created_at=datetime.now(timezone.utc),
        starting_url=starting_url,
        goal_url=goal_url,
    )
    return await db.create_game(game.model_dump())


async def advance_game(game_id: str, next_link: str, db: DatabaseEngine) -> dict | None:
    game_doc = await db.get_game(game_id)
    if game_doc is None:
        return None

    game = Game(**game_doc)
    next_step = Reference(link=next_link, page_name=_get_pagename_from_url(next_link))
    game.steps.append(next_step)
    game.step_count += 1

    if next_link == game.goal_url:
        game.complete = True

    update = {
        "steps": [s.model_dump() for s in game.steps],
        "step_count": game.step_count,
        "complete": game.complete,
    }
    return await db.update_game(game_id, update)
