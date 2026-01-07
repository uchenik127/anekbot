import os
import telebot
from telebot import types
import json
import random
from datetime import datetime

bot = telebot.TeleBot('7559044900:AAFnEGp9rmwaSx5NbpeS68W6Z37rbpTpM9M')


class JokeBot:
    def __init__(self):
        self.jokes_by_category = self.load_jokes()
        self.user_favorites = {}
        self.joke_ratings = {}
        self.user_disliked_tags = {}

    def load_jokes(self, filename='jokes.json'):
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                jokes = json.load(file)
            print(f"Загружено {sum(len(jokes[cat]) for cat in jokes)} шуток")
            return jokes
        except Exception as e:
            print(f"Ошибка загрузки шуток: {e}")
            return {}

    def get_random_joke(self, category=None):
        if category and category in self.jokes_by_category:
            jokes = self.jokes_by_category[category]
        else:
            jokes = []
            for cat in self.jokes_by_category.values():
                jokes.extend(cat)

        if not jokes:
            return "Пока нет шуток. Попробуйте позже!"

        return random.choice(jokes)

    def get_categories(self):
        return list(self.jokes_by_category.keys())

    def add_to_favorites(self, user_id, joke):
        if user_id not in self.user_favorites:
            self.user_favorites[user_id] = []

        if joke not in self.user_favorites[user_id]:
            self.user_favorites[user_id].append(joke)
            return True
        return False

    def remove_from_favorites(self, user_id, joke):
        if user_id in self.user_favorites and joke in self.user_favorites[user_id]:
            self.user_favorites[user_id].remove(joke)
            return True
        return False

    def get_favorites(self, user_id):
        """Возвращает избранные шутки пользователя"""
        return self.user_favorites.get(user_id, [])

    def rate_joke(self, joke, is_like=True):
        """Оценивает шутку"""
        if joke not in self.joke_ratings:
            self.joke_ratings[joke] = {"likes": 0, "dislikes": 0}

        if is_like:
            self.joke_ratings[joke]["likes"] += 1
        else:
            self.joke_ratings[joke]["dislikes"] += 1


joke_bot = JokeBot()


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = """
    🎭 Привет! Я бот-шутник! 🎭

    📚 *Основные команды:*
    /joke - случайная шутка
    /favorites - мои избранные шутки
    /categories - все категории шуток

    🏫 *Шутки по категориям:*
    /joke_school - про школу
    /joke_work - про работу
    /joke_family - про семью
    /joke_dark - черный юмор
    /joke_friends - про дружбу
    /joke_students - про студентов

    Выберите категорию или получите случайную шутку!
    """

    # Создаем клавиатуру с кнопками
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('🎭 Случайная шутка')
    btn2 = types.KeyboardButton('📚 Категории')
    btn3 = types.KeyboardButton('⭐ Избранное')
    markup.add(btn1, btn2, btn3)

    bot.send_message(message.chat.id, welcome_text,
                     parse_mode='Markdown', reply_markup=markup)


@bot.message_handler(commands=['categories'])
def show_categories(message):
    categories = joke_bot.get_categories()
    if not categories:
        bot.send_message(message.chat.id, "Категории пока не загружены.")
        return

    text = "📚 *Доступные категории шуток:*\n\n"
    for i, category in enumerate(categories, 1):
        count = len(joke_bot.jokes_by_category.get(category, []))
        text += f"{i}. *{category.capitalize()}* - {count} шуток\n"

    text += "\nИспользуйте команды: /joke_school, /joke_work и т.д."
    bot.send_message(message.chat.id, text, parse_mode='Markdown')


@bot.message_handler(commands=['jokework'])
def send_work_joke_no_underscore(message):
    send_category_joke(message, 'работа')

@bot.message_handler(commands=['jokeschool'])
def send_school_joke_no_underscore(message):
    send_category_joke(message, 'школа')

@bot.message_handler(commands=['jokefamily'])
def send_family_joke_no_underscore(message):
    send_category_joke(message, 'семья')

@bot.message_handler(commands=['jokedark'])
def send_dark_joke_no_underscore(message):
    send_category_joke(message, 'черный_юмор')

@bot.message_handler(commands=['jokefriends'])
def send_programmers_joke_no_underscore(message):
    send_category_joke(message, 'про_дружбу')

@bot.message_handler(commands=['jokestudents'])
def send_students_joke_no_underscore(message):
    send_category_joke(message, 'студенты')

def send_category_joke(message, category):
    joke = joke_bot.get_random_joke(category)

    markup = types.InlineKeyboardMarkup(row_width=3)


    btn_more = types.InlineKeyboardButton(
        "Ещё " + get_category_emoji(category),
        callback_data=f"more_{category}"
    )

    # Кнопки лайков
    btn_like = types.InlineKeyboardButton("👍", callback_data=f"like_{hash(joke)}")
    btn_dislike = types.InlineKeyboardButton("👎", callback_data=f"dislike_{hash(joke)}")

    # Кнопка избранного
    btn_fav = types.InlineKeyboardButton("⭐", callback_data=f"fav_{hash(joke)}")

    markup.add(btn_more, btn_like, btn_dislike, btn_fav)

    # Добавляем категорию к тексту шутки
    text = f"*{get_category_name(category)}*\n\n{joke}"
    bot.send_message(message.chat.id, text,
                     parse_mode='Markdown', reply_markup=markup)


@bot.message_handler(commands=['joke'])
def send_random_joke(message):
    joke = joke_bot.get_random_joke()

    # Создаем инлайн-кнопки
    markup = types.InlineKeyboardMarkup(row_width=3)
    btn_like = types.InlineKeyboardButton("👍", callback_data=f"like_{hash(joke)}")
    btn_dislike = types.InlineKeyboardButton("👎", callback_data=f"dislike_{hash(joke)}")
    btn_fav = types.InlineKeyboardButton("⭐", callback_data=f"fav_{hash(joke)}")
    btn_next = types.InlineKeyboardButton("🎭 Следующая", callback_data="next_random")

    markup.add(btn_like, btn_dislike, btn_fav, btn_next)

    bot.send_message(message.chat.id, joke, reply_markup=markup)


@bot.message_handler(commands=['favorites'])
def show_favorites(message):
    favorites = joke_bot.get_favorites(message.chat.id)

    if not favorites:
        bot.send_message(message.chat.id,
                         "⭐ У вас пока нет избранных шуток.\n\n"
                         "Чтобы добавить шутку в избранное, нажмите кнопку ⭐ под понравившейся шуткой.")
        return

    text = f"⭐ *Ваши избранные шутки ({len(favorites)}):*\n\n"
    for i, joke in enumerate(favorites[:10], 1):  # Показываем первые 10
        text += f"{i}. {joke[:50]}...\n" if len(joke) > 50 else f"{i}. {joke}\n"

    if len(favorites) > 10:
        text += f"\n... и ещё {len(favorites) - 10} шуток"

    bot.send_message(message.chat.id, text, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    user_id = call.message.chat.id
    data = call.data

    try:
        if data.startswith('like_'):
            joke_hash = int(data.split('_')[1])
            joke_text = call.message.text
            if "\n\n" in joke_text:
                joke_text = joke_text.split("\n\n", 1)[1]

            joke_bot.rate_joke(joke_text, is_like=True)
            bot.answer_callback_query(call.id, "Спасибо за оценку! 👍")

        elif data.startswith('dislike_'):
            joke_hash = int(data.split('_')[1])
            joke_text = call.message.text
            if "\n\n" in joke_text:
                joke_text = joke_text.split("\n\n", 1)[1]

            joke_bot.rate_joke(joke_text, is_like=False)
            bot.answer_callback_query(call.id, "Понятно, учту! 👎")

        elif data.startswith('fav_'):
            joke_hash = int(data.split('_')[1])
            joke_text = call.message.text
            if "\n\n" in joke_text:
                joke_text = joke_text.split("\n\n", 1)[1]

            added = joke_bot.add_to_favorites(user_id, joke_text)
            if added:
                bot.answer_callback_query(call.id, "Шутка добавлена в избранное! ⭐")
            else:
                bot.answer_callback_query(call.id, "Эта шутка уже в избранном!")

        elif data.startswith('more_'):
            category = data.split('_', 1)[1]
            joke = joke_bot.get_random_joke(category)
            markup = types.InlineKeyboardMarkup(row_width=3)
            btn_more = types.InlineKeyboardButton(
                "Ещё " + get_category_emoji(category),
                callback_data=f"more_{category}"
            )
            btn_like = types.InlineKeyboardButton("👍", callback_data=f"like_{hash(joke)}")
            btn_dislike = types.InlineKeyboardButton("👎", callback_data=f"dislike_{hash(joke)}")
            btn_fav = types.InlineKeyboardButton("⭐", callback_data=f"fav_{hash(joke)}")
            markup.add(btn_more, btn_like, btn_dislike, btn_fav)
            text = f"*{get_category_name(category)}*\n\n{joke}"
            bot.edit_message_text(text, user_id, call.message.message_id,
                                  parse_mode='Markdown', reply_markup=markup)

        elif data == "next_random":
            joke = joke_bot.get_random_joke()

            markup = types.InlineKeyboardMarkup(row_width=3)
            btn_like = types.InlineKeyboardButton("👍", callback_data=f"like_{hash(joke)}")
            btn_dislike = types.InlineKeyboardButton("👎", callback_data=f"dislike_{hash(joke)}")
            btn_fav = types.InlineKeyboardButton("⭐", callback_data=f"fav_{hash(joke)}")
            btn_next = types.InlineKeyboardButton("🎭 Следующая", callback_data="next_random")

            markup.add(btn_like, btn_dislike, btn_fav, btn_next)

            bot.edit_message_text(joke, user_id, call.message.message_id,
                                  reply_markup=markup)

    except Exception as e:
        print(f"Ошибка обработки callback: {e}")
        bot.answer_callback_query(call.id, "Произошла ошибка. Попробуйте ещё раз.")


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    if message.text == '🎭 Случайная шутка':
        send_random_joke(message)
    elif message.text == '📚 Категории':
        show_categories(message)
    elif message.text == '⭐ Избранное':
        show_favorites(message)
    else:
        responses = [
            "Я пока только шутки рассказываю! Используйте кнопки ниже или /help",
            "Попробуйте нажать '🎭 Случайная шутка'!",
            "Не понял... Используйте кнопки на клавиатуре"
        ]
        bot.send_message(message.chat.id, random.choice(responses))


# Вспомогательные функции
def get_category_emoji(category):
    emojis = {
        'школа': '🏫',
        'работа': '💼',
        'семья': '👨‍👩‍👧‍👦',
        'черный_юмор': '⚫',
        'про_дружбу': '🫂',
        'студенты': '🎓'
    }
    return emojis.get(category, '🎭')


def get_category_name(category):
    names = {
        'школа': '🏫 Школа',
        'работа': '💼 Работа',
        'семья': '👨‍👩‍👧‍👦 Семья',
        'черный_юмор': '⚫ Чёрный юмор',
        'про_дружбу': '🫂 Про дружбу',
        'студенты': '🎓 Студенты'
    }
    return names.get(category, '🎭 Случайная шутка')


if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True)