"""mechanical/J-9002 — fire resistance of a timber member (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_E_K, GB_SCOPE, GB_WOOD, gb50005, gb_bent_column, gb_column_factor, missing

CALC_ID = "mechanical/J-9002"


_MEAN = {"visual": (2.36, 1.49, 2.36), "machine": (1.49, 1.20, 1.49), "glulam": (1.36, 1.36, 1.36)}  # Table 10.1.3


def _formula(v, ctx):
    names = ("bending_strength_k", "compressive_strength_k", "tensile_strength_k")
    loads = (v["moment"], v["compression"], v["tension"])
    if not any(loads):
        raise missing(CALC_ID, "there is no load.", "Give compression, tension or moment.")
    if v["compression"] > 0.0 and v["tension"] > 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: give compression or tension, not both.", "Take the net force.")
    needed = [name for name, load in zip(names, loads, strict=True) if load > 0.0]
    if v["compression"] > 0.0 and "bending_strength_k" not in needed:
        needed.append("bending_strength_k")  # the eccentricity bends the member
    if any(v[name] is None for name in needed):
        raise missing(CALC_ID, f"these loads need {' and '.join(needed)}.", "Take them from Annex E of GB 50005.")
    strong, squash, pull = (factor * (v[name] or 0.0) for factor, name in zip(_MEAN[v["grading"]], names, strict=True))
    width, depth = v["residual_width"], v["residual_depth"]
    area = width * depth
    resistance = area * depth / 6.0 * strong
    side = 1e6 * v["moment"] / resistance if resistance > 0.0 else 0.0
    phi, stability = 1.0, 0.0
    if v["compression"] > 0.0:
        force = 1000.0 * v["compression"]
        push = force / (area * squash)
        long_x, long_y = v["effective_length_depth"], v["effective_length_width"]
        if (long_x is not None or long_y is not None) and v["wood"] is None:
            raise missing(CALC_ID, "a column needs wood.", "The stability factor depends on the kind of timber.")
        if long_x is not None:
            phi = gb_column_factor(CALC_ID, v, 1000.0 * long_x * math.sqrt(12.0) / depth)
        offset = 0.05 * depth if v["eccentricity"] is None else v["eccentricity"]
        strength, stability = gb_bent_column(push, side, force * offset / resistance, phi)
        if long_y is not None:
            phi_y = gb_column_factor(CALC_ID, v, 1000.0 * long_y * math.sqrt(12.0) / width)
            bend = side + force * offset / resistance
            stability = max(stability, push / phi_y + (bend / v["lateral_factor"]) ** 2)
    else:
        strength = side / v["lateral_factor"]
        if v["tension"] > 0.0:
            strength += 1000.0 * v["tension"] / (area * pull)
    use = max(strength, stability)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member does not last as long as required.")
    return {
        "utilization": use,
        "strength_utilization": strength,
        "stability_utilization": stability,
        "mean_bending": strong,
        "mean_compression": squash,
        "mean_tension": pull,
        "stability_factor": phi,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fire resistance of a timber member (GB 50005)",
        version="1.0.0",
        summary="Tension, compression, bending and both together on the section that is left after a fire, with the mean strengths that the standard allows in fire.",
        keywords=(
            "fire resistance",
            "residual section",
            "mean strength",
            "抗火承载力",
            "防火设计",
            "耐火极限",
            "强度平均值",
            "GB 50005",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "grading",
                "visual: timber graded by eye. machine: graded by machine. glulam.",
                kind="choice",
                choices=("visual", "machine", "glulam"),
            ),
            Param(
                "residual_width",
                "Width that is left, from mechanical/J-9001.",
                unit="mm",
                symbol="b_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "residual_depth", "Depth that is left.", unit="mm", symbol="h_r", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "compression",
                "Compression, with characteristic loads.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="no compression",
                hard_min=0.0,
            ),
            Param(
                "tension",
                "Tension, with characteristic loads.",
                unit="kN",
                symbol="N_t",
                required=False,
                default=0.0,
                default_reason="no tension",
                hard_min=0.0,
            ),
            Param(
                "moment",
                "Moment, with characteristic loads.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param(
                "bending_strength_k",
                "Characteristic bending strength from Annex E, with the size factor of the section before the fire.",
                unit="MPa",
                symbol="f_mk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength along the grain.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength_k",
                "Characteristic tensile strength along the grain.",
                unit="MPa",
                symbol="f_tk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                GB_WOOD.name,
                GB_WOOD.description + " Needed for a column.",
                kind="choice",
                choices=GB_WOOD.choices,
                required=False,
            ),
            Param(
                "effective_length_depth",
                "Effective length in the plane of bending. Without it the member does not buckle.",
                unit="m",
                symbol="l_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_width",
                "Effective length out of the plane.",
                unit="m",
                symbol="l_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Initial eccentricity of the compression. Without it 0.05 times the depth that is left.",
                unit="mm",
                symbol="e_0",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "lateral_factor",
                "Factor for lateral stability in bending, for the section that is left.",
                symbol="φ_l",
                required=False,
                default=1.0,
                default_reason="held at the side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            GB_E_K,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("strength_utilization", "Utilization of the section.", "1", "U_s"),
            Output("stability_utilization", "Utilization for buckling, 0 without compression.", "1", "U_b"),
            Output("mean_bending", "Mean bending strength in fire.", "MPa", "f_m"),
            Output("mean_compression", "Mean compressive strength in fire.", "MPa", "f_c"),
            Output("mean_tension", "Mean tensile strength in fire.", "MPa", "f_t"),
            Output("stability_factor", "Stability factor in the plane of bending.", "1", "φ_x"),
        ),
        formulas=(
            "S_k ≤ R_f, mean strength f = k·f_k",
            "k = 2.36, 2.36, 1.49 (visual), 1.49, 1.49, 1.20 (machine), 1.36 (glulam)",
            "(k for bending, tension, compression)",
            "tension: N_t/(A_r·f_t) + M/(W_r·f_m) ≤ 1",
            "compression: N/(A_r·f_c) + (M + N·e_0)/(W_r·f_m) ≤ 1",
            "buckling: N/(φ_x·φ_m·A_r·f_c) ≤ 1",
        ),
        assumptions=(
            "Loads are characteristic values, without partial factors.",
            "The stability factor keeps the ratio of characteristic modulus to characteristic strength, because the standard gives no factor for the modulus.",
        ),
        limitations=(
            GB_SCOPE,
            "The size factor belongs to the section before the fire, not to the one that is left.",
            "Shear is not checked. Bracing that burns away no longer shortens the effective length.",
        ),
        sources=(gb50005("10.1.2, 10.1.3, 10.1.5, 5.3.2, 5.3.3", "Table 10.1.3 and the member checks of chapter 5."),),
        related=(
            "mechanical/J-9001",
            "mechanical/J-6202",
            "mechanical/J-6201",
            "mechanical/J-9012",
        ),
        formula=_formula,
    )
)
