"""mechanical/C-3008 — Settlement of a box or raft foundation from the deformation modulus (JGJ 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, jgj6, positive

CALC_ID = "mechanical/C-3008"

SHAPE = (1.0, 2.0, 3.0, 4.0, 5.0)
DEPTHS = (11.6, 12.4, 12.5, 12.7, 13.2)
SHARES = (0.42, 0.49, 0.53, 0.60, 1.00)
SOILS = {"gravel": 0.30, "sand": 0.50, "silt": 0.60, "clay": 0.75, "soft_soil": 1.00}
STEPS = ((0.5, 1.00), (1.0, 0.95), (2.0, 0.90), (3.0, 0.80), (5.0, 0.75))


def _between(x, ys):
    for x1, x2, y1, y2 in zip(SHAPE, SHAPE[1:], ys, ys[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (max(x, x1) - x1) / (x2 - x1)
    return ys[-1]


def _formula(v, ctx):
    b, length, p = v["width"], v["length"], v["pressure"]
    if length < b:
        raise CalcError("invalid_value", f"{CALC_ID}: length is the longer side.", hint="Swap width and length.")
    ratio = length / b
    wanted = (_between(ratio, DEPTHS) + _between(ratio, SHARES) * b) * SOILS[v["soil"]]
    depth = before = total = 0.0
    for row in v["layers"]:
        if row["depth"] <= depth or row["factor"] < before:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: depth and factor must grow from layer to layer.",
                hint="depth is the depth of the bottom of the layer below the base, and factor is the value of the table at that depth.",
            )
        total += (row["factor"] - before) / row["modulus"]
        depth, before = row["depth"], row["factor"]
    m = 2.0 * depth / b
    correction = next((value for limit, value in STEPS if m <= limit * (1.0 + 1e-9)), 0.70)
    if depth < wanted * (1.0 - 1e-3):
        ctx.warn(
            "layers_too_shallow", f"The layers end at {depth:.4g} m, but the calculation should reach {wanted:.4g} m."
        )
    if b < 10.0:
        ctx.warn("small_raft", "The depth formula was fitted to large rafts. For a footing use C-3001.")
    return {
        "settlement": p * b * correction * total,
        "calculation_depth": wanted,
        "layer_depth": depth,
        "depth_ratio": m,
        "correction_factor": correction,
        "equivalent_modulus": before / total if total > 0.0 else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a box or raft foundation from the deformation modulus (JGJ 6)",
        version="1.0.0",
        summary="Settlement of a tall building on a raft from deformation moduli and the settlement factors of JGJ 6-2011, with the depth of the calculation for the kind of soil.",
        keywords=(
            "raft settlement",
            "box foundation",
            "deformation modulus",
            "tall building settlement",
            "settlement factor",
            "筏形基础沉降",
            "箱形基础沉降",
            "变形模量",
            "沉降系数",
            "高层建筑沉降",
            "JGJ 6",
        ),
        inputs=(
            positive(
                "pressure", "Mean pressure below the raft from the quasi-permanent loads, long-term.", "kPa", "p_k"
            ),
            positive("width", "Shorter side of the raft.", "m", "b"),
            positive("length", "Longer side of the raft.", "m", "L"),
            Param(
                "soil",
                "Main soil below the raft, for the depth of the calculation.",
                kind="choice",
                choices=("gravel", "sand", "silt", "clay", "soft_soil"),
            ),
            Param(
                "layers",
                "Soil layers below the base, from the top down.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param(
                        "depth",
                        "Depth of the bottom of the layer below the base.",
                        unit="m",
                        symbol="z_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "factor",
                        "Settlement factor at this depth from Appendix C of JGJ 6, for L/b and 2z/b.",
                        unit="1",
                        symbol="δ_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "modulus",
                        "Deformation modulus of the layer, from load tests or local correlations.",
                        unit="MPa",
                        symbol="E_0i",
                        hard_min=0.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("settlement", "Settlement of the raft.", "mm", "s"),
            Output("calculation_depth", "Depth that the calculation should reach.", "m", "z_n"),
            Output("layer_depth", "Depth of the given layers.", "m", "z_l"),
            Output("depth_ratio", "Twice the depth of the layers over the width.", "1", "m"),
            Output("correction_factor", "Correction factor for this depth.", "1", "η"),
            Output("equivalent_modulus", "One modulus that gives the same settlement.", "MPa", "E_m"),
        ),
        formulas=(
            "z_n = (z_m + ξ·b)·β",
            "m = 2·z_l/b",
            "s = p_k·b·η·Σ (δ_i − δ_(i−1))/E_0i, δ_0 = 0",
            "η = 1.00, 0.95, 0.90, 0.80, 0.75, 0.70 for m ≤ 0.5, 1, 2, 3, 5 and above",
            "E_m = δ_n/Σ((δ_i − δ_(i−1))/E_0i)",
        ),
        assumptions=(
            "Between the columns of the depth table the two values are linear in L/b.",
            "β is 0.30 for gravel, 0.50 sand, 0.60 silt, 0.75 clay and 1.00 soft soil.",
        ),
        limitations=(
            SCOPE,
            "The large table of the factors δ (Appendix C of JGJ 6) is not copied here. Read δ from it and enter it for each layer.",
            "For a round or odd plan use the rectangle of the same area and a similar length ratio.",
            "Recompression after a deep pit is part of the full pressure here, so do not add C-3005 to this result.",
        ),
        sources=(
            jgj6(
                "5.4.3 and 5.4.4, Tables 5.4.3 and 5.4.4, Appendix C",
                "Settlement with the deformation modulus, correction factor and depth.",
            ),
        ),
        related=(
            "mechanical/C-3007",
            "mechanical/C-3001",
            "mechanical/C-3005",
        ),
        formula=_formula,
    )
)
