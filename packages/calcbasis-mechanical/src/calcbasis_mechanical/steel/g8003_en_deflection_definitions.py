"""mechanical/G-8003 — vertical deflections and horizontal displacements as defined in EN 1990 A1.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8003"
_NONNEG = {"hard_min": 0.0}
_RATIO = {"hard_min": 1.0}

EN_1990 = Source(
    title="EN 1990:2002+A1:2005 Eurocode — Basis of structural design, Annex A1.4.3",
    publisher="CEN",
    license_status="method_cited",
    section="A1.4.2, A1.4.3, Figures A1.1 and A1.2",
    note="w_c precamber; w_1 initial and w_2 long-term part of the deflection under permanent loads; w_3 "
    "additional deflection from the variable actions; w_tot = w_1 + w_2 + w_3; w_max = w_tot − w_c. u is the "
    "overall horizontal displacement over the building height H, u_i that over a storey height H_i. The limits "
    "are to be agreed with the client or set by the National Annex (A1.4.2(2), EN 1993-1-1 7.2.1 and 7.2.2); "
    "EN 1990 and EN 1993-1-1 give no values.",
)
FINISHES = Source(
    title="Deflection after the finishes are fixed",
    license_status="own_derivation",
    note="A1.4.3(3) asks for the part of the deflection that occurs after the finish or partition is in place. "
    "Taken here as w_2 + w_3, which assumes the finish is fixed once the initial deflection w_1 has occurred.",
)


def _check(ctx, name, value, length_mm, ratio, label):
    if ratio is None or value is None:
        return None
    limit = length_mm / ratio
    used = abs(value) / limit
    if used > 1.0:
        ctx.warn(
            f"{name}_exceeded", f"{label} {abs(value):.1f} mm exceeds the agreed limit 1/{ratio:g} = {limit:.1f} mm."
        )
    return used


def _formula(v, ctx):
    span = v["span"] * 1000.0
    w1, w2, w3, wc = v["initial_deflection"], v["long_term_deflection"], v["variable_deflection"], v["precamber"]
    wtot = w1 + w2 + w3
    wmax = wtot - wc
    after = w2 + w3
    if wmax < 0:
        ctx.warn("net_upward", "The precamber exceeds the total deflection: the member stays above the chord line.")
    out = {
        "total_deflection": wtot,
        "remaining_deflection": wmax,
        "deflection_after_finishes": after,
        "span_over_wmax": span / wmax if wmax > 0 else None,
        "span_over_w3": span / w3 if w3 > 0 else None,
        "wmax_utilisation": _check(ctx, "wmax", wmax, span, v.get("limit_wmax"), "w_max"),
        "w3_utilisation": _check(ctx, "w3", w3, span, v.get("limit_w3"), "w_3"),
        "finishes_utilisation": _check(ctx, "finishes", after, span, v.get("limit_finishes"), "w_2 + w_3"),
    }
    for disp, height, ratio, key, label in (
        ("overall_displacement", "building_height", "limit_overall", "overall", "u"),
        ("storey_displacement", "storey_height", "limit_storey", "storey", "u_i"),
    ):
        u, h = v.get(disp), v.get(height)
        if (u is None) != (h is None):
            raise CalcError(
                "missing_input",
                f"Give both {disp} and {height}.",
                hint="A horizontal displacement is checked against the height it occurs over.",
            )
        if u is not None:
            out[f"{key}_drift_ratio"] = u / (h * 1000.0)
            out[f"{key}_utilisation"] = _check(ctx, key, u, h * 1000.0, v.get(ratio), label)
    if all(v.get(k) is None for k in ("limit_wmax", "limit_w3", "limit_finishes", "limit_overall", "limit_storey")):
        ctx.warn(
            "no_limits",
            "No limits given. EN 1990 and EN 1993-1-1 leave them to the project or the National Annex.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Eurocode deflection and sway definitions (EN 1990 A1.4.3)",
        version="1.0.0",
        summary=(
            "Combines the parts of a beam deflection as defined in EN 1990 Annex A1.4.3 (precamber w_c, "
            "permanent w_1 and w_2, variable w_3) into w_tot and w_max, and the horizontal displacements u and "
            "u_i into drift ratios, then checks them against the span or height ratios agreed for the project "
            "or set by the National Annex. The Eurocodes themselves give no limit values."
        ),
        keywords=(
            "EN 1990 deflection",
            "w_max w_3",
            "precamber",
            "deflection limit Eurocode",
            "horizontal displacement",
            "storey drift",
            "欧标挠度",
            "预起拱",
            "w_max",
        ),
        inputs=(
            Param(
                "span",
                "Span (or twice the cantilever length if limits are set that way).",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_deflection",
                "Initial deflection under the permanent loads.",
                unit="mm",
                symbol="w_1",
                **_NONNEG,
            ),
            Param(
                "long_term_deflection",
                "Long-term part of the deflection under permanent loads (creep).",
                unit="mm",
                symbol="w_2",
                required=False,
                default=0.0,
                default_reason="Zero for a bare steel member; give it for composite or creeping members.",
                **_NONNEG,
            ),
            Param(
                "variable_deflection",
                "Additional deflection from the variable actions.",
                unit="mm",
                symbol="w_3",
                **_NONNEG,
            ),
            Param(
                "precamber",
                "Precamber of the unloaded member.",
                unit="mm",
                symbol="w_c",
                required=False,
                default=0.0,
                default_reason="No precamber.",
                **_NONNEG,
            ),
            Param(
                "limit_wmax",
                "Agreed limit for w_max as a span ratio (250 means L/250).",
                unit="1",
                symbol="L/w_max,lim",
                required=False,
                **_RATIO,
            ),
            Param(
                "limit_w3",
                "Agreed limit for w_3 as a span ratio.",
                unit="1",
                symbol="L/w_3,lim",
                required=False,
                **_RATIO,
            ),
            Param(
                "limit_finishes",
                "Agreed limit for w_2 + w_3 as a span ratio, for brittle finishes.",
                unit="1",
                symbol="L/w_fin,lim",
                required=False,
                **_RATIO,
            ),
            Param(
                "overall_displacement",
                "Overall horizontal displacement at the top.",
                unit="mm",
                symbol="u",
                required=False,
                **_NONNEG,
            ),
            Param(
                "building_height",
                "Building height H.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_overall",
                "Agreed limit for u as a height ratio (500 means H/500).",
                unit="1",
                symbol="H/u_lim",
                required=False,
                **_RATIO,
            ),
            Param(
                "storey_displacement",
                "Horizontal displacement over one storey.",
                unit="mm",
                symbol="u_i",
                required=False,
                **_NONNEG,
            ),
            Param(
                "storey_height",
                "Storey height H_i.",
                unit="m",
                symbol="H_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_storey",
                "Agreed limit for u_i as a height ratio.",
                unit="1",
                symbol="H_i/u_i,lim",
                required=False,
                **_RATIO,
            ),
        ),  # fmt: skip
        outputs=(
            Output("total_deflection", "w_1 + w_2 + w_3.", "mm", "w_tot"),
            Output("remaining_deflection", "w_tot − w_c.", "mm", "w_max"),
            Output("deflection_after_finishes", "w_2 + w_3.", "mm", "w_fin"),
            Output("span_over_wmax", "L/w_max.", "1", "L/w_max"),
            Output("span_over_w3", "L/w_3.", "1", "L/w_3"),
            Output("wmax_utilisation", "w_max over its limit.", "1", "η_max"),
            Output("w3_utilisation", "w_3 over its limit.", "1", "η_3"),
            Output("finishes_utilisation", "w_2 + w_3 over its limit.", "1", "η_fin"),
            Output("overall_drift_ratio", "u/H.", "1", "u/H"),
            Output("overall_utilisation", "u over its limit.", "1", "η_u"),
            Output("storey_drift_ratio", "u_i/H_i.", "1", "u_i/H_i"),
            Output("storey_utilisation", "u_i over its limit.", "1", "η_ui"),
        ),  # fmt: skip
        formulas=(
            "w_tot = w_1 + w_2 + w_3",
            "w_max = w_tot − w_c",
            "w_fin = w_2 + w_3",
            "w ≤ L/n,   u ≤ H/n,   u_i ≤ H_i/n",
        ),
        assumptions=(
            "The deflections come from the combinations the project chooses: characteristic for irreversible "
            "effects, frequent for reversible ones, quasi-permanent for appearance (A1.4.3(3) to (6)).",
        ),
        limitations=("Does not compute deflections; use G-8006 or an analysis. No limit values are built in.",),
        sources=(EN_1990, FINISHES),
        related=("mechanical/G-8001", "mechanical/G-8002", "mechanical/G-8006"),
        formula=_formula,
    )
)
