"""mechanical/H-4206 — heat radiation of a pool fire."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/H-4206"


NISTIR = Source(
    title="Thermal radiation from large pool fires, NISTIR 6546",
    publisher="K. B. McGrattan, H. R. Baum and A. Hamins, National Institute of Standards and Technology",
    year=2000,
    license_status="public_domain",
    section="Sections 3 to 5, equations 1 to 12, tables 3 and 4, problems 1 to 4",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6546.pdf",
    note="Read for the emissive power, the flame height, the radiated share, the treatment of walls and long pools, "
    "the point source for gas and the limits. Burning rates of 33 liquids are in its table 1.",
)
FACES = own(
    "View factor of an upright cylinder and an upright plate from a point at the foot",
    "Derived by integration over the visible surface; the values agree with tables 3 and 4 of the report.",
)


def _cylinder(s: float, h: float, d: float) -> float:
    """Largest view factor of a cylinder of height h and diameter d, s from its edge."""
    a, b = h / (d / 2.0), (s + d / 2.0) / (d / 2.0)
    root = math.sqrt((b - 1.0) / (b + 1.0))
    p, q = (1.0 + b) ** 2 + a * a, (1.0 - b) ** 2 + a * a
    arc = math.atan(math.sqrt(p / q) * root)
    upright = math.atan(a / math.sqrt(b * b - 1.0)) / b + a * (
        (p - 2.0 * b) / (b * math.sqrt(p * q)) * arc - math.atan(root) / b
    )
    level = math.atan(1.0 / root) - (b * b - 1.0 + a * a) / math.sqrt(p * q) * arc
    return math.hypot(upright, level) / math.pi


def _plate(s: float, h: float, w: float) -> float:
    """Largest view factor of a plate of height h and width w, s in front of its middle."""
    x, y = w / 2.0 / s, h / s
    p, q = math.hypot(1.0, x), math.hypot(1.0, y)
    upright = x / p * math.atan(y / p) + y / q * math.atan(x / q)
    level = math.atan(x) - math.atan(x / q) / q
    return math.hypot(upright, level) / math.pi


def _shifted(s: float, h: float, w: float, shift: float) -> float:
    """Equation 12 of the report for a target beside the middle of the plate."""
    if shift == 0.0:
        return _plate(s, h, w)
    far, near = 2.0 * shift + w, 2.0 * shift - w
    if near > 0.0:
        return (_plate(s, h, far) - _plate(s, h, near)) / 2.0
    return (_plate(s, h, far) + (_plate(s, h, -near) if near < 0.0 else 0.0)) / 2.0


def _formula(v, ctx):
    s, wall = v["distance"], v["barrier_height"]
    limits = {"structure_distance": v["structure_limit"], "people_distance": v["people_limit"]}
    needs = {
        "round": ("diameter", "heat_per_area"),
        "rectangle": ("width", "depth", "heat_per_area"),
        "gas": ("gas_heat_release",),
    }
    names = needs[v["fire"]]
    if any(v[n] is None for n in names):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a {v['fire']} fire needs {' and '.join(names)}.", hint="Give them."
        )
    if v["fire"] == "gas":
        if wall > 0.0:
            raise scope_error(CALC_ID, "the report does not count on walls for gas fires.", "Leave the wall out.")
        strength = 0.20 * v["gas_heat_release"] * 1000.0 / (4.0 * math.pi)
        flux = strength / s**2
        out = {"heat_flux": flux, "radiated_share": 0.20, **{n: math.sqrt(strength / x) for n, x in limits.items()}}
    else:
        if v["fire"] == "round":
            d, long = v["diameter"], False
        else:
            w, b = v["width"], v["depth"]
            d, long = math.sqrt(4.0 * w * b / math.pi), max(w, b) > 2.5 * min(w, b)
        power = 50.0 if wall > 0.0 else 100.0
        size = min(d, 20.0)
        share = 0.35 * math.exp(-0.05 * size)
        flame = share * size * v["heat_per_area"] / (4.0 * power) - wall
        if flame <= 0.0:
            raise scope_error(
                CALC_ID, "the wall is higher than the bright part of the flame.", "The method gives no value."
            )

        def factor(x):
            return _shifted(x, flame, v["width"], v["offset"]) if long else _cylinder(x, flame, d)

        def reach(limit):
            low, high = 1e-4 * d, 1e4 * d
            if factor(low) * power <= limit:
                return 0.0
            for _ in range(80):
                middle = math.sqrt(low * high)
                low, high = (middle, high) if factor(middle) * power > limit else (low, middle)
            return high

        if s > 1e4 * d:
            raise scope_error(CALC_ID, "the target is more than 10 000 diameters away.", "No radiation is left there.")
        if v["offset"] > 0.0 and not long:
            ctx.warn("offset_unused", "The offset is used only for long rectangles; the pool is taken as round.")
        flux = factor(s) * power
        out = {
            "heat_flux": flux,
            "view_factor": factor(s),
            "flame_height": flame,
            "emissive_power": power,
            "radiated_share": share,
            "equivalent_diameter": d,
            **({} if v["offset"] > 0.0 and long else {n: reach(x) for n, x in limits.items()}),
        }
        if wall > 0.0:
            ctx.warn("wall_effect", "The wall has to stand the fire and hide the whole width of the pool.")
    if flux > limits["structure_distance"]:
        ctx.warn("structure_limit", "The heat flux is above the limit for buildings.")
    if flux > limits["people_distance"]:
        ctx.warn("people_limit", "The heat flux is above the limit for people.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pool fire: heat radiation on a target and safe distance",
        version="1.0.0",
        summary=(
            "Heat flux that a fire of a spilled liquid in a round or long dike, or a burning gas release, sends "
            "to a person or a building at a given distance, with the height of the flame, the effect of a wall in "
            "between, and the distance at which the limits are met."
        ),
        keywords=(
            "pool fire thermal radiation",
            "acceptable separation distance fire",
            "tank farm fire radiation distance",
            "solid flame model",
            "point source model fire",
            "dike fire heat flux",
            "池火热辐射",
            "池火灾安全距离",
            "储罐火灾热辐射",
            "防火堤火灾热通量",
            "固体火焰模型",
            "点源模型 火灾",
        ),
        inputs=(
            Param(
                "fire",
                "Round pool, rectangular pool, or burning gas release.",
                kind="choice",
                choices=("round", "rectangle", "gas"),
            ),
            positive("diameter", "Diameter of a round pool or dike.", "m", "D", required=False),
            positive("width", "Side of a rectangular pool that faces the target.", "m", "W", required=False),
            positive("depth", "Other side of the rectangular pool.", "m", "B", required=False),
            positive(
                "heat_per_area",
                "Heat release per area of the pool: burning rate times heat of combustion.",
                "kW/m**2",
                "q_f",
                required=False,
            ),
            positive(
                "gas_heat_release",
                "Heat release of a burning gas: mass flow times heat of combustion.",
                "MW",
                "Q",
                required=False,
            ),
            positive(
                "distance",
                "Distance of the target from the edge of the pool; for a gas release from its centre.",
                "m",
                "S",
            ),
            Param(
                "offset",
                "Shift of the target sideways from the middle of a long rectangle.",
                unit="m",
                symbol="S_1",
                hard_min=0.0,
                default=0.0,
                default_reason="target opposite the middle",
            ),
            Param(
                "barrier_height",
                "Height of a wall between fire and target that is long enough to hide the pool.",
                unit="m",
                symbol="x",
                hard_min=0.0,
                default=0.0,
                default_reason="no wall",
            ),
            positive(
                "structure_limit",
                "Heat flux allowed on buildings.",
                "kW/m**2",
                "q_b",
                default=31.5,
                default_reason="guide of the U.S. housing department",
            ),
            positive(
                "people_limit",
                "Heat flux allowed on people in the open.",
                "kW/m**2",
                "q_h",
                default=1.4,
                default_reason="guide of the U.S. housing department",
            ),
        ),
        outputs=(
            Output("heat_flux", "Heat flux on the target.", "kW/m**2", "q"),
            Output("people_distance", "Distance at which the limit for people is met.", "m", "S_h"),
            Output(
                "structure_distance",
                "Distance at which the limit for buildings is met; 0 if it is met everywhere.",
                "m",
                "S_b",
            ),
            Output("view_factor", "Largest view factor from the target to the flame.", "1", "F"),
            Output("flame_height", "Height of the bright part of the flame that the target sees.", "m", "H_f"),
            Output("emissive_power", "Emissive power of the flame.", "kW/m**2", "E"),
            Output("radiated_share", "Share of the heat that is radiated.", "1", "χ"),
            Output("equivalent_diameter", "Diameter of the round pool of the same area.", "m", "D_e"),
        ),
        formulas=(
            "D_e = (4·W·B/π)^(1/2) (rectangle)",
            "χ = 0.35·e^(−0.05·D_e) (liquid), χ = 0.20 (gas)",
            "E = 100 kW/m² (no wall), E = 50 kW/m² (wall)",
            "H_f = χ·D_e·q_f/(4·E) − x, with D_e at most 20 m",
            "F = (F_v² + F_h²)^(1/2)",
            "q = F·E (liquid), q = χ·Q/(4·π·S²) (gas)",
        ),
        assumptions=(
            (
                "The flame is an upright cylinder, or an upright plate along the side W if the longer side is more "
                "than 2.5 times the shorter one, and shines evenly."
            ),
            "The target lies at the level of the pool and faces the flame so that it gets the most.",
            "Losses of radiation in the air are left out, which is on the safe side.",
        ),
        limitations=(
            (
                "Made for buildings near stores of liquid fuel in the open; the results are rough. The report expects "
                "them to lie on the safe side."
            ),
            "Wind that bends the flame, boil-over, explosions, fire balls and running spills are not covered.",
            "Do not count on a wall for gas fires. A target close to a wall may still see the flame above it.",
            "The limits are those of one guide. Local rules and the rules of the trade may ask for others.",
        ),
        sources=(
            NISTIR,
            FACES,
        ),
        related=(
            "mechanical/H-4105",
            "mechanical/P-919",
            "mechanical/T-1003",
        ),
        formula=_formula,
    )
)
