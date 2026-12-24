"""mechanical/T-8102 — standing and withdrawal loss of a floating roof tank (AP-42, 7.1.3.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._vapour import FT, LB, LIQUID_INPUTS, PSI, VAPOR_MASS, WEATHER, Liquid, ap42, celsius, temperatures

CALC_ID = "mechanical/T-8102"
MPH = 0.44704  # m/s
BARREL = 0.158987294928  # m³
LB_GAL = 119.826427317  # kg/m³ in one lb/gal
CLINGAGE = {"light_rust": 0.0015, "dense_rust": 0.0075, "gunite_lining": 0.15}  # bbl/1000 ft²
CLINGAGE_CRUDE = {"light_rust": 0.006, "dense_rust": 0.03, "gunite_lining": 0.6}
KINDS = {
    "internal": "internal_floating",
    "external_pontoon": "external_pontoon",
    "external_double_deck": "external_double",
}


def _formula(v, ctx):
    d, internal = v["diameter"] / FT, v["roof_type"] == "internal"
    if not internal and (v["deck_seams"] == "bolted" or v["column_count"] > 0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: external floating roofs have welded decks and no roof columns.",
            hint="Use deck_seams welded and column_count 0, or roof_type internal.",
        )
    wind = 0.0
    if not internal:
        if v["wind_speed"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an external floating roof needs wind_speed.",
                hint="Give the yearly average at 10 m height.",
            )
        wind = v["wind_speed"] / MPH
        if wind > 15.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the loss factors hold for average wind below 6.7 m/s (15 mph).",
                hint="Use the yearly average, not a gust.",
            )
    t = temperatures(CALC_ID, v, KINDS[v["roof_type"]], v["shell_height"] / v["diameter"])
    liquid, air = Liquid(CALC_ID, v), v["atmospheric_pressure"] / PSI
    p = liquid.pressure(t["surface"])
    if p >= air:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid boils at its surface temperature.",
            hint="AP-42 does not cover boiling stocks. Use a pressure tank.",
        )
    liquid.warn(ctx, t["surface"])
    crude = v["liquid"] == "crude_rvp" or v["crude_oil"] == "yes"
    function = (p / air) / (1.0 + math.sqrt(1.0 - p / air)) ** 2
    vapor = function * liquid.vapor_mass(t["surface"], v["vapor_molar_mass"]) * (0.4 if crude else 1.0)

    blown = lambda b, w, n: b * w**n if w > 0.0 else 0.0  # noqa: E731
    rim = (v["rim_factor_a"] + blown(v["rim_factor_b"], wind, v["rim_exponent"])) * d * vapor
    fittings = sum(
        row["count"] * (row["factor_a"] + blown(row["factor_b"], 0.7 * wind, row["exponent"])) for row in v["fittings"]
    )
    seams = 0.14 * v["seam_length_factor"] * FT * d**2 * vapor if v["deck_seams"] == "bolted" else 0.0
    clingage = (CLINGAGE_CRUDE if crude else CLINGAGE)[v["shell_condition"]]
    withdrawal = (
        0.943
        * v["throughput"]
        / BARREL
        * clingage
        * v["liquid_density"]
        / LB_GAL
        / d
        * (1.0 + v["column_count"] * v["column_diameter"] / FT / d)
    )
    standing = rim + fittings * vapor + seams
    return {
        "total_loss": (standing + withdrawal) * LB,
        "standing_loss": standing * LB,
        "rim_loss": rim * LB,
        "fitting_loss": fittings * vapor * LB,
        "seam_loss": seams * LB,
        "withdrawal_loss": withdrawal * LB,
        "vapor_pressure": p * PSI,
        "surface_temperature": celsius(t["surface"]),
        "pressure_function": function,
        "fitting_factor": fittings,
        "clingage_factor": clingage,
    }


def _factor(name, text, symbol, **more):
    return Param(name, text, symbol=symbol, hard_min=0.0, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Evaporation loss of a floating roof tank (AP-42)",
        version="1.0.0",
        summary="Yearly evaporation loss of a tank with an internal or external floating roof: rim seal, deck fittings, deck seams, and the liquid that clings to the shell when the tank empties (AP-42, Section 7.1).",
        keywords=(
            "floating roof tank emissions",
            "rim seal loss",
            "deck fitting loss factor",
            "withdrawal loss clingage",
            "internal floating roof tank VOC AP-42",
            "vapor pressure function P*",
            "浮顶储罐蒸发损耗",
            "浮顶边缘密封损耗",
            "浮盘附件损耗",
            "浮顶罐挂壁损耗",
            "浮顶罐 VOC 排放",
        ),
        inputs=(
            Param(
                "roof_type",
                "Floating roof: internal (or external with a dome above), external with pontoon, or external with double deck.",
                kind="choice",
                choices=tuple(KINDS),
            ),
            positive("diameter", "Tank diameter.", "m", "D"),
            positive("shell_height", "Height of the shell.", "m", "H_S"),
            *WEATHER,
            Param(
                "wind_speed",
                "External roof: average wind speed at 10 m height.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
            ),
            *LIQUID_INPUTS,
            VAPOR_MASS,
            Param(
                "crude_oil",
                "Whether the stock is crude oil.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="not given as crude oil",
            ),
            positive(
                "liquid_density",
                "Density of the liquid. Gasoline: 671 kg/m³ (5.6 lb/gal).",
                "kg/m**3",
                "W_L",
                hard_max=3000.0,
            ),
            Param("throughput", "Liquid pumped out each year.", unit="m**3/year", symbol="Q", hard_min=0.0),
            _factor("rim_factor_a", "Rim seal factor without wind, in lb-mole/(ft·yr), AP-42, Table 7.1-8.", "K_Ra"),
            _factor(
                "rim_factor_b",
                "Rim seal factor with wind, in lb-mole/(mph^n·ft·yr), Table 7.1-8. Only for external roofs.",
                "K_Rb",
                default=0.0,
                default_reason="not used without wind",
            ),
            _factor(
                "rim_exponent",
                "Exponent of the wind for the rim seal, Table 7.1-8.",
                "n",
                default=0.0,
                default_reason="not used without wind",
                hard_max=10.0,
            ),
            Param(
                "fittings",
                "Deck fittings, one row for each kind, with the factors of AP-42, Table 7.1-12.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    _factor("count", "Number of fittings of this kind.", "N_F"),
                    _factor("factor_a", "Factor without wind, in lb-mole/yr.", "K_Fa"),
                    _factor(
                        "factor_b",
                        "Factor with wind, in lb-mole/(mph^m·yr).",
                        "K_Fb",
                        default=0.0,
                        default_reason="no wind part given",
                    ),
                    _factor(
                        "exponent",
                        "Exponent of the wind.",
                        "m",
                        default=0.0,
                        default_reason="no wind part given",
                        hard_max=10.0,
                    ),
                ),
            ),
            Param(
                "deck_seams",
                "Seams of the deck plates.",
                kind="choice",
                choices=("welded", "bolted"),
                default="welded",
                default_reason="welded seams have no loss",
            ),
            Param(
                "seam_length_factor",
                "Bolted deck: length of the seams over the deck area.",
                unit="1/m",
                symbol="S_D",
                default=0.20 / FT,
                default_reason="0.20 ft/ft², the most common bolted decks in AP-42",
                hard_min=0.0,
            ),
            Param(
                "shell_condition",
                "Inside of the shell.",
                kind="choice",
                choices=tuple(CLINGAGE),
                default="light_rust",
                default_reason="the typical condition in AP-42",
            ),
            Param(
                "column_count",
                "Columns that support a fixed roof above an internal floating roof.",
                symbol="N_C",
                default=0.0,
                default_reason="a self-supporting fixed roof, or none",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "column_diameter",
                "Effective diameter of the columns, perimeter over π.",
                unit="m",
                symbol="F_C",
                default=FT,
                default_reason="1.0 ft, the value of AP-42 without details",
                hard_min=0.0,
            ),
            Param(
                "atmospheric_pressure",
                "Average air pressure at the site.",
                unit="kPa",
                symbol="P_A",
                default=101.325,
                default_reason="standard air pressure at sea level",
                hard_min=50.0,
                hard_max=110.0,
            ),
        ),
        outputs=(
            Output("total_loss", "Vapour lost each year.", "kg/year", "L_T"),
            Output("standing_loss", "Standing loss: rim seal, fittings and seams.", "kg/year", "L_S"),
            Output("rim_loss", "Loss at the rim seal.", "kg/year", "L_R"),
            Output("fitting_loss", "Loss at the deck fittings.", "kg/year", "L_F"),
            Output("seam_loss", "Loss at the deck seams.", "kg/year", "L_D"),
            Output("withdrawal_loss", "Loss of liquid that clings to shell and columns.", "kg/year", "L_W"),
            Output("vapor_pressure", "True vapour pressure at the liquid surface.", "kPa", "P_VA"),
            Output("surface_temperature", "Average temperature of the liquid surface.", "degC", "T_LA"),
            Output("pressure_function", "Vapour pressure function.", "1", "P*"),
            Output("fitting_factor", "Total factor of the deck fittings, in lb-mole/yr.", "1", "F_F"),
            Output("clingage_factor", "Clingage factor that was used, in bbl/1000 ft².", "1", "C_S"),
        ),
        formulas=(
            "L_T = L_S + L_W, L_S = L_R + L_F + L_D",
            "P* = (P_VA/P_A)/(1 + √(1 − P_VA/P_A))²",
            "L_R = (K_Ra + K_Rb·v^n)·D·P*·M_V·K_C, v = 0 for an internal roof",
            "L_F = F_F·P*·M_V·K_C, F_F = Σ N_F·(K_Fa + K_Fb·(0.7·v)^m)",
            "L_D = K_D·S_D·D²·P*·M_V·K_C, K_D = 0.14 for bolted and 0 for welded seams",
            "L_W = 0.943·Q·C_S·W_L/D·(1 + N_C·F_C/D)",
        ),
        assumptions=(
            "The equations use lb, ft, mph, bbl and lb/gal. Your units are converted. Give the tabulated factors as printed.",
            "The product factor K_C is 0.4 for crude oil and 1 for all other liquids.",
            "The clingage factor C_S is 0.0015, 0.0075 or 0.15 for light rust, dense rust or gunite, and four times that for crude oil.",
            "The temperature of the liquid surface follows from air, sun and paint as on the page about tank temperatures.",
        ),
        limitations=(
            "Only for normal service. Landing the roof on its legs and cleaning the tank lose more and are not included.",
            "Seals and fittings must be sound. The factors hold for average wind below 6.7 m/s.",
            "Not for boiling stocks, or for internal roofs in tanks that breathe only through a pressure vent.",
            "Permits ask for the method of the authority. Check that this edition of AP-42 is accepted.",
        ),
        sources=(
            ap42(
                "7.1.3.2, Equations 2-1 to 2-20, Table 7.1-10",
                "Method for floating roof tanks. Checked with worked examples 3 and 4.",
            ),
        ),
        related=("mechanical/T-8101", "mechanical/T-8103", "mechanical/T-8104", "mechanical/T-4208"),
        formula=_formula,
    )
)
