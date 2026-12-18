import sqlite3
from contextlib import closing

from werkzeug.security import check_password_hash, generate_password_hash


class Accounts:
    def __init__(self, path: str) -> None:
        self.path = path

    def connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path)
        db.execute(
            "CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, password TEXT)"
        )
        return db

    def register(self, email: str, password: str) -> None:
        if "@" not in email or len(password) < 8:
            raise ValueError("Введите email и пароль от 8 символов")
        with closing(self.connect()) as db, db:
            try:
                db.execute(
                    "INSERT INTO users VALUES (?, ?)",
                    (email, generate_password_hash(password)),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError("Этот email уже зарегистрирован") from exc

    def verify(self, email: str, password: str) -> bool:
        with closing(self.connect()) as db:
            row = db.execute(
                "SELECT password FROM users WHERE email = ?", (email,)
            ).fetchone()
        return bool(row and check_password_hash(row[0], password))
