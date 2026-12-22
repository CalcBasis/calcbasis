"""mechanical/M-4711 — splitting the total ratio of a gearbox between its stages."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect

CALC_ID = "mechanical/M-4711"
SIZES = Source(
    title="Size of spur gear stages with equal tooth contact stress",
    license_status="own_derivation",
    note="With a face width in a fixed ratio to the pinion diameter and equal contact stress, the pinion follows d_1³ ~ T·(u + 1)/(u·k), where k "
    "compares the load capacity of the stage with that of the first one. The gears of a stage fill a volume ~ d_1³·(1 + u²). The split "
    "that makes the chosen size smallest is searched for numerically.",
)


def _golden(function, low: float, high: float) -> float:
    """Place of the smallest value between low and high."""
    share = (5.0**0.5 - 1.0) / 2.0
    a, b = high - share * (high - low), low + share * (high - low)
    fa, fb = function(a), function(b)
    while high - low > 1e-10 * high:
        if fa < fb:
            high, b, fb = b, a, fa
            a = high - share * (high - low)
            fa = function(a)
        else:
            low, a, fa = a, b, fb
            b = low + share * (high - low)
            fb = function(b)
    return (low + high) / 2.0


def _sizes(split, capacity) -> list[dict]:
    """Relative sizes of the stages for a pinion torque of 1."""
    torque, rows = 1.0, []
    for u, k in zip(split, capacity, strict=False):
        cube = torque * (u + 1.0) / (u * k)
        pinion = cube ** (1.0 / 3.0)
        rows.append({"volume": cube * (1.0 + u**2), "centre": pinion * (1.0 + u) / 2.0, "wheel": pinion * u})
        torque *= u
    return rows


def _smallest(total: float, capacity, goal: str, power: float) -> list[float]:
    """Split with the smallest sum of a size that grows with torque**power."""

    def cost(ratio: float, k: float) -> float:
        return _sizes([ratio], [k])[0][goal]

    if len(capacity) == 1:
        return [total]
    if len(capacity) == 2:
        u = _golden(lambda x: cost(x, capacity[0]) + x**power * cost(total / x, capacity[1]), 1.0, total)
        return [u, total / u]

    def rest(x: float) -> float:
        first, second = _smallest(total / x, capacity[1:], goal, power)
        return cost(first, capacity[1]) + first**power * cost(second, capacity[2])

    u = _golden(lambda x: cost(x, capacity[0]) + x**power * rest(x), 1.0, total)
    return [u, *_smallest(total / u, capacity[1:], goal, power)]


def _equal_wheels(calc_id: str, total: float, capacity) -> list[float]:
    """Split with equal wheel diameters in all stages."""

    def follow(first: float) -> list[float]:
        split = [first]
        goal = _sizes(split, capacity)[0]["wheel"]
        for _ in capacity[1:]:
            low, high = 1e-6, 1e6

            def lack(u: float, done=tuple(split)) -> float:
                return _sizes([*done, u], capacity)[-1]["wheel"] - goal

            split.append(bisect(lack, low, high))
        return split

    def product(first: float) -> float:
        value = 1.0
        for u in follow(first):
            value *= u
        return value - total

    split = follow(bisect(product, 1e-3, 1e3 * total))
    if min(split) < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: equal wheels would need a stage that speeds up.",
            hint="Take fewer stages, a larger total ratio or another goal.",
        )
    return split


def _formula(v, ctx):
    total, stages = v["total_ratio"], int(v["stages"])
    capacity = [1.0, v["capacity_2"], v["capacity_3"]][:stages]
    if v["ratio_1"] is not None:
        given = [v["ratio_1"]]
        if stages == 3:
            if v["ratio_2"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a split of three stages needs two ratios.",
                    hint="Give ratio_2 too; the last ratio follows from the total.",
                )
            given.append(v["ratio_2"])
        elif v["ratio_2"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: with two stages the second ratio follows from the total.",
                hint="Leave out ratio_2.",
            )
        last = total
        for u in given:
            last /= u
        split = [*given, last]
        if last < 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the given ratios are already above the total ratio.",
                hint="Lower ratio_1 or ratio_2.",
            )
    elif v["ratio_2"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: ratio_1 is missing.",
            hint="Give ratio_1 too, or neither to have the split searched.",
        )
    elif v["goal"] == "equal_wheels":
        split = _equal_wheels(CALC_ID, total, capacity)
    elif v["goal"] == "smallest_volume":
        split = _smallest(total, capacity, "volume", 1.0)
    else:
        split = _smallest(total, capacity, "centre", 1.0 / 3.0)
    rows = _sizes(split, capacity)
    single = _sizes([total], [1.0])[0]
    out = {"stage_ratio_1": split[0], "stage_ratio_2": split[1]}
    out["centre_ratio_2"] = rows[1]["centre"] / rows[0]["centre"]
    out["wheel_ratio_2"] = rows[1]["wheel"] / rows[0]["wheel"]
    if stages == 3:
        out["stage_ratio_3"] = split[2]
        out["centre_ratio_3"] = rows[2]["centre"] / rows[0]["centre"]
        out["wheel_ratio_3"] = rows[2]["wheel"] / rows[0]["wheel"]
    out["volume_share"] = 100.0 * sum(r["volume"] for r in rows) / single["volume"]
    out["centre_share"] = 100.0 * sum(r["centre"] for r in rows) / single["centre"]
    if max(split) > 8.0:
        ctx.warn("ratio_high", "A stage has a ratio above 8. Its wheel gets very large; take another stage.")
    return out


def _capacity(number: int) -> Param:
    return positive(
        f"capacity_{number}",
        f"Allowed load of stage {number} against stage 1: product of allowed contact load and width ratio.",
        None,
        f"k_{number}",
        default=1.0,
        default_reason="same material and width ratio",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Splitting the gear ratio between stages",
        version="1.0.0",
        summary="Ratios of a gearbox with two or three spur or helical stages for the smallest gears, the shortest centre distances or equal wheels "
        "that dip into the oil alike, with the size of the stages against each other.",
        keywords=(
            "gear ratio split",
            "ratio distribution",
            "two-stage gearbox ratios",
            "three-stage reducer",
            "minimum gear volume",
            "equal wheel diameter splash lubrication",
            "传动比分配",
            "多级减速器",
            "三级减速器速比",
            "各级传动比",
            "浸油深度相近",
        ),
        inputs=(
            Param(
                "total_ratio",
                "Total ratio of the gearbox.",
                symbol="i",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param("stages", "Number of stages.", kind="choice", symbol="stages", choices=("2", "3")),
            Param(
                "goal",
                "smallest_volume of all gears, smallest_centres (sum of the centre distances) or equal_wheels.",
                kind="choice",
                symbol="goal",
                choices=("smallest_volume", "smallest_centres", "equal_wheels"),
                default="smallest_volume",
                default_reason="lightest gearbox",
            ),
            Param(
                "ratio_1", "Ratio of stage 1, to judge a split of your own.", symbol="i_1", required=False, hard_min=1.0
            ),
            Param(
                "ratio_2",
                "Ratio of stage 2 of three, to judge a split of your own.",
                symbol="i_2",
                required=False,
                hard_min=1.0,
            ),
            _capacity(2),
            _capacity(3),
        ),
        outputs=(
            Output("stage_ratio_1", "Ratio of the first, fast stage.", "1", "u_1"),
            Output("stage_ratio_2", "Ratio of the second stage.", "1", "u_2"),
            Output("stage_ratio_3", "Ratio of the third stage.", "1", "u_3"),
            Output("centre_ratio_2", "Centre distance of stage 2 over that of stage 1.", "1", "a_2"),
            Output("centre_ratio_3", "Centre distance of stage 3 over that of stage 1.", "1", "a_3"),
            Output("wheel_ratio_2", "Wheel diameter of stage 2 over that of stage 1.", "1", "D_2"),
            Output("wheel_ratio_3", "Wheel diameter of stage 3 over that of stage 1.", "1", "D_3"),
            Output(
                "volume_share", "Volume of all gears over that of a single stage with the total ratio.", "percent", "V"
            ),
            Output("centre_share", "Sum of the centre distances over the distance of a single stage.", "percent", "A"),
        ),
        formulas=(
            "i = u_1·u_2·u_3, T_1 = 1, T_2 = u_1, T_3 = u_1·u_2",
            "d_j³ = T_j·(u_j + 1)/(u_j·k_j), k_1 = 1",
            "volume: Σ d_j³·(1 + u_j²) → min",
            "centres: Σ d_j·(1 + u_j)/2 → min",
            "equal wheels: d_1·u_1 = d_2·u_2 = d_3·u_3",
            "a_j = d_j·(1 + u_j)/[d_1·(1 + u_1)], D_j = d_j·u_j/(d_1·u_1)",
        ),
        assumptions=(
            "Contact stress decides the size of every stage, with equal width over pinion diameter.",
            "Losses and dynamic factors are the same in all stages.",
        ),
        limitations=(
            "Shafts, bearings and housing are not counted.",
            "Round the ratios to whole numbers of teeth afterwards. The minimum is flat, so small steps cost little.",
            "Not for worm and planetary stages.",
        ),
        sources=(SIZES,),
        related=("mechanical/M-4203", "mechanical/M-4019", "mechanical/M-4020"),
        formula=_formula,
    )
)
