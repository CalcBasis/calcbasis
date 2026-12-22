"""mechanical/M-2412 — fitting and removing a taper press fit with pressurised oil."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._press_fit import LAME, friction
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-2412"
FLOAT = Source(
    title="Hub floating on an oil film on a cone",
    license_status="own_derivation",
    note="The film carries the hub once its pressure reaches the joint pressure; a film of the thickness s_o widens the hub further, in "
    "proportion. The pressure also acts on the cone along the axis and drives the hub to the small end with p·π·d·l·tan(α/2).",
)


def _formula(v, ctx):
    d, hub, bore, length = v["mean_diameter"], v["hub_diameter"], v["shaft_bore"], v["contact_length"]
    slope = v["taper"] / 2.0
    if not bore < d < hub:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the shaft bore over the joint to the outside of the hub.",
            hint="shaft_bore < mean_diameter < hub_diameter.",
        )
    if d - length * slope <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cone comes to a point within its length.",
            hint="mean_diameter is the diameter in the middle of the contact.",
        )
    grip = v["interference"] * 1e-3
    film = 2.0 * v["film_thickness"] * 1e-3
    wide = (hub**2 + d**2) / (hub**2 - d**2)
    soft = d / v["elastic_modulus"] * (wide + (d**2 + bore**2) / (d**2 - bore**2))
    joint, oil = grip / soft, (grip + film) / soft
    area = math.pi * d * length
    push = joint * area * (slope + v["oil_friction"]) / 1e3
    drift = oil * area * slope / 1e3
    out = {
        "joint_pressure": joint,
        "oil_pressure": oil,
        "drive_up": grip / v["taper"],
        "push_force": push,
        "push_force_floating": drift,
        "hub_hoop_stress": oil * wide,
        "hub_equivalent_stress": oil * math.sqrt(3.0 + (d / hub) ** 4) / (1.0 - (d / hub) ** 2),
    }
    if v["nut_area"] is not None:
        out["nut_pressure"] = push * 1e3 / v["nut_area"]
    if v["hub_yield"] is not None:
        out["hub_safety"] = v["hub_yield"] / out["hub_equivalent_stress"]
        if out["hub_safety"] < 1.0:
            ctx.warn("hub_yields", "The hub yields at its bore while the oil pressure acts.")
    if slope > v["oil_friction"]:
        ctx.warn(
            "hub_jumps",
            "With oil in the joint the hub slides off by itself. Keep the nut on with a gap larger than the drive-up, or the hub shoots off.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil injection for taper press fits",
        version="1.0.0",
        summary="Oil pressure, drive-up, push force and nut pressure to fit or remove a hub on a taper with the oil injection method.",
        keywords=(
            "oil injection method",
            "hydraulic fitting taper",
            "taper hub removal",
            "hydraulic nut pressure",
            "drive-up distance taper",
            "propeller hub fitting",
            "液压装拆",
            "油压装配",
            "圆锥过盈油压",
            "液压螺母",
            "锥面推入量",
        ),
        inputs=(
            positive("mean_diameter", "Diameter in the middle of the taper joint.", "mm", "d"),
            positive("hub_diameter", "Outside diameter of the hub.", "mm", "D"),
            Param(
                "shaft_bore",
                "Bore of the shaft.",
                unit="mm",
                symbol="d_i",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            positive("contact_length", "Length of the joint.", "mm", "l"),
            positive("taper", "Taper on the diameter, for example 1/12 or 1/30.", None, "C", hard_max=0.5),
            positive("interference", "Effective interference on the diameter after drive-up.", "um", "U"),
            Param(
                "film_thickness",
                "Oil film between the parts while they float. Zero gives the pressure at which the hub just begins to lift.",
                unit="um",
                symbol="s_o",
                default=0.0,
                default_reason="beginning of lifting",
                hard_min=0.0,
            ),
            friction(
                "oil_friction",
                "Friction coefficient while the joint is pushed, with oil between.",
                "μ_o",
                required=True,
            ),
            MODULUS,
            optional("nut_area", "Piston area of the hydraulic nut.", "mm**2", "A_n"),
            optional("hub_yield", "Yield strength of the hub.", "MPa", "R_e"),
        ),
        outputs=(
            Output("oil_pressure", "Oil pressure between hub and shaft.", "MPa", "p_o"),
            Output("joint_pressure", "Pressure of the finished joint.", "MPa", "p"),
            Output("drive_up", "Axial way from first contact to the final position.", "mm", "a"),
            Output("push_force", "Axial force at the end of the drive-up.", "kN", "F_p"),
            Output(
                "push_force_floating", "Axial force of the oil on the floating hub, towards the small end.", "kN", "F_o"
            ),
            Output("nut_pressure", "Pressure in the hydraulic nut.", "MPa", "p_n"),
            Output("hub_hoop_stress", "Hoop stress at the bore of the hub under oil pressure.", "MPa", "σ_t"),
            Output("hub_equivalent_stress", "Equivalent stress there.", "MPa", "σ_v"),
            Output("hub_safety", "Safety of the hub against yielding.", "1", "S"),
        ),
        formulas=(
            "K = d/E·[(D² + d²)/(D² − d²) + (d² + d_i²)/(d² − d_i²)]",
            "p = U/K, p_o = (U + 2·s_o)/K, a = U/C",
            "F_p = p·π·d·l·(C/2 + μ_o), F_o = p_o·π·d·l·C/2, p_n = F_p/A_n",
            "σ_t = p_o·(D² + d²)/(D² − d²), σ_v = p_o·√(3 + (d/D)⁴)/(1 − (d/D)²), S = R_e/σ_v",
        ),
        assumptions=(
            "Hub and shaft are of the same material and elastic. The shaft bore is free of pressure.",
            "The oil film covers the whole joint with the same pressure.",
        ),
        limitations=(
            "Near the ends the oil escapes; pumps are chosen with a margin over p_o.",
            "Smoothing of the surfaces takes part of the drive-up; add it to the interference that is measured.",
            "DIN 7190-2 and the instructions of bearing makers were not read. Follow the maker's safety rules.",
        ),
        sources=(FLOAT, LAME),
        related=("mechanical/M-2413", "mechanical/M-3216", "mechanical/M-2401"),
        formula=_formula,
    )
)
