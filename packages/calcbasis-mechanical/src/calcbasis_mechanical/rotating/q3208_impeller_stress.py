"""mechanical/Q-3208 — centrifugal stress of an impeller and allowable tip speed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IMPELLER_STRESS

CALC_ID = "mechanical/Q-3208"


def _formula(v, ctx):
    outer, bore = v["outer_diameter"] / 1000.0, v["bore"] / 1000.0
    if bore >= 0.9 * outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bore leaves hardly any disc.",
            hint="bore has to be well below outer_diameter.",
        )
    top = v["overspeed_factor"] * v["speed"]
    omega = top * math.pi / 30.0
    nu = v["poisson_ratio"]
    own = v["density"] * omega**2 / 16.0 * ((3.0 + nu) * outer**2 + (1.0 - nu) * bore**2) / 1e6
    if bore == 0.0:
        own *= 0.5
    pull = 0.0
    if v["blade_mass"] > 0.0:
        if v["blade_diameter"] is None or v["disc_thickness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pull of the blades needs their place and the thickness of the disc.",
                hint="Give blade_diameter and disc_thickness.",
            )
        if v["blade_diameter"] > v["outer_diameter"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the blades run outside the impeller.",
                hint="blade_diameter is at most outer_diameter.",
            )
        pull = v["blade_mass"] * omega**2 * v["blade_diameter"] / 2000.0
        pull /= math.pi * outer * v["disc_thickness"] / 1000.0 * 1e6
    from_blades = pull if bore == 0.0 else 2.0 * pull * outer**2 / (outer**2 - bore**2)
    stress = own + from_blades
    tip = math.pi * outer * top / 60.0
    out = {
        "tip_speed": tip / v["overspeed_factor"],
        "highest_tip_speed": tip,
        "own_stress": own,
        "blade_pull": pull,
        "blade_stress": from_blades,
        "bore_stress": stress,
        "bore_growth": 1e6 * bore * stress / v["modulus"],
    }
    if v["allowable_stress"] is not None:
        share = stress / v["allowable_stress"]
        out["utilization"] = share
        out["allowable_speed"] = top / math.sqrt(share)
        out["allowable_tip_speed"] = tip / math.sqrt(share)
        if share > 1.0 + 1e-9:
            ctx.warn("stress_too_high", "The stress at the bore is above the allowable stress at the highest speed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centrifugal stress of an impeller and allowable tip speed",
        version="1.0.0",
        summary="Hoop stress at the bore of an impeller disc from its own rotation and from the pull of the blades, growth of the bore, and the speed and tip speed at which the stress reaches the allowable one, at running speed and at overspeed.",
        keywords=(
            "impeller stress",
            "centrifugal stress",
            "tip speed limit",
            "allowable tip speed",
            "overspeed",
            "rotating disc",
            "bore stress",
            "叶轮应力",
            "离心应力",
            "许用圆周速度",
            "超速",
            "叶轮强度",
            "轮盘",
        ),
        inputs=(
            Param(
                "outer_diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bore", "Bore for the shaft; 0 for a disc without a hole.", unit="mm", symbol="d", hard_min=0.0),
            Param("speed", "Running speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "overspeed_factor",
                "Highest speed over the running speed, for example the trip speed.",
                symbol="k_o",
                required=False,
                default=1.0,
                default_reason="running speed",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "density",
                "Density of the material.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=500.0,
                hard_max=20000.0,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                default=206000.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade_mass",
                "Mass of all blades that hang on the disc.",
                unit="kg",
                symbol="m_b",
                required=False,
                default=0.0,
                default_reason="blades left out",
                hard_min=0.0,
            ),
            Param(
                "blade_diameter",
                "Diameter on which the centre of mass of the blades runs.",
                unit="mm",
                symbol="D_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_thickness",
                "Thickness of the disc that carries the blades.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress.",
                unit="MPa",
                symbol="σ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tip_speed", "Tip speed at the running speed.", "m/s", "u_2"),
            Output("highest_tip_speed", "Tip speed at the highest speed.", "m/s", "u_o"),
            Output("own_stress", "Hoop stress at the bore from the disc itself, at the highest speed.", "MPa", "σ_d"),
            Output("blade_pull", "Pull of the blades spread over the outer edge.", "MPa", "p_b"),
            Output("blade_stress", "Hoop stress at the bore from this pull.", "MPa", "σ_b"),
            Output("bore_stress", "Hoop stress at the bore, both together.", "MPa", "σ_t"),
            Output("bore_growth", "Growth of the bore diameter at the highest speed.", "um", "Δ_d"),
            Output("utilization", "Stress over the allowable stress.", "1", "U"),
            Output("allowable_speed", "Highest speed at which the stress stays allowable.", "rpm", "n_zul"),
            Output("allowable_tip_speed", "Tip speed at that speed.", "m/s", "u_zul"),
        ),
        formulas=(
            "σ_d = ρ·ω²/16·[(3 + ν)·D_2² + (1 − ν)·d²] with a bore, half of it without",
            "p_b = m_b·ω²·D_b/(2·π·D_2·t)",
            "σ_b = 2·p_b·D_2²/(D_2² − d²) with a bore, p_b without",
            "σ_t = σ_d + σ_b, Δ_d = d·σ_t/E, n_zul = k_o·n·√(σ_zul/σ_t), u = π·D_2·n/60",
        ),
        assumptions=(
            "The disc is flat, thin and of constant thickness, and the material stays elastic.",
            "The blades do not carry themselves: their whole centrifugal force pulls evenly at the outer edge of the disc.",
        ),
        limitations=(
            "Bending of the blades and of the disc, notches at keyways and blade roots, the fit on the shaft, heat and the pressure of the fluid are not included.",
            "A hub thicker than the disc lowers the stress at the bore; a real impeller needs a finite element model or a spin test.",
            "Fatigue from starts and from pressure pulses needs its own check.",
        ),
        sources=(IMPELLER_STRESS,),
        related=(
            "mechanical/M-7311",
            "mechanical/Q-6203",
            "mechanical/Q-1006",
        ),
        formula=_formula,
    )
)
