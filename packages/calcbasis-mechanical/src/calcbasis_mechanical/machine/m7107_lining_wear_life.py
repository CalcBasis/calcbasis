"""mechanical/M-7107 — wear life of a friction lining."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import exactly_one, positive
from ._strength import optional

CALC_ID = "mechanical/M-7107"
WEAR = Source(
    title="Wear of a lining in proportion to the friction work",
    license_status="own_derivation",
    note="The lining loses the volume k·W for the friction work W. Wear grows with normal force times sliding distance, and at a constant friction "
    "coefficient this product is the friction work divided by the coefficient.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "work_per_operation", "inertia")
    if given == "work_per_operation":
        work = v["work_per_operation"]
    else:
        if v["speed_difference"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: speed_difference is needed with the moment of inertia.",
                hint="Give the speed that is braked or synchronised in each operation.",
            )
        omega = v["speed_difference"] * math.pi / 30.0
        helped = v["drive_share"]
        work = v["inertia"] * omega**2 / 2.0 * helped / 1e3
    area = v["lining_area"]
    volume = area * v["wear_depth"] / 10.0  # cm³
    total = volume / v["wear_rate"]  # MJ
    count = total * 1e3 / work
    out = {
        "operations": count,
        "work_used": work,
        "total_work": total,
        "wear_volume": volume,
        "wear_per_thousand": 1e4 * work * v["wear_rate"] / area,
        "work_per_area": work * 1e3 / area,
    }
    if v["operations_per_hour"] is not None:
        out["life"] = count / v["operations_per_hour"]
        out["mean_power_per_area"] = work * 1e3 * v["operations_per_hour"] / 3600.0 / area * 1e3
        if v["wanted_life"] is not None:
            out["depth_needed"] = v["wear_depth"] * v["wanted_life"] / out["life"]
            if out["life"] < v["wanted_life"] * (1.0 - 1e-9):
                ctx.warn("life_short", "The lining wears out before the wanted life. Use a thicker or larger lining.")
    elif v["wanted_life"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: operations_per_hour is needed to compare with the wanted life.",
            hint="Give the operations per hour.",
        )
    if v["allowable_work_per_area"] is not None and out["work_per_area"] > v["allowable_work_per_area"] * (1.0 + 1e-9):
        ctx.warn("work_too_high", "One operation puts more work into the lining than it stands. It would burn or fade.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wear life of clutch and brake linings",
        version="1.0.0",
        summary="Number of operations and hours until a clutch or brake lining is worn, from the friction work of each operation and the wear rate of the "
        "lining.",
        keywords=(
            "lining wear",
            "brake pad life",
            "clutch lining life",
            "wear rate friction material",
            "brake lining life",
            "number of operations",
            "摩擦片磨损",
            "摩擦片寿命",
            "制动衬片寿命",
            "磨损率",
            "刹车片寿命",
        ),
        inputs=(
            optional("work_per_operation", "Friction work of one operation.", "kJ", "W_1"),
            optional("inertia", "Moment of inertia that is braked or accelerated.", "kg*m**2", "J"),
            optional("speed_difference", "Speed that slips away in each operation.", "rpm", "Δ n"),
            positive(
                "drive_share",
                "Friction work over the kinetic energy of the slipping speed: T/(T − T_L) for a clutch against a load, T/(T + T_L) for a brake.",
                None,
                "f",
                default=1.0,
                default_reason="no load torque",
            ),
            positive(
                "wear_rate", "Specific wear of the lining at its working temperature, from its maker.", "cm**3/MJ", "k"
            ),
            positive("lining_area", "Friction area of all linings that share the work.", "cm**2", "A"),
            positive("wear_depth", "Thickness of each lining that may wear.", "mm", "h"),
            optional("operations_per_hour", "Operations per hour.", "1/h", "z"),
            optional("wanted_life", "Life that is wanted.", "h", "L_w"),
            optional(
                "allowable_work_per_area", "Allowable friction work per area in one operation.", "J/cm**2", "q_zul"
            ),
        ),
        outputs=(
            Output("operations", "Operations until the lining is worn.", "1", "N"),
            Output("life", "Life of the lining.", "h", "L"),
            Output("work_used", "Friction work of one operation.", "kJ", "W"),
            Output("total_work", "Friction work until the lining is worn.", "MJ", "W_V"),
            Output("wear_volume", "Volume that may wear.", "cm**3", "V"),
            Output("wear_per_thousand", "Wear of the thickness in a thousand operations.", "um", "h_1000"),
            Output("work_per_area", "Friction work per area in one operation.", "J/cm**2", "q"),
            Output("mean_power_per_area", "Mean friction power per area.", "mW/cm**2", "q_m"),
            Output("depth_needed", "Thickness that has to be allowed for the wanted life.", "mm", "h_req"),
        ),
        formulas=(
            "W = W_1 or f·J·(2·π·Δn)²/2",
            "V = A·h, W_V = V/k, N = W_V/W, L = N/z",
            "h_1000 = 1000·k·W/A, q = W/A, q_m = q·z, h_req = h·L_w/L",
        ),
        assumptions=("The wear is spread evenly over the lining.", "The wear rate stays the same over the life."),
        limitations=(
            "The wear rate of most linings rises with temperature; take the value for the temperature that the lining reaches.",
            "Dirt, corrosion and drag without actuation wear the lining as well.",
        ),
        sources=(WEAR,),
        related=("mechanical/M-7104", "mechanical/M-7207", "mechanical/M-1418"),
        formula=_formula,
    )
)
