"""
spells.py — Заклинания Нитяров.
Принципы ООП: Наследование, Полиморфизм.
"""

from abc import ABC, abstractmethod
from enum import Enum


class Rarity(Enum):
    COMMON    = "обычное"
    RARE      = "редкое"
    LEGENDARY = "легендарное"


class Spell(ABC):
    """Абстрактный базовый класс всех заклинаний."""

    def __init__(self, name: str, cost: float, rarity: Rarity = Rarity.COMMON):
        self.name   = name
        self.cost   = cost
        self.rarity = rarity

    @abstractmethod
    def cast(self, caster, target) -> str:
        """Применить заклинание. caster — источник, target — цель."""

    @abstractmethod
    def describe(self) -> str:
        """Описание заклинания."""

    def __gt__(self, other: "Spell") -> bool:
        """Сравнение заклинаний по редкости и стоимости."""
        rank = {Rarity.COMMON: 0, Rarity.RARE: 1, Rarity.LEGENDARY: 2}
        if rank[self.rarity] != rank[other.rarity]:
            return rank[self.rarity] > rank[other.rarity]
        return self.cost > other.cost

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, cost={self.cost}, rarity={self.rarity.value})"


# ── Конкретные заклинания ─────────────────────────────────────────────────────

class WeaveSpell(Spell):
    """Создаёт связь между объектами. Стоимость списывается с кастера."""

    def __init__(self, name: str, cost: float, rarity: Rarity = Rarity.COMMON, bond_strength: float = 1.0):
        super().__init__(name, cost, rarity)
        self.bond_strength = bond_strength

    def cast(self, caster, target) -> str:
        caster.energy = max(0.0, caster.energy - self.cost)
        return (f"✦ {caster.name} сплетает «{self.name}» → {target}: "
                f"сила связи {self.bond_strength:.1f} "
                f"[энергия кастера: {caster.energy:.1f}]")

    def describe(self) -> str:
        return f"Заклинание Плетения «{self.name}» ({self.rarity.value}): создаёт связь силой {self.bond_strength}."


class CutSpell(Spell):
    """Снижает стабильность цели."""

    def __init__(self, name: str, cost: float, rarity: Rarity = Rarity.COMMON, severity: float = 0.1):
        super().__init__(name, cost, rarity)
        self.severity = severity

    def cast(self, caster, target) -> str:
        caster.energy = max(0.0, caster.energy - self.cost)
        return (f"✂ {caster.name} разрезает «{self.name}» → {target}: "
                f"стабильность снижена на {self.severity:.2f} "
                f"[энергия кастера: {caster.energy:.1f}]")

    def describe(self) -> str:
        return f"Заклинание Разреза «{self.name}» ({self.rarity.value}): снижает стабильность на {self.severity}."


class BindSpell(Spell):
    """Накладывает постоянный эффект на цель."""

    def __init__(self, name: str, cost: float, rarity: Rarity = Rarity.COMMON, effect: str = "замедление"):
        super().__init__(name, cost, rarity)
        self.effect = effect

    def cast(self, caster, target) -> str:
        caster.energy = max(0.0, caster.energy - self.cost)
        return (f"⛓ {caster.name} связывает «{self.name}» → {target}: "
                f"эффект «{self.effect}» применён "
                f"[энергия кастера: {caster.energy:.1f}]")

    def describe(self) -> str:
        return f"Заклинание Привязки «{self.name}» ({self.rarity.value}): эффект «{self.effect}»."


class LegendaryWeaveSpell(WeaveSpell):
    """
    Усиленное заклинание Плетения — наследует WeaveSpell.
    MRO: LegendaryWeaveSpell → WeaveSpell → Spell → ABC → object
    """

    def __init__(self, name: str, cost: float, multiplier: float = 2.5):
        super().__init__(name, cost, rarity=Rarity.LEGENDARY, bond_strength=multiplier * 10)
        self.multiplier = multiplier

    def cast(self, caster, target) -> str:
        # Вызываем родительский cast() и усиливаем результат
        base_result = super().cast(caster, target)
        return f"★★★ ЛЕГЕНДАРНЫЙ УДАР (×{self.multiplier}) | {base_result}"

    def describe(self) -> str:
        return (f"Легендарное Плетение «{self.name}»: "
                f"усиленный эффект ×{self.multiplier}. "
                f"MRO: {[c.__name__ for c in type(self).__mro__]}")


class CombinedSpell(Spell):
    """
    Паттерн Composite: объединяет несколько заклинаний в одно.
    Все заклинания из списка применяются последовательно за один cast().
    """

    def __init__(self, name: str, spells: list[Spell]):
        total_cost = sum(s.cost for s in spells)
        super().__init__(name, total_cost, Rarity.RARE)
        self._spells = spells

    def cast(self, caster, target) -> str:
        results = [f"◈ КОМБО «{self.name}»:"]
        for spell in self._spells:
            results.append("  " + spell.cast(caster, target))
        return "\n".join(results)

    def describe(self) -> str:
        parts = ", ".join(s.name for s in self._spells)
        return f"Комбо-заклинание «{self.name}»: включает [{parts}]."


# ── Полиморфная функция ───────────────────────────────────────────────────────

def execute_all(spells: list, caster, target) -> None:
    """
    Duck typing: вызывает cast() для любого объекта в списке,
    не проверяя тип через isinstance().
    """
    for spell in spells:
        print(spell.cast(caster, target))
