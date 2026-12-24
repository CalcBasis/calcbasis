"""mechanical/H-7002 — thermal resistance of a wall of mixed materials to GB 50176 annex C.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, fraction, gb50176, layer_table, scope_error, two_limits

CALC_ID = "mechanical/H-7002"


GB_MIXED = gb50176(
    "Annex C, clauses C.1.1 and C.1.2",
    "Read for the two limits, their mean and the ratio of 1.5 that decides between the two methods.",
)


def _formula(v, ctx):
    upper, lower, paths = two_limits(CALC_ID, v)
    films = v["film_1"] + v["film_2"]
    solid = [r - films for r in (paths if v["share_c"] > 0.0 else paths[:2])]
    ratio = max(max(a / b, b / a) for a, b in zip(solid[:-1], solid[1:], strict=True))
    given = v["mean_transmittance_given"]
    if ratio <= 1.5 * (1.0 + 1e-9):
        mean = (upper + lower) / 2.0 - films
        if given is not None:
            ctx.warn("not_used", "The parts differ by no more than 1.5 times: the given mean coefficient is not used.")
    elif given is None:
        raise scope_error(
            CALC_ID,
            f"the resistances of adjacent parts differ {ratio:.3g} times, more than 1.5.",
            "Give mean_transmittance_given, found with the linear bridges in mechanical/H-7003 (clause C.1.2).",
        )
    else:
        mean = 1.0 / given - films
        if mean <= 0.0:
            raise scope_error(CALC_ID, "the given K leaves no resistance for the wall.", "Check its value.")
    return {
        "resistance_ratio": ratio,
        "parallel_resistance": upper,
        "isothermal_resistance": lower,
        "mean_resistance": mean,
        "total_resistance": mean + films,
        "transmittance": 1.0 / (mean + films),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall of mixed materials: thermal resistance (GB 50176 annex C.1)",
        version="1.0.0",
        summary=(
            "Mean resistance of a wall or block whose layers hold two or three materials side by side, by the "
            "mean of the parallel and the isothermal limit, allowed while the paths differ by no more than 1.5 "
            "times."
        ),
        keywords=(
            "GB 50176 annex C.1",
            "hollow block thermal resistance",
            "non homogeneous wall resistance",
            "mixed layer wall",
            "composite envelope resistance",
            "非均质复合围护结构热阻",
            "空心砌块热阻",
            "平均热阻",
            "复合墙体热阻",
            "热阻比值1.5",
        ),
        inputs=(
            layer_table(
                "Layers from the inside to the outside. The conductivity is that of part a.",
                Param(
                    "conductivity_b",
                    "Conductivity of the layer in part b, 0 if as in part a.",
                    unit="W/(m*K)",
                    symbol="k_b",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="the layer runs through",
                ),
                Param(
                    "conductivity_c",
                    "Conductivity of the layer in part c, 0 if as in part a.",
                    unit="W/(m*K)",
                    symbol="k_c",
                    hard_min=0.0,
                    default=0.0,
                    default_reason="the layer runs through",
                ),
            ),
            fraction("share_b", "Share of the area taken by part b.", "f_b"),
            fraction(
                "share_c",
                "Share of the area taken by part c.",
                "f_c",
                required=False,
                default=0.0,
                default_reason="two parts",
            ),
            Param(
                "film_1",
                "Resistance of the inner surface R_i, table B.4.1-1.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                default=0.11,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
                hard_min=0.0,
            ),
            Param(
                "film_2",
                "Resistance of the outer surface R_e, table B.4.1-2.",
                unit="m**2*K/W",
                symbol="R_e",
                required=False,
                default=0.04,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
                hard_min=0.0,
            ),
            coefficient(
                "mean_transmittance_given",
                "Mean coefficient K_m from linear bridges, needed when the parts differ by more than 1.5 times.",
                "K_g",
                required=False,
            ),
        ),
        outputs=(
            Output("resistance_ratio", "Greatest ratio of the resistances of two adjacent parts.", "1", "x_R"),
            Output("parallel_resistance", "Total resistance R_ou with separate parts.", "m**2*K/W", "R_u"),
            Output("isothermal_resistance", "Total resistance R_ol with isothermal planes.", "m**2*K/W", "R_l"),
            Output("mean_resistance", "Mean resistance of the wall, surfaces not included.", "m**2*K/W", "R_m"),
            Output("total_resistance", "Total resistance with both surfaces.", "m**2*K/W", "R_0"),
            Output("transmittance", "Mean heat transfer coefficient.", "W/(m**2*K)", "K_m"),
        ),
        formulas=(
            "R_p = Σ d_i/k_ip for each part p = a, b, c; x_R = max(R_p/R_{p+1}, R_{p+1}/R_p)",
            "1/R_u = Σ f_p/(R_i + R_p + R_e) (C.1.1-2)",
            "R_l = R_i + Σ d_i/(Σ f_p·k_ip) + R_e (C.1.1-3, C.1.1-4)",
            "R_m = (R_u + R_l)/2 − (R_i + R_e) (C.1.1-1) for x_R ≤ 1.5",
            "R_m = 1/K_g − (R_i + R_e) (C.1.2) for x_R > 1.5",
            "R_0 = R_i + R_m + R_e, K_m = 1/R_0",
        ),
        assumptions=("Parts a, b and c lie next to each other in this order.",),
        limitations=(
            (
                "Above a ratio of 1.5 the code wants the mean coefficient from linear bridges, see mechanical/H-7003; "
                "without it no result is returned."
            ),
            "Cavities enter with an equivalent conductivity: thickness over the resistance of table B.3.",
        ),
        sources=(GB_MIXED,),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7003",
            "mechanical/H-1005",
        ),
        formula=_formula,
    )
)
