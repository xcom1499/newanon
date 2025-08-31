from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, ConnectionFailure
import asyncio
from datetime import datetime
import uuid
from config import MONGO_URI, DATABASE_NAME

class Database:
    def __init__(self):
        try:
            self.client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            # Test connection
            self.client.admin.command('ping')
            self.db = self.client[DATABASE_NAME]
            
            # Collections
            self.users = self.db.users
            self.questions = self.db.questions
            self.channels = self.db.channels
            self.referrals = self.db.referrals
            self.ad_posts = self.db.ad_posts
            
            # Create indexes
            self._create_indexes()
        except ConnectionFailure:
            print("❌ Не удалось подключиться к MongoDB. Проверьте URI и доступность базы данных.")
            raise
    
    def _create_indexes(self):
        """Create database indexes"""
        try:
            self.users.create_index("user_id", unique=True)
            self.users.create_index("referral_code", unique=True)
            self.questions.create_index("question_id", unique=True)
            self.questions.create_index("owner_id")
            self.questions.create_index("asker_id")
            self.channels.create_index("channel_id", unique=True)
            self.referrals.create_index("referral_code", unique=True)
            self.ad_posts.create_index("post_id", unique=True)
        except Exception as e:
            print(f"⚠️ Ошибка при создании индексов: {e}")
    
    async def add_user(self, user_id: int, username: str = None, first_name: str = None):
        """Add new user to database"""
        try:
            user_data = {
                "user_id": user_id,
                "username": username,
                "first_name": first_name,
                "joined_at": datetime.now(),
                "referral_code": str(uuid.uuid4())[:8],
                "referred_by": None,
                "points": 0,
                "is_active": True
            }
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.users.insert_one, user_data)
            return True
        except DuplicateKeyError:
            return False
        except Exception as e:
            print(f"❌ Ошибка при добавлении пользователя: {e}")
            return False
    
    async def get_user(self, user_id: int):
        """Get user by user_id"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self.users.find_one, {"user_id": user_id})
        except Exception as e:
            print(f"❌ Ошибка при получении пользователя: {e}")
            return None
    
    async def update_user(self, user_id: int, update_data: dict):
        """Update user data"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.users.update_one, {"user_id": user_id}, {"$set": update_data})
        except Exception as e:
            print(f"❌ Ошибка при обновлении пользователя: {e}")
    
    async def get_user_stats(self):
        """Get total users count"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self.users.count_documents, {"is_active": True})
        except Exception as e:
            print(f"❌ Ошибка при получении статистики: {e}")
            return 0
    
    async def get_all_user_ids(self):
        """Get all user IDs for export"""
        try:
            loop = asyncio.get_event_loop()
            users = await loop.run_in_executor(None, self.users.find, {"is_active": True}, {"user_id": 1})
            return [user["user_id"] for user in users]
        except Exception as e:
            print(f"❌ Ошибка при получении списка пользователей: {e}")
            return []
    
    async def add_question(self, owner_id: int, asker_id: int, question_text: str):
        """Add new question"""
        try:
            question_data = {
                "question_id": str(uuid.uuid4()),
                "owner_id": owner_id,
                "asker_id": asker_id,
                "question_text": question_text,
                "answer_text": None,
                "asked_at": datetime.now(),
                "answered_at": None,
                "is_answered": False
            }
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.questions.insert_one, question_data)
            return question_data["question_id"]
        except Exception as e:
            print(f"❌ Ошибка при добавлении вопроса: {e}")
            return None
    
    async def get_user_questions(self, user_id: int):
        """Get questions for specific user"""
        try:
            loop = asyncio.get_event_loop()
            questions = await loop.run_in_executor(None, self.questions.find, {"owner_id": user_id, "is_answered": False})
            return list(questions)
        except Exception as e:
            print(f"❌ Ошибка при получении вопросов: {e}")
            return []
    
    async def get_question(self, question_id: str):
        """Get question by ID"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self.questions.find_one, {"question_id": question_id})
        except Exception as e:
            print(f"❌ Ошибка при получении вопроса: {e}")
            return None
    
    async def answer_question(self, question_id: str, answer_text: str):
        """Answer a question"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.questions.update_one,
                {"question_id": question_id},
                {
                    "$set": {
                        "answer_text": answer_text,
                        "answered_at": datetime.now(),
                        "is_answered": True
                    }
                }
            )
        except Exception as e:
            print(f"❌ Ошибка при ответе на вопрос: {e}")
    
    async def get_question_asker(self, question_id: str):
        """Get asker ID for a question"""
        try:
            loop = asyncio.get_event_loop()
            question = await loop.run_in_executor(None, self.questions.find_one, {"question_id": question_id})
            return question["asker_id"] if question else None
        except Exception as e:
            print(f"❌ Ошибка при получении автора вопроса: {e}")
            return None
    
    async def add_channel(self, channel_id: str, channel_title: str, channel_username: str):
        """Add sponsored channel"""
        try:
            channel_data = {
                "channel_id": channel_id,
                "channel_title": channel_title,
                "channel_username": channel_username,
                "added_at": datetime.now(),
                "subscribers_count": 0
            }
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.channels.insert_one, channel_data)
            return True
        except DuplicateKeyError:
            return False
        except Exception as e:
            print(f"❌ Ошибка при добавлении канала: {e}")
            return False
    
    async def get_channels(self):
        """Get all channels"""
        try:
            loop = asyncio.get_event_loop()
            channels = await loop.run_in_executor(None, self.channels.find)
            return list(channels)
        except Exception as e:
            print(f"❌ Ошибка при получении каналов: {e}")
            return []
    
    async def update_channel_stats(self, channel_id: str, subscribers_count: int):
        """Update channel subscribers count"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.channels.update_one,
                {"channel_id": channel_id},
                {"$set": {"subscribers_count": subscribers_count}}
            )
        except Exception as e:
            print(f"❌ Ошибка при обновлении статистики канала: {e}")
    
    async def add_referral(self, referrer_id: int, referred_id: int):
        """Add referral relationship"""
        try:
            referral_data = {
                "referrer_id": referrer_id,
                "referred_id": referred_id,
                "created_at": datetime.now()
            }
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.referrals.insert_one, referral_data)
        except Exception as e:
            print(f"❌ Ошибка при добавлении реферала: {e}")
    
    async def get_referral_stats(self, user_id: int):
        """Get referral statistics for user"""
        try:
            loop = asyncio.get_event_loop()
            referred_count = await loop.run_in_executor(None, self.referrals.count_documents, {"referrer_id": user_id})
            return referred_count
        except Exception as e:
            print(f"❌ Ошибка при получении статистики рефералов: {e}")
            return 0
    
    async def add_ad_post(self, post_text: str, post_type: str = "text"):
        """Add advertising post"""
        try:
            post_data = {
                "post_id": str(uuid.uuid4()),
                "post_text": post_text,
                "post_type": post_type,
                "created_at": datetime.now(),
                "is_active": True,
                "display_count": 0
            }
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.ad_posts.insert_one, post_data)
            return post_data["post_id"]
        except Exception as e:
            print(f"❌ Ошибка при добавлении рекламного поста: {e}")
            return None
    
    async def get_ad_posts(self):
        """Get all active ad posts"""
        try:
            loop = asyncio.get_event_loop()
            posts = await loop.run_in_executor(None, lambda: list(self.ad_posts.find({"is_active": True}).sort("created_at", 1)))
            return posts
        except Exception as e:
            print(f"❌ Ошибка при получении рекламных постов: {e}")
            return []
    
    async def increment_ad_display(self, post_id: str):
        """Increment ad post display count"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.ad_posts.update_one,
                {"post_id": post_id},
                {"$inc": {"display_count": 1}}
            )
        except Exception as e:
            print(f"❌ Ошибка при увеличении счетчика показов: {e}")
    
    async def get_ad_post_by_index(self, index: int):
        """Get ad post by display index"""
        try:
            loop = asyncio.get_event_loop()
            posts = await loop.run_in_executor(None, lambda: list(self.ad_posts.find({"is_active": True}).sort("created_at", 1)))
            if posts and index < len(posts):
                return posts[index]
            return None
        except Exception as e:
            print(f"❌ Ошибка при получении рекламного поста по индексу: {e}")
            return None

# Global database instance
db = Database()
