"""mechanical/M-1111 — elastic constants of an isotropic material from any two of them."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-1111"
NAMES = ("elastic_modulus", "shear_modulus", "bulk_modulus", "poisson_ratio")
HOOKE = Source(
    title="Hooke's law of an isotropic material",
    license_status="own_derivation",
    note="Two constants describe the material. A pull gives E and ν; pure shear is a pull and an equal push at 45°, so G = E/(2·(1 + ν)); "
    "the same pressure from all sides gives K = E/(3·(1 − 2·ν)). The other pairs follow by solving these two equations.",
)


def _young(v) -> tuple[float, float]:
    """(E, ν) from the two given constants."""
    e, g, k, nu = (v[name] for name in NAMES)
    if e is not None:
        if nu is not None:
            return e, nu
        return (e, e / (2.0 * g) - 1.0) if g is not None else (e, 0.5 - e / (6.0 * k))
    if g is not None:
        if nu is None:
            nu = (3.0 * k - 2.0 * g) / (2.0 * (3.0 * k + g))
        return 2.0 * g * (1.0 + nu), nu
    return 3.0 * k * (1.0 - 2.0 * nu), nu


def _formula(v, ctx):
    given = [name for name in NAMES if v[name] is not None]
    if len(given) != 2:
        raise CalcError(
            "missing_input" if len(given) < 2 else "conflicting_inputs",
            f"{CALC_ID}: {len(given)} elastic constants are given.",
            hint=f"Give exactly two of {', '.join(NAMES)}.",
        )
    e, nu = _young(v)
    if not -1.0 + 1e-9 < nu < 0.5 - 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: these two values give a Poisson's ratio of {nu:.4g}.",
            hint="A stable isotropic material has a Poisson's ratio between −1 and 0.5. Check values and units; E lies below 3·G and below 9·K.",
        )
    g, k = e / (2.0 * (1.0 + nu)), e / (3.0 * (1.0 - 2.0 * nu))
    wide = k + 4.0 * g / 3.0
    out = {
        "young": e,
        "shear": g,
        "bulk": k,
        "poisson": nu,
        "lame_constant": k - 2.0 * g / 3.0,
        "constrained_modulus": wide,
        "plane_strain_modulus": e / (1.0 - nu**2),
    }
    if v["density"] is not None:
        for name, stiff in (("bar_wave_speed", e), ("pressure_wave_speed", wide), ("shear_wave_speed", g)):
            out[name] = math.sqrt(stiff * 1e6 / v["density"])
    if nu < 0.0:
        ctx.warn(
            "negative_poisson_ratio",
            "Poisson's ratio is negative, which only special foams and lattices show. Check both values.",
        )
    elif nu > 0.49 and "poisson_ratio" not in given:
        ctx.warn(
            "nearly_incompressible",
            "The material hardly changes its volume. Poisson's ratio and the bulk modulus then react strongly to small errors of the two values.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic constants: E, G, K and Poisson's ratio",
        version="1.0.0",
        summary="All elastic constants of an isotropic material from any two of modulus of elasticity, shear modulus, bulk modulus "
        "and Poisson's ratio, with the speeds of sound when the density is given.",
        keywords=(
            "elastic constants",
            "shear modulus from Young's modulus",
            "bulk modulus from E and nu",
            "Poisson's ratio from E and G",
            "Lame constants",
            "speed of sound in metal",
            "弹性常数",
            "剪切模量换算",
            "体积模量",
            "泊松比",
            "拉梅常数",
        ),
        inputs=(
            optional("elastic_modulus", "Modulus of elasticity (Young's modulus).", "MPa", "E"),
            optional("shear_modulus", "Shear modulus.", "MPa", "G"),
            optional("bulk_modulus", "Bulk modulus, pressure over change of volume.", "MPa", "K"),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                required=False,
                hard_min=-1.0,
                hard_min_exclusive=True,
                hard_max=0.5,
                range_reason="a stable isotropic material lies between −1 and 0.5",
            ),
            optional("density", "Density, for the speeds of sound.", "kg/m**3", "ρ"),
        ),
        outputs=(
            Output("young", "Modulus of elasticity.", "MPa", "E"),
            Output("shear", "Shear modulus.", "MPa", "G"),
            Output("bulk", "Bulk modulus.", "MPa", "K"),
            Output("poisson", "Poisson's ratio.", "1", "ν"),
            Output("lame_constant", "First Lamé constant.", "MPa", "λ"),
            Output("constrained_modulus", "Modulus in one direction when the sides cannot move.", "MPa", "M"),
            Output("plane_strain_modulus", "Modulus of a wide strip that cannot shrink sideways.", "MPa", "E_s"),
            Output("bar_wave_speed", "Speed of sound along a thin bar.", "m/s", "c_b"),
            Output("pressure_wave_speed", "Speed of pressure waves inside a thick body.", "m/s", "c_p"),
            Output("shear_wave_speed", "Speed of shear waves.", "m/s", "c_s"),
        ),
        formulas=(
            "G = E/(2·(1 + ν)), K = E/(3·(1 − 2·ν))",
            "from E and G: ν = E/(2·G) − 1; from E and K: ν = 1/2 − E/(6·K)",
            "from G and K: ν = (3·K − 2·G)/(2·(3·K + G))",
            "λ = K − 2·G/3, M = K + 4·G/3, E_s = E/(1 − ν²)",
            "c_b = √(E/ρ), c_p = √(M/ρ), c_s = √(G/ρ)",
        ),
        assumptions=("The material is isotropic and linear elastic.",),
        limitations=(
            "Rolled sheet, wood, fibre composites and single crystals need more than two constants.",
            "All constants belong to one temperature; they fall when the material gets hot.",
        ),
        sources=(HOOKE,),
        related=("mechanical/M-1401", "mechanical/M-2405", "mechanical/M-5306"),
        formula=_formula,
    )
)
