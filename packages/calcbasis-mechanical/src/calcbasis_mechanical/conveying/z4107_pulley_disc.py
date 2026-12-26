"""mechanical/Z-4107 — end discs of a pulley: hub tilt, share of the moment and disc stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PULLEY_DISCS, scope_error

CALC_ID = "mechanical/Z-4107"


ARCMIN = 60.0 * 180.0 / math.pi


def _formula(v, ctx):
    shaft, hub, shell, thick = v["shaft_diameter"], v["hub_diameter"], v["shell_diameter"], v["disc_thickness"]
    if not shaft <= hub < shell:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: shaft, hub and shell must grow in this order.", hint="Check the diameters."
        )
    ratio = hub / shell
    if ratio > 0.8:
        raise scope_error(CALC_ID, "the ring is too narrow for a thin plate.", "The hub may reach 0.8 of the shell.")
    if thick > 0.5 * (shell - hub) / 2.0:
        raise scope_error(CALC_ID, "the disc is too thick for a thin plate.", "Check disc_thickness.")
    young = 1000.0 * v["modulus"]
    bend = young * math.pi * shaft**4 / 64.0
    plate = young * thick**3 / (12.0 * (1.0 - v["poisson"] ** 2))
    shape = (1.0 - ratio**2) / (1.0 + ratio**2)
    stiff = 4.0 * math.pi * plate / (math.log(1.0 / ratio) - shape)
    outer = 1000.0 * v["belt_load"] * v["bearing_arm"] / 2.0
    tilt = outer / (stiff + 2.0 * bend / v["disc_distance"])
    taken = stiff * tilt
    stress = 6.0 * taken * shape / (math.pi * hub * thick**2)
    out = {
        "free_tilt": outer * v["disc_distance"] / (2.0 * bend) * ARCMIN,
        "hub_tilt": tilt * ARCMIN,
        "bearing_tilt": (tilt + 1000.0 * v["belt_load"] * v["bearing_arm"] ** 2 / (4.0 * bend)) * ARCMIN,
        "shaft_moment": outer / 1000.0,
        "disc_moment": taken / 1000.0,
        "inner_moment": (outer - taken) / 1000.0,
        "disc_share": taken / outer,
        "disc_stiffness": stiff / 1e6,
        "disc_stress": stress,
        "rim_stress": stress * ratio,
        "disc_shear": 2000.0 * v["torque"] / (math.pi * hub**2 * thick),
        "shaft_stress": 32.0 * outer / (math.pi * shaft**3),
    }
    if v["allowed_range"] is not None:
        out["range_use"] = 2.0 * stress / v["allowed_range"]
        if out["range_use"] > 1.0 + 1e-9:
            ctx.warn(
                "disc_overstressed",
                "The range of stress is above the allowed one: a thinner disc or a thicker shaft helps.",
            )
    if v["allowed_tilt"] is not None and out["hub_tilt"] > v["allowed_tilt"] * (1.0 + 1e-9):
        ctx.warn("tilt_too_large", "The shaft tilts more at the hub than allowed: thicken the shaft.")
    if shell > 0.0 and hub < 1.2 * shaft:
        ctx.warn("small_hub", "The hub is hardly larger than the shaft: it is not as stiff as assumed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="End discs of a pulley: hub tilt, share of the moment and disc stress",
        version="1.0.0",
        summary="Bending of a pulley shaft that is held by two flat end discs: tilt of the hubs, moment taken by the discs and by the shaft between them, bending stress of the discs at the hub, shear by the torque and tilt in the bearings.",
        keywords=(
            "pulley end disc",
            "end plate",
            "diaphragm plate",
            "hub tilt",
            "shaft slope",
            "moment share",
            "滚筒辐板",
            "端盘",
            "接盘",
            "轮毂转角",
            "弯矩分配",
            "辐板应力",
        ),
        inputs=(
            Param(
                "belt_load",
                "Resultant of both belt pulls and the weight of the pulley.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_arm",
                "Distance from the bearing to the disc.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_distance",
                "Distance of the two discs.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter", "Diameter of the shaft.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "hub_diameter",
                "Outer diameter of the hub, where the disc begins.",
                unit="mm",
                symbol="D_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shell_diameter",
                "Inner diameter of the shell.",
                unit="mm",
                symbol="D_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_thickness", "Thickness of the disc.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "torque",
                "Torque that one disc passes on.",
                unit="N*m",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="idle pulley",
                hard_min=0.0,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson",
                "Poisson's ratio.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.49,
            ),
            Param(
                "allowed_range",
                "Allowed range of stress in the disc.",
                unit="MPa",
                symbol="σ_R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_tilt",
                "Allowed tilt of the shaft at the hub.",
                unit="arcmin",
                symbol="θ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("free_tilt", "Tilt at the hub if the discs were soft.", "arcmin", "θ_0"),
            Output("hub_tilt", "Tilt at the hub.", "arcmin", "θ"),
            Output("bearing_tilt", "Tilt of the shaft in the bearing.", "arcmin", "θ_B"),
            Output("shaft_moment", "Moment of the shaft at the disc, on the side of the bearing.", "N*m", "M_0"),
            Output("disc_moment", "Moment that one disc takes.", "N*m", "M_d"),
            Output("inner_moment", "Moment of the shaft between the discs.", "N*m", "M_i"),
            Output("disc_share", "Share of the disc.", "1", "k_d"),
            Output("disc_stiffness", "Moment per tilt of one disc.", "kN*m/rad", "c_d"),
            Output(
                "disc_stress",
                "Bending stress of the disc at the hub, which changes its sign every half turn.",
                "MPa",
                "σ_d",
            ),
            Output("rim_stress", "Bending stress of the disc at the shell.", "MPa", "σ_r"),
            Output("disc_shear", "Shear stress at the hub by the torque.", "MPa", "τ_d"),
            Output("shaft_stress", "Bending stress of the shaft at the disc.", "MPa", "σ_s"),
            Output("range_use", "Range of the disc stress over the allowed one.", "1", "u"),
        ),
        formulas=(
            "M_0 = F·a/2, θ = M_0/(c_d + 2·E·I/b), θ_0 = M_0·b/(2·E·I), I = π·d⁴/64",
            "c_d = 4·π·K/(ln(1/κ) − (1 − κ²)/(1 + κ²)), K = E·t³/(12·(1 − ν²)), κ = D_h/D_i",
            "M_d = c_d·θ, M_i = M_0 − M_d, k_d = M_d/M_0",
            "σ_d = 6·M_d·(1 − κ²)/(π·D_h·t²·(1 + κ²)), σ_r = κ·σ_d",
            "θ_B = θ + F·a²/(4·E·I), τ_d = 2·T/(π·D_h²·t), u = 2·σ_d/σ_R",
        ),
        assumptions=(
            "Flat discs of even thickness, joined stiffly to a stiff hub and a stiff shell. Bearings turn freely.",
            "The load is shared evenly by both discs, and the shaft has one diameter.",
        ),
        limitations=(
            "A soft shell or a joint that gives lowers the stiffness and the stress of the disc. Discs that get thicker towards the hub need a finite element analysis.",
            "The weld between disc and shell and the clamping of the shaft need checks of their own. The direct pull in the disc is left out.",
        ),
        sources=(PULLEY_DISCS,),
        related=(
            "mechanical/Z-4103",
            "mechanical/Z-4105",
            "mechanical/Z-4111",
            "mechanical/M-2413",
        ),
        formula=_formula,
    )
)
