"""mechanical/L-1010 — load combinations for strength, National Building Code of Canada 2025, 4.1.3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nbc_canada import nbc, warn_edition

CALC_ID = "mechanical/L-1010"
CODE_TEXT = "Case of Table 4.1.3.2.-A; 10 is added for a case of Table 4.1.3.2.-B, with cranes"


def _soil_factor(depth):
    return 1.5 if depth is None or depth <= 1.2 else max(1.0 + 0.6 / depth, 1.25)


def _combinations(dead, t):
    """(case, factored effect), all effects with the sign that makes the largest value the worst."""

    others = t["Lo"] + t["Ls"]
    companion_1 = t["Lo"] + 1.5 * t["Ls"]  # 4.1.3.2.(7): 0.5 more for storage and equipment areas
    companion_05 = 0.5 * t["Lo"] + t["Ls"]
    snow_wind = max(0.7 * t["S"], 0.3 * t["W"])
    usual, earth = dead["usual"], 1.5 * t["H"]
    cases = [
        (1, dead["alone"]),
        (2, usual + 1.5 * others + snow_wind + earth),
        (3, usual + t["S"] + max(companion_1, 0.3 * t["W"]) + earth),
        (4, usual + t["W"] + max(companion_05, 0.35 * t["S"]) + earth),
        (5, dead["service"] + t["E"] + companion_05 + 0.15 * t["S"]),
    ]
    if t["crane"]:
        crane = t["C"]
        cases += [
            (11, usual + 1.5 * crane + others + snow_wind + earth),
            (12, usual + 1.5 * others + crane + snow_wind + earth),
            (13, usual + t["S"] + crane + companion_1 + earth),
            (14, usual + t["W"] + crane + companion_05 + earth),
            (15, usual + t["C7"] + earth),
            (16, dead["service"] + t["E"] + t["Cd"] + companion_05 + 0.15 * t["S"]),
        ]
    return cases


def _formula(v, ctx):
    own, soil = v["dead_effect"], v["soil_effect"] or 0.0
    if v["soil_depth"] is not None and v["soil_effect"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: soil_depth needs soil_effect.", hint="Give both or neither.")
    high = _soil_factor(v["soil_depth"])
    alone = 1.5 if v["saturated_soil"] == "yes" else 1.4
    single = {
        "Lo": "live_effect",
        "Ls": "storage_effect",
        "S": "snow_effect",
        "H": "earth_pressure_effect",
        "C7": "crane_bumper_effect",
        "Cd": "crane_weight_effect",
    }
    pairs = {"W": ("wind_effect", "wind_effect_reverse"), "C": ("crane_effect", "crane_effect_reverse")}
    values = {k: (v[n] or 0.0,) for k, n in single.items()}
    values |= {k: tuple(v[n] or 0.0 for n in names) for k, names in pairs.items()}
    quake, back = v["seismic_effect"], v["seismic_effect_reverse"]
    if quake is None:
        quake, back = back, None
    values["E"] = (0.0,) if quake is None else (quake, -quake if back is None else back)
    crane = any(
        v[n] is not None for n in ("crane_effect", "crane_effect_reverse", "crane_bumper_effect", "crane_weight_effect")
    )
    out = {}
    for sign, side in ((1.0, "maximum"), (-1.0, "minimum")):
        # A load that relieves is taken as not acting; the dead load always acts.
        t = {k: max(0.0, *(sign * x for x in xs)) for k, xs in values.items()}
        t["crane"] = crane
        d, g = sign * own, sign * soil
        dead = {
            "alone": max(1.4 * d, 0.9 * d) + max(alone * g, 0.9 * g),
            "usual": max(1.25 * d, 0.9 * d) + max(high * g, 0.9 * g),
            "service": d + g,
        }
        value, case = max((effect, -case) for case, effect in _combinations(dead, t))
        out[f"{side}_effect"] = sign * value + 0.0
        out[f"{side}_combination"] = -case
    out["soil_factor"] = high
    if not any(x for xs in values.values() for x in xs):
        ctx.warn("dead_only", "No load other than the dead load was given.")
    if min(own + soil, out["minimum_effect"]) < 0.0 < max(own + soil, out["maximum_effect"]):
        ctx.warn("sign_reversal", "The effect changes sign between combinations; check the member for both directions.")
    warn_edition(ctx)
    return out


def _effect(name, description, symbol, **more):
    return Param(name, description, symbol=symbol, required=False, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Load combinations for strength (NBC Canada 2025)",
        version="1.0.0",
        summary=(
            "Largest and smallest factored effect on a member and the governing case, from the load combinations of the "
            "National Building Code of Canada 2025, with and without cranes. Effects of one kind in any consistent unit."
        ),
        keywords=(
            "NBCC 2025 load combinations",
            "Canada factored load 1.25D + 1.5L",
            "ultimate limit states Canada",
            "Table 4.1.3.2.-A",
            "crane load combinations Canada",
            "加拿大荷载组合",
            "1.25D+1.5L",
            "加拿大规范 基本组合",
        ),
        inputs=(
            Param("dead_effect", "Effect of the dead load without soil, with its sign.", symbol="D"),
            _effect("live_effect", "Effect of the live load of use and occupancy, without cranes.", "L"),
            _effect(
                "storage_effect",
                "Effect of the live load of storage areas, equipment areas and service rooms, on top of L.",
                "L_s",
            ),
            _effect("snow_effect", "Effect of snow or rain.", "S"),
            _effect("wind_effect", "Effect of wind.", "W"),
            _effect("wind_effect_reverse", "Effect of wind from the opposite side or of uplift.", "W_2"),
            _effect("seismic_effect", "Effect of the earthquake.", "E"),
            _effect(
                "seismic_effect_reverse",
                "Earthquake effect in the other direction. Left out, it is the opposite of E.",
                "E_2",
            ),
            _effect("earth_pressure_effect", "Effect of lateral earth pressure and groundwater.", "H"),
            _effect("soil_effect", "Effect of the weight of soil, superimposed earth, plants and trees.", "D_s"),
            Param(
                "soil_depth",
                "Depth of the soil supported by the structure. Left out, the factor is 1.5.",
                unit="m",
                symbol="h_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "saturated_soil",
                "Whether soil_effect is the weight of saturated soil, for case 1.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Drained soil.",
            ),
            _effect("crane_effect", "Effect of the cranes with their self weight.", "C"),
            _effect("crane_effect_reverse", "Crane effect with the side thrust in the other direction.", "C_2"),
            _effect("crane_bumper_effect", "Effect of the crane bumper impact.", "C_7"),
            _effect("crane_weight_effect", "Effect of the self weight of all cranes, for the earthquake case.", "C_d"),
        ),
        outputs=(
            Output("maximum_effect", "Largest factored effect.", "1", "Q_max"),
            Output("minimum_effect", "Smallest factored effect.", "1", "Q_min"),
            Output("maximum_combination", f"{CODE_TEXT}, for the largest.", "1", "N_1"),
            Output("minimum_combination", f"{CODE_TEXT}, for the smallest.", "1", "N_2"),
            Output("soil_factor", "Load factor of the soil in cases 2 to 4.", "1", "α_s", True),
        ),
        formulas=(
            "1: 1.4 D",
            "2: (1.25 D or 0.9 D) + 1.5 L + (0.7 S or 0.3 W)",
            "3: (1.25 D or 0.9 D) + 1.0 S + (1.0 L or 0.3 W)",
            "4: (1.25 D or 0.9 D) + 1.0 W + (0.5 L or 0.35 S)",
            "5: 1.0 D + 1.0 E + 0.5 L + 0.15 S",
            "11: (1.25 D or 0.9 D) + 1.5 C + 1.0 L + (0.7 S or 0.3 W)",
            "12: (1.25 D or 0.9 D) + 1.5 L + 1.0 C + (0.7 S or 0.3 W)",
            "13: (1.25 D or 0.9 D) + 1.0 S + 1.0 C + 1.0 L",
            "14: (1.25 D or 0.9 D) + 1.0 W + 1.0 C + 0.5 L",
            "15: (1.25 D or 0.9 D) + C_7",
            "16: 1.0 D + 1.0 E + 1.0 C_d + 0.5 L + 0.15 S",
            "soil: 1.5 in place of 1.25, or 1 + 0.6/h_s ≥ 1.25 for h_s > 1.2 m; saturated soil 1.5 in case 1",
            "companion L_s: 0.5 more than L; earth pressure: 1.5 H in cases 2 to 4 and 11 to 15",
        ),
        assumptions=(
            "Effects are linear in the loads, so they can be added.",
            "A load that relieves is taken as not acting, except the dead load. The soil and the other dead load each get the factor that is worse.",
            "The code gives cases 2 to 4 with 1.5 H for common structures below ground; the crane cases are taken alike.",
            "In case 14 the crane effect is added in full; the code does not require side thrust with the full wind load.",
        ),
        limitations=(
            "Pre-stress (factor 1.0) and imposed deformation (factor 1.25) are not included; add them where they matter.",
            "On exterior areas snow and live load need not act together (4.1.5.5): give only the one that governs there.",
            "For liquids in tanks the code permits 1.25 in place of 1.5 as the principal factor; that is not used.",
            "Snow, wind and earthquake effects must already include the importance factors.",
        ),
        sources=(
            nbc(
                "4.1.2.1, 4.1.3.2, Tables 4.1.3.2.-A and 4.1.3.2.-B, Note A-4.1.3.2",
                "Load combinations and load factors for ultimate limit states.",
            ),
        ),
        related=("mechanical/G-1001", "mechanical/G-1003", "mechanical/L-1221"),
        formula=_formula,
    )
)
