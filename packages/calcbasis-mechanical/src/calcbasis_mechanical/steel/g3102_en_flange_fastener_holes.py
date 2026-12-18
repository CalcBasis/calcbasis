"""mechanical/G-3102 — fastener holes in the tension flange of a beam, EN 1993-1-1 clause 6.2.5(4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3102"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.5(4)",
    note="Fastener holes in the tension flange may be ignored in the bending resistance when "
    "A_f,net·0.9·f_u/γ_M2 ≥ A_f·f_y/γ_M0. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    if v["net_flange_area"] > v["flange_area"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the net flange area ({v['net_flange_area']:g} mm²) is "
            f"larger than the gross flange area ({v['flange_area']:g} mm²). No result is returned.",
            hint="The net area is the gross area less the holes.",
        )
    net = v["net_flange_area"] * 0.9 * v["ultimate_strength"] / v["gamma_m2"] / 1000.0
    gross = v["flange_area"] * v["yield_strength"] / v["gamma_m0"] / 1000.0
    ratio = net / gross
    if ratio < 1.0:
        ctx.warn(
            "holes_reduce_resistance",
            f"The net-section resistance of the tension flange is {ratio:.2f} of its yield resistance: the holes "
            "cannot be ignored, and the bending resistance must be based on a reduced flange.",
        )
    return {"resistance_ratio": ratio, "net_resistance": net, "yield_resistance": gross}


register(
    Calculation(
        id=CALC_ID,
        name="Fastener holes in the tension flange (EN 1993-1-1 6.2.5(4))",
        version="1.0.0",
        summary=(
            "Check of EN 1993-1-1 clause 6.2.5(4) that tells whether bolt holes in the tension flange of a beam "
            "may be ignored in its bending resistance: they may when the ultimate resistance of the net flange, "
            "A_f,net·0.9·f_u/γ_M2, is at least the yield resistance of the gross flange, A_f·f_y/γ_M0. A ratio of "
            "1.0 or more means the full section may be used."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.2.5",
            "fastener holes",
            "bolt holes",
            "tension flange",
            "net area",
            "bending resistance",
            "欧标",
            "受拉翼缘螺栓孔",
            "螺栓孔削弱",
            "净截面",
            "受弯承载力",
        ),
        inputs=(
            Param("flange_area", "Gross area of the tension flange.", unit="mm**2", symbol="A_f", **_POS),
            Param(
                "net_flange_area",
                "Net area of the tension flange, less the fastener holes.",
                unit="mm**2",
                symbol="A_f,net",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength for the grade and thickness, for example 355 MPa for S355 up to 16 mm. No default.",
                unit="MPa",
                symbol="f_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels to EN 10025 lie in this range.",
                **_POS,
            ),
            Param(
                "ultimate_strength",
                "Ultimate tensile strength, for example 490 MPa (EN 10025-2) for S355 up to 16 mm. No default.",
                unit="MPa",
                symbol="f_u",
                soft_min=300.0,
                soft_max=1000.0,
                range_reason="Structural steels to EN 10025 lie in this range.",
                **_POS,
            ),
            Param(
                "gamma_m0",
                "Partial factor for cross-section resistance.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the recommended value of EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "gamma_m2",
                "Partial factor for resistance of net sections in tension to fracture.",
                symbol="γ_M2",
                default=1.25,
                default_reason="the recommended value of EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("resistance_ratio", "Net fracture resistance over gross yield resistance; 1.0 or more passes.", "1"),
            Output("net_resistance", "A_f,net·0.9·f_u/γ_M2.", "kN", intermediate=True),
            Output("yield_resistance", "A_f·f_y/γ_M0.", "kN", intermediate=True),
        ),
        formulas=("A_f,net·0.9·f_u/γ_M2 ≥ A_f·f_y/γ_M0: the holes in the tension flange may be ignored",),
        assumptions=("Holes in the compression zone are filled by fasteners and are not oversize or slotted.",),
        limitations=(
            "When the condition is not met the standard lets the flange area be reduced until it is; this "
            "calculation reports the ratio and does not work out the reduced modulus.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-3101", "mechanical/G-2002"),
        formula=_formula,
    )
)
