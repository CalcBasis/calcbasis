"""mechanical/V-3105 — formed heads under external pressure, GB/T 150.3-2024 clauses 7.3.3, 7.4.3 and 7.5.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v3010_gb_sphere_external_pressure import E_MOD, FACTOR_B, OUTPUTS, PRESSURE, THICKNESS, evaluate

CALC_ID = "mechanical/V-3105"

GB_HEADS = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clauses 7.3.3 (ellipsoidal heads), 7.4.3 "
    "(torispherical heads) and 7.5.2 (spherical cap heads) under pressure on the convex side",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. A head with pressure on "
    "its convex side is designed as a sphere under external pressure (clause 6.4, V-3010) with an equivalent "
    "outside radius: R_o = K_1·D_o for an ellipsoidal head, K_1 from table 7-2 by D_o/(2·h_o) with linear "
    "interpolation (0.9 for the standard head); the outside radius of the crown for a torispherical head "
    "and for a spherical cap. A hemispherical head is a sphere of its own radius. The nine values of K_1 "
    "are restated in our own tabulation. The 2011 edition was not read.",
)

SHAPES = ("ellipsoidal", "torispherical", "spherical_cap", "hemispherical")
# D_o/(2·h_o) -> K_1 (table 7-2)
K1 = (
    (1.0, 0.50),
    (1.2, 0.57),
    (1.4, 0.65),
    (1.6, 0.73),
    (1.8, 0.81),
    (2.0, 0.90),
    (2.2, 0.99),
    (2.4, 1.08),
    (2.6, 1.18),
)


def k1(ratio: float) -> float:
    for (x0, y0), (x1, y1) in zip(K1, K1[1:], strict=False):
        if x0 <= ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    raise ValueError(ratio)


def _need(v, name: str, shape: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a {shape} head needs {name}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    shape = v["head_shape"]
    out = {}
    if shape == "ellipsoidal":
        do = _need(v, "outside_diameter", shape)
        ratio = _need(v, "diameter_depth_ratio", shape)
        if not K1[0][0] <= ratio <= K1[-1][0]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: D_o/(2·h_o) = {ratio:g} is outside 1.0 to 2.6, the "
                "range of the table of K_1. No result is returned.",
                hint="A ratio of 1 is a hemisphere; the standard head has 2.",
            )
        out["radius_factor"] = k1(ratio)
        radius = out["radius_factor"] * do
    elif shape == "hemispherical":
        radius = _need(v, "outside_diameter", shape) / 2.0
    else:
        radius = _need(v, "crown_outside_radius", shape)
    out["equivalent_radius"] = radius
    out.update(
        evaluate(radius, v["effective_thickness"], v["elastic_modulus"], v["factor_b"], v["external_pressure"], ctx)
    )
    return out


def _optional(name: str, text: str, symbol: str, **limits) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **limits)


register(
    Calculation(
        id=CALC_ID,
        name="Formed heads under external pressure (GB/T 150.3)",
        version="1.1.0",
        summary=(
            "Allowable external pressure of an ellipsoidal, torispherical, spherical cap or hemispherical head "
            "with pressure on the convex side by GB/T 150.3-2024: the equivalent spherical radius, factor A "
            "and [p] from the chart factor B."
        ),
        keywords=(
            "head external pressure",
            "GB/T 150.3",
            "ellipsoidal head vacuum",
            "torispherical head external pressure",
            "equivalent spherical radius",
            "国标外压封头",
            "外压封头",
            "凸面受压",
            "当量球壳外半径",
            "许用外压力",
        ),
        inputs=(
            Param("head_shape", "Shape of the head.", kind="choice", choices=SHAPES),
            _optional("outside_diameter", "Outside diameter of the head (ellipsoidal, hemispherical).", "D_o"),
            Param(
                "diameter_depth_ratio",
                "D_o/(2·h_o) of an ellipsoidal head, with h_o the outside depth of the dished part; 2 for the "
                "standard head.",
                unit="1",
                symbol="D_o/(2·h_o)",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _optional(
                "crown_outside_radius",
                "Outside radius of the spherical crown (torispherical, spherical cap): inside radius plus thickness.",
                "R_o",
            ),
            THICKNESS,
            E_MOD,
            FACTOR_B,
            PRESSURE,
        ),
        outputs=(
            *OUTPUTS[:3],
            Output("equivalent_radius", "Outside radius of the equivalent sphere.", "mm", "R_o"),
            Output("radius_factor", "K_1 of an ellipsoidal head.", "1", "K_1", intermediate=True),
            *OUTPUTS[3:],
        ),
        formulas=(
            "R_o = K_1·D_o (ellipsoidal);  R_o = crown outside radius (torispherical, spherical cap);  R_o = D_o/2 (hemispherical)",
            "A = 0.125/(R_o/δ_e)",
            "[p] = B/(R_o/δ_e);  B = 2·A·E^t/3 to the left of the material line",
        ),
        assumptions=("The head meets the shape tolerances of GB/T 150.4 for external pressure.",),
        limitations=(
            "The material charts are not included; B beyond the elastic line must be read from the standard.",
            "The reinforced edge of a spherical cap head and the knuckle of a conical head are separate checks "
            "(V-2109).",
        ),
        sources=(GB_HEADS,),
        related=("mechanical/V-3010", "mechanical/V-3101", "mechanical/V-2108", "mechanical/V-2109"),
        formula=_formula,
    )
)
