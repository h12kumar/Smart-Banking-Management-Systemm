import math
import random


class Admin:
    def __init__(self, admin_id, username, password_hash, is_super_admin):
        self.admin_id = admin_id
        self.username = username
        self.password_hash = password_hash
        self.is_super_admin = is_super_admin

    @classmethod
    def create(cls, username, password, is_super_admin=False):
        return cls(f"ADM{random.randint(1000, 9999)}", username,
                   cls.hash_password(password), is_super_admin)

    @staticmethod
    def hash_password(password):
        # Same demo hash as the C++ code, so existing admins.dat still works.
        # It is NOT secure.
        value = 0
        for byte in password.encode():
            char = byte - 256 if byte > 127 else byte  # C++ signed char
            value = int(math.fmod(value * 31 + char, 1000000))
        return f"HASH{value}"

    def authenticate(self, username, password):
        return (self.username == username
                and self.password_hash == self.hash_password(password))

    def display_info(self):
        print(f"Admin ID: {self.admin_id}")
        print(f"Username: {self.username}")
        print(f"Type: {'Super Admin' if self.is_super_admin else 'Admin'}")

    def to_file_string(self):
        return "|".join([self.admin_id, self.username, self.password_hash,
                         "1" if self.is_super_admin else "0"])

    @classmethod
    def from_file_string(cls, line):
        parts = line.split("|")
        parts += [""] * (4 - len(parts))
        return cls(parts[0], parts[1], parts[2], parts[3] == "1")
