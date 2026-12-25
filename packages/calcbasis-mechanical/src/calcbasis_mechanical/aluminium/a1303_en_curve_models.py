"""mechanical/A-1303 — stress-strain models of annex E (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, PROOF, ULTIMATE, bad, check_strengths, choice, en1999, load, need, outside, positive

CALC_ID = "mechanical/A-1303"


def _formula(v, ctx):
    check_strengths(v)
    young, proof, strain = v["youngs_modulus"], v["proof_strength"], v["strain"]
    ultimate = v["ultimate_strain"]
    if ultimate is None:
        ultimate = 0.30 - 0.22 * proof / 400.0 if proof < 400.0 else 0.08
    limit = 0.5 * ultimate
    hardens = v["hardening"] == "yes"
    top = v["ultimate_strength"] if hardens else proof
    out = {"strain_limit": limit, "ultimate_strain_used": ultimate, "strain_ratio": strain / limit}
    if strain > limit * (1.0 + EPS):
        raise outside(
            CALC_ID, "the strain is above half the ultimate strain, where the models end.", "Use a smaller strain."
        )
    if v["model"] == "continuous":
        if not hardens:
            raise bad(
                "The continuous model always hardens.", "Set hardening to yes, or take a model of straight lines."
            )
        unit = proof / young
        if limit <= 1.5 * unit:
            raise outside(CALC_ID, "the alloy is too brittle for the continuous model.", "Check the ultimate strain.")
        x = strain / unit
        if x <= 0.5:
            stress = young * strain
        elif x <= 1.5:
            stress = proof * (-0.2 + 1.85 * x - x**2 + 0.2 * x**3)
        else:
            stress = proof * (top / proof - 1.5 * (top / proof - 1.0) / x)
    else:
        points = [(0.0, 0.0), (proof / young, proof), (limit, top)]
        if v["model"] == "trilinear":
            first = need(v, "proportional_limit", "The model with three lines")
            if first >= proof:
                raise bad("The proportional limit is not below the proof strength.", "Enter the 0.01 % proof strength.")
            points[1:2] = [(first / young, first), (proof / young + 0.002, proof)]
        if limit <= points[-2][0]:
            raise outside(CALC_ID, "the alloy is too brittle for this model.", "Check the ultimate strain.")
        slopes = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(points, points[1:], strict=False)]
        stress = next(
            a[1] + s * (strain - a[0])
            for a, b, s in zip(points, points[1:], slopes, strict=False)
            if strain <= b[0] or b is points[-1]
        )
        out["first_modulus"] = slopes[1]
        if len(slopes) > 2:
            out["second_modulus"] = slopes[2]
    return {"stress": stress, "secant_modulus": stress / strain if strain else young, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium stress-strain models with lines or a smooth curve (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Stress at a given strain by the material models of annex E of Eurocode 9, with two lines, "
            "three lines or a smooth curve, for frame and finite element analysis."
        ),
        keywords=(
            "bilinear stress strain model aluminium Eurocode 9",
            "trilinear aluminum material model annex E",
            "elastic hardening modulus aluminium finite element",
            "铝合金 双线性 三折线 本构模型",
            "EN 1999 附录 E 应力应变 硬化模量",
        ),
        inputs=(
            choice(
                "model",
                "bilinear: two lines; trilinear: three lines; continuous: smooth curve in three regions.",
                "bilinear",
                "trilinear",
                "continuous",
            ),
            load("strain", "Total strain at which the stress is needed.", "1", "ε"),
            PROOF,
            ULTIMATE,
            positive(
                "ultimate_strain",
                ("Strain at rupture ε_u. Without a value the estimate of clause E.3 is used, which is an upper bound."),
                "1",
                "ε_u",
                hard_max=0.6,
                required=False,
            ),
            positive("proportional_limit", "Three lines only: 0.01 % proof strength.", "MPa", "f_0.01", required=False),
            choice(
                "hardening",
                "no for a flat line after the proof strength.",
                "yes",
                "no",
                default="yes",
                default_reason="Aluminium hardens; the flat line is the simpler, safe choice.",
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("stress", "Stress at this strain.", "MPa", "σ"),
            Output("secant_modulus", "Stress over strain.", "MPa", "E_s"),
            Output("strain_limit", "Largest strain of the model.", "1", "ε_max"),
            Output("strain_ratio", "Strain over the largest strain.", "1", "r_ε"),
            Output("first_modulus", "Slope of the second line.", "MPa", "E_1"),
            Output("second_modulus", "Slope of the third line.", "MPa", "E_2"),
            Output("ultimate_strain_used", "Strain at rupture used.", "1", "ε_u'", intermediate=True),
        ),
        formulas=(
            "ε_max = 0.5·ε_u; without a value ε_u = 0.30 − 0.22·f_o/(400 MPa), at least 0.08",
            "two lines: E up to f_o, then E_1 = (f_u − f_o)/(ε_max − f_o/E)",
            "three lines: E up to f_0.01, then E_1 = (f_o − f_0.01)/(ε_e − f_0.01/E)",
            "ε_e = f_o/E + 0.002, then E_2 = (f_u − f_o)/(ε_max − ε_e)",
            "no hardening: the last line is flat at f_o",
            "smooth, x = ε·E/f_o ≤ 0.5: σ = E·ε",
            "0.5 < x ≤ 1.5: σ = f_o·(−0.2 + 1.85·x − x² + 0.2·x³)",
            "x > 1.5: σ = f_o·(f_u/f_o − 1.5·(f_u/f_o − 1)/x)",
        ),
        assumptions=(
            "The curve is the same in tension and compression.",
            (
                "The code leaves open the strain at f_o in the model with three lines. It is taken from the "
                "meaning of the 0.2 % proof strength."
            ),
        ),
        limitations=(
            EN_NOTE,
            ("The strain at rupture from clause E.3 must not be used to judge the ductility of an alloy."),
            "Stresses are characteristic values without partial factors.",
            "Soft zones at welds need a curve of their own.",
        ),
        sources=(en1999("Annex E, E.2.1, E.2.2.1 and E.3", "Piecewise linear and continuous models."),),
        related=(
            "mechanical/A-1302",
            "mechanical/A-1304",
            "mechanical/A-3105",
        ),
        formula=_formula,
    )
)
