"""mechanical/G-7638 — partial-length cover plate of a bridge girder, AASHTO LRFD 6.10.12 after the FHWA superstructure manual."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7638"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361


def _formula(v, ctx):
    width, plate, flange = v["plate_width"], v["plate_thickness"], v["flange_thickness"]
    thick = flange > 0.8 * 25.4
    bolted = v["end_connection"] == "bolted"
    if thick and v["redundant"] == "no" and not bolted:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: such a welded cover plate is not allowed on a flange above 20.3 mm (0.8 in) without redundancy.",
            hint="Use a thicker flange plate, or bolted ends.",
        )
    if bolted:
        threshold = 16.0
    elif thick or (width > v["flange_width"] and v["end_connection"] == "welded_sides"):
        threshold = 2.6
    else:
        threshold = 4.5
    threshold *= _KSI
    least = (v["girder_depth"] / 25.4 / 6.0 + 3.0) * 0.3048
    out = {
        "minimum_length": least,
        "length_ratio": least / v["plate_length"],
        "thickness_ratio": plate / (2.0 * flange),
        "threshold": threshold,
        "plate_force": v["plate_stress"] * width * plate / 1000.0,
    }
    if out["length_ratio"] > 1.0:
        ctx.warn("too_short", "The cover plate is shorter than d/6 + 3 ft.")
    if out["thickness_ratio"] > 1.0:
        ctx.warn("too_thick", "The cover plate is thicker than two times the flange.")
    if v["stress_range"] is not None:
        out["fatigue_ratio"] = 1.5 * v["stress_range"] / threshold
        if out["fatigue_ratio"] > 1.0:
            ctx.warn(
                "fatigue", "The end of the plate has no infinite fatigue life: extend the plate, or bolt its ends."
            )
    if v["connector_resistance"] is not None:
        out["terminal_distance"] = out["plate_force"] / (2.0 * v["connector_resistance"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Partial-length cover plate of a bridge girder: length, end force and fatigue (AASHTO LRFD)",
        version="1.0.0",
        summary="Least length and largest thickness of a cover plate on a bridge girder flange, the force to be developed beyond its theoretical end, and the fatigue check at its actual end.",
        keywords=(
            "bridge cover plate terminal distance AASHTO 6.10.12",
            "cover plate theoretical end cutoff bridge girder",
            "cover plate end fatigue category E",
            "end-bolted cover plate",
            "桥梁 盖板 截断点 延伸长度 AASHTO",
            "钢桥 翼缘 加强盖板 端部疲劳",
            "焊接盖板 理论断点 桥梁",
        ),
        inputs=(
            Param("girder_depth", "Total depth of the steel section.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param("plate_width", "Width of the cover plate.", unit="mm", symbol="b_cp", **_POS),
            Param("plate_thickness", "Thickness of the cover plate.", unit="mm", symbol="t_cp", **_POS),
            Param("plate_length", "Full length of the cover plate.", unit="m", symbol="L_cp", **_POS),
            Param(
                "plate_stress",
                "Factored stress in the middle of the plate thickness at the theoretical end.",
                unit="MPa",
                symbol="f_cp",
                **_POS,
            ),
            Param(
                "end_connection",
                "End of the plate: welds along the sides and across the end, only along the sides, or slip-critical bolts.",
                kind="choice",
                choices=("welded_all", "welded_sides", "bolted"),
            ),
            Param(
                "redundant",
                "Does the structure have other load paths?",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Several girders.",
            ),
            Param(
                "stress_range",
                "Stress range of the fatigue truck with impact at the actual end, without load factor.",
                unit="MPa",
                symbol="Δf",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "connector_resistance",
                "Factored resistance of the weld or of the bolts on one side, for each millimetre of length.",
                unit="kN/mm",
                symbol="r_w",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("minimum_length", "Least length of the plate.", "m", "L_min"),
            Output("length_ratio", "Least over actual length.", "1", "L_min/L_cp"),
            Output("thickness_ratio", "Thickness over its largest value.", "1", "t_cp/(2·t_f)"),
            Output("plate_force", "Force to be developed beyond the theoretical end.", "kN", "F_cp"),
            Output("terminal_distance", "Length beyond the theoretical end that the welds or bolts need.", "mm", "a_t"),
            Output("fatigue_ratio", "Fatigue I stress range over the threshold.", "1", "η_f"),
            Output("threshold", "Fatigue threshold at the end of the plate.", "MPa", "ΔF_TH", intermediate=True),
        ),
        formulas=(
            "L_min = d/6 + 3 ft (d in inches, L in feet)",
            "t_cp ≤ 2·t_f",
            "F_cp = f_cp·b_cp·t_cp",
            "a_t = F_cp/(2·r_w)",
            "1.5·Δf ≤ ΔF_TH",
            "Bolted ends: ΔF_TH = 110 MPa (category B)",
            "t_f > 20.3 mm: ΔF_TH = 17.9 MPa (category E′)",
            "Wider plate without end weld: also 17.9 MPa",
            "Other welded ends: ΔF_TH = 31.0 MPa (category E)",
        ),
        assumptions=(
            "The theoretical end is known: there the flange alone just carries the factored moment.",
            "The two sides share the force. A weld across the end is not counted.",
        ),
        limitations=(
            "The larger of the terminal distance and the distance that meets fatigue counts.",
            "Only one cover plate on each flange is allowed.",
            "Only infinite life is checked. For a finite life use the general fatigue check.",
            "The end of a tapered plate must be at least 76 mm (3 in) wide.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "6.4.10 (pages 6.300 to 6.302) and 6.5.5.2.2.1.1"),),
        related=(
            "mechanical/G-7195",
            "mechanical/G-5403",
        ),
        formula=_formula,
    )
)
