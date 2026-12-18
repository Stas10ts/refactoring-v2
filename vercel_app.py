import os
import secrets
from pathlib import Path

from flask import Flask, jsonify, request, session

import app as adapter
from delivery.accounts import Accounts

if os.environ.get("VERCEL"):
    adapter.FILE = os.environ.get("ORDERS_FILE", "/tmp/delivery-orders.json")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("VERCEL")),
)
accounts = Accounts(
    os.environ.get("ACCOUNTS_FILE", str(Path(adapter.FILE).with_suffix(".sqlite3")))
)


@app.get("/")
def index():
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")


@app.get("/api/me")
def me():
    return jsonify(email=session.get("email"))


@app.post("/api/auth/<action>")
def auth(action: str):
    data = request.get_json() or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    try:
        if action == "register":
            accounts.register(email, password)
        elif action != "login" or not accounts.verify(email, password):
            return jsonify(error="Неверный email или пароль"), 400
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    session.clear()
    session["email"] = email
    return jsonify(email=email)


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/orders")
def orders():
    email = session.get("email")
    return jsonify([row for row in adapter.load() if email and row["name"] == email])


@app.post("/api/orders")
def create():
    if not session.get("email"):
        return jsonify(error="Войдите в аккаунт"), 401
    try:
        data = request.get_json()
        data["name"] = session["email"]
        return jsonify(adapter.create(data)), 201
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        return jsonify(error=str(exc)), 400


@app.post("/api/cancel")
def cancel():
    order_id = (request.get_json() or {}).get("id")
    email = session.get("email")
    if not email or not any(
        row["id"] == order_id and row["name"] == email for row in adapter.load()
    ):
        return jsonify(error="Заказ не найден"), 404
    return jsonify(adapter.cancel(order_id))
