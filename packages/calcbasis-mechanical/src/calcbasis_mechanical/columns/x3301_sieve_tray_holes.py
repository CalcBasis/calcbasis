"""mechanical/X-3301 — hole pattern of a sieve tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, one_of, own, positive, scope_error

CALC_ID = "mechanical/X-3301"


PATTERN = own(
    "Area of circles in a regular pattern",
    "Derived from the unit cell of the pattern: each hole has the area p²·√3/2 (triangular) or p² (square).",
)


def _formula(v, ctx):
    name, d = one_of(CALC_ID, v, "pitch", "open_share"), v["hole_diameter"]
    full = math.pi / 4.0 / (math.sqrt(3.0) / 2.0 if v["pattern"] == "triangular" else 1.0)
    pitch = v["pitch"] if name == "pitch" else d * math.sqrt(full / v["open_share"])
    if pitch <= d * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the holes would touch.", "Take a larger pitch or a smaller open share.")
    share = full * (d / pitch) ** 2
    area = share * v["perforated_area"]
    out = {
        "open_area_share": share,
        "hole_pitch": pitch,
        "pitch_ratio": pitch / d,
        "hole_area": area,
        "holes": math.floor(area / (math.pi / 4.0 * (d / 1000.0) ** 2) + 1e-6),
        "ligament": pitch - d,
    }
    if out["holes"] < 1:
        raise scope_error(CALC_ID, "the area is too small for a single hole.", "Check area and hole diameter.")
    if v["gas_flow"] is not None:
        out["hole_velocity"] = v["gas_flow"] / 3600.0 / area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hole pattern of a sieve tray: pitch, open area and number of holes",
        version="1.0.0",
        summary=(
            "Open share, hole area and number of holes of a perforated plate from hole diameter and pitch, or the "
            "pitch for a wanted open share, with the gas velocity in the holes."
        ),
        keywords=(
            "sieve tray hole layout",
            "perforated plate open area",
            "triangular pitch holes",
            "number of holes on a tray",
            "hole pitch to diameter ratio",
            "hole velocity",
            "筛孔排列",
            "开孔率",
            "筛孔数",
            "孔中心距",
            "正三角形排列",
            "筛板布置",
            "孔速",
        ),
        inputs=(
            positive("hole_diameter", "Diameter of the holes.", "mm", "d_h"),
            positive("pitch", "Distance between the centres of neighbouring holes.", "mm", "p_h", required=False),
            inner_fraction("open_share", "Wanted hole area over perforated area.", "φ", required=False),
            Param(
                "pattern",
                "Pattern of the holes.",
                kind="choice",
                choices=("triangular", "square"),
                default="triangular",
                default_reason="usual on sieve trays",
            ),
            positive(
                "perforated_area",
                "Area of the tray that is drilled, without margins, weir zones and supports.",
                "m**2",
                "A_p",
            ),
            positive("gas_flow", "Volume flow of the gas at the state on the tray.", "m**3/h", "V", required=False),
        ),
        outputs=(
            Output("open_area_share", "Hole area over perforated area.", "1", "φ_h"),
            Output("hole_pitch", "Distance between the centres of the holes.", "mm", "p_u"),
            Output("pitch_ratio", "Pitch over hole diameter.", "1", "r_p"),
            Output("hole_area", "Area of all holes.", "m**2", "A_h"),
            Output("holes", "Number of holes, rounded down.", "1", "n_h"),
            Output("ligament", "Metal left between two holes.", "mm", "b_l"),
            Output("hole_velocity", "Velocity of the gas in the holes.", "m/s", "u_h"),
        ),
        formulas=(
            "triangular: φ_h = π/(2·3^(1/2))·(d_h/p_u)²",
            "square: φ_h = π/4·(d_h/p_u)²",
            "p_u = p_h, or from φ_h = φ",
            "A_h = φ_h·A_p, n_h = A_h/(π·d_h²/4)",
            "r_p = p_u/d_h, b_l = p_u − d_h, u_h = V/A_h",
        ),
        assumptions=("The pattern fills the whole perforated area; the loss at its edge is left out.",),
        limitations=(
            "On the drawing some of the holes fall away at margins and support beams.",
            ("Weeping, pressure drop and entrainment need checks of their own: mechanical/S-4005, S-4004 and S-4006."),
            "The thinnest ligament has to suit the punching or drilling of the plate.",
        ),
        sources=(PATTERN,),
        related=(
            "mechanical/S-4005",
            "mechanical/S-4004",
            "mechanical/X-3302",
            "mechanical/S-4001",
        ),
        formula=_formula,
    )
)
