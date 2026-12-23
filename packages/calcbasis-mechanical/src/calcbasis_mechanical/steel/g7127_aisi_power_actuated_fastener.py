"""mechanical/G-7127 — power-actuated fasteners in steel and concrete, AISI S100-16 J5 and J7.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s100

CALC_ID = "mechanical/G-7127"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
BASE_STRESS = 455.0  # MPa
STEEL_TENSION = (0.60, 2.65, 0.50)
STEEL_SHEAR = (0.60, 2.65, 0.55)
PULL_OUT = (0.40, 4.00, 0.30)
PULL_OVER = (0.50, 3.00, 0.40)
BEARING = (0.80, 2.05, 0.65)
PULL_OUT_SHEAR = (0.60, 2.55, 0.50)
EDGE = (0.50, 3.00, 0.75)
CONCRETE = (0.50, 3.25, 0.40)
HEAD = {
    "simple": (1.5, 3.2),
    "threaded_stud": (1.5, 3.2),
    "tapered_large": (1.5, 3.7),
    "tapered_small": (1.25, 3.7),
    "spring_washer": (2.0, 3.7),
}
MINIMUM = {
    "steel": ((5.08, 25.4, 12.7), (math.inf, 40.6, 25.4)),
    "concrete": ((4.01, 102.0, 81.3), (5.00, 127.0, 88.9), (math.inf, 152.0, 102.0)),
}


def _refuse(text, hint):
    raise CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _missing(name, why):
    raise CalcError(
        "missing_input", f"{CALC_ID}: {name} is needed {why}. No result is returned.", hint=f"Enter {name}."
    )


def _distances(v, ctx, base):
    d = v["shank_diameter"]
    spacing, edge = next((s, e) for limit, s, e in MINIMUM[base] if d < limit)
    for name, value, least in (("spacing", v["spacing"], spacing), ("edge_distance", v["edge_distance"], edge)):
        if value is not None and value < 0.999 * least:
            _refuse(f"{name} is {value:g} mm, but at least {least:g} mm is needed.", "Move the fasteners apart.")
        if value is None:
            ctx.warn(f"{name}_not_checked", f"{name} is not given. It must be at least {least:g} mm.")
    return {"least_spacing": spacing, "least_edge_distance": edge}


def _steel(v, ctx, basis):
    ds, t1, t2 = v["shank_diameter"], v["sheet_thickness"], v["base_thickness"]
    for name in ("sheet_thickness", "sheet_tensile", "base_thickness", "base_yield"):
        if v[name] is None:
            _missing(name, "for a fastener in steel")
    if t1 > 1.52 * 1.001 or t2 > 19.1 * 1.001:
        _refuse("The sheet may have at most 1.52 mm and the base steel at most 19.1 mm.", "Use tests or screws.")
    d = v["embedded_diameter"] or ds
    hard = BASE_STRESS * math.exp(v["hardness"] / 40.0)
    area = math.pi * d**2 / 4.0
    pull_over, bearing = HEAD[v["head"]]
    out = {"fastener_tensile_strength": hard}
    shear = {"fastener_shear": (0.6 * area * hard, STEEL_SHEAR)}
    if t2 >= 2.87 * 0.999:
        shear["pull_out_in_shear"] = (
            d**1.8 * t2**0.2 * (v["base_yield"] * E_STEEL**2) ** (1.0 / 3.0) / 30.0,
            PULL_OUT_SHEAR,
        )
    else:
        _refuse("The base steel is thinner than 2.87 mm.", "Use screws, or test the connection.")
    if (
        t2 >= 2.0 * t1 * 0.999
        and t2 >= 3.18 * 0.999
        and 3.71 * 0.999 <= ds <= 4.50 * 1.001
        and v["point_through"] == "yes"
    ):
        shear["bearing"] = (bearing * ds * t1 * v["sheet_tensile"], BEARING)
    else:
        ctx.warn(
            "bearing_not_covered",
            "Bearing and tilting is outside its limits (t_2 ≥ 2·t_1, t_2 ≥ 3.18 mm, shank 3.71 to 4.50 mm, point "
            "through the base steel), so the shear strength of the sheet needs a test.",
        )
    if v["edge_distance"] is not None:
        shear["edge_tearing"] = (1.2 * t1 * (v["edge_distance"] - ds / 2.0) * v["sheet_tensile"], EDGE)
    strengths = {name: available(p, basis, f) for name, (p, f) in shear.items()}
    out |= {name: p / 1e3 for name, (p, _) in shear.items()}
    out["available_shear"] = min(strengths.values()) / 1e3
    tension = {"fastener_tension": (area * hard, STEEL_TENSION)}
    if v["washer_diameter"] is not None:
        tension["pull_over"] = (pull_over * t1 * min(v["washer_diameter"], 15.2) * v["sheet_tensile"], PULL_OVER)
    if v["pull_out_strength"] is not None:
        tension["pull_out"] = (v["pull_out_strength"] * 1e3, PULL_OUT)
    out |= {name: p / 1e3 for name, (p, _) in tension.items()}
    if len(tension) == 3:
        out["available_tension"] = min(available(p, basis, f) for p, f in tension.values()) / 1e3
    elif v["tension"] > 0.0:
        _missing("pull_out_strength" if v["pull_out_strength"] is None else "washer_diameter", "with a tension force")
    return out


def _concrete(v, ctx, basis):
    for name in ("embedment", "concrete_thickness", "concrete_strength"):
        if v[name] is None:
            _missing(name, "for a fastener in concrete")
    if v["shank_diameter"] < 3.0 * 0.999 or v["embedment"] < 25.4 * 0.999 or v["concrete_strength"] < 17.2 * 0.999:
        _refuse(
            "The rule needs a shank of 3.0 mm, 25.4 mm embedment and 17.2 MPa concrete.",
            "Use the strength from the approval of the manufacturer.",
        )
    if v["concrete_thickness"] < 3.0 * v["embedment"] * 0.999:
        _refuse("The concrete is thinner than three times the embedment.", "Use less embedment or thicker concrete.")
    if v["tension"] > 0.0:
        _refuse("The rule covers only shear in concrete.", "Take the tension strength from the approval.")
    ctx.warn("track_only", "This value holds for tracks of cold-formed steel framing on normal weight concrete.")
    return {"concrete_pull_out": 6.45, "available_shear": available(6.45, basis, CONCRETE)}


def _formula(v, ctx):
    base = v["base_material"]
    out = _distances(v, ctx, base) | (_steel if base == "steel" else _concrete)(v, ctx, v["design_basis"])
    uses = [v["shear"] / out["available_shear"]]
    if v["tension"] > 0.0:
        uses.append(v["tension"] / out["available_tension"])
        if v["shear"] > 0.0:
            ctx.warn(
                "combined", "AISI S100 asks to consider shear with tension but gives no formula. Use the approval."
            )
    out["utilisation"] = max(uses)
    if out["utilisation"] > 1.0 and not math.isclose(out["utilisation"], 1.0, rel_tol=1e-9):
        ctx.warn(
            "strength_exceeded", f"The utilisation is {out['utilisation']:.2f}. The fastener is not strong enough."
        )
    return out


def _opt(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Power-actuated fastener in steel or concrete (AISI S100)",
        version="1.0.0",
        summary=(
            "Shear and tension strength of a power-actuated fastener that holds a cold-formed sheet on steel, and the "
            "shear strength of one that holds a framing track on concrete."
        ),
        keywords=(
            "power-actuated fastener strength",
            "powder-actuated pin steel deck",
            "PAF pull-over pull-out shear AISI S100 J5",
            "shot pin track to concrete",
            "nail gun fastener steel beam",
            "射钉 承载力",
            "射钉 压型钢板 钢梁 抗剪",
            "龙骨 射钉 混凝土 AISI S100",
        ),
        inputs=(
            basis_param(),
            Param("base_material", "What the fastener is driven into.", kind="choice", choices=("steel", "concrete")),
            Param(
                "shank_diameter",
                "Nominal shank diameter.",
                unit="mm",
                symbol="d_s",
                hard_min=2.69,
                hard_max=5.23,
            ),
            _opt("sheet_thickness", "Thickness of the sheet under the head.", "mm", "t_1"),
            _opt("sheet_tensile", "Tensile strength of the sheet.", "MPa", "F_u1"),
            _opt("base_thickness", "Thickness of the base steel.", "mm", "t_2"),
            _opt("base_yield", "Yield stress of the base steel.", "MPa", "F_y2"),
            Param(
                "hardness",
                "Rockwell C hardness of the fastener.",
                symbol="HRC",
                default=52.0,
                default_reason="AISI S100 names 52 as the hardness for its fixed strength of 1790 MPa.",
                hard_min=20.0,
                hard_max=60.0,
            ),
            Param(
                "head",
                "Head: simple flat head with or without washer, threaded stud, tapered standoff head with a/d_s ≥ 1.6 "
                "(tapered_large) or ≥ 1.4 (tapered_small), or collapsible spring washer.",
                kind="choice",
                choices=tuple(HEAD),
                default="simple",
                default_reason="The common pin with a flat head.",
            ),
            Param(
                "point_through",
                "Whether the whole point of the fastener is through the base steel.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="The usual condition in beam flanges.",
            ),
            _opt(
                "embedded_diameter", "Average diameter in the base steel. The shank diameter if left out.", "mm", "d_ae"
            ),
            _opt("washer_diameter", "Diameter of the head or washer, for pull-over.", "mm", "d_w"),
            _opt("pull_out_strength", "Nominal pull-out strength in tension from tests.", "kN", "P_not"),
            _opt("edge_distance", "Distance from the fastener to the edge of the sheet or concrete.", "mm", "e"),
            _opt("spacing", "Distance between fasteners.", "mm", "s"),
            _opt("embedment", "Embedment in concrete.", "mm", "h_ET"),
            _opt("concrete_thickness", "Thickness of the concrete.", "mm", "d_c"),
            _opt("concrete_strength", "Compressive strength of the concrete.", "MPa", "f_c"),
            Param(
                "shear",
                "Required shear per fastener.",
                unit="kN",
                symbol="V",
                default=0.0,
                default_reason="Only the strength is asked for.",
                hard_min=0.0,
            ),
            Param(
                "tension",
                "Required tension per fastener.",
                unit="kN",
                symbol="T",
                default=0.0,
                default_reason="No tension.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_shear", "Available shear strength per fastener.", "kN", "P_av"),
            Output("available_tension", "Available tension strength per fastener.", "kN", "P_at"),
            Output("utilisation", "Largest utilisation.", "1", "U"),
            Output("fastener_shear", "Nominal shear strength of the fastener.", "kN", "P_nvp"),
            Output("bearing", "Nominal bearing and tilting strength.", "kN", "P_nb"),
            Output("pull_out_in_shear", "Nominal pull-out strength in shear.", "kN", "P_nos"),
            Output("edge_tearing", "Nominal strength of the sheet at its edge.", "kN", "P_nv"),
            Output("fastener_tension", "Nominal tension strength of the fastener.", "kN", "P_ntp"),
            Output("pull_over", "Nominal pull-over strength.", "kN", "P_nov"),
            Output("pull_out", "Nominal pull-out strength, as entered.", "kN", "P_no"),
            Output("concrete_pull_out", "Nominal shear strength in concrete.", "kN", "P_nc"),
            Output("least_spacing", "Least spacing.", "mm", "s_min"),
            Output("least_edge_distance", "Least edge distance.", "mm", "e_min"),
            Output(
                "fastener_tensile_strength", "Tensile strength of the fastener steel.", "MPa", "F_uh", intermediate=True
            ),
        ),
        formulas=(
            "F_uh = 455·e^(HRC/40) MPa",
            "P_nvp = 0.6·π·d_ae²/4·F_uh, φ = 0.60, 0.55, Ω = 2.65",
            "P_nb = α_b·d_s·t_1·F_u1, α_b = 3.2 or 3.7, φ = 0.80, 0.65, Ω = 2.05",
            "P_nos = d_ae^1.8·t_2^0.2·(F_y2·E²)^(1/3)/30, φ = 0.60, 0.50, Ω = 2.55",
            "P_nv = 1.2·t_1·(e − d_s/2)·F_u1, φ = 0.50, 0.75, Ω = 3.00",
            "P_ntp = π·d_ae²/4·F_uh, φ = 0.60, 0.50, Ω = 2.65",
            "P_nov = α_w·t_1·d_w·F_u1, d_w ≤ 15.2 mm, φ = 0.50, 0.40, Ω = 3.00",
            "P_not from tests, φ = 0.40, 0.30, Ω = 4.00",
            "P_nc = 6.45 kN (track on concrete), φ = 0.50, 0.40, Ω = 3.25",
        ),
        assumptions=(
            "The two values of φ are for LRFD and LSD.",
            "Pull-out in shear needs a depth of at least 0.6·t_2 in the base steel.",
            "α_w is 1.5, 1.5, 1.5, 1.25 and 2.0, and α_b is 3.2, 3.2, 3.7, 3.7 and 3.7, in the order of the heads.",
        ),
        limitations=(
            "Sheet up to 1.52 mm, base steel from 2.87 to 19.1 mm. Net section rupture is a separate check with holes of "
            "1.1·d_s.",
            "Diaphragms follow AISI S310.",
            "The product approval of the fastener takes precedence.",
        ),
        sources=(s100("J5.1 to J5.4, J6.1, table J6-1, J7.2"),),
        related=("mechanical/G-7120", "mechanical/G-7121", "mechanical/G-7125", "mechanical/G-7129"),
        formula=_formula,
    )
)
