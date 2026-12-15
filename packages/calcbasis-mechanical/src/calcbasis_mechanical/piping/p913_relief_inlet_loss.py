"""mechanical/P-913 — pressure loss in the inlet line of a pressure relief valve against the 3 % rule."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-913"

INLET_RULE = Source(
    title="API Standard 520 Part II, 'Sizing, Selection, and Installation of Pressure-relieving Devices: "
    "Installation' — inlet piping pressure loss",
    license_status="method_cited",
    note="The widely used rule limits the non-recoverable pressure loss between the protected equipment and the "
    "valve inlet, at the rated capacity of the valve, to 3 % of the set pressure, to avoid chatter. Quoted "
    "from memory of common practice; the standard was not read, and recent editions allow an engineering "
    "analysis as an alternative. The limit is an input with 3 % as its default.",
)
LOSS = Source(
    title="Darcy-Weisbach loss with a total resistance coefficient, Δp = K·ρ·v²/2",
    license_status="public_domain",
    note="K is the sum of the entrance loss, f·L/D of the inlet pipe and the fittings (mechanical/P-304, P-309, "
    "P-311). Density is taken as constant along the inlet line, which is accurate while the loss is a few "
    "percent of the absolute pressure.",
)


def _formula(v, ctx):
    area = math.pi / 4.0 * (v["inside_diameter"] * 1e-3) ** 2
    flow = v["rated_mass_flow"] / 3600.0
    velocity = flow / (v["density"] * area)
    loss = v["resistance_coefficient"] * v["density"] * velocity**2 / 2.0 / 1e3
    allowed = v["allowable_loss"] / 100.0 * v["set_pressure"]
    percent = loss / v["set_pressure"] * 100.0
    out = {
        "inlet_pressure_loss": loss,
        "loss_percent": percent,
        "allowable_pressure_loss": allowed,
        "velocity": velocity,
        "maximum_resistance_coefficient": v["resistance_coefficient"] * allowed / loss,
    }
    if loss > allowed:
        ctx.warn(
            "inlet_loss_above_limit",
            f"The inlet loss is {percent:.2f} % of the set pressure, above the {v['allowable_loss']:g} % limit. "
            "Shorten or enlarge the inlet line, use a rounded entrance, or consider a remote-sensing pilot valve.",
        )
    if loss > 0.1 * (v["set_pressure"] + 101.325):
        ctx.warn(
            "density_change_not_negligible",
            "The loss is more than 10 % of the absolute pressure, so a gas expands noticeably along the inlet "
            "line and the constant-density result underestimates the loss.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve inlet line pressure loss (3 % rule)",
        version="1.0.0",
        summary=(
            "Non-recoverable pressure loss in the line between the protected equipment and a pressure relief "
            "valve at the valve's rated capacity, Δp = K·ρ·v²/2, as a percentage of the set pressure, compared "
            "with the 3 % limit used to avoid valve chatter."
        ),
        keywords=(
            "relief valve inlet pressure drop",
            "3 percent rule",
            "PSV inlet line loss",
            "safety valve chatter",
            "inlet piping pressure relief valve",
            "安全阀入口管压损",
            "3% 准则",
            "安全阀颤振",
        ),
        inputs=(
            Param(
                "set_pressure",
                "Set pressure of the valve, gauge.",
                unit="kPa",
                symbol="P_set",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_mass_flow",
                "Rated (stamped) capacity of the valve at its actual orifice area, not the required relieving "
                "rate. For a modulating pilot valve the required rate may be used.",
                unit="kg/h",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the fluid in the inlet line at relieving conditions (mechanical/P-401 for a gas). "
                "No default.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the inlet line.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance_coefficient",
                "Total resistance coefficient of the inlet line referred to its inside diameter: entrance "
                "(0.5 for a sharp-edged nozzle) plus f·L/D plus fittings and any block valve or rupture disc.",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_loss",
                "Allowable inlet loss as a percentage of the set pressure.",
                unit="percent",
                symbol="x_allow",
                default=3.0,
                default_reason="the 3 % limit of common practice (API 520 Part II)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("inlet_pressure_loss", "Non-recoverable loss in the inlet line.", "kPa", "Δp_in"),
            Output("loss_percent", "Loss as a percentage of the set pressure.", "percent", "x"),
            Output("allowable_pressure_loss", "Allowable loss.", "kPa", "Δp_allow"),
            Output("velocity", "Velocity in the inlet line.", "m/s", "v"),
            Output(
                "maximum_resistance_coefficient",
                "Largest total K that meets the limit at this flow and diameter.",
                "1",
                "K_max",
            ),
        ),
        formulas=(
            "v = W/(ρ·π·d²/4)",
            "Δp_in = K·ρ·v²/2",
            "x = 100·Δp_in/P_set",
            "K_max = K·Δp_allow/Δp_in",
        ),
        assumptions=(
            "Constant density along the inlet line.",
            "The flow is the rated capacity of the valve, which is larger than the required relieving rate.",
            "Only the non-recoverable loss counts; the static-to-velocity conversion is recovered at the valve.",
        ),
        limitations=(
            "Meeting the 3 % rule does not by itself guarantee stable operation; acoustic effects in long inlet "
            "lines are not covered.",
            "Where several valves share an inlet line, use the sum of their rated capacities in the common part.",
            "Not for two-phase or flashing flow in the inlet line.",
        ),
        sources=(INLET_RULE, LOSS),
        related=("mechanical/P-901", "mechanical/P-309", "mechanical/P-401", "mechanical/P-915"),
        formula=_formula,
    )
)
