import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token
BOT_TOKEN = os.getenv('BOT_TOKEN')

# MongoDB Configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = 'anonymous_qa_bot'

# Admin Configuration
ADMIN_IDS = [int(id.strip()) for id in os.getenv('ADMIN_IDS', '').split(',') if id.strip()]

# Bot Configuration
BOT_USERNAME = os.getenv('BOT_USERNAME', '')
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')

# Referral Configuration
REFERRAL_BONUS = 100  # Points for referral
