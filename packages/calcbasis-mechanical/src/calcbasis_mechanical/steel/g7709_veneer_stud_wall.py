"""mechanical/G-7709 — steel studs and anchors behind a masonry veneer, after TI 809-07."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._strap_panel import strap_manual

CALC_ID = "mechanical/G-7709"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    load, span, spacing = v["wind_pressure"], v["wall_span"], v["stud_spacing"]
    line = load * spacing / 1e3  # kN/m = N/mm
    moment = line * span**2 / 8.0
    resistance = v["stress_increase"] * v["stud_yield"] * v["stud_modulus"] / 1.67 / 1e6
    rigidity = v["elastic_modulus"] * v["stud_inertia"]
    sway = 5.0 * line * (span * 1e3) ** 4 / (384.0 * rigidity)
    limit = span * 1e3 / 600.0
    out = {
        "stud_use": moment / resistance,
        "deflection_use": sway / limit,
        "stud_moment": moment,
        "stud_resistance": resistance,
        "deflection": sway,
        "deflection_limit": limit,
    }
    brick = v["veneer_modulus"] * spacing * v["veneer_thickness"] ** 3 / 12.0
    crack = 0.001644 * (v["veneer_nominal_thickness"] / span) ** 2
    total = crack * (brick + rigidity) / brick
    carried = crack if total <= load else load * brick / (brick + rigidity)
    wind = carried * span / 2.0 * spacing / 1e3
    quake = 2.0 * v["spectral_acceleration"] * v["veneer_weight"] * v["anchor_area"]
    design = max(wind, quake)
    factor = 1.25 if v["anchor_stiffness"] <= 350.0 else 2.0
    out |= {
        "cracking_pressure": crack,
        "wall_cracking_pressure": total,
        "wind_anchor_force": wind,
        "seismic_anchor_force": quake,
        "anchor_capacity": factor * design,
    }
    if total <= load:
        ctx.warn(
            "veneer_cracks",
            "The veneer cracks under the design wind. Water can then pass through, so flashing and drainage matter.",
        )
    if max(out["stud_use"], out["deflection_use"]) > 1.0:
        ctx.warn(
            "studs_too_weak",
            "The studs are too weak or too flexible. Use a deeper or thicker stud, or a smaller spacing.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel stud wall behind a masonry veneer: stud strength, L/600 deflection and anchor force, TI 809-07",
        version="1.0.0",
        summary="Check of the non-bearing steel studs that hold a brick veneer against wind, with the strict deflection limit for brick, the wind pressure at which the veneer cracks and the capacity that each veneer anchor needs.",
        keywords=(
            "brick veneer steel stud wall",
            "masonry veneer anchor capacity",
            "L/600 stud deflection veneer",
            "veneer cracking wind load steel stud backup",
            "砖饰面 轻钢龙骨 外墙 挠度",
            "砌体饰面 拉结件 承载力",
            "L/600 龙骨 挠度限值 砖饰面",
        ),
        inputs=(
            Param("wind_pressure", "Service wind pressure on the wall.", unit="kPa", symbol="W_d", **_POS),
            Param("wall_span", "Vertical span of the studs.", unit="m", symbol="L", **_POS),
            Param("stud_spacing", "Spacing of the studs.", unit="mm", symbol="s", **_POS),
            Param("stud_modulus", "Effective section modulus of one stud.", unit="mm^3", symbol="S_x", **_POS),
            Param("stud_inertia", "Second moment of area of one stud.", unit="mm^4", symbol="I_s", **_POS),
            Param("stud_yield", "Yield strength of the studs.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the studs.",
                unit="MPa",
                symbol="E_s",
                default=200000.0,
                default_reason="Manual, design example.",
                **_POS,
            ),
            Param(
                "stress_increase",
                "Increase of the allowable stress for wind. The manual uses 1.33.",
                unit="1",
                symbol="k_w",
                default=1.0,
                default_reason="No increase, as current codes have it.",
                hard_max=1.34,
                **_POS,
            ),
            Param("veneer_nominal_thickness", "Nominal thickness of the veneer.", unit="mm", symbol="t_n", **_POS),
            Param(
                "veneer_thickness", "Real thickness of the veneer, for its stiffness.", unit="mm", symbol="t_b", **_POS
            ),
            Param("veneer_modulus", "Modulus of elasticity of the masonry.", unit="MPa", symbol="E_b", **_POS),
            Param(
                "veneer_weight",
                "Weight of the veneer per wall area.",
                unit="kPa",
                symbol="V_w",
                default=0.0,
                default_reason="No earthquake load on the anchors.",
                hard_min=0.0,
            ),
            Param(
                "spectral_acceleration",
                "Design spectral response acceleration for short periods, as a multiple of g.",
                unit="1",
                symbol="S_DS",
                default=0.0,
                default_reason="No earthquake load on the anchors.",
                hard_min=0.0,
            ),
            Param("anchor_area", "Wall area for one anchor.", unit="m^2", symbol="A_r", **_POS),
            Param("anchor_stiffness", "Stiffness of one anchor.", unit="N/mm", symbol="K", **_POS),
        ),
        outputs=(
            Output("stud_use", "Stud moment over the allowable moment. At most 1.", "1", "η_M"),
            Output("deflection_use", "Deflection over L/600. At most 1.", "1", "η_D"),
            Output("stud_moment", "Moment in one stud. It takes the whole wind load.", "kN*m", "M_s"),
            Output("stud_resistance", "Allowable moment of one stud.", "kN*m", "M_a"),
            Output("deflection", "Deflection of the stud at mid-height.", "mm", "δ"),
            Output("deflection_limit", "Greatest deflection allowed.", "mm", "δ_a", intermediate=True),
            Output("cracking_pressure", "Pressure on the veneer alone when it cracks.", "kPa", "W_cr"),
            Output("wall_cracking_pressure", "Pressure on the whole wall when the veneer cracks.", "kPa", "W_tot"),
            Output("wind_anchor_force", "Greatest anchor force from wind.", "kN", "A_max"),
            Output("seismic_anchor_force", "Anchor force from the earthquake.", "kN", "A_seis"),
            Output(
                "anchor_capacity", "Tested capacity that the anchor needs, in tension and compression.", "kN", "A_cap"
            ),
        ),
        formulas=(
            "M_s = W_d·s·L²/8; M_a = k_w·F_y·S_x/1.67",
            "δ = 5·W_d·s·L⁴/(384·E_s·I_s); δ_a = L/600",
            "W_cr = 0.001644·(t_n/L)², in kPa, mm and m; I_b = s·t_b³/12",
            "W_tot = W_cr·(E_b·I_b + E_s·I_s)/(E_b·I_b)",
            "W_tot ≤ W_d: A_max = W_cr·L·s/2",
            "W_tot > W_d: A_max = W_d·L·s/2·E_b·I_b/(E_b·I_b + E_s·I_s)",
            "A_seis = 2·S_DS·V_w·A_r",
            "A_cap = 1.25·max(A_max; A_seis) if K ≤ 350 N/mm, otherwise 2·max(A_max; A_seis)",
        ),
        assumptions=(
            "The studs span freely between floor and head, and carry no weight.",
            "The studs take the whole wind load, although the veneer helps before it cracks.",
        ),
        limitations=(
            "The allowable moment has no check of buckling between the bridging rows, so both flanges need sheathing or bridging.",
            "The metric factor of 2,000,000 that the manual prints for the seismic anchor force does not agree with the US one. Here the US value of 2 is used in plain units.",
            "The rule for the anchors comes from tests with clay brick.",
            "The end reaction of the stud also loads the track. See G-7710.",
            "The document dates from 1998 and is marked as cancelled. Compare the result with the current code and the data of the maker.",
        ),
        sources=(strap_manual("Chapter 4, paragraphs 4 and 6, equations 4-1 and 4-4 to 4-20, pages 4-5 to 4-9"),),
        related=(
            "mechanical/G-7710",
            "mechanical/G-7125",
        ),
        formula=_formula,
    )
)
