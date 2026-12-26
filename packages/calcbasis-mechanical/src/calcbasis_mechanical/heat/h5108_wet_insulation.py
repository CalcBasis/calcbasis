"""mechanical/H-5108 — thermal conductance of insulation that has taken up water."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import coefficient, positive, scope_error

CALC_ID = "mechanical/H-5108"

NBS_WET_ROOFS = Source(
    title="The effect of moisture on the thermal conductance of roofing systems, NBS Building Science Series 123",
    publisher="National Bureau of Standards",
    year=1980,
    license_status="method_cited",
    section="Section 5, tables 3 and 5, figures 5 and 8 to 16",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/BSS/nbsbuildingscience123.pdf",
    note="Read for the curves of conductance and of its ratio against the water content, for the dry conductances and "
    "for the range of the tests.",
)

BTU = 5.678263  # W/(m²·K) in one Btu/(h·ft²·°F)
# Of each board: dry conductance, curve of the wet conductance (both in Btu/(h·ft²·°F)), curve of the ratio to the dry
# one, scatter of that ratio (standard deviation), highest water content of the tests in % by volume.
BOARDS = {
    ("glass_fiber", "25_mm"): (
        0.256,
        (0.258571, -0.000957572, 0.00139389),
        (0.994558, -0.00463115, 0.00565024),
        0.169,
        20.0,
    ),
    ("glass_fiber", "50_mm"): (
        0.111,
        (0.118008, -0.000277890, 0.000610987),
        (1.06973, -0.00251317, 0.00553837),
        0.526,
        18.0,
    ),
    ("perlite", "25_mm"): (
        0.341,
        (0.372569, 0.0189125, -0.0000871547),
        (1.10677, 0.0554255, -0.000258881),
        0.0802,
        57.0,
    ),
    ("perlite", "50_mm"): (
        0.176,
        (0.212833, 0.0119370, -0.0000508645),
        (1.18729, 0.0700821, -0.000371967),
        0.141,
        44.0,
    ),
    ("fiberboard", "25_mm"): (
        0.330,
        (0.373006, 0.0122040, -0.0000617180),
        (1.09595, 0.0358573, -0.000181341),
        0.0564,
        37.0,
    ),
    ("fiberboard", "50_mm"): (
        0.173,
        (0.195819, 0.0100616, -0.000330270),
        (1.11148, 0.0571105, -0.00187464),
        0.0804,
        17.0,
    ),
    ("polystyrene", "25_mm"): (0.258, (0.288351, 0.0119111, 0.0), (1.05596, 0.0436193, 0.0), 0.125, 50.0),
    ("polystyrene", "50_mm"): (
        0.131,
        (0.129210, 0.00245697, 0.0000609823),
        (0.986572, 0.0187599, 0.000465623),
        0.0206,
        29.0,
    ),
    ("polyurethane", "25_mm"): (
        0.168,
        (0.160161, 0.00719091, 0.000163073),
        (1.01765, 0.0456906, 0.00103615),
        0.234,
        53.0,
    ),
    ("polyurethane", "50_mm"): (
        0.0795,
        (0.0730231, -0.000481150, 0.000501665),
        (0.918235, -0.00605768, 0.00630970),
        0.0292,
        5.0,
    ),
}


def _curve(c: tuple[float, float, float], x: float) -> float:
    return c[0] + c[1] * x + c[2] * x * x


def _water(v) -> float:
    if v["water_content"] is not None:
        if v["water_mass"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: water_content and water_mass say the same thing twice.",
                hint="Give one of them.",
            )
        return v["water_content"]
    if v["water_mass"] is None or v["thickness"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the water in the board is not given.",
            hint="Give water_content in % by volume, or water_mass per area with the thickness of the board.",
        )
    return 100.0 * v["water_mass"] / v["thickness"]


def _formula(v, ctx):
    dry, wet_curve, ratio_curve, scatter, highest = BOARDS[v["insulation"], v["board"]]
    water = _water(v)
    if water > highest * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"The tests of this board end at {highest:.0f} % of water by volume; {water:.1f} % is given.",
            "Take the board as useless when it is wetter, and replace it.",
        )
    ratio = _curve(ratio_curve, water)
    if v["dry_conductance"] is None:
        dry, wet = dry * BTU, _curve(wet_curve, water) * BTU
    else:
        dry = v["dry_conductance"]
        wet = ratio * dry
    if ratio < 1.0:
        ctx.warn("nearly_dry", "So little water changes less than the scatter of the tests: take the dry value.")
    out = {
        "water_content": water,
        "conductance_ratio": ratio,
        "ratio_scatter": scatter,
        "dry_conductance": dry,
        "wet_conductance": wet,
        "dry_resistance": 1.0 / dry,
        "wet_resistance": 1.0 / wet,
        "resistance_left": dry / wet,
    }
    if v["temperature_difference"] is not None:
        rest = v["other_resistance"]
        out["dry_flux"] = v["temperature_difference"] / (1.0 / dry + rest)
        out["wet_flux"] = v["temperature_difference"] / (1.0 / wet + rest)
        out["extra_flux"] = out["wet_flux"] - out["dry_flux"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wet insulation boards: loss of thermal resistance with the water content",
        version="1.0.0",
        summary=(
            "How much the conductance of a roof insulation board grows when it takes up water: glass fibre, perlite, "
            "wood fibre, polystyrene and polyurethane boards of 25 and 50 mm, from measured curves, with the "
            "resistance that is left and the extra heat flux."
        ),
        keywords=(
            "wet insulation heat loss",
            "moisture effect on thermal conductivity",
            "wet roof insulation R-value",
            "water in insulation",
            "thermal resistance ratio wet dry",
            "roof moisture survey",
            "保温材料受潮",
            "湿保温层热阻",
            "含水率 导热系数",
            "屋面保温层进水",
            "受潮后热损失",
            "保温板含水",
        ),
        inputs=(
            Param(
                "insulation",
                "Kind of board; polystyrene is expanded, fiberboard is of wood fibre.",
                kind="choice",
                choices=("glass_fiber", "perlite", "fiberboard", "polystyrene", "polyurethane"),
            ),
            Param(
                "board",
                "Nominal thickness of the board: 25 mm (1 in) or 50 mm (2 in).",
                kind="choice",
                choices=("25_mm", "50_mm"),
            ),
            Param(
                "water_content",
                "Volume of the water as a percentage of the volume of the board.",
                unit="%",
                symbol="w",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "water_mass",
                "Instead of water_content: mass of the water per area of the board.",
                unit="kg/m**2",
                symbol="m_w",
                hard_min=0.0,
                required=False,
            ),
            positive("thickness", "Real thickness of the board, with water_mass.", "mm", "s", required=False),
            coefficient(
                "dry_conductance",
                "Conductance of your dry board, k/s; without it the tested roof specimen counts.",
                "C_d",
                required=False,
            ),
            Param(
                "temperature_difference",
                "Difference between inside and outside, for the heat flux.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "other_resistance",
                "Resistance of the deck and the two surface films together, for the heat flux.",
                unit="m**2*K/W",
                symbol="R_o",
                hard_min=0.0,
                default=0.0,
                default_reason="the board alone",
            ),
        ),
        outputs=(
            Output("water_content", "Water as a percentage of the volume of the board.", "%", "w"),
            Output("conductance_ratio", "Wet conductance over dry conductance, from the curve.", "1", "r"),
            Output("ratio_scatter", "Standard deviation of the tests about that curve.", "1", "s_r"),
            Output("dry_conductance", "Conductance of the dry board.", "W/(m**2*K)", "C_d"),
            Output("wet_conductance", "Conductance with the water.", "W/(m**2*K)", "C_w"),
            Output("dry_resistance", "Resistance of the dry board.", "m**2*K/W", "R_d"),
            Output("wet_resistance", "Resistance with the water.", "m**2*K/W", "R_w"),
            Output("resistance_left", "Part of the dry resistance that is left.", "1", "R_w/R_d"),
            Output("dry_flux", "Heat flux through the dry roof.", "W/m**2", "q_d"),
            Output("wet_flux", "Heat flux through the wet roof.", "W/m**2", "q_w"),
            Output("extra_flux", "Heat flux that the water adds.", "W/m**2", "Δq"),
        ),
        formulas=(
            "w = 100·m_w/(ρ_w·s), ρ_w = 1000 kg/m³",
            "r = b_0 + b_1·w + b_2·w²",
            "C_w = r·C_d with your own C_d; else C_w = a_0 + a_1·w + a_2·w² of the tested roof",
            "R_d = 1/C_d, R_w = 1/C_w",
            "q = Δt/(1/C + R_o) for C = C_d and C = C_w, Δq = q_w − q_d",
        ),
        assumptions=(
            "The water is spread as it was in the tests, where vapour drove it into boards under a bitumen membrane.",
            "The mean temperature is about 24 °C, as in the tests.",
            "The tested roof is the board with its bitumen membrane; surface films are not in it.",
        ),
        limitations=(
            "The scatter of the tests is wide for glass fibre: see ratio_scatter.",
            "Frozen boards, and water that moves to and fro with the sun, carry more or less heat than this.",
            "The boards are those of about 1980. For others of the same kind use the ratio with your own dry value.",
            "Pipe insulation and loose fill were not tested.",
        ),
        sources=(NBS_WET_ROOFS,),
        related=("mechanical/H-1001", "mechanical/H-7301", "mechanical/H-7304", "mechanical/H-5105"),
        formula=_formula,
    )
)
