"""mechanical/M-5404 — friction and hysteresis of a disc spring stack."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._cone_ring import POISSON, ROTATION, SIZES, ConeRing, flat_check
from ._drive import positive
from ._strength import MODULUS

CALC_ID = "mechanical/M-5404"
SLIP = Source(
    title="Friction work of turning discs",
    license_status="own_derivation",
    note="Each disc turns about its own middle, so the two faces of a joint in a packet slide by t·dφ, and the full force of the stack goes through "
    "every joint. Between two packets both discs turn as mirror images and do not slide. The two ends of the stack slide on the plates by z·dφ, with z the height of the "
    "edge over the turning point. The work of the force is the spring work plus or minus the friction work.",
)
STEPS = 400


def _formula(v, ctx):
    t, h, n, i = v["thickness"], v["cone_height"], v["parallel"], v["series"]
    wide = (v["outer_diameter"] - v["inner_diameter"]) / 2.0
    ring = ConeRing(CALC_ID, v, t, h / wide if wide > 0.0 else 0.0)
    s = v["deflection"] / i
    flat_check(CALC_ID, s / wide, ring.beta, "the stack")
    inside, plate = v["disc_friction"], v["disc_friction"] if v["plate_friction"] is None else v["plate_friction"]

    def heights(x: float) -> tuple[float, float]:
        """height of the inner and of the outer edge over the turning point"""
        left = (h - x) / wide
        return t / 2.0 + left * (ring.centre - ring.inner), t / 2.0 + left * (ring.outer - ring.centre)

    def shares(x: float) -> tuple[float, float]:
        near, far = heights(x)
        if i % 2:
            ends = near + far
        else:
            ends = 2.0 * (far if v["end_edge"] == "outer" else near)
        return inside * (n - 1) * t / wide, plate * ends / (i * wide)

    joints, ends = shares(s)
    if max(sum(shares(0.0)), joints + ends) >= 0.95:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the friction takes nearly the whole force; the stack locks itself.",
            hint="Use fewer discs in parallel or a better lubricant.",
        )

    def frictionless(x: float) -> float:
        return n * ring.moment(x / wide) / wide

    def loading(x: float) -> float:
        return frictionless(x) / (1.0 - sum(shares(x)))

    def unloading(x: float) -> float:
        return frictionless(x) / (1.0 + sum(shares(x)))

    def work(force) -> float:
        step = s / STEPS
        middle = sum((4.0 if k % 2 else 2.0) * force(k * step) for k in range(1, STEPS))
        return i * step / 3.0 * (force(0.0) + middle + force(s)) / 1e3

    stored, up, down = work(frictionless), work(loading), work(unloading)
    out = {
        "loading_force": loading(s),
        "unloading_force": unloading(s),
        "frictionless_force": frictionless(s),
        "force_gap": loading(s) - unloading(s),
        "joint_share": 100.0 * joints,
        "end_share": 100.0 * ends,
        "loading_work": up,
        "lost_work": up - down,
        "loss_share": 100.0 * (up - down) / up,
        "loss_factor": (up - down) / (2.0 * math.pi * stored),
        "free_length": i * (h + n * t),
        "disc_deflection": s,
    }
    top = ring.summit()
    if top is not None and s > top * wide * (1.0 + 1e-9):
        ctx.warn("past_maximum", "The force already falls again with more deflection. The disc can snap through.")
    if s > 0.75 * h * (1.0 + 1e-9):
        ctx.warn(
            "nearly_flat",
            "Beyond 75 % of the cone height real discs roll on their faces and get much stiffer than calculated.",
        )
    if n > 4:
        ctx.warn(
            "many_parallel",
            "More than four discs in parallel get hot under alternating load, and the force scatters widely.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Disc spring stack: friction and hysteresis",
        version="1.0.0",
        summary="Force of a disc spring stack in loading and in unloading with friction between the discs and at the ends, and the work lost in one cycle.",
        keywords=(
            "disc spring friction",
            "disc spring hysteresis",
            "Belleville stack friction",
            "spring damping",
            "parallel disc springs",
            "friction loss spring stack",
            "碟簧组摩擦",
            "碟簧迟滞",
            "碟簧阻尼",
            "加载卸载力差",
        ),
        inputs=(
            *SIZES,
            positive("thickness", "Thickness of one disc.", "mm", "t"),
            positive(
                "cone_height", "Height of the unloaded cone inside, the free height less the thickness.", "mm", "h_0"
            ),
            positive("deflection", "Largest deflection of the whole stack.", "mm", "s"),
            Param(
                "parallel",
                "Discs in parallel in one packet.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="single discs",
                hard_min=1,
                hard_max=20,
            ),
            Param(
                "series",
                "Packets in series.",
                symbol="i",
                whole=True,
                default=1,
                default_reason="single packet",
                hard_min=1,
                hard_max=500,
            ),
            Param(
                "disc_friction",
                "Friction coefficient between the discs of a packet.",
                symbol="μ_M",
                required=True,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "plate_friction",
                "Friction coefficient between the end discs and the plates. Left out, it is that between the discs.",
                symbol="μ_R",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "end_edge",
                "With an even number of packets: the edge that rests on both plates.",
                kind="choice",
                choices=("outer", "inner"),
                default="outer",
                default_reason="the large edge presses less on the plate",
            ),
            MODULUS,
            POISSON,
        ),
        outputs=(
            Output("loading_force", "Force of the stack while it is pressed together.", "N", "F_1"),
            Output("unloading_force", "Force at the same deflection while it opens.", "N", "F_2"),
            Output("frictionless_force", "Force without friction.", "N", "F_0"),
            Output("force_gap", "Difference between both ways.", "N", "Δ F"),
            Output("joint_share", "Part of the force that the friction between the discs takes.", "percent", "w_M"),
            Output("end_share", "Part of the force that the friction at the plates takes.", "percent", "w_R"),
            Output("loading_work", "Work put into the stack up to this deflection.", "J", "W_1"),
            Output("lost_work", "Heat from friction in one cycle.", "J", "W_v"),
            Output("loss_share", "Heat over the work put in.", "percent", "q_v"),
            Output("loss_factor", "Heat of one cycle over 2·π times the spring energy.", "1", "η"),
            Output("free_length", "Length of the unloaded stack.", "mm", "L_0"),
            Output("disc_deflection", "Deflection of one disc.", "mm", "s_1"),
        ),
        formulas=(
            "w = (D_e − D_i)/2, F_0 = n·F_disc(s_1), s_1 = s/i",
            "r_c = w/ln(D_e/D_i), z_i = t/2 + (h_0 − s_1)·(r_c − D_i/2)/w",
            "z_e = t/2 + (h_0 − s_1)·(D_e/2 − r_c)/w",
            "w_M = μ_M·(n − 1)·t/w",
            "w_R = μ_R·Σz/(i·w), Σz = z_i + z_e for odd i, 2·z_e or 2·z_i for even i",
            "F_1 = F_0/(1 − w_M − w_R), F_2 = F_0/(1 + w_M + w_R), ΔF = F_1 − F_2",
            "W_1 = ∫F_1 ds, W_v = ∫(F_1 − F_2) ds, q_v = W_v/W_1, η = W_v/(2·π·∫F_0 ds)",
        ),
        assumptions=(
            "The section of the disc turns but does not bend, and the forces act at the edges.",
            "All joints slide at once, with one friction coefficient, during the whole cycle.",
            "The guide rod or sleeve does not touch the discs.",
        ),
        limitations=(
            "Friction coefficients change with wear, grease and speed. Take a low and a high value.",
            "Friction at the guide is not contained. In long stacks it lowers the deflection of the far discs.",
            "At the turning point the force jumps between the two lines over a short travel, which is not modelled.",
        ),
        sources=(ROTATION, SLIP),
        related=("mechanical/M-5401", "mechanical/M-5405", "mechanical/M-5503"),
        formula=_formula,
    )
)
