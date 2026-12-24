"""mechanical/R-3305 — Shear steel against punching of a slab (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import _read, positive
from ._abroad import SCOPE_EN, en1992
from ._punch_en import PUNCHING, read_punching

CALC_ID = "mechanical/R-3305"
LARGEST_GAIN = 1.5  # k_max of A1:2014


def _formula(v, ctx):
    p = read_punching(v, CALC_ID)
    d, f = p.d, v["concrete_strength"]
    radial, around, legs = v["radial_spacing"], v["leg_spacing"], v["legs"]
    design = v["link_strength"] / 1.15
    pull = min(250.0 + 0.25 * d, design)
    leg = math.pi * v["leg_diameter"] ** 2 / 4.0
    ring = legs * leg
    raw = 0.75 * p.strength + 1.5 * d / radial * ring * pull / (p.basic * d)
    strength = min(raw, LARGEST_GAIN * p.strength)
    needed = max(p.stress - 0.75 * p.strength, 0.0) * p.basic * radial / (1.5 * pull)
    outer = p.beta * v["shear"] * 1e3 / (p.strength * d)
    reach = max((outer + (v["lost_length"] or 0.0) - p.straight) / p.turn, 0.0)
    last = max(reach - 1.5 * d, 0.0)
    first = v["first_ring"] if v["first_ring"] is not None else 0.5 * d
    rings = max(math.ceil((last - first) / radial - 1e-9) + 1, 2)
    least = 0.08 * math.sqrt(f) / v["link_strength"] * radial * around / 1.5
    face = 100.0 * p.column_stress / p.column_limit
    use = 100.0 * p.stress / strength
    if face > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "column_face",
            "The stress at the column face is too high. Shear steel does not help there: use a thicker slab, a larger column or a column head.",
        )
    if p.stress <= p.strength:
        ctx.warn("not_needed", "The slab is strong enough without shear steel.")
    elif p.stress > LARGEST_GAIN * p.strength * (1.0 + 1e-9):
        ctx.warn(
            "slab_too_thin",
            "Shear steel can raise the strength to 1.5 times that of the bare slab at most, and that is not enough here. Use a thicker slab or more top steel.",
        )
    elif use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_little_steel", f"Each ring needs {needed:.4g} mm² of legs.")
    if leg < least * (1.0 - 1e-9):
        ctx.warn("thin_legs", f"One leg needs at least {least:.3g} mm².")
    if radial > 0.75 * d * (1.0 + 1e-9):
        ctx.warn("radial_spacing", "The rings may stand at most 0.75·d apart.")
    if around > 1.5 * d * (1.0 + 1e-9):
        ctx.warn("leg_spacing", "Within 2·d of the column the legs of a ring may stand at most 1.5·d apart.")
    if first > 0.5 * d * (1.0 + 1e-9):
        ctx.warn("first_ring", "The first ring may stand at most 0.5·d from the column.")
    if v["thickness"] is not None and v["thickness"] < 200.0:
        ctx.warn("thin_slab", "A slab with shear steel should be at least 200 mm thick (9.3.2).")
    return {
        "strength": strength,
        "utilization": max(use, face),
        "steel_utilization": use,
        "column_utilization": face,
        "stress": p.stress,
        "bare_strength": p.strength,
        "ring_steel": ring,
        "needed_steel": needed,
        "least_leg": least,
        "used_strength": pull,
        "outer_perimeter": outer,
        "outer_distance": reach,
        "last_ring": last,
        "rings": float(rings),
        "perimeter": p.basic,
        "largest_radial": 0.75 * d,
        "largest_leg_spacing": 1.5 * d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear steel against punching of a slab (EN 1992-1-1)",
        version="1.0.0",
        summary="Links or studs around a column of a flat slab: strength with shear steel, steel per ring, least leg, outer perimeter, number of rings and spacings, to EN 1992-1-1 with amendment A1:2014, 6.4.5 and 9.4.3.",
        keywords=(
            "punching shear reinforcement",
            "shear studs",
            "link legs",
            "outer perimeter",
            "flat slab",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标抗冲切钢筋",
            "抗冲切箍筋",
            "栓钉",
            "外周界",
        ),
        inputs=(
            *PUNCHING,
            positive("link_strength", "Characteristic yield strength of the shear steel.", "MPa", "f_ywk"),
            positive("leg_diameter", "Diameter of one leg or stud.", "mm", "φ_w"),
            Param("legs", "Number of legs or studs in one ring.", whole=True, unit="1", symbol="n", hard_min=1),
            positive("radial_spacing", "Distance between the rings, away from the column.", "mm", "s_r"),
            positive("leg_spacing", "Largest distance between the legs of one ring.", "mm", "s_t"),
            positive(
                "first_ring", "Distance from the column face to the first ring. Left out: 0.5·d.", "mm", "s_1", False
            ),
            positive("thickness", "Thickness of the slab, to check the smallest one.", "mm", "h", False),
        ),
        outputs=(
            Output("strength", "Strength on the control perimeter with this steel.", "MPa", "v_Rcs"),
            Output("utilization", "Larger of both checks.", "percent", "η"),
            Output("steel_utilization", "Check on the control perimeter with shear steel.", "percent", "η_1"),
            Output("column_utilization", "Check at the column face.", "percent", "η_0"),
            Output("stress", "Shear stress on the control perimeter.", "MPa", "v_Ed"),
            Output("bare_strength", "Strength without shear steel.", "MPa", "v_Rdc"),
            Output("ring_steel", "Steel of one ring.", "mm**2", "A_sw"),
            Output("needed_steel", "Steel that one ring needs.", "mm**2", "A_req"),
            Output("least_leg", "Smallest area of one leg.", "mm**2", "A_min"),
            Output("used_strength", "Strength of the shear steel that counts.", "MPa", "f_ef"),
            Output("outer_perimeter", "Perimeter at which the bare slab is strong enough.", "mm", "u_out"),
            Output("outer_distance", "Its distance from the column face.", "mm", "r_out"),
            Output("last_ring", "Smallest distance of the last ring from the column face.", "mm", "r_l"),
            Output("rings", "Rings that are needed.", "1", "n_r"),
            Output("perimeter", "Length of the control perimeter.", "mm", "u_1"),
            Output("largest_radial", "Largest distance between the rings.", "mm", "s_rm"),
            Output("largest_leg_spacing", "Largest distance between the legs within 2·d.", "mm", "s_tm"),
        ),
        formulas=(
            "v_Ed, v_Rdc, u_1 and η_0 as in mechanical/R-3304",
            "v_Rcs = min[0.75·v_Rdc + 1.5·d/s_r·A_sw·f_ef/(u_1·d), 1.5·v_Rdc], A_sw = n·π·φ_w²/4",
            "f_ef = min(250 + 0.25·d, f_ywk/1.15) in MPa",
            "A_req = (v_Ed − 0.75·v_Rdc)·u_1·s_r/(1.5·f_ef)",
            "A_min = 0.08·√f_ck/f_ywk·s_r·s_t/1.5",
            "u_out = β·V_Ed/(v_Rdc·d), r_out from the straight and round parts of u_out",
            "r_l = r_out − 1.5·d, n_r = (r_l − s_1)/s_r + 1 rounded up, at least 2",
            "s_rm = 0.75·d, s_tm = 1.5·d",
            "η = max(v_Ed/v_Rcs, η_0)",
        ),
        assumptions=(
            "The legs are upright.",
            "The rings follow the shape of the control perimeter, so that all of u_out counts.",
            "The openings take the same length away from the outer perimeter as from the control perimeter.",
        ),
        limitations=(
            SCOPE_EN,
            "The factors are the recommended values. A National Annex may change them. The limit 1.5·v_Rdc came with amendment A1:2014, and annexes set other values for it.",
            "Outside 2·d the legs of a ring may stand up to 2·d apart.",
            "Where the legs form a cross, only 2·d around each arm counts for the outer perimeter (Figure 6.22).",
            "Products such as stud rails follow their own approval.",
        ),
        sources=(
            en1992("6.4.5 with Figure 6.22", "Strength with shear steel and outer perimeter."),
            en1992("9.4.3, 9.3.2 (1)", "Rings, spacings and least leg."),
            _read(
                "EN 1992-1-1:2004/A1:2014, amendment to Eurocode 2",
                "CEN",
                2014,
                "https://cdn.standards.iteh.ai/samples/40462/b12af19124fe47808025cf5b8dc37355/SIST-EN-1992-1-1-2005-A1-2015.pdf",
            )("6.4.5 (1)", "Limit of the strength with shear steel."),
        ),
        related=(
            "mechanical/R-3304",
            "mechanical/R-3302",
            "mechanical/C-4302",
        ),
        formula=_formula,
    )
)
