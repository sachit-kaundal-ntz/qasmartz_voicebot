# from apscheduler.schedulers.background import BackgroundScheduler
# import pytz
# from datetime import datetime, timedelta

# scheduler = BackgroundScheduler()


# def start_scheduler():
#     if not scheduler.running:
#         scheduler.start()
#         print("APScheduler started")

# src/utils/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
import pytz

IST = pytz.timezone("Asia/Kolkata")

scheduler = BackgroundScheduler(
    timezone=IST
)

def start_scheduler():
    if not scheduler.running:
        scheduler.start()
        print("APScheduler started with IST timezone")

