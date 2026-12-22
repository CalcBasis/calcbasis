"""mechanical/F-3016 — oil volumes and mass of a cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BORE, ROD, ROD_FITS, areas
from ._oil import positive

CALC_ID = "mechanical/F-3016"

SHAPE = Source(
    title="CalcBasis derivation: volumes and masses of tubes and round bars",
    license_status="own_derivation",
    note="Areas times lengths; heads, piston and mounts are added as one mass.",
)


def _formula(v, ctx):
    piston, ring, rod = areas(v["bore_diameter"], v["rod_diameter"])  # cm²
    count, stroke = v["cylinder_count"], v["stroke"]
    # cm² x mm = 1e-4 L
    cap, annulus = piston * stroke / 1e4, ring * stroke / 1e4
    out = {
        "cap_volume": cap,
        "rod_side_volume": annulus,
        "rod_volume": rod * stroke / 1e4,
        "fill_extended": count * (cap + v["dead_volume"]),
        "fill_retracted": count * (annulus + v["dead_volume"]),
        "cycle_volume": count * (cap + annulus),
    }
    outer, barrel, length = v["barrel_outer_diameter"], v["barrel_length"], v["rod_length"]
    parts = (outer, barrel, length)
    if any(p is not None for p in parts):
        if any(p is None for p in parts):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the mass needs barrel_outer_diameter, barrel_length and rod_length.",
                hint="Leave all three out when only the oil volumes are wanted.",
            )
        if outer <= v["bore_diameter"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the barrel must be wider outside than its bore. No result is returned.",
                hint="Check that the two diameters were not swapped.",
            )
        steel = v["steel_density"] / 1e9  # kg/mm³
        out["barrel_mass"] = steel * math.pi / 4.0 * (outer**2 - v["bore_diameter"] ** 2) * barrel
        out["rod_mass"] = steel * math.pi / 4.0 * v["rod_diameter"] ** 2 * length
        out["dry_mass"] = out["barrel_mass"] + out["rod_mass"] + v["other_mass"]
        out["mass_extended"] = out["dry_mass"] + (cap + v["dead_volume"]) * v["oil_density"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil volume and mass of a hydraulic cylinder",
        version="1.0.0",
        summary=(
            "Oil that a hydraulic cylinder holds on both sides, the oil a set of cylinders needs for its first "
            "filling and for one double stroke, and the mass of a cylinder from its barrel, rod and other parts, "
            "dry and full of oil."
        ),
        keywords=(
            "cylinder oil volume",
            "cylinder weight",
            "first filling oil",
            "oil per stroke",
            "cylinder mass estimate",
            "油缸容积",
            "油缸重量",
            "油缸充液量",
            "每次行程用油量",
            "液压缸质量估算",
        ),
        inputs=(
            BORE,
            ROD,
            positive("stroke", "Stroke of the cylinder.", "mm", "s"),
            Param(
                "cylinder_count",
                "Number of equal cylinders.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one cylinder",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "dead_volume",
                "Oil in ports, cushions and lines of one cylinder that the stroke does not move.",
                unit="L",
                symbol="V_d",
                required=False,
                default=0.0,
                default_reason="stroke volume only",
                hard_min=0.0,
            ),
            positive(
                "barrel_outer_diameter", "Outer diameter of the barrel, to get the mass.", "mm", "D_a", required=False
            ),
            positive("barrel_length", "Length of the barrel.", "mm", "L_B", required=False),
            positive("rod_length", "Full length of the solid rod.", "mm", "L_K", required=False),
            Param(
                "other_mass",
                "Mass of heads, piston and mounts.",
                unit="kg",
                symbol="m_x",
                required=False,
                default=0.0,
                default_reason="barrel and rod only",
                hard_min=0.0,
            ),
            positive(
                "steel_density",
                "Density of the metal.",
                "kg/m**3",
                "ρ_s",
                required=False,
                default=7850.0,
                default_reason="structural steel",
            ),
            positive(
                "oil_density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("cap_volume", "Volume of the full stroke on the piston side.", "L", "V_1"),
            Output("rod_side_volume", "Volume of the full stroke on the rod side.", "L", "V_2"),
            Output("rod_volume", "Volume of the rod that moves in: the level in the tank follows it.", "L", "V_K"),
            Output("cycle_volume", "Oil the pump delivers for one double stroke of all cylinders.", "L", "V_c"),
            Output("fill_retracted", "Oil in all cylinders when they are in.", "L", "V_i"),
            Output("fill_extended", "Oil in all cylinders when they are out.", "L", "V_a"),
            Output("dry_mass", "Mass of one cylinder without oil.", "kg", "m_t"),
            Output("mass_extended", "Mass of one cylinder with oil, moved out.", "kg", "m_a"),
            Output("barrel_mass", "Mass of the barrel.", "kg", "m_B"),
            Output("rod_mass", "Mass of the rod.", "kg", "m_K"),
        ),
        formulas=(
            "A_1 = π·D²/4, A_2 = π·(D² − d²)/4",
            "V_1 = A_1·s, V_2 = A_2·s, V_K = V_1 − V_2",
            "V_c = z·(V_1 + V_2)",
            "V_i = z·(V_2 + V_d), V_a = z·(V_1 + V_d)",
            "m_B = ρ_s·π/4·(D_a² − D²)·L_B, m_K = ρ_s·π/4·d²·L_K",
            "m_t = m_B + m_K + m_x, m_a = m_t + ρ·(V_1 + V_d)",
        ),
        assumptions=(("Solid rod, and a piston thin enough to be counted with the other parts."),),
        limitations=(
            ("Oil that is pressed together by the working pressure comes on top; see mechanical/F-1203."),
            ("The weights of the maker replace this estimate as soon as they are known."),
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/F-3001",
            "mechanical/F-7005",
            "mechanical/F-7002",
            "mechanical/F-3118",
        ),
        formula=_formula,
    )
)
