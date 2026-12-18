"""mechanical/G-3507 — torsion of an I-beam by the flange equivalent bending (bimoment) analogy."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3507"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

CASES = ("midspan_torque", "uniform_torque", "cantilever_end_torque")

ANALOGY = Source(
    title="Flexural analogy for torsion of I-shaped beams (Salmon, Johnson and Malhas, Steel Structures: Design and "
    "Behavior, chapter 8; AISC Design Guide 9, Torsional Analysis of Structural Steel Members)",
    license_status="method_cited",
    note="The torque is replaced by a pair of equal and opposite lateral forces T/h_o, one in each flange, and each "
    "flange is treated as a rectangular beam bending sideways. The result is on the safe side because the "
    "St Venant stiffness is ignored; the references give reduction factors that are not applied here. Method "
    "cited from memory.",
)


def flange_moment(case, torque, span, lever):
    """Lateral bending moment in one flange, in the units of torque·span/lever."""
    if case == "midspan_torque":
        return torque / lever * span / 4.0
    if case == "uniform_torque":
        return torque / lever * span / 8.0
    if case == "cantilever_end_torque":
        return torque / lever * span
    raise CalcError(
        "invalid_value",
        f"Unknown load_case {case!r}.",
        hint="Use one of: " + ", ".join(CASES) + ".",
    )


def _formula(v, ctx):
    lever = v["depth"] - v["flange_thickness"]
    if lever <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The flange thickness is not less than the depth.",
            hint="Give the overall depth of the section and the thickness of one flange.",
        )
    span = v["span"] * 1000.0
    torque = v["torque"] * 1.0e6
    force = torque / lever
    moment = flange_moment(v["load_case"], torque, span, lever)
    modulus = v["flange_thickness"] * v["flange_width"] ** 2 / 6.0
    stress = moment / modulus
    shear = {"midspan_torque": 0.5, "uniform_torque": 0.5, "cantilever_end_torque": 1.0}[v["load_case"]] * force
    shear_stress = 1.5 * shear / (v["flange_width"] * v["flange_thickness"])
    out = {
        "warping_stress": stress,
        "flange_force": force / 1000.0,
        "flange_moment": moment / 1.0e6,
        "lever_arm": lever,
        "flange_shear_stress": shear_stress,
    }
    if v["bending_stress"] is not None:
        out["combined_stress"] = stress + v["bending_stress"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsion of an I-beam by flange equivalent bending",
        version="1.0.0",
        summary=(
            "Quick, safe-side estimate of the warping normal stress in the flanges of an I-beam under torsion. "
            "The torque is turned into a pair of lateral flange forces T/h_o and each flange is checked as a "
            "rectangular beam bending sideways. Covers a torque at midspan, a uniform torque along a simple "
            "span and a torque at the end of a cantilever."
        ),
        keywords=(
            "torsion I-beam",
            "flexural analogy",
            "flange lateral bending",
            "warping stress",
            "bimoment",
            "eccentric load beam",
            "Design Guide 9",
            "torsion analogy",
            "扭转",
            "翼缘等效弯曲",
            "翘曲正应力",
            "偏心荷载",
            "工字梁受扭",
        ),
        inputs=(
            Param(
                "load_case",
                "midspan_torque: torque T at midspan of a span with torsionally simple (fork) ends; "
                "uniform_torque: total torque T spread evenly along such a span; cantilever_end_torque: torque T "
                "at the free end of a cantilever.",
                kind="choice",
                choices=CASES,
            ),
            Param(
                "torque",
                "Torque T (the total for the uniform case), usually load times eccentricity.",
                unit="kN*m",
                symbol="T",
                hard_min=0.0,
            ),
            Param("span", "Span, or length of the cantilever.", unit="m", symbol="L", **_POS),
            Param("depth", "Overall depth of the section.", unit="mm", symbol="h", **_POS),
            Param("flange_width", "Flange width.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param(
                "bending_stress",
                "Normal stress from vertical bending at the same section, to be added. Optional.",
                unit="MPa",
                symbol="σ_b",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("warping_stress", "Normal stress at the flange tips from lateral flange bending.", "MPa", "σ_w"),
            Output("combined_stress", "σ_b + σ_w at the flange tip (when σ_b is given).", "MPa", "σ"),
            Output("flange_force", "Lateral force in each flange, T/h_o.", "kN", "F_f", intermediate=True),
            Output("flange_moment", "Largest lateral bending moment in one flange.", "kN*m", "M_f", intermediate=True),
            Output("lever_arm", "Distance between flange centroids.", "mm", "h_o", intermediate=True),
            Output(
                "flange_shear_stress",
                "Largest shear stress in the flange from the lateral force, 1.5·V_f/(b_f·t_f).",
                "MPa",
                "τ_f",
                intermediate=True,
            ),
        ),
        formulas=(
            "h_o = h − t_f;   F_f = T/h_o",
            "torque at midspan: M_f = F_f·L/4",
            "uniform torque (total T): M_f = F_f·L/8",
            "cantilever, torque at the end: M_f = F_f·L",
            "σ_w = M_f/(t_f·b_f²/6)",
        ),
        assumptions=(
            "Doubly symmetric I-section; the web and the St Venant torsional stiffness are ignored, so the result "
            "is an upper bound that becomes very conservative for long spans.",
            "Span ends are held against twist but free to warp; the cantilever root is fully fixed.",
        ),
        limitations=(
            "Not for closed sections, which carry torsion by St Venant shear flow (G-3509, G-3501).",
            "Twist angle is not calculated; use the torsion characteristic length (G-3506) and the design-guide "
            "charts for a closer analysis.",
        ),
        sources=(ANALOGY,),
        related=("mechanical/G-3506", "mechanical/G-3509", "mechanical/G-3606"),
        formula=_formula,
    )
)
