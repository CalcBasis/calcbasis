"""mechanical/L-5207 — roof snow load and drifts at higher roofs, National Building Code of Canada 2015, 4.1.6."""

from __future__ import annotations

from math import exp, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nbc_canada import CATEGORY, IMPORTANCE, LIMIT_STATE, nbc, warn_edition

CALC_ID = "mechanical/L-5207"
EXPOSURE = {"sheltered": 1.0, "exposed_rural": 0.75, "exposed_north_of_treeline": 0.5}
SOURCES = ("upper", "lower_upwind", "lower_downwind")  # cases I, II and III


def characteristic_length(a: float, b: float) -> float:
    w, length = min(a, b), max(a, b)
    return 2.0 * w - w * w / length


def basic_factor(length: float, cw: float) -> float:
    if length <= 70.0 / cw**2:
        return 0.8
    return (1.0 - (1.0 - 0.8 * cw) * exp(-(length * cw**2 - 70.0) / 100.0)) / cw


def slope_factor(angle: float, slippery: bool) -> float:
    low, high = (15.0, 60.0) if slippery else (30.0, 70.0)
    return min(max((high - angle) / (high - low), 0.0), 1.0)


def _peak(v, density: float, cb: float) -> tuple[float, int]:
    """C_a0, the highest of the cases whose source area is given, and the number of that case."""
    ss, best = v["ground_snow_load"], (0.0, 0)
    source_exposed = EXPOSURE[v["source_exposure"]] < 1.0
    for number, name in enumerate(SOURCES, start=1):
        sides = v[f"{name}_width"], v[f"{name}_length"]
        if None in sides:
            if sides != (None, None):
                raise CalcError("missing_input", f"{CALC_ID}: the source area {name} needs both sides.", hint=f"Give {name}_width and {name}_length.")  # fmt: skip
            continue
        beta = 1.0 if number == 1 else 0.67
        length = characteristic_length(*sides)
        parapet = v["upper_parapet"] if number == 1 else v["lower_parapet"]
        shelter = min(max(parapet - 0.8 * ss / density, 0.0), length / 5.0)
        f = 0.35 * beta * sqrt(density * (length - 5.0 * shelter) / ss) + cb
        if not source_exposed:
            f = min(f, 5.0)
        value = min(beta * density * v["step_height"] / (cb * ss), f / cb)
        best = max(best, (value, number))
    if best[1] == 0:
        raise CalcError("missing_input", f"{CALC_ID}: a drift needs a source area.", hint="Give upper_width and upper_length, or the same for the lower roof.")  # fmt: skip
    return best


def _drift(v, ctx, load, uniform: float, cb: float, cw: float, cs: float, density: float) -> dict:
    ss, step, gap = v["ground_snow_load"], v["step_height"], v["gap"]
    if gap > 5.0 or step <= 0.8 * ss / density:
        ctx.warn("no_drift", "Gap above 5 m or step of at most 0.8·S_s/γ: no drift from the higher roof.")
        return {}
    peak, number = _peak(v, density, cb)
    if peak <= 1.0:
        ctx.warn("no_drift", "The accumulation factor at the step is not above 1.0.")
        return {}
    length = 5.0 * cb * ss / density * (peak - 1.0)
    reach = 10.0 * (step - cb * cw * ss / density)

    def at(x):
        return load(1.0, cb, cs, peak - (peak - 1.0) * x / length if x < length else 1.0)

    out = {
        "drift_factor": peak,
        "governing_case": number,
        "drift_length": length,
        "drift_peak_load": at(gap),
        "drift_line_load": 0.5 * (at(gap) - load(1.0, cb, cs, 1.0)) * max(length - gap, 0.0),
        "sheltered_length": max(reach, length),
        "snow_density": density,
    }
    x = v["distance"]
    if x is not None:
        if x < gap:
            raise CalcError("invalid_value", f"{CALC_ID}: the point lies in the gap.", hint="distance is measured from the wall of the higher roof and is at least gap.")  # fmt: skip
        out["load_at_distance"] = at(x) if x <= max(reach, length) else uniform
    return out


def _formula(v, ctx):
    ss, rain, angle = v["ground_snow_load"], v["rain_load"], v["roof_angle"]
    cw = EXPOSURE[v["exposure"]]
    if cw < 1.0 and v["importance_category"] in ("high", "post_disaster"):
        raise CalcError("conflicting_inputs", f"{CALC_ID}: C_w stays 1.0 for the High and Post-disaster categories.", hint="Use exposure = sheltered (4.1.6.2.(4)).")  # fmt: skip
    importance = 0.9 if v["limit_state"] == "serviceability" else IMPORTANCE[v["importance_category"]]
    cs = slope_factor(angle, v["surface"] == "slippery")
    length = characteristic_length(v["roof_width"], v["roof_length"])

    def load(w, b, s, a):
        snow = ss * b * w * s * a
        return importance * (snow + min(rain, snow))

    cb = basic_factor(length, cw)
    ca = v["accumulation_factor"]
    uniform = load(cw, cb, cs, ca)
    out = {
        "snow_load": uniform,
        "partial_load": 0.5 * uniform,
        "basic_factor": cb,
        "exposure_factor": cw,
        "slope_factor": cs,
        "importance_factor": importance,
        "characteristic_length": length,
    }
    sheltered = basic_factor(length, 1.0)
    if v["roof_shape"] == "gable" and angle > 15.0:
        out["unbalanced_factor"] = min(0.25 + angle / 20.0, 1.25)
        out["unbalanced_load"] = load(1.0, sheltered, cs, out["unbalanced_factor"])
    if v["step_height"] is not None:
        density = min(4.0, 0.43 * ss + 2.2)
        own = 1.0 if v["lower_parapet"] > 0.0 else cs
        out |= _drift(v, ctx, load, uniform, sheltered, cw, own, density)
    warn_edition(ctx)
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="m", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Roof snow load and drifts (NBC Canada 2015)",
        version="1.0.0",
        summary="Specified snow load of a roof in Canada with the factors C_b, C_w, C_s and C_a of the National Building Code 2015, the unbalanced load of gable roofs and the drift on a roof below a higher one.",
        keywords=(
            "NBCC 2015 snow load",
            "National Building Code of Canada snow",
            "Ss Sr Cb Cw Cs Ca",
            "snow drift multi-level roof Canada",
            "accumulation factor Ca0",
            "basic roof snow load factor",
            "加拿大规范雪荷载",
            "加拿大雪荷载",
            "高低屋面积雪",
        ),
        inputs=(
            Param(
                "ground_snow_load",
                "1-in-50-year ground snow load S_s of the place, from Table C-2 of the code.",
                unit="kPa",
                symbol="S_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "rain_load",
                "1-in-50-year associated rain load S_r of the place, from Table C-2 of the code.",
                unit="kPa",
                symbol="S_r",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "roof_width",
                "One plan dimension of the roof that is designed.",
                unit="m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_length",
                "The other plan dimension of that roof.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_angle",
                "Slope of the roof.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="Flat roof.",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "roof_shape",
                "Shape of the roof; a gable above 15 degrees gets the unbalanced load too.",
                kind="choice",
                choices=("flat_or_shed", "gable"),
                default="flat_or_shed",
                default_reason="No unbalanced case.",
            ),
            Param(
                "surface",
                "Surface: slippery only where snow and ice can slide completely off the roof.",
                kind="choice",
                choices=("normal", "slippery"),
                default="normal",
                default_reason="Safe side.",
            ),
            Param(
                "exposure",
                "Wind exposure of the roof. The exposed cases need open terrain on all sides, no obstructions and the Low or Normal category.",
                kind="choice",
                choices=tuple(EXPOSURE),
                default="sheltered",
                default_reason="C_w = 1.0, safe side.",
            ),
            CATEGORY,
            LIMIT_STATE,
            Param(
                "accumulation_factor",
                "Accumulation factor for the uniform load, 1.0 unless another rule of the code gives a value.",
                symbol="C_a",
                default=1.0,
                default_reason="Uniform snow.",
                hard_min=0.0,
                hard_max=20.0,
            ),
            _length("step_height", "Height from this roof to the top of the parapet of a higher roof beside it.", "h"),
            Param(
                "gap",
                "Horizontal gap between the higher building and this roof.",
                unit="m",
                symbol="a",
                default=0.0,
                default_reason="The roofs touch.",
                hard_min=0.0,
            ),
            _length("upper_width", "Case I, snow from the higher roof: one side of that roof.", "w_s1"),
            _length("upper_length", "Case I: the other side of the higher roof.", "l_s1"),
            Param(
                "upper_parapet",
                "Height of the parapet around all edges of the higher roof, 0 if an edge has none.",
                unit="m",
                symbol="h_p1",
                default=0.0,
                default_reason="No complete parapet.",
                hard_min=0.0,
            ),
            _length(
                "lower_upwind_width",
                "Case II, snow of this roof blown against the step: one side of that area.",
                "w_s2",
            ),  # fmt: skip
            _length("lower_upwind_length", "Case II: the other side of the area.", "l_s2"),
            _length(
                "lower_downwind_width",
                "Case III, snow of the lower roof behind the higher part: one side of that area.",
                "w_s3",
            ),  # fmt: skip
            _length("lower_downwind_length", "Case III: the other side of the area.", "l_s3"),
            Param(
                "lower_parapet",
                "Height of the parapet around all edges of the lower roof, 0 if an edge has none.",
                unit="m",
                symbol="h_p2",
                default=0.0,
                default_reason="No complete parapet.",
                hard_min=0.0,
            ),
            Param(
                "source_exposure",
                "Wind exposure of the source areas; the cap F ≤ 5 holds only for sheltered ones.",
                kind="choice",
                choices=tuple(EXPOSURE),
                default="sheltered",
                default_reason="C_ws = 1.0.",
            ),
            _length("distance", "Distance from the step of a point where the load is wanted.", "x"),
        ),
        outputs=(
            Output("snow_load", "Specified load for the whole roof.", "kPa", "S"),
            Output("partial_load", "Half load for the partial loading case.", "kPa", "S/2"),
            Output("basic_factor", "Basic roof snow load factor.", "1", "C_b"),
            Output("exposure_factor", "Wind exposure factor.", "1", "C_w"),
            Output("slope_factor", "Slope factor.", "1", "C_s"),
            Output("importance_factor", "Importance factor.", "1", "I_s"),
            Output(
                "unbalanced_load",
                "Load on the downwind side of a gable above 15 degrees, with none upwind.",
                "kPa",
                "S_u",
            ),  # fmt: skip
            Output("unbalanced_factor", "Accumulation factor of that side.", "1", "C_au"),
            Output(
                "drift_peak_load", "Largest load of the drift, at the step or at the edge behind the gap.", "kPa", "S_0"
            ),  # fmt: skip
            Output("drift_length", "Length of the drift from the step.", "m", "x_d"),
            Output("drift_factor", "Peak accumulation factor at the step.", "1", "C_a0"),
            Output("governing_case", "Case that governs: 1, 2 or 3.", "1", "n_c"),
            Output("drift_line_load", "Drift above the level load, per metre of step.", "kN/m", "Q_d"),
            Output("load_at_distance", "Load at the given distance from the step.", "kPa", "S_x"),
            Output("sheltered_length", "Length beside the step where C_w is 1.0.", "m", "x_10"),
            Output("characteristic_length", "Characteristic length of the roof.", "m", "l_c", True),
            Output("snow_density", "Specific weight of the snow.", "kN/m^3", "γ", True),
        ),
        formulas=(
            "S = I_s [S_s C_b C_w C_s C_a + S_r], S_r ≤ S_s C_b C_w C_s C_a",
            "C_b = 0.8 (l_c ≤ 70/C_w²), else (1/C_w) [1 − (1 − 0.8 C_w) exp(−(l_c C_w² − 70)/100)]",
            "l_c = 2 w − w²/l, γ = min(4.0, 0.43 S_s + 2.2)",
            "C_a0 = min(β γ h / (C_b S_s), F / C_b), F = 0.35 β √(γ (l_cs − 5 h_p') / S_s) + C_b",
            "x_d = 5 (C_b S_s / γ) (C_a0 − 1), C_a = C_a0 − (C_a0 − 1) x / x_d",
            "h_p' = h_p − 0.8 S_s / γ, 0 ≤ h_p' ≤ l_cs / 5",
        ),
        assumptions=(
            "Beside the step C_b is taken with C_w = 1.0, since the code sets C_w = 1.0 there.",
            "β is 1.0 for snow from the higher roof and 0.67 for snow from the lower roof; F is at most 5 for sheltered sources.",
            "Where the lower roof has a parapet, C_s = 1.0 in the drift; otherwise it follows the slope.",
        ),
        limitations=(
            "Drifts at corners and roof projections, sliding snow, valleys and curved roofs are not included.",
            "The rain load of 4.1.6.4 has to be compared separately.",
            "The place values S_s and S_r are not included.",
        ),
        sources=(
            nbc(
                "4.1.6.2, 4.1.6.3, 4.1.6.5, 4.1.6.6, 4.1.6.9, 4.1.6.13",
                "Snow load, factors, partial loading, drifts at steps, gable roofs and specific weight.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5002", "mechanical/L-5010", "mechanical/L-5102", "mechanical/L-5107"),
        formula=_formula,
    )
)
