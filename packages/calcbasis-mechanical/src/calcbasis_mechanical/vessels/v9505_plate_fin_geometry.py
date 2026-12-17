"""mechanical/V-9505 — geometry and surface efficiency of a plain rectangular plate-fin passage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9505"

GEOMETRY = Source(
    title="Plate-fin surface geometry and extended surface efficiency (W. M. Kays and A. L. London, Compact Heat "
    "Exchangers; ALPEMA Standards for brazed aluminium plate-fin heat exchangers)",
    license_status="public_domain_theory",
    note="For an idealised rectangular fin passage (fin pitch p, plate spacing b, fin thickness t) the flow "
    "area of one passage is (p − t)·(b − t) and its wetted perimeter 2·(p − t) + 2·(b − t); the hydraulic "
    "diameter is four times the area over the perimeter. The fin is heated from both plates, so it is a "
    "straight fin of length (b − t)/2 with an adiabatic tip: η_f = tanh(m·l)/(m·l), m = √(2·h/(k·t)), and the "
    "surface efficiency is η_o = 1 − (A_f/A)·(1 − η_f). This is geometry and the standard fin solution, "
    "restated from memory. Real fins have rounded corners, so catalogued surfaces differ by a few percent: for "
    "the plain fin surface 11.1 of Kays and London (6.35 mm, 11.1 fins per inch, 0.152 mm) this passage gives "
    "3.18 mm and 1147 m²/m³ against the catalogued 3.08 mm and 1204 m²/m³ as remembered; the book was not read.",
)


def _formula(v, ctx):
    p, b, t = v["fin_pitch"], v["plate_spacing"], v["fin_thickness"]
    width, height = p - t, b - t
    if width <= 0.0 or height <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the fin thickness ({t:g} mm) leaves no passage in a "
            f"pitch of {p:g} mm and a plate spacing of {b:g} mm.",
            hint="fin_thickness is the metal thickness, far smaller than the pitch and the fin height.",
        )
    area = width * height
    perimeter = 2.0 * (width + height)
    fin_share = height / (width + height)
    out = {
        "hydraulic_diameter": 4.0 * area / perimeter,
        "area_density": perimeter / (p * b) * 1000.0,
        "free_flow_ratio": area / (p * b),
        "fin_area_fraction": fin_share,
        "fins_per_metre": 1000.0 / p,
    }
    h = v["heat_transfer_coefficient"]
    if h is not None:
        ml = math.sqrt(2.0 * h / (v["fin_conductivity"] * t / 1000.0)) * height / 2000.0
        eta = math.tanh(ml) / ml
        out["fin_efficiency"] = eta
        out["surface_efficiency"] = 1.0 - fin_share * (1.0 - eta)
        out["fin_parameter"] = ml
    return out


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Plate-fin passage geometry and surface efficiency",
        version="1.0.0",
        summary=(
            "Hydraulic diameter, heat transfer area per volume, free-flow ratio and fin area fraction of a plain "
            "rectangular plate-fin passage, and the fin and overall surface efficiency for a given film "
            "coefficient."
        ),
        keywords=(
            "plate-fin heat exchanger",
            "hydraulic diameter",
            "area density",
            "surface efficiency",
            "secondary surface",
            "brazed aluminium",
            "板翅式换热器",
            "水力直径",
            "翅片效率",
            "二次表面",
            "表面效率",
        ),
        inputs=(
            _length("fin_pitch", "Distance between fin centres (25.4 mm over fins per inch).", "p"),
            _length("plate_spacing", "Clear distance between the parting sheets (fin height).", "b"),
            _length("fin_thickness", "Fin metal thickness.", "t"),
            Param(
                "fin_conductivity",
                "Thermal conductivity of the fin (about 170 to 190 W/(m·K) for aluminium alloy 3003). No default.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_transfer_coefficient",
                "Film coefficient on the surface (optional; gives the efficiencies).",
                unit="W/(m**2*K)",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("hydraulic_diameter", "Four times the flow area over the wetted perimeter.", "mm", "d_h"),
            Output("area_density", "Heat transfer area per volume between the plates.", "1/m", "β"),
            Output("surface_efficiency", "Overall efficiency of primary plus fin surface.", "1", "η_o"),
            Output("fin_efficiency", "Efficiency of the fin alone.", "1", "η_f"),
            Output("free_flow_ratio", "Flow area over the frontal area of the layer.", "1", "σ"),
            Output("fin_area_fraction", "Fin (secondary) area over the total area.", "1", "A_f/A"),
            Output("fins_per_metre", "Fin density.", "1/m", "n_f", intermediate=True),
            Output("fin_parameter", "m·l of the fin.", "1", "m·l", intermediate=True),
        ),
        formulas=(
            "d_h = 4·(p − t)·(b − t)/[2·(p − t) + 2·(b − t)]",
            "β = [2·(p − t) + 2·(b − t)]/(p·b), σ = (p − t)·(b − t)/(p·b), A_f/A = (b − t)/[(p − t) + (b − t)]",
            "η_f = tanh(m·l)/(m·l), m = √(2·h/(k·t)), l = (b − t)/2",
            "η_o = 1 − (A_f/A)·(1 − η_f)",
        ),
        assumptions=(
            "Plain fins of rectangular section with square corners; both parting sheets at the same temperature.",
        ),
        limitations=(
            "Serrated, perforated and louvred fins have the same basic geometry but more edge area; use the "
            "maker's surface data for them.",
            "The area density is per volume between the plates of this layer, not of the whole core.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-9402", "mechanical/V-8504", "mechanical/V-9501"),
        formula=_formula,
    )
)
