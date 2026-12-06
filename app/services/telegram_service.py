import requests
from app.core.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from app.core.logger import get_logger

logger = get_logger(__name__)

def send_telegram_message(message: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise ValueError("Telegram credentials are missing from .env")

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message
        },
        timeout=15
    )

    response.raise_for_status()
    logger.info("Telegram message sent successfully")
    return response.json()