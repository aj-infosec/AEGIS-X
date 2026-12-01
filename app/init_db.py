from app.database import Base, engine
from app.models import Asset, Alert, Incident, User


def init_database():
    print("Creating AEGIS X database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":
    init_database()