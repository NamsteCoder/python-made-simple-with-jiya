"""Create the first administrator. Run once:  python create_admin.py"""

import getpass

from app import database, security


def main():
    database.create_tables()
    username = input("Admin username: ").strip()
    password = getpass.getpass("Password (at least 8 characters): ")
    if len(username) < 3 or len(password) < 8:
        print("Username needs 3 characters and the password 8. Nothing was created.")
        return
    try:
        database.create_user(username, security.hash_password(password), "admin")
    except database.DuplicateError:
        print("That username already exists.")
        return
    print(f"Administrator '{username}' created.")


if __name__ == "__main__":
    main()
