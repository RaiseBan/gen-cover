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


class ResumeModel:
    collection_name = 'resumes'

    @classmethod
    async def create(cls, user_id, title, content, resume_type='text'):
        collection = MongoDB.get_collection(cls.collection_name)
        resume = {
            'user_id': user_id,
            'title': title,
            'content': content,
            'type': resume_type,
            'is_active': False,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = await collection.insert_one(resume)
        return str(result.inserted_id)

    @classmethod
    async def get_user_resumes(cls, user_id):
        collection = MongoDB.get_collection(cls.collection_name)
        cursor = collection.find({'user_id': user_id}).sort('created_at', -1)
        return await cursor.to_list(length=100)

    @classmethod
    async def get_active(cls, user_id):
        collection = MongoDB.get_collection(cls.collection_name)
        return await collection.find_one({'user_id': user_id, 'is_active': True})

    @classmethod
    async def set_active(cls, user_id, resume_id):
        from bson import ObjectId
        collection = MongoDB.get_collection(cls.collection_name)

        await collection.update_many(
            {'user_id': user_id},
            {'$set': {'is_active': False}}
        )

        result = await collection.update_one(
            {'_id': ObjectId(resume_id), 'user_id': user_id},
            {'$set': {'is_active': True}}
        )
        return result.modified_count > 0

    @classmethod
    async def delete(cls, user_id, resume_id):
        from bson import ObjectId
        collection = MongoDB.get_collection(cls.collection_name)
        result = await collection.delete_one({'_id': ObjectId(resume_id), 'user_id': user_id})
        return result.deleted_count > 0

    @classmethod
    async def update_content(cls, user_id, resume_id, content):
        from bson import ObjectId
        collection = MongoDB.get_collection(cls.collection_name)
        result = await collection.update_one(
            {'_id': ObjectId(resume_id), 'user_id': user_id},
            {'$set': {'content': content, 'updated_at': datetime.utcnow()}}
        )
        return result.modified_count > 0