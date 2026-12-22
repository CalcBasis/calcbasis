"""mechanical/L-5010 — snow drifts on lower roofs, at adjacent buildings, projections and parapets, ASCE 7-02 7.7, 7.8 and 7.12."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, check_flat_load, drift_height, snow_density, warn_edition

CALC_ID = "mechanical/L-5010"


def _heights(v, ctx):
    """Leeward and windward drift heights from Figure 7-9, with the 3/4 factor."""
    pg = v["ground_snow_load"]
    if v["location"] in ("projection", "parapet"):
        if v["upwind_length"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a projection or parapet needs upwind_length.",
                            hint="Give the length of roof upwind of the projection or parapet.")  # fmt: skip
        return 0.0, 0.75 * drift_height(v["upwind_length"], pg)
    if v["upper_length"] is None or v["lower_length"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a roof step needs upper_length and lower_length.",
                        hint="Give both roof lengths, measured perpendicular to the step.")  # fmt: skip
    return drift_height(v["upper_length"], pg), 0.75 * drift_height(v["lower_length"], pg)


def _formula(v, ctx):
    pg, balanced = v["ground_snow_load"], v["balanced_load"]
    check_flat_load(CALC_ID, balanced, pg)
    gamma = snow_density(pg)
    hb = balanced / gamma
    hc = v["step_height"] - hb
    out = {"snow_density": gamma, "balanced_depth": hb, "clear_height": max(hc, 0.0)}
    warn_edition(ctx)
    none = {**out, "drift_load": 0.0, "peak_load": balanced}
    if hc <= 0.0 or hc < 0.2 * hb or pg == 0.0:
        ctx.warn("no_drift", "h_c/h_b is below 0.2, or there is no snow: no drift load is required.")
        return none
    if v["location"] == "projection" and v["side_length"] is not None and v["side_length"] < 15.0 * FT:
        ctx.warn(
            "no_drift", "The side of the projection is shorter than 15 ft (4.6 m): no drift load is required on it."
        )
        return none
    factor = 1.0
    if v["location"] == "adjacent_structure":
        if v["separation"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: an adjacent structure needs separation.",
                            hint="Give the clear distance between the roof and the higher structure.")  # fmt: skip
        factor = 1.0 - v["separation"] / (20.0 * FT)
        if factor <= 0.0:
            ctx.warn("no_drift", "The higher structure is 20 ft (6.1 m) away or more: no drift load is required.")
            return none
    lee, wind = _heights(v, ctx)
    hd = max(lee, wind)
    if lee > 0.0:
        out["leeward_height"] = lee
    out["windward_height"] = wind
    if hd <= hc:
        width, height = 4.0 * hd, hd
    else:
        width, height = min(4.0 * hd**2 / hc, 8.0 * hc), hc
        ctx.warn("height_limited", "The drift fills the clear height; it was made wider instead (7.7.1).")
    load = factor * gamma * height
    out |= {"drift_height": height, "drift_width": width, "drift_load": load, "peak_load": balanced + load}
    out["drift_force"] = load * width / 2.0
    if v["location"] != "projection" and v["location"] != "parapet" and v["lower_length"] < width:
        far = load * (1.0 - v["lower_length"] / width)
        out["far_edge_load"] = far
        out["drift_force"] = (load + far) / 2.0 * v["lower_length"]
        ctx.warn(
            "truncated",
            "The drift is wider than the lower roof: it is cut off at the far edge, not reduced to zero there.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow drift on lower roofs, parapets and projections (ASCE 7-02)",
        version="1.0.0",
        summary="Height, width and load of snow drifts to ASCE 7-02: leeward and windward drifts at a roof step, next to a higher building within 20 ft, and at parapets and roof projections.",
        keywords=(
            "ASCE 7-02",
            "snow drift",
            "drift surcharge",
            "leeward drift",
            "windward drift",
            "parapet drift",
            "adjacent building snow",
            "snow density",
            "existing roof snow",
            "美标雪荷载",
            "堆雪",
            "高低屋面积雪",
            "女儿墙堆雪",
            "雪密度",
        ),
        inputs=(
            Param(
                "location",
                "roof_step (same building), adjacent_structure (higher building or terrain nearby), parapet, or projection.",
                kind="choice",
                choices=("roof_step", "adjacent_structure", "parapet", "projection"),
            ),
            Param(
                "ground_snow_load",
                "Ground snow load of the site.",
                unit="kN/m^2",
                symbol="p_g",
                hard_min=0.0,
                soft_max=15.0,
            ),
            Param(
                "balanced_load",
                "Balanced snow load on the lower roof, p_f or p_s (mechanical/L-5002).",
                unit="kN/m^2",
                symbol="p_b",
                hard_min=0.0,
            ),
            Param(
                "step_height",
                "Height from the lower roof to the top of the higher roof, parapet or projection.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_length",
                "Roof step or adjacent structure: length of the upper roof, perpendicular to the step.",
                unit="m",
                symbol="l_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_length",
                "Roof step or adjacent structure: length of the lower roof, perpendicular to the step.",
                unit="m",
                symbol="l_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "separation",
                "Adjacent structure: clear horizontal distance.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "upwind_length",
                "Parapet or projection: length of roof upwind of it.",
                unit="m",
                symbol="l_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_length",
                "Projection: length of the side considered.",
                unit="m",
                symbol="b_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("drift_load", "Largest drift load, at the step, on top of the balanced load.", "kN/m^2", "p_d"),
            Output("drift_width", "Width of the triangular drift.", "m", "w"),
            Output("drift_height", "Height of the drift.", "m", "h_d"),
            Output("peak_load", "Balanced plus drift load at the step.", "kN/m^2", "p_max"),
            Output("drift_force", "Drift load per length of the step.", "kN/m", "P_d"),
            Output("far_edge_load", "Drift load left at the far edge of a narrow lower roof.", "kN/m^2", "p_d,e"),
            Output("leeward_height", "Leeward drift height before the limit.", "m", "h_d,lee"),
            Output("windward_height", "Windward drift height (3/4) before the limit.", "m", "h_d,wind"),
            Output("clear_height", "Clear height above the balanced snow.", "m", "h_c"),
            Output("balanced_depth", "Depth of the balanced snow.", "m", "h_b"),
            Output("snow_density", "Snow density.", "kN/m^3", "γ"),
        ),
        formulas=(
            "γ = 0.13 p_g + 14 ≤ 30 (lb/ft³), h_b = p_b/γ, h_c = h − h_b; no drift for h_c/h_b < 0.2",
            "h_d(l) = 0.43 l^(1/3) (p_g + 10)^(1/4) − 1.5 (ft, lb/ft², l ≥ 25 ft)",
            "roof step: h_d = max(h_d(l_u), 0.75 h_d(l_l)); parapet and projection: h_d = 0.75 h_d(l_p)",
            "h_d ≤ h_c: w = 4 h_d; else w = 4 h_d²/h_c ≤ 8 h_c and the height is h_c",
            "p_d = γ h_d; adjacent structure: times (20 − s)/20 (s in ft)",
        ),
        assumptions=(
            "The drift is a triangle on top of the balanced load, highest at the step.",
            "The larger of the leeward and windward drift governs; they are not added.",
        ),
        limitations=(
            "Drift loads do not combine with rain on snow, sliding or unbalanced snow of the same calculation.",
            "A new higher roof next to an existing one makes the same drift: check the existing roof (7.12).",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "7.7.1, 7.7.2, 7.8, 7.12, Eq. 7-4, Figures 7-7 to 7-9; commentary example 3",
                "Drift height equation of Figure 7-9, drift geometry, snow density, separated structures, parapets and projections.",
            ),
        ),
        related=(
            "mechanical/L-5002",
            "mechanical/L-5013",
        ),
        formula=_formula,
    )
)
