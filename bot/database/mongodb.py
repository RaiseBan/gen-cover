from motor.motor_asyncio import AsyncIOMotorClient
from bot.config import MONGODB_URI, MONGO_DB_NAME


class MongoDB:
    client = None
    db = None

    @classmethod
    async def connect(cls):
        cls.client = AsyncIOMotorClient(MONGODB_URI)
        cls.db = cls.client[MONGO_DB_NAME]

    @classmethod
    async def close(cls):
        if cls.client:
            cls.client.close()

    @classmethod
    def get_collection(cls, name):
        return cls.db[name]