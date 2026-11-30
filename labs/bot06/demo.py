"""Локальный прогон обработчика Telegram без сетевых запросов."""
import json
from unittest.mock import patch

from telebot import types
from bot import make_bot


def update(number, user, text):
    return types.Update.de_json({
        "update_id": number,
        "message": {"message_id": number, "date": 1,
                    "chat": {"id": 100, "type": "group"},
                    "from": {"id": user, "first_name": "Demo", "is_bot": False},
                    "text": text}
    })


def main():
    bot = make_bot("123456:offline")
    steps = [(1, "/start", "Выберите"), (1, "Круг", "Введите радиус"),
             (2, "Квадрат", "Введите сторону"), (1, "-1", "положительное"),
             (2, "14", "196"), (1, "14", "615.75216"),
             (1, "Круг", "Введите радиус"), (1, "В меню", "Выберите")]
    with patch.object(bot, "send_message") as send:
        for number, (user, text, expected) in enumerate(steps, 1):
            bot.process_new_updates([update(number, user, text)])
            assert send.call_count == number
            chat, answer = send.call_args.args
            assert chat == 100 and expected in answer
            markup = send.call_args.kwargs["reply_markup"].to_json()
            keys = json.loads(markup)["keyboard"][0]
            labels = [key["text"] for key in keys]
            assert labels == (["Круг", "Квадрат"] if "Выберите" in answer
                              else ["В меню"])
            print(f"Участник {user}: {text}")
            print(f"Бот: {answer}  [{', '.join(labels)}]")
    print("Проверено 8 обновлений, включая независимые диалоги.")


if __name__ == "__main__":
    main()
