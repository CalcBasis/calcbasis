"""mechanical/C-6602 — Lateral deformation factor of a pile (JGJ 94, m method)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50330, jgj94, positive
from ._lateral import deformation_factor, working_width

CALC_ID = "mechanical/C-6602"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."


def _formula(v, ctx):
    size, rigidity = v["pile_size"], v["rigidity"]
    depth = 2.0 * (size + 1.0)
    total = top = 0.0
    for r in v["layers"]:
        end = min(top + r["thickness"], depth)
        total += r["soil_growth"] * (end**2 - top**2)
        top = end
    if top < depth * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the layers must reach {depth:.4g} m below the ground.",
            hint="That is 2·(d + 1), the depth that decides (C.0.2).",
        )
    mean = total / depth**2
    used = mean * (0.4 if v["load_duration"] == "permanent" else 1.0)
    width = working_width(v["shape"], size)
    alpha = deformation_factor(used, width, rigidity)
    result = {
        "deformation_factor": alpha,
        "mean_growth": mean,
        "used_growth": used,
        "working_width": width,
        "main_depth": depth,
        "elastic_length": 1.0 / alpha,
    }
    if v.get("pile_length") is not None:
        result["reduced_depth"] = reduced = alpha * v["pile_length"]
        if reduced < 2.4 * (1.0 - 1e-9):
            ctx.warn(
                "stiff_pile",
                f"α·h = {reduced:.3g} is below 2.4, where Table 5.7.2 of the code ends. The pile turns almost as a stiff body.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lateral deformation factor of a pile (JGJ 94, m method)",
        version="1.0.0",
        summary="Mean value of m over the upper soil layers, working width and lateral deformation factor α of a pile, to JGJ 94-2008, 5.7.5 and Appendix C.",
        keywords=(
            "long or short pile under a sideways load",
            "is my pile long or short",
            "lateral deformation factor",
            "m method",
            "subgrade reaction",
            "horizontal resistance factor",
            "laterally loaded pile",
            "soil spring",
            "水平变形系数",
            "m 法",
            "m 值",
            "水平抗力系数的比例系数",
            "桩身计算宽度",
            "水平受荷桩",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive(
                "rigidity", "Bending stiffness of the pile. For reinforced concrete 0.85·E_c·I_0.", "kN*m**2", "EI"
            ),
            positive("pile_length", "Length of the pile in the soil.", "m", "h", False),
            Param(
                "load_duration",
                "Does the lateral load act for a short time, or is it permanent or frequent?",
                kind="choice",
                choices=("short", "permanent"),
                default="short",
                default_reason="wind and earthquakes act for a short time",
            ),
            Param(
                "layers",
                "Soil layers from the ground, or the underside of the cap, down to at least 2·(d + 1).",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "h_i"),
                    positive(
                        "soil_growth",
                        "Growth m of the soil reaction with depth, from a load test or Table 5.7.5.",
                        "MN/m**4",
                        "m_i",
                    ),
                ),
            ),
        ),
        outputs=(
            Output("deformation_factor", "Lateral deformation factor of the pile.", "1/m", "α"),
            Output("reduced_depth", "Length of the pile times α.", "1", "α·h"),
            Output("mean_growth", "Mean value of m over the main depth.", "MN/m**4", "m_0"),
            Output("used_growth", "Value of m that is used.", "MN/m**4", "m"),
            Output("working_width", "Width of the soil that works.", "m", "b_0"),
            Output("main_depth", "Depth whose soil decides.", "m", "h_m"),
            Output("elastic_length", "Length 1/α of the pile and the soil.", "m", "T"),
        ),
        formulas=(
            "α = (m·b_0/EI)^0.2, T = 1/α",
            "m_0 = Σ m_i·(z_i² − z_(i−1)²)/h_m², z_i = depth of the bottom of layer i",
            "h_m = 2·(d + 1), d in m",
            "short load: m = m_0; permanent load: m = 0.4·m_0",
            "round: b_0 = 0.9·(1.5·d + 0.5) up to 1 m, above 0.9·(d + 1)",
            "square: b_0 = 1.5·d + 0.5 up to 1 m, above d + 1",
        ),
        assumptions=(
            "The code writes the mean of m for two and three layers. The sum here gives the same values and takes any number of layers.",
            "The width b_0 is missing in the readable copy of JGJ 94. It comes from GB 50330-2013, 13.2.6, which uses the same method.",
        ),
        limitations=(
            SCOPE,
            "Table 5.7.5 gives m for bored piles from 2.5 to 6 in mud, 6 to 14 in soft clay and loose sand, 14 to 35 in firm soil, 35 to 100 in stiff soil and 100 to 300 MN/m⁴ in dense gravel.",
            "For precast and steel piles the table gives 2 to 4.5, 4.5 to 6, 6 to 10 and 10 to 22 MN/m⁴, for a head movement of 10 mm.",
            "m falls when the pile moves more than the table assumes, and when a bored pile has 0.65 % steel or more.",
            "In soil that can liquefy, m is lowered further.",
        ),
        sources=(
            jgj94("5.7.5, Table 5.7.5; C.0.2", "Factor m, its mean over the main depth, and the deformation factor."),
            jgj94("Table 5.7.3-1, note", "Formula of α."),
            gb50330("13.2.6", "Working width of a pile in the same method."),
        ),
        related=(
            "mechanical/C-6601",
            "mechanical/C-6607",
            "mechanical/C-6612",
        ),
        formula=_formula,
    )
)
