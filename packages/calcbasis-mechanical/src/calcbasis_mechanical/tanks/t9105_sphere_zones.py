"""mechanical/T-9105 — plate thickness of a storage sphere zone by zone, with the liquid head."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..vessels.v2003_sphere_thickness import UG27D, sphere_thickness
from ._common import CORROSION, GRAVITY, WATER, positive

CALC_ID = "mechanical/T-9105"
MAX_ZONES = 9


def _formula(v, ctx):
    d = v["diameter"]
    angles = [row["lower_angle"] for row in v["zones"]]
    if angles[-1] != 180.0 or any(b <= a for a, b in zip(angles, angles[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the angles must grow from the top zone down and end with 180° at the bottom.",
            hint="Angles count from the top of the sphere: 90° is the equator, 180° the bottom.",
        )
    level = v["liquid_level"]
    if level > d * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the level is above the top of the sphere.", hint="Check level and diameter."
        )
    density = WATER * v["specific_gravity"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    corroded = d * 500.0 + v["corrosion_allowance"]
    result: dict = {}
    upper, mass, thickest = 0.0, 0.0, 0.0
    for k, angle in enumerate(angles, start=1):
        lowest = d / 2.0 * (1.0 + math.cos(math.radians(angle)))
        pressure = v["gas_pressure"] + density * GRAVITY * max(level - lowest, 0.0) / 1e6
        if pressure > 0.665 * se:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pressure is above 0.665·S·E, where the thin-wall formula ends.",
                hint="Check the units of pressure and stress.",
            )
        t = sphere_thickness(pressure, se, corroded, True) + v["corrosion_allowance"]
        area = math.pi * d**2 / 2.0 * (math.cos(math.radians(upper)) - math.cos(math.radians(angle)))
        result[f"thickness_{k}"] = t
        mass += 7.85 * area * t / 1000.0
        thickest = max(thickest, t)
        upper = angle
    height = level
    liquid = math.pi * height**2 * (3.0 * d / 2.0 - height) / 3.0
    result |= {
        "largest_thickness": thickest,
        "bottom_pressure": v["gas_pressure"] + density * GRAVITY * level / 1e6,
        "shell_mass": mass,
        "liquid_volume": liquid,
        "liquid_mass": liquid * density / 1000.0,
        "volume": math.pi * d**3 / 6.0,
        "fill_ratio": 100.0 * liquid / (math.pi * d**3 / 6.0),
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Storage sphere plate thickness by zones",
        version="1.0.0",
        summary="Plate thickness of each zone of a spherical storage tank under gas pressure and the head of its liquid, with volume, mass of the liquid and mass of the shell.",
        keywords=(
            "storage sphere thickness zones",
            "Horton sphere plate thickness",
            "spherical tank liquid head",
            "LPG sphere wall thickness",
            "球罐分带壁厚",
            "球罐壳板厚度",
            "球形储罐 液柱静压力",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the sphere.", "m", "D"),
            positive("gas_pressure", "Design pressure of the gas at the top.", "MPa", "P_0"),
            positive("liquid_level", "Level of the liquid above the bottom.", "m", "h_L"),
            positive("specific_gravity", "Specific gravity of the liquid.", None, "G", hard_max=3.0),
            Param(
                "zones",
                "Zones of plates from the top down.",
                kind="table",
                min_rows=1,
                max_rows=MAX_ZONES,
                fields=(
                    Param(
                        "lower_angle",
                        "Lower edge of the zone, as an angle from the top at the centre of the sphere.",
                        unit="deg",
                        symbol="θ_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=180.0,
                    ),
                ),
            ),
            positive("allowable_stress", "Allowable stress of the plates.", "MPa", "S"),
            Param(
                "joint_efficiency",
                "Joint efficiency of the welds.",
                symbol="E",
                default=1.0,
                default_reason="welds with full radiography",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            CORROSION,
        ),
        outputs=(
            Output("largest_thickness", "Largest thickness of all zones.", "mm", "t_max"),
            *(
                Output(f"thickness_{k}", f"Thickness of zone {k}, with corrosion allowance.", "mm", f"t_{k}")
                for k in range(1, MAX_ZONES + 1)
            ),
            Output("bottom_pressure", "Pressure at the bottom.", "MPa", "P_b"),
            Output("shell_mass", "Mass of the plates at these thicknesses.", "t", "m_s"),
            Output("liquid_volume", "Volume of the liquid.", "m**3", "V_L"),
            Output("liquid_mass", "Mass of the liquid.", "t", "m_L"),
            Output("volume", "Volume of the sphere.", "m**3", "V"),
            Output("fill_ratio", "Liquid volume over sphere volume.", "percent", "φ"),
        ),
        formulas=(
            "z_i = D/2·(1 + cos θ_i), P_i = P_0 + 1000·G·g·(h_L − z_i), the head not below 0",
            "t_i = P_i·R/(2·S·E − 0.2·P_i) + CA, R = D/2 + CA",
            "A_i = π·D²/2·(cos θ_(i−1) − cos θ_i), m_s = Σ ρ·A_i·t_i, ρ = 7850 kg/m³",
            "V = π·D³/6, V_L = π·h_L²·(3·D/2 − h_L)/3, φ = V_L/V, m_L = 1000·G·V_L",
        ),
        assumptions=(
            "Each zone is as thick as its lowest edge needs. The head counts from the level to this edge.",
            "Pure membrane stress. The columns, wind and earthquake do not count here.",
        ),
        limitations=(
            "Thin shells only, up to a pressure of 0.665·S·E.",
            "The columns press on the equator zone and add local stress there. This often asks for a thicker plate.",
            "The water test can govern the lower zones, since water is heavier than liquefied gas. Run it again with G = 1 and the test values.",
            "Round up to the next plate and add the allowances for forming and mill tolerance.",
        ),
        sources=(
            UG27D,
            Source(
                title="Liquid head and area of the zones of a sphere",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Plain geometry and hydrostatics.",
            ),
        ),
        related=("mechanical/V-2003", "mechanical/V-3003"),
        formula=_formula,
    )
)
