#!/usr/bin/env python3
"""
Simple script to run the Telegram bot
"""

import os
import sys
import asyncio
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['BOT_TOKEN']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Отсутствуют обязательные переменные окружения:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n📝 Создайте файл .env на основе env_example.txt")
        return False
    
    return True

def main():
    """Main function"""
    print("🤖 Запуск Telegram бота для анонимных вопросов...")
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    try:
        # Import and run main function
        from main import main as bot_main
        asyncio.run(bot_main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
