"""mechanical/S-1105 — length to diameter ratio of the lightest pressure vessel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, positive, share

CALC_ID = "mechanical/S-1105"

RATIO_LIMIT = 20.0
# surface of a 2:1 semi-ellipsoidal head over the diameter squared
HEAD_AREA = math.pi / 4.0 * (1.0 + math.atanh(math.sqrt(0.75)) / (4.0 * math.sqrt(0.75)))


def _diameter(volume, ratio):
    return (4.0 * volume / (math.pi * (ratio + 1.0 / 3.0))) ** (1.0 / 3.0)


def _formula(v, ctx):
    volume, extra = v["volume"], v["corrosion_allowance"] / 1000.0
    slope = v["pressure"] / (2.0 * v["allowable_stress"] * v["joint_efficiency"])
    least = v["minimum_thickness"] / 1000.0
    rho, factor = v["density"], v["head_cost_factor"]

    if slope + extra + least <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: without pressure, corrosion allowance and least thickness the wall has no thickness.",
            hint="Give minimum_thickness for a vessel without pressure.",
        )

    def parts(ratio):
        d = _diameter(volume, ratio)
        wall = max(slope * d + extra, least)
        return d, wall, rho * math.pi * d * d * ratio * wall, rho * 2.0 * HEAD_AREA * d * d * wall

    def value(ratio):
        _, _, shell, heads = parts(ratio)
        return shell + factor * heads

    # coarse search, then golden section around the best point
    grid = [RATIO_LIMIT * i / 400.0 for i in range(401)]
    best = min(range(401), key=lambda i: value(grid[i]))
    low, high = grid[max(best - 1, 0)], grid[min(best + 1, 400)]
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        a, b = high - golden * (high - low), low + golden * (high - low)
        if value(a) < value(b):
            high = b
        else:
            low = a
    ratio = 0.5 * (low + high)
    if best == 400:
        ratio = RATIO_LIMIT
        ctx.warn("no_optimum", "The longer the vessel the lighter it gets; the result is the limit of L/D = 20.")
    d, wall, shell, heads = parts(ratio)
    out = {
        "best_ratio": ratio,
        "diameter": d * 1000.0,
        "length": d * ratio * 1000.0,
        "wall_thickness": wall * 1000.0,
        "mass": shell + heads,
        "head_share": heads / (shell + heads),
    }
    if v["length_ratio"] is not None:
        d1, wall1, shell1, heads1 = parts(v["length_ratio"])
        out["chosen_diameter"] = d1 * 1000.0
        out["chosen_thickness"] = wall1 * 1000.0
        out["chosen_mass"] = shell1 + heads1
        out["extra_cost"] = value(v["length_ratio"]) / value(ratio) - 1.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Length to diameter ratio of the lightest pressure vessel",
        version="1.0.0",
        summary=(
            "Proportions of a cylindrical vessel with 2:1 elliptical heads that needs the least steel for a "
            "volume and a pressure, with the diameter, the length and the mass. Also how much heavier a chosen "
            "ratio is."
        ),
        keywords=(
            "economic L/D ratio",
            "optimum vessel proportions",
            "least mass pressure vessel",
            "minimum weight vessel",
            "length to diameter ratio",
            "经济长径比",
            "最小质量容器",
            "长径比优化",
            "容器经济尺寸",
            "最轻容器",
        ),
        inputs=(
            positive("volume", "Volume of the vessel with both heads.", "m**3", "V"),
            Param("pressure", "Design pressure above atmospheric.", unit="MPa", symbol="p", hard_min=0.0),
            positive("allowable_stress", "Allowable stress of the steel at design temperature.", "MPa", "f"),
            share(
                "joint_efficiency",
                "Weld joint efficiency.",
                "E_w",
                required=False,
                default=1.0,
                default_reason="fully examined welds",
            ),
            Param(
                "corrosion_allowance",
                "Corrosion allowance and other additions to the wall.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
            ),
            Param(
                "minimum_thickness",
                "Least wall thickness, whatever the pressure.",
                unit="mm",
                symbol="s_m",
                required=False,
                default=0.0,
                default_reason="no least thickness",
                hard_min=0.0,
            ),
            positive(
                "density",
                "Density of the steel.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="carbon steel",
            ),
            positive(
                "head_cost_factor",
                "Price per mass of the heads over that of the shell.",
                "1",
                "k_h",
                required=False,
                default=1.0,
                default_reason="least mass",
            ),
            Param(
                "length_ratio",
                "Length between tangent lines over the diameter, for a comparison.",
                unit="1",
                symbol="x_L",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("best_ratio", "Length between tangent lines over the diameter of the best vessel.", "1", "x_b"),
            Output("diameter", "Inside diameter.", "mm", "D"),
            Output("length", "Length between the tangent lines.", "mm", "L"),
            Output("wall_thickness", "Thickness of shell and heads.", "mm", "s"),
            Output("mass", "Mass of shell and heads.", "kg", "M"),
            Output("head_share", "Share of the heads in the mass.", "1", "x_h"),
            Output("chosen_diameter", "Diameter for the chosen ratio.", "mm", "D_1"),
            Output("chosen_thickness", "Thickness for the chosen ratio.", "mm", "s_1"),
            Output("chosen_mass", "Mass for the chosen ratio.", "kg", "M_1"),
            Output("extra_cost", "Extra mass, or extra cost with a head factor, of the chosen ratio.", "1", "x_e"),
        ),
        formulas=(
            "V = π·D²·L/4 + π·D³/12, so D = [4·V/(π·(x + 1/3))]^(1/3) for x = L/D",
            "s = max[p·D/(2·f·E_w) + c, s_m]",
            "M(x) = ρ·s·(π·D²·x + k_h·2·1.0840·D²), without k_h for the mass itself",
            "x_b makes M smallest between 0 and 20; L = x_b·D",
            "x_e = M(x_L)/M(x_b) − 1",
        ),
        assumptions=(
            ("Shell and heads have the same thickness, from the membrane stress of a thin cylinder."),
            ("Supports, nozzles and flanges do not change with the shape."),
        ),
        limitations=(
            (
                "This is a first choice of proportions, not a design. Check the walls with the rules of the "
                "design code, for example mechanical/V-2002."
            ),
            ("Without additions to the wall the mass always falls with the length, so there is no best ratio."),
            ("Standard head sizes, plate widths, transport and the process often decide instead."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-1103",
            "mechanical/V-2002",
            "mechanical/V-1004",
        ),
        formula=_formula,
    )
)
