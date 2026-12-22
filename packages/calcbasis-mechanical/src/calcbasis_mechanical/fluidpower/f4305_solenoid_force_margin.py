"""mechanical/F-4305 — force balance of a spool with solenoid and spring."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-4305"

SPOOL_BALANCE = Source(
    title="CalcBasis derivation: forces on a spool while it is shifted",
    license_status="own_derivation",
    note="Spring, friction and flow forces plus the force to accelerate the spool. The transient flow force is the mass of "
    "oil between the edges times its change of speed.",
)


def _formula(v, ctx):
    spring_end = v["preload_force"] + v["spring_rate"] * v["stroke"]
    steady = spring_end + v["friction_force"] + v["flow_force"]
    out = {"spring_force": spring_end, "steady_force": steady}
    needed = steady
    if v["switching_time"] is not None:
        time = v["switching_time"] / 1000.0
        if v["spool_mass"] is None and v["flow"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the switching time needs spool_mass, or flow with damping_length.",
                hint="Leave switching_time out for the force at rest.",
            )
        if v["spool_mass"] is not None:
            out["inertia_force"] = v["spool_mass"] * 2.0 * v["stroke"] / 1000.0 / time**2
            needed += out["inertia_force"]
        if (v["flow"] is None) != (v["damping_length"] is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: flow and damping_length belong together.",
                hint="The damping length is the distance along the spool between inlet and outlet.",
            )
        if v["flow"] is not None:
            out["transient_force"] = v["density"] * v["damping_length"] / 1000.0 * v["flow"] / 6e4 / time
            needed += out["transient_force"]
    out["needed_force"] = needed
    if v["friction_force"] > 0.0:
        out["return_safety"] = v["preload_force"] / v["friction_force"]
        if out["return_safety"] < 1.0:
            ctx.warn("spool_stays", "The spring preload is weaker than the friction: the spool may not return.")
    if v["solenoid_force"] is not None:
        out["solenoid_safety"] = v["solenoid_force"] / needed
        out["force_reserve"] = v["solenoid_force"] - needed
        if out["solenoid_safety"] < 1.0:
            ctx.warn("solenoid_too_weak", "The solenoid is weaker than the forces on the spool.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force on a valve spool and reserve of its solenoid",
        version="1.0.0",
        summary=(
            "Force needed to shift the spool of a directional valve against spring, friction, flow forces and "
            "inertia, with the reserve of the solenoid and of the spring that brings the spool back."
        ),
        keywords=(
            "solenoid force",
            "spool actuating force",
            "valve spool spring",
            "transient flow force",
            "spool sticks",
            "电磁铁推力",
            "阀芯操纵力",
            "瞬态液动力",
            "阀芯卡住",
            "复位弹簧力",
        ),
        inputs=(
            Param("preload_force", "Force of the spring in the rest position.", unit="N", symbol="F_0", hard_min=0.0),
            Param("spring_rate", "Rate of the spring.", unit="N/mm", symbol="c", hard_min=0.0),
            positive("stroke", "Way of the spool.", "mm", "s"),
            Param(
                "friction_force",
                "Friction of the spool, also from dirt and side pressure.",
                unit="N",
                symbol="F_R",
                hard_min=0.0,
            ),
            Param(
                "flow_force",
                "Steady flow force that closes the valve, see mechanical/F-4303.",
                unit="N",
                symbol="F_S",
                required=False,
                default=0.0,
                default_reason="valve switches without flow",
                hard_min=0.0,
            ),
            positive(
                "solenoid_force",
                "Force of the solenoid at the end of the way, warm and at the lowest voltage.",
                "N",
                "F_M",
                required=False,
            ),
            positive("switching_time", "Time in which the spool should travel.", "ms", "t", required=False),
            positive("spool_mass", "Mass of spool, armature and a third of the spring.", "kg", "m", required=False),
            positive("flow", "Flow that is opened or cut off in this time.", "L/min", "Q", required=False),
            positive(
                "damping_length",
                "Distance along the spool between inlet and outlet of the flow.",
                "mm",
                "L",
                required=False,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("needed_force", "Force the solenoid must give.", "N", "F_n"),
            Output("solenoid_safety", "Force of the solenoid over the needed one.", "1", "S_M"),
            Output("force_reserve", "Force left over.", "N", "ΔF"),
            Output("return_safety", "Spring preload over the friction, for the way back.", "1", "S_R"),
            Output("steady_force", "Force needed when the spool moves slowly.", "N", "F_st"),
            Output("spring_force", "Spring force at the end of the way.", "N", "F_c"),
            Output("inertia_force", "Force to accelerate the spool.", "N", "F_a"),
            Output("transient_force", "Force from the change of the flow.", "N", "F_t"),
        ),
        formulas=(
            "F_c = F_0 + c·s, F_st = F_c + F_R + F_S",
            "F_a = 2·m·s/t²",
            "F_t = ρ·L·Q/t",
            "F_n = F_st + F_a + F_t",
            "S_M = F_M/F_n, ΔF = F_M − F_n, S_R = F_0/F_R",
        ),
        assumptions=(
            ("The spool speeds up evenly over the whole way, and the flow changes evenly with the time."),
            ("All forces act against the solenoid at the end of the way: the worst case."),
        ),
        limitations=(
            (
                "The transient force can also help, depending on the direction of the flow; here it always counts "
                "against the solenoid."
            ),
            ("The force of a solenoid falls with heat and with the gap: take the value for the end of the way."),
        ),
        sources=(SPOOL_BALANCE,),
        related=(
            "mechanical/F-4303",
            "mechanical/F-4101",
            "mechanical/F-1410",
            "mechanical/F-4402",
        ),
        formula=_formula,
    )
)
