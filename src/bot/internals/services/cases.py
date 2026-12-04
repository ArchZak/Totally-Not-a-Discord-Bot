"""Durable moderation records. A custom store implements the same four operations."""

import os
import sqlite3
from contextlib import closing, contextmanager
from functools import lru_cache
from importlib import import_module
from pathlib import Path
from typing import Protocol


class CaseStore(Protocol):
    def create(self, record: dict) -> None: ...
    def get(self, guild: str, case_id: str) -> dict: ...
    def history(self, guild: str, member: str, limit: int) -> list[dict]: ...
    def transition(
        self, guild: str, case_id: str, field: str, before: str, after: str
    ) -> bool: ...


class SQLiteCases:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS cases (
                case_id TEXT PRIMARY KEY, guild TEXT NOT NULL, member TEXT NOT NULL,
                action TEXT NOT NULL, reason TEXT NOT NULL, created TEXT NOT NULL,
                action_status TEXT NOT NULL, dm_status TEXT NOT NULL, detail TEXT NOT NULL)""")
            db.execute(
                "CREATE INDEX IF NOT EXISTS member_history ON cases(guild, member, created DESC)"
            )

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.row_factory = sqlite3.Row
            yield db

    def create(self, record: dict) -> None:
        with self.connect() as db:
            db.execute(
                """INSERT INTO cases VALUES (:case_id,:guild,:member,:action,:reason,
                :created,:action_status,:dm_status,:detail)""",
                record,
            )

    def get(self, guild: str, case_id: str) -> dict:
        with self.connect() as db:
            row = db.execute(
                "SELECT * FROM cases WHERE guild=? AND case_id=?", (guild, case_id)
            ).fetchone()
            if row is None:
                raise ValueError("Unknown moderation case.")
            return dict(row)

    def history(self, guild: str, member: str, limit: int) -> list[dict]:
        with self.connect() as db:
            return [
                dict(row)
                for row in db.execute(
                    "SELECT * FROM cases WHERE guild=? AND member=? ORDER BY created DESC LIMIT ?",
                    (guild, member, limit),
                )
            ]

    def transition(
        self, guild: str, case_id: str, field: str, before: str, after: str
    ) -> bool:
        if field not in {"dm_status", "action_status"}:
            raise ValueError("Invalid case status field.")
        with self.connect() as db:
            return (
                db.execute(
                    f"UPDATE cases SET {field}=? WHERE guild=? AND case_id=? AND {field}=?",
                    (after, guild, case_id, before),
                ).rowcount
                == 1
            )


@lru_cache
def case_store() -> CaseStore:
    factory = os.getenv("TNAB_CASE_STORE_FACTORY")
    if factory:
        module, name = factory.split(":")
        return getattr(import_module(module), name)()
    path = os.getenv("TNAB_CASE_DB", "~/.local/share/totally-not-a-bot/cases.sqlite3")
    return SQLiteCases(Path(path).expanduser())
