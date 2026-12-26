"""mechanical/H-5112 — reflective insulation: air spaces bounded by foil."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature
from ._radiation import SIGMA, ZERO, emissivity

CALC_ID = "mechanical/H-5112"

NBS_AIRSPACES = Source(
    title="Thermal resistance of airspaces and fibrous insulations bounded by reflective surfaces, Building Materials "
    "and Structures Report 151",
    publisher="H. E. Robinson, L. A. Cosgrove and F. J. Powell, National Bureau of Standards",
    year=1957,
    license_status="method_cited",
    section="Section 4.2, table 2 and appendix, equations 1 to 4, figure 6",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/BMS/nbsbuildingmaterialsstructures151.pdf",
    note="Read for the method and for the five curves of figure 6, which were measured off the page; the worked "
    "example and the calculated resistances of table 2 are used as verification cases.",
)

FOIL_TESTS = Source(
    title="Thermal resistance of reflective insulations installed in a simulated wall cavity",
    publisher="D. W. Yarbrough and S. G. Kim, Tennessee Technological University",
    year=1982,
    license_status="method_cited",
    section="Conference on thermal performance of the exterior envelopes of buildings II, session II, paper 7",
    url="https://web.ornl.gov/sci/buildings/conf-archive/1982%20B2%20papers/011.pdf",
    note="Read for the comparison of calculated and measured resistances of foil products.",
)

BTU = 5.678263  # W/(m²·K) in one Btu/(h·ft²·°F)
INCH = 25.4  # mm
# Figure 6: h_c·s at 50 °F mean temperature in Btu·in/(h·ft²·°F) against Δt·s³ in °F·in³.
GRID = (1, 1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 40, 60, 80, 100, 150, 200, 300, 400, 600, 800, 1000, 1500, 2000)
GRID = (*(float(x) for x in GRID), 3000.0, 4000.0)
CURVES = {
    "up": (
        *(0.246, 0.246, 0.246, 0.276, 0.301, 0.322, 0.341, 0.370, 0.397, 0.444, 0.481, 0.539, 0.584, 0.654),
        *(0.708, 0.756, 0.847, 0.921, 1.032, 1.121, 1.258, 1.364, 1.454, 1.629, 1.765, 1.978, 2.146),
    ),
    "up_45": (
        *(0.180, 0.187, 0.193, 0.208, 0.225, 0.244, 0.265, 0.297, 0.323, 0.370, 0.406, 0.461, 0.503, 0.568),
        *(0.619, 0.660, 0.745, 0.816, 0.924, 1.010, 1.143, 1.246, 1.334, 1.504, 1.639, 1.854, 2.028),
    ),
    "horizontal": (
        *(0.175, 0.175, 0.175, 0.176, 0.180, 0.185, 0.191, 0.205, 0.218, 0.251, 0.283, 0.337, 0.378, 0.442),
        *(0.490, 0.530, 0.610, 0.670, 0.767, 0.842, 0.957, 1.045, 1.116, 1.256, 1.365, 1.532, 1.666),
    ),
    "down_45": (
        *(0.175, 0.175, 0.175, 0.175, 0.176, 0.177, 0.180, 0.185, 0.191, 0.203, 0.214, 0.237, 0.262, 0.305),
        *(0.340, 0.371, 0.435, 0.486, 0.564, 0.622, 0.706, 0.772, 0.825, 0.928, 1.007, 1.130, 1.227),
    ),
    "down": (
        *(0.175, 0.175, 0.175, 0.175, 0.175, 0.175, 0.175, 0.176, 0.178, 0.180, 0.182, 0.185, 0.187, 0.192),
        *(0.195, 0.197, 0.203, 0.209, 0.217, 0.224, 0.235, 0.244, 0.253, 0.273, 0.289, 0.317, 0.340),
    ),
}
DEEPEST = 90.0  # mm; the tests ended at 3 3/8 in
SPACES = ("warm", "cold")


class Space(NamedTuple):
    gap: float  # mm
    emittance: float  # effective


class State(NamedTuple):
    resistance: float
    convection: float
    radiation: float
    group: float  # Δt·s³ in °F·in³
    mean: float


def curve(direction: str, group: float) -> float:
    """h_c·s at 50 °F, straight between the readings on the logarithmic paper of the figure."""
    values = CURVES[direction]
    if group <= GRID[0]:
        return values[0]
    for x1, x2, y1, y2 in zip(GRID, GRID[1:], values, values[1:], strict=False):
        if group <= x2:
            return y1 * (y2 / y1) ** (math.log(group / x1) / math.log(x2 / x1))
    return values[-1]


def slope(value: float) -> float:
    """Change of h_c per °F of mean temperature above 50 °F, equations 4a and 4b; none between the two."""
    if value <= 0.21:
        return 0.0017 * min(1.0, (0.21 - value) / 0.01)
    return -0.001 * min(1.0, max(0.0, (value - 0.29) / 0.01))


def space_state(direction: str, space: Space, warm: float, cold: float) -> State:
    inches, mean = space.gap / INCH, (warm + cold) / 2.0
    group = 1.8 * max(warm - cold, 0.0) * inches**3
    value = curve(direction, group)
    convection = value / inches * (1.0 + slope(value) * (1.8 * mean + 32.0 - 50.0)) * BTU
    radiation = 4.0 * SIGMA * (mean + ZERO) ** 3 * space.emittance
    return State(1.0 / (convection + radiation), convection, radiation, group, mean)


def _spaces(v) -> dict[str, Space]:
    out = {}
    for side in SPACES:
        gap, outer, inner = (v[f"{side}_{name}"] for name in ("gap", "surface_emissivity", "foil_emissivity"))
        if gap is None:
            continue
        if gap > DEEPEST:
            raise scope_error(
                CALC_ID,
                f"The {side} air space of {gap:.0f} mm is deeper than the {DEEPEST:.0f} mm the tests cover.",
                "Divide it with another foil, or see mechanical/H-3204.",
            )
        out[side] = Space(gap, 1.0 / (1.0 / outer + 1.0 / inner - 1.0))
    if not out:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no air space is given.",
            hint="Give warm_gap, cold_gap or both.",
        )
    return out


def _balance(direction: str, spaces: dict[str, Space], solid: float, hot: float, cold: float) -> dict[str, State]:
    """Resistances of the spaces that agree with the temperature differences they cause."""
    r = dict.fromkeys(spaces, 0.3)
    step, states = 0.5, {}
    for n in range(1, 3001):
        flux = (hot - cold) / (solid + sum(r.values()))
        edges = {"warm": (hot, hot - flux * r.get("warm", 0.0)), "cold": (cold + flux * r.get("cold", 0.0), cold)}
        states = {side: space_state(direction, space, *edges[side]) for side, space in spaces.items()}
        if all(abs(states[side].resistance / r[side] - 1.0) < 1e-12 for side in spaces):
            break
        r = {side: r[side] + step * (states[side].resistance - r[side]) for side in spaces}
        if n % 500 == 0:
            step /= 2.0
    return states


def _formula(v, ctx):
    hot, cold, direction = v["warm_temperature"], v["cold_temperature"], v["heat_flow"]
    if not hot > cold:
        raise scope_error(CALC_ID, "The warm side is not warmer than the cold side.", "Swap the two temperatures.")
    if cold < -60.0 or hot > 100.0:
        raise scope_error(
            CALC_ID, "A temperature lies outside -60 to 100 °C.", "Take mechanical/H-3204 for hot or very cold gaps."
        )
    spaces = _spaces(v)
    solid = v["insulation_resistance"]
    states = _balance(direction, spaces, solid, hot, cold)
    if any(s.group > GRID[-1] for s in states.values()):
        raise scope_error(
            CALC_ID,
            "The temperature difference times the cube of the depth is beyond the measured curves.",
            "Divide the space with another foil.",
        )
    if any(s.group < 4.0 for s in states.values()):
        ctx.warn("curve_end", "A space lies on the dashed end of the measured curves, where the air is almost still.")
    if any(not -8.5 <= s.mean <= 44.5 for s in states.values()):
        ctx.warn("mean_temperature", "The mean temperature of a space lies outside the -8 to 44 °C of the tests.")
    if any(s.gap < 15.8 for s in spaces.values()):
        ctx.warn("thin_space", "A space is thinner than the 16 mm of the tests.")
    total = solid + sum(s.resistance for s in states.values())
    flux = (hot - cold) / total
    out = {"resistance": total, "conductance": 1.0 / total, "heat_flux": flux}
    for side, state in states.items():
        out[f"{side}_space_resistance"] = state.resistance
        out[f"{side}_convection"] = state.convection
        out[f"{side}_radiation"] = state.radiation
        out[f"{side}_emittance"] = spaces[side].emittance
        out[f"{side}_difference"] = flux * state.resistance
    return out


def _surface(name: str, description: str, symbol: str, default: float, reason: str) -> Param:
    return emissivity(name, description, symbol, default=default, default_reason=reason)


register(
    Calculation(
        id=CALC_ID,
        name="Reflective insulation: air spaces with foil in walls, floors and roofs",
        version="1.0.0",
        summary=(
            "Thermal resistance of one or two air spaces with aluminium foil or other reflective surfaces in a wall, "
            "floor or roof, with or without insulation between them, for heat flow up, down, sideways and at 45°, "
            "from curves measured in a hot box."
        ),
        keywords=(
            "reflective insulation R-value",
            "aluminium foil air space resistance",
            "radiant barrier",
            "low emissivity air cavity",
            "foil faced insulation air gap",
            "reflective foil wall cavity",
            "反射型绝热",
            "铝箔空气层热阻",
            "反射隔热膜",
            "低辐射空气间层",
            "铝箔保温",
            "辐射屏障",
        ),
        inputs=(
            Param(
                "heat_flow",
                "Direction of the heat flow: horizontal through walls, up through a ceiling in winter, down through "
                "a floor or a roof in summer, or at 45°.",
                kind="choice",
                choices=tuple(CURVES),
            ),
            temperature("warm_temperature", "Temperature of the surface on the warm side.", "t_1"),
            temperature("cold_temperature", "Temperature of the surface on the cold side.", "t_2"),
            positive("warm_gap", "Depth of the air space on the warm side.", "mm", "s_1", required=False),
            positive("cold_gap", "Depth of the air space on the cold side.", "mm", "s_2", required=False),
            Param(
                "insulation_resistance",
                "Resistance of what separates or adjoins the spaces; 0 for a mere foil.",
                unit="m**2*K/W",
                symbol="R_i",
                hard_min=0.0,
                default=0.0,
                default_reason="a foil alone",
            ),
            _surface(
                "warm_foil_emissivity",
                "Emissivity of the foil or insulation facing the warm space.",
                "ε_1",
                0.05,
                "clean aluminium foil",
            ),
            _surface(
                "warm_surface_emissivity",
                "Emissivity of the surface on the warm side.",
                "ε_a",
                0.9,
                "ordinary building materials",
            ),
            _surface(
                "cold_foil_emissivity",
                "Emissivity of the foil or insulation facing the cold space.",
                "ε_2",
                0.05,
                "clean aluminium foil",
            ),
            _surface(
                "cold_surface_emissivity",
                "Emissivity of the surface on the cold side.",
                "ε_b",
                0.9,
                "ordinary building materials",
            ),
        ),
        outputs=(
            Output("resistance", "Resistance from surface to surface.", "m**2*K/W", "R"),
            Output("conductance", "Its reciprocal.", "W/(m**2*K)", "C"),
            Output("heat_flux", "Heat flux.", "W/m**2", "q"),
            Output("warm_space_resistance", "Resistance of the warm space.", "m**2*K/W", "R_1"),
            Output("cold_space_resistance", "Resistance of the cold space.", "m**2*K/W", "R_2"),
            Output("warm_difference", "Temperature difference across the warm space.", "delta_degC", "Δt_1"),
            Output("cold_difference", "Temperature difference across the cold space.", "delta_degC", "Δt_2"),
            Output("warm_convection", "Convection and conduction in the warm space.", "W/(m**2*K)", "h_c1"),
            Output("cold_convection", "Convection and conduction in the cold space.", "W/(m**2*K)", "h_c2"),
            Output("warm_radiation", "Radiation in the warm space.", "W/(m**2*K)", "h_r1"),
            Output("cold_radiation", "Radiation in the cold space.", "W/(m**2*K)", "h_r2"),
            Output("warm_emittance", "Effective emittance of the warm space.", "1", "E_1"),
            Output("cold_emittance", "Effective emittance of the cold space.", "1", "E_2"),
        ),
        formulas=(
            "E = 1/(1/ε_a + 1/ε_1 − 1) for the warm space, in the same way for the cold one",
            "h_r = 4·σ·E·T_m³, T_m = mean absolute temperature of the space",
            "(h_c·s)₅₀ = curve of the direction of heat flow at Δt·s³ (figure 6 of the report)",
            "h_c = (h_c)₅₀·[1 + a·(t_m − 10 °C)]; a = −0.0018/K where (h_c·s)₅₀ > 0.0433 W/(m·K), a = +0.0031/K where "
            "it is below 0.0288 W/(m·K), and a = 0 between",
            "R_1 = 1/(h_c1 + h_r1), R_2 = 1/(h_c2 + h_r2)",
            "R = R_1 + R_i + R_2, q = (t_1 − t_2)/R, Δt_1 = q·R_1, Δt_2 = q·R_2",
        ),
        assumptions=(
            "Each space has an even depth, smooth surfaces and no leaks to the outside or to the other space.",
            "The temperature differences of the spaces and their resistances are found together.",
            "Where the report gives no temperature factor, none is used, and the factor fades in over a few percent.",
        ),
        limitations=(
            "The curves come from spaces of 16 to 86 mm depth and 1.5 m length at mean temperatures of -8 to 44 °C.",
            "Dew or dust on the foil destroys the effect: a wet film has an emissivity of 0.9 or more. In the tests "
            "4 to 14 % of wet area explained losses of up to 31 % of the resistance of a space.",
            "Studs, joists and gaps at the edges are not counted; see mechanical/H-1005 for them.",
            "For two products of several foils this way of calculating gave 16 to 68 % more than was measured (Yarbrough "
            "and Kim): sagging foils and leaks between the spaces count.",
        ),
        sources=(NBS_AIRSPACES, FOIL_TESTS),
        related=("mechanical/H-3204", "mechanical/H-7001", "mechanical/H-7206", "mechanical/H-5108"),
        formula=_formula,
    )
)
