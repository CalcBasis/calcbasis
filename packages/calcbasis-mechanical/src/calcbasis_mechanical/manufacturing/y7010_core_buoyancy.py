"""mechanical/Y-7010 — buoyancy of a core, core prints and chaplets."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, HYDROSTATIC, many, scope_error

CALC_ID = "mechanical/Y-7010"


def _formula(v, ctx):
    if v["wetted_volume"] > v["core_volume"] * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "more core in the metal than there is core.", "core_volume includes the prints.")
    lift = v["metal_density"] * GRAVITY * v["wetted_volume"] / 1e6
    net = lift - v["core_density"] * GRAVITY * v["core_volume"] / 1e6
    if net <= 0.0:
        ctx.warn("core_does_not_float", "The core is heavier than its lift and rests on the lower prints.")
    up = max(0.0, net)
    carried = v["print_strength"] * v["print_area"] / 10.0
    rest = max(0.0, up - carried)
    count = many(CALC_ID, rest / v["chaplet_load"], "chaplets") if v["chaplet_load"] and rest > 0.0 else 0
    if rest > 0.0 and not v["chaplet_load"]:
        ctx.warn("chaplets_needed", "The prints alone do not hold the core; add chaplets or larger prints.")
    return {
        "lift": lift,
        "net_lift": net,
        "print_pressure": 10.0 * up / v["print_area"] if v["print_area"] else 0.0,
        "print_load": carried,
        "remaining": rest,
        "chaplets": count,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buoyancy of a core, core prints and chaplets",
        version="1.0.0",
        summary="Upward force of the liquid metal on a core less its weight, the pressure on the core prints and the number of chaplets for the rest.",
        keywords=(
            "core buoyancy",
            "chaplet",
            "core print",
            "sand core",
            "型芯浮力",
            "芯撑",
            "芯头",
            "砂芯",
        ),
        inputs=(
            Param(
                "wetted_volume",
                "Volume of the core inside the metal.",
                unit="cm**3",
                symbol="V_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_volume",
                "Volume of the whole core with its prints.",
                unit="cm**3",
                symbol="V_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metal_density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_density",
                "Density of the core.",
                unit="kg/m**3",
                symbol="ρ_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "print_area", "Area of the prints that carries upward force.", unit="cm**2", symbol="A_p", hard_min=0.0
            ),
            Param(
                "print_strength", "Pressure the sand at the prints may carry.", unit="kPa", symbol="p_a", hard_min=0.0
            ),
            Param(
                "chaplet_load",
                "Load one chaplet carries while hot.",
                unit="N",
                symbol="F_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("lift", "Lift of the metal.", "N", "F_b"),
            Output("net_lift", "Lift less weight of the core.", "N", "F_k"),
            Output("print_pressure", "Pressure on the prints if they carry all.", "kPa", "p"),
            Output("print_load", "Load the prints can carry.", "N", "F_p"),
            Output("remaining", "Load left for chaplets.", "N", "F_r"),
            Output(
                "chaplets", "Number of chaplets; zero if none are needed or no load per chaplet is given.", "1", "n"
            ),
        ),
        formulas=(
            "F_b = ρ·g·V_i, F_k = F_b − ρ_k·g·V_k",
            "F_r = max(0, F_k − p_a·A_p), n = ⌈F_r/F_1⌉",
        ),
        assumptions=(
            "The metal reaches all around the core, also from below.",
            "The load spreads evenly over the prints.",
        ),
        limitations=(
            "A core that is covered only from above is pressed down, not lifted.",
            "The core must also carry its lift in bending between the prints.",
            "Chaplets must melt into the casting; their load falls quickly while they heat up.",
        ),
        sources=(HYDROSTATIC,),
        related=("mechanical/Y-7009",),
        formula=_formula,
    )
)
