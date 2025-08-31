#!/usr/bin/env python3
"""
Setup script for the Telegram bot
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} завершено")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при {description.lower()}: {e}")
        print(f"Вывод: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Требуется Python 3.8 или выше")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def install_dependencies():
    """Install Python dependencies"""
    if not run_command("pip install -r requirements.txt", "Установка зависимостей"):
        return False
    return True

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if env_file.exists():
        print("✅ Файл .env уже существует")
        return True
    
    example_file = Path("env_example.txt")
    if not example_file.exists():
        print("❌ Файл env_example.txt не найден")
        return False
    
    # Copy example file
    with open(example_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Файл .env создан на основе env_example.txt")
    print("📝 Не забудьте отредактировать .env файл с вашими настройками!")
    return True

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker найден")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️  Docker не найден. Для запуска с Docker установите Docker Desktop")
    return False

def main():
    """Main setup function"""
    print("🚀 Настройка Telegram бота для анонимных вопросов")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Не удалось установить зависимости")
        sys.exit(1)
    
    # Create .env file
    if not create_env_file():
        print("❌ Не удалось создать .env файл")
        sys.exit(1)
    
    # Check Docker
    docker_available = check_docker()
    
    print("\n" + "=" * 50)
    print("✅ Настройка завершена!")
    print("\n📋 Следующие шаги:")
    print("1. Отредактируйте файл .env с вашими настройками")
    print("2. Получите токен бота у @BotFather")
    print("3. Настройте MongoDB (локально или MongoDB Atlas)")
    print("4. Запустите бота:")
    
    if docker_available:
        print("   - С Docker: docker-compose up -d")
        print("   - Без Docker: python run.py")
    else:
        print("   - python run.py")
    
    print("\n📖 Подробная инструкция в файле README.md")
    print("🌐 Для бесплатного хостинга используйте Railway или Render")

if __name__ == "__main__":
    main()
