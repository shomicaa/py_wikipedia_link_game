import aiosqlite


class DatabaseEngine:

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn: aiosqlite.Connection | None = None

    async def connect(self):
        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._create_tables()

    async def _create_tables(self):
        await self._conn.execute("""
            CREATE TABLE IF NOT EXISTS games (
                id          TEXT PRIMARY KEY,
                created_at  TEXT NOT NULL,
                starting_url TEXT NOT NULL,
                goal_url    TEXT NOT NULL,
                step_count  INTEGER NOT NULL DEFAULT 0,
                complete    INTEGER NOT NULL DEFAULT 0
            )
        """)
        await self._conn.execute("""
            CREATE TABLE IF NOT EXISTS steps (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                game_id     TEXT NOT NULL REFERENCES games(id),
                link        TEXT NOT NULL,
                page_name   TEXT NOT NULL,
                step_order  INTEGER NOT NULL
            )
        """)
        await self._conn.commit()

    async def create_game(self, game: dict) -> dict:
        await self._conn.execute(
            "INSERT INTO games (id, created_at, starting_url, goal_url, step_count, complete) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                game["id"],
                str(game["created_at"]),
                game["starting_url"],
                game["goal_url"],
                game["step_count"],
                int(game["complete"]),
            ),
        )
        await self._conn.commit()
        return game

    async def get_game(self, game_id: str) -> dict | None:
        cursor = await self._conn.execute(
            "SELECT * FROM games WHERE id = ?", (game_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None

        game = dict(row)
        game["complete"] = bool(game["complete"])

        cursor = await self._conn.execute(
            "SELECT link, page_name FROM steps WHERE game_id = ? ORDER BY step_order",
            (game_id,),
        )
        game["steps"] = [dict(s) for s in await cursor.fetchall()]
        return game

    async def update_game(self, game_id: str, update: dict) -> dict | None:
        await self._conn.execute(
            "UPDATE games SET step_count = ?, complete = ? WHERE id = ?",
            (update["step_count"], int(update["complete"]), game_id),
        )
        await self._conn.execute(
            "DELETE FROM steps WHERE game_id = ?", (game_id,)
        )
        for i, step in enumerate(update["steps"]):
            await self._conn.execute(
                "INSERT INTO steps (game_id, link, page_name, step_order) VALUES (?, ?, ?, ?)",
                (game_id, step["link"], step["page_name"], i),
            )
        await self._conn.commit()
        return await self.get_game(game_id)

    async def list_games(self) -> list[dict]:
        cursor = await self._conn.execute(
            "SELECT id, created_at, starting_url, goal_url, step_count, complete "
            "FROM games ORDER BY created_at DESC"
        )
        rows = await cursor.fetchall()
        return [{**dict(r), "complete": bool(dict(r)["complete"])} for r in rows]

    async def close(self):
        if self._conn:
            await self._conn.close()
