"""mechanical/M-3005 — dynamic equivalent load of a radial rolling bearing under radial and axial load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import iso_281

CALC_ID = "mechanical/M-3005"

# type -> (Y·tan α for F_a/F_r ≤ e, X above e, Y·tan α above e); X is 1 below e and e = 1.5·tan α
FACTORS = {
    "single_row_roller": (0.0, 0.4, 0.4),
    "double_row_roller": (0.45, 0.67, 0.67),
    "double_row_self_aligning_ball": (0.42, 0.65, 0.65),
}


def _formula(v, ctx):
    radial, axial = v["radial_load"], v["axial_load"]
    if radial == 0.0 and axial == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: both loads are zero.", hint="Give a radial or an axial load.")
    kind = v["bearing_type"]
    if kind == "factors_from_catalogue":
        missing = [name for name in ("limit_e", "factor_x", "factor_y") if v[name] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: factors_from_catalogue needs {', '.join(missing)}.",
                hint="For deep groove and angular contact ball bearings take e, X and Y from the bearing catalogue.",
            )
        limit, x2, y2, y1 = v["limit_e"], v["factor_x"], v["factor_y"], v["factor_y_below"]
    else:
        angle = v["contact_angle"]
        if angle is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {kind} needs contact_angle.",
                hint="Give the nominal contact angle from the catalogue, or use factors_from_catalogue with e, X and Y.",
            )
        if any(v[name] is not None for name in ("limit_e", "factor_x", "factor_y")):
            ctx.warn(
                "factors_ignored", "e, X and Y are calculated from the contact angle; the given ones are not used."
            )
        if angle == 0.0:
            if axial > 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: a bearing with a contact angle of 0 has no axial capacity in this method.",
                    hint="Cylindrical roller bearings with ribs carry some axial load; ask the bearing maker.",
                )
            limit, x2, y2, y1 = 0.0, 1.0, 0.0, 0.0
        else:
            tangent = math.tan(math.radians(angle))
            low, x2, high = FACTORS[kind]
            limit, y1, y2 = 1.5 * tangent, low / tangent, high / tangent
    above = axial > limit * radial
    x, y = (x2, y2) if above else (1.0, y1)
    load = x * radial + y * axial
    out = {
        "equivalent_load": load,
        "factor_x_used": x,
        "factor_y_used": y,
        "limit_e_used": limit,
        "axial_ratio": axial / radial if radial > 0.0 else None,
    }
    rating = v["dynamic_load_rating"]
    if rating is not None:
        out["load_ratio"] = rating / load
    if kind in ("single_row_roller", "factors_from_catalogue") and load < radial:
        ctx.warn(
            "below_radial_load",
            "The equivalent load is below the radial load; check e, X and Y. Bearing catalogues then use P = F_r.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing: dynamic equivalent load from radial and axial load",
        version="1.0.0",
        summary=(
            "Dynamic equivalent radial load P = X·F_r + Y·F_a of a radial rolling bearing, with the factors of "
            "ISO 281 for tapered, spherical and other roller bearings and self-aligning ball bearings from the "
            "contact angle, or with e, X and Y from the catalogue for deep groove and angular contact ball "
            "bearings."
        ),
        keywords=(
            "equivalent dynamic load",
            "bearing equivalent load",
            "X and Y factors",
            "radial and axial load",
            "tapered roller bearing",
            "spherical roller bearing",
            "ISO 281",
            "GB/T 6391",
            "当量动载荷",
            "轴承径向载荷",
            "轴承轴向载荷",
            "圆锥滚子轴承",
            "调心滚子轴承",
            "滚动轴承",
        ),
        inputs=(
            Param(
                "bearing_type",
                "single_row_roller: tapered or other single-row roller bearing. double_row_roller: spherical roller "
                "bearing or a pair mounted as a unit. double_row_self_aligning_ball: self-aligning ball bearing. "
                "factors_from_catalogue: any type, with your own e, X and Y.",
                kind="choice",
                choices=(*FACTORS, "factors_from_catalogue"),
            ),
            Param("radial_load", "Radial load on the bearing.", unit="kN", symbol="F_r", hard_min=0.0),
            Param(
                "axial_load",
                "Axial load on the bearing, including the axial force that a neighbouring tapered or angular "
                "contact bearing induces.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="radial load only",
                hard_min=0.0,
            ),
            Param(
                "contact_angle",
                "Nominal contact angle (not for factors_from_catalogue).",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=45.0,
                range_reason="radial bearings have contact angles up to 45°",
            ),
            Param(
                "limit_e",
                "Limit e of F_a/F_r from the catalogue.",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "factor_x", "Radial factor X for F_a/F_r > e.", symbol="X", required=False, hard_min=0.0, hard_max=1.5
            ),
            Param(
                "factor_y", "Axial factor Y for F_a/F_r > e.", symbol="Y", required=False, hard_min=0.0, hard_max=10.0
            ),
            Param(
                "factor_y_below",
                "Axial factor for F_a/F_r ≤ e; above 0 for double-row bearings (Y_1 in catalogues).",
                symbol="Y_1",
                default=0.0,
                default_reason="single-row bearing",
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "dynamic_load_rating",
                "Basic dynamic load rating C (optional; gives C/P).",
                unit="kN",
                symbol="C",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_load", "Dynamic equivalent load.", "kN", "P"),
            Output("axial_ratio", "Axial over radial load.", "1", "F_a/F_r"),
            Output("limit_e_used", "Limit e that was used.", "1", "e"),
            Output("factor_x_used", "Radial factor that was used.", "1", "X"),
            Output("factor_y_used", "Axial factor that was used.", "1", "Y"),
            Output("load_ratio", "Load rating over equivalent load.", "1", "C/P"),
        ),
        formulas=(
            "P = X·F_r + Y·F_a",
            "e = 1.5·tan α",
            "X = 1, Y = 0 | 0.45·cot α | 0.42·cot α (F_a/F_r ≤ e)",
            "X = 0.4 | 0.67 | 0.65 (F_a/F_r > e)",
            "Y = 0.4·cot α | 0.67·cot α | 0.65·cot α (F_a/F_r > e)",
        ),
        assumptions=(
            "Constant loads; for a duty cycle find P for each step and go on with mechanical/M-3106.",
            "The three values separated by | stand for single-row roller, double-row roller and double-row "
            "self-aligning ball bearings.",
        ),
        limitations=(
            "The factors of deep groove and angular contact ball bearings depend on the axial load and the "
            "bearing; this calculation does not look them up.",
            "The axial force that a tapered bearing induces under radial load is not calculated here.",
            "Thrust bearings are not covered.",
        ),
        sources=(
            iso_281(
                "5.2, 7.2, table 3 (self-aligning ball bearings) and table 8",
                "P_r = X·F_r + Y·F_a with X, Y and e = 1.5·tan α for radial roller bearings with α ≠ 0 and "
                "self-aligning ball bearings; P_r = F_r for α = 0 under radial load only.",
            ),
        ),
        related=("mechanical/M-3101", "mechanical/M-3106", "mechanical/M-3107"),
        formula=_formula,
    )
)
