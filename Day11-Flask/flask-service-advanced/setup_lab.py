"""Generate local credentials once. Never overwrite an existing .env file."""

import os
import secrets
from pathlib import Path

if __name__ == "__main__":
    path = Path(__file__).with_name(".env")
    if path.exists():
        raise SystemExit("Existing .env left unchanged. See README.md for configuration.")
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        for key in ("JWT_SECRET", "ADMIN_API_KEY", "READER_API_KEY"):
            output.write(f"{key}={secrets.token_hex(32)}\n")
    print("Created .env for the local customer lab.")
