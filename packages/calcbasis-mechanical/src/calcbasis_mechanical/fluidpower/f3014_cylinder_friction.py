"""mechanical/F-3014 — friction and mechanical efficiency of a hydraulic cylinder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, areas
from ._oil import positive

DEACONESCU_SEALS = Source(
    title="Theoretical and experimental research concerning the friction forces developed in hydraulic cylinder coaxial "
    "sealing systems made from polymers",
    publisher="T. Deaconescu and co-authors, Polymers 16 (2024) 157",
    license_status="method_cited",
    year=2024,
    url="https://pmc.ncbi.nlm.nih.gov/articles/PMC10780491/",
    note="Read for the measured friction of two piston seals of PTFE at 1.6 mm/s: 59.63 N without pressure and 265.44 N at "
    "160 bar, close to a straight line, and for friction coefficients of 0.021 (PTFE), 0.029 (PTFE with glass) and 0.076 "
    "(polyurethane) at 100 bar.",
)
HALLITE_FRICTION = Source(
    title="Managing friction to optimize hydraulic cylinder performance",
    publisher="Power & Motion (Hallite)",
    license_status="method_cited",
    url="https://powermotiontech.com/hydraulics/hydraulic-seals/article/21250088/"
    "hallite-seals-america-inc-managing-friction-to-optimize-hydraulic-cylinder-performance",
    note="Read for the measured rod seal: 276 lbf to break away and 193 lbf to keep moving at 3000 psi.",
)

CALC_ID = "mechanical/F-3014"


def _formula(v, ctx):
    piston, _, rod = areas(v["bore"], v["rod"])
    ring = piston - rod
    p, back = v["pressure"], v["back_pressure"]
    f0, p0 = v["idle_friction"], v["test_pressure"]
    if (v["test_friction"] is None) != (p0 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a second friction value needs both test_friction and test_pressure.",
            hint="For example test_friction 1.8 kN at test_pressure 200 bar.",
        )
    slope = 0.0 if p0 is None else (1000.0 * v["test_friction"] - f0) / p0  # N/bar
    friction = f0 + slope * p
    if friction < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the friction would become negative at this pressure. No result is returned.",
            hint="Friction grows with pressure: check the two measured values.",
        )
    push = 10.0 * (p * piston - back * ring)  # N
    if push <= friction:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the friction of {friction:.4g} N eats up the whole force. No result is returned.",
            hint="Raise the pressure or check the friction values.",
        )
    out = {
        "friction": friction / 1000.0,
        "friction_pressure": friction / (10.0 * piston),
        "idle_pressure": f0 / (10.0 * piston),
        "hydraulic_force": push / 1000.0,
        "usable_force": (push - friction) / 1000.0,
        "mechanical_efficiency": 1.0 - friction / push,
        "breakaway_friction": v["breakaway_ratio"] * friction / 1000.0,
    }
    if v["speed"] is not None:
        out["friction_power"] = friction * v["speed"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder friction and mechanical efficiency from measured values",
        version="1.0.0",
        summary=(
            "Friction of the seals of a hydraulic cylinder at any pressure from one or two measured values, the "
            "force that is left, the mechanical efficiency, the force to break away and the heat from friction. "
            "Shows why the efficiency is poor at low pressure."
        ),
        keywords=(
            "hydraulic cylinder friction force",
            "cylinder mechanical efficiency",
            "seal friction cylinder pressure",
            "cylinder breakaway friction",
            "cylinder force efficiency low pressure",
            "液压缸 机械效率",
            "液压缸 摩擦力",
            "密封 摩擦 液压缸",
            "油缸 效率",
            "起动 摩擦力 油缸",
        ),
        inputs=(
            positive("bore", "Bore of the cylinder.", "mm", "D"),
            Param("rod", "Diameter of the rod.", unit="mm", symbol="d", hard_min=0.0),
            positive("pressure", "Pressure on the piston side.", "bar", "p_1"),
            Param(
                "back_pressure",
                "Pressure on the rod side.",
                unit="bar",
                symbol="p_2",
                required=False,
                default=0.0,
                default_reason="free return",
                hard_min=0.0,
            ),
            Param(
                "idle_friction",
                "Friction without pressure, for example the force that pushes the empty cylinder.",
                unit="N",
                symbol="F_0",
                hard_min=0.0,
            ),
            positive("test_friction", "Friction at a second pressure.", "kN", "F_t", required=False),
            positive("test_pressure", "This second pressure.", "bar", "p_t", required=False),
            Param(
                "breakaway_ratio",
                "Friction at the start over friction while moving.",
                symbol="k_b",
                required=False,
                default=1.43,
                default_reason="276 lbf over 193 lbf, a rod seal measured at 3000 psi",
                hard_min=1.0,
            ),
            positive("speed", "Speed of the piston, for the heat.", "m/s", "v", required=False),
        ),
        outputs=(
            Output("friction", "Friction at this pressure.", "kN", "F_R"),
            Output("friction_pressure", "Pressure on the piston side that only overcomes it.", "bar", "p_R"),
            Output("idle_pressure", "Pressure that moves the empty cylinder.", "bar", "p_i"),
            Output("hydraulic_force", "Force of the oil.", "kN", "F_h"),
            Output("usable_force", "Force at the rod.", "kN", "F"),
            Output("mechanical_efficiency", "Usable force over the force of the oil.", "1", "η_m"),
            Output("breakaway_friction", "Friction at the start.", "kN", "F_b"),
            Output("friction_power", "Power turned into heat by friction.", "kW", "P_R"),
        ),
        formulas=(
            "F_R = F_0 + (F_t − F_0)·p_1/p_t",
            "p_R = F_R/A_1, p_i = F_0/A_1",
            "F_h = p_1·A_1 − p_2·A_2",
            "F = F_h − F_R, η_m = 1 − F_R/F_h",
            "F_b = k_b·F_R, P_R = F_R·v",
        ),
        assumptions=(
            (
                "The friction grows in a straight line with the pressure on the piston side. Without a second "
                "value it stays constant."
            ),
        ),
        limitations=(
            ("Friction falls with speed at first and rises again at high speed; measure near the speed you use."),
            ("New seals, cold oil and a side load raise the friction. A side load is in mechanical/F-3118."),
            ("The ratio for the start is that of one rod seal; after a long rest it can be much higher."),
        ),
        sources=(
            DEACONESCU_SEALS,
            HALLITE_FRICTION,
            MECHANICS,
        ),
        related=(
            "mechanical/F-3118",
            "mechanical/F-3002",
            "mechanical/F-8203",
        ),
        formula=_formula,
    )
)
