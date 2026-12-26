"""mechanical/U-6303 — step that controls a gas-solid reaction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import missing, own, positive

CALC_ID = "mechanical/U-6303"


LAWS = (
    lambda x: x,
    lambda x: 1.0 - 3.0 * (1.0 - x) ** (2.0 / 3.0) + 2.0 * (1.0 - x),
    lambda x: 1.0 - (1.0 - x) ** (1.0 / 3.0),
)


def _formula(v, ctx):
    t, x = [r["time"] for r in v["test"]], [r["conversion"] for r in v["test"]]
    square = sum(a * a for a in t)
    times, errors = [], []
    for law in LAWS:
        g = [law(a) for a in x]
        slope = sum(a * b for a, b in zip(t, g, strict=True)) / square
        times.append(1.0 / slope)
        errors.append(math.sqrt(sum((b - slope * a) ** 2 for a, b in zip(t, g, strict=True)) / len(t)))
    order = sorted(range(3), key=errors.__getitem__)
    best = order[0]
    out = {"controlling_step": best + 1}
    for name, tau, error in zip(("film", "layer", "reaction"), times, errors, strict=True):
        out |= {f"time_{name}": tau, f"error_{name}": error}
    if errors[order[1]] < 1.5 * errors[best] + 1e-9:
        ctx.warn("not_clear", "Two steps fit almost equally well: the test does not tell which one controls.")
    others = [v[n] for n in ("size", "other_size", "other_time", "other_conversion")]
    if any(o is not None for o in others):
        if any(o is None for o in others):
            raise missing(
                CALC_ID,
                "the comparison of sizes needs four values.",
                "Give size, other_size, other_time and other_conversion.",
            )
        d1, d2, t2, x2 = others
        if d1 == d2:
            raise CalcError("invalid_value", f"{CALC_ID}: the two sizes are equal.", hint="Give two sizes.")
        out["size_exponent"] = math.log(t2 / (times[best] * LAWS[best](x2))) / math.log(d2 / d1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Which step controls a reaction of particles with a gas: evaluation of a test",
        version="1.0.0",
        summary=(
            "Fits measured conversions of spherical particles over time to the three limits of the shrinking core "
            "model, film, product layer and reaction, and tells which fits best, with the time to full "
            "conversion."
        ),
        keywords=(
            "controlling step",
            "shrinking core model fit",
            "gas film control",
            "ash layer diffusion",
            "chemical reaction control",
            "控制步骤",
            "缩核模型",
            "气膜控制",
            "灰层扩散控制",
            "化学反应控制",
            "完全转化时间",
        ),
        inputs=(
            Param(
                "test",
                "Conversion of particles of one size over time.",
                kind="table",
                min_rows=2,
                max_rows=60,
                fields=(
                    positive("time", "Time.", "min", "t_i"),
                    Param(
                        "conversion",
                        "Conversion of the solid.",
                        unit="1",
                        symbol="X_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                ),
            ),
            positive("size", "Diameter of these particles.", "mm", "d_1", required=False),
            positive("other_size", "Diameter of other particles.", "mm", "d_2", required=False),
            positive(
                "other_time", "Time in which the other particles reach other_conversion.", "min", "t_2", required=False
            ),
            Param(
                "other_conversion",
                "Conversion that the other particles reach in that time.",
                unit="1",
                symbol="X_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("controlling_step", "Best fit: 1 gas film, 2 product layer, 3 reaction at the core.", "1", "m_c"),
            Output("time_film", "Time to full conversion if the film controls.", "min", "τ_1"),
            Output("time_layer", "Time to full conversion if the product layer controls.", "min", "τ_2"),
            Output("time_reaction", "Time to full conversion if the reaction controls.", "min", "τ_3"),
            Output("error_film", "Root mean square error of the time share, film.", "1", "e_1"),
            Output("error_layer", "Root mean square error of the time share, product layer.", "1", "e_2"),
            Output("error_reaction", "Root mean square error of the time share, reaction.", "1", "e_3"),
            Output(
                "size_exponent",
                "Power of the size with which the time grows: near 1 reaction, near 2 product layer, 1.5 to 2 film.",
                "1",
                "n_d",
            ),
        ),
        formulas=(
            "g_1 = X, g_2 = 1 − 3·(1 − X)^(2/3) + 2·(1 − X), g_3 = 1 − (1 − X)^(1/3)",
            "t = τ_m·g_m: 1/τ_m = Σ(t_i·g_m,i)/Σt_i²",
            "e_m = √[Σ(g_m,i − t_i/τ_m)²/N]",
            "n_d = ln(t_2/t_1)/ln(d_2/d_1), both times for conversion X_2",
        ),
        assumptions=(
            "Spheres of one size that keep their size, a sharp core, constant gas composition and temperature.",
            "One step alone controls during the whole test.",
        ),
        limitations=(
            (
                "Close errors mean that the test cannot tell the steps apart: go to higher conversions or test "
                "another size."
            ),
            "The product layer is thin at first, so the reaction controls at the start of every test.",
            "A wide range of sizes looks like control by the product layer.",
            "Raising the temperature helps to tell them apart: only the reaction speeds up much.",
        ),
        sources=(
            own(
                "Limits of the shrinking core model",
                "Time laws of the three steps for a sphere, fitted by least squares through the origin; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-6301",
            "mechanical/U-6304",
            "mechanical/U-6306",
        ),
        formula=_formula,
    )
)
