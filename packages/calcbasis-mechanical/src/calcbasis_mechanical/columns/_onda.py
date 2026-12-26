"""Mass transfer in random packing by the equations of Onda, Takeuchi and Okumoto. SI units: m, s, kg."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._billet import G
from ._common import one_of, positive

REVIEW = Source(
    title="A Review on Gas-Liquid Mass Transfer Coefficients in Packed-Bed Columns",
    publisher="ChemEngineering 5 (2021) 43, MDPI",
    year=2021,
    license_status="method_cited",
    url="https://www.mdpi.com/2305-7084/5/3/43",
    note="Equations of K. Onda, H. Takeuchi and Y. Okumoto (1968), with their constants and scatter.",
)
AIR_STRIPPING = Source(
    title="Design Guide 1110-1-3: Air Stripping",
    publisher="U.S. Army Corps of Engineers",
    license_status="method_cited",
    url="https://apps.dtic.mil/sti/pdfs/ADA402937.pdf",
    note="Same equations, with a worked example for benzene in water.",
)
CRITICAL = {"ceramic": 61.0, "steel": 75.0, "polyethylene": 33.0, "pvc": 40.0, "carbon": 56.0}  # mN/m


def material() -> tuple[Param, ...]:
    return (
        Param(
            "packing_material",
            "Material of the packing, for its critical surface tension.",
            kind="choice",
            choices=tuple(CRITICAL),
            required=False,
        ),
        positive(
            "critical_tension",
            "Critical surface tension of another material, instead of packing_material.",
            "mN/m",
            "σ_c",
            required=False,
        ),
        positive(
            "packing_size",
            "Nominal size of the packing.",
            "mm",
            "d_n",
            hard_max=200.0,
        ),
    )


def critical_tension(calc_id: str, v) -> float:
    name = one_of(calc_id, v, "packing_material", "critical_tension")
    return CRITICAL[v[name]] if name == "packing_material" else v[name]


def transfer(calc_id: str, v, up: float, down: float) -> dict[str, float]:
    """Wetted surface (1/m) and coefficients (m/s, on concentrations) for the velocities of gas and liquid."""
    a, size = v["packing_area"], v["packing_size"] / 1000.0
    rho, mu = v["liquid_density"], v["liquid_viscosity"] / 1000.0
    load = down * rho
    reynolds = load / (a * mu)
    froude = down**2 * a / G
    weber = load**2 / (rho * v["surface_tension"] / 1000.0 * a)
    pull = critical_tension(calc_id, v) / v["surface_tension"]
    share = 1.0 - math.exp(-1.45 * pull**0.75 * reynolds**0.1 * froude**-0.05 * weber**0.2)
    wet = share * a
    in_liquid = (
        0.0051
        * (load / (wet * mu)) ** (2.0 / 3.0)
        * (mu / (rho * v["liquid_diffusivity"])) ** -0.5
        * (a * size) ** 0.4
        * (mu * G / rho) ** (1.0 / 3.0)
    )
    gas_mu, gas_d = v["gas_viscosity"] / 1000.0, v["gas_diffusivity"]
    in_gas = (
        (5.23 if size > 0.015 else 2.0)
        * (up * v["gas_density"] / (a * gas_mu)) ** 0.7
        * (gas_mu / (v["gas_density"] * gas_d)) ** (1.0 / 3.0)
        * (a * size) ** -2.0
        * a
        * gas_d
    )
    return {
        "reynolds": reynolds,
        "wetted_share": share,
        "wetted_area": wet,
        "liquid_coefficient": in_liquid,
        "gas_coefficient": in_gas,
    }


def overall(parts: dict[str, float], henry: float) -> tuple[float, float]:
    """Overall coefficient of the liquid (m/s) and the share of the resistance that lies in the liquid."""
    whole = 1.0 / (1.0 / parts["liquid_coefficient"] + 1.0 / (henry * parts["gas_coefficient"]))
    return whole, whole / parts["liquid_coefficient"]
