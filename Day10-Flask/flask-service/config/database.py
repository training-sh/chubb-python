import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://team:team1234@127.0.0.1:3310/customer_lab"
)
