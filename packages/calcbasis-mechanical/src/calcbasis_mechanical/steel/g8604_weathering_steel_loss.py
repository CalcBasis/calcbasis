"""mechanical/G-8604 — thickness loss of weathering steel over the design life."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8604"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
STEADY = 20.0  # years, end of the power law
ACCEPTED_RATE = 6.0  # µm per year

MORCILLO = Source(
    title="M. Morcillo, B. Chico, I. Díaz, H. Cano, D. de la Fuente, Atmospheric corrosion data of weathering steels. "
    "A review, Corrosion Science",
    publisher="Elsevier; author copy at CSIC",
    url="https://core.ac.uk/download/36132198.pdf",
    license_status="method_cited",
    section="5, 7.1.1 equation (2), 8",
    note="Read as extracted text on 2026-12-22. Gives the power law, the exponents of about 0.3 away from the sea and "
    "0.5 near it, and the steady rate of at most 6 µm a year for use without paint. Method cited; text not reproduced.",
)
LONG_TERM = Source(
    title="Review of models for atmospheric corrosion, Corrosion Reviews, 2022",
    publisher="De Gruyter",
    url="https://www.degruyterbrill.com/document/doi/10.1515/corrrev-2022-0016/html",
    license_status="method_cited",
    section="equation (54), the long-term model of ISO 9224",
    note="Read as extracted text on 2026-12-22 for the change to a straight line after 20 years. ISO 9224 was not read. "
    "The slope of the line is taken as the slope of the power law at 20 years.",
)


def loss_per_side(first: float, n: float, years: float) -> float:
    if years <= STEADY:
        return first * years**n
    return first * (STEADY**n + n * STEADY ** (n - 1.0) * (years - STEADY))


def _formula(v, ctx):
    first, n, life = v["first_year_loss"], v["time_exponent"], v["design_life"]
    side = loss_per_side(first, n, life)
    steady = first * n * STEADY ** (n - 1.0)
    average = first * STEADY ** (n - 1.0)
    total = side * (2.0 if v["exposed_sides"] == "two" else 1.0)
    out = {"loss_per_side": side, "total_loss": total, "steady_rate": steady, "average_rate_20": average}
    if steady > ACCEPTED_RATE:
        ctx.warn(
            "rate_too_high", "The steady rate is above 6 µm a year. The rust layer does not protect: paint the steel."
        )
    if n > 0.5:
        ctx.warn("high_exponent", "An exponent above 0.5 is outside the values reported for weathering steel.")
    if v["thickness"] is not None:
        left = v["thickness"] - total / 1e3
        if left <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the loss of {total / 1e3:.2f} mm is not less than the thickness.",
                hint="Check the first-year loss, or use thicker or painted steel.",
            )
        out["remaining_thickness"] = left
        out["loss_share"] = total / 1e3 / v["thickness"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Weathering steel: thickness loss over the design life",
        version="1.0.0",
        summary=(
            "Thickness that unpainted weathering steel loses in its design life, from the loss in the first year and the "
            "time exponent, with a steady rate after 20 years and a check of the 6 µm a year limit."
        ),
        keywords=(
            "weathering steel corrosion loss",
            "corten thickness allowance",
            "unpainted steel sacrificial thickness",
            "patina steady corrosion rate",
            "ISO 9224 long term corrosion",
            "power law atmospheric corrosion",
            "耐候钢 锈层 厚度损失",
            "耐候钢 腐蚀裕量",
        ),
        inputs=(
            Param(
                "first_year_loss",
                "Thickness loss per side in the first year at the site, from exposure tests or the corrosivity class.",
                unit="um",
                symbol="A",
                hard_max=200.0,
                **_POS,
            ),
            Param(
                "time_exponent",
                "Exponent of the power law. For weathering steel about 0.3 away from the sea and about 0.5 near it; carbon "
                "steel is given 0.523.",
                symbol="n",
                hard_max=1.0,
                **_POS,
            ),
            Param("design_life", "Design life.", unit="year", symbol="T", hard_min=1.0, hard_max=150.0),
            Param(
                "exposed_sides",
                "Whether one or both faces of the plate are open to the air.",
                kind="choice",
                choices=("one", "two"),
            ),
            Param("thickness", "Nominal thickness of the plate.", unit="mm", symbol="t_0", required=False, **_POS),
        ),
        outputs=(
            Output("total_loss", "Loss of thickness in the design life, all exposed sides.", "um", "ΔT"),
            Output("loss_per_side", "Loss per side in the design life.", "um", "D"),
            Output("steady_rate", "Rate per side after 20 years.", "um/year", "v_s"),
            Output("remaining_thickness", "Thickness left at the end.", "mm", "t_r"),
            Output("loss_share", "Loss over nominal thickness.", "1", "s"),
            Output("average_rate_20", "Average rate per side over 20 years.", "um/year", "v_20", intermediate=True),
        ),
        formulas=(
            "T ≤ 20: D = A·T^n",
            "T > 20: D = A·[20^n + n·20^(n−1)·(T − 20)]",
            "v_s = A·n·20^(n−1)",
            "ΔT = k·D, t_r = t_0 − ΔT, s = ΔT/t_0",
        ),
        assumptions=(
            "k is the number of exposed sides, 1 or 2. T is in years.",
            "The steel dries between wet periods, so a dense rust layer can form.",
            "A steady rate of at most 6 µm a year is accepted for use without paint.",
        ),
        limitations=(
            "Not for steel that stays wet, is buried, or gets salt from the sea or from roads.",
            "Uniform loss only. Crevices and pits can be much deeper.",
            "The first-year loss and the exponent are inputs. National rules may give fixed allowances instead.",
        ),
        sources=(MORCILLO, LONG_TERM),
        related=("mechanical/G-8602", "mechanical/G-8603"),
        formula=_formula,
    )
)
