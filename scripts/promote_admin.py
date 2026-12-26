import sys
from pathlib import Path
from getpass import getpass

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import User, UserRole


def main():
    email = input("Enter registered user email: ").strip().lower()

    if not email:
        print("Email is required.")
        return

    confirmation = getpass("Type PROMOTE_ADMIN to confirm: ")

    if confirmation != "PROMOTE_ADMIN":
        print("Operation cancelled.")
        return

    db = SessionLocal()

    try:
        user = db.scalar(select(User).where(User.email == email))

        if user is None:
            print("User not found.")
            return

        if user.role == UserRole.ADMIN:
            print("This user is already an admin.")
            return

        user.role = UserRole.ADMIN

        db.commit()

        print(f"{user.email} is now an ADMIN.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
