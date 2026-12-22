"""mechanical/M-3007 — static equivalent load and static safety factor of a rolling bearing (ISO 76)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import positive

CALC_ID = "mechanical/M-3007"

ISO_76 = Source(
    title="ISO 76:1987, Rolling bearings - Static load ratings",
    publisher="ISO; read as the identical Indian Standard IS 3823:1988",
    license_status="method_cited",
    section="4.2, 5.2, 6.2, 7.2, tables 2 and 3",
    url="https://law.resource.org/pub/in/bis/S01/is.3823.1988.pdf",
    note="P_0r = max(X_0·F_r + Y_0·F_a, F_r) for radial bearings and P_0a = 2.3·F_r·tan α + F_a for thrust bearings, "
    "with the factors X_0 and Y_0. ISO 76:2006 replaced this edition and was not read.",
)

# type -> (X_0, Y_0·tan α)
BY_ANGLE = {
    "self_aligning_ball_single_row": (0.5, 0.22),
    "self_aligning_ball_double_row": (1.0, 0.44),
    "single_row_roller": (0.5, 0.22),
    "double_row_roller": (1.0, 0.44),
}
# angular contact ball bearings: X_0 and Y_0 at 15, 20, ... 45°
ANGLES = (15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0)
ANGULAR = {
    "angular_contact_ball_single_row": (0.5, (0.46, 0.42, 0.38, 0.33, 0.29, 0.26, 0.22)),
    "angular_contact_ball_double_row": (1.0, (0.92, 0.84, 0.76, 0.66, 0.58, 0.52, 0.44)),
}
THRUST = ("thrust_single_direction", "thrust_double_direction")


def _interpolate(angle: float, values: tuple[float, ...]) -> float:
    if not ANGLES[0] <= angle <= ANGLES[-1]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: ISO 76 gives the factors of angular contact ball bearings for 15° to 45°, not {angle:g}°.",
            hint="Take X_0 and Y_0 from the bearing catalogue and choose factors_from_catalogue.",
        )
    i = min(int((angle - ANGLES[0]) // 5.0), len(ANGLES) - 2)
    return values[i] + (values[i + 1] - values[i]) * (angle - ANGLES[i]) / 5.0


def _factors(kind: str, v) -> tuple[float, float]:
    """X_0 and Y_0 of a radial bearing."""
    if kind == "deep_groove_ball":
        return 0.6, 0.5
    if kind == "factors_from_catalogue":
        if v["factor_x0"] is None or v["factor_y0"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: factors_from_catalogue needs factor_x0 and factor_y0.",
                hint="Take both from the bearing catalogue.",
            )
        return v["factor_x0"], v["factor_y0"]
    angle = v["contact_angle"]
    if kind in ANGULAR:
        x, values = ANGULAR[kind]
        return x, _interpolate(angle, values)
    if angle == 0.0:
        if v["axial_load"] > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: ISO 76 gives no equivalent load for a bearing with a contact angle of 0 and an axial "
                "load.",
                hint="Ask the bearing maker how much axial load the ribs can take.",
            )
        return 1.0, 0.0
    x, y = BY_ANGLE[kind]
    return x, y / math.tan(math.radians(angle))


def _thrust(kind: str, v, ctx) -> float:
    angle, radial, axial = v["contact_angle"], v["radial_load"], v["axial_load"]
    if angle == 90.0:
        if radial > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a thrust bearing with a contact angle of 90° carries axial load only.",
                hint="Take the radial load with another bearing.",
            )
        return axial
    tangent = math.tan(math.radians(angle))
    if kind == "thrust_single_direction":
        ratio = radial * tangent / axial if axial > 0.0 else math.inf
        if ratio > 0.67:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the radial load is too large for the axial load; ISO 76 covers F_r/F_a up to "
                f"{0.67 / tangent:.3g} here.",
                hint="Raise the axial load, for example by springs, or take the radial load with another bearing.",
            )
        if ratio > 0.44:
            ctx.warn(
                "less_conservative",
                f"F_r/F_a is above 0.44·cot α = {0.44 / tangent:.3g}; ISO 76 calls the result satisfactory but less "
                "conservative there.",
            )
    return 2.3 * radial * tangent + axial


def _formula(v, ctx):
    kind, radial, axial = v["bearing_type"], v["radial_load"], v["axial_load"]
    if radial == 0.0 and axial == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: both loads are zero.", hint="Give a radial or an axial load.")
    if v["contact_angle"] is None and kind not in ("deep_groove_ball", "factors_from_catalogue"):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {kind} needs contact_angle.",
            hint="Give the nominal contact angle from the catalogue.",
        )
    out = {}
    if kind in THRUST:
        load = _thrust(kind, v, ctx)
    else:
        x, y = _factors(kind, v)
        load = max(x * radial + y * axial, radial)
        out |= {"factor_x0_used": x, "factor_y0_used": y}
    out["static_equivalent_load"] = load
    if v["static_load_rating"] is not None:
        out["static_safety_factor"] = v["static_load_rating"] / load
    needed = v["required_safety_factor"]
    if needed is not None:
        out["required_static_rating"] = needed * load
        if out.get("static_safety_factor", math.inf) < needed:
            ctx.warn(
                "static_safety_too_low",
                f"The static safety factor is {out['static_safety_factor']:.3g}, below the {needed:g} asked for.",
            )
    if out.get("static_safety_factor", 1.0) < 1.0:
        ctx.warn(
            "above_static_rating",
            "The load is above the static load rating: expect permanent dents of more than about 0.0001 of the "
            "rolling element diameter, which make the bearing noisy and rough.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing: static equivalent load and static safety factor",
        version="1.0.0",
        summary=(
            "Static equivalent load P_0 of a ball or roller bearing under radial and axial load by ISO 76, for "
            "bearings that stand still, turn slowly, swing or take shocks, and the static safety factor S_0 = C_0/P_0 "
            "or the static load rating needed."
        ),
        keywords=(
            "static equivalent load",
            "static safety factor",
            "static load rating",
            "X0 and Y0 factors",
            "slow rotating bearing",
            "thrust bearing",
            "ISO 76",
            "GB/T 4662",
            "当量静载荷",
            "静安全系数",
            "额定静载荷",
            "轴承静载荷",
            "推力轴承",
            "滚动轴承",
        ),
        inputs=(
            Param(
                "bearing_type",
                "Type of bearing. single_row_roller includes tapered roller bearings, double_row_roller includes "
                "spherical roller bearings and pairs mounted back to back or face to face. thrust: ball or roller "
                "thrust bearing with a contact angle above 45°.",
                kind="choice",
                choices=("deep_groove_ball", *ANGULAR, *BY_ANGLE, *THRUST, "factors_from_catalogue"),
            ),
            Param("radial_load", "Largest radial load.", unit="kN", symbol="F_r", hard_min=0.0),
            Param(
                "axial_load",
                "Axial load that acts at the same time.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="radial load only",
                hard_min=0.0,
            ),
            Param(
                "contact_angle",
                "Nominal contact angle; not needed for deep groove ball bearings.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
                range_reason="contact angles run from 0° (radial) to 90° (thrust)",
            ),
            positive("static_load_rating", "Basic static load rating from the catalogue (optional).", "kN", "C_0"),
            positive("required_safety_factor", "Static safety factor wanted (optional).", "1", "S_req"),
            Param(
                "factor_x0",
                "Radial factor, only for factors_from_catalogue.",
                symbol="X_0",
                required=False,
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "factor_y0",
                "Axial factor, only for factors_from_catalogue.",
                symbol="Y_0",
                required=False,
                hard_min=0.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("static_equivalent_load", "Static equivalent load.", "kN", "P_0"),
            Output("static_safety_factor", "Static load rating over equivalent load.", "1", "S_0"),
            Output("required_static_rating", "Static load rating needed.", "kN", "C_0,req"),
            Output("factor_x0_used", "Radial factor that was used.", "1", "X_0"),
            Output("factor_y0_used", "Axial factor that was used.", "1", "Y_0"),
        ),
        formulas=(
            "P_0 = max(X_0·F_r + Y_0·F_a, F_r) (radial bearings)",
            "X_0 = 0.6, Y_0 = 0.5 (deep groove ball)",
            "X_0 = 0.5, Y_0 = 0.22·cot α (single row, roller or self-aligning)",
            "X_0 = 1, Y_0 = 0.44·cot α (double row, roller or self-aligning)",
            "P_0 = 2.3·F_r·tan α + F_a (thrust bearings)",
            "S_0 = C_0/P_0",
            "C_0,req = S_req·P_0",
        ),
        assumptions=(
            "For angular contact ball bearings Y_0 is read from table 2 of ISO 76 between 15° and 45° and "
            "interpolated.",
            "For a pair in tandem use the single-row type, the total load and the sum of the ratings; for a pair back "
            "to back or face to face the double-row type and twice the rating.",
        ),
        limitations=(
            "How much axial load a deep groove bearing may take depends on its design; see the catalogue.",
            "ISO 76 sets no safety factor; the maker recommends one for quiet running, normal use or shocks.",
            "Bearings with truncated contacts, misalignment, preload or extra large clearance are not covered.",
        ),
        sources=(ISO_76,),
        related=("mechanical/M-3005", "mechanical/M-3101", "mechanical/M-3107"),
        formula=_formula,
    )
)
