from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql+psycopg2://postgres:print@localhost:5432/qasmartz"
 
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
 
Base = declarative_base()
# database.py or main.py


 
 
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()