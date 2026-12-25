"""mechanical/H-5101 — heat loss of an insulated vessel with heads and supports."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._insulation import AMBIENT, CONDUCTIVITY, COVER, SURFACE, THICKNESS

CALC_ID = "mechanical/H-5101"


def _missing(text, hint):
    return CalcError("missing_input", f"{CALC_ID}: {text}", hint=hint)


def _head_area(shape, radius, depth):
    if shape == "flat":
        return math.pi * radius**2
    if shape == "hemispherical":
        return 2.0 * math.pi * radius**2
    e = math.sqrt(1.0 - (depth / radius) ** 2)
    return math.pi * radius**2 * (1.0 + (1.0 - e * e) / e * math.atanh(e))


def _formula(v, ctx):
    drop = v["wall_temperature"] - v["ambient_temperature"]
    if drop == 0.0:
        raise scope_error(CALC_ID, "wall and air have the same temperature.", "Check the temperatures.")
    if v["bare_area"] and v["bare_coefficient"] is None:
        raise _missing("bare parts need bare_coefficient.", "Take it from mechanical/H-4008.")
    radius, s, k, h = v["diameter"] / 2000.0, v["insulation_thickness"] / 1000.0, v["conductivity"], v["coefficient"]
    outer = radius + s
    side = 2.0 * math.pi * outer * v["length"] / 1000.0
    shell = drop * side / (outer * math.log(outer / radius) / k + 1.0 / h)
    grown = 0.0 if v["head"] == "flat" else s
    bare = _head_area(v["head"], radius, radius / 2.0)
    clad = _head_area(v["head"], radius + grown, radius / 2.0 + grown)
    heads = 2.0 * drop / (s / (k * math.sqrt(bare * clad)) + 1.0 / (h * clad))
    open_parts = (v["bare_coefficient"] or 0.0) * v["bare_area"] * drop
    supports = v["support_conductance"] * drop
    total = shell + heads + open_parts + supports
    share = (open_parts + supports) / total
    if share > 0.3:
        ctx.warn("bridges", "Bare parts and supports lose more than 30 %: insulate them before adding thickness.")
    return {
        "total_loss": total / 1000.0,
        "shell_loss": shell / 1000.0,
        "heads_loss": heads / 1000.0,
        "bare_loss": open_parts / 1000.0,
        "support_loss": supports / 1000.0,
        "bridge_share": share,
        "surface_temperature": v["ambient_temperature"] + shell / (h * side),
        "insulated_area": side + 2.0 * clad,
        "uninsulated_ratio": total / (shell + heads),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss of an insulated vessel: shell, heads, supports and bare parts",
        version="1.0.0",
        summary=(
            "Heat lost or gained by an insulated vessel or tank with two heads, with the share of supports, "
            "nozzles and other bare parts, and the surface temperature of the insulation: heated and refrigerated "
            "vessels, reactors, hot water stores."
        ),
        keywords=(
            "heat loss insulated vessel",
            "vessel insulation heat loss heads",
            "heat loss reactor insulated",
            "support heat leak vessel",
            "insulated tank heat gain",
            "容器保温散热量",
            "设备保温热损失",
            "封头散热",
            "反应釜散热",
            "支座热桥散热",
        ),
        inputs=(
            positive("diameter", "Outer diameter of the bare shell.", "mm", "D"),
            positive("length", "Length of the cylindrical shell.", "mm", "L"),
            Param("head", "Shape of both heads.", kind="choice", choices=("flat", "ellipsoidal", "hemispherical")),
            THICKNESS,
            CONDUCTIVITY,
            SURFACE,
            temperature("wall_temperature", "Temperature of the vessel wall.", "t_w"),
            AMBIENT,
            Param(
                "bare_area",
                "Area of flanges, nozzles, manholes and other parts without insulation.",
                unit="m**2",
                symbol="A_b",
                hard_min=0.0,
                default=0.0,
                default_reason="everything insulated",
            ),
            coefficient(
                "bare_coefficient",
                "Surface coefficient of the bare parts, larger than that of the insulation when they are hot.",
                "h_b",
                required=False,
            ),
            Param(
                "support_conductance",
                "Heat flow through all supports per kelvin between vessel and surroundings.",
                unit="W/K",
                symbol="G_s",
                hard_min=0.0,
                default=0.0,
                default_reason="supports left out",
            ),
        ),
        outputs=(
            Output("total_loss", "Heat flow from the vessel; negative when it takes up heat.", "kW", "Q"),
            Output("shell_loss", "Through the insulated shell.", "kW", "Q_1"),
            Output("heads_loss", "Through both insulated heads.", "kW", "Q_2"),
            Output("bare_loss", "From the bare parts.", "kW", "Q_b"),
            Output("support_loss", "Through the supports.", "kW", "Q_s"),
            Output("bridge_share", "Share of bare parts and supports.", "1", "x_b"),
            Output("surface_temperature", "Surface temperature of the insulation on the shell.", "degC", "t_s"),
            Output("insulated_area", "Outer area of the insulation.", "m**2", "A_o"),
            Output("uninsulated_ratio", "Loss over that of the insulated parts alone.", "1", "x_Q"),
        ),
        formulas=(
            "Q_1 = π·L·(t_w − t_a)/(ln(D_o/D)/(2·k) + 1/(h·D_o)), D_o = D + 2·s",
            (
                "Q_2 = 2·(t_w − t_a)/(s/(k·√(A_i·A_e)) + 1/(h·A_e)), A_i and A_e: area of one head without and with "
                "insulation"
            ),
            (
                "A = π·a²·(1 + (1 − e²)/e·artanh e), e² = 1 − c²/a²; ellipsoidal head: a = D/2, c = D/4, with "
                "insulation a + s, c + s; hemisphere A = 2·π·a²; flat A = π·a², not enlarged by the insulation"
            ),
            "Q_b = h_b·A_b·(t_w − t_a), Q_s = G_s·(t_w − t_a)",
            "Q = Q_1 + Q_2 + Q_b + Q_s, x_b = (Q_b + Q_s)/Q, x_Q = Q/(Q_1 + Q_2), t_s = t_a + Q_1/(h·π·D_o·L)",
        ),
        assumptions=(
            "The whole wall has one temperature, and the insulation is equally thick everywhere.",
            "Heat through a head follows the geometric mean of its two areas, which is exact for a hemisphere.",
        ),
        limitations=(
            ("A vessel standing on the ground loses heat through its bottom in another way: see mechanical/V-9607."),
            (
                "The coefficient of the bare parts is an input: at high temperature radiation makes it several times "
                "that of the insulation."
            ),
        ),
        sources=(COVER,),
        related=(
            "mechanical/H-5103",
            "mechanical/H-5113",
            "mechanical/V-9607",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
