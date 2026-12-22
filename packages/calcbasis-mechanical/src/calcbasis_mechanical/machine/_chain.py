"""Shared input and arithmetic of the dimension chains (M-1010, M-1011)."""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

CHAIN = Source(
    title="Linear tolerance stack-up: closing dimension as a signed sum of the component dimensions",
    license_status="own_derivation",
    note="X = Σ c_i·x_i. Each x_i lies between its limits, so X is largest when every term is largest. Written "
    "out from the geometry of the chain; no table or coefficient of a standard is used.",
)

LINKS = Param(
    "links",
    "Component dimensions of the chain, one row each. Go once around the loop from one side of the gap to the "
    "other: dimensions that make the gap larger get the coefficient +1, those that make it smaller −1.",
    kind="table",
    fields=(
        Param("nominal", "Nominal size of the component dimension.", unit="mm", symbol="x_i"),
        Param("upper_deviation", "Upper deviation from the nominal, with its sign.", unit="mm", symbol="ES_i"),
        Param("lower_deviation", "Lower deviation from the nominal, with its sign.", unit="mm", symbol="EI_i"),
        Param(
            "coefficient",
            "Sensitivity of the closing dimension: +1 or −1 for a linear chain, another value for a dimension at "
            "an angle (its cosine) or through a lever.",
            symbol="c_i",
            hard_min=-1000.0,
            hard_max=1000.0,
        ),
    ),
    min_rows=2,
)

MIN_ALLOWED = Param(
    "min_allowed",
    "Smallest closing dimension that still works (optional).",
    unit="mm",
    symbol="X_L",
    required=False,
)
MAX_ALLOWED = Param(
    "max_allowed",
    "Largest closing dimension that still works (optional).",
    unit="mm",
    symbol="X_U",
    required=False,
)


def read_chain(calc_id: str, v) -> list[tuple[float, float, float]]:
    """(coefficient, middle of the limits, tolerance) of every link, after checking the rows and limits."""
    if v["min_allowed"] is not None and v["max_allowed"] is not None and v["min_allowed"] >= v["max_allowed"]:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: min_allowed must be below max_allowed.",
            hint="Give the smallest and the largest closing dimension that still work.",
        )
    out = []
    for number, row in enumerate(v["links"], start=1):
        high, low = row["upper_deviation"], row["lower_deviation"]
        if high < low:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: in row {number} the upper deviation ({high:g} mm) is below the lower one ({low:g} mm).",
                hint="Give both deviations with their sign, for example 0 and -0.1 mm.",
            )
        if row["coefficient"] == 0.0:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: row {number} has the coefficient 0, so it is not part of the chain.",
                hint="Use +1 or -1 for a linear chain, or remove the row.",
            )
        out.append((row["coefficient"], row["nominal"] + 0.5 * (high + low), high - low))
    if not any(t > 0.0 for _c, _m, t in out):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: no dimension of the chain has a tolerance.",
            hint="Give the upper and lower deviation of each dimension.",
        )
    return out
