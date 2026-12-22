"""mechanical/M-3103 — reference viscosity and viscosity ratio of a rolling bearing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional
from ._viscosity import WALTHER, WaltherLine, grade

CALC_ID = "mechanical/M-3103"
NTN = Source(
    title="NTN: Ball and Roller Bearings, catalogue 2203/E",
    publisher="NTN Corporation",
    license_status="cite_only",
    section="3.3, equations 3.9 to 3.11 (page A-25)",
    url="https://ntnamericas.com/wp-content/uploads/2020/12/2203E_Web.pdf",
    note="Reference viscosity of ISO 281:2007; the same formulas stand in the brochure The element that rolls the bearing of "
    "Klüber Lubrication. ISO 281:2007 itself was not read.",
)


def reference_viscosity(speed: float, mean: float) -> float:
    if speed < 1000.0:
        return 45000.0 * speed**-0.83 * mean**-0.5
    return 4500.0 * speed**-0.5 * mean**-0.5


def _formula(v, ctx):
    mean = v["mean_diameter"]
    if mean is None:
        need(CALC_ID, v, "the mean diameter", "bore", "outside_diameter")
        if v["outside_diameter"] <= v["bore"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outside diameter is not larger than the bore.",
                hint="bore and outside_diameter are the boundary dimensions of the bearing.",
            )
        mean = (v["bore"] + v["outside_diameter"]) / 2.0
    elif v["bore"] is not None or v["outside_diameter"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: the mean diameter is given together with bore or outside_diameter.",
            hint="Give mean_diameter, or bore and outside_diameter.",
        )
    reference = reference_viscosity(v["speed"], mean)
    wanted = v["wanted_ratio"] * reference
    out = {"reference_viscosity": reference, "needed_viscosity": wanted, "mean_diameter_result": mean}
    actual = v["viscosity"]
    grades = [v["viscosity_40"], v["viscosity_100"]]
    if any(g is not None for g in grades):
        need(CALC_ID, v, "the oil at working temperature", "viscosity_40", "viscosity_100", "temperature")
        if actual is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: viscosity is given together with the values at 40 °C and 100 °C.",
                hint="Give the viscosity at working temperature, or the data sheet values with the temperature.",
            )
        line = WaltherLine(CALC_ID, (40.0, grades[0]), (100.0, grades[1]))
        actual = line.viscosity(v["temperature"])
        out["highest_temperature"] = line.temperature(wanted)
    if actual is not None:
        ratio = actual / reference
        out.update(viscosity_at_work=actual, viscosity_ratio=ratio)
        if ratio < 0.4:
            ctx.warn(
                "thin_film", "Below κ = 0.4 metal touches metal. Use a thicker oil and extreme-pressure additives."
            )
        elif ratio < 1.0:
            ctx.warn("mixed_film", "Below κ = 1 the oil film does not fully part the surfaces.")
        elif ratio > 4.0:
            ctx.warn("thick_oil", "Above κ = 4 a thicker oil brings no more life, only more friction and heat.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity ratio of a rolling bearing",
        version="1.0.0",
        summary="Reference viscosity ν1 that a rolling bearing needs at its speed, the viscosity ratio κ of the chosen oil and the "
        "highest temperature at which the oil is thick enough.",
        keywords=(
            "viscosity ratio kappa",
            "reference viscosity bearing",
            "nu1 rated viscosity",
            "bearing oil viscosity selection",
            "required viscosity rolling bearing",
            "粘度比",
            "参考粘度",
            "轴承所需粘度",
            "轴承润滑油粘度",
            "kappa 值",
        ),
        inputs=(
            positive("speed", "Speed of the bearing.", "rpm", "n"),
            optional(
                "mean_diameter", "Mean diameter of the bearing, or bore and outside diameter instead.", "mm", "d_m"
            ),
            optional("bore", "Bore of the bearing.", "mm", "d"),
            optional("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            optional("viscosity", "Kinematic viscosity of the oil at working temperature.", "mm**2/s", "ν"),
            grade("viscosity_40", 40, "ν_40"),
            grade("viscosity_100", 100, "ν_100"),
            Param(
                "temperature",
                "Working temperature of the bearing, with the values at 40 °C and 100 °C.",
                unit="degC",
                symbol="t",
                required=False,
                hard_min=-60.0,
                hard_max=250.0,
            ),
            Param(
                "wanted_ratio",
                "Viscosity ratio that is wanted.",
                symbol="κ_w",
                default=1.0,
                default_reason="just enough for a separating film",
                hard_min=0.1,
                hard_max=4.0,
            ),
        ),
        outputs=(
            Output("reference_viscosity", "Reference viscosity.", "mm**2/s", "ν_1"),
            Output("viscosity_ratio", "Viscosity ratio.", "1", "κ"),
            Output("viscosity_at_work", "Viscosity of the oil at working temperature.", "mm**2/s", "ν_t"),
            Output("needed_viscosity", "Viscosity at working temperature for the wanted ratio.", "mm**2/s", "ν_req"),
            Output(
                "highest_temperature", "Temperature at which the oil just reaches the wanted ratio.", "degC", "t_max"
            ),
            Output("mean_diameter_result", "Mean diameter that was used.", "mm", "d_m,u"),
        ),
        formulas=(
            "d_m = (d + D)/2",
            "ν_1 = 45000·n^(−0.83)·d_m^(−0.5) for n < 1000 rpm",
            "ν_1 = 4500·n^(−0.5)·d_m^(−0.5) for n ≥ 1000 rpm",
            "κ = ν_t/ν_1, ν_req = κ_w·ν_1",
            "ν_t from ν_40 and ν_100: log log(ν + 0.7) = A − B·log T",
        ),
        assumptions=(
            "n in rpm, d_m in mm and ν in mm²/s. Usual surface finish of the raceways.",
            "Mineral oil, or the base oil of a grease.",
        ),
        limitations=(
            "The two formulas differ by 1 % at 1000 rpm.",
            "Synthetic oils with another density or pressure behaviour need a correction that is not made here.",
            "For a grease use the viscosity of its base oil. Additives that work below κ = 1 are not credited.",
        ),
        sources=(NTN, WALTHER),
        related=("mechanical/M-3102", "mechanical/M-3104", "mechanical/F-1103"),
        formula=_formula,
    )
)
