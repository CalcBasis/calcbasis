"""mechanical/T-8101 — standing and working loss of a fixed roof tank (AP-42, 7.1.3.1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import plan_area, positive
from ._vapour import FT, LB, LIQUID_INPUTS, PSI, VAPOR_MASS, WEATHER, Liquid, ap42, celsius, temperatures

CALC_ID = "mechanical/T-8101"
GAS = 10.731  # psi·ft³/(lb-mole·°R)
TYPICAL_VENT = 0.03  # psi


def _reject(code, text, hint):
    raise CalcError(code, f"{CALC_ID}: {text}", hint=hint)


def _roof_outage(v, radius):
    if v["roof"] == "flat":
        return 0.0
    if v["roof"] == "cone":
        return v["roof_slope"] * radius / 3.0
    curve = v["dome_radius"] or 2.0 * radius
    if curve < radius * (1.0 - 1e-9):
        _reject(
            "invalid_value", "the dome radius is smaller than the tank radius.", "Usual domes have 0.8 to 1.2 times D."
        )
    rise = curve - math.sqrt(max(curve**2 - radius**2, 0.0))
    return rise * (0.5 + (rise / radius) ** 2 / 6.0)


def _geometry(v):
    """Plan area in m², outage in m, highest and lowest level in m, shell height over diameter."""
    d = v["diameter"]
    if v["shape"] != "vertical":
        if v["length"] is None:
            _reject("missing_input", "a horizontal tank needs length.", "Give the overall length.")
        top = math.pi / 4.0 * d if v["highest_level"] is None else v["highest_level"]
        return v["length"] * d, math.pi / 8.0 * d, top, v["lowest_level"] or 0.0, 0.5
    h = v["shell_height"]
    if h is None:
        _reject("missing_input", "a vertical tank needs shell_height.", "Give the height of the shell.")
    level = h / 2.0 if v["liquid_level"] is None else v["liquid_level"]
    top = h - FT if v["highest_level"] is None else v["highest_level"]
    bottom = FT if v["lowest_level"] is None else v["lowest_level"]
    if max(level, top) > h * (1.0 + 1e-9):
        _reject("invalid_value", "a liquid level is above the shell.", "Check the levels and the shell height.")
    return plan_area(d), h - level + _roof_outage(v, d / 2.0), top, bottom, h / d


def _formula(v, ctx):
    area, outage, top, bottom, ratio = _geometry(v)
    if top <= bottom:
        _reject("invalid_value", "the highest level is not above the lowest level.", "Check the two levels.")
    if v["shape"] == "vertical":
        tank = {"none": "uninsulated", "shell": "shell_insulated", "shell_and_roof": "insulated"}[v["insulation"]]
    elif v["insulation"] == "shell":
        _reject(
            "invalid_value", "a horizontal tank is insulated all around or not at all.", "Use none or shell_and_roof."
        )
    else:
        buried = v["shape"] == "underground"
        tank = "insulated" if buried or v["insulation"] == "shell_and_roof" else "horizontal"
    t = temperatures(CALC_ID, v, tank, ratio)
    liquid = Liquid(CALC_ID, v)
    surface, swing, air = t["surface"], t["swing"], v["atmospheric_pressure"] / PSI
    p = liquid.pressure(surface)
    p_high, p_low = liquid.pressure(surface + 0.25 * swing), liquid.pressure(surface - 0.25 * swing)
    if p_high >= air:
        _reject(
            "out_of_scope",
            "the liquid boils on a usual day.",
            "AP-42 does not cover boiling stocks. Use a pressure tank.",
        )
    liquid.warn(ctx, surface)
    molar = liquid.vapor_mass(surface, v["vapor_molar_mass"])
    density = molar * p / (GAS * t["vapor"])  # lb/ft³
    vent, vacuum, inside = (v[name] / PSI for name in ("vent_pressure", "vent_vacuum", "operating_pressure"))

    expansion = swing / surface + (p_high - p_low - vent - vacuum) / (air - p)
    if expansion > 1.0:
        ctx.warn("expansion_capped", "The vapour space expansion factor came out above 1 and was set to 1.")
    expansion = min(max(expansion, 0.0), 1.0)
    if v["shape"] == "underground":
        expansion = 0.0
    saturation = 1.0 / (1.0 + 0.053 * p * outage / FT)
    volume = area * outage / FT**3  # ft³
    standing = 365.0 * volume * density * expansion * saturation

    turnovers = v["throughput"] / area / (top - bottom)
    turnover_factor = 1.0
    if turnovers > 36.0 and v["vapor_balanced"] == "no":
        turnover_factor = (180.0 + turnovers) / (6.0 * turnovers)
    product = 0.75 if v["liquid"] == "crude_rvp" or v["crude_oil"] == "yes" else 1.0
    vent_factor = 1.0
    if vent > TYPICAL_VENT * (1.0 + 1e-3) and turnover_factor * (vent + air) / (inside + air) > 1.0:
        vent_factor = max(((inside + air) / turnover_factor - p) / (vent + air - p), 0.0)
    working = v["throughput"] / FT**3 * turnover_factor * product * density * vent_factor
    return {
        "total_loss": (standing + working) * LB,
        "standing_loss": standing * LB,
        "working_loss": working * LB,
        "vapor_pressure": p * PSI,
        "surface_temperature": celsius(surface),
        "vapor_density": density * LB / FT**3,
        "vapor_mass_used": molar,
        "vapor_outage": outage,
        "vapor_volume": volume * FT**3,
        "expansion_factor": expansion,
        "saturation_factor": saturation,
        "turnovers": turnovers,
        "turnover_factor": turnover_factor,
        "vent_factor": vent_factor,
    }


def _vent(name, text, symbol):
    return Param(
        name,
        text,
        unit="kPa",
        symbol=symbol,
        default=TYPICAL_VENT * PSI,
        default_reason="0.03 psi, the typical value of AP-42",
        hard_min=0.0,
        hard_max=103.5,
    )


def _yes_no(name, text, reason):
    return Param(name, text, kind="choice", choices=("no", "yes"), default="no", default_reason=reason)


register(
    Calculation(
        id=CALC_ID,
        name="Standing and working loss of a fixed roof tank (AP-42)",
        version="1.0.0",
        summary="Yearly evaporation loss of a fixed roof tank: breathing loss from the daily warming of the vapour space and working loss from filling, for vertical, horizontal and underground tanks (AP-42, Section 7.1).",
        keywords=(
            "fixed roof tank emissions",
            "tank breathing loss",
            "standing loss and working loss",
            "storage tank VOC emissions AP-42",
            "evaporation loss of gasoline tank",
            "vapor space expansion factor",
            "固定顶储罐大小呼吸损耗",
            "小呼吸损耗",
            "大呼吸损耗",
            "储罐 VOC 排放量",
            "储罐蒸发损耗",
        ),
        inputs=(
            Param(
                "shape",
                "Position of the tank.",
                kind="choice",
                choices=("vertical", "horizontal", "underground"),
                default="vertical",
                default_reason="the usual storage tank",
            ),
            positive("diameter", "Tank diameter. For a horizontal tank, of its cross-section.", "m", "D"),
            positive("shell_height", "Vertical tank: height of the shell.", "m", "H_S", required=False),
            positive("length", "Horizontal tank: overall length.", "m", "L", required=False),
            positive(
                "liquid_level",
                "Vertical tank: average liquid level. Half the shell if not given.",
                "m",
                "H_L",
                required=False,
            ),
            Param(
                "roof",
                "Vertical tank: shape of the roof.",
                kind="choice",
                choices=("cone", "dome", "flat"),
                default="cone",
                default_reason="the usual fixed roof",
            ),
            Param(
                "roof_slope",
                "Cone roof: rise over run.",
                symbol="S_R",
                default=0.0625,
                default_reason="the standard value of AP-42",
                hard_min=0.0,
                hard_max=2.0,
            ),
            positive("dome_radius", "Dome roof: radius of the dome. D if not given.", "m", "R_R", required=False),
            Param(
                "insulation",
                "Insulated parts of the tank.",
                kind="choice",
                choices=("none", "shell", "shell_and_roof"),
                default="none",
                default_reason="no insulation given",
            ),
            *WEATHER,
            *LIQUID_INPUTS,
            VAPOR_MASS,
            _yes_no("crude_oil", "Whether the stock is crude oil.", "not given as crude oil"),
            Param("throughput", "Liquid pumped in each year.", unit="m**3/year", symbol="Q", hard_min=0.0),
            positive(
                "highest_level",
                "Highest liquid level. If not given: shell less 1 ft, or π/4·D if horizontal.",
                "m",
                "H_LX",
                required=False,
            ),
            Param(
                "lowest_level",
                "Lowest liquid level. If not given: 1 ft, or 0 if horizontal.",
                unit="m",
                symbol="H_LN",
                required=False,
                hard_min=0.0,
            ),
            _yes_no(
                "vapor_balanced",
                "Whether the vapour goes back to the delivering tank or the stock flashes.",
                "vents to air",
            ),
            _vent("vent_pressure", "Gauge pressure at which the breather vent opens.", "P_BP"),
            _vent("vent_vacuum", "Vacuum at which the breather vent opens, as a positive number.", "P_BV"),
            Param(
                "operating_pressure",
                "Usual gauge pressure in the vapour space.",
                unit="kPa",
                symbol="P_I",
                default=0.0,
                default_reason="held at air pressure",
                hard_min=-50.0,
                hard_max=103.5,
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
            Output("standing_loss", "Standing (breathing) loss each year.", "kg/year", "L_S"),
            Output("working_loss", "Working (filling) loss each year.", "kg/year", "L_W"),
            Output("vapor_pressure", "True vapour pressure at the liquid surface.", "kPa", "P_VA"),
            Output("surface_temperature", "Average temperature of the liquid surface.", "degC", "T_LA"),
            Output("vapor_density", "Density of the stock vapour.", "kg/m**3", "W_V"),
            Output("vapor_mass_used", "Molar mass of the vapour that was used.", "g/mol", "M_Vu"),
            Output("vapor_outage", "Height of the vapour space, with the roof.", "m", "H_VO"),
            Output("vapor_volume", "Volume of the vapour space.", "m**3", "V_V"),
            Output("expansion_factor", "Part of the vapour space that is pushed out each day.", "1", "K_E"),
            Output("saturation_factor", "Saturation of the vapour that leaves.", "1", "K_S"),
            Output("turnovers", "Fillings each year.", "1", "N"),
            Output("turnover_factor", "Factor for many fillings.", "1", "K_N"),
            Output("vent_factor", "Factor for the vent setting.", "1", "K_B"),
        ),
        formulas=(
            "L_T = L_S + L_W, L_S = 365·V_V·W_V·K_E·K_S, L_W = Q·K_N·K_P·W_V·K_B",
            "V_V = π/4·D²·H_VO, H_VO = H_S − H_L + H_RO; cone H_RO = S_R·D/6; dome H_RO = H_R·(1/2 + (2·H_R/D)²/6), H_R = R_R − √(R_R² − D²/4)",
            "horizontal: D → √(4·L·D/π), H_VO = π/8·D",
            "W_V = M_V·P_VA/(R·T_V), K_S = 1/(1 + 0.053·P_VA·H_VO), P in psi, H in ft",
            "K_E = ΔT_V/T_LA + (P_VX − P_VN − P_BP − P_BV)/(P_A − P_VA), 0 ≤ K_E ≤ 1",
            "N = Q/(π/4·D²·(H_LX − H_LN)), K_N = 1 if N ≤ 36, else (180 + N)/(6·N)",
            "K_B = ((P_I + P_A)/K_N − P_VA)/(P_BP + P_A − P_VA) if P_BP > 0.03 psi and K_N·(P_BP + P_A)/(P_I + P_A) > 1, else 1",
        ),
        assumptions=(
            "Temperatures of surface and vapour follow from air, sun and paint as on the page about tank temperatures.",
            "The product factor K_P is 0.75 for crude oil and 1 for all other liquids.",
            "Horizontal tanks count as half full, and use the shell absorptance. Tanks under the ground have no standing loss.",
            "K_E below 0 means that the vent never opens by breathing. The standing loss is then 0.",
        ),
        limitations=(
            "AP-42 gives long-term averages for typical tanks in good condition. A single tank or month can differ much.",
            "Not for boiling or unstable stocks, for gas blown into the liquid, or for flashing losses. Splash filling loses more.",
            "Bolted or riveted roofs that leak have no vent range: set both vent settings to 0.",
            "Underground gasoline tanks at filling stations have other losses (AP-42, Section 5.2).",
            "Permits ask for the method of the authority. Check that this edition of AP-42 is accepted.",
        ),
        sources=(
            ap42(
                "7.1.3.1, Equations 1-1 to 1-43",
                "Method for fixed roof tanks. Checked with worked examples 1 and 2.",
            ),
        ),
        related=("mechanical/T-8102", "mechanical/T-8103", "mechanical/T-8104"),
        formula=_formula,
    )
)
