"""Telegram-бот для расчёта площади круга и квадрата."""
import math
import os
from enum import Enum, auto

import telebot
from telebot import types


class State(Enum):
    MENU = auto()
    RADIUS = auto()
    SIDE = auto()


CHOICES = ("Круг", "Квадрат")
BACK = "В меню"


def transition(state, text):
    """Вернуть новое состояние, текст ответа и кнопки."""
    if text in ("/start", "/cancel", BACK):
        return State.MENU, "Выберите фигуру.", CHOICES
    if state is State.MENU:
        if text == "Круг":
            return State.RADIUS, "Введите радиус круга.", (BACK,)
        if text == "Квадрат":
            return State.SIDE, "Введите сторону квадрата.", (BACK,)
        return State.MENU, "Нажмите кнопку с названием фигуры.", CHOICES

    try:
        length = float(text.replace(",", "."))
        if not math.isfinite(length) or length <= 0:
            raise ValueError
        area = length * length
        if state is State.RADIUS:
            area *= math.pi
        if not math.isfinite(area) or area == 0:
            raise ValueError
    except ValueError:
        return state, "Введите положительное число в допустимом диапазоне.", (BACK,)
    return State.MENU, f"Площадь: {area:.8g}. Выберите фигуру.", CHOICES


def make_bot(token):
    bot = telebot.TeleBot(token, threaded=False)
    sessions = {}

    @bot.message_handler(content_types=["text"])
    def on_text(message):
        key = (message.chat.id, message.from_user.id)
        state, reply, labels = transition(
            sessions.get(key, State.MENU), message.text.strip())
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.row(*(types.KeyboardButton(label) for label in labels))
        bot.send_message(message.chat.id, reply, reply_markup=keyboard)
        if state is State.MENU:
            sessions.pop(key, None)
        else:
            sessions[key] = state

    return bot


if __name__ == "__main__":
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Задайте TELEGRAM_BOT_TOKEN в окружении.")
    make_bot(token).infinity_polling(allowed_updates=["message"])
