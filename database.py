from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

#SQlite database URL 
DATABASE_URL = "sqlite:///./pharma_ghost.db"

engine = create_engine(DATABASE_URL, connect_args= {"check_same_thread": False})
SessionLocal = sessionmaker(autocommit = False, autoflush=False, bind = engine)
Base = declarative_base()

def init_db():
    #Initializing database tabels
    Base.metadata.create_all(bind=engine)
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()