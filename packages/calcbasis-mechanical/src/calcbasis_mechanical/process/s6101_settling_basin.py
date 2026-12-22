"""mechanical/S-6101 — settling basin, gravity chamber and plate settler."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import DRAG_CORRELATION, FLAGAN, MECHANICS, diameter_for_velocity, positive, terminal_velocity

CALC_ID = "mechanical/S-6101"


def _formula(v, ctx):
    q, width, length, depth = v["flow"] / 3600.0, v["width"], v["length"], v["depth"]
    rho, mu = v["fluid_density"], v["fluid_viscosity"] / 1000.0
    delta = v["particle_density"] - rho
    basin = width * length
    plates = 0.0
    if v["plates"] > 0.0:
        if v["plate_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: plates needs plate_length.",
                hint="Give the length of the plates along their slope.",
            )
        plates = v["plates"] * width * v["plate_length"] * math.cos(math.radians(v["plate_angle"]))
    area = basin + plates
    loading = q / area
    w, _ = terminal_velocity(v["particle_diameter"] * 1e-6, delta, rho, mu, CALC_ID)
    cut, _ = diameter_for_velocity(loading, delta, rho, mu, CALC_ID)
    speed = q / (width * depth)
    share = min(1.0, w / loading)
    if share < 1.0:
        ctx.warn("not_all_removed", "Particles of this size are only partly removed.")
    return {
        "removed_share": share,
        "surface_loading": loading * 3600.0,
        "settling_velocity": w,
        "smallest_removed": cut * 1e6,
        "settling_area": area,
        "needed_area": q / w,
        "flow_velocity": speed,
        "residence_time": basin * depth / q,
        "reynolds": 4.0 * rho * q / (mu * (width + 2.0 * depth)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settling basin, dust chamber or plate settler",
        version="1.0.0",
        summary=(
            "Share of particles that settle in a tank, clarifier or dust chamber while the fluid passes through. "
            "After Hazen only the flow per plan area counts, not the depth. Inclined plates add their projected "
            "area."
        ),
        keywords=(
            "settling basin",
            "clarifier surface loading",
            "overflow rate",
            "gravity settling chamber",
            "Hazen settling",
            "lamella plate settler",
            "sedimentation tank area",
            "沉淀池",
            "表面负荷",
            "沉降室",
            "斜板沉淀",
            "澄清池面积",
            "重力沉降室",
        ),
        inputs=(
            positive("flow", "Flow through the basin.", "m**3/h", "Q"),
            positive("length", "Length of the settling zone.", "m", "L"),
            positive("width", "Width of the basin.", "m", "W"),
            positive("depth", "Depth of the flow.", "m", "H"),
            positive("particle_diameter", "Diameter of the particles.", "um", "d"),
            positive("particle_density", "Density of the particles.", "kg/m**3", "ρ_p"),
            positive("fluid_density", "Density of the liquid or gas.", "kg/m**3", "ρ"),
            positive(
                "fluid_viscosity", "Dynamic viscosity of the liquid or gas (water 1, air 0.018 mPa·s).", "mPa*s", "μ"
            ),
            Param(
                "plates",
                "Number of inclined plates across the width.",
                symbol="z",
                required=False,
                default=0.0,
                default_reason="a plain basin",
                hard_min=0.0,
                whole=True,
            ),
            positive("plate_length", "Length of the plates along the slope.", "m", "l_p", required=False),
            Param(
                "plate_angle",
                "Angle of the plates to the horizontal.",
                unit="deg",
                symbol="β",
                required=False,
                default=60.0,
                default_reason="steep enough for sludge to slide off",
                hard_min=0.0,
                hard_max=89.0,
            ),
        ),
        checks=(
            Check(
                "particle_heavier",
                "hard",
                "The particles must be denser than the fluid",
                lambda v: v["particle_density"] > v["fluid_density"],
                hint="For oil that rises in water use mechanical/S-3002.",
            ),
        ),
        outputs=(
            Output("removed_share", "Share of these particles that settles.", "1", "η"),
            Output("surface_loading", "Flow over the settling area.", "m/h", "v_0"),
            Output("settling_velocity", "Settling velocity of a particle.", "m/s", "w"),
            Output("smallest_removed", "Smallest particle that settles completely.", "um", "d_0"),
            Output("settling_area", "Plan area of basin and plates.", "m**2", "A"),
            Output("needed_area", "Plan area that catches all particles of this size.", "m**2", "A_n"),
            Output("flow_velocity", "Velocity along the basin.", "m/s", "u"),
            Output("residence_time", "Time of the fluid in the basin.", "s", "t_r"),
            Output("reynolds", "Reynolds number of the flow in the basin.", "1", "Re"),
        ),
        formulas=(
            "A = L·W + z·W·l_p·cos β",
            "v_0 = Q/A",
            "η = min(1; w/v_0), A_n = Q/w",
            "w = √[4·g·d·(ρ_p − ρ)/(3·C_D·ρ)], d_0: w(d_0) = v_0",
            "u = Q/(W·H), t_r = L·W·H/Q",
            "Re = 4·ρ·Q/[μ·(W + 2·H)]",
        ),
        assumptions=(
            ("Even plug flow, particles spread evenly at the inlet and settling one by one; none is stirred up again."),
        ),
        limitations=(
            ("Real basins have dead zones and eddies; allow a margin on the area for them."),
            ("Turbulent flow keeps fine particles in suspension."),
            ("Flocs grow while they settle, so sludge needs a jar test."),
        ),
        sources=(
            MECHANICS,
            FLAGAN,
            DRAG_CORRELATION,
        ),
        related=(
            "mechanical/S-1001",
            "mechanical/S-1007",
            "mechanical/S-6104",
        ),
        formula=_formula,
    )
)
