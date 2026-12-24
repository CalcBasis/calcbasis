"""mechanical/R-8702 — Seismic capacity index of a storey of an existing concrete frame (GB 50023)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive, zero

CALC_ID = "mechanical/R-8702"
gb50023 = _read(
    "GB 50023-2009, Standard for seismic appraisal of buildings",
    _MOHURD,
    2009,
    _LIBRARY + "e514e4c659.html",
)
# characteristic strengths of Table A.0.2-1 in MPa: axial, bending
OLD = {
    "C13": (8.7, 9.6),
    "C15": (10.0, 11.0),
    "C18": (12.1, 13.3),
    "C20": (13.5, 15.0),
    "C23": (15.4, 17.0),
    "C25": (17.0, 18.5),
    "C28": (18.8, 20.6),
    "C30": (20.0, 22.0),
    "C35": (23.5, 26.0),
    "C40": (27.0, 29.5),
    "C45": (29.5, 32.5),
    "C50": (32.0, 35.0),
    "C55": (34.0, 37.5),
    "C60": (36.0, 39.5),
}
YIELDS = {"HPB235": 235.0, "HRB335": 335.0, "HRB400": 400.0}
SYSTEMS = {"gb50011": 1.4, "class_b": 1.25, "class_a": 1.0, "not_seismic": 0.8}


def column_moment(force, b, h, h0, top, area, steel, bending):
    """Bending strength of a column with the same bars on both faces, in N·mm (C.0.3)."""
    fyk = YIELDS[steel]
    limit = 0.60 if steel == "HPB235" else 0.55
    pair = fyk * area * (h0 - top)
    if force <= limit * bending * b * h0:
        return pair + 0.5 * force * h * (1.0 - force / (bending * b * h))
    slope = limit - 0.8
    depth = (slope * force - limit * fyk * area) / (slope * bending * b * h0 - fyk * area)
    return pair + depth * (1.0 - 0.5 * depth) * bending * b * h0**2 - force * (0.5 * h - top)


def _formula(v, ctx):
    b, h, h0, top = v["width"], v["height"], v["effective_depth"], v["bar_edge"]
    if not top < h0 < h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must lie between bar_edge and height.",
            hint="All three are measured along the shear force, in mm.",
        )
    axial, bending = OLD[v["concrete"]]
    force = v["force"] * 1000.0
    moment = column_moment(force, b, h, h0, top, v["bar_area"], v["bar_steel"], bending)
    if moment <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force alone crushes the column.",
            hint="Check the force in kN and the strength of the concrete.",
        )
    clear = v["clear_height"]
    by_bending = 2.0 * moment / clear
    slope = clear / (2.0 * h0)
    counted = min(force, 0.3 * axial * b * h)
    ties = YIELDS[v["tie_steel"]] * v["tie_area"] / v["tie_spacing"] * h0
    by_shear = 0.16 / (slope + 1.5) * axial * b * h0 + ties + 0.056 * counted
    column = min(by_bending, by_shear) / 1000.0
    if by_shear < by_bending:
        ctx.warn("brittle_columns", "The columns fail in shear before they yield in bending.")
    storey = v["columns"] * column + 0.7 * v["infill_shear"] + 0.7 * v["wall_shear"]
    ratio = storey / v["elastic_shear"]
    system = SYSTEMS[v["system"]] * v["damage_factor"]
    index = system * v["local_factor"] * ratio
    if index < 1.0 - 1e-9:
        ctx.warn("index_below_one", "The index is below 1. The storey needs strengthening or another measure.")
    return {
        "index": index,
        "yield_coefficient": ratio,
        "storey_strength": storey,
        "column_strength": column,
        "column_by_bending": by_bending / 1000.0,
        "column_by_shear": by_shear / 1000.0,
        "column_moment": moment / 1e6,
        "slenderness": slope,
        "system_factor": system,
        "needed_strength": v["elastic_shear"] / (system * v["local_factor"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic capacity index of a storey of an existing concrete frame (GB 50023)",
        version="1.0.0",
        summary="Shear strength of a storey of an old concrete building from its columns, infill walls and shear walls, its yield coefficient, and the seismic capacity index of the second stage of appraisal, to GB 50023, 6.2.11 and Appendix C.",
        keywords=(
            "seismic appraisal",
            "existing building",
            "storey shear strength",
            "seismic capacity index",
            "yield coefficient",
            "old frame",
            "楼层综合抗震能力指数",
            "抗震鉴定",
            "第二级鉴定",
            "楼层受剪承载力",
            "屈服强度系数",
            "体系影响系数",
            "GB 50023",
        ),
        inputs=(
            positive(
                "elastic_shear",
                "Elastic seismic shear force of the storey in the plane that is checked, with the partial factor 1.0 (6.2.14).",
                "kN",
                "V_e",
            ),
            Param(
                "columns",
                "Number of alike columns in this plane.",
                whole=True,
                unit="1",
                symbol="n_c",
                hard_min=1.0,
                hard_max=1000.0,
            ),
            positive("width", "Side of a column across the shear force.", "mm", "b"),
            positive("height", "Side along the shear force.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "h_0"),
            positive("bar_edge", "From the centre of the pressed bars to the edge.", "mm", "a_s"),
            positive("clear_height", "Clear height of the column.", "mm", "H_n"),
            positive(
                "force", "Axial compression of a column under the gravity loads of the earthquake case.", "kN", "N"
            ),
            Param(
                "concrete",
                "Real grade of the concrete, from tests.",
                kind="choice",
                choices=(
                    "C13",
                    "C15",
                    "C18",
                    "C20",
                    "C23",
                    "C25",
                    "C28",
                    "C30",
                    "C35",
                    "C40",
                    "C45",
                    "C50",
                    "C55",
                    "C60",
                ),
            ),
            Param("bar_steel", "Steel of the long bars.", kind="choice", choices=("HPB235", "HRB335", "HRB400")),
            positive("bar_area", "Area of the bars at one face. The other face has the same.", "mm**2", "A_s"),
            Param(
                "tie_steel",
                "Steel of the ties.",
                kind="choice",
                choices=("HPB235", "HRB335", "HRB400"),
                default="HPB235",
                default_reason="usual in old buildings",
            ),
            positive("tie_area", "Area of all tie legs along the shear force.", "mm**2", "A_sv"),
            positive("tie_spacing", "Spacing of the ties.", "mm", "s"),
            zero(
                "infill_shear",
                "Sum of the shear strengths of frames with brick infill (C.0.4). Leave these columns out of columns.",
                "kN",
                "V_my",
                "no infill walls",
            ),
            zero(
                "wall_shear", "Sum of the shear strengths of concrete walls (C.0.5).", "kN", "V_wy", "no concrete walls"
            ),
            Param(
                "system",
                "How well the details meet the codes. gb50011: today's code. class_b: rules for class B. class_a: rules of the first stage. not_seismic: only rules without earthquakes.",
                kind="choice",
                choices=("gb50011", "class_b", "class_a", "not_seismic"),
            ),
            Param(
                "damage_factor",
                "0.8 to 1.0 for a structure that was damaged or tilted and then repaired.",
                unit="1",
                symbol="ψ_d",
                default=1.0,
                default_reason="no damage",
                hard_min=0.8,
                hard_max=1.0,
            ),
            Param(
                "local_factor",
                "Local factor, the smallest that applies: 0.8 to 0.95 beside brickwork, 0.7 to 0.95 for poor ties of infill walls, 0.6 to 0.9 for long floors between walls.",
                unit="1",
                symbol="ψ_2",
                default=1.0,
                default_reason="the local details meet the first stage",
                hard_min=0.6,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("index", "Seismic capacity index. At least 1 passes.", "1", "β"),
            Output("yield_coefficient", "Storey strength over elastic shear force.", "1", "ξ_y"),
            Output("storey_strength", "Shear strength of the storey.", "kN", "V_y"),
            Output("column_strength", "Shear strength of one column.", "kN", "V_cy"),
            Output("column_by_bending", "Shear force when both ends of the column yield.", "kN", "V_cm"),
            Output("column_by_shear", "Shear force at which the column fails in shear.", "kN", "V_cv"),
            Output("column_moment", "Bending strength of the column with its axial force.", "kN*m", "M_u"),
            Output("slenderness", "Shear span ratio of the column.", "1", "λ"),
            Output("system_factor", "Factor of the system with the damage.", "1", "ψ_1"),
            Output("needed_strength", "Storey strength that gives an index of 1.", "kN", "V_n"),
        ),
        formulas=(
            "β = ψ_1·ψ_2·ξ_y, ξ_y = V_y/V_e, V_n = V_e/(ψ_1·ψ_2)",
            "ψ_1 = 1.4, 1.25, 1.0 or 0.8, times ψ_d",
            "V_y = n_c·V_cy + 0.7·V_my + 0.7·V_wy",
            "V_cy = min(V_cm, V_cv), V_cm = 2·M_u/H_n",
            "V_cv = 0.16·f_ck·b·h_0/(λ + 1.5) + f_yvk·A_sv·h_0/s + 0.056·N, λ = H_n/(2·h_0), N ≤ 0.3·f_ck·b·h",
            "N ≤ ξ_bk·f_cmk·b·h_0: M_u = f_yk·A_s·(h_0 − a_s) + 0.5·N·h·[1 − N/(f_cmk·b·h)]",
            "else M_u = f_yk·A_s·(h_0 − a_s) + ξ·(1 − 0.5·ξ)·f_cmk·b·h_0² − N·(0.5·h − a_s)",
            "ξ = [(ξ_bk − 0.8)·N − ξ_bk·f_yk·A_s]/[(ξ_bk − 0.8)·f_cmk·b·h_0 − f_yk·A_s]",
            "ξ_bk = 0.60 for HPB235, 0.55 for HRB335 and HRB400",
        ),
        assumptions=(
            "The bars at the top and the foot of a column are the same.",
            "The beams are stronger than the columns, as in most old frames.",
            "All columns of the storey reach their strength at the same time.",
        ),
        limitations=(
            "Follows GB 50023-2009. GB 55021-2021 replaced its clause 6.2.10 on the choice of the planes in April 2022. Check the other clauses against it.",
            "For concrete buildings of class A. The elastic shear force on bad ground must be multiplied by 1.1 to 1.6 (6.2.14).",
            "For different columns run the calculation for each kind and add their strengths.",
            "The first stage of the appraisal, with its rules for details, comes before this one.",
        ),
        sources=(
            gb50023("6.2.11 to 6.2.14", "Index and its factors."),
            gb50023("Appendix C", "Shear strength of a storey."),
            gb50023("Appendix A", "Characteristic strengths of old materials."),
        ),
        related=(
            "mechanical/R-4301",
            "mechanical/R-9504",
        ),
        formula=_formula,
    )
)
