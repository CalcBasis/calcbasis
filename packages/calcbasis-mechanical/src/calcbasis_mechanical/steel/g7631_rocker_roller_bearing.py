"""mechanical/G-7631 — metal rocker or roller bearing of a bridge, AASHTO LRFD 14.7.1 after the FHWA superstructure manual."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7631"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d1, fy, es = v["diameter"], v["yield_strength"], v["elastic_modulus"]
    curve = 1.0
    if v["mating_surface"] != "flat":
        d2 = v["mating_diameter"]
        if d2 is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a curved mating surface needs mating_diameter. No result is returned.",
                hint="Enter its diameter, or choose flat.",
            )
        if v["mating_surface"] == "concave" and d2 <= d1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a concave surface must be wider than the rocker. No result is returned.",
                hint="Check mating_diameter.",
            )
        curve = 1.0 - d1 / d2 if v["mating_surface"] == "concave" else 1.0 + d1 / d2
    if v["shape"] == "cylindrical":
        if v["width"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cylindrical rocker or roller needs width. No result is returned.",
                hint="Enter the length of the line of contact.",
            )
        resistance = 8.0 * v["width"] * d1 / curve * fy**2 / es
    else:
        resistance = 40.0 * (d1 / curve) ** 2 * fy**3 / es**2
    ratio = v["service_load"] * 1000.0 / resistance
    if ratio > 1.0:
        ctx.warn("contact", "The contact load is above the limit: use a larger diameter or stronger steel.")
    return {"load_ratio": ratio, "contact_resistance": resistance / 1000.0, "equivalent_diameter": d1 / curve}


register(
    Calculation(
        id=CALC_ID,
        name="Metal rocker or roller bearing of a bridge: contact load (AASHTO LRFD)",
        version="1.0.0",
        summary="Service load that a cylindrical or spherical metal rocker or roller of a bridge bearing can pass through its line or point of contact, on a flat, concave or convex surface.",
        keywords=(
            "rocker bearing bridge contact load AASHTO 14.7.1",
            "steel roller bearing expansion bridge",
            "Hertz contact rocker 8 W D Fy^2/E",
            "mechanical bridge bearing",
            "桥梁 辊轴支座 接触承载力",
            "钢摇轴支座 弧形支座 AASHTO",
            "滚轴支座 线接触 桥梁",
        ),
        inputs=(
            Param("shape", "Shape of the rocker or roller.", kind="choice", choices=("cylindrical", "spherical")),
            Param("diameter", "Diameter of the rocker or roller surface.", unit="mm", symbol="D_1", **_POS),
            Param(
                "width", "Length of the line of contact of a cylinder.", unit="mm", symbol="W", required=False, **_POS
            ),
            Param(
                "mating_surface",
                "Surface that it bears on.",
                kind="choice",
                choices=("flat", "concave", "convex"),
                default="flat",
                default_reason="Flat plate.",
            ),
            Param(
                "mating_diameter",
                "Diameter of a curved mating surface.",
                unit="mm",
                symbol="D_2",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength", "Yield strength of the weaker steel at the contact.", unit="MPa", symbol="F_y", **_POS
            ),
            Param("service_load", "Service load on this contact.", unit="kN", symbol="P_s", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("load_ratio", "Load over the limit.", "1", "η"),
            Output("contact_resistance", "Largest service load.", "kN", "P_r"),
            Output(
                "equivalent_diameter",
                "Diameter of a roller on a flat plate with the same contact.",
                "mm",
                "D_eq",
                intermediate=True,
            ),
        ),
        formulas=(
            "D_eq = D_1/(1 − D_1/D_2), flat: D_eq = D_1, convex: D_2 negative",
            "Cylindrical: P_r = 8·W·D_eq·F_y²/E",
            "Spherical: P_r = 40·D_eq²·F_y³/E²",
        ),
        assumptions=(
            "Both parts are steel with the same modulus of elasticity.",
            "The load is shared evenly along the line of contact.",
        ),
        limitations=(
            "The bearing must be lined up with the axis of the largest rotation.",
            "Several rollers in one nest share the load unevenly. Divide the load with care.",
            "Friction, web thickness of rockers and pintles are not checked.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "8.2.4.3 (page 8.43)"),),
        related=(
            "mechanical/G-7630",
            "mechanical/G-7628",
        ),
        formula=_formula,
    )
)
