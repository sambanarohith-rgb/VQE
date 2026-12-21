"""Unit tests for energy bookkeeping, independent of Qiskit."""

import pytest

from src.energy_validation import energy_error, is_within_tolerance, total_energy


def test_total_energy_adds_nuclear_repulsion():
    assert total_energy(-1.85, 0.71) == pytest.approx(-1.14)


def test_energy_error_is_absolute():
    assert energy_error(-1.1, -1.2) == pytest.approx(0.1)


def test_tolerance_boundary_is_inclusive():
    assert is_within_tolerance(-1.0, -1.0001, tolerance=0.0001)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_energies_are_rejected(value):
    with pytest.raises(ValueError):
        total_energy(value, 0.0)


def test_negative_tolerance_is_rejected():
    with pytest.raises(ValueError):
        is_within_tolerance(-1.0, -1.0, tolerance=-1.0)
