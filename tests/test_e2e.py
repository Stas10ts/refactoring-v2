import os
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture
def browser_page(tmp_path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    env = os.environ | {"PORT": str(port), "ORDERS_FILE": str(tmp_path / "data.json")}
    process = subprocess.Popen([sys.executable, "app.py"], env=env)
    try:
        for _ in range(100):
            try:
                with urlopen(url, timeout=1):
                    break
            except OSError:
                time.sleep(0.05)
        else:
            pytest.fail("Server did not start")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.goto(url)
            yield page
            browser.close()
    finally:
        process.terminate()
        process.wait(timeout=5)


def fill(page):
    page.get_by_text("Регистрация", exact=True).click()
    page.locator('[name="email"]').fill("alex@example.com")
    page.locator('[name="password"]').fill("password123")
    page.get_by_text("Зарегистрироваться", exact=True).click()
    page.get_by_text("Выйти", exact=True).wait_for()
    page.locator('[name="day"]').fill("2027-01-01")


@pytest.mark.e2e
def test_create_and_cancel(browser_page):
    fill(browser_page)
    browser_page.get_by_text("Заказать", exact=True).click()
    expect(browser_page.locator("#message")).to_contain_text("500")
    browser_page.get_by_text("Отменить", exact=True).click()
    expect(browser_page.locator("#items")).to_contain_text("Отменён")


@pytest.mark.e2e
def test_invalid_time(browser_page):
    fill(browser_page)
    browser_page.locator('[name="start"]').select_option("19")
    expect(browser_page.locator('[name="hours"] option')).to_have_count(1)
