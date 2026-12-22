"""mechanical/L-5204 — snow distributions to consider for each roof member, GB 50009-2012 7.2.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_wind_sources import gb50009

CALC_ID = "mechanical/L-5204"

MEMBERS = ("slab_or_purlin", "truss_or_arch", "frame_or_column")


def _formula(v, ctx):
    s0, uniform, uneven = v["basic_snow_pressure"], v["uniform_coefficient"], v["uneven_coefficient"]
    member = v["member"]
    if member != "frame_or_column" and uneven is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {member} needs uneven_coefficient.",
            hint="Give the largest coefficient of the uneven distribution of Table 7.2.1; use the uniform one if the roof has none.",
        )
    full = uniform * s0
    if member == "slab_or_purlin":
        out = {"governing_load": max(uneven * s0, full), "uneven_load": uneven * s0}
    elif member == "frame_or_column":
        out = {"governing_load": full, "full_span_load": full}
    else:
        out = {
            "governing_load": max(uneven * s0, full),
            "uneven_load": uneven * s0,
            "full_span_load": full,
            "half_span_load": full,
        }
        ctx.warn("three_cases", "Check all three cases: half-span snow can govern the web members near midspan.")
    span, spacing = v["span"], v["spacing"]
    if span is not None and spacing is not None and member != "slab_or_purlin":
        q = full * spacing
        out["full_span_reaction"] = q * span / 2.0
        if member == "truss_or_arch":
            out["half_span_reaction"] = 3.0 * q * span / 8.0
            out["midspan_shear"] = q * span / 8.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow load cases for roof members (GB 50009 7.2.2)",
        version="1.0.0",
        summary="Which snow distributions to check for a roof slab or purlin (uneven), a truss or arch (full uniform, uneven, half-span) and a frame or column (full uniform), with the load of each case, to GB 50009-2012 7.2.2.",
        keywords=(
            "GB 50009",
            "snow load cases",
            "uneven snow",
            "half-span snow",
            "purlin snow load",
            "truss snow load",
            "积雪不均匀分布",
            "半跨积雪",
            "屋架雪荷载工况",
            "檩条雪荷载",
            "雪荷载工况",
        ),
        inputs=(
            Param("member", "Roof member to design.", kind="choice", choices=MEMBERS),
            Param(
                "basic_snow_pressure",
                "Basic snow pressure.",
                unit="kN/m^2",
                symbol="s_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "uniform_coefficient",
                "Roof snow coefficient of the uniform distribution (Table 7.2.1).",
                symbol="μ_r",
                hard_min=0.0,
            ),
            Param(
                "uneven_coefficient",
                "Largest coefficient of the uneven distribution (Table 7.2.1).",
                symbol="μ_r,m",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "span",
                "Span of the simply supported truss or beam, for the reactions.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Spacing of the trusses or frames.",
                unit="m",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("governing_load", "Largest snow load of the cases to check.", "kN/m^2", "s_max"),
            Output("full_span_load", "Uniform snow over the full span.", "kN/m^2", "s_full"),
            Output("uneven_load", "Largest load of the uneven distribution.", "kN/m^2", "s_un"),
            Output("half_span_load", "Uniform snow over one half of the span, none on the other.", "kN/m^2", "s_half"),
            Output("full_span_reaction", "Support reaction, full uniform snow.", "kN", "R_full"),
            Output("half_span_reaction", "Reaction at the loaded side, half-span snow.", "kN", "R_half"),
            Output("midspan_shear", "Shear at midspan, half-span snow.", "kN", "V_mid"),
        ),
        formulas=(
            "slab, purlin: s = μ_r,m s_0",
            "truss, arch: s = μ_r s_0 (full span), μ_r,m s_0 (uneven), μ_r s_0 on half of the span",
            "frame, column: s = μ_r s_0 (full span)",
            "R_full = μ_r s_0 b L/2, R_half = 3 μ_r s_0 b L/8, V_mid = μ_r s_0 b L/8",
        ),
        assumptions=("The reactions are for a simply supported span with one load per unit area.",),
        limitations=(
            "GB 55001-2021 4.5.4 asks to consider uniform and uneven distributions; this clause is the simplified choice of cases.",
            "The uneven distribution is only given by its largest value; place it as Table 7.2.1 shows.",
        ),
        sources=(
            gb50009(
                "7.2.2 and its commentary",
                "Slabs and purlins: worst uneven distribution. Trusses and arches: full uniform, uneven and half-span uniform. Frames and columns: full uniform.",
            ),
        ),
        related=(
            "mechanical/L-5202",
            "mechanical/L-5203",
        ),
        formula=_formula,
    )
)
