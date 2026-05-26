"""
tests/test_algorithms.py
Автоматические тесты для модулей «Кодекс Нитей».
Coverage target: ≥ 90%
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import logging
from unittest.mock import patch, MagicMock, call

from src.threads import Thread, EnergyThread, FormThread, TimeThread
from src.spells import (WeaveSpell, CutSpell, BindSpell,
                        LegendaryWeaveSpell, CombinedSpell, Rarity, execute_all)
from src.artifacts import CrystalCore, RuneMatrix
from src.caster import Caster, ArcaneInterface


# ══════════════════════════════════════════════════════════════════════════════
# ФИКСТУРЫ
# ══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def basic_thread():
    return Thread("Тест", 100.0, 0.5)

@pytest.fixture
def energy_thread():
    return EnergyThread("Огонь", 440.0, 0.9, charge=2.0)

@pytest.fixture
def form_thread():
    return FormThread("Камень", 220.0, 0.7, rigidity=0.5)

@pytest.fixture
def time_thread():
    return TimeThread("Время", 333.0, 0.8, epoch=2)

@pytest.fixture
def weave_spell():
    return WeaveSpell("Нить Судьбы", cost=10.0, bond_strength=3.0)

@pytest.fixture
def cut_spell():
    return CutSpell("Разрыв", cost=8.0, severity=0.2)

@pytest.fixture
def bind_spell():
    return BindSpell("Путы", cost=5.0, effect="стазис")

@pytest.fixture
def legendary_spell():
    return LegendaryWeaveSpell("Разлом", cost=50.0, multiplier=3.0)

@pytest.fixture
def crystal():
    return CrystalCore()

@pytest.fixture
def matrix():
    return RuneMatrix(capacity=3)

@pytest.fixture
def varn(weave_spell, legendary_spell):
    c = Caster("Варн", energy=200.0)
    c.learn(weave_spell)
    c.learn(legendary_spell)
    return c

@pytest.fixture
def sel(cut_spell, bind_spell):
    c = Caster("Сел", energy=40.0)
    c.learn(cut_spell)
    c.learn(bind_spell)
    return c


# ══════════════════════════════════════════════════════════════════════════════
# ТЕСТЫ: Thread — Инкапсуляция
# ══════════════════════════════════════════════════════════════════════════════

class TestThread:

    def test_thread_creates_with_valid_values(self, basic_thread):
        """Happy path: корректное создание нити."""
        assert basic_thread.name == "Тест"
        assert basic_thread.frequency == 100.0
        assert basic_thread.stability == 0.5

    def test_thread_energy_calculated_correctly(self, basic_thread):
        """Энергия = частота × стабильность."""
        assert basic_thread.energy == pytest.approx(50.0)

    def test_thread_raises_value_error_on_negative_frequency(self, basic_thread):
        """Отрицательная частота → ValueError."""
        with pytest.raises(ValueError, match="frequency"):
            basic_thread.frequency = -1.0

    def test_thread_raises_value_error_on_zero_frequency(self):
        """Нулевая частота → ValueError (минимум 0.1)."""
        with pytest.raises(ValueError):
            Thread("X", 0.0, 0.5)

    def test_thread_raises_value_error_on_frequency_too_high(self, basic_thread):
        """Частота > 999.9 → ValueError."""
        with pytest.raises(ValueError):
            basic_thread.frequency = 1000.0

    def test_thread_raises_value_error_on_stability_below_zero(self, basic_thread):
        """Стабильность < 0 → ValueError."""
        with pytest.raises(ValueError, match="stability"):
            basic_thread.stability = -0.1

    def test_thread_raises_value_error_on_stability_above_one(self, basic_thread):
        """Стабильность > 1 → ValueError."""
        with pytest.raises(ValueError):
            basic_thread.stability = 1.1

    def test_thread_boundary_frequency_min(self):
        """Граничное значение: минимальная частота 0.1."""
        t = Thread("Min", 0.1, 0.5)
        assert t.frequency == 0.1

    def test_thread_boundary_frequency_max(self):
        """Граничное значение: максимальная частота 999.9."""
        t = Thread("Max", 999.9, 0.5)
        assert t.frequency == 999.9

    def test_thread_boundary_stability_zero(self):
        """Граничное значение: стабильность 0.0."""
        t = Thread("Z", 100.0, 0.0)
        assert t.stability == 0.0

    def test_thread_boundary_stability_one(self):
        """Граничное значение: стабильность 1.0."""
        t = Thread("O", 100.0, 1.0)
        assert t.stability == 1.0

    def test_thread_resonate_returns_sum_of_energies(self, basic_thread):
        """resonate() возвращает сумму энергий двух нитей."""
        other = Thread("Другая", 200.0, 0.5)
        assert basic_thread.resonate(other) == pytest.approx(50.0 + 100.0)

    def test_thread_add_operator_creates_new_thread(self, basic_thread, form_thread):
        """Оператор + создаёт новую нить."""
        merged = basic_thread + form_thread
        assert isinstance(merged, Thread)
        assert "+" in merged.name

    def test_thread_str_contains_name(self, basic_thread):
        """__str__ содержит имя нити."""
        assert "Тест" in str(basic_thread)

    def test_thread_repr(self, basic_thread):
        """__repr__ содержит Thread(."""
        assert "Thread(" in repr(basic_thread)


class TestEnergyThread:

    def test_energy_thread_resonate_multiplied_by_charge(self, energy_thread, basic_thread):
        """EnergyThread.resonate() учитывает заряд."""
        result = energy_thread.resonate(basic_thread)
        base = energy_thread.energy + basic_thread.energy
        assert result == pytest.approx(base * energy_thread.charge)

    def test_energy_thread_str_contains_charge(self, energy_thread):
        assert "заряд" in str(energy_thread)


class TestFormThread:

    def test_form_thread_resonate_reduced_by_rigidity(self, form_thread, basic_thread):
        """FormThread.resonate() снижает энергию из-за жёсткости."""
        result = form_thread.resonate(basic_thread)
        base = form_thread.energy + basic_thread.energy
        expected = base * (1.0 - form_thread.rigidity * 0.3)
        assert result == pytest.approx(expected)


class TestTimeThread:

    def test_time_thread_resonate_increased_by_epoch(self, time_thread, basic_thread):
        """TimeThread.resonate() усиливает энергию по эпохе."""
        result = time_thread.resonate(basic_thread)
        base = time_thread.energy + basic_thread.energy
        expected = base * (1.0 + time_thread.epoch * 0.1)
        assert result == pytest.approx(expected)


# ══════════════════════════════════════════════════════════════════════════════
# ТЕСТЫ: Spell — Наследование и Полиморфизм
# ══════════════════════════════════════════════════════════════════════════════

class TestWeaveSpell:

    def test_weave_spell_cast_reduces_caster_energy(self, weave_spell, varn):
        """cast() списывает стоимость с энергии кастера."""
        initial = varn.energy
        weave_spell.cast(varn, "цель")
        assert varn.energy == pytest.approx(initial - weave_spell.cost)

    def test_weave_spell_cast_returns_string(self, weave_spell, varn):
        """cast() возвращает строку."""
        result = weave_spell.cast(varn, "цель")
        assert isinstance(result, str)
        assert "цель" in result

    def test_weave_spell_describe_returns_string(self, weave_spell):
        assert isinstance(weave_spell.describe(), str)

    def test_weave_spell_caster_energy_not_negative(self, weave_spell):
        """Энергия кастера не уходит в минус."""
        poor = Caster("Бедный", energy=1.0)
        weave_spell.cast(poor, "цель")
        assert poor.energy >= 0.0


class TestCutSpell:

    def test_cut_spell_cast_mentions_severity(self, cut_spell, sel):
        result = cut_spell.cast(sel, "мишень")
        assert "0.20" in result or "стабильность" in result

    def test_cut_spell_describe(self, cut_spell):
        assert "Разреза" in cut_spell.describe()


class TestBindSpell:

    def test_bind_spell_effect_in_output(self, bind_spell, sel):
        result = bind_spell.cast(sel, "мишень")
        assert "стазис" in result

    def test_bind_spell_describe(self, bind_spell):
        assert "стазис" in bind_spell.describe()


class TestLegendaryWeaveSpell:

    def test_legendary_spell_is_legendary_rarity(self, legendary_spell):
        assert legendary_spell.rarity == Rarity.LEGENDARY

    def test_legendary_spell_cast_contains_marker(self, legendary_spell, varn):
        result = legendary_spell.cast(varn, "цель")
        assert "★★★" in result or "ЛЕГЕНДАРНЫЙ" in result

    def test_legendary_spell_greater_than_common(self, legendary_spell, weave_spell):
        """Легендарное > обычное."""
        assert legendary_spell > weave_spell

    def test_common_not_greater_than_legendary(self, weave_spell, legendary_spell):
        assert not (weave_spell > legendary_spell)

    def test_legendary_mro_order(self):
        mro = [c.__name__ for c in LegendaryWeaveSpell.__mro__]
        assert mro[0] == "LegendaryWeaveSpell"
        assert mro[1] == "WeaveSpell"
        assert mro[2] == "Spell"


class TestCombinedSpell:

    def test_combined_spell_calls_all_sub_spells(self, weave_spell, cut_spell, varn):
        """CombinedSpell применяет все дочерние заклинания."""
        combo = CombinedSpell("Тест-Комбо", [weave_spell, cut_spell])
        initial_energy = varn.energy
        result = combo.cast(varn, "цель")
        assert varn.energy < initial_energy
        assert isinstance(result, str)

    def test_combined_spell_cost_is_sum(self, weave_spell, cut_spell):
        combo = CombinedSpell("Комбо", [weave_spell, cut_spell])
        assert combo.cost == pytest.approx(weave_spell.cost + cut_spell.cost)

    def test_execute_all_duck_typing(self, weave_spell, cut_spell, sel):
        """execute_all() работает через duck typing, без isinstance."""
        import io
        from contextlib import redirect_stdout
        f = io.StringIO()
        with redirect_stdout(f):
            execute_all([weave_spell, cut_spell], sel, "мишень")
        output = f.getvalue()
        assert len(output) > 0


# ══════════════════════════════════════════════════════════════════════════════
# ТЕСТЫ: Artifact — Абстракция
# ══════════════════════════════════════════════════════════════════════════════

class TestCrystalCore:

    def test_crystal_activate_amplifies_energy(self, crystal, basic_thread):
        """CrystalCore усиливает энергию в 1.5 раза."""
        expected = basic_thread.energy * CrystalCore.AMPLIFY
        assert crystal.activate(basic_thread) == pytest.approx(expected)

    def test_crystal_activate_reduces_durability(self, crystal, basic_thread):
        initial = crystal.durability
        crystal.activate(basic_thread)
        assert crystal.durability == pytest.approx(initial - CrystalCore.WEAR)

    def test_crystal_broken_returns_zero(self, crystal, basic_thread):
        """Сломанный артефакт возвращает 0."""
        crystal.durability = 0.0
        assert crystal.activate(basic_thread) == 0.0

    def test_crystal_str(self, crystal):
        assert "Кристальное" in str(crystal)


class TestRuneMatrix:

    def test_matrix_store_adds_thread(self, matrix, basic_thread):
        result = matrix.store(basic_thread)
        assert result is True

    def test_matrix_store_overflow_returns_false(self, matrix, basic_thread):
        """Переполнение матрицы → False."""
        for _ in range(matrix.capacity):
            matrix.store(basic_thread)
        result = matrix.store(basic_thread)
        assert result is False

    def test_matrix_activate_sums_energies(self, matrix, basic_thread, energy_thread):
        matrix.store(energy_thread)
        result = matrix.activate(basic_thread)
        assert result == pytest.approx(basic_thread.energy + energy_thread.energy)

    def test_matrix_activate_broken(self, matrix, basic_thread):
        matrix.durability = 0.0
        assert matrix.activate(basic_thread) == 0.0


# ══════════════════════════════════════════════════════════════════════════════
# ТЕСТЫ: Caster
# ══════════════════════════════════════════════════════════════════════════════

class TestCaster:

    def test_caster_learn_increases_len(self, varn, bind_spell):
        before = len(varn)
        varn.learn(bind_spell)
        assert len(varn) == before + 1

    def test_caster_forget_removes_spell(self, sel, cut_spell):
        sel.forget("Разрыв")
        assert len(sel) == 1

    def test_caster_forget_unknown_spell(self, sel, capsys):
        sel.forget("Несуществующее")
        captured = capsys.readouterr()
        assert "не найдено" in captured.out

    def test_caster_cast_known_spell(self, varn):
        result = varn.cast("Нить Судьбы", "мишень")
        assert isinstance(result, str)

    def test_caster_cast_unknown_spell(self, varn):
        result = varn.cast("Неизвестное", "мишень")
        assert "не изучено" in result

    def test_caster_cast_insufficient_energy(self, legendary_spell):
        """Кастер без энергии не может применить заклинание."""
        poor = Caster("Бедняк", energy=1.0)
        poor.learn(legendary_spell)
        result = poor.cast("Разлом", "цель")
        assert "недостаточно" in result

    def test_caster_equip_warning_on_replace(self, varn, crystal, matrix, capsys):
        varn.equip(crystal)
        varn.equip(matrix)
        captured = capsys.readouterr()
        assert "замена" in captured.out

    def test_caster_len(self, varn):
        assert len(varn) == 2

    def test_caster_repr(self, varn):
        assert "Варн" in repr(varn)

    def test_caster_arcane_interface(self, weave_spell):
        """Заклинание реализует ArcaneInterface (Protocol)."""
        assert isinstance(weave_spell, ArcaneInterface)


# ══════════════════════════════════════════════════════════════════════════════
# ТЕСТЫ: Логирование
# ══════════════════════════════════════════════════════════════════════════════

class TestLogging:

    def test_invalid_frequency_logs_error(self):
        """При некорректной частоте записывается ERROR в лог."""
        with patch('src.threads.logging') as mock_log:
            t = Thread("X", 100.0, 0.5)
            try:
                t.frequency = -5
            except ValueError:
                pass
            mock_log.error.assert_called_once()
            call_args = mock_log.error.call_args[0][0]
            assert "frequency" in call_args

    def test_invalid_stability_logs_error(self):
        """При некорректной стабильности записывается ERROR в лог."""
        with patch('src.threads.logging') as mock_log:
            t = Thread("X", 100.0, 0.5)
            try:
                t.stability = 2.0
            except ValueError:
                pass
            mock_log.error.assert_called_once()
            call_args = mock_log.error.call_args[0][0]
            assert "stability" in call_args


# ══════════════════════════════════════════════════════════════════════════════
# ТЕСТЫ: Mock
# ══════════════════════════════════════════════════════════════════════════════

class TestMock:

    def test_mock_crystal_activate_called_with_thread(self, basic_thread):
        """MagicMock: проверяем, что activate() вызван с правильным аргументом."""
        mock_artifact = MagicMock(spec=CrystalCore)
        mock_artifact.name = "Мок-артефакт"
        mock_artifact.activate.return_value = 99.9

        caster = Caster("Маг", energy=100.0, artifact=mock_artifact)
        result = caster.artifact.activate(basic_thread)

        assert result == 99.9
        mock_artifact.activate.assert_called_once_with(basic_thread)

    def test_mock_spell_cast_called(self, varn):
        """patch: заменяем cast() на мок и проверяем вызов."""
        with patch.object(WeaveSpell, 'cast', return_value="мок-результат") as mock_cast:
            spell = WeaveSpell("Тест", cost=5.0)
            result = spell.cast(varn, "цель")
            assert result == "мок-результат"
            mock_cast.assert_called_once()

    def test_mock_side_effect_raises_exception(self, basic_thread):
        """side_effect: мок бросает исключение при вызове."""
        mock_artifact = MagicMock(spec=CrystalCore)
        mock_artifact.activate.side_effect = RuntimeError("Артефакт сломан")

        with pytest.raises(RuntimeError, match="Артефакт сломан"):
            mock_artifact.activate(basic_thread)

    def test_magic_mock_tracks_calls(self, varn):
        """MagicMock отслеживает все вызовы."""
        mock_spell = MagicMock()
        mock_spell.cost = 5.0
        mock_spell.cast.return_value = "ok"

        mock_spell.cast(varn, "цель1")
        mock_spell.cast(varn, "цель2")

        assert mock_spell.cast.call_count == 2

    def test_patch_logging_in_thread(self):
        """patch: перехватываем logging.error через unittest.mock."""
        with patch('src.threads.logging.error') as mock_error:
            try:
                Thread("Bad", -1.0, 0.5)
            except ValueError:
                pass
            mock_error.assert_called_once()
            assert "frequency" in mock_error.call_args[0][0]
