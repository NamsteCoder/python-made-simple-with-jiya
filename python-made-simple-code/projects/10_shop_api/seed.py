"""Create an administrator and a few products. Run once:  python seed.py"""

import getpass

from app import catalog, database, security

PRODUCTS = [
    ("Python Made Simple (paperback)", "The book you are holding.", 49900, 25),
    ("Mechanical keyboard", "Tactile switches, USB-C.", 349900, 8),
    ("Laptop stand", "Aluminium, folds flat.", 129900, 3),
    ("Sticker pack", "Twelve programming stickers.", 9900, 100),
]


def main():
    database.create_tables()
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Password (at least 8 characters): ")
    if "@" not in email or len(password) < 8:
        print("That email or password will not do. Nothing was created.")
        return
    try:
        database.create_user(email, security.hash_password(password), "admin")
        for product in PRODUCTS:
            catalog.create_product(*product)
    except database.DuplicateError as error:
        print(f"{error}. Has the seed already been run?")
        return
    print(f"Administrator {email} and {len(PRODUCTS)} products created.")


if __name__ == "__main__":
    main()
