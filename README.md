# ДоставкаПро — курьерская доставка

Python 3.12, Flask, JSON, pytest, Playwright, Ruff, Radon.

## Запуск (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
python app.py
```

Открыть http://127.0.0.1:8000. Транспорт Bike/Car/Van/Truck: до 5/30/300/1500 кг,
до 30/100/300/500 км, 100/200/350/600 тенге за километр. Скидка 10% от 20 км.
Работа 08–20. Пересечение активных окон одного транспорта запрещено, соседние
окна разрешены.

## Проверки

```powershell
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
python scripts/install_hooks.py
```

## Архитектура и защита

v1: функция create длиннее 50 строк, четыре ветки по видам транспорта, повтор
проверки веса и расстояния, магические числа, изменяемый аргумент в unused, голый
except, файлы без with, нет типов, глобальный путь к файлу, print в бизнес-логике.
v2: dataclass Vehicle/OrderRequest/Order, словарь VEHICLES вместо if/elif,
валидация отдельно, Repository отвечает за JSON, DeliveryService — за бизнес-логику,
make_handler — за HTTP. Старый интерфейс create/cancel/load сохранён для тестов.
Для учебного однопроцессного сервера JSON достаточно; для production нужна БД
и транзакции.

## Quality Gate

Хук `hooks/pre-commit` запускает `ruff check`, `ruff format --check` и pytest без
E2E. Установка: `python scripts/install_hooks.py`. Те же проверки выполняет
GitHub Actions (`.github/workflows/quality.yml`) на каждый push и Pull Request.
Для демонстрации хука добавьте в app.py `import unknown_unused`, попробуйте
сделать коммит, покажите отказ, затем удалите строку.

## Vercel (демонстрационный режим)

После публикации всех PR импортируйте репозиторий в Vercel: Add New → Project → Import.
Framework Preset: Other, Root Directory: корень проекта, Deploy. Адаптер Flask находится
в api/index.py. На Vercel JSON хранится в /tmp: данные временные, не гарантируется
сохранение между запросами к разным экземплярам. Для постоянного хранения и защиты
от конкурентных заказов необходима внешняя транзакционная БД. Локально JSON
сохраняется на диске. Деплой не проверен в облаке.

## Личный кабинет

Публичная главная страница, регистрация, вход и личные заказы. Запуск: `python app.py`.
Окно доставки выбирается из допустимых интервалов. Локально аккаунты сохраняются
в SQLite, пароли хешируются. На Vercel файловое хранилище в /tmp временное: для
постоянных аккаунтов и заказов нужна внешняя БД; задайте SECRET_KEY в настройках
окружения. Это демонстрационная версия, не production. После публикации предыдущих
PR создайте Issue и PR feature/portal → main.

## Метрики качества кода: v1 / v2

| Метрика | Было (v1) | Стало (v2) |
|---|---:|---:|
| Нарушения Ruff (E, F, I, UP, B, SIM, C90) | 13 | 0 |
| Максимальная сложность Radon | 38 | 5 |
| Количество модулей | 1 | 9 |
| Модульные тесты pytest | 0 | 57 |
| E2E-тесты Playwright | 0 | 2 |
| Quality Gate | Нет | Есть |

Замер: `git worktree add --detach ../legacy-v1 v1`, затем
`python scripts/metrics.py ../legacy-v1` и `python scripts/metrics.py .`
(вывод: нарушения Ruff, максимальная сложность, число модулей).

### Результаты рефакторинга

- Устранены все нарушения Ruff, `ruff check` и `ruff format --check` проходят чисто.
- Максимальная цикломатическая сложность снижена с 38 до 5.
- Монолит разделён на логические модули: модели, константы, валидация, хранение,
  сервис, HTTP-слой, аккаунты.
- Четыре ветки if/elif заменены словарём `VEHICLES`, магические числа вынесены
  в `delivery/constants.py`.
- Добавлено автоматическое тестирование, настроен автоматический контроль качества.
