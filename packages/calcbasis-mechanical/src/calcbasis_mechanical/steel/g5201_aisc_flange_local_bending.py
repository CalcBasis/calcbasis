"""mechanical/G-5201 — flange local bending under a tensile concentrated force, AISC 360 section J10.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5201"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_1 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, section J10.1 "
    "(flange local bending)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.1, equation J10-1",
    note="R_n = 6.25·F_yf·t_f² for a tensile concentrated force on the flange; φ = 0.90, Ω = 1.67. The check "
    "need not be made when the loading length across the flange is less than 0.15·b_f. R_n is halved when "
    "the force is closer to the member end than 10·t_f. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)

BASIS = Param(
    "design_basis",
    "LRFD: φ·R_n, to compare with factored loads. ASD: R_n/Ω, to compare with service loads. No default: it "
    "must match the loads.",
    kind="choice",
    choices=("LRFD", "ASD"),
)

REQUIRED = Param(
    "required_strength",
    "Concentrated force to resist, on the same basis (LRFD or ASD). Optional.",
    unit="kN",
    symbol="R_r",
    required=False,
    **_POS,
)


def available(nominal: float, basis: str, phi: float, omega: float) -> float:
    """φ·R_n for LRFD, R_n/Ω for ASD."""
    return phi * nominal if basis == "LRFD" else nominal / omega


def finish(out: dict, v, ctx, phi: float, omega: float) -> dict:
    """Add the available strength and, when a required strength is given, the utilization."""
    out["available_strength"] = available(out["nominal_strength"], v["design_basis"], phi, omega)
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0 + 1e-12:
            ctx.warn(
                "strength_exceeded",
                f"The required force is {out['utilization']:.2f} times the available strength: stiffeners "
                "or a doubler plate are needed for the difference.",
            )
    return out


def _formula(v, ctx):
    tf, fy = v["flange_thickness"], v["flange_yield_strength"]
    end_factor = 0.5 if v["end_distance"] < 10.0 * tf else 1.0
    out = {
        "nominal_strength": end_factor * 6.25 * fy * tf**2 / 1000.0,
        "end_factor": end_factor,
        "end_zone_length": 10.0 * tf,
    }
    if end_factor < 1.0:
        ctx.warn("near_member_end", "The force is closer to the member end than 10·t_f: R_n is halved.")
    given = [v[n] is not None for n in ("loading_length", "flange_width")]
    if any(given):
        if not all(given):
            raise CalcError(
                "invalid_value",
                "The exemption for a narrow loading length needs both the loading length and the flange width.",
                hint="Enter loading_length and flange_width, or neither.",
            )
        if v["loading_length"] > v["flange_width"]:
            raise CalcError(
                "invalid_value",
                "The loading length across the flange cannot exceed the flange width.",
                hint="Enter the width of the attached plate or flange measured across the loaded flange.",
            )
        out["loading_ratio"] = v["loading_length"] / v["flange_width"]
        if out["loading_ratio"] < 0.15:
            ctx.warn(
                "check_not_required",
                "The loading length across the flange is less than 0.15·b_f: this limit state need not be checked.",
            )
    return finish(out, v, ctx, 0.90, 1.67)


register(
    Calculation(
        id=CALC_ID,
        name="Flange local bending under a tensile concentrated force (AISC 360 J10.1)",
        version="1.0.0",
        summary=(
            "Strength of an unstiffened flange of a wide-flange or similar built-up section against a tensile "
            "concentrated force applied across it, by AISC 360 section J10.1: R_n = 6.25·F_yf·t_f², halved "
            "when the force is within 10·t_f of the member end. φ = 0.90 and Ω = 1.67."
        ),
        keywords=(
            "AISC 360 J10.1",
            "flange local bending",
            "tensile concentrated force on column flange",
            "beam flange pulling on column flange",
            "6.25 Fyf tf squared",
            "need for stiffeners continuity plates",
            "LRFD",
            "ASD",
            "美标",
            "翼缘局部弯曲",
            "集中拉力",
            "柱翼缘",
            "是否设加劲肋",
        ),
        inputs=(
            Param("flange_thickness", "Thickness of the loaded flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "flange_yield_strength",
                "Specified minimum yield stress of the loaded flange. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_yf",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "end_distance",
                "Distance from the member end to the concentrated force. For a force far from the end enter the "
                "actual distance; only whether it is below 10·t_f matters.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            BASIS,
            Param(
                "loading_length",
                "Length of loading measured across the loaded flange, such as the width of the attached plate. "
                "Optional; give it with the flange width to see whether the check is required at all.",
                unit="mm",
                symbol="b_l",
                required=False,
                **_POS,
            ),
            Param(
                "flange_width",
                "Width of the loaded flange. Optional; used only with the loading length.",
                unit="mm",
                symbol="b_f",
                required=False,
                **_POS,
            ),
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD).", "kN", "R_c"),
            Output("nominal_strength", "Nominal strength, after any reduction near the member end.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("end_factor", "0.5 when the force is within 10·t_f of the member end, otherwise 1.", "1"),
            Output("end_zone_length", "10·t_f.", "mm", intermediate=True),
            Output("loading_ratio", "Loading length over flange width, when both are given.", "1", intermediate=True),
        ),
        formulas=(
            "R_n = 6.25·F_yf·t_f²",
            "R_n is halved when x < 10·t_f",
            "R_c = 0.90·R_n (LRFD) or R_n/1.67 (ASD)",
            "No check is needed when b_l < 0.15·b_f",
        ),
        assumptions=(
            "The force is tensile, acts normal to the flange and is delivered across the flange width, as from "
            "the tension flange of a moment-connected beam or a transverse plate.",
            "The member is a wide-flange section or a similar built-up shape.",
        ),
        limitations=(
            "Web local yielding (G-5202) must be checked for the same force; the other limit states of "
            "section J10 apply to compressive forces.",
            "The design of the stiffeners or doublers needed when the strength is exceeded is not covered.",
            "Sections other than wide-flange and similar built-up shapes are not covered.",
        ),
        sources=(AISC_J10_1,),
        related=("mechanical/G-5202", "mechanical/G-5203"),
        formula=_formula,
    )
)
