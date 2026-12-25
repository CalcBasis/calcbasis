"""mechanical/C-5007 — Stiff or flexible foundation: may the pressure run straight? (IS 2950, GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import ufc_mechanics
from ._gb import gb50007, positive
from ._raft import is2950

CALC_ID = "mechanical/C-5007"
SCOPE = "Rules of IS 2950 (Part 1):1981, which UFC 3-220-20 repeats, and of GB 50007-2011."


def _formula(v, ctx):
    kind, size, es = v["body"], v["size"], v["soil_modulus"]
    e, t = v["concrete_modulus"], v["thickness"] / 1000.0
    if (kind == "building") != (v["building_stiffness"] is not None and v["other_side"] is not None):
        raise CalcError(
            "missing_input" if kind == "building" else "invalid_value",
            f"{CALC_ID}: building_stiffness and other_side belong to body building.",
            hint="A raft or a beam alone needs only its thickness.",
        )
    if kind == "building":
        stiffness = v["building_stiffness"] / 1000.0 / (es * size**3 * v["other_side"])
    else:
        stiffness = e / (12.0 * es) * (t / size) ** 3
    result = {"relative_stiffness": stiffness}
    stiff = stiffness > 0.5 * (1.0 + 1e-9)
    if (v["subgrade_modulus"] is None) != (v["column_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give subgrade_modulus and column_spacing together.",
            hint="Leave both out to get only the relative stiffness.",
        )
    if v["column_spacing"] is not None:
        span = v["column_spacing"]
        lam = (3.0 * v["subgrade_modulus"] / (e * t**3)) ** 0.25
        result.update(
            characteristic=lam,
            limit_spacing=1.75 / lam,
            spacing_use=100.0 * span * lam / 1.75,
            span_ratio=t / span,
            needed_thickness=1000.0 * span / 6.0,
        )
        close = span * lam < 1.75 * (1.0 - 1e-9)
        stiff = stiff or close
        if v["load_change"] is not None and v["load_change"] > 20.0 * (1.0 + 1e-9):
            ctx.warn(
                "uneven_columns",
                "Neighbouring loads or spans differ by more than 20 %, so the rules for the column spacing do not hold.",
            )
            stiff = stiffness > 0.5 * (1.0 + 1e-9)
        if t < span / 6.0 * (1.0 - 1e-9):
            ctx.warn(
                "below_gb50007",
                f"GB 50007 asks for a thickness of at least 1/6 of the span, {1000.0 * span / 6.0:.4g} mm, for a straight line of pressure (8.4.14).",
            )
    if not stiff:
        ctx.warn(
            "flexible_foundation",
            "The foundation counts as flexible. Calculate it on elastic ground, for example with mechanical/C-5004.",
        )
    result["rigid"] = 1.0 if stiff else 0.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stiff or flexible foundation: may the pressure run straight? (IS 2950, GB 50007)",
        version="1.0.0",
        summary="Relative stiffness of a raft, a beam or a whole building on the ground, and the largest column spacing for which the soil pressure may be taken as a straight line, to IS 2950 (Part 1):1981, UFC 3-220-20 and GB 50007-2011, 8.4.14.",
        keywords=(
            "relative stiffness",
            "rigid foundation",
            "flexible foundation",
            "column spacing",
            "raft foundation",
            "mat foundation",
            "linear soil pressure",
            "基础刚度",
            "刚性基础判别",
            "柔性基础",
            "反力直线分布",
            "厚跨比",
            "筏形基础",
            "IS 2950",
            "GB 50007",
        ),
        inputs=(
            Param(
                "body",
                "raft_or_beam: a rectangular raft or a beam. round_raft: a round raft. building: raft and building together.",
                kind="choice",
                choices=("raft_or_beam", "round_raft", "building"),
                default="raft_or_beam",
                default_reason="the plainest case; it leaves out the help of the building",
            ),
            positive(
                "size", "Length of the raft in the direction of bending, or the diameter of a round raft.", "m", "b"
            ),
            positive("thickness", "Thickness of the raft or height of the beam.", "mm", "d"),
            positive("concrete_modulus", "Elastic modulus of the raft.", "MPa", "E"),
            positive("soil_modulus", "Modulus of compressibility of the soil.", "MPa", "E_s"),
            positive(
                "subgrade_modulus", "Modulus of subgrade reaction, to check the column spacing.", "MPa/m", "k", False
            ),
            positive("column_spacing", "Spacing of the columns.", "m", "l", False),
            Param(
                "load_change",
                "Largest difference between neighbouring column loads or spans, in percent of the larger one.",
                unit="percent",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "building_stiffness",
                "Bending stiffness E·I of building and raft together, for body building.",
                "kN*m**2",
                "EI",
                False,
            ),
            positive(
                "other_side", "Length of the raft across the direction of bending, for body building.", "m", "a", False
            ),
        ),
        outputs=(
            Output("rigid", "1 when IS 2950 lets you take a straight line of pressure, 0 when not.", "1", "R"),
            Output("relative_stiffness", "Relative stiffness. Above 0.5 the foundation counts as rigid.", "1", "K"),
            Output("characteristic", "Characteristic λ of a strip of the raft.", "1/m", "λ"),
            Output("limit_spacing", "Largest column spacing for a straight line of pressure.", "m", "l_lim"),
            Output("spacing_use", "Column spacing over this limit.", "percent", "η"),
            Output("span_ratio", "Thickness over the column spacing. GB 50007 asks for at least 1/6.", "1", "d/l"),
            Output("needed_thickness", "Thickness that GB 50007 asks for.", "mm", "d_min"),
        ),
        formulas=(
            "raft or beam: K = E/(12·E_s)·(d/b)³",
            "round raft: K = E/(12·E_s)·(d/(2·R))³, b = 2·R",
            "building: K = EI/(E_s·b³·a)",
            "λ = (k·B/(4·E·I))^(1/4) = (3·k/(E·d³))^(1/4)",
            "l_lim = 1.75/λ, η = l/l_lim",
            "R = 1 if K > 0.5 or l < l_lim, otherwise 0",
            "GB 50007: d ≥ d_min = l/6",
        ),
        assumptions=(
            "For the spacing, a strip of the raft bends like a beam with a rectangular section.",
            "The soil is much the same everywhere below the raft.",
        ),
        limitations=(
            SCOPE,
            "One rule that is met is enough for IS 2950. GB 50007 also asks for a stiff building, even soil without weak layers, and loads and spans that differ by no more than 20 %.",
            "A foundation that counts as rigid may still settle unevenly on uneven soil.",
        ),
        sources=(
            is2950("5.1.1 and Appendix C", "Relative stiffness and critical column spacing."),
            ufc_mechanics("5-4.2.1", "The same two rules."),
            gb50007("8.4.14", "Thickness of 1/6 of the span for a straight line of pressure."),
        ),
        related=(
            "mechanical/C-5001",
            "mechanical/C-5004",
            "mechanical/C-4404",
            "mechanical/C-5101",
        ),
        formula=_formula,
    )
)
