# School Chat Telegram Bot

Anonymous school-level student chat bot built on **Pyrogram/Kurigram** with email verification (Resend), random matching, and an in-bot admin panel.

Navigation is **button-first**: use inline keyboards for menu, profile, matching, chat, and admin. Commands: `/start` and `/admin` only.

## Features

- School email verification (6-digit code, domain allowlist, resend cooldown, attempt limit)
- Short profile (nickname, grade/year, interests)
- Random match queue with anonymous relay (text, photos, stickers, voice, etc.)
- In-chat controls: Next, Stop, Report, Block, Share contact (mutual consent)
- Admin panel: reports, ban/unban by email, domains, pause registrations, stats

## Configuration

Copy `.env.example` to `.env` and set:

| Variable | Purpose |
|----------|---------|
| `API_ID`, `API_HASH`, `BOT_TOKEN` | Telegram bot ([my.telegram.org](https://my.telegram.org)) |
| `OWNER_ID` | Primary owner Telegram user id |
| `ADMIN_IDS` | Comma-separated admin Telegram user ids |
| `LOG_CHANNEL` | Channel/supergroup id for logs |
| `DATABASE__URL` | Postgres async URL (`postgresql+asyncpg://...`) |
| `RESEND_API_KEY` | [Resend](https://resend.com) API key |
| `RESEND_FROM` | Verified sender, e.g. `SMUyap <verify@mail.yourdomain.com>` |
| `VERIFICATION_*` | Optional code expiry, cooldown, max attempts |

### Resend setup

1. Create a Resend account and API key.
2. Add and verify your sending domain (DNS records).
3. Set `RESEND_FROM` to an address on that domain.
4. Add allowed **school email domains** in the bot admin panel (e.g. `yourschool.edu`), not the Resend domain.

## Run locally

Requires **Python 3.12+** (recommended: **3.14**, pinned in `.python-version`). Install [uv](https://docs.astral.sh/uv/) and run:

```bash
uv sync
uv run python scripts/verify_deps.py   # Kurigram only, no PyPI pyrogram wheel
uv run alembic upgrade head            # optional if using migrations on existing DB
uv run python main.py
```

User prompts use `Bot.ask` (native asyncio waiter), not pyromod. Kurigram provides the `pyrogram` import path; `[tool.uv] exclude-dependencies = ["pyrogram"]` blocks the separate PyPI `pyrogram` package if a transitive dependency requests it.

## Deploy (Docker)

```bash
docker build -t school-chat-bot .
docker run --env-file .env school-chat-bot
```

The image runs `uv sync --frozen` from `uv.lock`, so production matches local dependency versions.

On first start with an empty database, tables are created via SQLAlchemy metadata.

## Tests

```bash
uv sync --group dev
uv run pytest
```

## Architecture

Follows the repo template: `handler/` → `service/` → `repository/` → `model/`, with Resend in `app/integrations/`.