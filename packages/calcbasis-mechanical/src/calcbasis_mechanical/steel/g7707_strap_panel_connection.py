"""mechanical/G-7707 — connection of a diagonal strap to the column of a stud wall panel, after TI 809-07."""

from __future__ import annotations

from math import ceil, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._strap_panel import strap_manual, strap_stress

CALC_ID = "mechanical/G-7707"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    faces = float(v["strap_faces"])
    one = v["strap_width"] * v["strap_thickness"]
    fy, fu, _, fu_max = strap_stress(v["strap_grade"])
    t1, t2, fc = v["strap_thickness"], v["column_thickness"], v["column_ultimate"]
    yield_force, greatest = one * faces * fy / 1e3, one * faces * fu_max / 1e3
    out = {"greatest_force": greatest, "yield_force": yield_force}
    if v["connection"] == "welds":
        t, soft = min(t1, t2), min(fu, fc)
        along, across, slanted = v["weld_longitudinal"], v["weld_transverse"], v["weld_slanted"]
        if along + across + slanted <= 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a welded connection needs a weld length. No result is returned.",
                hint="Enter the weld length on one face along the strap, across it or at 45 degrees.",
            )
        ratio = along / t
        first = (1.0 - 0.01 * ratio) * 0.60 if ratio < 25.0 else 0.75 * 0.55
        strength = faces * t * soft * (first * along + 0.60 * across + 0.87 * 0.58 * slanted) / 1e3
        out["weld_strength"] = strength
        out["use"] = yield_force / strength
    else:
        d = v["screw_diameter"]
        if d is None or v["screw_head"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a screwed connection needs the screw diameter and the head diameter. No result is returned.",
                hint="Enter screw_diameter and screw_head from the catalogue of the maker.",
            )
        bearing = 2.7 * d * min(t1 * fu, t2 * fc) / 1e3
        tilting = min(4.2 * sqrt(t2**3 * d) * fc / 1e3, bearing)
        part = min(1.0, max(0.0, (t2 / t1 - 1.0) / 1.5))
        nominal = tilting + part * (bearing - tilting)
        pull = 1.5 * t1 * min(v["screw_head"], 12.7) * fu / 1e3
        least = min(nominal, pull, v["screw_strength"] or nominal)
        out["screw_shear"] = nominal
        out["pull_over"] = pull
        out["screw_design"] = 0.5 * least
        need = greatest / (faces * 0.5 * least)
        out["screws_needed"] = float(ceil(need - 1e-9))
        uses = []
        if v["screw_count"] is not None:
            uses.append(need / v["screw_count"])
        nets = (v["net_shear_area"], v["net_slanted_area"], v["net_tension_area"])
        if sum(nets) > 0.0:
            full = faces * fu * (0.6 * nets[0] + 0.8 * nets[1] + nets[2]) / 1e3
            out["rupture_strength"] = full
            out["needed_resistance_factor"] = yield_force / full
            uses.append(yield_force / full)
            if 0.75 < yield_force / full <= 1.0:
                ctx.warn(
                    "rupture_margin",
                    "The rupture check needs a resistance factor above the usual 0.75. The manual accepts up to 1.0, because the strap steel has a tested ratio of tensile to yield strength.",
                )
        if uses:
            out["use"] = max(uses)
    if out.get("use", 0.0) > 1.0:
        ctx.warn(
            "connection_too_weak",
            "The connection is weaker than the strap. Add screws or weld length, or lay out the screws anew.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Connection of a diagonal strap to a cold-formed steel wall column: screws or fillet welds, TI 809-07",
        version="1.0.0",
        summary="Number of screws for the greatest force that a flat strap can reach, rupture of the strap between the screws, or the strength of the fillet welds against the yield force of the strap.",
        keywords=(
            "strap to column connection screws",
            "diagonal strap screw count overstrength",
            "strap rupture between fasteners cold-formed",
            "fillet weld thin strap connection",
            "斜拉带 连接 自攻螺钉 数量",
            "扁钢带 立柱 连接 角焊缝",
            "冷弯 斜拉带 撕裂 净截面",
        ),
        inputs=(
            Param(
                "strap_grade",
                "Strap steel, ASTM A653: yield and tensile strength 228 and 310 MPa, or 345 and 448 MPa.",
                kind="choice",
                choices=("grade_33", "grade_50"),
            ),
            Param("strap_width", "Width of one strap.", unit="mm", symbol="b_s", **_POS),
            Param("strap_thickness", "Thickness of one strap without coating.", unit="mm", symbol="t_s", **_POS),
            Param(
                "strap_faces",
                "Panel faces with a diagonal strap.",
                kind="choice",
                choices=("1", "2"),
                default="2",
                default_reason="Straps on both faces give no eccentricity.",
            ),
            Param("connection", "Kind of connection.", kind="choice", choices=("screws", "welds")),
            Param("column_thickness", "Thickness of the column wall under the strap.", unit="mm", symbol="t_c", **_POS),
            Param("column_ultimate", "Tensile strength of the column.", unit="MPa", symbol="F_cu", **_POS),
            Param(
                "screw_diameter",
                "Nominal diameter of the screws. A number 10 screw has 4.83 mm.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
            Param(
                "screw_head",
                "Diameter of the screw head or washer. More than 12.7 mm does not count.",
                unit="mm",
                symbol="d_w",
                required=False,
                **_POS,
            ),
            Param(
                "screw_strength",
                "Nominal shear strength of one screw from tests, already divided by 1.25.",
                unit="kN",
                symbol="P_t",
                required=False,
                **_POS,
            ),
            Param(
                "screw_count",
                "Screws on one face at one end of the strap.",
                unit="1",
                symbol="n_1",
                whole=True,
                required=False,
                **_POS,
            ),
            Param(
                "net_shear_area",
                "Net area of the strap on one face along lines parallel to the force.",
                unit="mm^2",
                symbol="A_nv",
                default=0.0,
                default_reason="No such line.",
                hard_min=0.0,
            ),
            Param(
                "net_slanted_area",
                "The same for lines at about 45 degrees to the force.",
                unit="mm^2",
                symbol="A_ns",
                default=0.0,
                default_reason="No such line.",
                hard_min=0.0,
            ),
            Param(
                "net_tension_area",
                "The same for lines at right angles to the force.",
                unit="mm^2",
                symbol="A_nt",
                default=0.0,
                default_reason="No such line.",
                hard_min=0.0,
            ),
            Param(
                "weld_longitudinal",
                "Weld length on one face along the force.",
                unit="mm",
                symbol="L_1",
                default=0.0,
                default_reason="No such weld.",
                hard_min=0.0,
            ),
            Param(
                "weld_transverse",
                "Weld length on one face across the force.",
                unit="mm",
                symbol="L_2",
                default=0.0,
                default_reason="No such weld.",
                hard_min=0.0,
            ),
            Param(
                "weld_slanted",
                "Weld length on one face at about 45 degrees to the force.",
                unit="mm",
                symbol="L_3",
                default=0.0,
                default_reason="No such weld.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("use", "Highest use of the connection. At most 1.", "1", "η"),
            Output("greatest_force", "Greatest expected force of all straps in one direction.", "kN", "P_um"),
            Output("yield_force", "Yield force of these straps.", "kN", "P_y"),
            Output("screws_needed", "Screws needed on each face.", "1", "n_r"),
            Output("screw_design", "Design strength of one screw.", "kN", "P_s"),
            Output("screw_shear", "Nominal strength in tilting and bearing.", "kN", "P_ns", intermediate=True),
            Output("pull_over", "Nominal pull-over strength.", "kN", "P_o", intermediate=True),
            Output("rupture_strength", "Rupture strength of the straps without a resistance factor.", "kN", "R_n"),
            Output("needed_resistance_factor", "Resistance factor that the rupture check needs.", "1", "φ_a"),
            Output("weld_strength", "Design strength of the welds.", "kN", "P_w"),
        ),
        formulas=(
            "P_um = n_s·b_s·t_s·F_um; P_y = n_s·b_s·t_s·F_sy",
            "P_b = 2.7·d·min(t_s·F_su; t_c·F_cu); P_a = min(4.2·√(t_c³·d)·F_cu; P_b)",
            "P_ns = P_a + (P_b − P_a)·(t_c/t_s − 1)/1.5, with t_c/t_s from 1 to 2.5",
            "P_o = 1.5·t_s·d_w·F_su; P_s = 0.5·min(P_ns; P_o; P_t); n_r ≥ P_um/(n_s·P_s)",
            "R_n = n_s·F_su·(0.6·A_nv + 0.8·A_ns + A_nt); φ_a = P_y/R_n",
            "P_w = n_s·t·F_u·(β·L_1 + 0.6·L_2 + 0.505·L_3); t, F_u = lower values of both parts",
            "L_1/t < 25: β = 0.6·(1 − 0.01·L_1/t); otherwise β = 0.413",
            "screws: η = max(P_um/(n_s·P_s·n_1); φ_a); welds: η = P_y/P_w",
        ),
        assumptions=(
            "The screw head lies on the strap.",
            "All screws of a face share the force equally.",
            "The welds are as thick as the thinner part, and the plate governs, not the weld throat.",
        ),
        limitations=(
            "The weld rule holds for parts up to 3.8 mm thick. Thicker parts also need a check of the weld throat.",
            "Screws need a spacing and an end distance of three diameters. At a side edge 1.5 diameters are enough.",
            "The pull-out strength of screws must not carry seismic forces.",
            "The table of the example gives 25 screws where the rule gives 25.5 with a rounded screw value. Here the number goes up to the next whole one.",
            "The expected strap stress is an upper limit from the manual: 2 and 1.5 times the yield strength, 1.5 and 1.25 times the tensile strength, for the two grades.",
            "The document dates from 1998 and is marked as cancelled. It suits the check of an existing building or a comparison. For a new building use the current code, for example AISI S400 in G-7135.",
        ),
        sources=(
            strap_manual(
                "Chapter 3, paragraph 9, equations 3-15 to 3-21, pages 3-9 to 3-12; Appendix C, paragraphs C15 and C16; Tables D-12 and D-13, pages D-12 to D-14"
            ),
        ),
        related=(
            "mechanical/G-7705",
            "mechanical/G-7706",
            "mechanical/G-7708",
        ),
        formula=_formula,
    )
)
