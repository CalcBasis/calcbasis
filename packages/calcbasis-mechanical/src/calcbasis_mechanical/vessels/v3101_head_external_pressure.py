"""mechanical/V-3101 — formed heads under external pressure on the convex side (ASME VIII-1 UG-33)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v3003_sphere_external_pressure import E_MOD, FACTOR_B, THICKNESS, evaluate

CALC_ID = "mechanical/V-3101"

UG33 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-33: formed heads, pressure on "
    "convex side",
    license_status="method_cited",
    note="A head under external pressure is treated as a sphere of an equivalent outside radius: half the "
    "outside diameter for a hemispherical head, K_o·D_o for an ellipsoidal head (K_o depends on D_o/(2·h_o); "
    "0.90 for a 2:1 head) and the outside crown radius for a torispherical head; then A = 0.125/(R_o/t) and "
    "P_a = B/(R_o/t) as for a sphere. The code text was not read. The K_o values (0.50 at a ratio of 1.0 to "
    "1.36 at 3.0) are restated from memory in our own tabulation; a published sample calculation by Pressure "
    "Vessel Engineering (2011) shows K_o = 0.895 for a head just under 2:1 and R_o = L + t for a torispherical "
    "head, both of which this calculation reproduces. The code also requires ellipsoidal and torispherical "
    "heads to be checked as for internal pressure at 1.67 times the external pressure; that check is made "
    "with V-2101 or V-2102 and is stated in a note.",
)

# D_o/(2·h_o) → K_o
K_TABLE = (
    (1.0, 0.50),
    (1.2, 0.57),
    (1.4, 0.65),
    (1.6, 0.73),
    (1.8, 0.81),
    (2.0, 0.90),
    (2.2, 0.99),
    (2.4, 1.08),
    (2.6, 1.18),
    (2.8, 1.27),
    (3.0, 1.36),
)
SHAPES = ("hemispherical", "ellipsoidal", "torispherical")


def k_factor(ratio: float) -> float:
    for (x0, y0), (x1, y1) in zip(K_TABLE, K_TABLE[1:], strict=False):
        if x0 <= ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID} does not apply to these inputs: D_o/(2·h_o) = {ratio:.3g} is outside the tabulated range "
        "1.0 to 3.0.",
        hint="outside_height is the outside height of the head from the tangent line.",
    )


def _need(v, name: str, shape: str):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {name} is needed for a {shape} head.",
            hint="See the description of each input for the head shape it belongs to.",
        )
    return v[name]


def _formula(v, ctx):
    shape, t = v["head_shape"], v["thickness"]
    extra = {}
    if shape == "hemispherical":
        radius = _need(v, "outside_diameter", shape) / 2.0
    elif shape == "ellipsoidal":
        d_o = _need(v, "outside_diameter", shape)
        ratio = d_o / (2.0 * _need(v, "outside_height", shape))
        extra = {"k_factor": k_factor(ratio), "axis_ratio": ratio}
        radius = extra["k_factor"] * d_o
    else:
        radius = _need(v, "outside_crown_radius", shape)
    out = evaluate(radius, t, v["elastic_modulus"], v["factor_b"], ctx, "head")
    out.update(extra)
    out["equivalent_radius"] = radius
    if shape != "hemispherical":
        out["internal_check_pressure"] = 1.67 * out["allowable_external_pressure"]
        ctx.warn(
            "check_as_internal_pressure",
            f"The code also requires this head to be adequate as for internal pressure at 1.67 times the "
            f"external pressure, with a joint efficiency of 1: check {out['internal_check_pressure']:.3f} MPa "
            "with the head thickness calculation.",
        )
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Formed heads under external pressure (ASME VIII-1 UG-33)",
        version="1.0.0",
        summary=(
            "Allowable external pressure of a hemispherical, ellipsoidal or torispherical head by the ASME "
            "VIII-1 rule: the equivalent spherical radius (K_o·D_o for ellipsoidal heads), factor A, and the "
            "pressure from the chart factor B or the elastic formula."
        ),
        keywords=(
            "external pressure",
            "ellipsoidal head",
            "torispherical head",
            "hemispherical head",
            "UG-33",
            "vacuum",
            "外压封头",
            "椭圆封头",
            "碟形封头",
            "半球封头",
            "许用外压",
        ),
        inputs=(
            Param("head_shape", "Shape of the head.", kind="choice", choices=SHAPES),
            THICKNESS,
            E_MOD,
            _length("outside_diameter", "Outside diameter of the head skirt (hemispherical and ellipsoidal).", "D_o"),
            _length("outside_height", "Outside height of an ellipsoidal head; D_o/4 for a 2:1 head.", "h_o"),
            _length("outside_crown_radius", "Outside crown radius of a torispherical head.", "R_c"),
            FACTOR_B,
        ),
        outputs=(
            Output("allowable_external_pressure", "Maximum allowable external pressure.", "MPa", "P_a"),
            Output("factor_a", "Factor A for the material chart.", "1", "A"),
            Output("equivalent_radius", "Equivalent outside spherical radius.", "mm", "R_o"),
            Output("k_factor", "K_o of an ellipsoidal head.", "1", "K_o"),
            Output("internal_check_pressure", "1.67 times the allowable external pressure.", "MPa", "1.67·P_a"),
            Output("elastic_pressure", "0.0625·E/(R_o/t)².", "MPa", "P_a,e", intermediate=True),
            Output("axis_ratio", "D_o/(2·h_o).", "1", "D_o/2h_o", intermediate=True),
            Output("radius_thickness_ratio", "R_o/t.", "1", "R_o/t", intermediate=True),
        ),
        formulas=(
            "R_o = D_o/2 (hemispherical), K_o·D_o (ellipsoidal), outside crown radius (torispherical)",
            "A = 0.125/(R_o/t)",
            "P_a = B/(R_o/t), or 0.0625·E/(R_o/t)² in the elastic range",
        ),
        assumptions=("Pressure on the convex side; head within the code's shape tolerance.",),
        limitations=(
            "The material charts are not included; B is an input.",
            "The additional check as for internal pressure at 1.67 times the external pressure is not made here.",
            "Conical heads are not covered.",
        ),
        sources=(UG33,),
        related=("mechanical/V-3003", "mechanical/V-2101", "mechanical/V-2102", "mechanical/V-3014"),
        formula=_formula,
    )
)
