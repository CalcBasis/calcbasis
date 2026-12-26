"""mechanical/J-6708 — prefabricated wood I-joist (NDS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_COLUMN_C, NDS_FACTOR, NDS_SCOPE, esr1336, missing, nds2024, nds_stability, scope_error

CALC_ID = "mechanical/J-6708"


def _flange(v) -> float:
    """Stability factor of the compression flange as a column between its braces, 7.3.5.3."""
    if v["brace_spacing"] is None:
        return 1.0
    names = ("flange_width", "flange_strength", "flange_modulus")
    if any(v[name] is None for name in names):
        raise missing(CALC_ID, f"an unbraced flange needs {', '.join(names)}.", "Give them, or drop brace_spacing.")
    ratio = 1000.0 * v["brace_spacing"] / v["flange_width"]
    if ratio > 50.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "l_e/b_f may not pass 50.", "Brace the flange more closely.")
    buckling = 0.822 * v["flange_modulus"] / ratio**2
    return nds_stability(buckling / v["flange_strength"], NDS_COLUMN_C["sawn" if v["flange"] == "sawn" else "glulam"])


def _formula(v, ctx):
    span, load = v["span"], v["line_load"]
    if v["live_load"] > load * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "live_load is a part of line_load and cannot be larger.", "Give the whole load.")
    moment, shear = load * span**2 / 8.0, load * span / 2.0
    stability = _flange(v)
    allowed_moment = v["moment_resistance"] * v["factor"] * stability
    allowed_shear = v["shear_resistance"] * v["factor"]
    use = max(moment / allowed_moment, shear / allowed_shear)
    if v["reaction_resistance"] is not None:
        use = max(use, shear / v["reaction_resistance"])
    # metres of deflection for a load of 1 kN/m
    bending = 5.0 * span**4 / (384.0 * v["bending_stiffness"])
    sliding = span**2 / v["shear_coefficient"]
    unit = bending + sliding
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The joist is not strong enough.")
    return {
        "utilization": use,
        "moment": moment,
        "design_moment": allowed_moment,
        "shear": shear,
        "design_shear": allowed_shear,
        "beam_factor": stability,
        "deflection": 1000.0 * unit * load,
        "live_deflection": 1000.0 * unit * v["live_load"],
        "shear_share": sliding / unit,
        "span_ratio": span / (unit * load),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Prefabricated wood I-joist (NDS)",
        version="1.0.0",
        summary="Bending, shear, reaction and deflection with shear deformation of a simply supported prefabricated wood I-joist, from the design values of its maker, with the stability of an unbraced flange.",
        keywords=(
            "I-joist",
            "TJI",
            "BCI",
            "engineered joist",
            "shear deflection",
            "floor joist",
            "web",
            "flange bracing",
            "木工字搁栅",
            "工字梁",
            "工程木",
            "剪切变形",
            "楼盖搁栅",
            "受压翼缘",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "span",
                "Span between the centres of the bearings.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_load",
                "Whole even load on the joist.",
                unit="kN/m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "live_load",
                "Part of it that is live load.",
                unit="kN/m",
                symbol="w_L",
                required=False,
                default=0.0,
                default_reason="no separate live load",
                hard_min=0.0,
            ),
            Param(
                "moment_resistance",
                "Reference design moment from the maker.",
                unit="kN*m",
                symbol="M_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_resistance",
                "Reference design shear from the maker.",
                unit="kN",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reaction_resistance",
                "Design reaction for the bearing length and stiffeners, from the maker, with the factors that the maker allows.",
                unit="kN",
                symbol="R_r'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_stiffness",
                "Bending stiffness from the maker.",
                unit="kN*m**2",
                symbol="EI",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_coefficient",
                "Shear deflection coefficient K from the maker, for a deflection of w·L²/K.",
                unit="kN",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            NDS_FACTOR,
            Param(
                "brace_spacing",
                "Distance between the braces of the compression flange. Leave out for a flange that is held along its length.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_width",
                "Unbraced flange: its width.",
                unit="mm",
                symbol="b_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_strength",
                "Unbraced flange: compression design value without C_P.",
                unit="MPa",
                symbol="F_c*",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_modulus",
                "Unbraced flange: modulus for stability.",
                unit="MPa",
                symbol="E_min'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange",
                "Unbraced flange: sawn, or composite for structural composite lumber.",
                kind="choice",
                choices=("composite", "sawn"),
                required=False,
                default="composite",
                default_reason="laminated veneer lumber",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("moment", "Moment at midspan.", "kN*m", "M"),
            Output("design_moment", "Design moment with all factors.", "kN*m", "M_r'"),
            Output("shear", "Shear force and reaction at the bearing.", "kN", "V"),
            Output("design_shear", "Design shear with the factors.", "kN", "V_r'"),
            Output("beam_factor", "Stability factor of the joist.", "1", "C_L"),
            Output("deflection", "Deflection under the whole load.", "mm", "Δ"),
            Output("live_deflection", "Deflection under the live load.", "mm", "Δ_L"),
            Output("shear_share", "Part of the deflection that comes from shear.", "1", "s"),
            Output("span_ratio", "Span over the whole deflection.", "1", "L/Δ"),
        ),
        formulas=(
            "M = w·L²/8 ≤ M_r·k_a·C_L, V = w·L/2 ≤ V_r·k_a",
            "C_L = C_P of the flange as a column: F_cE = 0.822·E_min'/(l_e/b_f)²",
            "Δ = 5·w·L⁴/(384·EI) + w·L²/K",
        ),
        assumptions=(
            "The load acts on the top flange, and the joist is held against turning at its bearings.",
            "The repetitive member factor is 1.0, as the code sets it for I-joists.",
        ),
        limitations=(
            NDS_SCOPE,
            "The design values come from the maker. Some makers write the shear deflection in another form; turn it into K first.",
            "The shear force counts in full; the reduction near a support may not be used for I-joists.",
            "Web holes, stiffeners, loads from walls above and continuous spans are not covered. Flanges may not be notched.",
            "For the limits on deflection and its growth with time use J-9204.",
        ),
        sources=(
            nds2024(
                "7.3, 7.4.5, 7.4.7",
                "Adjustment, lateral stability, deflection and shear of prefabricated wood I-joists.",
            ),
            esr1336("4.11, Table 2", "Deflection with the shear stiffness coefficient K."),
        ),
        related=(
            "mechanical/J-6701",
            "mechanical/J-9204",
            "mechanical/J-6002",
            "mechanical/J-9202",
        ),
        formula=_formula,
    )
)
