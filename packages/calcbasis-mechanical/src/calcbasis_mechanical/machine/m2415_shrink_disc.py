"""mechanical/M-2415 — shrink disc that presses a hollow hub on a shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._press_fit import LAME, friction
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-2415"
DISC = Source(
    title="Shrink disc: cone, hub and shaft",
    license_status="own_derivation",
    note="The screws pull two rings over the double cone of the inner ring. Each cone gives the radial force F/tan(β + arctan μ_c), spread evenly over the "
    "length of the inner ring. The hub first closes the clearance to the shaft; the rest of its shrinking is stopped by the shaft, which gives the "
    "pressure of the joint (Lamé equations, plane stress).",
)


def _formula(v, ctx):
    d, big, bore = v["shaft_diameter"], v["hub_diameter"], v["shaft_bore"]
    if not bore < d < big:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the shaft bore over the shaft to the outside of the hub.",
            hint="shaft_bore < shaft_diameter < hub_diameter.",
        )
    if v["cone_angle"] <= 0.0 or v["cone_angle"] >= 45.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a cone angle of {v['cone_angle']:g}° is not one of a shrink disc.",
            hint="Shrink discs have cone angles of about 3° to 10° against the axis.",
        )
    screws = whole(CALC_ID, v["screws"], "the number of screws", 1)
    axial = screws * v["screw_preload"] * 1e3
    beta, rho = math.radians(v["cone_angle"]), math.atan(v["cone_friction"])
    radial = 2.0 * axial / math.tan(beta + rho)
    length, e, nu = v["ring_length"], v["elastic_modulus"], v["poisson_ratio"]
    outer = radial / (math.pi * big * length)
    wall = big**2 - d**2
    free = 2.0 * outer * big**2 * d / (wall * e)  # shrinking of the bore without a shaft
    gap = v["clearance"] * 1e-3
    closing = gap * wall * e / (2.0 * big**2 * d)
    soft = d / e * ((big**2 + d**2) / wall + nu + (d**2 + bore**2) / (d**2 - bore**2) - nu)
    joint = (free - gap) / soft
    if joint <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shrink disc does not close the clearance of {v['clearance']:g} µm.",
            hint=f"It needs {closing / outer:.3g} times the preload, a thinner hub or a closer fit.",
        )
    holding = v["joint_friction"] * joint * math.pi * d * length
    hoop = (joint * (big**2 + d**2) - 2.0 * outer * big**2) / wall
    core = joint * 2.0 * d**2 / (d**2 - bore**2) if bore > 0.0 else joint
    out = {
        "torque_capacity": holding * d / 2e3,
        "axial_capacity": holding / 1e3,
        "joint_pressure": joint,
        "outer_pressure": outer,
        "closing_pressure": closing,
        "clamping_force": axial / 1e3,
        "radial_force": radial / 1e3,
        "hub_stress": hoop,
        "hub_equivalent": max(abs(hoop), abs(hoop + joint)),
        "shaft_stress": core,
        "pressure_share": 100.0 * joint / outer,
        "releases": 1.0 if beta > rho else 0.0,
    }
    if v["torque"] is not None or v["axial_load"] is not None:
        load = math.hypot(2e3 * (v["torque"] or 0.0) / d, 1e3 * (v["axial_load"] or 0.0))
        out["safety"] = holding / load
        if out["safety"] < 1.0:
            ctx.warn("slips", "The hub slips on the shaft under this load.")
    if v["hub_yield"] is not None and out["hub_equivalent"] > v["hub_yield"] * (1.0 + 1e-9):
        ctx.warn("hub_yields", "The hub yields at its bore. Choose a stronger hub or less preload.")
    if closing > 0.5 * outer:
        ctx.warn("clearance_large", "More than half of the pressure only closes the clearance. Choose a closer fit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shrink disc on a hollow hub",
        version="1.0.0",
        summary="Torque and axial force of a hub that a shrink disc presses on a shaft, from the preload of the screws, the cone and the clearance of the fit.",
        keywords=(
            "shrink disc",
            "shrink disk coupling",
            "external locking device",
            "hollow shaft clamping",
            "cone clamping ring",
            "keyless connection",
            "收缩盘",
            "锁紧盘",
            "胀紧盘",
            "空心轴锁紧",
            "无键连接",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "mm", "d"),
            positive("hub_diameter", "Outside diameter of the hollow hub under the disc.", "mm", "D"),
            positive("ring_length", "Length over which the inner ring presses on the hub.", "mm", "l"),
            Param(
                "shaft_bore",
                "Bore of a hollow shaft.",
                unit="mm",
                symbol="d_i",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            positive("screws", "Number of screws.", None, "z"),
            positive("screw_preload", "Preload of one screw.", "kN", "F_V"),
            positive("cone_angle", "Angle of the cone against the axis.", "deg", "β"),
            friction("cone_friction", "Friction coefficient on the greased cones.", "μ_c", required=True),
            friction(
                "joint_friction", "Friction coefficient between hub and shaft, dry and clean.", "μ", required=True
            ),
            Param(
                "clearance",
                "Clearance of the fit on the diameter.",
                unit="um",
                symbol="s",
                default=0.0,
                default_reason="no clearance; enter the largest one of the fit",
                hard_min=0.0,
            ),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of hub and shaft.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            optional("torque", "Torque to transmit.", "N*m", "T"),
            optional("axial_load", "Axial force to transmit.", "kN", "F_a"),
            optional("hub_yield", "Yield strength of the hub.", "MPa", "R_e"),
        ),
        outputs=(
            Output("torque_capacity", "Torque at which the hub slips.", "N*m", "T_R"),
            Output("axial_capacity", "Axial force at which the hub slips.", "kN", "F_R"),
            Output("safety", "Safety against slipping.", "1", "S"),
            Output("joint_pressure", "Pressure between hub and shaft.", "MPa", "p"),
            Output("outer_pressure", "Pressure of the inner ring on the hub.", "MPa", "p_a"),
            Output("closing_pressure", "Pressure that is needed to close the clearance.", "MPa", "p_0"),
            Output("pressure_share", "Share of the outer pressure that reaches the shaft.", "percent", "λ"),
            Output("clamping_force", "Axial force of all screws.", "kN", "F_S"),
            Output("radial_force", "Radial force of both cones.", "kN", "F_r"),
            Output("hub_stress", "Hoop stress at the bore of the hub.", "MPa", "σ_t"),
            Output("hub_equivalent", "Equivalent stress (Tresca) at the bore of the hub.", "MPa", "σ_v"),
            Output("shaft_stress", "Largest stress in the shaft.", "MPa", "σ_s"),
            Output("releases", "1 when the cones let go by themselves, 0 when they lock.", "1", "r"),
        ),
        formulas=(
            "F_S = z·F_V, F_r = 2·F_S/tan(β + arctan μ_c), p_a = F_r/(π·D·l)",
            "p_0 = s·E·(D² − d²)/(2·d·D²)",
            "p = (p_a − p_0)·2·D²/[(D² − d²)·(K_h + K_s)]",
            "K_h = (D² + d²)/(D² − d²), K_s = (d² + d_i²)/(d² − d_i²)",
            "F_R = μ·p·π·d·l, T_R = F_R·d/2, S = F_R/√[(2·T/d)² + F_a²]",
            "σ_t = p·K_h − 2·p_a·D²/(D² − d²), σ_v = max(|σ_t|, |σ_t + p|)",
            "r = 1 if β > arctan μ_c",
        ),
        assumptions=(
            "The inner ring is slit or thin and gives its whole force to the hub.",
            "Hub and shaft are of the same material and stay elastic.",
        ),
        limitations=(
            "A closed, stiff inner ring keeps a part of the force for itself; use the data of the maker then.",
            "The pressure falls towards the ends of the disc.",
            "The strength of the outer rings and of the screws is not checked.",
        ),
        sources=(DISC, LAME),
        related=("mechanical/M-2414", "mechanical/M-2401", "mechanical/M-2413"),
        formula=_formula,
    )
)
