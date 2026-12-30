from dataclasses import dataclass
from datetime import date


@dataclass
class Date:
    day: int
    month: int
    year: int

    @classmethod
    def current(cls):
        today = date.today()
        return cls(today.day, today.month, today.year)

    @classmethod
    def from_string(cls, text):
        return cls(*map(int, text.split("/")))

    def __str__(self):
        return f"{self.day:02d}/{self.month:02d}/{self.year}"
