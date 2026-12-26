"""mechanical/X-5003 — transfer units for a concentrated gas by integration."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._absorber import polyline, ratio, share, smallest_ratio, straight
from ._common import inner_fraction, one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5003"


UNITS_ = own(
    "Integral over the driving force",
    "From the balance of the substance over a slice of packing with the flux through a stagnant gas; integrated with "
    "the rule of Simpson over the logarithm of y.",
)
NPTEL = Source(
    title="Mass Transfer Operation 1, module 4, lecture 3: design of packed tower based on overall mass transfer coefficient",
    publisher="NPTEL, Indian Institutes of Technology",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module4/lec3.pdf",
    note="Definition of the transfer units.",
)
PANELS = 2000


def _curve(v):
    if one_of(CALC_ID, v, "slope", "equilibrium") == "slope":
        return straight(v["slope"])
    points = [(ratio(row["liquid"]), ratio(row["gas"])) for row in v["equilibrium"]]
    if points[0][0] > 0.0:
        points.insert(0, (0.0, 0.0))
    if any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(points, points[1:], strict=False)):
        raise value_error(CALC_ID, "both columns of the equilibrium table must rise.", "Sort the table.")
    return polyline(points)


def _formula(v, ctx):
    star, start = _curve(v), ratio(v["liquid_in"])
    rich = ratio(v["gas_in"])
    if one_of(CALC_ID, v, "gas_out", "removal") == "gas_out":
        lean = ratio(v["gas_out"])
        if lean >= rich:
            raise value_error(CALC_ID, "the gas must leave leaner than it enters.", "Exchange gas_in and gas_out.")
    else:
        lean = rich * (1.0 - v["removal"])
    least, _ = smallest_ratio(CALC_ID, star, start, lean, rich)
    line = v["liquid_ratio"]
    if one_of(CALC_ID, v, "liquid_ratio", "excess") == "excess":
        line = v["excess"] * least
    if line <= least * (1.0 + 1e-6):
        raise scope_error(
            CALC_ID, f"the solvent is not above the least amount, a ratio of {least:.5g}.", "Take more liquid."
        )
    low, high = math.log(share(lean)), math.log(share(rich))
    width, simple, full, forces = (high - low) / PANELS, 0.0, 0.0, []
    for i in range(PANELS + 1):
        y = math.exp(low + i * width)
        balance = share(star(start + (ratio(y) - lean) / line))
        force = y - balance
        forces.append(force)
        weight = (1.0 if i in (0, PANELS) else 4.0 if i % 2 else 2.0) * width / 3.0 * y
        simple += weight / force
        full += weight / ((1.0 - y) * math.log1p(force / (1.0 - y)))
    first, last = forces[0], forces[-1]
    mean = first if abs(last / first - 1.0) < 1e-9 else (last - first) / math.log(last / first)
    out = {
        "transfer_units": full,
        "simple_units": simple,
        "bulk_part": full - simple,
        "log_mean_units": (share(rich) - share(lean)) / mean,
        "used_ratio": line,
        "minimum_ratio": least,
        "liquid_out": share(start + (rich - lean) / line),
        "smallest_force": min(forces),
    }
    if v["unit_height"] is not None:
        out["packed_height"] = v["unit_height"] * full
    if line < 1.05 * least:
        ctx.warn("near_minimum", "Less than 5 % above the least solvent: the height reacts strongly.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Number of gas transfer units for a concentrated gas or a curved equilibrium",
        version="1.0.0",
        summary=(
            "Number of overall gas transfer units of a packed absorber by numerical integration, where the "
            "logarithmic mean fails: much of the substance in the gas or an equilibrium that is not straight."
        ),
        keywords=(
            "NTU integration absorber",
            "transfer units concentrated gas",
            "NOG numerical integration",
            "curved equilibrium packed tower",
            "packed height concentrated absorption",
            "bulk flow correction NTU",
            "传质单元数 数值积分",
            "浓气体 传质单元数",
            "填料吸收塔高度",
            "气相总传质单元数",
            "弯曲平衡线 传质单元",
            "漂流因子 修正",
        ),
        inputs=(
            Param(
                "gas_in",
                "Mole fraction of the substance in the entering gas.",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
            ),
            Param(
                "gas_out",
                "The same in the leaving gas.",
                symbol="y_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
                required=False,
            ),
            inner_fraction("removal", "Share of the substance that is absorbed.", "η", required=False),
            Param(
                "liquid_in",
                "Mole fraction of the substance in the entering liquid.",
                symbol="x_2",
                default=0.0,
                default_reason="fresh solvent",
                hard_min=0.0,
                hard_max=0.95,
            ),
            Param(
                "slope",
                "Slope of the equilibrium line, mole fraction in the gas over that in the liquid.",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "equilibrium",
                "Equilibrium data in place of a slope, with rising liquid fraction.",
                kind="table",
                min_rows=2,
                max_rows=20,
                required=False,
                fields=(
                    Param("liquid", "Mole fraction in the liquid.", symbol="x_i", hard_min=0.0, hard_max=0.99),
                    Param("gas", "Mole fraction in the gas in equilibrium.", symbol="y_i", hard_min=0.0, hard_max=0.99),
                ),
            ),
            positive(
                "liquid_ratio",
                "Solvent over carrier gas, both without the substance, in moles.",
                "1",
                "l_G",
                required=False,
            ),
            positive("excess", "Solvent over the least amount, above 1.", "1", "f_L", required=False, hard_max=1000.0),
            positive("unit_height", "Height of an overall gas transfer unit.", "m", "H_OG", required=False),
        ),
        outputs=(
            Output("transfer_units", "Overall gas transfer units with the correction for bulk flow.", "1", "N_OG"),
            Output("simple_units", "Integral of dy/(y − y*) alone.", "1", "N_1"),
            Output("bulk_part", "Difference of the two.", "1", "N_2"),
            Output("log_mean_units", "Value from the logarithmic mean of the driving forces at the ends.", "1", "N_m"),
            Output("packed_height", "Packed height.", "m", "Z"),
            Output("used_ratio", "Solvent over carrier gas.", "1", "l_u"),
            Output("minimum_ratio", "Least solvent over carrier gas.", "1", "l_m"),
            Output("liquid_out", "Mole fraction in the loaded liquid.", "1", "x_1"),
            Output("smallest_force", "Smallest driving force y − y* in the tower.", "1", "d_y"),
        ),
        formulas=(
            "N_OG = ∫(1 − y)_m/[(1 − y)·(y − y*)] dy from y_2 to y_1",
            "(1 − y)_m = (y − y*)/ln[(1 − y*)/(1 − y)]",
            "N_1 = ∫dy/(y − y*), N_2 = N_OG − N_1",
            "N_m = (y_1 − y_2)/d_m, d_m = logarithmic mean of y − y* at both ends",
            "X = X_2 + (Y − Y_2)/l_u, y* from X by the equilibrium",
            "Z = H_OG·N_OG",
        ),
        assumptions=(
            "Only one substance passes; constant temperature.",
            (
                "The height of a transfer unit is constant; it is defined with the coefficient for equimolar "
                "diffusion, so that the correction for bulk flow stands in the integral."
            ),
        ),
        limitations=(
            (
                "In a concentrated gas the flow of the gas falls towards the top and the height of a unit with it: "
                "divide the tower into parts when the flow changes by more than about a fifth."
            ),
            (
                "Heights of transfer units from tests with a dilute gas do not include the correction; that is why it "
                "appears here."
            ),
        ),
        sources=(
            UNITS_,
            NPTEL,
        ),
        related=(
            "mechanical/S-4107",
            "mechanical/X-5001",
            "mechanical/X-5110",
            "mechanical/X-5101",
        ),
        formula=_formula,
    )
)
