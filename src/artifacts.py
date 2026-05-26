"""
artifacts.py — Артефакты-Исполнители.
Принцип ООП: Абстракция.
"""

from abc import ABC, abstractmethod
from src.threads import Thread


class Artifact(ABC):
    """Абстрактный базовый класс артефакта."""

    def __init__(self, name: str, durability: float = 100.0):
        self.name = name
        self.__durability = durability

    @property
    def durability(self) -> float:
        return self.__durability

    @durability.setter
    def durability(self, value: float):
        self.__durability = max(0.0, value)

    @abstractmethod
    def activate(self, thread: Thread) -> float:
        """Активировать артефакт на нити. Возвращает результирующую энергию."""

    def is_broken(self) -> bool:
        return self.__durability <= 0

    def __str__(self) -> str:
        return f"[Артефакт «{self.name}»] прочность={self.__durability:.1f}"


class CrystalCore(Artifact):
    """
    Кристальное Ядро — усиливает резонанс нити на коэффициент 1.5.
    Каждая активация снижает прочность на 2.
    """
    AMPLIFY = 1.5
    WEAR    = 2.0

    def __init__(self):
        super().__init__("Кристальное Ядро", durability=100.0)

    def activate(self, thread: Thread) -> float:
        if self.is_broken():
            return 0.0
        self.durability -= self.WEAR
        return thread.energy * self.AMPLIFY

    def __str__(self) -> str:
        return super().__str__() + f" | коэф. усиления ×{self.AMPLIFY}"


class RuneMatrix(Artifact):
    """
    Рунная Матрица — накапливает нити и суммирует их энергию при активации.
    """

    def __init__(self, capacity: int = 5):
        super().__init__("Рунная Матрица", durability=200.0)
        self.capacity  = capacity
        self._stored: list[Thread] = []

    def store(self, thread: Thread) -> bool:
        """Сохранить нить. Возвращает True, если успешно."""
        if len(self._stored) >= self.capacity:
            print(f"  ⚠ Матрица заполнена ({self.capacity} нитей)")
            return False
        self._stored.append(thread)
        return True

    def activate(self, thread: Thread) -> float:
        """Суммирует энергию всех накопленных нитей + переданной."""
        if self.is_broken():
            return 0.0
        self.durability -= 1.0
        total = thread.energy + sum(t.energy for t in self._stored)
        return total

    def __str__(self) -> str:
        return super().__str__() + f" | нитей: {len(self._stored)}/{self.capacity}"
