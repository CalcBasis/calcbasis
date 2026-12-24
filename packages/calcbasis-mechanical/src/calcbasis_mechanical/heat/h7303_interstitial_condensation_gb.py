"""mechanical/H-7303 — condensation inside a wall and the vapour resistance needed to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB55016, fraction, gb50176, layer_table, positive, scope_error, temperature, vapor_profile

CALC_ID = "mechanical/H-7303"


GB_INNER = gb50176(
    "Clauses 3.3.1 and 7.1.1 to 7.1.6",
    "Read for the condensation interface, its temperature and the vapour resistance needed. The allowed rise of table "
    "7.1.2 must be given.",
)


def _formula(v, ctx):
    rows, number = v["layers"], int(v["insulation_layer"])
    if number >= len(rows):
        raise scope_error(
            CALC_ID,
            "no layer follows the insulation on the outside.",
            "Count from the inside; without a dense layer outside there is no condensation interface.",
        )
    profile = vapor_profile(CALC_ID, v)
    inside, outside = profile["inside"], profile["outside"]
    t, vapor, full = profile["interfaces"][number - 1]
    inner = sum(profile["each"][:number])
    outer = profile["total"] - inner
    mass = v["insulation_density"] * rows[number - 1]["thickness"] / 1000.0
    hours = 24.0 * v["heating_days"]
    out = {
        "interface_temperature": t,
        "saturation_pressure": full,
        "interface_pressure": vapor,
        "inner_resistance": inner,
        "outer_resistance": outer,
        "required_resistance": 0.0,
        "condensate": 0.0,
        "moisture_increase": 0.0,
    }
    if v["allowed_increase"] > 0.0:
        out["utilization"] = 0.0
    if vapor > full:
        uptake = 1000.0 * mass * v["allowed_increase"] / hours + (full - outside) / outer
        if uptake <= 0.0:
            raise scope_error(
                CALC_ID,
                "no vapour resistance is enough: the vapour outdoors alone condenses.",
                "Check the climate data.",
            )
        out["required_resistance"] = (inside - full) / uptake
        water = hours * ((inside - full) / inner - (full - outside) / outer) / 1000.0
        out["condensate"] = water
        out["moisture_increase"] = water / mass
        if v["allowed_increase"] > 0.0:
            out["utilization"] = water / mass / v["allowed_increase"]
        if water / mass > v["allowed_increase"] * (1.0 + 1e-9):
            ctx.warn("too_wet", "The insulation takes up too much water: add a vapour barrier on the warm side.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condensation inside a wall: vapour resistance needed (GB 50176)",
        version="1.0.0",
        summary=(
            "Whether the water that condenses at the cold side of the insulation during the heating period stays "
            "within what the insulation may take up, and the vapour resistance needed on the warm side."
        ),
        keywords=(
            "GB 50176 interstitial condensation",
            "vapour barrier design",
            "insulation moisture increase",
            "condensation interface",
            "vapour retarder resistance",
            "内部冷凝验算",
            "隔汽层",
            "冷凝计算界面",
            "重量湿度允许增量",
            "保温材料受潮",
        ),
        inputs=(
            layer_table(
                "Layers from the inside to the outside. A membrane enters with a permeability of thickness over its resistance, a closed air layer with an equivalent conductivity and a very great permeability.",
                positive(
                    "permeability", "Water vapour permeability μ of the layer, table B.1.", "g/(m*hour*Pa)", "μ_i"
                ),
            ),
            Param(
                "insulation_layer",
                "Number of the insulation layer; the condensation interface is its cold face.",
                unit="1",
                symbol="n_s",
                hard_min=1.0,
                whole=True,
            ),
            positive("insulation_density", "Dry density of the insulation.", "kg/m**3", "ρ_0"),
            fraction(
                "allowed_increase", "Allowed rise of the moisture by weight in the heating period, table 7.1.2.", "Δw"
            ),
            positive("heating_days", "Length of the heating period, table A.0.1.", "day", "Z"),
            temperature("outdoor_temperature", "Mean outdoor temperature of the heating period, table A.0.1.", "t_e"),
            fraction("outdoor_humidity", "Mean relative humidity outdoors in the heating period, table A.0.1.", "φ_e"),
            temperature(
                "indoor_temperature",
                "Indoor air temperature.",
                "t_i",
                required=False,
                default=18.0,
                default_reason="GB 50176-2016 clause 3.3.1: heated rooms in winter",
            ),
            fraction(
                "indoor_humidity",
                "Relative humidity indoors.",
                "φ_i",
                required=False,
                default=0.6,
                default_reason="GB 50176-2016 clause 3.3.1: upper end of the usual 30 to 60 %",
            ),
            Param(
                "inner_film",
                "Resistance of the inner surface R_i, table B.4.1-1.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                default=0.11,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
                hard_min=0.0,
            ),
            Param(
                "outer_film",
                "Resistance of the outer surface R_e, table B.4.1-2.",
                unit="m**2*K/W",
                symbol="R_e",
                required=False,
                default=0.04,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("interface_temperature", "Temperature of the condensation interface.", "degC", "θ_c"),
            Output("saturation_pressure", "Saturation pressure there.", "Pa", "P_sc"),
            Output("interface_pressure", "Vapour pressure there without condensation.", "Pa", "P_c"),
            Output("inner_resistance", "Vapour resistance on the warm side.", "m**2*hour*Pa/g", "H_i"),
            Output("outer_resistance", "Vapour resistance on the cold side.", "m**2*hour*Pa/g", "H_e"),
            Output(
                "required_resistance",
                "Vapour resistance needed on the warm side, 0 when nothing condenses.",
                "m**2*hour*Pa/g",
                "H_q",
            ),
            Output("condensate", "Water that condenses in the heating period.", "kg/m**2", "m_c"),
            Output("moisture_increase", "Rise of the moisture of the insulation by weight.", "1", "w_c"),
            Output("utilization", "Rise over the allowed rise.", "1", "u"),
        ),
        formulas=(
            "θ_c = t_i − (t_i − t_e)·(R_i + R_ci)/R_0 (7.1.5), P_sc = p_s(θ_c)",
            "H_i = Σ_{j≤n_s} d_j/μ_j, H_e the rest; P_c = P_i − (P_i − P_e)·H_i/(H_i + H_e)",
            "H_q = (P_i − P_sc)/[1000·ρ_0·d_s·Δw/(24·Z) + (P_sc − P_e)/H_e] for P_c > P_sc (7.1.4), else 0",
            "m_c = 24·Z·[(P_i − P_sc)/H_i − (P_sc − P_e)/H_e]/1000 ≥ 0",
            "w_c = m_c/(ρ_0·d_s), u = w_c/Δw",
        ),
        assumptions=(
            (
                "Steady flow of heat and vapour with the mean values of the heating period. The interface is where "
                "the insulation meets the dense layer outside (7.1.6)."
            ),
        ),
        limitations=(
            "Drying in summer is not followed.",
            ("The code writes the allowed rise in percent, hence its factor 10; here it is a fraction, hence 1000."),
            "Air leaks through joints carry far more vapour than diffusion and must be closed.",
        ),
        sources=(
            GB_INNER,
            GB55016,
        ),
        related=(
            "mechanical/H-7302",
            "mechanical/H-7301",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)
