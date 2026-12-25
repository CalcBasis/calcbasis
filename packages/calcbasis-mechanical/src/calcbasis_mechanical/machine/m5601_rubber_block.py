"""mechanical/M-5601 — bonded rubber block in compression and shear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-5601"
BLOCK = Source(
    title="Thin rubber layer between two stiff plates",
    license_status="own_derivation",
    note="Rubber hardly changes its volume, so when a bonded layer is pressed it has to flow out sideways with a parabolic profile. The pressure this needs "
    "obeys ∇²p = (12·G/t²)·(p/K − ε) with p = 0 at the free edges. Its mean value over ε adds to 3·G. For a round pad and a very large K this "
    "gives E_c = 3·G·(1 + 2·S²), S = d/(4·t). A round pad is solved with Bessel functions, a rectangle with a Fourier series.",
)


def _bessel_ratio(x: float) -> float:
    """I_1(x)/I_0(x) by its continued fraction, evaluated from far down."""
    if x > 1.0e4:
        return 1.0 - 1.0 / (2.0 * x) - 1.0 / (8.0 * x * x)  # asymptotic series, exact to 1e-12 here
    value = 0.0
    for order in range(int(30 + 2 * x), 0, -1):
        value = 1.0 / (2.0 * order / x + value)
    return value


def _round(radius: float, thick: float, g: float, bulk: float | None) -> float:
    """Mean pressure over compressive strain of a round layer."""
    if bulk is None:
        return 1.5 * g * (radius / thick) ** 2
    x = radius / thick * math.sqrt(12.0 * g / bulk)
    if x < 1e-3:
        return 1.5 * g * (radius / thick) ** 2 * (1.0 - x**2 / 6.0)
    return bulk * (1.0 - 2.0 * _bessel_ratio(x) / x)


def _rectangle(a: float, b: float, thick: float, g: float, bulk: float | None) -> float:
    """Mean pressure over compressive strain of a rectangular layer."""
    source = 12.0 * g / thick**2
    decay = 0.0 if bulk is None else source / bulk
    total = 0.0
    for n in range(1, 4001, 2):
        wave = math.sqrt((n * math.pi / a) ** 2 + decay)
        x = wave * b / 2.0
        total += 8.0 / (n * math.pi) ** 2 * source / wave**2 * (1.0 - math.tanh(x) / x)
    return total


def _formula(v, ctx):
    thick, g, bulk = v["layer_thickness"], v["shear_modulus"], v["bulk_modulus"]
    layers = whole(CALC_ID, v["layer_count"], "the number of rubber layers", 1)
    if v["shape"] == "round":
        need(CALC_ID, v, "a round pad", "diameter")
        d = v["diameter"]
        area, factor = math.pi / 4.0 * d**2, d / (4.0 * thick)
        pressed = _round(d / 2.0, thick, g, bulk)
        short = d
    else:
        need(CALC_ID, v, "a rectangular pad", "length", "width")
        a, b = v["length"], v["width"]
        area, factor = a * b, a * b / (2.0 * (a + b) * thick)
        pressed = _rectangle(min(a, b), max(a, b), thick, g, bulk)
        short = min(a, b)
    modulus = 3.0 * g + pressed
    height = layers * thick
    stiff, shear = modulus * area / height, g * area / height
    out = {
        "shape_factor": factor,
        "compression_modulus": modulus,
        "compression_stiffness": stiff,
        "shear_stiffness": shear,
        "stiffness_ratio": stiff / shear,
        "area": area,
    }
    if v["compression_force"] is not None:
        out["deflection"] = v["compression_force"] * 1e3 / stiff
        out["compression_strain"] = 100.0 * out["deflection"] / height
        out["mean_pressure"] = v["compression_force"] * 1e3 / area
        if out["compression_strain"] > 15.0:
            ctx.warn(
                "large_strain",
                "The rubber is pressed by more than 15 percent. It gets stiffer than calculated and lasts less long.",
            )
    if v["shear_force"] is not None:
        out["shear_deflection"] = v["shear_force"] * 1e3 / shear
        out["shear_strain"] = 100.0 * out["shear_deflection"] / height
        out["shear_stress"] = v["shear_force"] * 1e3 / area
        if out["shear_strain"] > 50.0:
            ctx.warn("large_shear", "The rubber is sheared by more than half of its height.")
    if height > short:
        ctx.warn("tall_block", "The block is taller than wide. It bends and can buckle; the result is then too stiff.")
    if factor < 0.5:
        ctx.warn("thick_layer", "The layer is thick for its width. The parabolic flow is then only a rough picture.")
    if bulk is not None and bulk < 100.0 * g:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a bulk modulus of {bulk:g} MPa is too low for rubber.",
            hint="Solid rubber has a bulk modulus of about a thousand times its shear modulus. Foam is not covered.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rubber block spring: compression and shear stiffness",
        version="1.0.1",
        summary="Stiffness of a rubber pad that is bonded between metal plates, pressed or sheared, with the shape factor, several layers and the "
        "compressibility of the rubber, and the deflection and strain under load.",
        keywords=(
            "rubber spring",
            "rubber mount stiffness",
            "shape factor",
            "bonded rubber block",
            "elastomer pad",
            "rubber in shear",
            "laminated rubber bearing",
            "橡胶弹簧",
            "橡胶垫刚度",
            "形状系数",
            "橡胶压缩",
            "橡胶剪切",
            "橡胶减震垫",
        ),
        inputs=(
            Param("shape", "Outline of the pad.", kind="choice", symbol="shape", choices=("round", "rectangle")),
            optional("diameter", "Diameter of a round pad.", "mm", "d"),
            optional("length", "Length of a rectangular pad.", "mm", "a"),
            optional("width", "Width of a rectangular pad.", "mm", "b"),
            positive("layer_thickness", "Thickness of one rubber layer.", "mm", "t"),
            Param(
                "layer_count",
                "Number of equal layers with metal sheets between them.",
                symbol="N",
                default=1.0,
                default_reason="single layer",
                hard_min=1.0,
            ),
            positive("shear_modulus", "Shear modulus of the rubber.", "MPa", "G"),
            optional("bulk_modulus", "Bulk modulus of the rubber. Left out: the rubber keeps its volume.", "MPa", "K"),
            optional("compression_force", "Force that presses the pad.", "kN", "F"),
            optional("shear_force", "Force along the plates.", "kN", "F_s"),
        ),
        outputs=(
            Output("compression_stiffness", "Stiffness in compression.", "N/mm", "k_c"),
            Output("shear_stiffness", "Stiffness in shear.", "N/mm", "k_s"),
            Output("shape_factor", "Loaded area over free area of a layer.", "1", "S"),
            Output("compression_modulus", "Apparent modulus of the bonded layer.", "MPa", "E_c"),
            Output("deflection", "Deflection in compression.", "mm", "f"),
            Output("compression_strain", "Deflection over height of the rubber.", "percent", "ε"),
            Output("mean_pressure", "Force over area.", "MPa", "p_m"),
            Output("shear_deflection", "Deflection in shear.", "mm", "f_s"),
            Output("shear_strain", "Shear deflection over height of the rubber.", "percent", "γ"),
            Output("shear_stress", "Mean shear stress.", "MPa", "τ"),
            Output("stiffness_ratio", "Stiffness in compression over stiffness in shear.", "1", "r"),
            Output("area", "Loaded area.", "mm**2", "A"),
        ),
        formulas=(
            "S = d/(4·t) (round), a·b/[2·(a + b)·t] (rectangle)",
            "round, no change of volume: E_c = 3·G·(1 + 2·S²)",
            "round: E_c = 3·G + K·[1 − 2·I_1(x)/(x·I_0(x))], x = (d/2)·√(12·G/K)/t",
            "rectangle: E_c = 3·G + Σ (8/(n²·π²))·(12·G/t²)/κ²·[1 − tanh(κ·b/2)/(κ·b/2)]",
            "n = 1, 3, 5, …; κ² = (n·π/a)² + 12·G/(K·t²)",
            "k_c = E_c·A/(N·t), k_s = G·A/(N·t)",
            "f = F/k_c, ε = f/(N·t), f_s = F_s/k_s, γ = f_s/(N·t)",
        ),
        assumptions=(
            "The rubber sticks to stiff plates and strains are small.",
            "The rubber is linear, with one shear modulus.",
        ),
        limitations=(
            "Rubber is stiffer under vibration than under a slow load, and stiffer in the cold.",
            "Pads that are not bonded slip at the plates and are softer.",
            "Allowable strains and creep come from the maker of the rubber.",
        ),
        sources=(BLOCK,),
        related=("mechanical/M-5602", "mechanical/M-5604", "mechanical/M-5605"),
        formula=_formula,
    )
)
