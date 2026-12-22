"""mechanical/S-5011 — scale-up of a stirred tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, SCALE_UP_GUIDE, ZWIETERING, positive

CALC_ID = "mechanical/S-5011"

EXPONENTS = {
    "power_per_volume": 2.0 / 3.0,
    "tip_speed": 1.0,
    "blend_time": 0.0,
    "reynolds": 2.0,
    "solids_suspension": 0.85,
}


def _formula(v, ctx):
    scale = v["impeller_diameter_2"] / v["impeller_diameter_1"]
    speed = scale ** -EXPONENTS[v["criterion"]]
    out = {
        "speed_2": v["speed_1"] * speed,
        "scale_factor": scale,
        "volume_ratio": scale**3,
        "power_ratio": speed**3 * scale**5,
        "specific_power_ratio": speed**3 * scale**2,
        "tip_speed_ratio": speed * scale,
        "reynolds_ratio": speed * scale**2,
        "blend_time_ratio": 1.0 / speed,
        "torque_ratio": speed**2 * scale**5,
    }
    if v["power_1"] is not None:
        out["power_2"] = v["power_1"] * out["power_ratio"]
    if out["specific_power_ratio"] > 3.0:
        ctx.warn("much_power", f"The power per volume grows {out['specific_power_ratio']:.3g} times; rarely practical.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scale-up of a stirred tank: speed and power",
        version="1.0.0",
        summary=(
            "Speed of a geometrically similar agitator of another size that keeps one quantity the same: power "
            "per volume, tip speed, blend time, Reynolds number or solids suspension. Shows how all the others "
            "change."
        ),
        keywords=(
            "agitator scale-up",
            "mixing scale-up",
            "constant power per volume",
            "constant tip speed",
            "pilot to plant mixer",
            "similar tanks",
            "搅拌放大",
            "等功率放大",
            "等叶端速度",
            "中试放大",
            "几何相似",
        ),
        inputs=(
            positive("impeller_diameter_1", "Impeller diameter of the known tank.", "mm", "D_1"),
            positive("impeller_diameter_2", "Impeller diameter of the new tank.", "mm", "D_2"),
            positive("speed_1", "Speed in the known tank.", "rpm", "N_1"),
            Param(
                "criterion",
                "What stays the same: power per volume, tip speed, blend time (equal speed), Reynolds number, or the "
                "just suspended state of solids.",
                kind="choice",
                choices=tuple(EXPONENTS),
                required=False,
                default="power_per_volume",
                default_reason="the most common rule for turbulent blending and dispersion",
            ),
            positive("power_1", "Power in the known tank.", "kW", "P_1", required=False),
        ),
        outputs=(
            Output("speed_2", "Speed in the new tank.", "rpm", "N_2"),
            Output("power_2", "Power in the new tank.", "kW", "P_2"),
            Output("scale_factor", "Scale of the lengths.", "1", "s"),
            Output("volume_ratio", "Volume, new over known.", "1", "r_V"),
            Output("power_ratio", "Power, new over known.", "1", "r_P"),
            Output("specific_power_ratio", "Power per volume, new over known.", "1", "r_PV"),
            Output("tip_speed_ratio", "Tip speed, new over known.", "1", "r_u"),
            Output("reynolds_ratio", "Reynolds number, new over known.", "1", "r_Re"),
            Output("blend_time_ratio", "Blend time, new over known.", "1", "r_t"),
            Output("torque_ratio", "Torque, new over known.", "1", "r_T"),
        ),
        formulas=(
            "s = D_2/D_1, N_2 = N_1·s^(−x)",
            "x = 2/3 for equal power per volume, 1 for equal tip speed, 0 for equal blend time",
            "x = 2 for equal Reynolds number, 0.85 for just suspended solids",
            "r_V = s³, r_P = (N_2/N_1)³·s⁵, r_PV = r_P/s³",
            "r_u = (N_2/N_1)·s, r_Re = (N_2/N_1)·s²",
            "r_t = N_1/N_2, r_T = (N_2/N_1)²·s⁵",
            "P_2 = P_1·r_P",
        ),
        assumptions=(
            (
                "All lengths grow by the same factor, the liquid is the same and the flow is turbulent in both "
                "tanks, so that the power number and N·t of blending are constant."
            ),
        ),
        limitations=(
            (
                "Only one quantity can stay the same; the wall area per volume and with it the heat transfer "
                "always fall."
            ),
            ("Equal power per volume lengthens the blend time in the large tank."),
        ),
        sources=(
            SCALE_UP_GUIDE,
            ZWIETERING,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5004",
            "mechanical/S-5006",
        ),
        formula=_formula,
    )
)
