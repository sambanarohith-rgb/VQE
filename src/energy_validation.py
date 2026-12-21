"""Small, dependency-free helpers for validating reported VQE energies."""

from math import isfinite


def total_energy(electronic_energy: float, nuclear_repulsion_energy: float) -> float:
    """Convert an electronic eigenvalue into the molecular total energy (Hartree)."""
    energy = float(electronic_energy) + float(nuclear_repulsion_energy)
    if not isfinite(energy):
        raise ValueError("Total energy must be finite.")
    return energy


def energy_error(computed_energy: float, reference_energy: float) -> float:
    """Return the absolute energy error in Hartree."""
    computed = float(computed_energy)
    reference = float(reference_energy)
    if not isfinite(computed) or not isfinite(reference):
        raise ValueError("Energies must be finite.")
    return abs(computed - reference)


def is_within_tolerance(
    computed_energy: float, reference_energy: float, tolerance: float = 1e-6
) -> bool:
    """Whether two energies agree within an absolute Hartree tolerance."""
    if tolerance < 0 or not isfinite(float(tolerance)):
        raise ValueError("Tolerance must be a finite, non-negative number.")
    return energy_error(computed_energy, reference_energy) <= tolerance
