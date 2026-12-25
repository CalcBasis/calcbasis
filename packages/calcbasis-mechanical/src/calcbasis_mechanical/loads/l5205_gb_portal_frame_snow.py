"""mechanical/L-5205 — snow on portal frame roofs with drifts at higher roofs, GB 51022-2015 4.3."""

from __future__ import annotations

from math import atan, degrees

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .l5203_gb_snow_distribution import slope_coefficient

CALC_ID = "mechanical/L-5205"
DENSITY = {  # 4.3.4, kg/m³
    "northeast": 180.0,
    "north_xinjiang": 180.0,
    "north_china": 160.0,
    "northwest": 160.0,
    "qinghai": 150.0,
    "south": 180.0,
    "jiangxi_zhejiang": 230.0,
}
FLAT = degrees(atan(1.0 / 20.0))  # 4.3.2 note 1
SHORTEST = 7.5  # m, least roof length in the drift formulas
GAP = 6.0  # m, no drift on the lower building from here on
PROJECTION = 4.5  # m, shorter projections cause no drift


def _roof(roof: str, angle: float) -> dict:
    mu = slope_coefficient(angle)
    if roof == "single_slope":
        return {"uniform_coefficient": mu}
    if roof == "single_span_gable":
        return {"uniform_coefficient": mu, "uneven_low": 0.75 * mu, "uneven_high": 1.25 * mu}
    flat = angle <= FLAT
    return {
        "uniform_coefficient": 1.0,
        "uneven_low": mu,
        "uneven_high": 1.0 if flat else 1.4,
        "valley_peak": 1.0 if flat else 2.0,
    }


def _need(v, *names: str) -> None:
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a drift needs {name}.",
                hint="Give region or snow_density, step_height, upper_length and lower_length; or drift = none.",
            )


def _drift(v, ctx) -> dict:
    s0, gap, projection = v["basic_snow_pressure"], v["gap"] or 0.0, v["drift"] == "projection"
    density = v["snow_density"]
    if density is None:
        _need(v, "region")
        density = DENSITY[v["region"]]
    _need(v, "step_height", "upper_length", "lower_length")
    step, base = v["step_height"], 100.0 * s0 / density
    out = {"snow_density_used": density, "base_height": base}
    none = {"drift_height": 0.0, "drift_length": 0.0, "drift_peak": 0.0, "peak_load": s0, "drift_line_load": 0.0}
    clear = step - base
    if clear <= 0.2 * base:
        ctx.warn("no_drift", "The step is not more than 1.2 times the snow depth: 4.3.3 asks for no drift.")
        return out | none
    if projection:
        if gap:
            raise CalcError("conflicting_inputs", f"{CALC_ID}: a projection has no gap.", hint="Leave gap out.")
        if v["projection_length"] is not None and v["projection_length"] <= PROJECTION:
            ctx.warn("no_drift", "The projection is not longer than 4.5 m: 4.3.3 asks for no drift.")
            return out | none
    if gap >= GAP:
        ctx.warn("no_drift", "The buildings are 6 m or more apart: 4.3.3 asks for no drift.")
        return out | none
    first, second = max(v["upper_length"], SHORTEST), max(v["lower_length"], SHORTEST)
    if projection:  # both wind directions: each length is once upwind
        first = second = max(first, second)
    root = (s0 + 0.479) ** 0.25
    lee = 0.416 * first ** (1.0 / 3.0) * root - 0.457
    windward = 0.208 * second ** (1.0 / 3.0) * root - 0.457
    free = max(lee, windward, 0.0)
    height = min(free, clear)
    length = 4.0 * free if free <= clear else min(4.0 * free**2 / clear, 8.0 * clear)
    slide = (
        not projection
        and v["upper_roof_angle"] is not None
        and v["upper_roof_angle"] > 10.0
        and v["snow_guards"] == "no"
        and gap <= step
    )
    if slide:
        height = min(1.4 * height, clear)
    height *= (GAP - gap) / GAP
    on_roof = max(length - gap, 0.0)
    if on_roof > v["lower_length"]:
        ctx.warn(
            "drift_longer_than_roof",
            "The drift is longer than the lower roof. It ends at the roof edge, and drift_line_load counts too much.",
        )
    peak = height * density / 100.0
    return out | {
        "free_drift_height": free,
        "drift_height": height,
        "drift_length": on_roof,
        "drift_peak": peak,
        "peak_load": s0 + peak,
        "drift_line_load": 0.5 * peak * on_roof,
    }


def _formula(v, ctx):
    s0 = v["basic_snow_pressure"]
    out = _roof(v["roof_shape"], v["roof_angle"])
    loads = {
        "uniform_load": out["uniform_coefficient"] * s0,
        **{f"{k}_load": out[k] * s0 for k in ("uneven_low", "uneven_high", "valley_peak") if k in out},
    }
    out["panel_load"] = max(loads.values())
    out |= loads
    if v["drift"] != "none":
        out |= _drift(v, ctx)
        out["panel_load"] = max(out["panel_load"], out["peak_load"])
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="m", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, required=False)


register(
    Calculation(
        id=CALC_ID,
        name="Snow load and snow drift on portal frame roofs (GB 51022)",
        version="1.0.0",
        summary=(
            "Snow load on the roof of a light portal frame building to GB 51022-2015 4.3: uniform and uneven snow on "
            "single-slope, gable and multispan gable roofs, and the drift on a lower roof beside a higher roof, on a "
            "building close to a higher one, or beside a roof projection."
        ),
        keywords=(
            "GB 51022",
            "portal frame snow load",
            "snow drift lower roof",
            "light steel building snow",
            "roof step snow drift",
            "valley snow multispan roof",
            "门式刚架雪荷载",
            "高低跨堆雪",
            "雪堆积",
            "积雪堆积高度",
            "雪漂移",
            "女儿墙堆雪",
            "屋面突出物堆雪",
        ),
        inputs=(
            Param(
                "roof_shape",
                "single_slope, single_span_gable or multi_span_gable (two or more gables side by side).",
                kind="choice",
                choices=("single_slope", "single_span_gable", "multi_span_gable"),
            ),
            Param("roof_angle", "Slope of the roof.", unit="deg", symbol="θ", hard_min=0.0, hard_max=90.0),
            Param(
                "basic_snow_pressure",
                "Basic snow pressure of GB 50009 with a return period of 100 years.",
                unit="kN/m^2",
                symbol="S_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drift",
                "none. higher_roof: this roof lies beside or close to a higher roof. projection: a parapet, monitor or "
                "plant room stands on this roof.",
                kind="choice",
                choices=("none", "higher_roof", "projection"),
                required=False,
                default="none",
                default_reason="Without a step in the roof there is no drift.",
            ),
            Param(
                "region",
                "Region for the mean snow density of 4.3.4. south: south of the Huai river and the Qinling mountains. "
                "Qinghai, Jiangxi and Zhejiang have values of their own.",
                kind="choice",
                choices=tuple(DENSITY),
                required=False,
            ),
            Param(
                "snow_density",
                "Mean snow density, instead of the value for the region.",
                unit="kg/m^3",
                symbol="ρ_in",
                hard_min=50.0,
                hard_max=600.0,
                required=False,
            ),
            _length("step_height", "Height of the step to the higher roof, or of the projection.", "h_r"),
            _length(
                "upper_length", "Length of the higher roof across the step, or of the roof before a projection.", "w_b1"
            ),
            _length("lower_length", "Length of the lower roof across the step, or behind a projection.", "w_b2"),
            Param(
                "gap",
                "Clear distance between the two buildings. Leave out for a step in one building.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "upper_roof_angle",
                "Slope of the higher roof towards the step, for snow that slides down.",
                unit="deg",
                symbol="θ_u",
                hard_min=0.0,
                hard_max=90.0,
                required=False,
            ),
            Param(
                "snow_guards",
                "yes: snow guards keep the snow on the higher roof.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="The unfavourable case.",
            ),
            _length("projection_length", "Horizontal length of the projection. Up to 4.5 m there is no drift.", "l_p"),
        ),
        outputs=(
            Output("uniform_load", "Uniform snow load, for frames.", "kN/m^2", "S_k"),
            Output("uneven_low_load", "Smaller load of the uneven case.", "kN/m^2", "S_k1"),
            Output("uneven_high_load", "Larger load of the uneven case.", "kN/m^2", "S_k2"),
            Output("valley_peak_load", "Peak in the valley, second uneven case.", "kN/m^2", "S_k3"),
            Output("panel_load", "Largest local load, for panels and purlins.", "kN/m^2", "S_p"),
            Output("drift_height", "Height of the drift above the uniform snow, at the edge of the roof.", "m", "h_e"),
            Output("drift_length", "Length of the drift on this roof.", "m", "w_e"),
            Output("drift_peak", "Peak load of the drift alone.", "kN/m^2", "S_max"),
            Output("peak_load", "Drift peak with the uniform snow below it.", "kN/m^2", "S_tot"),
            Output("drift_line_load", "Weight of the drift per metre along the step.", "kN/m", "Q_d"),
            Output("uniform_coefficient", "Coefficient of the uniform case.", "1", "μ_r", True),
            Output("uneven_low", "Smaller coefficient of the uneven case.", "1", "μ_r1", True),
            Output("uneven_high", "Larger coefficient of the uneven case.", "1", "μ_r2", True),
            Output("valley_peak", "Coefficient at the valley.", "1", "μ_r3", True),
            Output("snow_density_used", "Mean snow density.", "kg/m^3", "ρ", True),
            Output("base_height", "Depth of the uniform snow.", "m", "h_b", True),
            Output("free_drift_height", "Drift height before the limits of the step.", "m", "h_d", True),
        ),
        formulas=(
            "S_k = μ_r·S_0",
            "h_b = 100·S_0/ρ",
            "h_d = max(0.416·w_b1^(1/3), 0.208·w_b2^(1/3))·(S_0 + 0.479)^(1/4) - 0.457",
            "h_e = min(h_d, h_r - h_b)·(6 - s)/6, with 1.4·h_d for sliding snow",
            "w_d = 4·h_d for h_d ≤ h_r - h_b, else 4·h_d²/(h_r - h_b) ≤ 8·(h_r - h_b); w_e = w_d - s",
            "S_max = h_e·ρ/100, S_tot = S_0 + S_max, Q_d = S_max·w_e/2",
        ),
        assumptions=(
            "Single span gable: 0.75·μ_r and 1.25·μ_r on the two slopes. Multispan: uniform 1.0; uneven case 1 has 1.4 "
            "between the ridges and μ_r outside; case 2 rises from μ_r at the ridges to 2.0 in the valley. Up to a "
            "slope of 1/20 the values 1.4 and 2.0 become 1.0.",
            "The drift is a triangle on top of the uniform snow. 100 kg/m² count as 1 kN/m², as in the formula for h_b.",
            "For sliding snow the height grows by 40 percent and the length stays. With a gap, the increased height is "
            "reduced by (6 - s)/6. The code does not say how both rules combine.",
            "Roof lengths below 7.5 m count as 7.5 m. For a projection both wind directions are covered, so the longer "
            "roof side is used and the drift lies on both sides.",
        ),
        limitations=(
            "Light portal frame buildings. For other buildings use GB 50009 (mechanical/L-5203).",
            "Rafters also need the uniform snow on half of the span (4.3.5); columns only the uniform snow on the full "
            "span.",
        ),
        sources=(
            Source(
                title="GB 51022-2015, Technical code for steel structure of light-weight building with gabled frames",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://www.yuanlin8.com/guifan/jiegou/45346c56.html",
                license_status="method_cited",
                section="4.3.1 to 4.3.5, Table 4.3.2, Figures 4.3.3-1 to 4.3.3-4",
                note="Snow on roofs, drift height and length, snow densities. Text read from yuanlin8.com, formulas "
                "and figures from the page images of a second public copy (zhulouren.com). Text not reproduced.",
            ),
        ),
        related=("mechanical/L-5203", "mechanical/L-5204", "mechanical/G-7208"),
        formula=_formula,
    )
)
