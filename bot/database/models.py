from datetime import datetime
from bot.database.mongodb import MongoDB


class UserModel:
    collection_name = 'users'

    @classmethod
    async def create_or_update(cls, user_id, username=None, first_name=None):
        collection = MongoDB.get_collection(cls.collection_name)
        await collection.update_one(
            {'user_id': user_id},
            {
                '$set': {
                    'username': username,
                    'first_name': first_name,
                    'last_activity': datetime.utcnow()
                },
                '$setOnInsert': {
                    'created_at': datetime.utcnow()
                }
            },
            upsert=True
        )

    @classmethod
    async def get(cls, user_id):
        collection = MongoDB.get_collection(cls.collection_name)
        return await collection.find_one({'user_id': user_id})