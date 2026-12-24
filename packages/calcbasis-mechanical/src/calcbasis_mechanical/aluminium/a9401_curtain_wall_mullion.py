"""mechanical/A-9401 — aluminium mullions of curtain walls (JGJ 102-2003)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._en1999 import YOUNG, choice, load, need, outside, passes, positive
from ._sheet_shell import FACADE_NOTE, JGJ

CALC_ID = "mechanical/A-9401"
GAMMA = 1.05  # 6.3.7


def _formula(v, ctx):
    strength, length = v["design_strength"], v["span"] * (2.0 if v["support"] == "cantilever" else 1.0)
    axial, moment = v["axial_force"] * 1.0e3, v["moment"] * 1.0e6
    bending = moment / (GAMMA * v["net_modulus"])
    out, uses = {}, []
    if axial and v["axial_kind"] == "compression":
        area, radius = (
            need(v, "gross_area", "A mullion in compression"),
            need(v, "radius_of_gyration", "A mullion in compression"),
        )
        slender = need(v, "buckling_length", "A mullion in compression") / radius
        euler_force = pi**2 * YOUNG * area / (1.1 * slender**2)
        room = 1.0 - 0.8 * axial / euler_force
        if room <= 0.0:
            raise outside(
                CALC_ID,
                "the compression is above the elastic buckling force.",
                "Use a stiffer mullion or hang it from the top.",
            )
        gross = v["gross_modulus"] or v["net_modulus"]
        out["slenderness"], out["euler_force"] = slender, euler_force / 1.0e3
        out["stability_stress"] = axial / (need(v, "column_factor", "A mullion in compression") * area) + moment / (
            GAMMA * gross * room
        )
        uses += [out["stability_stress"] / strength, slender / 150.0]
    out["stress"] = axial / v["net_area"] + bending
    uses.append(out["stress"] / strength)
    if v["characteristic_load"] is not None:
        share = 1.0 / 8.0 if v["support"] == "cantilever" else 5.0 / 384.0
        out["deflection"] = (
            share * v["characteristic_load"] * v["span"] ** 4 / (YOUNG * need(v, "inertia", "The deflection"))
        )
        out["deflection_limit"] = length / 180.0
        uses.append(out["deflection"] / out["deflection_limit"])
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The mullion")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium curtain wall mullion (JGJ 102)",
        version="1.0.0",
        summary=(
            "Strength, stability and deflection of an aluminium mullion of a curtain wall in bending with "
            "tension or compression, by JGJ 102-2003."
        ),
        keywords=(
            "curtain wall mullion check aluminium",
            "aluminum mullion bending and tension deflection",
            "facade stick system mullion",
            "玻璃幕墙 立柱 校核",
            "铝合金幕墙立柱 拉弯 压弯 挠度",
            "JGJ 102 6.3",
        ),
        inputs=(
            load("moment", "Largest design moment from wind and earthquake.", "kN*m", "M"),
            load(
                "axial_force",
                "Design axial force from the weight of the wall.",
                "kN",
                "N",
                default=0.0,
                default_reason="No axial force.",
            ),
            choice(
                "axial_kind",
                "A mullion hung from its top is in tension.",
                "tension",
                "compression",
                default="tension",
                default_reason="Usual for hung mullions.",
            ),
            positive("design_strength", "Design strength of the alloy for bending and axial force.", "MPa", "f"),
            positive("net_area", "Net area of the section.", "mm**2", "A_n"),
            positive("net_modulus", "Net section modulus in the direction of the moment.", "mm**3", "W_n"),
            positive("gross_area", "Compression: full area of the section.", "mm**2", "A", required=False),
            positive(
                "gross_modulus",
                "Compression: full section modulus. Without it the net one is used.",
                "mm**3",
                "W",
                required=False,
            ),
            positive(
                "radius_of_gyration",
                "Compression: radius of gyration in the plane of the moment.",
                "mm",
                "i",
                required=False,
            ),
            positive(
                "buckling_length",
                "Compression: buckling length in the plane of the moment.",
                "mm",
                "l_0",
                required=False,
            ),
            positive(
                "column_factor",
                "Compression: stability factor from table 6.3.8 for this slenderness.",
                "1",
                "φ",
                hard_max=1.0,
                required=False,
            ),
            positive("span", "Span between the supports, or length of a cantilever.", "mm", "l"),
            choice(
                "support",
                "Support of the mullion for the deflection.",
                "simple",
                "cantilever",
                default="simple",
                default_reason="One span between floors.",
            ),
            positive(
                "characteristic_load",
                "Characteristic wind load along the mullion, for the deflection.",
                "kN/m",
                "q_k",
                required=False,
            ),
            positive("inertia", "Second moment of area in the direction of the wind.", "mm**4", "I", required=False),
        ),
        outputs=(
            Output("utilization", "Largest of the checks; at most 1.", "1", "U"),
            Output("stress", "Stress in the net section.", "MPa", "σ"),
            Output("stability_stress", "Stress of the stability check.", "MPa", "σ_s"),
            Output("deflection", "Deflection under the characteristic load.", "mm", "d_f"),
            Output("deflection_limit", "Largest deflection allowed.", "mm", "d_f,lim"),
            Output("slenderness", "Slenderness, at most 150.", "1", "λ"),
            Output("euler_force", "Buckling force with the factor 1.1.", "kN", "N_E", intermediate=True),
        ),
        formulas=(
            "σ = N/A_n + M/(γ·W_n) ≤ f, γ = 1.05",
            "σ_s = N/(φ·A) + M/(γ·W·(1 − 0.8·N/N_E)) ≤ f in compression",
            "N_E = π²·E·A/(1.1·λ²), λ = l_0/i ≤ 150",
            "d_f = 5·q_k·l⁴/(384·E·I) ≤ l/180; cantilever: q_k·l⁴/(8·E·I) ≤ 2·l/180",
            "U = largest of σ/f, σ_s/f, λ/150 and d_f/d_f,lim",
        ),
        assumptions=(
            "The glass and the transoms hold the mullion against sideways buckling.",
            "E = 70000 MPa.",
            "The wind load is even along the span.",
        ),
        limitations=(
            FACADE_NOTE,
            ("Thin walls, sideways buckling of open sections and the sleeves between mullions are not checked."),
            "Mullions over two or more supports: take the moment from mechanical/A-9406.",
        ),
        sources=(JGJ("6.3.7 to 6.3.10", "Mullions in bending with axial force; deflection."),),
        related=(
            "mechanical/A-9402",
            "mechanical/A-9406",
            "mechanical/A-1002",
            "mechanical/A-4401",
        ),
        formula=_formula,
    )
)
