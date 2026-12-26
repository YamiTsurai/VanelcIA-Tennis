"""Set a new password from the computer that holds the database.

    python -m app.reset_password
"""

import sys
from getpass import getpass

from sqlalchemy import delete, select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import Account, AuthSession


def main() -> None:
    with SessionLocal() as db:
        account = db.scalar(select(Account).limit(1))
        if account is None:
            sys.exit("There is no account yet. Create it in the web application")
        password = getpass("New password: ")
        if len(password) < 8:
            sys.exit("The password must have at least 8 characters")
        if getpass("Repeat it: ") != password:
            sys.exit("The passwords do not match")
        account.password_hash = hash_password(password)
        db.execute(delete(AuthSession))
        db.commit()
    print("Password changed. All devices were signed out")


if __name__ == "__main__":
    main()
