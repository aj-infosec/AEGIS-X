from getpass import getpass

from app.database import SessionLocal
from app.models import User
from app.security import hash_password


db = SessionLocal()

try:
    if db.query(User).filter(User.role == "admin").first():
        print("Admin account already exists.")
    else:
        username = input("Admin username: ").strip()
        email = input("Admin email: ").strip().lower()

        if not username or len(username) > 50:
            raise ValueError("Invalid username.")

        if not email or len(email) > 255 or "@" not in email:
            raise ValueError("Invalid email.")

        if db.query(User).filter(
            (User.username == username) |
            (User.email == email)
        ).first():
            raise ValueError("Username or email already exists.")

        password = getpass("Admin password: ")
        confirm = getpass("Confirm password: ")

        if len(password) < 12 or len(password) > 128:
            raise ValueError("Password must be 12-128 characters.")

        if password != confirm:
            raise ValueError("Passwords do not match.")

        admin = User(
            username=username,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully.")

except Exception:
    db.rollback()
    raise

finally:
    db.close()