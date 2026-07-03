from motor.motor_asyncio import AsyncIOMotorClient

# Connect to Local MongoDB
MONGO_DETAILS = "mongodb://localhost:27017"
client = AsyncIOMotorClient(MONGO_DETAILS)
database = client.vizzard_db

# Connect to Data Collections
users_collection = database.get_collection("users")
sessions_collection = database.get_collection("sessions")
history_collection = database.get_collection("history")
