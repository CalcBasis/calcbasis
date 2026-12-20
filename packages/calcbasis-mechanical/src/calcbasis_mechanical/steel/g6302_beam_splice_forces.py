"""mechanical/G-6302 — beam splice: moment and shear shared between flange and web splice plates."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6302"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

SHARING = Source(
    title="Beam splice force distribution by section stiffness (beam theory)",
    license_status="own_derivation",
    note="The moment at the splice is shared in proportion to the second moments of area of the flanges and the "
    "web of the beam: I_f = 2·b_f·t_f·((d − t_f)/2)² + b_f·t_f³/6, I_w = t_w·h_w³/12, M_f = M·I_f/(I_f + I_w), "
    "M_w = M − M_f. Each flange splice carries P_f = M_f/(d − t_f) ± N·A_f/A; the web splice carries the shear V, "
    "its share of the axial force N·A_w/A and M_w + V·e, where e is the distance from the splice line to the centroid "
    "of the bolt group on one side. Plain beam theory; no code coefficient. Codes may ask for more (for example a "
    "minimum of the member strength); check the code in use.",
)


def stiffness_shares(bf: float, tf: float, d: float, tw: float) -> tuple[float, float, float, float]:
    """(I_f, I_w, A_f per flange, A_w) of a doubly symmetric I-section, mm units."""
    hw = d - 2.0 * tf
    i_f = 2.0 * bf * tf * ((d - tf) / 2.0) ** 2 + bf * tf**3 / 6.0
    i_w = tw * hw**3 / 12.0
    return i_f, i_w, bf * tf, hw * tw


def _formula(v, ctx):
    bf, tf, d, tw = v["flange_width"], v["flange_thickness"], v["beam_depth"], v["web_thickness"]
    if 2 * tf >= d:
        raise CalcError("invalid_value", "Two flange thicknesses exceed the beam depth.",
                        hint="Check beam_depth and flange_thickness.")  # fmt: skip
    m, vv, n, e = abs(v["moment"]), abs(v["shear"]), v["axial_force"], v["bolt_group_eccentricity"]
    i_f, i_w, af, aw = stiffness_shares(bf, tf, d, tw)
    share = i_f / (i_f + i_w)
    mf, mw = m * share, m * (1.0 - share)
    a = 2.0 * af + aw
    couple = mf * 1e3 / (d - tf)
    nf = n * af / a
    return {
        "flange_moment": mf,
        "web_moment": mw,
        "flange_force_tension": couple + nf,
        "flange_force_compression": couple - nf,
        "web_shear": vv,
        "web_axial": n * aw / a,
        "web_design_moment": mw + vv * e * 1e-3,
        "flange_share": share,
        "flange_inertia": i_f,
        "web_inertia": i_w,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam splice forces: flange plates and web plates",
        version="1.0.0",
        summary=(
            "Shares the moment at a bolted or welded beam splice between the flange splices and the web splice in "
            "proportion to the stiffness of the flanges and the web, and gives the flange forces and the web "
            "splice design actions including the moment from the bolt group eccentricity."
        ),
        keywords=(
            "beam splice",
            "flange splice plate force",
            "web splice plate moment",
            "bolted beam splice",
            "梁拼接",
            "翼缘拼接板 受力",
            "腹板拼接板 弯矩",
        ),
        inputs=(
            Param("moment", "Moment at the splice.", unit="kN*m", symbol="M"),
            Param(
                "shear",
                "Shear at the splice.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="Splice at a point of zero shear.",
            ),
            Param(
                "axial_force",
                "Axial force, tension positive.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="Bending only.",
            ),
            Param("beam_depth", "Overall beam depth.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Flange width.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "bolt_group_eccentricity",
                "Distance from the splice line to the centroid of the web bolt group "
                "on one side (0 for a welded web splice).",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="Welded web splice.",
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("flange_force_tension", "Force in the tension flange splice.", "kN", "P_f,t"),
            Output("flange_force_compression", "Force in the compression flange splice.", "kN", "P_f,c"),
            Output("web_shear", "Shear on the web splice.", "kN", "V_w"),
            Output("web_axial", "Axial force on the web splice.", "kN", "N_w"),
            Output("web_design_moment", "Moment on the web splice bolt group, M_w + V·e.", "kN*m", "M_w,d"),
            Output("flange_moment", "Moment carried by the flanges.", "kN*m", "M_f"),
            Output("web_moment", "Moment carried by the web.", "kN*m", "M_w"),
            Output("flange_share", "I_f/I.", "1", "I_f/I", intermediate=True),
            Output("flange_inertia", "Second moment of area of the flanges.", "mm**4", "I_f", intermediate=True),
            Output("web_inertia", "Second moment of area of the web.", "mm**4", "I_w", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "I_f = 2b_f·t_f·((d − t_f)/2)² + b_f·t_f³/6,   I_w = t_w·h_w³/12",
            "M_f = M·I_f/(I_f + I_w),   M_w = M − M_f",
            "P_f = M_f/(d − t_f) ± N·A_f/A",
            "M_w,d = M_w + V·e",
        ),
        assumptions=("Doubly symmetric I-section; root fillets ignored; elastic sharing by stiffness.",),
        limitations=("Code minimum splice strengths and the design of the bolts and plates are not covered.",),
        sources=(SHARING,),
        related=("mechanical/G-6101", "mechanical/G-6301"),
        formula=_formula,
    )
)
