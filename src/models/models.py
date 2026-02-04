from sqlalchemy import Column, Integer, String, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, DateTime
from src.database.database import Base 
Base = declarative_base()
 
class CSVProcessing(Base):
    __tablename__ = "csv_processing"
 
    id = Column(Integer, primary_key=True, index=True)
    csv_name = Column(String(255), nullable=False)
    date = Column(String(20), nullable=False)  
    time = Column(String(20), nullable=False)
    records = Column(Integer, nullable=False)
    status = Column(String(50), nullable=False)
 
class User(Base):
    __tablename__ = "users"
 
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
 
class CallRecord(Base):
    __tablename__ = "call_records"
   
    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(String, unique=True, index=True)
    csv_process_id = Column(Integer, index=True)
    name = Column(String)
    phone_number = Column(String)
    email = Column(String)
    was_answered = Column(Boolean, default=False)
    recording_url = Column(String, nullable=True)
    summary = Column(Text, nullable=True)
    status = Column(String,nullable=False)


class ScheduledCall(Base):
    __tablename__ = "scheduled_calls"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, nullable=False)
    name = Column(String)
    scheduled_time = Column(DateTime, nullable=False)
    status = Column(String, default="PENDING")  