from sqlalchemy import text
from app.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("AEGIS X Database Connected!")
        print("Test Result:", result.scalar())

except Exception as error:
    print("Database Connection Failed!")
    print(error)