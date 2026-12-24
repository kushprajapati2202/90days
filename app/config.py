import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb+srv://kushprajapati2202_db_user:VnImiBqq9umjV6Vasd@cluster0.wcna3yz.mongodb.net/?retryWrites=true&w=majority"
)
DATABASE_NAME = os.getenv("DATABASE_NAME", "workout90_db")
PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "0.0.0.0")

# 90-day plan start. Changing the date makes the app wipe progress and reseed,
# so data/workout_plan.csv must be updated to the same Day 1 date.
PLAN_START_DATE = "2027-01-01"
PLAN_DAY1_DISPLAY = "01 Jan"
PLAN_START_WEIGHT_KG = 92.8
