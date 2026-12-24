"""mechanical/C-9304 — Settlement of ground with columns (JGJ 79)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj79, positive
from ._ground import LAYERS, by_layers, corner, step
from ._treated import SCOPE

CALC_ID = "mechanical/C-9304"
_MODULI = (4.0, 7.0, 15.0, 20.0, 35.0)
_FACTORS = (1.0, 0.7, 0.4, 0.25, 0.2)


def _experience(modulus):
    x = min(max(modulus, _MODULI[0]), _MODULI[-1])
    for i in range(len(_MODULI) - 1):
        if x <= _MODULI[i + 1]:
            break
    return _FACTORS[i] + (_FACTORS[i + 1] - _FACTORS[i]) * (x - _MODULI[i]) / (_MODULI[i + 1] - _MODULI[i])


def _improve(layers, depth, ratio):
    """Cuts the layers at the lower end of the columns and raises the modulus above it."""
    rows, top = [], 0.0
    for row in layers:
        treated = min(max(depth - top, 0.0), row["thickness"])
        rows += [
            {"thickness": treated, "modulus": ratio * row["modulus"]},
            {"thickness": row["thickness"] - treated, "modulus": row["modulus"]},
        ]
        top += row["thickness"]
    return [r for r in rows if r["thickness"] > 1e-9]


def _formula(v, ctx):
    p, b, length, deep = v["pressure"], v["width"], v["length"], v["treated_depth"]
    ratio = v["composite_capacity"] / v["natural_capacity"]
    if ratio < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: composite_capacity is below natural_capacity.",
            hint="Columns make the ground stronger. Check the two values.",
        )
    total = sum(r["thickness"] for r in v["layers"])
    if total <= deep * (1.0 + 1e-9):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the layers end at {total:.4g} m, but must reach below the columns (7.1.7).",
            hint="Add the soil below the columns.",
        )
    quarter = v["point"] == "centre"
    side_b, side_l, count = (b / 2.0, length / 2.0, 4.0) if quarter else (b, length, 1.0)
    height = step(min(b, length))

    def stress(z):
        return count * corner(side_b, side_l, z)

    s = by_layers(stress, _improve(v["layers"], deep, ratio), min(side_b, side_l), height)
    plain = by_layers(stress, v["layers"], min(side_b, side_l), height)
    psi = v["experience_factor"]
    if psi is None:
        psi = _experience(s["modulus"])
        if not 4.0 <= s["modulus"] <= 35.0:
            ctx.warn(
                "modulus_outside_table",
                f"The mean modulus of {s['modulus']:.3g} MPa lies outside Table 7.1.8 (4 to 35 MPa). The value at the end of the table is used.",
            )
    if v["bottom"] == "soil" and s["share"] > 2.5 * (1.0 + 1e-9):
        ctx.warn(
            "layers_too_shallow",
            f"The lowest {height:g} m still give {s['share']:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
        )
    return {
        "settlement": psi * p * s["settlement"],
        "calculated_settlement": p * s["settlement"],
        "used_factor": psi,
        "modulus_ratio": ratio,
        "mean_modulus": s["modulus"],
        "untreated_settlement": p * plain["settlement"],
        "lowest_share": s["share"],
        "calculation_depth": total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of ground with columns (JGJ 79)",
        version="1.0.0",
        summary="Settlement of a rectangular base on composite ground: the layers with columns get a higher modulus in the ratio of the bearing capacities, to JGJ 79-2012, 7.1.7 and 7.1.8.",
        keywords=(
            "复合地基上的房子",
            "building settle on columns",
            "composite ground settlement",
            "composite modulus",
            "ground improvement",
            "settlement by layers",
            "stone column",
            "soil cement column",
            "复合地基沉降",
            "复合模量法",
            "压缩模量",
            "沉降计算经验系数",
            "地基变形",
            "分层总和法",
            "CFG桩沉降",
            "JGJ 79",
        ),
        inputs=(
            positive(
                "pressure",
                "Pressure at the base from the quasi-permanent loads, less the weight of the soil dug out.",
                "kPa",
                "p_0",
            ),
            positive("width", "Side of the base.", "m", "b"),
            positive("length", "Other side of the base. For a strip take at least 10 times the width.", "m", "l"),
            LAYERS,
            positive("treated_depth", "Length of the columns below the base.", "m", "h_c"),
            positive(
                "composite_capacity",
                "Characteristic capacity of the composite ground, without the gain from the depth (C-9302).",
                "kPa",
                "f_spk",
            ),
            positive(
                "natural_capacity", "Characteristic capacity of the natural ground below the base.", "kPa", "f_ak"
            ),
            Param(
                "point",
                "Point below which the settlement is wanted.",
                kind="choice",
                choices=("centre", "corner"),
                default="centre",
                default_reason="the largest settlement",
            ),
            Param(
                "bottom",
                "What lies below the last layer. With rock the test of the lowest slice is not needed.",
                kind="choice",
                choices=("soil", "rock"),
                default="soil",
                default_reason="the ground goes on",
            ),
            positive(
                "experience_factor", "Factor from local settlement records. It replaces Table 7.1.8.", "1", "ψ_s", False
            ),
        ),
        outputs=(
            Output("settlement", "Final settlement.", "mm", "s"),
            Output("calculated_settlement", "Settlement before the factor ψ.", "mm", "s_1"),
            Output("used_factor", "Factor used.", "1", "ψ"),
            Output("modulus_ratio", "Factor on the modulus of the soil with columns.", "1", "ζ"),
            Output("mean_modulus", "Mean modulus over the depth.", "MPa", "E_m"),
            Output("untreated_settlement", "Settlement without columns and before the factor.", "mm", "s_0"),
            Output("lowest_share", "Share of the lowest slice in the settlement.", "percent", "r_n"),
            Output("calculation_depth", "Depth of all layers below the base.", "m", "z_n"),
        ),
        formulas=(
            "ζ = f_spk/f_ak",
            "soil with columns: E_spi = ζ·E_si",
            "s_1 = p_0·Σ(A_i/E_i), A_i = ∫ α dz over layer i",
            "E_m = Σ A_i/Σ(A_i/E_i)",
            "ψ from Table 7.1.8 by E_m: 1.0 at 4 MPa, 0.7 at 7, 0.4 at 15, 0.25 at 20, 0.2 at 35",
            "s = ψ·s_1",
        ),
        assumptions=(
            "The stress α below the base is that of an elastic ground without columns, as in GB 50007.",
            "The table is read in a straight line between its columns.",
        ),
        limitations=(
            SCOPE,
            "The layers must reach below the columns (7.1.7).",
            "The method takes the same ratio ζ for all layers with columns.",
            "The settlement of a weak soil below short columns can govern. Look at the layers one by one.",
        ),
        sources=(
            jgj79("7.1.7, 7.1.8", "Modulus of the soil with columns and the experience factor."),
            gb50007("5.3.5, 5.3.7", "Settlement by layers and the depth of the calculation."),
        ),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9305",
            "mechanical/C-3001",
            "mechanical/C-3301",
        ),
        formula=_formula,
    )
)
