"""mechanical/D-5006 — loading of an extractant from two equilibrium points."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import LOADING, positive, scope_error

CALC_ID = "mechanical/D-5006"


def _formula(v, ctx):
    x1, x2 = v["aqueous_1"], v["aqueous_2"]
    r1, r2 = x1 / v["organic_1"], x2 / v["organic_2"]
    if not x1 < x2 * (1.0 - 1e-6):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the second point must have a higher concentration in water than the first.",
            hint="Order the two points by the aqueous concentration.",
        )
    slope = (r2 - r1) / (x2 - x1)
    start = r1 - slope * x1
    if slope <= 1e-9 * r1 / x1 or start <= 1e-9 * r1:
        raise scope_error(
            CALC_ID,
            "the two points do not lie on a curve that levels off.",
            "The organic phase must rise with the aqueous one, but less than in proportion. Check the analyses.",
        )
    greatest = 1.0 / slope
    x = v["aqueous"]
    y = x / (start + slope * x)
    if not x1 <= x <= x2:
        ctx.warn("extrapolated", "The concentration lies outside the two measured points.")
    out = {
        "organic": y,
        "greatest_loading": greatest,
        "equilibrium_constant": slope / start,
        "loading_share": y / greatest,
        "distribution_ratio": y / x,
        "dilute_distribution_ratio": 1.0 / start,
    }
    if v["extractant_molarity"] is not None:
        if v["metal_molar_mass"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: extractant_molarity needs metal_molar_mass.",
                hint="Give both or neither.",
            )
        out["extractant_per_metal"] = v["extractant_molarity"] * v["metal_molar_mass"] / greatest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Loading of an extractant: isotherm from two points",
        version="1.0.0",
        summary=(
            "Greatest loading of an organic phase and its isotherm from two measured equilibrium points, and with "
            "it the organic concentration, the loading and the distribution ratio at any aqueous concentration."
        ),
        keywords=(
            "extraction isotherm",
            "extractant loading capacity",
            "maximum loading",
            "Langmuir isotherm extraction",
            "copper isotherm",
            "萃取等温线",
            "饱和容量",
            "负载容量",
            "萃取剂负载",
            "有机相负载",
        ),
        inputs=(
            positive("aqueous_1", "First point, solute in the aqueous phase.", "kg/m**3", "X_1"),
            positive("organic_1", "First point, solute in the organic phase.", "kg/m**3", "Y_1"),
            positive(
                "aqueous_2", "Second point, solute in the aqueous phase. Greater than the first.", "kg/m**3", "X_2"
            ),
            positive("organic_2", "Second point, solute in the organic phase.", "kg/m**3", "Y_2"),
            positive("aqueous", "Aqueous concentration for which the loading is wanted.", "kg/m**3", "X"),
            positive(
                "extractant_molarity",
                "Extractant in the organic phase, for the molar ratio at full loading.",
                "mol/L",
                "c_e",
                required=False,
            ),
            positive("metal_molar_mass", "Molar mass of the solute.", "g/mol", "M_s", required=False),
        ),
        outputs=(
            Output("organic", "Organic concentration in balance with it.", "kg/m**3", "Y"),
            Output("greatest_loading", "Organic concentration at full loading.", "kg/m**3", "Y_m"),
            Output("equilibrium_constant", "Constant of the isotherm.", "m**3/kg", "K_L"),
            Output("loading_share", "Loading over the greatest loading.", "1", "y_L"),
            Output("distribution_ratio", "Organic over aqueous concentration.", "1", "D"),
            Output("dilute_distribution_ratio", "The same for a very weak solution.", "1", "D_0"),
            Output("extractant_per_metal", "Moles of extractant per mole of solute at full loading.", "1", "R_e"),
        ),
        formulas=(
            "X/Y = 1/(Y_m·K_L) + X/Y_m through both points",
            "1/Y_m = (X_2/Y_2 − X_1/Y_1)/(X_2 − X_1), 1/D_0 = X_1/Y_1 − X_1/Y_m, K_L = D_0/Y_m",
            "Y = Y_m·K_L·X/(1 + K_L·X)",
            "y_L = Y/Y_m, D = Y/X",
            "R_e = c_e·M_s/Y_m",
        ),
        assumptions=(
            ("Every place on the extractant takes one unit of solute, and all places are alike."),
            ("The pH of the aqueous phase is the same at equilibrium in all points."),
        ),
        limitations=(
            (
                "For a metal that sets acid free the pH falls as the loading rises. Then measure the whole "
                "isotherm at your phase ratio."
            ),
            ("Two points give no check: use a third one to see whether the curve fits."),
        ),
        sources=(LOADING,),
        related=(
            "mechanical/D-5001",
            "mechanical/D-5005",
            "mechanical/D-5103",
        ),
        formula=_formula,
    )
)
