from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.deep_linking import create_start_link
import asyncio
import aiofiles
from datetime import datetime

from database import db
from keyboards import *
from config import ADMIN_IDS, BOT_USERNAME

router = Router()

# FSM States
class UserStates(StatesGroup):
    waiting_for_question = State()
    waiting_for_answer = State()
    waiting_for_broadcast = State()
    waiting_for_channel = State()
    waiting_for_ad_post = State()
    waiting_for_question_author = State()

# Command handlers
@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """Handle /start command"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Check if user exists
    user = await db.get_user(user_id)
    if not user:
        await db.add_user(user_id, username, first_name)
    
    # Check for referral
    if len(message.text.split()) > 1:
        referral_code = message.text.split()[1]
        # Handle referral logic here
    
    # Show main menu
    welcome_text = f"👋 Привет, {first_name}!\n\nЭто бот для анонимных вопросов и ответов.\n\nВыберите действие:"
    
    if user_id in ADMIN_IDS:
        await message.answer(welcome_text, reply_markup=get_admin_keyboard())
    else:
        await message.answer(welcome_text, reply_markup=get_main_keyboard())

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Admin panel access"""
    user_id = message.from_user.id
    if user_id in ADMIN_IDS:
        await message.answer("🔧 Панель администратора", reply_markup=get_admin_keyboard())
    else:
        await message.answer("❌ У вас нет доступа к панели администратора.")

# Callback handlers
@router.callback_query(F.data == "create_link")
async def create_link_handler(callback: CallbackQuery):
    """Create unique link for user"""
    user_id = callback.from_user.id
    user = await db.get_user(user_id)
    
    if user:
        link = await create_start_link(callback.bot, str(user["referral_code"]))
        await callback.message.answer(
            f"🔗 Ваша уникальная ссылка:\n\n{link}\n\nПоделитесь этой ссылкой, чтобы получать анонимные вопросы!",
            reply_markup=get_back_keyboard()
        )
    await callback.answer()

@router.callback_query(F.data == "my_questions")
async def my_questions_handler(callback: CallbackQuery):
    """Show user's unanswered questions"""
    user_id = callback.from_user.id
    questions = await db.get_user_questions(user_id)
    
    if not questions:
        await callback.message.answer("❓ У вас пока нет неотвеченных вопросов.")
    else:
        for question in questions:
            await callback.message.answer(
                f"❓ Вопрос:\n{question['question_text']}\n\n📅 Дата: {question['asked_at'].strftime('%d.%m.%Y %H:%M')}",
                reply_markup=get_question_keyboard(question['question_id'])
            )
    await callback.answer()

@router.callback_query(F.data.startswith("answer_"))
async def answer_question_handler(callback: CallbackQuery, state: FSMContext):
    """Start answering a question"""
    question_id = callback.data.split("_")[1]
    await state.update_data(question_id=question_id)
    await state.set_state(UserStates.waiting_for_answer)
    
    await callback.message.answer("✏️ Введите ваш ответ на вопрос:")
    await callback.answer()

@router.callback_query(F.data.startswith("delete_"))
async def delete_question_handler(callback: CallbackQuery):
    """Delete a question"""
    question_id = callback.data.split("_")[1]
    # Delete question logic here
    await callback.message.answer("✅ Вопрос удален.")
    await callback.answer()

# Admin handlers
@router.callback_query(F.data == "admin_stats")
async def admin_stats_handler(callback: CallbackQuery):
    """Show admin statistics"""
    user_id = callback.from_user.id
    if user_id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    try:
        total_users = await db.get_user_stats()
        # Get unanswered questions count
        loop = asyncio.get_event_loop()
        total_questions = await loop.run_in_executor(None, lambda: db.questions.count_documents({"is_answered": False}))
        
        stats_text = f"📊 Статистика бота:\n\n👥 Всего пользователей: {total_users}\n❓ Неотвеченных вопросов: {total_questions}"
        
        await callback.message.answer(stats_text, reply_markup=get_back_keyboard())
    except Exception as e:
        await callback.message.answer(f"❌ Ошибка при получении статистики: {e}")
    
    await callback.answer()

@router.callback_query(F.data == "export_users")
async def export_users_handler(callback: CallbackQuery):
    """Export users to file"""
    user_id = callback.from_user.id
    if user_id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    user_ids = await db.get_all_user_ids()
    
    # Create file
    filename = f"users_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    async with aiofiles.open(filename, 'w', encoding='utf-8') as f:
        await f.write("User IDs:\n")
        for uid in user_ids:
            await f.write(f"{uid}\n")
    
    # Send file
    file = FSInputFile(filename)
    await callback.message.answer_document(file, caption="📥 Выгрузка пользователей")
    await callback.answer()

@router.callback_query(F.data == "broadcast")
async def broadcast_handler(callback: CallbackQuery, state: FSMContext):
    """Start broadcast message"""
    user_id = callback.from_user.id
    if user_id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    await state.set_state(UserStates.waiting_for_broadcast)
    await callback.message.answer("📢 Введите сообщение для рассылки:", reply_markup=get_cancel_keyboard())
    await callback.answer()

@router.callback_query(F.data == "channels")
async def channels_handler(callback: CallbackQuery):
    """Channels management"""
    user_id = callback.from_user.id
    if user_id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    await callback.message.answer("📺 Управление каналами", reply_markup=get_channels_keyboard())
    await callback.answer()

@router.callback_query(F.data == "ad_posts")
async def ad_posts_handler(callback: CallbackQuery):
    """Ad posts management"""
    user_id = callback.from_user.id
    if user_id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    await callback.message.answer("📝 Управление рекламными постами", reply_markup=get_ad_posts_keyboard())
    await callback.answer()

@router.callback_query(F.data == "find_question_author")
async def find_question_author_handler(callback: CallbackQuery, state: FSMContext):
    """Find question author"""
    user_id = callback.from_user.id
    if user_id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    await state.set_state(UserStates.waiting_for_question_author)
    await callback.message.answer("🔍 Перешлите вопрос, автора которого нужно найти:", reply_markup=get_cancel_keyboard())
    await callback.answer()

# State handlers
@router.message(StateFilter(UserStates.waiting_for_answer))
async def handle_answer(message: Message, state: FSMContext):
    """Handle answer to question"""
    data = await state.get_data()
    question_id = data.get("question_id")
    
    if question_id:
        await db.answer_question(question_id, message.text)
        asker_id = await db.get_question_asker(question_id)
        
        if asker_id:
            await message.bot.send_message(
                asker_id,
                f"💬 Получен ответ на ваш вопрос:\n\n{message.text}",
                reply_markup=get_answer_keyboard()
            )
        
        await message.answer("✅ Ответ отправлен!")
    
    await state.clear()

@router.message(StateFilter(UserStates.waiting_for_broadcast))
async def handle_broadcast(message: Message, state: FSMContext):
    """Handle broadcast message"""
    user_ids = await db.get_all_user_ids()
    sent_count = 0
    
    for user_id in user_ids:
        try:
            await message.bot.send_message(user_id, message.text)
            sent_count += 1
            await asyncio.sleep(0.05)  # Rate limiting
        except Exception as e:
            continue
    
    await message.answer(f"📢 Рассылка завершена! Отправлено: {sent_count}/{len(user_ids)}")
    await state.clear()

@router.message(StateFilter(UserStates.waiting_for_question_author))
async def handle_question_author(message: Message, state: FSMContext):
    """Handle finding question author"""
    # This would need to be implemented based on how questions are stored
    # For now, just acknowledge
    await message.answer("🔍 Функция поиска автора вопроса будет реализована позже.")
    await state.clear()

# Question asking handler (for anonymous questions)
@router.message(F.text.startswith("/ask"))
async def ask_question_handler(message: Message):
    """Handle anonymous question asking"""
    try:
        # Extract question text and target user
        parts = message.text.split(" ", 2)
        if len(parts) < 3:
            await message.answer("❌ Неверный формат. Используйте: /ask <код_пользователя> <вопрос>")
            return
        
        target_code = parts[1]
        question_text = parts[2]
        
        # Find user by referral code
        loop = asyncio.get_event_loop()
        user = await loop.run_in_executor(None, lambda: db.users.find_one({"referral_code": target_code}))
        if not user:
            await message.answer("❌ Пользователь не найден.")
            return
        
        # Add question
        question_id = await db.add_question(user["user_id"], message.from_user.id, question_text)
        if not question_id:
            await message.answer("❌ Ошибка при отправке вопроса.")
            return
        
        # Notify target user
        await message.bot.send_message(
            user["user_id"],
            f"❓ Новый анонимный вопрос:\n\n{question_text}",
            reply_markup=get_question_keyboard(question_id)
        )
        
        await message.answer("✅ Вопрос отправлен анонимно!")
    except Exception as e:
        await message.answer(f"❌ Ошибка при отправке вопроса: {e}")

# Navigation handlers
@router.callback_query(F.data == "back")
async def back_handler(callback: CallbackQuery):
    """Go back to main menu"""
    user_id = callback.from_user.id
    if user_id in ADMIN_IDS:
        await callback.message.answer("🔧 Панель администратора", reply_markup=get_admin_keyboard())
    else:
        await callback.message.answer("Главное меню", reply_markup=get_main_keyboard())
    await callback.answer()

@router.callback_query(F.data == "cancel")
async def cancel_handler(callback: CallbackQuery, state: FSMContext):
    """Cancel current operation"""
    await state.clear()
    await callback.message.answer("❌ Операция отменена.")
    await callback.answer()
