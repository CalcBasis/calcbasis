"""mechanical/J-4514 — shear strength of masonry and mortar strength from drilled cores (JGJ/T 368)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import jgj368, on_line, scope_error

CALC_ID = "mechanical/J-4514"


_CURVES = {  # 5.2.1 and 5.2.2: a, b for the shear strength, c, d for the mortar
    "fired_solid": (0.693, 0.770, 14.73, 0.88),
    "fired_perforated": (0.662, 0.956, 16.60, 1.19),
    "concrete_solid": (0.784, 1.116, 16.46, 1.35),
    "concrete_perforated": (0.691, 0.705, 22.47, 1.23),
    "fly_ash": (0.575, 0.792, None, None),
}
_K = (  # Table 6.0.4
    (15.0, 1.790),
    (18.0, 1.773),
    (20.0, 1.764),
    (25.0, 1.748),
    (30.0, 1.736),
    (35.0, 1.728),
    (40.0, 1.721),
    (45.0, 1.716),
    (50.0, 1.712),
)


def _spread(values: list[float]) -> tuple[float, float]:
    mean = sum(values) / len(values)
    if len(values) < 2:
        return mean, 0.0
    return mean, math.sqrt(sum((x - mean) ** 2 for x in values) / (len(values) - 1))


def _formula(v, ctx):
    stresses = [row["force"] * 1000.0 / (2.0 * row["area"]) for row in v["cores"]]
    count, lot = len(stresses), v["sample"] == "lot"
    if lot and count < 15:
        raise scope_error(
            CALC_ID,
            "a lot needs at least 15 cores, where the table of k begins.",
            "Use sample = member, or drill more.",
        )
    a, b, c, d = _CURVES[v["brick"]]
    shears = [a * x**b for x in stresses]
    mean, deviation = _spread(shears)
    out = {"mean_shear": mean, "points": count, "shear_strength": min(shears)}
    if count > 1:
        out |= {"shear_deviation": deviation, "shear_scatter": deviation / mean}
        if deviation / mean > 0.25:
            ctx.warn(
                "shear_scatter_large",
                "The scatter of the shear strength is above 0.25. Look for the reason, add cores or split the lot (6.0.3).",
            )
    if lot:
        out["sample_factor"] = on_line(_K, count)
        out["shear_strength"] = max(mean - out["sample_factor"] * deviation, 0.0)
    if not 0.08 <= out["shear_strength"] <= 0.80:
        ctx.warn("shear_outside_range", "Outside 0.08 to 0.80 MPa. Report only that, without a number (6.0.7).")
    if c is None:
        return out
    mortars = [c * x**d for x in stresses]
    mean, deviation = _spread(mortars)
    out |= {"mean_mortar": mean, "mortar_strength": min(mortars)}
    if count > 1:
        out["mortar_scatter"] = deviation / mean
        if deviation / mean > 0.35:
            ctx.warn(
                "mortar_scatter_large",
                "The scatter of the mortar strength is above 0.35. Look for the reason, add cores or split the lot (6.0.3).",
            )
    if lot:
        first, lowest = (0.91, 1.18) if v["built"] == "new" else (1.0, 1.33)
        out["mortar_strength"] = min(first * mean, lowest * min(mortars))
    if not 1.0 <= out["mortar_strength"] <= 10.0:
        ctx.warn("mortar_outside_range", "Outside 1 to 10 MPa. Report only that, without a number (6.0.8).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of masonry and mortar strength from drilled cores (JGJ/T 368)",
        version="1.0.0",
        summary="Shear strength of brickwork and strength of its mortar from cores that are drilled out of the wall and sheared along two bed joints.",
        keywords=(
            "drilled core",
            "core test",
            "shear strength on site",
            "mortar strength on site",
            "钻芯法",
            "芯样抗剪",
            "砌体抗剪强度推定",
            "砂浆强度推定",
            "现场检测",
            "masonry",
            "砌体结构",
            "JGJ/T 368",
        ),
        inputs=(
            Param(
                "cores",
                "Cores of one member or one lot, one row each.",
                kind="table",
                fields=(
                    Param(
                        "force",
                        "Load at which the first joint sheared.",
                        unit="kN",
                        symbol="N_v",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "area",
                        "Area of the joint that sheared first.",
                        unit="mm**2",
                        symbol="A",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "brick",
                "Kind of brick.",
                kind="choice",
                choices=("fired_solid", "fired_perforated", "concrete_solid", "concrete_perforated", "fly_ash"),
            ),
            Param(
                "sample",
                "member: the cores come from one member. lot: they come from a lot of members, at least 15 cores.",
                kind="choice",
                choices=("member", "lot"),
                required=False,
                default="lot",
                default_reason="usual for a building",
            ),
            Param(
                "built",
                "new: accepted to GB 50203-2011 or not yet accepted. old: accepted to GB 50203-2002 or earlier.",
                kind="choice",
                choices=("new", "old"),
                required=False,
                default="old",
                default_reason="existing building",
            ),
        ),
        outputs=(
            Output("shear_strength", "Shear strength of the masonry, as a characteristic value.", "MPa", "f_ve"),
            Output("mortar_strength", "Strength of the mortar. Not given for fly ash bricks.", "MPa", "f_cue"),
            Output("mean_shear", "Mean shear strength.", "MPa", "m_fv"),
            Output("shear_deviation", "Standard deviation of the shear strength.", "MPa", "s_fv"),
            Output("shear_scatter", "Scatter of the shear strength.", "1", "δ_v"),
            Output("mean_mortar", "Mean strength of the mortar.", "MPa", "m_cu"),
            Output("mortar_scatter", "Scatter of the mortar strength.", "1", "δ_cu"),
            Output("sample_factor", "Factor k for the number of cores.", "1", "k"),
            Output("points", "Number of cores.", "1", "n"),
        ),
        formulas=(
            "τ = N_v/(2·A)",
            "f_v = a·τ^b, f_cu = c·τ^d by the kind of brick; fired solid: 0.693·τ^0.770 and 14.73·τ^0.88",
            "lot: f_ve = m_fv - k·s_fv; member: the lowest value",
            "lot, new: f_cue = min(0.91·m_cu, 1.18·lowest); old: min(m_cu, 1.33·lowest)",
        ),
        assumptions=(
            "The core shears along two bed joints at once, so each joint carries half of the load (4.4.3).",
            "The values are not rounded on the way, while the standard rounds shear to 0.01 MPa and mortar to 0.1 MPa.",
        ),
        limitations=(
            "Follows JGJ/T 368-2015. Look for a later edition before you report a result.",
            "The curves are for walls of 240 mm with medium sand, 28 days old or more. A core where the brick broke first does not count, and the mortar strength needs cores that broke inside the mortar (5.1.2).",
            "Look for outliers first with the test of Grubbs, as in mechanical/J-4512.",
        ),
        sources=(
            jgj368("4.4.3, 5.1.2, 5.2.1, 5.2.2", "Equation 4.4.3 and the curves 5.2.1-1 to 5.2.2-4."),
            jgj368("6.0.1 to 6.0.8", "Equations 6.0.4-1 to 6.0.6-3 and the factor k."),
        ),
        related=(
            "mechanical/J-4507",
            "mechanical/J-4508",
            "mechanical/J-4512",
        ),
        formula=_formula,
    )
)
