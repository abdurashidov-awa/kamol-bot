import asyncio
import logging
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

# LOGGING: Bot jarayonlarini terminalda ko'rish uchun
logging.basicConfig(level=logging.INFO)

# 1. BOT TOKENINGIZNI SHU YERGA QO'YING
TOKEN = "7914257642:AAFiWrniTQendedjFlYYzkzkq5ieWsNjI1A"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Foydalanuvchilarning ballarini va statisini saqlash (Xotirada)
USER_SCORES = {}

# 2. MAVZULAR MA'LUMOTI (Uchta qo'shtirnoq bilan to'g'rilangan matnlar)
PYTHON_TOPICS = {
    "data_types": """📊 *Python Ma'lumot Turlari*

Python'da asosiy ma'lumot turlari:
• `int` - Butun sonlar (masalan: 10, -5)
• `float` - O'nlik sonlar (masalan: 3.14, 0.5)
• `str` - Matnlar (masalan: "Salom")
• `bool` - Mantiqiy tur (`True` yoki `False`)""",

    "dictionaries": """📖 *Python Lug'at (Dictionaries)*

Lug'at — kalit-qiymat (key-value) juftligidan iborat ma'lumot turi.
Elementlar `{}` ichida yoziladi.

Misol:
```python
talaba = {"ism": "Ali", "yosh": 20}
print(talaba["ism"])  # Chiqish: Ali
```""",

    "logic_puzzles": """🧩 *Mantiqiy Shartlar (if-elif-else)*

Dasturni ma'lum bir shartga ko'ra boshqarish uchun ishlatiladi.

Misol:
```python
x = 10
if x > 5:
    print("X 5 dan katta")
else:
    print("X 5 dan kichik yoki teng")
```"""
}

# 3. 10 TA VIKTORINA SAVOLLARI BAZASI
QUIZ_QUESTIONS = [
    {
        "id": 1,
        "question": "Python yaratuvchisi kim?",
        "answers": [("A) Gvido van Rossum", "correct"), ("B) Jeyms Gosling", "wrong"), ("C) Bill Geyts", "wrong")]
    },
    {
        "id": 2,
        "question": "Ro'yxatga (list) yangi element qo'shish uchun qaysi metod ishlatiladi?",
        "answers": [("A) add()", "wrong"), ("B) append()", "correct"), ("C) extend()", "wrong")]
    },
    {
        "id": 3,
        "question": "Python fayllari qaysi kengaytma bilan saqlanadi?",
        "answers": [("A) .pt", "wrong"), ("B) .py", "correct"), ("C) .python", "wrong")]
    },
    {
        "id": 4,
        "question": "Qaysi sikl operatori Python'da mavjud?",
        "answers": [("A) for", "correct"), ("B) do-while", "wrong"), ("C) foreach", "wrong")]
    },
    {
        "id": 5,
        "question": "Konsolga ma'lumot chiqarish uchun qaysi funksiya ishlatiladi?",
        "answers": [("A) output()", "wrong"), ("B) print()", "correct"), ("C) log()", "wrong")]
    },
    {
        "id": 6,
        "question": "Qaysi ma'lumot turini o'zgartirib bo'lmaydi (immutable)?",
        "answers": [("A) list", "wrong"), ("B) dict", "wrong"), ("C) tuple", "correct")]
    },
    {
        "id": 7,
        "question": "Matn uzunligini aniqlash uchun qaysi funksiyadan foydalaniladi?",
        "answers": [("A) length()", "wrong"), ("B) len()", "correct"), ("C) size()", "wrong")]
    },
    {
        "id": 8,
        "question": "Faqat True yoki False qiymat qabul qiluvchi tur qaysi?",
        "answers": [("A) string", "wrong"), ("B) boolean", "correct"), ("C) integer", "wrong")]
    },
    {
        "id": 9,
        "question": "Izoh (comment) qaysi belgi bilan yoziladi?",
        "answers": [("A) #", "correct"), ("B) //", "wrong"), ("C) /*", "wrong")]
    },
    {
        "id": 10,
        "question": "Lug'at (dictionary) yaratish uchun qaysi qavsdan foydalaniladi?",
        "answers": [("A) [ ]", "wrong"), ("B) ( )", "wrong"), ("C) { }", "correct")]
    }
]


# 4. TUGMALAR (KEYBOARDS)

# Asosiy menyu (Reply Keyboard) - Aniq ishlaydigan holatda
def get_main_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.add(types.KeyboardButton(text="📚 Darsliklar"))
    builder.add(types.KeyboardButton(text="🎮 Viktorina (O'yin)"))
    builder.add(types.KeyboardButton(text="📊 Mening profilim"))
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


# Darslik inline tugmalari
def get_topics_inline():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="📊 Ma'lumot turlari", callback_data="topic_data_types"))
    builder.add(types.InlineKeyboardButton(text="📖 Lug'atlar (Dict)", callback_data="topic_dictionaries"))
    builder.add(types.InlineKeyboardButton(text="🧩 Mantiqiy shartlar", callback_data="topic_logic_puzzles"))
    builder.adjust(1)
    return builder.as_markup()


# Viktorina tugmalari (Variantlarni aralashtirib chiqaradi)
def get_quiz_keyboard(question_data):
    builder = InlineKeyboardBuilder()
    answers = question_data["answers"].copy()
    random.shuffle(answers)  # Variantlar o'rni har safar almashadi

    for text, status in answers:
        builder.add(types.InlineKeyboardButton(text=text, callback_data=f"quiz_{status}"))

    builder.adjust(1)
    return builder.as_markup()


# 5. ASOSIY MENYU HANDLERLARI (F.text orqali)

@dp.message(Command("start"))
async def start_command(message: types.Message):
    user_id = message.from_user.id
    if user_id not in USER_SCORES:
        USER_SCORES[user_id] = 0

    await message.answer(
        f"Salom, {message.from_user.full_name}! 👋\n"
        f"Python o'rganish botiga xush kelibsiz.\n\n"
        f"Pastdagi oynachalardan kerakli bo'limni tanlang 👇",
        reply_markup=get_main_keyboard()
    )


# OYNACHA 1: Darsliklar bo'limi
@dp.message(F.text == "📚 Darsliklar")
async def show_lessons(message: types.Message):
    await message.answer(
        "📚 *Darsliklar oynachasi*\n\nQaysi mavzuni o'rganishni istaysiz? Tanlang:",
        reply_markup=get_topics_inline(),
        parse_mode="Markdown"
    )


# OYNACHA 2: Viktorina o'yini bo'limi
@dp.message(F.text == "🎮 Viktorina (O'yin)")
async def show_quiz(message: types.Message):
    random_question = random.choice(QUIZ_QUESTIONS)

    await message.answer(
        f"🎮 *O'yin oynachasi (Viktorina)*\n\n"
        f"❓ *Savol:* {random_question['question']}\n\n"
        f"To'g'ri javob uchun +10 ball beriladi! 🚀",
        reply_markup=get_quiz_keyboard(random_question),
        parse_mode="Markdown"
    )


# OYNACHA 3: Profil bo'limi
@dp.message(F.text == "📊 Mening profilim")
async def show_profile(message: types.Message):
    user_id = message.from_user.id

    if user_id not in USER_SCORES:
        USER_SCORES[user_id] = 0

    score = USER_SCORES[user_id]
    name = message.from_user.full_name

    await message.answer(
        f"📊 Sizning profilingiz:\n\n"
        f"👤 Ism: {name}\n"
        f"🆔 ID: {user_id}\n"
        f"🏆 To'plangan ballar: {score} ball\n\n"
        f"Ballarni ko'paytirish uchun Viktorina bo'limida savollarga javob bering!"
    )
    await message.answer(
        f"📊 *Sizning profilingiz:*\n\n"
        f"👤 *Ism:* {message.from_user.full_name}\n"
        f"🆔 *ID:* `{user_id}`\n"
        f"🏆 *To'plangan ballar:* {score} ball\n\n"
        f"Ballarni ko'paytirish uchun Viktorina bo'limida savollarga javob bering!",
        parse_mode="Markdown"
    )


# 6. CALLBACK HANDLERLAR (INLINE TUGMALAR UCHUN)

# Darslik mavzulari bosilganda
@dp.callback_query(F.data.startswith('topic_'))
async def process_topic(callback_query: types.CallbackQuery):
    topic_key = callback_query.data.split('_', 1)[1]
    if topic_key in PYTHON_TOPICS:
        text = PYTHON_TOPICS[topic_key]

        back_builder = InlineKeyboardBuilder()
        back_builder.add(
            types.InlineKeyboardButton(text="⬅️ Mavzular ro'yxatiga qaytish", callback_data="back_to_topics"))

        await callback_query.message.edit_text(
            text=text,
            parse_mode="Markdown",
            reply_markup=back_builder.as_markup()
        )
    await callback_query.answer()


# Darslik ichidan ortga qaytish
@dp.callback_query(F.data == "back_to_topics")
async def back_to_topics(callback_query: types.CallbackQuery):
    await callback_query.message.edit_text(
        "Qaysi mavzuni o'rganishni istaysiz? Tanlang:",
        reply_markup=get_topics_inline()
    )
    await callback_query.answer()


# Viktorina javoblari bosilganda
@dp.callback_query(F.data.startswith('quiz_'))
async def process_quiz(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    status = callback_query.data.split('_')[1]

    if status == "correct":
        USER_SCORES[user_id] = USER_SCORES.get(user_id, 0) + 10
        await callback_query.message.edit_text(
            "🎉 *To'g'ri javob!*\n\nProfilingizga +10 ball qo'shildi! 🏆\n"
            "Yangi savol uchun menyudan yana '🎮 Viktorina (O'yin)' bo'limini bosing.",
            parse_mode="Markdown"
        )
    else:
        await callback_query.message.edit_text(
            "❌ *Noto'g'ri javob!*\n\nAfsuski javobingiz xato. Yana urinib ko'rish uchun menyudan '🎮 Viktorina (O'yin)' bo'limini qayta bosing.",
            parse_mode="Markdown"
        )
    await callback_query.answer()


# 7. BOTNI ISHGA TUSHIRISH
async def main():
    print("Bot muvaffaqiyatli ishga tushdi...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot to'xtatildi!")
