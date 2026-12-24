"""mechanical/R-9004 — Pressures in concrete silos with their factors (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9004"
# Table 4.2.5-2: grain and other goods
BOTTOM = {"concrete_hopper": (1.0, 1.4), "steel_hopper": (1.3, 2.0), "flat": (1.3, 1.4), "filled": (1.0, 1.0)}


def _heap(depth: float, ratio: float, phi: float, beta: float) -> tuple[float, float, float]:
    """Pressure factor, its reduction and the angle of the slip plane from the wall, appendix C.2."""
    top = math.tan(beta)
    psi = phi - beta
    turned = -math.tan(psi) + math.sqrt((math.tan(psi) + 1.0 / math.tan(psi)) * (math.tan(psi) + top))
    slip = math.atan(turned) - beta
    if 1.0 / math.tan(slip) >= 2.0 * ratio + top:  # the slip plane ends on the slope of the heap
        factor = math.cos(phi) ** 2 / (1.0 + math.sqrt(math.sin(phi) * math.sin(psi) / math.cos(beta))) ** 2
        return factor, 1.0 - (2.0 * ratio + top) * math.tan(slip) / 3.0, slip
    inner = 2.0 * (1.0 + math.cos(2.0 * phi) + math.sin(2.0 * phi) * (top + 6.0 * ratio))
    cot = -1.0 / math.tan(phi) + math.sqrt(inner) / math.sin(2.0 * phi)
    slip = math.atan(1.0 / cot)
    return (6.0 * ratio + top - cot) / (12.0 * ratio**2) / math.tan(slip + phi), 1.0, slip


def _formula(v, ctx):
    height, unit, mu = v["height"], v["unit_weight"], v["wall_friction"]
    phi = math.radians(v["friction_angle"])
    depth = height if v["depth"] is None else v["depth"]
    if depth > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: depth is below the bottom of the goods.",
            hint="depth goes from the top of the goods down to height.",
        )
    k = math.tan(math.pi / 4.0 - phi / 2.0) ** 2
    plan, wide, other = v["plan"], v["width"], v["length"]
    if plan == "rectangle":
        if other is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a rectangle needs length.", hint="Enter the longer inner side in m."
            )
        if other < wide:
            raise CalcError("invalid_value", f"{CALC_ID}: length is the longer side.", hint="Swap width and length.")
        hydraulic = wide * other / (2.0 * (wide + other))
    else:
        hydraulic = wide / 4.0
    ratio = height / wide
    deep = ratio >= 1.5 * (1.0 - 1e-9)
    both = not deep and ratio > (1.0 if plan == "round" else 0.4)
    quiet = v["inner_cell"] == "yes" or plan == "rectangle" and other <= 4.0
    side = 1.0
    if not quiet:
        side = 1.0 + min(3.0 * depth / height, 1.0)
        if ratio > 3.0:
            side *= 1.1
        if v["flow"] == "poor":
            side *= 0.9
    side *= v["device_side"]
    down = (1.0 if quiet else BOTTOM[v["bottom"]][0 if v["goods"] == "grain" else 1]) * v["device_bottom"]

    def fill(s):
        return 1.0 - math.exp(-mu * k * s / hydraulic)

    plain = unit * hydraulic * fill(depth) / mu
    result = {"side_ratio": k, "height_ratio": ratio, "hydraulic_radius": hydraulic}
    low = k * unit * depth
    if v["heap_angle"] is not None:
        beta = math.radians(v["heap_angle"])
        if plan != "round" or deep:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the heap above the wall is for round silos lower than 1.5 times their width.",
                hint="Leave heap_angle out, and measure depth from the centre of the heap.",
            )
        if beta >= phi * (1.0 - 1e-9):
            raise CalcError("invalid_value", f"{CALC_ID}: heap_angle must be below friction_angle.", hint="See C.2.4.")
        factor, less, slip = _heap(height, ratio, phi, beta)
        low = factor * less * unit * depth
        result.update({"heap_factor": factor * less, "slip_angle": math.degrees(slip)})
    if deep or both:
        janssen = side * plain
        result.update({"janssen_pressure": plain, "side_factor": side})
    if deep:
        wall = janssen
        base = min(down * unit * hydraulic * fill(height) / (mu * k), unit * height)
        result["bottom_factor"] = down
        result["wall_friction_force"] = hydraulic * unit * (depth - hydraulic * fill(depth) / (mu * k))
    else:
        wall = max(low, janssen) if both else low
        base = unit * height
    result.update({"wall_pressure": wall, "bottom_pressure": base})
    if v["hopper_slope"] is not None:
        slope = math.radians(v["hopper_slope"])
        result["hopper_pressure"] = (math.cos(slope) ** 2 + k * math.sin(slope) ** 2) * base
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pressures in concrete silos with their factors (GB 50077)",
        version="1.0.0",
        summary="Side pressure on the wall, load on the bottom and wall friction of stored goods in deep silos, low silos and large round silos with a heap above the wall, with the factors for emptying of GB 50077.",
        keywords=(
            "silo pressure",
            "Janssen",
            "deep silo",
            "squat silo",
            "hopper pressure",
            "discharge factor",
            "筒仓",
            "贮料压力",
            "深仓",
            "浅仓",
            "修正系数",
            "漏斗压力",
            "大型圆形浅仓",
            "GB 50077",
        ),
        inputs=(
            Param(
                "plan",
                "Plan of the cell.",
                kind="choice",
                choices=("round", "rectangle"),
                default="round",
                default_reason="the usual silo",
            ),
            positive("width", "Inner diameter, or the shorter inner side.", "m", "d_n"),
            positive("length", "Longer inner side of a rectangle.", "m", "a_n", False),
            positive(
                "height",
                "Height of the goods: from the top of the hopper or the bottom to the top of the goods, or to the centre of the cone on top.",
                "m",
                "h_n",
            ),
            not_negative("depth", "Depth below the top of the goods. The bottom if left out.", "m", "s", False),
            positive("unit_weight", "Unit weight of the stored goods.", "kN/m**3", "γ"),
            Param(
                "friction_angle",
                "Angle of inner friction of the goods.",
                unit="deg",
                symbol="φ",
                hard_min=5.0,
                hard_max=60.0,
            ),
            Param(
                "wall_friction",
                "Friction factor of the goods on the wall.",
                unit="1",
                symbol="μ",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "goods",
                "Kind of the goods.",
                kind="choice",
                choices=("grain", "other"),
                default="other",
                default_reason="cement, coal and ore",
            ),
            Param(
                "flow",
                "poor: goods that do not flow well.",
                kind="choice",
                choices=("normal", "poor"),
                default="normal",
                default_reason="goods that flow well",
            ),
            Param(
                "bottom",
                "Bottom of the cell. filled: a flat bottom with a filling of more than 1.5 m that forms the hopper.",
                kind="choice",
                choices=("concrete_hopper", "steel_hopper", "flat", "filled"),
                default="concrete_hopper",
                default_reason="the usual bottom",
            ),
            Param(
                "inner_cell",
                "yes: a cell inside a group of cells, or the space between round cells.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a single silo or an outer cell",
            ),
            Param(
                "device_side",
                "Factor of the side pressure for special devices that help the flow, 1.1 to 1.4.",
                unit="1",
                symbol="k_h",
                default=1.0,
                default_reason="no such device",
                hard_min=1.0,
                hard_max=1.4,
            ),
            Param(
                "device_bottom",
                "Factor of the bottom pressure for such devices, 1.1 to 1.2.",
                unit="1",
                symbol="k_v",
                default=1.0,
                default_reason="no such device",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param(
                "heap_angle",
                "Slope of the heap above the top of the wall, for large low round silos. height is then the height of the goods at the wall.",
                unit="deg",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_max=59.0,
            ),
            Param(
                "hopper_slope",
                "Slope of the hopper wall from the horizontal.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=10.0,
                hard_max=85.0,
            ),
        ),
        outputs=(
            Output("wall_pressure", "Pressure on the wall at this depth, characteristic value.", "kPa", "p_h"),
            Output("bottom_pressure", "Pressure on the bottom or on the top of the hopper.", "kPa", "p_v"),
            Output("hopper_pressure", "Pressure at right angles to the hopper wall, at its top.", "kPa", "p_n"),
            Output(
                "wall_friction_force", "Friction on the wall above this depth, per metre of its length.", "kN/m", "p_f"
            ),
            Output("janssen_pressure", "Side pressure of the goods at rest, without a factor.", "kPa", "p_J"),
            Output("side_factor", "Factor of the side pressure.", "1", "C_h"),
            Output("bottom_factor", "Factor of the bottom pressure.", "1", "C_v"),
            Output("side_ratio", "Side pressure over vertical pressure.", "1", "k"),
            Output("height_ratio", "Height over width.", "1", "δ"),
            Output("hydraulic_radius", "Area over perimeter of the cell.", "m", "ρ"),
            Output("heap_factor", "Pressure factor with the heap.", "1", "λ_k"),
            Output("slip_angle", "Angle between the wall and the slip plane.", "deg", "θ"),
        ),
        formulas=(
            "Deep, h_n/d_n ≥ 1.5: p_h = C_h·γ·ρ·(1 − e^(−μ·k·s/ρ))/μ, k = tan²(45° − φ/2)",
            "p_v = C_v·γ·ρ·(1 − e^(−μ·k·h_n/ρ))/(μ·k) ≤ γ·h_n",
            "p_f = ρ·[γ·s − γ·ρ·(1 − e^(−μ·k·s/ρ))/(μ·k)]",
            "Low: p_h = k·γ·s, p_v = γ·h_n; between 1.0 (rectangle 0.4) and 1.5 the larger p_h of both",
            "C_h = 1 at the top, 2 below h_n/3, straight between; ×1.1 for h_n/d_n > 3; ×0.9 for poor flow",
            "ρ = d_n/4, or a_n·b_n/(2·(a_n + b_n))",
            "p_n = (cos²(α) + k·sin²(α))·p_v",
            "Heap: p_h = λ_k·γ·s with λ_k from C.2.1 or C.2.4 for the slip plane at the angle θ",
        ),
        assumptions=("The goods are emptied through the middle, or less than a tenth of the width beside it.",),
        limitations=(
            SCOPE_SILO,
            "Goods that flow out at one side need the rules for eccentric emptying (4.2.2, appendix B).",
            "Take the values of the goods from tests or from the process engineer (4.2.1).",
            "For the space between round cells enter the side of a square of the same area as width and length, with inner_cell yes.",
            "With a heap and δ near 1 the formula of C.2.4 lies up to 7 % above a search over all slip planes. The value of the code is given.",
            "Heat, air pressure and the shock of trucks that tip into the silo are not included.",
        ),
        sources=(gb50077("4.2.2 to 4.2.8, appendices C and D", "Pressures of the goods and their factors."),),
        related=(
            "mechanical/L-1304",
            "mechanical/R-9001",
            "mechanical/R-9002",
        ),
        formula=_formula,
    )
)
