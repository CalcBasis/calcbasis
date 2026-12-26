"""mechanical/J-6707 — built-up and spaced wood columns (NDS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_COLUMN_C, NDS_E_MIN, NDS_SCOPE, missing, nds2024, nds_stability, scope_error

CALC_ID = "mechanical/J-6707"


_FASTENER = {"nailed": 0.6, "bolted": 0.75}
# slope and largest value of the end block constant in psi, 15.2.2.5
_BLOCK = {"A": (9.55, 468.0), "B": (8.14, 399.0), "C": (6.73, 330.0), "D": (5.32, 261.0)}
_PSI = 0.006894757293168361


def _spaced(v, thin: float, wide: float) -> tuple[float, float]:
    """Factor K_x and end block load of a spaced column, after the limits of 15.2.3.2."""
    if v["end_distance"] is None or v["block_distance"] is None:
        raise missing(CALC_ID, "a spaced column needs end_distance and block_distance.", "Give both.")
    share = v["end_distance"] / (1000.0 * v["length_thin"])
    if share > 0.1 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the connectors must sit within a tenth of the length from the end.", "Move them.")
    if thin > 80.0 * (1.0 + 1e-9) or wide > 50.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "l_t/t may not pass 80, nor l_w/d 50.", "Use larger members or brace them.")
    if 1000.0 * v["block_distance"] / v["thickness"] > 40.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "l_3/t may not pass 40.", "Add blocks.")
    slope, top = _BLOCK[v["species_group"]]
    block = min(max(slope * (thin - 11.0), 0.0), top) * _PSI
    return 2.5 if share <= 0.05 * (1.0 + 1e-9) else 3.0, block * v["thickness"] * v["width"] / 1000.0


def _formula(v, ctx):
    joint, layers, thick, face = v["joint"], v["layers"], v["thickness"], v["width"]
    if layers < 2:
        raise scope_error(CALC_ID, "the column needs two layers at least.", "Use J-6703 for one piece.")
    strength, modulus, c = v["compressive_strength"], v["modulus_min"], NDS_COLUMN_C[v["material"]]

    def stability(ratio: float, fixity: float = 1.0) -> float:
        return nds_stability(0.822 * fixity * modulus / ratio**2 / strength, c)

    wide = 1000.0 * v["length_wide"] / face
    fixity, block, single = 1.0, 0.0, 0.0
    if joint == "spaced":
        thin = 1000.0 * v["length_thin"] / thick
        fixity, block = _spaced(v, thin, wide)
        first, second = stability(wide), stability(thin, fixity)
        factor = min(first, second)
    else:
        if thick < 38.1 * (1.0 - 1e-9):
            raise scope_error(CALC_ID, "layers must be 1 1/2 in thick at least.", "Use thicker layers.")
        thin = 1000.0 * v["length_thin"] / (layers * thick)
        if max(wide, thin) > 50.0 * (1.0 + 1e-9):
            raise scope_error(CALC_ID, "l/d may not pass 50.", "Use a larger section, or brace the column.")
        first, second = stability(wide), _FASTENER[joint] * stability(thin)
        alone = max(wide, thin * layers)
        single = stability(alone) if alone <= 50.0 * (1.0 + 1e-9) else 0.0
        factor = max(min(first, second), single)
    load = strength * factor * layers * thick * face / 1000.0
    if v["force"] > load * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is above the design load.")
    return {
        "utilization": v["force"] / load,
        "design_load": load,
        "stability_factor": factor,
        "factor_wide": first,
        "factor_thin": second,
        "slenderness_wide": wide,
        "slenderness_thin": thin,
        "single_factor": single,
        "fixity": fixity,
        "block_force": block,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Built-up and spaced wood columns (NDS)",
        version="1.0.0",
        summary="Design load of a nailed or bolted built-up wood column of 2 to 5 layers, or of a spaced column joined with end blocks, with the stability factors in both directions and the force in the end blocks.",
        keywords=(
            "built-up column",
            "spaced column",
            "multi-ply studs",
            "column stability factor",
            "Kf",
            "end block",
            "split ring",
            "king stud",
            "jack stud",
            "组合柱",
            "拼合柱",
            "分肢柱",
            "多层墙骨柱",
            "稳定系数",
            "端部填块",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "joint",
                "nailed or bolted: layers in contact, joined as 15.3.3 or 15.3.4 asks. spaced: members apart, with blocks at the ends and in the middle.",
                kind="choice",
                choices=("nailed", "bolted", "spaced"),
            ),
            Param(
                "layers", "Number of layers or of spaced members.", symbol="n", hard_min=1.0, whole=True, hard_max=5.0
            ),
            Param(
                "thickness",
                "Thickness of one layer or member.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the wide face of a layer or member.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_wide",
                "Effective length for buckling parallel to the wide faces.",
                unit="m",
                symbol="l_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_thin",
                "Effective length for buckling at right angles to the wide faces.",
                unit="m",
                symbol="l_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Adjusted compression design value without C_P.",
                unit="MPa",
                symbol="F_c*",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            NDS_E_MIN,
            Param(
                "material",
                "sawn, or glulam also for structural composite lumber.",
                kind="choice",
                choices=("sawn", "glulam"),
                required=False,
                default="sawn",
                default_reason="sawn lumber",
            ),
            Param(
                "force",
                "Compression force.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
            Param(
                "end_distance",
                "Spaced: distance from the end of the column to the centre of the connectors in the end block.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "block_distance",
                "Spaced: distance from the middle block to the centre of the connectors in the end block.",
                unit="m",
                symbol="l_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "species_group",
                "Spaced: group of the wood for the connectors. A: G from 0.60, B: from 0.49, C: from 0.42, D: below.",
                kind="choice",
                choices=("A", "B", "C", "D"),
                required=False,
                default="B",
                default_reason="Douglas fir-larch, southern pine",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("design_load", "Design load of the column.", "kN", "P_r"),
            Output("stability_factor", "Stability factor that governs, with K_f.", "1", "C_P"),
            Output("factor_wide", "Stability factor parallel to the wide faces.", "1", "C_Pw"),
            Output("factor_thin", "Stability factor at right angles to the wide faces, with K_f.", "1", "C_Pt"),
            Output("slenderness_wide", "Slenderness parallel to the wide faces.", "1", "l_w/d"),
            Output(
                "slenderness_thin",
                "Slenderness at right angles to the wide faces, of the whole section or of one spaced member.",
                "1",
                "l_t/d_t",
            ),
            Output(
                "single_factor",
                "Stability factor of one layer on its own. 0 if it is too slender or for a spaced column.",
                "1",
                "C_P1",
            ),
            Output("fixity", "Factor for the end blocks. 1 for a built-up column.", "1", "K_x"),
            Output(
                "block_force",
                "Spaced: load that the connectors in each face of an end block must carry. 0 for a built-up column.",
                "kN",
                "P_b",
            ),
        ),
        formulas=(
            "C_P = K_f·(a - √(a² - α/c)), a = (1 + α)/(2·c), α = F_cE/F_c*",
            "built-up: F_cE = 0.822·E_min'/(l/d)², d = d (wide), n·t (thin); K_f = 1 (wide), 0.6 nailed, 0.75 bolted (thin)",
            "spaced, thin: F_cE = 0.822·K_x·E_min'/(l_t/t)², K_x = 2.5 for e ≤ l_t/20, 3 for e ≤ l_t/10",
            "P_r = F_c*·C_P·n·t·d, built-up: at least that of the separate layers",
            "end block: P_b = K_S·t·d, K_S = 9.55, 8.14, 6.73, 5.32·(l_t/t - 11) ≤ 468, 399, 330, 261 psi for A to D",
        ),
        assumptions=(
            "All layers are alike, run over the full length and carry the force in the middle of the section.",
            "For layers of different wood, give the values of the weakest one.",
        ),
        limitations=(
            NDS_SCOPE,
            "Nails or bolts must meet the lengths, spacings and edge distances of 15.3.3 or 15.3.4; this is not checked.",
            "Built-up columns may reach l/d = 75 while they are being erected; that case is not covered.",
            "The holes of split rings and bolts, bearing at the ends and bending are not checked.",
            "For a spaced column the effective length may not be taken below the real one.",
        ),
        sources=(
            nds2024(
                "15.2, 15.3",
                "Spaced and built-up columns, with the factor K_x that the errata of 2026 put back into the equation.",
            ),
        ),
        related=(
            "mechanical/J-6703",
            "mechanical/J-6704",
            "mechanical/J-7505",
            "mechanical/J-6601",
        ),
        formula=_formula,
    )
)
