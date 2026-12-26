"""mechanical/Y-1303 — shear zone temperature from cutting forces."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_HEAT, scope_error

CALC_ID = "mechanical/Y-1303"


def _formula(v, ctx):
    friction = v["friction_force"] / v["compression"]
    shear = v["cutting_force"] - friction
    if shear <= 0.0:
        raise scope_error(
            CALC_ID, "the friction takes more than the whole cutting work.", "Check friction_force and compression."
        )
    area = v["feed"] * v["depth_of_cut"]
    # N/mm² over J/(m³·K)
    per_newton = 1.0e6 / (area * v["density"] * v["specific_heat"])
    zone = v["start_temperature"] + v["heat_fraction"] * v["chip_fraction"] * shear * per_newton
    if v["compression"] < 1.0:
        ctx.warn("thin_chip", "The chip is thinner than the uncut layer, which is rare; check the compression.")
    return {
        "shear_temperature": zone,
        "chip_temperature": zone + v["friction_share"] * friction * per_newton,
        "shear_share": 100.0 * shear / v["cutting_force"],
        "friction_share_result": 100.0 * friction / v["cutting_force"],
        "specific_energy": v["cutting_force"] / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear zone temperature from cutting forces",
        version="1.0.0",
        summary="Mean temperature of the shear zone in turning from the main cutting force, the friction force on the rake face and the chip compression, and of the chip after it has taken up the friction heat.",
        keywords=(
            "shear zone temperature",
            "cutting temperature",
            "heat partition",
            "friction heat",
            "剪切区温度",
            "切削温度",
            "热量分配",
            "摩擦热",
        ),
        inputs=(
            Param(
                "cutting_force", "Main cutting force.", unit="N", symbol="F_c", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("friction_force", "Friction force along the rake face.", unit="N", symbol="F_f", hard_min=0.0),
            Param(
                "compression",
                "Chip thickness over uncut chip thickness.",
                symbol="ζ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param("depth_of_cut", "Depth of cut.", unit="mm", symbol="a_p", hard_min=0.0, hard_min_exclusive=True),
            Param("density", "Density of the work.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "specific_heat",
                "Specific heat of the work.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_fraction",
                "Share of the shearing work that turns into heat.",
                symbol="A",
                required=False,
                default=0.95,
                default_reason="the lesson gives 0.95 to 1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "chip_fraction",
                "Share of the shear zone heat that goes into the chip.",
                symbol="q",
                required=False,
                default=0.8,
                default_reason="middle of the 0.7 to 0.9 of the lesson",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "friction_share",
                "Share of the friction heat that goes into the chip.",
                symbol="q_f",
                required=False,
                default=1.0,
                default_reason="upper limit for the chip",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "start_temperature",
                "Temperature of the work before the cut.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shear_temperature", "Mean temperature of the shear zone.", "degC", "T_s"),
            Output("chip_temperature", "Mean temperature of the chip as it leaves the tool.", "degC", "T_c"),
            Output("shear_share", "Share of the cutting work spent in the shear zone.", "percent", "s"),
            Output(
                "friction_share_result",
                "Share of the cutting work spent in friction on the rake face.",
                "percent",
                "s_f",
            ),
            Output("specific_energy", "Specific cutting energy.", "MPa", "u"),
        ),
        formulas=(
            "T_s = T_0 + A·q·(F_c − F_f/ζ)/(ρ·c·f·a_p)",
            "T_c = T_s + q_f·F_f/(ζ·ρ·c·f·a_p)",
            "u = F_c/(f·a_p)",
        ),
        assumptions=(
            "The speed of the chip is the cutting speed over the compression, so the cutting speed itself cancels.",
            "One specific heat for the whole range of temperature.",
        ),
        limitations=(
            "The hottest place, on the rake face, lies well above both means; see mechanical/Y-1302.",
            "The shares of heat are rough and shift towards the chip as the speed rises.",
        ),
        sources=(NPTEL_HEAT,),
        related=(
            "mechanical/Y-1102",
            "mechanical/Y-1301",
            "mechanical/Y-1302",
        ),
        formula=_formula,
    )
)
