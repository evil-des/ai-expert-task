# Telegram registration funnel

Локальная воронка на `aiogram`, FastAPI, PostgreSQL и Redis. Бот работает через long polling, поэтому публичный сервер не нужен. Mini App получает временный HTTPS-адрес от Cloudflare Quick Tunnel.

## Архитектура

Проект — модульный монолит: один deployable FastAPI/бот-проект и явные границы доменного модуля.

```text
app/
  core/                 # конфигурация, SQLAlchemy, Telegram Mini App security
  funnel/               # bounded context воронки
    models.py           # модели пользователей и отложенных сообщений
    repositories/       # только SQLAlchemy-запросы
    services/           # use cases регистрации и доставки
    dependencies/       # DI для FastAPI
    telegram/           # aiogram-адаптер
  dashboard/            # отдельный read-модуль статистики
    repositories/       # запросы к данным воронки для отчётов
    services/           # use case формирования снимка статистики
    routes/v1/          # HTTP-адаптер дашборда
    presentation/       # статические ресурсы Mini App
  main.py               # composition root FastAPI
  bot.py                # composition root aiogram/worker
```

`funnel` владеет моделями и командами регистрации; `dashboard` — отдельный read-модуль, который читает данные воронки для статистики. `core` не содержит бизнес-логики. При появлении новых bounded contexts они добавляются рядом с этими модулями, без общих root-level services или repositories.

Отложенные сообщения выполняются через Taskiq: `scheduler` сохраняет задержки в Redis и передаёт готовые задачи сервису `worker`. Статус доставки остаётся в PostgreSQL; повторная доставка и восстановление зависших задач обрабатываются тем же worker-ом.

## Подготовка

1. Создайте бота через BotFather и скопируйте `.env.example` в `.env`.
2. Укажите `BOT_TOKEN` и через запятую `ADMIN_IDS` — Telegram ID администраторов.
3. При необходимости измените тексты или задержки в `app/funnel/configs/funnel.yaml` (рядом оставлен пример-конфиг).
4. Установите Docker Desktop. Других локальных зависимостей не требуется.

## Запуск

```sh
make up
```

При первом запуске образ будет собран с зависимостями из `uv.lock`. Последующие `make up` не пересобирают его: исходный код примонтирован в контейнеры. Для изменения зависимостей выполните `make build`.

После запуска отправьте `/start` боту, передайте контакт и проверьте два сообщения. Администратор открывает статистику командой `/dashboard`.

Cloudflare выдаёт новый адрес `trycloudflare.com` при каждом `make up`; скрипт автоматически обновляет значение `WEBAPP_URL` в `.env` и перезапускает бота.

## Команды

```sh
make build  # пересобрать образ после изменения зависимостей
make up     # запустить БД, web, tunnel и bot
make down   # остановить сервисы
make logs   # смотреть журналы
make test   # запустить тесты в контейнере
make lint   # запустить Ruff
```

`GET /health` доступен внутри compose для healthcheck. `GET /api/v1/dashboard` проверяет Telegram `initData` и допускает только ID из `ADMIN_IDS`; телефоны в интерфейсе маскируются.
