"""
caster.py — Класс Нитяра (Caster) и протокол ArcaneInterface.
"""

from typing import Protocol, runtime_checkable
from src.artifacts import Artifact
from src.spells import Spell


@runtime_checkable
class ArcaneInterface(Protocol):
    """
    Структурный подтип (typing.Protocol).
    Любой класс с методами cast() и describe() автоматически реализует интерфейс.
    """
    def cast(self, caster, target) -> str: ...
    def describe(self) -> str: ...


class Caster:
    """Нитяр — маг, владеющий заклинаниями и артефактом."""

    def __init__(self, name: str, energy: float, artifact: Artifact | None = None):
        self.name     = name
        self.energy   = energy
        self.artifact = None
        self.__spell_book: dict[str, Spell] = {}

        if artifact:
            self.equip(artifact)

    # ── Книга заклинаний ──────────────────────────────────────────────────────

    def learn(self, spell: Spell) -> None:
        """Выучить заклинание."""
        self.__spell_book[spell.name] = spell
        print(f"  📖 {self.name} изучил «{spell.name}»")

    def forget(self, spell_name: str) -> None:
        """Забыть заклинание по имени."""
        if spell_name in self.__spell_book:
            del self.__spell_book[spell_name]
            print(f"  🗑 {self.name} забыл «{spell_name}»")
        else:
            print(f"  ⚠ Заклинание «{spell_name}» не найдено в книге")

    def cast(self, spell_name: str, target) -> str:
        """Применить заклинание из книги."""
        if spell_name not in self.__spell_book:
            return f"  ✗ {self.name}: заклинание «{spell_name}» не изучено"
        spell = self.__spell_book[spell_name]
        if self.energy < spell.cost:
            return f"  ✗ {self.name}: недостаточно энергии ({self.energy:.1f} < {spell.cost})"
        return spell.cast(self, target)

    # ── Артефакт ──────────────────────────────────────────────────────────────

    def equip(self, artifact: Artifact) -> None:
        """Экипировать артефакт. Предупреждает при замене."""
        if self.artifact is not None:
            print(f"  ⚠ {self.name}: замена артефакта «{self.artifact.name}» → «{artifact.name}»")
        self.artifact = artifact
        print(f"  🔮 {self.name} экипировал «{artifact.name}»")

    # ── Магические методы ─────────────────────────────────────────────────────

    def __len__(self) -> int:
        """Количество заклинаний в книге."""
        return len(self.__spell_book)

    def __repr__(self) -> str:
        return f"Caster(name={self.name!r}, energy={self.energy:.1f}, spells={len(self)})"

    def status(self) -> str:
        artifact_info = str(self.artifact) if self.artifact else "нет"
        return (f"\n{'='*50}\n"
                f"  Нитяр: {self.name}\n"
                f"  Энергия: {self.energy:.1f}\n"
                f"  Заклинаний: {len(self)}\n"
                f"  Артефакт: {artifact_info}\n"
                f"{'='*50}")
