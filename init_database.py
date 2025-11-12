from database import init_db, engine
import models

if __name__=="__main__":
    print("Initializing database...")

    init_db()
    print("Database initialized successfully")
    