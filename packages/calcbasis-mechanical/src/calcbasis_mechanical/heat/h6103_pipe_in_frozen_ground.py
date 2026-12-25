"""mechanical/H-6103 — thawed or frozen zone around a buried pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6103"


BULB = own(
    "Buried cylinder with a front between two conductivities",
    "Derived from Laplace's equation for the integral of the conductivity over the temperature, with the source and "
    "its image above the surface.",
)


def _formula(v, ctx):
    r, depth = v["pipe_diameter"] / 2000.0, v["depth"] / 1000.0
    outer = r + v["insulation_thickness"] / 1000.0
    tp, tg, ki = v["pipe_temperature"], v["ground_temperature"], v["insulation_conductivity"]
    if outer >= depth:
        raise scope_error(CALC_ID, "the pipe reaches the surface.", "The depth is that of its axis.")
    if v["insulation_thickness"] > 0.0 and ki is None:
        raise CalcError("missing_input", f"{CALC_ID}: insulation needs insulation_conductivity.", hint="Give it.")
    thawed, frozen = v["thawed_conductivity"], v["frozen_conductivity"]

    def theta(t):
        return t * (thawed if t > 0.0 else frozen)

    angle = math.acosh(depth / outer)
    shape = angle / (2.0 * math.pi)
    if outer > r:
        cover = math.log(outer / r) / (2.0 * math.pi * ki)
        push = tp / cover + theta(tg) / shape  # its sign is that of the surface temperature
        surface = push / (1.0 / cover + (thawed if push > 0.0 else frozen) / shape)
    else:
        surface = tp
    loss = (theta(surface) - theta(tg)) / shape
    out = {"heat_loss": loss, "surface_temperature": surface, "soil_shape": shape}
    if surface * tg < 0.0:
        beta = angle * theta(tg) / (theta(tg) - theta(surface))
        if beta < 1e-6:
            raise scope_error(
                CALC_ID, "the ground is so close to 0 °C that the zone has no end.", "It reaches as deep as the ground."
            )
        a = math.sqrt(depth**2 - outer**2)
        front, centre = a / math.sinh(beta), a / math.tanh(beta)
        out["front_radius"] = front
        out["front_depth"] = centre + front
        out["front_top"] = a * math.tanh(beta / 2.0)
        out["front_below"] = centre + front - depth - outer
        if tp > 0.0 and front > depth:
            ctx.warn(
                "wide_zone", "The thawed zone is larger than the depth of the pipe: insulate or lay it above ground."
            )
    if tp * tg < 0.0 and ki is not None:
        low, high = r, depth
        for _ in range(100):
            middle = (low + high) / 2.0
            if abs(tp) * ki * math.acosh(depth / middle) > abs(theta(tg)) * math.log(middle / r):
                low = middle
            else:
                high = middle
        out["needed_insulation"] = (high - r) * 1000.0
    elif tp * tg >= 0.0:
        ctx.warn("no_front", "Pipe and ground lie on the same side of 0 °C: there is no front.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Warm pipe in frozen ground: heat loss and thawed zone",
        version="1.0.0",
        summary=(
            "Steady heat loss of a warm pipe in permanently frozen ground and the size of the zone that it thaws, "
            "or the frozen zone around a cold pipe in thawed ground, with different conductivities on both sides "
            "of the front, and the insulation that keeps the ground as it is."
        ),
        keywords=(
            "thaw bulb around buried pipe",
            "pipe in permafrost heat loss",
            "frost bulb chilled pipeline",
            "thaw radius buried pipeline",
            "insulation to prevent thaw",
            "frozen ground pipe heat loss",
            "冻土中埋地管道",
            "融化圈",
            "多年冻土管道热损失",
            "冻结圈",
            "埋地管道融深",
            "冻土区管道保温厚度",
        ),
        inputs=(
            positive("pipe_diameter", "Outer diameter of the pipe under its insulation.", "mm", "d"),
            temperature("pipe_temperature", "Temperature of the pipe, close to that of the fluid.", "t_p"),
            Param(
                "ground_temperature",
                "Mean yearly temperature of the ground surface, not of the air.",
                unit="degC",
                symbol="t_g",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            positive("depth", "Depth of the axis of the pipe.", "mm", "H"),
            positive("thawed_conductivity", "Thermal conductivity of the thawed soil.", "W/(m*K)", "k_t"),
            positive("frozen_conductivity", "Thermal conductivity of the frozen soil.", "W/(m*K)", "k_f"),
            Param(
                "insulation_thickness",
                "Thickness of the insulation on the pipe.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=0.0,
                default_reason="bare pipe",
            ),
            positive(
                "insulation_conductivity",
                "Thermal conductivity of the insulation, wet as it will be.",
                "W/(m*K)",
                "k_i",
                required=False,
            ),
        ),
        outputs=(
            Output("heat_loss", "Heat loss per length; negative if the pipe takes up heat.", "W/m", "q"),
            Output("surface_temperature", "Temperature where pipe or insulation touches the soil.", "degC", "t_s"),
            Output("front_radius", "Radius of the round zone that is thawed or frozen by the pipe.", "m", "r_0"),
            Output("front_depth", "Depth of the lowest point of this zone.", "m", "z_0"),
            Output("front_top", "Depth of its highest point.", "m", "z_1"),
            Output("front_below", "How far it reaches below the pipe with its insulation.", "m", "x_0"),
            Output(
                "needed_insulation",
                "Thickness of insulation at which the soil at its surface just stays at 0 °C.",
                "mm",
                "s_0",
            ),
            Output("soil_shape", "Resistance of soil with a conductivity of 1 W/(m·K), times length.", "1", "F"),
        ),
        formulas=(
            "r_a = d/2 + s, F = arcosh(H/r_a)/(2·π), R_i = ln(2·r_a/d)/(2·π·k_i)",
            "θ(t) = k_t·t for t > 0 °C, θ(t) = k_f·t for t < 0 °C",
            "q = [θ(t_s) − θ(t_g)]/F = (t_p − t_s)/R_i",
            "β_0 = arcosh(H/r_a)·θ(t_g)/[θ(t_g) − θ(t_s)], a = (H² − r_a²)^(1/2)",
            "r_0 = a/sinh β_0, z_0 = a·coth β_0 + r_0, z_1 = a·coth β_0 − r_0, x_0 = z_0 − H − r_a",
            "s_0: |t_p|/R_i(s_0) = |θ(t_g)|/F(s_0)",
        ),
        assumptions=(
            "Steady state, as it is reached after many years; the surface keeps its mean yearly temperature.",
            "The soil is even on each side of the front, the water freezes at 0 °C, and water does not flow.",
            (
                "The lines of equal temperature around a pipe below a flat surface are circles; this stays true with "
                "two conductivities, since only the front at 0 °C changes the material."
            ),
        ),
        limitations=(
            (
                "In the first years the zone is much smaller, because the ice has to melt: this is the final size, on "
                "the safe side."
            ),
            (
                "Close to the surface the soil thaws and freezes every year; that layer is in mechanical/H-2204 and "
                "adds to the zone."
            ),
            (
                "Thawed ground with much ice settles and can break the pipe. The size of the zone says nothing about "
                "that."
            ),
            "Salt lowers the freezing point; clay holds unfrozen water below 0 °C.",
        ),
        sources=(BULB,),
        related=(
            "mechanical/P-812",
            "mechanical/H-1201",
            "mechanical/H-2204",
            "mechanical/H-2104",
            "mechanical/H-6205",
        ),
        formula=_formula,
    )
)
