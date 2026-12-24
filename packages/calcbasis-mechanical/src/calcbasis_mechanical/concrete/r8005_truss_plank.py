"""mechanical/R-8005 — Precast plank with lattice girders before the topping is hard (GB 50666)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _read, positive, zero
from ..steel.g2302_gb_axial_stability import stability_factor
from ._beam import (
    STEEL,
    gb50010,
)
from ._prestress import gb50666, release_strength
from ._strengthen import (
    STEEL_MODULUS,
)

CALC_ID = "mechanical/R-8005"


def _formula(v, ctx):
    b, thick, tall = v["girder_spacing"], v["plank_thickness"], v["girder_height"]
    fck, ftk = release_strength(v["cube_strength"], CALC_ID)
    modulus = 1e5 / (2.2 + 34.7 / v["cube_strength"])
    ratio = STEEL_MODULUS / modulus
    top, low = math.pi * v["top_chord"] ** 2 / 4.0, v["lower_bars"]
    y_low = v["bar_edge"]
    y_top = y_low + tall
    if y_low >= thick or y_top <= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the girder does not fit the plank.",
            hint="The lower bars lie in the plank, and the top chord lies above it. girder_height goes from centre to centre.",
        )
    # heights from the lower face, steel turned into concrete
    parts = ((b * thick, thick / 2.0), ((ratio - 1.0) * low, y_low), (ratio * top, y_top))
    whole = sum(a for a, _ in parts)
    centre = sum(a * y for a, y in parts) / whole
    inertia = b * thick**3 / 12.0 + sum(a * (y - centre) ** 2 for a, y in parts)
    own, wet, strip = v["unit_weight"] * thick / 1e3, v["unit_weight"] * v["topping"] / 1e3, b / 1e3
    if v["stage"] == "demoulding":
        load = max(1.2 * own + 1.5, 1.5 * own)
    elif v["stage"] == "lifting":
        load = 1.5 * own
    else:
        load = own + wet + v["live_load"]
        if v["live_load"] < 1.5:
            ctx.warn("small_live_load", "The code asks for 1.5 kN/m² at least while the topping is placed.")
    line = load * strip
    span, arm = 1000.0 * v["span"], 1000.0 * v["cantilever"]
    hog = line * arm**2 / 2.0
    sag = max(line * span**2 / 8.0 - hog, 0.0)
    low_face, high_face = centre, thick - centre
    pull = max(sag * low_face, hog * high_face) / inertia
    press = max(sag * high_face, hog * low_face, 0.0) / inertia
    chord = ratio * sag * (y_top - centre) / inertia
    slim = v["panel_length"] / (v["top_chord"] / 4.0)
    factor = stability_factor(slim / math.pi * math.sqrt(STEEL[v["chord_steel"]][0] / 206000.0), "b")
    limit = factor * STEEL[v["chord_steel"]][1]
    deflection = 5.0 * line * span**4 / (384.0 * 0.85 * modulus * inertia)
    lasting = 0.7 * STEEL[v["chord_steel"]][0]
    lever = y_top - y_low
    result = {
        "load": load,
        "sagging_moment": sag / 1e6,
        "hogging_moment": hog / 1e6,
        "tension": pull,
        "tension_limit": ftk,
        "tension_utilization": 100.0 * pull / ftk,
        "compression": press,
        "compression_utilization": 100.0 * press / (0.8 * fck),
        "chord_stress": chord,
        "chord_utilization": 100.0 * chord / limit,
        "stability_factor": factor,
        "cracked_bar_stress": sag / (low * lever),
        "bar_utilization": 100.0 * sag / (low * lever) / lasting,
        "neutral_height": centre,
        "inertia": inertia / 1e4,
    }
    if v["stage"] == "topping":
        result["deflection"] = deflection
        result["deflection_utilization"] = 100.0 * deflection / (span / 400.0)
        if deflection > span / 400.0 * (1.0 + 1e-9):
            ctx.warn("too_soft", "The plank sags more than 1/400 of the span. Put the props closer.")
    if pull > ftk * (1.0 + 1e-9):
        ctx.warn("cracks", "The plank would crack. Put the props or lifting points closer, or take a higher girder.")
    if press > 0.8 * fck * (1.0 + 1e-9):
        ctx.warn("crushing", "The compression in the concrete is too high for its strength at this time.")
    if chord > limit * (1.0 + 1e-9):
        ctx.warn("chord_buckles", "The top chord would buckle. Take a thicker chord or put the props closer.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Precast plank with lattice girders before the topping is hard (GB 50666)",
        version="1.0.0",
        summary="Stresses in a thin precast concrete plank with lattice girders when it leaves the mould, is lifted, and carries the wet topping between props, with the check of the top chord and of the deflection, to GB 50666.",
        keywords=(
            "precast plank",
            "lattice girder",
            "truss plank",
            "half slab",
            "topping",
            "props",
            "lifting",
            "demoulding",
            "桁架钢筋叠合板",
            "叠合板",
            "预制底板",
            "脱模",
            "吊装",
            "临时支撑",
            "GB 50666",
            "T/CECS 715",
        ),
        inputs=(
            Param(
                "stage",
                "demoulding: out of the mould. lifting: lifting and transport. topping: the wet topping is placed on the propped plank.",
                kind="choice",
                choices=("demoulding", "lifting", "topping"),
            ),
            positive("span", "Distance between the props, or between the lifting points.", "m", "l"),
            zero("cantilever", "Length of the plank past the last prop or lifting point.", "m", "c", "no overhang"),
            positive(
                "girder_spacing", "Spacing of the lattice girders. The strip of this width is checked.", "mm", "b"
            ),
            positive("plank_thickness", "Thickness of the plank.", "mm", "h_1"),
            zero("topping", "Thickness of the wet topping.", "mm", "h_2", "none yet"),
            positive("cube_strength", "Cube strength of the plank at this time.", "MPa", "f_cu"),
            positive(
                "girder_height",
                "Height of the girder, from the centre of the lower bars to the centre of the top chord.",
                "mm",
                "h_g",
            ),
            Param(
                "bar_edge",
                "Distance from the lower face to the centre of the lower bars.",
                unit="mm",
                symbol="a_s",
                default=25.0,
                default_reason="15 mm of cover and a cross bar",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_chord",
                "Diameter of the top chord.",
                unit="mm",
                symbol="d_t",
                default=8.0,
                default_reason="usual girder",
                hard_min=6.0,
                hard_max=16.0,
            ),
            positive(
                "lower_bars", "Bars along the girder in the strip, lower chords and bars of the plank.", "mm**2", "A_s"
            ),
            Param(
                "chord_steel",
                "Grade of these bars.",
                kind="choice",
                choices=("HRB400", "HRB500"),
                default="HRB400",
                default_reason="usual girder",
            ),
            Param(
                "panel_length",
                "Distance between two welds of the top chord.",
                unit="mm",
                symbol="l_p",
                default=200.0,
                default_reason="usual girder",
                hard_min=100.0,
                hard_max=300.0,
            ),
            Param(
                "live_load",
                "Load of people and tools while the topping is placed.",
                unit="kN/m**2",
                symbol="q",
                default=1.5,
                default_reason="GB 50666, 9.2.3",
                hard_min=0.0,
            ),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tension_utilization", "Tension in the concrete against the limit.", "percent", "η_t"),
            Output("compression_utilization", "Compression in the concrete against the limit.", "percent", "η_c"),
            Output("chord_utilization", "Push in the top chord against buckling.", "percent", "η_s"),
            Output(
                "bar_utilization", "Stress of the lower bars if the plank cracks, against 0.7·f_yk.", "percent", "η_r"
            ),
            Output("deflection_utilization", "Deflection against 1/400 of the span.", "percent", "η_f"),
            Output("load", "Load on the plank.", "kN/m**2", "w"),
            Output("sagging_moment", "Sagging moment of the strip.", "kN*m", "M"),
            Output("hogging_moment", "Hogging moment of the strip.", "kN*m", "M_c"),
            Output("tension", "Tension at the face of the plank.", "MPa", "σ_ct"),
            Output("tension_limit", "Strength in tension at this time.", "MPa", "f_tk"),
            Output("compression", "Compression at the face of the plank.", "MPa", "σ_cc"),
            Output("chord_stress", "Push in the top chord.", "MPa", "σ_s"),
            Output("cracked_bar_stress", "Stress of the lower bars if the plank cracks.", "MPa", "σ_r"),
            Output("deflection", "Deflection between the props.", "mm", "f"),
            Output("stability_factor", "Stability factor of the top chord.", "1", "φ"),
            Output("neutral_height", "Height of the centre of the section above the lower face.", "mm", "y_0"),
            Output("inertia", "Second moment of area of the strip, in concrete.", "cm**4", "I"),
        ),
        formulas=(
            "w = max(1.2·G + 1.5, 1.5·G) out of the mould, 1.5·G for lifting, G + G_2 + q with the wet topping; G = γ·h_1",
            "M_c = w·b·c²/2, M = w·b·l²/8 − M_c",
            "y_0, I from b·h_1, (n − 1)·A_s and n·π·d_t²/4, n = E_s/E_c",
            "σ_ct = max(M·y_0, M_c·(h_1 − y_0))/I ≤ f_tk",
            "σ_cc ≤ 0.8·f_ck",
            "σ_s = n·M·(a_s + h_g − y_0)/I ≤ φ·f_y, φ for the slenderness 4·l_p/d_t",
            "σ_r = M/(A_s·h_g) ≤ 0.7·f_yk",
            "f = 5·w·b·l⁴/(384·0.85·E_c·I) ≤ l/400",
        ),
        assumptions=(
            "The plank rests freely on its props. A plank that runs over several props has smaller sagging moments.",
            "Plank and girder work together. The section is not cracked.",
            "E_c = 10⁵/(2.2 + 34.7/f_cu) MPa for the strength at this time.",
            "The top chord buckles between two welds as a pin-ended bar with curve b of GB 50017.",
        ),
        limitations=(
            "Follows the limits of GB 50666-2011, 9.2.3. The loads for each stage are those of T/CECS 715-2020.",
            "The formulas of T/CECS 715 for the girder were not at hand. The section and buckling rules here are plain mechanics.",
            "The overhang is counted on both sides for the moment between the props, and the case without it is not. Check that case with cantilever = 0.",
            "The web bars of the girder and the welds are not checked.",
            "T/CECS 715 asks for a plank of 50 mm, better 60 mm, and a topping of 60 mm at least.",
            "The finished slab is a separate check (mechanical/R-8001).",
        ),
        sources=(
            gb50666("9.2.2, 9.2.3", "Loads and limits of stress before the topping is hard."),
            gb50010("4.1.3 to 4.1.5, 4.2.2, 4.2.3", "Strengths and moduli."),
            _read(
                "T/CECS 715-2020, Technical specification for concrete composite slabs with lattice girders",
                "China Association for Engineering Construction Standardization",
                2020,
                _LIBRARY + "a6eb2b47.html",
            )("5.2, 5.3", "Loads for each stage, sizes and limit of the deflection."),
        ),
        related=(
            "mechanical/R-8303",
            "mechanical/R-8001",
            "mechanical/R-8301",
            "mechanical/R-8006",
        ),
        formula=_formula,
    )
)
