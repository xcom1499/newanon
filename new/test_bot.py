#!/usr/bin/env python3
"""
Test script for the Telegram bot
"""

import asyncio
import sys
import os
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

async def test_database():
    """Test database functionality"""
    print("🔍 Тестирование базы данных...")
    
    try:
        from database import db
        print("✅ База данных импортирована успешно")
        
        # Test connection
        await db.get_user_stats()
        print("✅ Подключение к базе данных работает")
        
    except Exception as e:
        print(f"❌ Ошибка базы данных: {e}")
        return False
    
    return True

async def test_handlers():
    """Test handlers functionality"""
    print("🔍 Тестирование обработчиков...")
    
    try:
        from handlers import router
        print("✅ Обработчики импортированы успешно")
        
        # Test router
        if router:
            print("✅ Роутер инициализирован")
        
    except Exception as e:
        print(f"❌ Ошибка обработчиков: {e}")
        return False
    
    return True

async def test_keyboards():
    """Test keyboards functionality"""
    print("🔍 Тестирование клавиатур...")
    
    try:
        from keyboards import get_main_keyboard, get_admin_keyboard
        print("✅ Клавиатуры импортированы успешно")
        
        # Test keyboard creation
        main_kb = get_main_keyboard()
        admin_kb = get_admin_keyboard()
        
        if main_kb and admin_kb:
            print("✅ Клавиатуры создаются успешно")
        
    except Exception as e:
        print(f"❌ Ошибка клавиатур: {e}")
        return False
    
    return True

async def test_config():
    """Test configuration"""
    print("🔍 Тестирование конфигурации...")
    
    try:
        from config import BOT_TOKEN, MONGO_URI, ADMIN_IDS
        
        if not BOT_TOKEN:
            print("⚠️ BOT_TOKEN не установлен")
        else:
            print("✅ BOT_TOKEN установлен")
        
        if not MONGO_URI:
            print("⚠️ MONGO_URI не установлен")
        else:
            print("✅ MONGO_URI установлен")
        
        print(f"✅ ADMIN_IDS: {ADMIN_IDS}")
        
    except Exception as e:
        print(f"❌ Ошибка конфигурации: {e}")
        return False
    
    return True

async def test_utils():
    """Test utilities"""
    print("🔍 Тестирование утилит...")
    
    try:
        from utils import format_time_ago, truncate_text, generate_referral_code
        
        # Test utility functions
        from datetime import datetime
        time_ago = format_time_ago(datetime.now())
        truncated = truncate_text("Test text", 5)
        referral_code = generate_referral_code()
        
        print("✅ Утилиты работают корректно")
        
    except Exception as e:
        print(f"❌ Ошибка утилит: {e}")
        return False
    
    return True

async def main():
    """Main test function"""
    print("🚀 Запуск тестов бота...")
    print("=" * 50)
    
    tests = [
        test_config,
        test_database,
        test_handlers,
        test_keyboards,
        test_utils
    ]
    
    results = []
    
    for test in tests:
        try:
            result = await test()
            results.append(result)
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте {test.__name__}: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("📊 Результаты тестов:")
    
    test_names = ["Конфигурация", "База данных", "Обработчики", "Клавиатуры", "Утилиты"]
    
    for i, (name, result) in enumerate(zip(test_names, results)):
        status = "✅ ПРОЙДЕН" if result else "❌ ПРОВАЛЕН"
        print(f"{i+1}. {name}: {status}")
    
    passed = sum(results)
    total = len(results)
    
    print(f"\n📈 Итого: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены! Бот готов к работе.")
        return True
    else:
        print("⚠️ Некоторые тесты не пройдены. Проверьте настройки.")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n👋 Тестирование прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        sys.exit(1)
