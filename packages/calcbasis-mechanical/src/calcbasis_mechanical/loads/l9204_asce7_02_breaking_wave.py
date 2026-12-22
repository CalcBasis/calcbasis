"""mechanical/L-9204 — breaking wave loads on piles and walls, ASCE 7-02 5.3.3.4."""

from __future__ import annotations

from math import radians, sin

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-9204"

PRESSURE = {"I": 1.6, "II": 2.8, "III": 3.2, "IV": 3.5}  # Table 5-2
DRAG = {"round_pile": 1.75, "square_pile": 2.25}


def _formula(v, ctx):
    warn_edition(ctx)
    gamma, ds = v["water_weight"], 0.65 * v["flood_height"]
    if v["stillwater_depth"] is not None:
        ds = v["stillwater_depth"]
    wave = 0.78 * ds
    out = {"wave_height": wave, "stillwater_design_depth": ds}
    if v["member"] in DRAG:
        width = v["width"] * (1.4 if v["member"] == "square_pile" else 1.0)
        out["wave_force"] = 0.5 * gamma * DRAG[v["member"]] * width * wave**2
        out["force_moment"] = out["wave_force"] * ds
        return out
    cp = PRESSURE[v["structure_category"]]
    line = 1.1 * cp * gamma * ds**2 + (1.9 if v["water_behind"] == "yes" else 2.4) * gamma * ds**2
    line *= sin(radians(v["wall_slope"])) ** 2 * sin(radians(v["approach_angle"])) ** 2
    out |= {
        "wave_force": line * v["width"],
        "force_per_length": line,
        "peak_pressure": (cp + 1.2) * gamma * ds,
        "pressure_coefficient": cp,
        "reflected_crest": 1.2 * ds,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Breaking wave force on piles and walls (ASCE 7-02)",
        version="1.0.0",
        summary="Breaking wave height and force on a vertical pile or a wall in a flood to ASCE 7-02, with the peak shock pressure and the reductions for sloped walls and oblique waves.",
        keywords=(
            "ASCE 7-02",
            "breaking wave load",
            "wave force on pile",
            "wave force on wall",
            "coastal flood",
            "stillwater depth",
            "V zone",
            "shock pressure",
            "波浪力",
            "破碎波",
            "波浪荷载",
            "海岸洪水",
        ),
        inputs=(
            Param(
                "member",
                "Round pile, square pile or wall.",
                kind="choice",
                choices=("round_pile", "square_pile", "wall"),
            ),
            Param(
                "flood_height",
                "Base flood elevation, with waves, above the ground.",
                unit="m",
                symbol="BFE-G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stillwater_depth",
                "Local stillwater depth from a closer study, instead of 0.65 times the flood height.",
                unit="m",
                symbol="d_s0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Diameter of a round pile, side of a square pile, or length of the wall.",
                unit="m",
                symbol="b",
                default=1.0,
                default_reason="Force per metre of wall.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_weight",
                "Unit weight of water: 9.80 kN/m³ fresh, 10.05 kN/m³ salt.",
                unit="kN/m^3",
                symbol="γ_w",
                default=10.05,
                default_reason="Salt water.",
                hard_min=9.0,
                hard_max=13.0,
            ),
            Param(
                "structure_category",
                "Structure category of Table 1-1, for walls.",
                kind="choice",
                choices=tuple(PRESSURE),
                default="II",
                default_reason="Ordinary structure.",
            ),
            Param(
                "water_behind",
                "Free water behind the wall at the stillwater level.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Dry behind the wall.",
            ),
            Param(
                "wall_slope",
                "Angle between the wall and the horizontal.",
                unit="deg",
                symbol="α_v",
                default=90.0,
                default_reason="Vertical wall.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "approach_angle",
                "Horizontal angle between the direction of the waves and the wall.",
                unit="deg",
                symbol="α_h",
                default=90.0,
                default_reason="Waves square to the wall.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("wave_force", "Horizontal force of the breaking wave, at the stillwater level.", "kN", "F_w"),
            Output("force_per_length", "Force per metre of wall.", "kN/m", "F_t"),
            Output("wave_height", "Breaking wave height.", "m", "H_b"),
            Output("stillwater_design_depth", "Local stillwater depth.", "m", "d_s"),
            Output("peak_pressure", "Largest combined wave pressure on a vertical wall.", "kPa", "P_max"),
            Output("pressure_coefficient", "Dynamic pressure coefficient.", "1", "C_p"),
            Output("reflected_crest", "Crest of the reflected wave above the stillwater level.", "m", "h_r"),
            Output("force_moment", "Moment of the pile force about the ground.", "kN*m", "M_w"),
        ),
        formulas=(
            "d_s = 0.65 (BFE − G), H_b = 0.78 d_s",
            "pile: F_w = 0.5 γ_w C_D D H_b², C_D = 1.75 round, 2.25 square with D = 1.4 b",
            "wall: P_max = (C_p + 1.2) γ_w d_s",
            "wall: F_t = (1.1 C_p + 2.4) γ_w d_s², with 1.9 instead of 2.4 for water behind the wall",
            "F_t sin² α_v sin² α_h, C_p = 1.6, 2.8, 3.2, 3.5 for categories I to IV",
        ),
        assumptions=(
            "The wave is as high as the depth allows and breaks on the member.",
            "The force acts near the stillwater level.",
        ),
        limitations=(
            "When both angles are below 90° the two reductions are multiplied, which the standard does not say; set one of them to 90° to be on the safe side.",
            "Broken and nonbreaking waves, uplift, run-up and scour are not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "5.3.3.4.1 to 5.3.3.4.4, Table 5-2, Eq. 5-2 to 5-9",
                "Breaking wave height and forces on piles and walls.",
            ),
        ),
        related=("mechanical/L-9203",),
        formula=_formula,
    )
)
