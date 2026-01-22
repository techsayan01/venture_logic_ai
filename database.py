from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

# Supabase connection string from environment variables
# Format: postgresql://postgres:[PASSWORD]@[HOST]:[PORT]/postgres
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    # Fallback/Warning for initial setup
    print("WARNING: DATABASE_URL not found in environment variables.")
    # Use sqlite for local dev if no Supabase URL yet, or fail.
    # We will use a dummy sqlite for now to prevent crashes during dry run
    DATABASE_URL = "sqlite:///./venture_logic.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
