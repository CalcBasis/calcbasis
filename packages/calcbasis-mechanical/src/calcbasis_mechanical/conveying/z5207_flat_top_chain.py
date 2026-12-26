"""mechanical/Z-5207 — pull, speed limit and accumulation of a plastic flat top chain."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CHAIN_GUIDE, RAIL_FRICTION, G

CALC_ID = "mechanical/Z-5207"


def _formula(v, ctx):
    length, wait = v["length"], v["accumulation_length"]
    if wait > length * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: products wait on more than the whole length.", hint="At most l_0."
        )
    if wait > 0.0 and (v["accumulation_load"] is None or v["product_friction"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: waiting products need accumulation_load and product_friction.",
            hint="Waiting products stand closer together than moving ones.",
        )
    queue = v["accumulation_load"] * wait if wait > 0.0 else 0.0
    moving = v["product_load"] * (length - min(wait, length))
    drag = v["rail_friction"] * (moving + queue + 2.0 * v["chain_mass"] * length)
    waiting = v["product_friction"] * queue if wait > 0.0 else 0.0
    pull = G * (drag + waiting + v["rise"] / length * (moving + queue))
    service = 1.0 + 0.2 * (v["frequent_starts"] == "yes")
    service += {"head": 0.0, "lower_head": 0.1, "centre": 0.2, "pusher": 0.4}[v["drive"]]
    allowed = v["nominal_pull"] * v["temperature_factor"] * v["speed_factor"]
    limit = 50.0 if length <= 15.0 else 30.0 if length <= 25.0 else 15.0
    share = pull * service / allowed
    out = {
        "pull": pull,
        "service_factor": service,
        "adjusted_pull": pull * service,
        "admissible_pull": allowed,
        "utilization": share,
        "speed_limit": limit,
        "accumulation_share": G * waiting / pull,
        "power": pull * v["speed"] / 60.0,
    }
    if share > 1.0 + 1e-12:
        ctx.warn("chain_too_weak", "The adjusted pull is above the strength of the chain.")
    elif share > 0.7:
        ctx.warn("study_conditions", "Above 70 % of the strength the friction values must be known well.")
    if v["speed"] > limit * (1.0 + 1e-12):
        ctx.warn("too_fast", "The chain is faster than the guide allows for this length.")
    if v["product_friction"] is not None:
        out["greatest_rise"] = 0.8 * length * v["product_friction"]
        if wait > 0.0 and v["rise"] > out["greatest_rise"] * (1.0 + 1e-12):
            ctx.warn("slides_back", "On this slope waiting products slide back.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pull, speed limit and accumulation of a plastic flat top chain",
        version="1.0.0",
        summary="Pull of a straight plastic flat top chain with products that move and products that wait, the service factor, the share of the strength in use, the speed limit for the length, and the greatest rise for accumulation.",
        keywords=(
            "flat top chain",
            "table top chain",
            "accumulation",
            "slat band chain",
            "chain speed limit",
            "service factor",
            "平顶链",
            "链板线",
            "积放长度",
            "链条速度",
            "灌装线",
        ),
        inputs=(
            Param(
                "length",
                "Horizontal length of the conveyor.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rise",
                "Rise from tail to head.",
                unit="m",
                symbol="h_0",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=0.0,
            ),
            Param("product_load", "Moving products per length.", unit="kg/m", symbol="m_P", hard_min=0.0),
            Param(
                "accumulation_length",
                "Length with waiting products.",
                unit="m",
                symbol="l_a",
                required=False,
                default=0.0,
                default_reason="no accumulation",
                hard_min=0.0,
            ),
            Param(
                "accumulation_load",
                "Waiting products per length.",
                unit="kg/m",
                symbol="m_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chain_mass",
                "Mass of the chain per length.",
                unit="kg/m",
                symbol="m_C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rail_friction",
                "Friction factor between chain and rail.",
                symbol="μ_G",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "product_friction",
                "Friction factor between chain and waiting products.",
                symbol="μ_P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param("speed", "Chain speed.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "nominal_pull",
                "Nominal tensile strength of the chain.",
                unit="N",
                symbol="F_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_factor",
                "Strength left at the service temperature.",
                symbol="C_T",
                required=False,
                default=1.0,
                default_reason="room temperature",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "speed_factor",
                "Strength left at this speed.",
                symbol="C_v",
                required=False,
                default=1.0,
                default_reason="slow chain",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "frequent_starts",
                "More than one start per hour.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the usual case",
            ),
            Param(
                "drive",
                "Place of the drive.",
                kind="choice",
                choices=("head", "lower_head", "centre", "pusher"),
                required=False,
                default="head",
                default_reason="the usual case",
            ),
        ),
        outputs=(
            Output("pull", "Pull at the drive.", "N", "F_E"),
            Output("service_factor", "Service factor.", "1", "C_s"),
            Output("adjusted_pull", "Pull times service factor.", "N", "F_S"),
            Output("admissible_pull", "Strength at this temperature and speed.", "N", "F_adm"),
            Output("utilization", "Adjusted over admissible pull.", "1", "u"),
            Output("speed_limit", "Guide value of the greatest speed for this length.", "m/min", "v_max"),
            Output("greatest_rise", "Greatest rise at which products can wait on the chain.", "m", "h_max"),
            Output("accumulation_share", "Share of the pull that comes from waiting products.", "1", "s_a"),
            Output("power", "Power at the drive shaft.", "W", "P"),
        ),
        formulas=(
            "F_E = g·[μ_G·(m_P·(l_0 − l_a) + m_a·l_a + 2·m_C·l_0) + μ_P·m_a·l_a + m_P·h_0·(1 − l_a/l_0) + m_a·h_0·l_a/l_0]",
            "F_S = C_s·F_E, F_adm = F_N·C_T·C_v",
            "h_max = 0.8·l_0·μ_P",
        ),
        assumptions=(
            "The slope is even over the whole length.",
            "Waiting products are stopped at the head end; the chain slides below them.",
            "Each strand is as long as the conveyor.",
        ),
        limitations=(
            "Curves are not covered: see mechanical/Z-5205.",
            "The factors for temperature and speed come from diagrams that the text of the guide does not give as numbers; take them from the chain maker.",
            "The speed limits are those of one maker and jump at 15 m and 25 m.",
        ),
        sources=(
            RAIL_FRICTION,
            CHAIN_GUIDE,
        ),
        related=(
            "mechanical/Z-5201",
            "mechanical/Z-5205",
            "mechanical/Z-5406",
        ),
        formula=_formula,
    )
)
