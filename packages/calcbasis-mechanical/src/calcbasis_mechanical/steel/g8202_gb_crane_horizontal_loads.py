"""mechanical/G-8202 — GB 50009 crane transverse and longitudinal horizontal loads."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g8201_gb_crane_vertical_loads import GB50009_6

CALC_ID = "mechanical/G-8202"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
G = 9.81

GAPS = Source(
    title="Rated capacities between the bands of GB 50009 Table 6.1.2",
    license_status="own_derivation",
    note="Table 6.1.2 gives soft-hook percentages for ≤ 10 t, 16 to 50 t and ≥ 75 t only. Capacities between 10 and "
    "16 t take 12 % and between 50 and 75 t take 10 % here, the higher of the neighbouring bands.",
)


def transverse_percentage(capacity_t: float, hook: str) -> tuple[float, bool]:
    """(α, in_gap) from GB 50009 Table 6.1.2."""
    if hook == "hard":
        return 0.20, False
    if capacity_t <= 10:
        return 0.12, False
    if capacity_t < 16:
        return 0.12, True
    if capacity_t <= 50:
        return 0.10, False
    if capacity_t < 75:
        return 0.10, True
    return 0.08, False


def _formula(v, ctx):
    q, trolley, hook = v["rated_capacity"], v["trolley_weight"], v["hook"]
    if hook not in ("soft", "hard"):
        raise CalcError("invalid_value", "hook must be soft or hard.", hint="Use 'soft' or 'hard'.")
    alpha, gap = transverse_percentage(q, hook)
    if gap:
        ctx.warn("capacity_between_bands", f"{q:g} t lies between the bands of Table 6.1.2; the higher percentage "
                 f"{alpha * 100:.0f} % is used.")  # fmt: skip
    total = alpha * (q + trolley) * G  # kN (t × m/s²)
    per_side = total / 2.0
    per_wheel = per_side / v["wheels_per_side"]
    out = {
        "transverse_percentage": alpha * 100.0,
        "transverse_total": total,
        "transverse_per_side": per_side,
        "transverse_per_wheel": per_wheel,
    }
    if v["braked_wheels_per_rail"] is not None:
        if v["max_wheel_load"] is None:
            raise CalcError("missing_input", "max_wheel_load is needed for the longitudinal force.",
                            hint="Give max_wheel_load, or leave braked_wheels_per_rail empty.")  # fmt: skip
        out["longitudinal_force"] = 0.10 * v["braked_wheels_per_rail"] * v["max_wheel_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane transverse and longitudinal horizontal loads (GB 50009)",
        version="1.0.0",
        summary=(
            "Characteristic transverse horizontal crane load from the trolley braking (percentage of trolley weight "
            "plus rated capacity, GB 50009 Table 6.1.2), shared equally by the two ends and the wheels on each "
            "rail, and the longitudinal braking load of 10 % of the maximum wheel loads of the braked wheels on "
            "one rail."
        ),
        keywords=(
            "crane horizontal load",
            "crane lateral load",
            "crane longitudinal braking force",
            "trolley braking",
            "吊车横向水平荷载",
            "吊车纵向水平荷载",
            "小车制动力",
            "吊车 刹车力",
        ),
        inputs=(
            Param("rated_capacity", "Rated lifting capacity in tonnes.", unit="1", symbol="Q (t)", **_POS),
            Param("trolley_weight", "Trolley weight in tonnes.", unit="1", symbol="g (t)", hard_min=0.0),
            Param(
                "hook",
                "soft: hook crane. hard: clamp, rake or other rigid hook crane.",
                kind="choice",
                choices=("soft", "hard"),
            ),
            Param(
                "wheels_per_side",
                "Number of crane wheels on each rail.",
                unit="1",
                symbol="n_w",
                required=False,
                default=2,
                default_reason="Usual four-wheel bridge crane.",
                hard_min=1,
                whole=True,
            ),
            Param(
                "braked_wheels_per_rail",
                "Number of braked wheels on one rail; leave empty to skip the longitudinal force.",
                unit="1",
                symbol="n_b",
                required=False,
                hard_min=1,
                whole=True,
            ),
            Param("max_wheel_load", "Maximum wheel load.", unit="kN", symbol="P_max", required=False, **_POS),
        ),  # fmt: skip
        outputs=(
            Output("transverse_per_wheel", "Transverse horizontal load per wheel.", "kN", "T_w"),
            Output("transverse_per_side", "Transverse horizontal load on each rail.", "kN", "T/2"),
            Output("transverse_total", "Total transverse horizontal load.", "kN", "T"),
            Output("longitudinal_force", "Longitudinal braking load on one rail.", "kN", "F_L"),
            Output("transverse_percentage", "Percentage α from Table 6.1.2.", "percent", "α"),
        ),  # fmt: skip
        formulas=(
            "T = α·(Q + g)·g_n,   α = 12/10/8 % (soft hook ≤ 10 t / 16–50 t / ≥ 75 t), 20 % (hard hook)",
            "T_w = T/(2·n_w)",
            "F_L = 0.10·n_b·P_max",
        ),
        assumptions=("Bridge crane; transverse load in both directions; g_n = 9.81 m/s².",),
        limitations=(
            "Rail-skewing (crabbing) forces, hand-operated cranes and hoists (no horizontal load per 6.1.2 Note 2) "
            "and ASCE 7 or EN 1991-3 rules are not covered.",
        ),
        sources=(GB50009_6, GAPS),
        related=("mechanical/G-8201",),
        formula=_formula,
    )
)
