"""mechanical/N-8507 — time a food needs to freeze."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-8507"


_SHAPES = {"slab": (0.5, 0.125), "cylinder": (0.25, 0.0625), "sphere": (1.0 / 6.0, 1.0 / 24.0)}


def _formula(v, ctx):
    p_factor, r_factor = _SHAPES[v["shape"]]
    size = v["thickness"] / 1000.0
    difference = v["freezing_temperature"] - v["medium_temperature"]
    if difference <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The medium is not colder than the temperature the food freezes at, so it never freezes.",
            hint="Give a medium below the freezing temperature of the food.",
        )
    front = v["density"] * v["latent_heat"] * 1000.0 / difference
    surface = front * p_factor * size / v["surface_coefficient"]
    conduction = front * r_factor * size**2 / v["conductivity"]
    total = surface + conduction
    out = {
        "time": total / 3600.0,
        "surface_part": surface / 3600.0,
        "conduction_part": conduction / 3600.0,
        "surface_share": surface / total,
        "shape_p": p_factor,
        "shape_r": r_factor,
        "driving_difference": difference,
        "heat_removed": v["latent_heat"],
        "biot_number": v["surface_coefficient"] * size / v["conductivity"],
    }
    if v["capacity"] is not None:
        out["mass_rate"] = v["capacity"] * 1000.0 * 3600.0 / (v["latent_heat"] * 1000.0)
    if out["biot_number"] < 0.1:
        ctx.warn(
            "film_controls",
            "The film outside the food takes nearly the whole of the time, so the answer hangs on the surface coefficient alone.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freezing time of a food by Plank: slab, cylinder and sphere",
        version="1.0.0",
        summary=(
            "Time a food needs to freeze by Plank's model: the latent heat moves out through the frozen layer and "
            "the surface film while the front moves inwards at the freezing temperature, with the shape factors "
            "of a slab, a cylinder and a sphere, and the share that each resistance takes."
        ),
        keywords=(
            "Plank freezing time",
            "freezing of food",
            "quasi steady phase change",
            "shape factor of freezing",
            "cold store freezing",
            "冻结时间",
            "普朗克公式",
            "食品冻结",
            "相变准稳态",
            "冷库冻结",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the piece that is frozen. The thickness is the full thickness of a slab cooled from both sides, or the diameter of a cylinder or a sphere.",
                kind="choice",
                choices=["slab", "cylinder", "sphere"],
                default="slab",
                default_reason="a slab cooled from both sides",
            ),
            Param(
                "thickness",
                "Thickness of the slab, or the diameter of the cylinder or the sphere.",
                unit="mm",
                symbol="a",
                hard_min=0.1,
                hard_max=2000.0,
            ),
            Param(
                "density",
                "Density of the food.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=100.0,
                hard_max=2000.0,
                default=1000.0,
                default_reason="a food that is mostly water",
            ),
            Param(
                "latent_heat",
                "Latent heat the food gives off while it freezes, for every kg.",
                unit="kJ/kg",
                symbol="L",
                hard_min=1.0,
                hard_max=500.0,
                default=250.0,
                default_reason="a food of about three quarters water",
            ),
            Param(
                "freezing_temperature",
                "Temperature the food freezes at.",
                unit="degC",
                symbol="t_f",
                hard_min=-40.0,
                hard_max=10.0,
                default=-1.0,
                default_reason="a food that is mostly water with some salt and sugar in it",
            ),
            Param(
                "medium_temperature",
                "Temperature of the air, the brine or the plate that takes the heat away.",
                unit="degC",
                symbol="t_m",
                hard_min=-60.0,
                hard_max=5.0,
            ),
            Param(
                "surface_coefficient",
                "Heat transfer coefficient between the food and the medium.",
                unit="W/(m**2*K)",
                symbol="h",
                hard_min=0.1,
                hard_max=5000.0,
            ),
            Param(
                "conductivity",
                "Thermal conductivity of the food after it is frozen.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.01,
                hard_max=5.0,
                default=1.2,
                default_reason="a frozen food that is mostly ice",
            ),
            Param(
                "capacity",
                "Cooling the plant has to give, to report how much food it can freeze at once. Leave it out where only the time is looked for.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("time", "Time the food needs to freeze.", "h", "τ"),
            Output("surface_part", "Part of the time that the film outside the food takes.", "h", "τ_h"),
            Output("conduction_part", "Part of the time that the frozen layer takes.", "h", "τ_k"),
            Output("surface_share", "Share of the time that the film takes.", "1", "x_h"),
            Output("shape_p", "Factor P of the shape.", "1", "P"),
            Output("shape_r", "Factor R of the shape.", "1", "R"),
            Output("driving_difference", "Difference between the freezing temperature and the medium.", "K", "ΔT"),
            Output("heat_removed", "Heat that is taken out of one kg while it freezes.", "kJ/kg", "q"),
            Output("mass_rate", "Food the plant can freeze in an hour with the cooling that is given.", "kg/h", "m"),
            Output(
                "biot_number", "Biot number of the piece, with the thickness and the frozen conductivity.", "1", "Bi"
            ),
        ),
        formulas=(
            "τ = ρ·L/(t_f − t_m)·(P·a/h + R·a²/k)",
            "slab: P = 1/2, R = 1/8",
            "cylinder: P = 1/4, R = 1/16",
            "sphere: P = 1/6, R = 1/24",
        ),
        assumptions=(
            (
                "The food is already at its freezing temperature when the clock starts, so only the latent heat is "
                "taken out. The heat of cooling it down to that point and of cooling the ice afterwards is not in the "
                "time."
            ),
            "The whole of the latent heat comes out at one temperature, which is what the model assumes.",
            (
                "The frozen layer conducts steadily at every moment, which is the quasi steady step of the model, and "
                "its conductivity and density do not change."
            ),
            "The piece is large in its other two directions, so the heat leaves it one way only.",
        ),
        limitations=(
            (
                "Plank's model gives a shorter time than a measurement, usually by a tenth to a third, because the "
                "sensible heat before and after the freezing is left out and because food does not freeze at a single "
                "temperature."
            ),
            (
                "The three pairs of factors are the ones that follow from the model for the three shapes. A box or an "
                "irregular piece needs the factors of its own shape, which are in the literature."
            ),
            (
                "The conductivity to use is the one of the frozen food, which is two to four times the one of the "
                "fresh food."
            ),
            (
                "The time is for the thermal centre to reach the freezing temperature, not for the whole piece to "
                "reach the temperature of the store."
            ),
        ),
        sources=(
            own(
                "Freezing time by the model of Plank",
                "The latent heat passes out through the frozen layer and the surface film while the front moves inwards at the freezing temperature. Integrating that balance over the half thickness gives the two terms and the factors P and R of each shape.",
            ),
        ),
        related=(
            "mechanical/N-8501",
            "mechanical/N-8504",
            "mechanical/N-8505",
            "mechanical/H-6104",
        ),
        formula=_formula,
    )
)
