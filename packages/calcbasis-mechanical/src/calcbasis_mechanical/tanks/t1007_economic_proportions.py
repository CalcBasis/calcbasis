"""mechanical/T-1007 — diameter and height that make a tank cheapest."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import GRAVITY, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-1007"
STEEL = 7.85  # kg for each m² and mm


def shell_mass(d: float, h: float, slope: float, least: float, allowance: float) -> float:
    """Mass in kg of a shell whose thickness follows the pressure, but never falls below the least one."""
    rate = slope * d  # mm of thickness for each metre of depth
    start = min(max((least - allowance) / rate, 0.0), h)
    area = least * start + allowance * (h - start) + rate * (h**2 - start**2) / 2.0
    return STEEL * math.pi * d * area


def _formula(v, ctx):
    volume, flat = v["volume"], v["bottom_mass"] + v["roof_mass"]
    slope = GRAVITY * v["specific_gravity"] / (2.0 * v["allowable_stress"])
    least, allowance = v["least_thickness"], v["corrosion_allowance"]

    def height(d):
        return volume / plan_area(d)

    def cost(d):
        return shell_mass(d, height(d), slope, least, allowance) + flat * plan_area(d)

    # The best tank lies between the results for a shell of one thickness and one that follows the pressure.
    low, high = 0.05 * volume ** (1.0 / 3.0), 50.0 * volume ** (1.0 / 3.0)
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    a, b = math.log(low), math.log(high)
    for _ in range(120):
        p, q = b - ratio * (b - a), a + ratio * (b - a)
        a, b = (a, q) if cost(math.exp(p)) < cost(math.exp(q)) else (p, b)
    free = math.exp((a + b) / 2.0)
    best = free
    if v["largest_height"] is not None:
        best = max(best, math.sqrt(4.0 * volume / (math.pi * v["largest_height"])))
    if v["largest_diameter"] is not None:
        if best > v["largest_diameter"] * (1.0 + 1e-9) and v["largest_height"] is not None:
            tightest = math.sqrt(4.0 * volume / (math.pi * v["largest_height"]))
            if tightest > v["largest_diameter"] * (1.0 + 1e-9):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: no tank within these limits holds the volume.",
                    hint="Allow more height or diameter, or use several tanks.",
                )
        best = min(best, v["largest_diameter"])
    h = height(best)
    shell = shell_mass(best, h, slope, least, allowance)
    total = shell + flat * plan_area(best)
    result = {
        "best_diameter": best,
        "best_height": h,
        "height_ratio": h / best,
        "total_mass": total / 1000.0,
        "shell_share": 100.0 * shell / total,
        "bottom_course": max(least, slope * best * h + allowance),
        "free_diameter": free,
        "extra_cost": 100.0 * max(total / cost(free) - 1.0, 0.0),
        "height_thin_shell": (volume / math.pi * (flat / (STEEL * least)) ** 2) ** (1.0 / 3.0),
        "height_thick_shell": math.sqrt(flat / (2.0 * STEEL * slope)),
    }
    if v["diameter"] is not None:
        result["given_extra_cost"] = 100.0 * (cost(v["diameter"]) / cost(free) - 1.0)
        result["given_height"] = height(v["diameter"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Economic diameter and height of a storage tank",
        version="1.0.0",
        summary="Diameter and height that give the cheapest upright storage tank for a volume, from the price of shell, bottom, roof and ground, with a shell that gets thicker towards the bottom.",
        keywords=(
            "economic tank proportions",
            "optimum height to diameter ratio tank",
            "cheapest tank dimensions",
            "tank cost optimization",
            "储罐经济高径比",
            "储罐经济直径",
            "储罐最省钢材的尺寸",
        ),
        inputs=(
            positive("volume", "Volume of the tank.", "m**3", "V"),
            positive(
                "bottom_mass",
                "Price of a square metre of bottom, foundation and ground, as mass of finished shell for the same money.",
                "kg/m**2",
                "m_b",
            ),
            positive(
                "roof_mass",
                "Price of a square metre of roof, as mass of finished shell for the same money.",
                "kg/m**2",
                "m_r",
            ),
            positive("allowable_stress", "Allowable stress of the shell, with its joint efficiency.", "MPa", "S"),
            positive("least_thickness", "Smallest thickness of the shell.", "mm", "t_min"),
            optional_zero("corrosion_allowance", "Corrosion allowance.", "mm", "CA", "no corrosion allowance given"),
            positive(
                "specific_gravity",
                "Specific gravity that sizes the shell, at least 1 if the tank is tested with water.",
                None,
                "G",
                required=False,
                default=1.0,
                default_reason="water test",
                hard_max=3.0,
            ),
            positive("largest_height", "Largest height that ground or rules allow.", "m", "H_max", required=False),
            positive("largest_diameter", "Largest diameter that fits.", "m", "D_max", required=False),
            positive("diameter", "A diameter to compare with.", "m", "D_1", required=False),
        ),
        outputs=(
            Output("best_diameter", "Cheapest diameter within the limits.", "m", "D"),
            Output("best_height", "Height for this diameter.", "m", "H"),
            Output("height_ratio", "Height over diameter.", "1", "λ"),
            Output("total_mass", "Price of the tank, as mass of finished shell.", "t", "M"),
            Output("shell_share", "Share of the shell in the price.", "percent", "φ_s"),
            Output("bottom_course", "Thickness of the shell at the bottom.", "mm", "t_1"),
            Output("free_diameter", "Cheapest diameter without limits.", "m", "D_0"),
            Output("extra_cost", "Extra price because of the limits.", "percent", "Δ"),
            Output("height_thin_shell", "Best height if the whole shell has the smallest thickness.", "m", "H_a"),
            Output("height_thick_shell", "Best height if the thickness follows the pressure all the way.", "m", "H_b"),
            Output("given_extra_cost", "Extra price of the diameter to compare with.", "percent", "Δ_1"),
            Output("given_height", "Height for the diameter to compare with.", "m", "H_1"),
        ),
        formulas=(
            "H = 4·V/(π·D²), t(z) = max(t_min, g·G·z·D/(2·S) + CA), z = depth below the top in m",
            "M = ρ·π·D·∫ t dz + (m_b + m_r)·π/4·D², ρ = 7.85 kg/m² for each mm; D_0 makes M smallest",
            "D = D_0, or the nearest diameter that keeps H ≤ H_max and D ≤ D_max; Δ = M(D)/M(D_0) − 1",
            "H_a = [V/π·((m_b + m_r)/(ρ·t_min))²]^(1/3), H_b = √((m_b + m_r)·S/(ρ·g·G))",
        ),
        assumptions=(
            "The tank is full to the top of the shell and the plates change their thickness without steps.",
            "The price of the shell grows with its mass. Bottom and roof grow with the area.",
        ),
        limitations=(
            "For a first look only. The curve is flat around the best point, so plate widths, ground pressure and space often decide.",
            "The price of the roof of a wide tank grows faster than its area. Use a higher value for wide tanks.",
            "Wind girders, stairs, nozzles and anchors are not included. High slender tanks need more of them.",
        ),
        sources=(
            Source(
                title="Smallest cost of a cylinder with flat ends",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Plain calculus. The two limit cases are solved by hand, the general case by search.",
            ),
        ),
        related=("mechanical/T-1001", "mechanical/T-1006", "mechanical/T-2001"),
        formula=_formula,
    )
)
