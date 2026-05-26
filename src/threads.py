"""
threads.py — Нити Реальности.
Принцип ООП: Инкапсуляция.
"""

import logging

logging.basicConfig(
    filename='error.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


class Thread:
    """
    Базовая нить реальности.
    Внутренние поля скрыты, доступ только через @property с валидацией.
    """

    def __init__(self, name: str, frequency: float, stability: float):
        self.__name = name
        self.frequency = frequency    # через сеттер
        self.stability = stability    # через сеттер

    # ── name ──────────────────────────────────────────────────────────────────
    @property
    def name(self) -> str:
        return self.__name

    # ── frequency ─────────────────────────────────────────────────────────────
    @property
    def frequency(self) -> float:
        return self.__frequency

    @frequency.setter
    def frequency(self, value: float):
        if not (0.1 <= value <= 999.9):
            msg = f"frequency {value} вне диапазона [0.1, 999.9]"
            logging.error(msg)
            raise ValueError(msg)
        self.__frequency = float(value)

    # ── stability ─────────────────────────────────────────────────────────────
    @property
    def stability(self) -> float:
        return self.__stability

    @stability.setter
    def stability(self, value: float):
        if not (0.0 <= value <= 1.0):
            msg = f"stability {value} вне диапазона [0.0, 1.0]"
            logging.error(msg)
            raise ValueError(msg)
        self.__stability = float(value)

    # ── вычисленные свойства ──────────────────────────────────────────────────
    @property
    def energy(self) -> float:
        """Энергия нити = частота × стабильность."""
        return self.__frequency * self.__stability

    # ── взаимодействие ────────────────────────────────────────────────────────
    def resonate(self, other: "Thread") -> float:
        """Суммарная энергия резонанса двух нитей."""
        return self.energy + other.energy

    def __add__(self, other: "Thread") -> "Thread":
        """Слияние двух нитей в новую."""
        new_freq = min((self.frequency + other.frequency) / 2, 999.9)
        new_stab = (self.stability + other.stability) / 2
        return Thread(f"{self.name}+{other.name}", new_freq, new_stab)

    def __repr__(self) -> str:
        return (f"Thread(name={self.__name!r}, "
                f"frequency={self.__frequency}, "
                f"stability={self.__stability})")

    def __str__(self) -> str:
        return (f"[Нить «{self.__name}»] "
                f"частота={self.__frequency:.1f} | "
                f"стабильность={self.__stability:.2f} | "
                f"энергия={self.energy:.2f}")


# ── Подклассы ─────────────────────────────────────────────────────────────────

class EnergyThread(Thread):
    """Нить Энергии — несёт заряд."""

    def __init__(self, name: str, frequency: float, stability: float, charge: float = 1.0):
        super().__init__(name, frequency, stability)
        self.charge = charge  # дополнительное поле

    def resonate(self, other: Thread) -> float:
        """Энергетический резонанс усилен зарядом."""
        base = super().resonate(other)
        return base * self.charge

    def __str__(self) -> str:
        return super().__str__() + f" | заряд={self.charge:.2f}"


class FormThread(Thread):
    """Нить Формы — определяет структуру объекта."""

    def __init__(self, name: str, frequency: float, stability: float, rigidity: float = 0.5):
        super().__init__(name, frequency, stability)
        self.rigidity = rigidity  # жёсткость формы

    def resonate(self, other: Thread) -> float:
        """Резонанс формы ослаблен жёсткостью."""
        base = super().resonate(other)
        return base * (1.0 - self.rigidity * 0.3)

    def __str__(self) -> str:
        return super().__str__() + f" | жёсткость={self.rigidity:.2f}"


class TimeThread(Thread):
    """Нить Времени — управляет темпоральными потоками."""

    def __init__(self, name: str, frequency: float, stability: float, epoch: int = 1):
        super().__init__(name, frequency, stability)
        self.epoch = epoch  # эпоха нити

    def resonate(self, other: Thread) -> float:
        """Временной резонанс зависит от эпохи."""
        base = super().resonate(other)
        return base * (1.0 + self.epoch * 0.1)

    def __str__(self) -> str:
        return super().__str__() + f" | эпоха={self.epoch}"
