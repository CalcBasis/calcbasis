"""mechanical/L-8106 — vertical seismic action, GB/T 50011-2010 (2024) 5.3.1 to 5.3.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8106"

METHODS = ("tall_building", "roof_truss", "long_span_cantilever")
VERTICAL_RATIO = 0.65
EQUIVALENT = 0.75
EFFECT_FACTOR = 1.5
# Table 5.3.2: structure -> intensity key -> (site I, site II, site III/IV); None where not calculated
ROOF = {
    "steel_truss_space_grid": {"8": (None, 0.08, 0.10), "8_0.30g": (0.10, 0.12, 0.15), "9": (0.15, 0.15, 0.20)},
    "concrete_truss": {"8": (0.10, 0.13, 0.13), "8_0.30g": (0.15, 0.19, 0.19), "9": (0.20, 0.25, 0.25)},
}
STATIC = {"8": 0.10, "8_0.30g": 0.15, "9": 0.20}
SITES = ("I", "II", "III", "IV")

SOURCE = gb50011(
    "5.3.1, expressions (5.3.1-1) and (5.3.1-2), 5.3.2, Table 5.3.2, 5.3.3",
    "Tall buildings at intensity 9: F_Evk = α_vmax G_eq, α_vmax = 0.65 αmax, G_eq = 0.75 of the gravity "
    "representative value, F_vi = G_i H_i / Σ G_j H_j · F_Evk, storey effects ×1.5. Space grids, steel trusses "
    "and concrete roof trusses over 24 m: coefficient × G_E of Table 5.3.2 (steel 8: not calculated (0.10), "
    "0.08 (0.12), 0.10 (0.15); 9: 0.15, 0.15, 0.20; concrete 8: 0.10 (0.15), 0.13 (0.19), 0.13 (0.19); 9: "
    "0.20, 0.25, 0.25 for site I, II, III–IV, brackets at 0.30g). Long cantilevers and other long spans: 10 %, "
    "15 % and 20 % of G_E at 8, 8 (0.30g) and 9.",
)


def _formula(v, ctx):
    method, inten = v["method"], v["intensity"]
    if method == "tall_building":
        if inten != "9":
            ctx.warn("intensity_not_9", "5.3.1 requires the vertical action of tall buildings at intensity 9; it "
                     "is computed here for the intensity given.")  # fmt: skip
        rows = v["storeys"]
        amax = v["alpha_max"]
        if not rows or amax is None:
            raise CalcError("missing_input", f"{CALC_ID}: the tall-building method needs storeys and alpha_max.",
                            hint="alpha_max is the horizontal αmax of mechanical/L-8003 (frequent earthquake).")  # fmt: skip
        total = sum(r["gravity"] for r in rows)
        fevk = VERTICAL_RATIO * amax * EQUIVALENT * total
        sgh = sum(r["gravity"] * r["height"] for r in rows)
        forces = [r["gravity"] * r["height"] / sgh * fevk for r in rows]
        k = int(v["storey"]) if v["storey"] is not None else len(rows)
        if k > len(rows):
            raise CalcError("invalid_value", f"{CALC_ID}: storey {k} is above the top storey {len(rows)}.",
                            hint="storey counts the rows from 1 at the base.")  # fmt: skip
        axial = sum(forces[k - 1 :])
        ctx.warn("storey_forces", "Vertical forces F_vi: " + "; ".join(f"{i} {f:.4g} kN" for i, f in
                 enumerate(forces, start=1)) + ". Storey effects are ×1.5.")  # fmt: skip
        return {"vertical_action": fevk, "storey_vertical_force": forces[k - 1], "storey_axial_force": axial,
                "design_storey_axial_force": EFFECT_FACTOR * axial, "vertical_coefficient": VERTICAL_RATIO * amax,
                "gravity_load": total}  # fmt: skip
    if v["gravity_load"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give gravity_load, the gravity representative value G_E.",
                        hint="mechanical/L-8006 gives G_E.")  # fmt: skip
    key = inten if inten == "9" or v["design_acceleration"] != "0.30g" else "8_0.30g"
    if inten not in ("8", "9"):
        raise CalcError("out_of_scope", f"{CALC_ID}: 5.3.2 and 5.3.3 give values for intensity 8 and 9 only.",
                        hint="At intensity 6 and 7 the code does not ask for the vertical action of these members.")  # fmt: skip
    if method == "roof_truss":
        if v["roof_structure"] is None or v["site_class"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: Table 5.3.2 needs roof_structure and site_class.",
                            hint="roof_structure is steel_truss_space_grid or concrete_truss.")  # fmt: skip
        coef = ROOF[v["roof_structure"]][key][min(SITES.index(v["site_class"]), 2)]
        if coef is None:
            ctx.warn("not_required", "Table 5.3.2: not calculated for steel trusses and space grids at 8 "
                     "(0.20g) on site class I.")  # fmt: skip
            coef = 0.0
    else:
        coef = STATIC[key]
    return {"vertical_action": coef * v["gravity_load"], "vertical_coefficient": coef,
            "gravity_load": v["gravity_load"]}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Vertical seismic action (GB 50011)",
        version="1.0.0",
        summary=(
            "Characteristic vertical seismic action by GB/T 50011-2010 (2024 edition) 5.3: for tall buildings "
            "at intensity 9 the total F_Evk = 0.65 αmax · 0.75 ΣG distributed as G_i H_i with storey effects "
            "×1.5; for roof trusses and space grids over 24 m the coefficient of Table 5.3.2 × G_E; for long "
            "cantilevers and other long spans 10 %, 15 % or 20 % of G_E."
        ),
        keywords=(
            "GB 50011",
            "vertical seismic action",
            "vertical earthquake",
            "long cantilever",
            "roof truss seismic",
            "竖向地震作用",
            "竖向地震作用系数",
            "长悬臂",
            "大跨度",
            "屋架",
            "抗震",
        ),
        inputs=(
            Param(
                "method",
                "tall_building (5.3.1), roof_truss (5.3.2) or long_span_cantilever (5.3.3).",
                kind="choice",
                choices=METHODS,
            ),  # fmt: skip
            Param("intensity", "Seismic fortification intensity.", kind="choice", choices=("6", "7", "8", "9")),
            Param(
                "design_acceleration",
                "Design basic acceleration at intensity 8: 0.20g or 0.30g.",
                kind="choice",
                choices=("0.20g", "0.30g"),
                default="0.20g",
                default_reason="the lower acceleration of intensity 8",
            ),  # fmt: skip
            Param(
                "gravity_load",
                "Gravity representative value G_E of the structure or member.",
                unit="kN",
                symbol="G_E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "roof_structure",
                "For roof_truss: steel_truss_space_grid or concrete_truss.",
                kind="choice",
                choices=tuple(ROOF),
                required=False,
            ),  # fmt: skip
            Param("site_class", "For roof_truss: site class.", kind="choice", choices=SITES, required=False),
            Param(
                "storeys",
                "For tall_building: mass points from the base upwards.",
                kind="table",
                required=False,
                fields=(
                    Param(
                        "gravity",
                        "Gravity representative value of the mass point.",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),  # fmt: skip
                    Param(
                        "height",
                        "Height of the mass point above the base.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),  # fmt: skip
                ),
                min_rows=1,
                max_rows=120,
            ),
            Param(
                "alpha_max",
                "For tall_building: horizontal αmax (frequent earthquake).",
                symbol="α_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "storey",
                "For tall_building: storey whose vertical force and axial force are wanted (top by default).",
                symbol="i",
                required=False,
                whole=True,
                hard_min=1.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("vertical_action", "Total vertical seismic action (characteristic).", "kN", "F_Evk"),
            Output("design_storey_axial_force", "Storey vertical seismic force ×1.5.", "kN", "1.5 N_Ev"),
            Output("storey_vertical_force", "Vertical force at the storey.", "kN", "F_vi", intermediate=True),
            Output(
                "storey_axial_force", "Sum of the vertical forces from the storey up.", "kN", "N_Ev", intermediate=True
            ),  # fmt: skip
            Output(
                "vertical_coefficient",
                "Vertical coefficient (α_vmax, or fraction of G_E).",
                "1",
                "α_v",
                intermediate=True,
            ),  # fmt: skip
            Output("gravity_load", "Total gravity representative value.", "kN", "G_E", intermediate=True),
        ),
        formulas=(
            "F_Evk = α_vmax G_eq, α_vmax = 0.65 α_max, G_eq = 0.75 Σ G_i; F_vi = G_i H_i / Σ G_j H_j · F_Evk",
            "storey effects × 1.5 (tall buildings)",
            "F_Evk = α_v G_E (Table 5.3.2 roof trusses and space grids)",
            "F_Evk = 0.10, 0.15, 0.20 G_E (long cantilevers and long spans at 8, 8 (0.30g), 9)",
        ),
        assumptions=("Characteristic values; combine with the factors of mechanical/L-8107.",),
        limitations=(
            "Large-span space structures may instead use the vertical modal response spectrum (5.3.4), with "
            "0.65 of the horizontal coefficient and Tg of group 1; not done here.",
            "Seismic isolation (chapter 12) has its own rules.",
        ),
        sources=(SOURCE,),
        related=("mechanical/L-8003", "mechanical/L-8006", "mechanical/L-8107"),
        formula=_formula,
    )
)
