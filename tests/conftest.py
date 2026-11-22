import os
import sys
from pathlib import Path

for key, val in {
    "API_ID": "1",
    "API_HASH": "test",
    "BOT_TOKEN": "test:token",
    "OWNER_ID": "1",
    "LOG_CHANNEL": "1",
    "DATABASE__URL": "postgresql+asyncpg://u:p@localhost/db",
}.items():
    os.environ.setdefault(key, val)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
