"""mechanical/G-8110 — floor vibration comfort of steel buildings: frequency and peak acceleration limits,
JGJ 99-2015 clause 3.5.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8110"
# (limit at f ≤ 2 Hz, limit at f ≥ 4 Hz) in m/s²
LIMITS = {"residence_office": (0.07, 0.05), "mall_corridor": (0.22, 0.15)}
MIN_FREQUENCY = 3.0
LOW, HIGH = 2.0, 4.0

JGJ_99 = Source(
    title="JGJ 99-2015, Technical specification for steel structure of tall buildings (高层民用建筑钢结构技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.5.7 and table 3.5.7, with the commentary",
    note="The vertical frequency of a floor should not be below 3 Hz, and its peak vertical acceleration shall not "
    "exceed 0.07 m/s² (f ≤ 2 Hz) and 0.05 m/s² (f ≥ 4 Hz) for residences and offices, 0.22 and 0.15 m/s² for "
    "shopping malls and indoor corridors, with linear interpolation between 2 and 4 Hz. The acceleration may be "
    "computed by JGJ 3. The commentary says residential, office and commercial floors below 3 Hz need the "
    "acceleration check. Method cited; text not reproduced. Checked against a public online copy of JGJ 99-2015 on "
    "2026-12-21.",
)


def acceleration_limit(frequency: float, occupancy: str) -> float:
    low, high = LIMITS[occupancy]
    if frequency <= LOW:
        return low
    if frequency >= HIGH:
        return high
    return low + (high - low) * (frequency - LOW) / (HIGH - LOW)


def _formula(v, ctx):
    f = v["frequency"]
    limit = acceleration_limit(f, v["occupancy"])
    out = {"acceleration_limit": limit, "frequency_ok": 1.0 if f >= MIN_FREQUENCY else 0.0}
    if f < MIN_FREQUENCY:
        ctx.warn("low_frequency", f"The floor frequency {f:g} Hz is below 3 Hz: check the peak vertical acceleration.")
        if v["acceleration"] is None:
            ctx.warn("acceleration_needed", "Enter the peak vertical acceleration, for example from JGJ 3 appendix A.")
    if v["acceleration"] is not None:
        out["ratio"] = v["acceleration"] / limit
        if out["ratio"] > 1.0:
            ctx.warn("comfort_exceeded", f"The peak acceleration is {out['ratio']:.2f} times the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor vibration comfort: frequency and peak acceleration limits (JGJ 99)",
        version="1.0.0",
        summary=(
            "Checks the vertical vibration comfort of a steel or composite floor by JGJ 99-2015 clause 3.5.7: "
            "the vertical frequency should be at least 3 Hz, and the peak vertical acceleration must not exceed "
            "0.07 to 0.05 m/s² for residences and offices or 0.22 to 0.15 m/s² for malls and indoor corridors, "
            "interpolated between 2 and 4 Hz."
        ),
        keywords=(
            "floor vibration acceleration limit China",
            "floor peak acceleration limit",
            "楼盖舒适度",
            "楼盖竖向振动 加速度限值",
            "楼盖 自振频率 3Hz",
            "连廊 振动",
        ),
        inputs=(
            Param(
                "occupancy",
                "Activity on the floor: residence or office, or shopping mall or indoor corridor.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "frequency",
                "Vertical natural frequency of the floor.",
                unit="Hz",
                symbol="f_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "acceleration",
                "Peak vertical acceleration of the floor from your own calculation.",
                unit="m/s**2",
                symbol="a_p",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("ratio", "a_p over the limit.", "1"),
            Output("acceleration_limit", "Peak acceleration limit at this frequency.", "m/s**2", "a_lim"),
            Output("frequency_ok", "1 if f_n ≥ 3 Hz.", "1"),
        ),  # fmt: skip
        formulas=(
            "f_n ≥ 3 Hz",
            "a_p ≤ a_lim:  0.07 (≤ 2 Hz) to 0.05 m/s² (≥ 4 Hz) residence, office",
            "a_lim:  0.22 (≤ 2 Hz) to 0.15 m/s² (≥ 4 Hz) mall, indoor corridor;  linear between",
        ),
        assumptions=("The peak acceleration is computed by the user, for example by JGJ 3.",),
        limitations=(
            "JGJ/T 441 and the floor vibration rules of GB 50017 were not consulted and are not covered.",
            "No response calculation; see G-8101 for the natural frequency of a floor.",
        ),
        sources=(JGJ_99,),
        related=("mechanical/G-8101", "mechanical/G-8010", "mechanical/G-8111"),
        formula=_formula,
    )
)
