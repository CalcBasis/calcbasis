"""mechanical/G-6311 — GB 50017 curved, roller and pin bearings: contact strength."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6311"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.6.2, expression (12.6.2); 12.6.3, expression (12.6.3); Table 4.4.8",
    note="Curved (rocker) and roller bearings: R ≤ 40·n·d·l·f²/E, with d twice the radius of the curved "
    "surface at the contact point or the roller diameter, n the number of rollers (1 for a curved bearing) "
    "and l the contact length. Pin bearings whose two cylindrical surfaces of equal radius are in free "
    "contact over a central angle of at least 90°: σ = 2R/(d·l) ≤ f, with d the pin diameter and l its "
    "contact length. E = 206,000 MPa from Table 4.4.8. Method cited; text not reproduced. Checked against a "
    "public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

TYPES = ("curved", "roller", "pin")


def line_contact_capacity(count: int, diameter: float, length: float, strength: float, modulus: float) -> float:
    """R of (12.6.2) in N."""
    return 40.0 * count * diameter * length * strength**2 / modulus


def _formula(v, ctx):
    kind = v["bearing_type"]
    d, length, f = v["diameter"], v["contact_length"], v["design_strength"]
    n = int(v["roller_count"])
    if kind != "roller" and n != 1:
        raise CalcError(
            "invalid_value",
            "Only a roller bearing has more than one roller.",
            hint="Leave roller_count at 1 for curved and pin bearings.",
        )
    if kind == "pin":
        if v["contact_angle"] is not None and v["contact_angle"] < 90.0:
            raise CalcError(
                "out_of_scope",
                "The pin expression applies to a contact angle of at least 90°.",
                hint="Increase the wrap of the bearing surfaces, or assess the contact stress by other means.",
            )
        capacity = d * length * f / 2.0 * 1e-3
    else:
        if v["contact_angle"] is not None:
            raise CalcError(
                "invalid_value",
                "The contact angle applies to pin bearings only.",
                hint="Leave contact_angle out for curved and roller bearings.",
            )
        capacity = line_contact_capacity(n, d, length, f, v["elastic_modulus"]) * 1e-3
    out = {"capacity": capacity}
    if v["reaction"] is not None:
        out["utilisation"] = v["reaction"] / capacity
        if kind == "pin":
            out["bearing_stress"] = 2.0 * v["reaction"] * 1e3 / (d * length)
        if out["utilisation"] > 1.0:
            ctx.warn("check_fails", "The reaction exceeds the contact strength of the bearing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curved, roller and pin bearings: contact strength (GB 50017)",
        version="1.0.0",
        summary=(
            "Largest reaction of a curved (rocker) bearing or a roller bearing on a flat plate per GB 50017 "
            "clause 12.6.2, and the bearing stress of a pin bearing per clause 12.6.3."
        ),
        keywords=(
            "GB 50017 roller bearing reaction",
            "rocker bearing line contact strength",
            "pin bearing stress hinge support",
            "steel bearing Hertz contact design",
            "弧形支座",
            "辊轴支座 承载力",
            "铰轴支座 承压应力",
            "支座反力 接触强度",
        ),
        inputs=(
            Param(
                "bearing_type", "Curved (rocker) bearing, roller bearing or pin bearing.", kind="choice", choices=TYPES
            ),
            Param(
                "diameter",
                "Twice the radius of the curved surface at the contact, the roller diameter, or the pin diameter.",
                unit="mm",
                symbol="d",
                **_POS,
            ),
            Param(
                "contact_length",
                "Length of the contact line, or of the pin contact surface.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param("design_strength", "Design strength of the steel.", unit="MPa", symbol="f", **_POS),
            Param("reaction", "Design reaction of the bearing.", unit="kN", symbol="R", required=False, **_POS),
            Param(
                "roller_count",
                "Number of rollers.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="A curved bearing and a single roller have one contact line.",
                hard_min=1,
                hard_max=20,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Value of Table 4.4.8 of GB 50017-2017.",
                **_POS,
            ),
            Param(
                "contact_angle",
                "Pin bearing: central angle of the free contact surface.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=180.0,
            ),
        ),
        outputs=(
            Output("capacity", "Largest reaction the bearing can carry.", "kN", "R_max"),
            Output("utilisation", "R divided by the capacity.", "1", "R/R_max"),
            Output("bearing_stress", "Pin bearing stress 2R/(d·l).", "MPa", "σ"),
        ),
        formulas=(
            "curved, roller: R ≤ 40·n·d·l·f²/E",
            "pin: σ = 2R/(d·l) ≤ f",
        ),
        assumptions=("The load is shared equally by the rollers.",),
        limitations=(
            "Contact strength only. The plates, the bearing of the masonry or concrete below, and the "
            "anchorage are separate checks.",
            "Flat plate bearings, elastomeric pads and spherical bearings are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-5208", "mechanical/G-6309", "mechanical/G-6310"),
        formula=_formula,
    )
)
