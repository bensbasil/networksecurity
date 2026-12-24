import os
import ssl
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

uri = os.getenv("MONGO_DB_URL")

client = MongoClient(
    uri,
    serverSelectionTimeoutMS=10000
)

try:
    print(client.admin.command("ping"))
    print("MongoDB connection successful!")

except Exception as e:
    print(type(e).__name__, e)

finally:
    client.close()