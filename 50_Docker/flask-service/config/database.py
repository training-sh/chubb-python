import os
from pathlib import Path

from sqlalchemy import URL


def configured_url():
    password = Path(os.environ["DB_PASSWORD_FILE"]).read_text(encoding="utf8").strip()
    if not password:
        raise ValueError("Database password is empty")
    return URL.create(
        "mysql+pymysql",
        username="customer_api",
        password=password,
        host="mysql",
        port=3306,
        database="customer_lab",
        query={"charset": "utf8mb4", "connect_timeout": "3", "read_timeout": "5"},
    )
