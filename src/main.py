"""
main.py — Демонстрационный сценарий «Кодекс Нитей».
Показывает все 4 принципа ООП в едином сценарии.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.threads import EnergyThread, FormThread, TimeThread
from src.spells import (WeaveSpell, CutSpell, BindSpell,
                        LegendaryWeaveSpell, CombinedSpell,
                        Rarity, execute_all)
from src.artifacts import CrystalCore, RuneMatrix
from src.caster import Caster, ArcaneInterface


def separator(title: str = ""):
    print(f"\n{'─'*55}")
    if title:
        print(f"  {title}")
        print(f"{'─'*55}")


def main():
    print("╔═══════════════════════════════════════════════════╗")
    print("║        КОДЕКС НИТЕЙ — МАГИЧЕСКИЙ ДВИЖОК          ║")
    print("╚═══════════════════════════════════════════════════╝")

    # ── 1. Создание нитей ─────────────────────────────────────────────────────
    separator("1. НИТИ РЕАЛЬНОСТИ (Инкапсуляция)")

    e_thread = EnergyThread("Огонь",   frequency=440.0, stability=0.9, charge=1.8)
    f_thread = FormThread  ("Камень",  frequency=220.0, stability=0.7, rigidity=0.6)
    t_thread = TimeThread  ("Время",   frequency=333.0, stability=0.8, epoch=3)

    print(e_thread)
    print(f_thread)
    print(t_thread)

    # Перегрузка оператора +
    merged = e_thread + f_thread
    print(f"\n  Слияние: {merged}")

    # Демонстрация защиты (инкапсуляция)
    print("\n  Попытка установить некорректную частоту:")
    try:
        e_thread.frequency = -10
    except ValueError as ex:
        print(f"  ✗ ValueError: {ex}")

    # ── 2. Создание нитяров ───────────────────────────────────────────────────
    separator("2. НИТЯРЫ (Абстракция)")

    varn = Caster("Архимаг Варн", energy=200.0)
    sel  = Caster("Ученица Сел",  energy=40.0)

    # Экипировка артефактов
    rune_matrix  = RuneMatrix(capacity=3)
    crystal_core = CrystalCore()

    varn.equip(rune_matrix)
    sel.equip(crystal_core)

    # Замена артефакта (должно выдать предупреждение)
    print("\n  Попытка заменить артефакт Варна:")
    varn.equip(RuneMatrix(capacity=5))  # выведет предупреждение

    # Снова ставим оригинальный
    varn.equip(rune_matrix)

    # Активация артефактов
    print(f"\n  Активация CrystalCore на нити Огня: {crystal_core.activate(e_thread):.2f}")
    rune_matrix.store(e_thread)
    rune_matrix.store(f_thread)
    print(f"  Активация RuneMatrix на нити Времени: {rune_matrix.activate(t_thread):.2f}")

    # ── 3. Заклинания ─────────────────────────────────────────────────────────
    separator("3. ЗАКЛИНАНИЯ (Наследование)")

    w_spell  = WeaveSpell("Нить Судьбы",    cost=10.0, bond_strength=3.0)
    c_spell  = CutSpell  ("Разрыв Формы",   cost=8.0,  severity=0.25)
    b_spell  = BindSpell ("Путы Времени",   cost=5.0,  effect="стазис")
    leg      = LegendaryWeaveSpell("Разлом Реальности", cost=50.0, multiplier=3.0)
    combo    = CombinedSpell("Тройной Удар", [w_spell, c_spell, b_spell])

    print(w_spell.describe())
    print(c_spell.describe())
    print(b_spell.describe())
    print(leg.describe())

    # MRO
    print(f"\n  MRO LegendaryWeaveSpell: "
          f"{[c.__name__ for c in LegendaryWeaveSpell.__mro__]}")

    # ── 4. Изучение заклинаний ────────────────────────────────────────────────
    separator("4. КНИГА ЗАКЛИНАНИЙ")

    varn.learn(leg)
    varn.learn(combo)
    sel.learn(w_spell)
    sel.learn(c_spell)
    sel.learn(b_spell)

    # ── 5. ДУЭЛЬ ─────────────────────────────────────────────────────────────
    separator("5. ДУЭЛЬ НИТЯРОВ (Полиморфизм)")

    print(f"\n  Варн атакует Сел:")
    print(varn.cast("Разлом Реальности",  sel.name))
    print(varn.cast("Тройной Удар",       sel.name))

    print(f"\n  Сел атакует Варна:")
    print(sel.cast("Нить Судьбы",   varn.name))
    print(sel.cast("Разрыв Формы",  varn.name))
    print(sel.cast("Путы Времени",  varn.name))

    # ── 6. Duck typing ────────────────────────────────────────────────────────
    separator("6. DUCK TYPING — execute_all()")

    mixed_spells = [w_spell, c_spell, b_spell, combo]
    print("  Все заклинания через единый интерфейс:")
    execute_all(mixed_spells, sel, "тренировочная мишень")

    # Проверка ArcaneInterface
    print(f"\n  w_spell является ArcaneInterface? {isinstance(w_spell, ArcaneInterface)}")

    # Сравнение заклинаний
    print(f"  leg > w_spell? {leg > w_spell}  (легендарное > обычное)")

    # ── 7. Итоговый отчёт ────────────────────────────────────────────────────
    separator("7. ИТОГОВЫЙ ОТЧЁТ")
    print(varn.status())
    print(sel.status())

    print("\n✅ Все принципы ООП продемонстрированы успешно.")


if __name__ == "__main__":
    main()
