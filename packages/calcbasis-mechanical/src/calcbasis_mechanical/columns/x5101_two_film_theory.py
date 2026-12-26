"""mechanical/X-5101 — two-film theory."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import fraction, inner_fraction, positive

CALC_ID = "mechanical/X-5101"


FILMS = Source(
    title="Overall mass transfer coefficients, equations 3.76 to 3.89",
    publisher="NPTEL, Indian Institute of Technology Guwahati, Mass Transfer Operation I",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module3/lec8.pdf",
    note="Open lecture notes.",
)


def _formula(v, ctx):
    m, films, measured = v["slope"], ("gas_film", "liquid_film"), ("overall_gas_known", "known_gas_share")
    given = [name for name in films if v[name] is not None]
    known = [name for name in measured if v[name] is not None]
    if bool(given) == bool(known) or max(len(given), len(known)) < 2:
        raise CalcError(
            "invalid_value" if given and known else "missing_input",
            f"{CALC_ID}: give both film coefficients, or a measured overall coefficient with its gas share.",
            hint=f"Either {', '.join(films)} or {', '.join(measured)}.",
        )
    if given:
        gas, liquid = v["gas_film"], v["liquid_film"]
    else:
        gas = v["overall_gas_known"] / v["known_gas_share"]
        liquid = m * v["overall_gas_known"] / (1.0 - v["known_gas_share"])
    overall = 1.0 / (1.0 / gas + m / liquid)
    share = overall / gas
    out = {
        "overall_gas": overall,
        "overall_liquid": m * overall,
        "gas_share": share,
        "gas_film_used": gas,
        "liquid_film_used": liquid,
    }
    if (v["gas_fraction"] is None) != (v["liquid_fraction"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the flux needs both compositions.", hint="Give both or none.")
    if v["gas_fraction"] is not None:
        y, x = v["gas_fraction"], v["liquid_fraction"]
        flux = overall * (y - m * x)
        out.update(flux=flux, interface_gas=y - flux / gas, interface_liquid=x + flux / liquid)
        if v["interfacial_area"] is not None:
            out["volumetric_rate"] = flux * v["interfacial_area"]
        if max(y, x) > 0.1:
            ctx.warn("not_dilute", "More than 10 % solute: the flow of the solute itself changes the coefficients.")
        if flux < 0.0:
            ctx.warn("stripping", "The solute leaves the liquid: this is stripping, not absorption.")
    if share > 0.9:
        ctx.warn("gas_film_controls", "More than 90 % of the resistance is in the gas film: improve the gas side.")
    elif share < 0.1:
        ctx.warn("liquid_film_controls", "More than 90 % of the resistance is in the liquid film.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=("Two-film theory: overall mass transfer coefficients, controlling film and composition at the interface"),
        version="1.0.0",
        summary=(
            "Overall coefficients of mass transfer from those of the gas and the liquid film, the share of the "
            "resistance in each film, the flux and the composition at the interface; also the film coefficients "
            "from a measured overall one."
        ),
        keywords=(
            "two-film theory",
            "overall mass transfer coefficient",
            "gas film controlling",
            "liquid film controlling",
            "interfacial composition",
            "individual film coefficients",
            "resistance to mass transfer",
            "双膜理论",
            "总传质系数",
            "气膜控制",
            "液膜控制",
            "界面浓度",
            "传质阻力",
        ),
        inputs=(
            positive("slope", "Slope m of the equilibrium line y = m·x.", "1", "m"),
            positive("gas_film", "Coefficient of the gas film.", "mol/(m**2*s)", "k_y", required=False),
            positive("liquid_film", "Coefficient of the liquid film.", "mol/(m**2*s)", "k_x", required=False),
            positive(
                "overall_gas_known",
                "Measured overall coefficient based on the gas; replaces the film coefficients.",
                "mol/(m**2*s)",
                "K_m",
                required=False,
            ),
            inner_fraction(
                "known_gas_share",
                "Share of the resistance in the gas film, with the measured coefficient.",
                "s_m",
                required=False,
            ),
            fraction("gas_fraction", "Mole fraction of the solute in the bulk of the gas.", "y", required=False),
            fraction("liquid_fraction", "Mole fraction of the solute in the bulk of the liquid.", "x", required=False),
            positive("interfacial_area", "Interface per volume of the column.", "1/m", "a", required=False),
        ),
        outputs=(
            Output("overall_gas", "Overall coefficient based on the gas.", "mol/(m**2*s)", "K_y"),
            Output("overall_liquid", "Overall coefficient based on the liquid.", "mol/(m**2*s)", "K_x"),
            Output("gas_share", "Share of the resistance in the gas film.", "1", "s_G"),
            Output("gas_film_used", "Coefficient of the gas film.", "mol/(m**2*s)", "k_G"),
            Output("liquid_film_used", "Coefficient of the liquid film.", "mol/(m**2*s)", "k_L"),
            Output("flux", "Flux into the liquid; negative when the solute leaves it.", "mol/(m**2*s)", "N_A"),
            Output("interface_gas", "Mole fraction at the interface, gas side.", "1", "y_i"),
            Output("interface_liquid", "Mole fraction at the interface, liquid side.", "1", "x_i"),
            Output("volumetric_rate", "Transfer per volume of the column.", "mol/(m**3*s)", "r_V"),
        ),
        formulas=(
            "1/K_y = 1/k_y + m/k_x",
            "1/K_x = 1/(m·k_y) + 1/k_x, K_x = m·K_y",
            "s_G = K_y/k_y",
            "N_A = K_y·(y − m·x) = k_y·(y − y_i) = k_x·(x_i − x)",
            "from a measurement: k_y = K_m/s_m, k_x = m·K_m/(1 − s_m)",
            "r_V = N_A·a",
        ),
        assumptions=(
            "Equilibrium at the interface and a straight equilibrium line between both compositions.",
            "A dilute solute, so that its own flow does not matter.",
        ),
        limitations=(
            (
                "For a curved equilibrium line the slope between interface and bulk has to be used; repeat the "
                "calculation with it."
            ),
            "Surface-active substances and solid films add a resistance at the interface.",
            "A reaction in the liquid raises its film coefficient: see mechanical/X-5203.",
        ),
        sources=(FILMS,),
        related=(
            "mechanical/X-5102",
            "mechanical/X-5106",
            "mechanical/X-5203",
            "mechanical/X-1501",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)
