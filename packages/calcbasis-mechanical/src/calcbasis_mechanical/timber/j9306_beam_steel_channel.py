"""mechanical/J-9306 — timber beam strengthened with a steel channel (JGJ/T 426)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import TIMBER_STATICS, jgj426, missing

CALC_ID = "mechanical/J-9306"


def _formula(v, ctx):
    wood = v["wood_modulus"] * v["width"] * v["depth"] ** 3 / 12.0
    steel = v["steel_modulus"] * v["steel_inertia"]
    share = steel / (steel + wood)
    steel_moment = share * v["moment_after"]
    wood_moment = v["moment_before"] + v["moment_after"] - steel_moment
    out = {
        "steel_share": share,
        "wood_moment": wood_moment,
        "steel_moment": steel_moment,
        "wood_stress": 6e6 * wood_moment / (v["width"] * v["depth"] ** 2),
        "steel_stress": 1e6 * steel_moment / v["steel_section_modulus"],
    }
    out["utilization"] = max(out["wood_stress"] / v["bending_strength"], out["steel_stress"] / v["steel_strength"])
    if v["bolt_arm"] is not None:
        out["bolt_force"] = 1000.0 * steel_moment / v["bolt_arm"]
    if (v["service_moment"] is None) != (v["span"] is None):
        raise missing(CALC_ID, "the deflection needs service_moment and span.", "Give both or none.")
    if v["span"] is not None:
        out["deflection"] = 5.0 * v["service_moment"] * 1e6 * (1000.0 * v["span"]) ** 2 / (48.0 * (steel + wood))
    if v["steel_width"] < v["width"] * (1.0 - 1e-9):
        ctx.warn("narrow_channel", "The channel should not be narrower than the beam (9.2.5).")
    if out["utilization"] > 1.0:
        ctx.warn(
            "overloaded",
            "The timber or the steel is not strong enough. Prop up the beam before the steel is fixed, or take a larger channel.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam strengthened with a steel channel (JGJ/T 426)",
        version="1.0.0",
        summary="How a timber beam and a steel channel bolted below its middle share the moment, with the stress in both, the deflection and the force in the bolts.",
        keywords=(
            "strengthening",
            "steel channel",
            "flitch",
            "old beam",
            "rural house",
            "槽钢加固",
            "木梁加固",
            "刚度分配",
            "危房加固",
            "螺栓",
            "timber",
            "木结构",
            "JGJ/T 426",
        ),
        inputs=(
            Param(
                "moment_before",
                "Design moment that the timber already carries when the steel is fixed. 0 if the beam is propped up and lifted first.",
                unit="kN*m",
                symbol="M_1",
                hard_min=0.0,
            ),
            Param(
                "moment_after",
                "Design moment that comes after that.",
                unit="kN*m",
                symbol="M_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the timber beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the timber beam.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wood_modulus",
                "Modulus of elasticity of the old wood.",
                unit="MPa",
                symbol="E_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength of the old wood.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_inertia",
                "Second moment of area of the channel for bending up and down, as it lies.",
                unit="mm**4",
                symbol="I_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_section_modulus",
                "Least section modulus of the channel for the same direction.",
                unit="mm**3",
                symbol="W_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_width",
                "Height of the channel, which lies across the beam.",
                unit="mm",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_strength",
                "Design strength of the steel.",
                unit="MPa",
                symbol="f_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_modulus",
                "Modulus of elasticity of the steel.",
                unit="MPa",
                symbol="E_s",
                required=False,
                default=206000.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_arm",
                "Distance of the two bolt groups at one half of the channel.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "service_moment",
                "Moment under service loads after strengthening, for the deflection.",
                unit="kN*m",
                symbol="M_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span, for the deflection.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("steel_share", "Share of the later moment that the steel takes.", "1", "η_s"),
            Output("wood_moment", "Moment of the timber.", "kN*m", "M_w"),
            Output("steel_moment", "Moment of the steel.", "kN*m", "M_s"),
            Output("wood_stress", "Bending stress of the timber.", "MPa", "σ_w"),
            Output("steel_stress", "Bending stress of the steel.", "MPa", "σ_s"),
            Output("bolt_force", "Force between channel and beam at each bolt group.", "kN", "F_b"),
            Output("deflection", "Deflection from the service moment, spread load.", "mm", "w"),
        ),
        formulas=(
            "η_s = E_s·I_s/(E_s·I_s + E_w·I_w), I_w = b·h³/12",
            "M_s = η_s·M_2, M_w = M_1 + (1 - η_s)·M_2",
            "F_b = M_s/a, w = 5·M_k·L²/(48·(E_s·I_s + E_w·I_w))",
        ),
        assumptions=(
            "Channel and beam bend to the same curve but slip along each other, so they share the moment by their stiffness. This is on the safe side for the strength.",
            "The timber is sound or cracked so little that its whole section counts.",
        ),
        limitations=(
            "JGJ/T 426-2018 asks for a calculation of the bolts and gives the layout, but no formulas. The sharing of the moment is plain statics.",
            "A beam that is broken or rotted through in the middle passes nothing: enter the whole moment for the steel by a very small wood_modulus.",
            "The channel must reach far enough past the damaged part for the bolts, and the bolts need a check in the wood, see mechanical/J-7004.",
        ),
        sources=(
            TIMBER_STATICS,
            jgj426("9.2.5", "Channel bolted below the middle of a beam, not narrower than the beam."),
        ),
        related=(
            "mechanical/J-9305",
            "mechanical/J-7004",
            "mechanical/J-6101",
            "mechanical/J-9304",
        ),
        formula=_formula,
    )
)
