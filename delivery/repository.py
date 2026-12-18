import json
from dataclasses import asdict
from pathlib import Path

from delivery.models import Order


class Repository:
    def __init__(self, path: str) -> None:
        self.path = Path(path)

    def load(self) -> list[Order]:
        if not self.path.exists():
            return []
        return [Order(**row) for row in json.loads(self.path.read_text("utf-8"))]

    def save(self, rows: list[Order]) -> None:
        self.path.write_text(
            json.dumps([asdict(row) for row in rows], ensure_ascii=False), "utf-8"
        )
