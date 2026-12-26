"""mechanical/X-5108 — mass transfer coefficient from a heat transfer coefficient."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import one_of, own, positive

CALC_ID = "mechanical/X-5108"


ANALOGY = own(
    "Equal factors j of heat and mass transfer",
    "The relation is known by the names of Chilton and Colburn. Its exponent 2/3 is that of the laminar boundary "
    "layer on a plate, where the heat and mass transfer numbers grow with the cube root of Pr and Sc.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "heat_coefficient", "mass_coefficient", "friction_factor")
    capacity, lewis = v["density"] * v["heat_capacity"], v["schmidt"] / v["prandtl"]
    factor, speed = lewis ** (2.0 / 3.0), v["velocity"]
    if name == "heat_coefficient":
        heat = v["heat_coefficient"]
    elif name == "mass_coefficient":
        heat = v["mass_coefficient"] * factor * capacity
    else:
        if speed is None:
            raise CalcError("missing_input", f"{CALC_ID}: velocity is missing.", hint="Friction needs the velocity.")
        heat = 0.5 * v["friction_factor"] * capacity * speed * v["prandtl"] ** (-2.0 / 3.0)
    mass = heat / (capacity * factor)
    out = {
        "mass_transfer_coefficient": mass,
        "heat_transfer_coefficient": heat,
        "lewis": lewis,
        "coefficient_ratio": factor,
    }
    if speed is not None:
        out["stanton_heat"], out["stanton_mass"] = heat / (capacity * speed), mass / speed
        out["j_factor"] = mass / speed * v["schmidt"] ** (2.0 / 3.0)
    if min(v["prandtl"], v["schmidt"]) < 0.5:
        ctx.warn("low_number", "Prandtl or Schmidt number below 0.5: the analogy is not proven there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chilton-Colburn analogy: mass transfer from heat transfer or friction and back",
        version="1.0.0",
        summary=(
            "Turns a heat transfer coefficient into the mass transfer coefficient of the same surface and flow, "
            "or the other way round, or finds both from the friction factor of a smooth surface."
        ),
        keywords=(
            "Chilton-Colburn analogy",
            "j factor",
            "heat and mass transfer analogy",
            "Lewis number mass transfer",
            "mass transfer coefficient from heat transfer coefficient",
            "Colburn factor",
            "奇尔顿-柯尔本类比",
            "传热传质类比",
            "j因子",
            "由传热系数求传质系数",
            "刘易斯数",
            "三传类比",
        ),
        inputs=(
            positive("heat_coefficient", "Heat transfer coefficient.", "W/(m**2*K)", "h", required=False),
            positive("mass_coefficient", "Mass transfer coefficient.", "m/s", "k_c", required=False),
            positive(
                "friction_factor",
                "Fanning friction factor of a smooth surface; needs the velocity.",
                "1",
                "f_F",
                required=False,
                hard_max=1.0,
            ),
            positive("density", "Density of the fluid.", "kg/m**3", "ρ"),
            positive("heat_capacity", "Specific heat capacity.", "J/(kg*K)", "c_p"),
            positive("prandtl", "Prandtl number.", "1", "Pr"),
            positive("schmidt", "Schmidt number of the substance that passes.", "1", "Sc"),
            positive("velocity", "Velocity of the fluid.", "m/s", "w", required=False),
        ),
        outputs=(
            Output("mass_transfer_coefficient", "Mass transfer coefficient.", "m/s", "k_u"),
            Output("heat_transfer_coefficient", "Heat transfer coefficient.", "W/(m**2*K)", "h_u"),
            Output("lewis", "Lewis number Sc/Pr.", "1", "Le"),
            Output("coefficient_ratio", "h/(ρ·c_p·k_c), equal to 1 in the relation of Lewis.", "1", "r_L"),
            Output("j_factor", "Factor j of heat and mass transfer.", "1", "j"),
            Output("stanton_heat", "Stanton number of heat transfer.", "1", "St_h"),
            Output("stanton_mass", "Stanton number of mass transfer.", "1", "St_m"),
        ),
        formulas=(
            "j = h/(ρ·c_p·w)·Pr^(2/3) = (k_c/w)·Sc^(2/3)",
            "k_c = h/(ρ·c_p)·(Pr/Sc)^(2/3)",
            "Le = Sc/Pr, r_L = Le^(2/3)",
            "smooth surface along the flow: j = f_F/2",
            "St_h = h/(ρ·c_p·w), St_m = k_c/w",
        ),
        assumptions=(
            "The same surface, shape and flow for both.",
            "A low rate of mass transfer in a turbulent flow or a laminar boundary layer.",
        ),
        limitations=(
            (
                "The friction factor may be used only where no drag of shape exists: not for packing, spheres or "
                "tubes across the flow. Heat and mass transfer stay alike there."
            ),
            "Best for Prandtl and Schmidt numbers between about 0.6 and a few thousand; not for liquid metals.",
            "For fast evaporation correct the coefficient for the drift, see mechanical/X-5106.",
        ),
        sources=(ANALOGY,),
        related=(
            "mechanical/X-1105",
            "mechanical/X-5102",
            "mechanical/X-5101",
            "mechanical/D-4001",
        ),
        formula=_formula,
    )
)
