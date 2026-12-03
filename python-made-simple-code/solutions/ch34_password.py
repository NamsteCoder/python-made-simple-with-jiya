class Password:
    MIN_LENGTH = 8

    def __init__(self, password):
        self.__password = password

    def matches(self, attempt):
        return attempt == self.__password

    def change(self, old, new):
        if not self.matches(old) or len(new) < Password.MIN_LENGTH:
            return False
        self.__password = new
        return True


secret = Password("mango-tree")
print(secret.matches("mango"))
print(secret.matches("mango-tree"))
print(secret.change("wrong", "blue-kettle-77"))
print(secret.change("mango-tree", "short"))
print(secret.change("mango-tree", "blue-kettle-77"))
print(secret.matches("blue-kettle-77"))
