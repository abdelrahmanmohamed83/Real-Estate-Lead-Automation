from app.services.telegram_service import send_telegram_message

response = send_telegram_message(
    "Hello! Telegram integration is working with my LangGraph project."
)

print(response)