import os
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "tododb")

client: AsyncIOMotorClient = None


async def connect_db():
    global client
    client = AsyncIOMotorClient(MONGO_URI)
    # Ping to verify connection
    await client.admin.command("ping")
    print(f"Connected to MongoDB at {MONGO_URI}, database: {DB_NAME}")


async def close_db():
    global client
    if client is not None:
        client.close()
        print("MongoDB connection closed.")


def get_database() -> AsyncIOMotorDatabase:
    return client[DB_NAME]


def get_todos_collection():
    return get_database()["todos"]