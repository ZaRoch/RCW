# app/config.py
import os
from pydantic import BaseModel
from dotenv import load_dotenv

# charge .env à la racine du projet
load_dotenv()

class Settings(BaseModel):
    # fallback SQLite si la variable manque
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "change_me")
    alert_amount_threshold: float = float(os.getenv("ALERT_AMOUNT_THRESHOLD", "3000"))

settings = Settings()
