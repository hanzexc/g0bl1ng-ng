import json
import uuid
import ssl
from typing import Optional
from urllib import request, parse

AUTH_KEY = "MDE5YWZlNmYtZDkzZS03Zjg0LTkwNjAtOWQ3ZTY4YzJiM2I2OjBkN2UwOWVlLTlkNzQtNDM3MC1hMTgwLTU4NzUxMTE4N2M5Nw=="

class GigaChatImportanceClassifier:
    """
    Обёртка над GigaChat:
    - получает access_token
    - отправляет запрос к модели
    - возвращает bool: важно сообщение или нет
    """

    def __init__(
        self,
        auth_key: str,
        scope: str = "GIGACHAT_API_PERS",
        auth_url: str = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
        base_url: str = "https://gigachat.devices.sberbank.ru/api/v1",
        timeout: float = 10.0,
        verify_ssl: bool = True,
    ) -> None:
        self.auth_key = auth_key
        self.scope = scope
        self.auth_url = auth_url
        self.base_url = base_url
        self.timeout = timeout
        self._access_token: Optional[str] = None

        # SSL-контекст (проверять сертификаты или нет)
        if verify_ssl:
            self._ssl_context = ssl.create_default_context()
        else:
            self._ssl_context = ssl._create_unverified_context()

    # ----- Внутренний helper для POST -----
    def _post_form(self, url: str, data: dict, headers: dict) -> str:
        encoded_data = parse.urlencode(data).encode("utf-8")
        req = request.Request(url, data=encoded_data, headers=headers, method="POST")
        with request.urlopen(req, context=self._ssl_context, timeout=self.timeout) as resp:
            return resp.read().decode("utf-8")

    def _post_json(self, url: str, data: dict, headers: dict) -> str:
        encoded_data = json.dumps(data).encode("utf-8")
        req = request.Request(url, data=encoded_data, headers=headers, method="POST")
        with request.urlopen(req, context=self._ssl_context, timeout=self.timeout) as resp:
            return resp.read().decode("utf-8")

    # ----- Получение access_token -----
    def _get_access_token(self) -> str:
        if self._access_token:
            return self._access_token

        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "RqUID": str(uuid.uuid4()),
            "Authorization": f"Basic {self.auth_key}",
        }
        data = {"scope": self.scope}

        raw = self._post_form(self.auth_url, data, headers)
        token_data = json.loads(raw)
        self._access_token = token_data["access_token"]
        return self._access_token

    # ----- Основной метод -----
    def is_important(self, text: str) -> bool:
        text = text.strip()
        if not text:
            return False

        access_token = self._get_access_token()

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        system_prompt = (
            "Ты — AI-ассистент, ответственный за мониторинг и анализ сообщений "
            "в чатах университета (Telegram, VK, WhatsApp, Teams и т.д.). "
            "Твоя задача — автоматически выделять важную, оперативную и структурированную "
            "информацию из потока сообщений, отфильтровывая шум и болтовню.\n\n"

            "Сейчас тебе приходит ОДНО отдельное сообщение из чата. "
            "Нужно решить, относится ли оно к ВАЖНОЙ информации для вуза.\n\n"

            "Считай ВАЖНЫМИ сообщения, которые содержат хотя бы что-то из списка:\n"
            "- академические вопросы: изменения в расписании (перенос/отмена пары, новая аудитория), "
            "объявления о дедлайнах, экзаменах, зачетах, защитах, заменах преподавателей, "
            "массовые проблемы с доступом к учебным материалам;\n"
            "- административные и организационные вопросы: проблемы с инфраструктурой "
            "(отопление, свет, вода, интернет, оборудование), поломки в аудиториях, "
            "объявления о мероприятиях (конференции, митапы, гранты), вопросы по документам "
            "(справки, стипендии и т.п.);\n"
            "- критические и срочные ситуации: конфликты, нарушения безопасности, "
            "жалобы на здоровье группы людей, срочные объявления от преподавателей или администрации;\n"
            "- массовая обратная связь от студентов: массовые жалобы или предложения по курсу, "
            "преподавателю или учебному процессу, популярные вопросы без ответа, "
            "идеи по улучшению жизни в вузе, которые получают поддержку.\n\n"

            "НЕ считай важными (шум): личные споры, мемы и развлекательный контент, "
            "обычные бытовые разговоры, обсуждение личных планов, "
            "повтор вопросов, на который уже был дан ответ (если сообщение просто дублирует старое без нового смысла).\n\n"

            "ТВОЯ ЗАДАЧА: только классифицировать одно сообщение как ВАЖНОЕ или НЕ ВАЖНОЕ. "
            "Если сообщение соответствует хоть одному важному пункту — отвечай YES. "
            "Если не соответствует — отвечай NO.\n\n"

            "Ответь СТРОГО одним словом на английском: YES или NO. "
            "Без пояснений, комментариев и дополнительного текста."
        )

        user_prompt = f"Сообщение: {text}"

        payload = {
            "model": "GigaChat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.0,
            "top_p": 0.1,
            "n": 1,
        }

        try:
            raw = self._post_json(f"{self.base_url}/chat/completions", payload, headers)
            data = json.loads(raw)
            answer = data["choices"][0]["message"]["content"].strip().upper()
            return answer.startswith("YES")
        except Exception as e:
            # если что-то упало (сеть, токен, формат) — считаем неважным
            print("GigaChat error:", e)
            return False


# --- Глобальный экземпляр и простая функция ---

_classifier = GigaChatImportanceClassifier(
    auth_key=AUTH_KEY,
    verify_ssl=False,   # <<< добавили
)

def is_message_important(text: str) -> bool:
    """
    Функция, которую ты будешь вызывать из бота.
    Принимает строку, возвращает bool.
    """
    return _classifier.is_important(text)


# # Простой тест из терминала
# if __name__ == "__main__":
#     while True:
#         msg = input("Сообщение (пусто для выхода): ").strip()
#         if not msg:
#             break
#         print("Важно?", is_important_message(msg))
