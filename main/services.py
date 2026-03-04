from google import genai
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def get_math_chat_response(history, system_instruction, user_text):
    """
    Получает ответ от Google Gemini с поддержкой истории.

    Args:
        history: список сообщений в формате [{"role": "user"/"model", "parts": [{"text": "..."}]}]
        system_instruction: системная инструкция для модели
        user_text: текст сообщения пользователя

    Returns:
        str: текст ответа от ИИ
    """

    api_key = getattr(settings, "GEMINI_API_KEY", None)
    
    if not api_key:
        return "Ошибка: API ключ не найден в настройках Django. Проверьте файл .env."
    try:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        # Создаем чат с историей
        chat = client.chats.create(
            model="gemini-2.0-flash",
            config={"system_instruction": system_instruction},
            history=history,
        )

        # Отправляем сообщение пользователя
        response = chat.send_message(user_text)

        if response and response.text:
            return response.text
        else:
            logger.warning(f"Empty response from Gemini API")
            return "Извините, я не смог сформулировать ответ. Попробуйте переформулировать вопрос."

    except Exception as e:
        logger.error(f"Error in get_math_chat_response: {str(e)}", exc_info=True)
        return f"Произошла ошибка при общении с ИИ: {str(e)}. Попробуйте позже."
