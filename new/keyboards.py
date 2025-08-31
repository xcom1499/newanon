from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_main_keyboard():
    """Main menu keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Создать ссылку", callback_data="create_link")],
        [InlineKeyboardButton(text="❓ Мои вопросы", callback_data="my_questions")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="stats")],
        [InlineKeyboardButton(text="🔗 Реферальная программа", callback_data="referral")]
    ])
    return keyboard

def get_admin_keyboard():
    """Admin panel keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="📥 Выгрузка пользователей", callback_data="export_users")],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="broadcast")],
        [InlineKeyboardButton(text="📺 Каналы", callback_data="channels")],
        [InlineKeyboardButton(text="🔗 Рефералы", callback_data="admin_referrals")],
        [InlineKeyboardButton(text="📝 Рекламные посты", callback_data="ad_posts")],
        [InlineKeyboardButton(text="🔍 Найти автора вопроса", callback_data="find_question_author")]
    ])
    return keyboard

def get_question_keyboard(question_id: str):
    """Keyboard for answering questions"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Ответить", callback_data=f"answer_{question_id}")],
        [InlineKeyboardButton(text="❌ Удалить", callback_data=f"delete_{question_id}")]
    ])
    return keyboard

def get_answer_keyboard():
    """Keyboard for asking another question"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❓ Задать еще один вопрос", callback_data="ask_another")]
    ])
    return keyboard

def get_channels_keyboard():
    """Channels management keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить канал", callback_data="add_channel")],
        [InlineKeyboardButton(text="📊 Статистика каналов", callback_data="channel_stats")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    return keyboard

def get_ad_posts_keyboard():
    """Ad posts management keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить пост", callback_data="add_ad_post")],
        [InlineKeyboardButton(text="📝 Редактировать посты", callback_data="edit_ad_posts")],
        [InlineKeyboardButton(text="📊 Статистика показов", callback_data="ad_stats")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    return keyboard

def get_cancel_keyboard():
    """Cancel operation keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")]
    ])
    return keyboard

def get_back_keyboard():
    """Back button keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])
    return keyboard

def get_yes_no_keyboard():
    """Yes/No keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Да", callback_data="yes"),
            InlineKeyboardButton(text="❌ Нет", callback_data="no")
        ]
    ])
    return keyboard
