"""mechanical/M-5004 — strength of spring wire by the power formula of the wire diameter."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-5004"
ROYMECH = Source(
    title="Spring materials: strength of spring wire S_ut = A/d^m",
    publisher="RoyMech",
    license_status="cite_only",
    section="constants A and m",
    url="https://roymech.org/Useful_Tables/Springs/Springs_Materials.html",
    note="Read for the constants and for the torsional yield strength, and compared with a second table (MechCodex). The page calls them rough "
    "values for a first design. The standards of the wires were not read.",
)
# material: rows of (least diameter, largest diameter, m, A), share of the tensile strength that is the torsional yield strength
WIRES = {
    "music_wire": (((0.10, 6.5, 0.145, 2211.0),), 0.45),
    "oil_tempered": (((0.5, 12.0, 0.187, 1855.0),), 0.50),
    "hard_drawn": (((0.7, 12.0, 0.190, 1783.0),), 0.45),
    "chrome_vanadium": (((0.8, 12.0, 0.168, 2005.0),), 0.50),
    "chrome_silicon": (((1.6, 10.0, 0.108, 1975.0),), 0.50),
    "stainless_302": (((0.3, 2.5, 0.146, 1867.0), (2.5, 5.0, 0.263, 2065.0), (5.0, 10.0, 0.478, 2911.0)), 0.35),
    "phosphor_bronze": (((0.1, 0.6, 0.0, 1000.0), (0.6, 2.0, 0.028, 913.0), (2.0, 7.5, 0.064, 932.0)), 0.35),
}


def _formula(v, ctx):
    wire, shear = v["wire_diameter"], v["shear_stress"]
    if v["material"] == "other":
        need(CALC_ID, v, "another wire", "strength_constant", "strength_exponent", "torsional_yield_share")
        a, m, share = v["strength_constant"], v["strength_exponent"], v["torsional_yield_share"]
    else:
        rows, share = WIRES[v["material"]]
        if v["torsional_yield_share"] is not None:
            share = v["torsional_yield_share"]
        row = next((r for r in rows if r[0] * (1.0 - 1e-12) <= wire <= r[1] * (1.0 + 1e-12)), None)
        if row is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the constants of {v['material']} hold from {rows[0][0]:g} to {rows[-1][1]:g} mm, not for {wire:g} mm.",
                hint="Choose another wire, or material other with your own constants.",
            )
        a, m = row[3], row[2]
    strength = a / wire**m
    out = {
        "tensile_strength": strength,
        "torsional_yield_strength": share * strength,
        "constant": a,
        "exponent": m,
    }
    if shear is not None:
        out["safety"] = share * strength / shear
        if shear > share * strength:
            ctx.warn("spring_sets", "The shear stress is above the torsional yield strength: the spring takes a set.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of spring wire by the power formula",
        version="1.0.0",
        summary="Tensile strength A/d^m of common spring wires, their torsional yield strength and the safety of a coil spring against "
        "taking a set.",
        keywords=(
            "spring wire tensile strength formula",
            "music wire strength",
            "ASTM A228",
            "Sut = A/d^m",
            "torsional yield strength of spring wire",
            "hard drawn wire A227",
            "chrome silicon wire",
            "琴钢丝强度",
            "弹簧材料强度公式",
            "弹簧丝剪切屈服强度",
            "油淬火钢丝",
        ),
        inputs=(
            positive("wire_diameter", "Diameter of the wire.", "mm", "d"),
            Param("material", "Kind of wire; other for your own constants.", kind="choice", choices=(*WIRES, "other")),
            optional("shear_stress", "Shear stress in the spring, with the correction for curvature.", "MPa", "τ"),
            optional(
                "torsional_yield_share",
                "Torsional yield strength over tensile strength. Left out: the value of the material.",
                None,
                "k_s",
            ),
            optional("strength_constant", "Constant A of another wire: its strength at 1 mm.", "MPa", "A_0"),
            Param(
                "strength_exponent",
                "Exponent m of another wire.",
                symbol="m_0",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("tensile_strength", "Tensile strength of the wire.", "MPa", "S_ut"),
            Output("torsional_yield_strength", "Torsional yield strength.", "MPa", "S_sy"),
            Output("safety", "Safety against taking a set.", "1", "n_s"),
            Output("constant", "Constant that was used.", "MPa", "A", intermediate=True),
            Output("exponent", "Exponent that was used.", "1", "m", intermediate=True),
        ),
        formulas=(
            "S_ut = A/d^m, d in mm, A in MPa·mm^m",
            "S_sy = k_s·S_ut",
            "n_s = S_sy/τ",
            "k_s: 0.45 music and hard drawn, 0.50 tempered and alloyed, 0.35 stainless and bronze",
        ),
        assumptions=(
            "Typical lowest strength of wire as delivered, at room temperature, before the spring is preset.",
        ),
        limitations=(
            "The constants are rough values for a first design. The certificate of the wire goes first.",
            "For stainless wire 0.35 is the lower end of the range that the source gives for all springs.",
            "Presetting raises the usable stress, heat and corrosion lower it. Fatigue is not covered.",
            "For wire of the grades SL to DH use M-5001.",
        ),
        sources=(ROYMECH,),
        related=("mechanical/M-5001", "mechanical/M-5101"),
        formula=_formula,
    )
)
