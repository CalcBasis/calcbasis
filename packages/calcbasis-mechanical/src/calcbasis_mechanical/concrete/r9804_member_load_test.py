"""mechanical/R-9804 — Load test of a concrete member: loads and limits (GB/T 50152)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive, zero
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-9804"
gb50152 = _read(
    "GB/T 50152-2012, Standard for test method of concrete structures",
    _MOHURD,
    2012,
    _LIBRARY + "f280d0204e.html",
)
# Table 7.3.3: load factor of each sign, and that for concrete from C60 or steel without a yield point
SIGNS = {
    "deflection": (1.20, 1.35),
    "bar_crack_or_strain": (1.20, 1.35),
    "bar_breaks": (1.60, 1.60),
    "bending_crushing": (1.30, 1.50),
    "column_crushing": (1.60, 1.60),
    "shear_crack_width": (1.40, 1.40),
    "shear_compression": (1.40, 1.40),
    "diagonal_tension": (1.45, 1.45),
    "web_crushing": (1.45, 1.45),
    "joint_slip_crack": (1.45, 1.45),
    "torsion_crack_width": (1.25, 1.25),
    "punching": (1.45, 1.45),
    "local_crushing": (1.40, 1.40),
    "corner_spalling": (1.50, 1.50),
    "anchorage_slip": (1.50, 1.50),
    "lap_slip": (1.50, 1.50),
    "splice_breaks": (1.60, 1.60),
}
IMPORTANCE = {"one": 1.1, "two": 1.0, "three": 0.9}
# crack width allowed in the test for each design limit in mm (Table 9.3.3)
CRACKS = {"0.10": 0.07, "0.20": 0.15, "0.30": 0.20, "0.40": 0.25}


def _formula(v, ctx):
    grows, total, lasting = v["long_factor"], v["service_moment"], v["lasting_moment"]
    if lasting > total * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: lasting_moment is above service_moment.",
            hint="The quasi-permanent moment is a part of the characteristic one.",
        )
    stressed = v["member"] == "prestressed"
    share = total / (lasting * (grows - 1.0) + total) if stressed else 1.0 / grows
    allowed = share * v["deflection_limit"]
    if v["calculated_deflection"] is not None:
        allowed = min(allowed, 1.2 * v["calculated_deflection"])
    factor = SIGNS[v["sign"]][1 if v["brittle"] == "yes" else 0]
    needed = IMPORTANCE[v["safety_class"]] * factor * v["strength_factor"]
    own = v["own_load"]
    limit_load = needed * v["design_load"]
    service = v["service_load"] if stressed else v["lasting_load"]
    if service <= own or limit_load <= own:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the own weight is above the test load.",
            hint="All loads are totals with the own weight.",
        )
    result = {
        "deflection_allowed": allowed,
        "crack_allowed": CRACKS[v["design_crack"]],
        "service_test_load": service - own,
        "limit_test_load": limit_load - own,
        "needed_factor": needed,
        "load_factor": factor,
        "largest_test_load": 1.60 * IMPORTANCE[v["safety_class"]] * v["design_load"] - own,
    }
    if v["measured_middle"] is not None:
        real = v["measured_middle"] - (v["left_settlement"] + v["right_settlement"]) / 2.0 + v["own_deflection"]
        if real <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the supports moved more than the middle.",
                hint="Check the readings, all in mm and down.",
            )
        result.update({"real_deflection": real, "utilization": 100.0 * real / allowed})
        if real > allowed * (1.0 + 1e-9):
            ctx.warn("too_soft", "The deflection is above the value that the test allows.")
    if v["crack_width"] is not None and v["crack_width"] > CRACKS[v["design_crack"]] * (1.0 + 1e-9):
        ctx.warn("crack_too_wide", "The crack is wider than the test allows.")
    if stressed and need_together(
        CALC_ID,
        "Give all three stresses for the first crack, or none.",
        prestress=v["prestress"],
        tension_strength=v["tension_strength"],
        edge_stress=v["edge_stress"],
    ):
        least = 0.95 * (v["prestress"] + v["plastic_factor"] * v["tension_strength"]) / v["edge_stress"]
        result.update({"crack_factor": least, "crack_test_load": least * v["service_load"] - own})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Load test of a concrete member: loads and limits (GB/T 50152)",
        version="1.0.0",
        summary="Test loads and pass limits of a load test on a concrete beam or slab: deflection without the settlement of the supports, crack width, first crack of prestressed members, and the load at each sign of failure, to GB/T 50152, 7.3.3 and 9.3.",
        keywords=(
            "load test",
            "proof load",
            "in-situ load test",
            "deflection check",
            "crack width limit",
            "load factor",
            "荷载试验",
            "加载系数",
            "承载力检验系数",
            "挠度检验允许值",
            "抗裂检验",
            "结构性能检验",
            "GB/T 50152",
        ),
        inputs=(
            Param(
                "member",
                "reinforced: ordinary bars. prestressed: with tendons.",
                kind="choice",
                choices=("reinforced", "prestressed"),
            ),
            positive(
                "deflection_limit", "Deflection that the design code allows, with the lasting loads.", "mm", "a_f"
            ),
            Param(
                "long_factor",
                "Growth of the deflection under lasting loads (GB/T 50010, 7.2.5).",
                unit="1",
                symbol="θ",
                default=2.0,
                default_reason="prestressed, or no bars in the pressed zone",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("service_moment", "Moment under the characteristic combination.", "kN*m", "M_k"),
            positive("lasting_moment", "Moment under the quasi-permanent combination.", "kN*m", "M_q"),
            positive(
                "calculated_deflection",
                "Short-term deflection at the service test load, calculated with the real bars. Give it if the design asks for this check.",
                "mm",
                "a_c",
                False,
            ),
            positive("measured_middle", "Reading in the middle at the service test load.", "mm", "v_m", False),
            zero("left_settlement", "Reading at the left support.", "mm", "v_l", "rigid support"),
            zero("right_settlement", "Reading at the right support.", "mm", "v_r", "rigid support"),
            zero(
                "own_deflection",
                "Deflection from the own weight and the loading gear before the first reading, by calculation.",
                "mm",
                "a_g",
                "the readings start before any load acts",
            ),
            Param(
                "design_crack",
                "Crack width that the design code allows, in mm.",
                kind="choice",
                choices=("0.10", "0.20", "0.30", "0.40"),
                default="0.30",
                default_reason="dry rooms",
            ),
            positive("crack_width", "Widest crack at the service test load.", "mm", "w_s", False),
            positive("lasting_load", "Load under the quasi-permanent combination, with the own weight.", "kPa", "q_q"),
            positive("service_load", "Load under the characteristic combination, with the own weight.", "kPa", "q_k"),
            positive("design_load", "Design load for the strength, with the own weight.", "kPa", "q_d"),
            not_negative("own_load", "Own weight and loading gear.", "kPa", "q_g"),
            Param(
                "sign",
                "Sign of failure that is looked for.",
                kind="choice",
                choices=(
                    "deflection",
                    "bar_crack_or_strain",
                    "bar_breaks",
                    "bending_crushing",
                    "column_crushing",
                    "shear_crack_width",
                    "shear_compression",
                    "diagonal_tension",
                    "web_crushing",
                    "joint_slip_crack",
                    "torsion_crack_width",
                    "punching",
                    "local_crushing",
                    "corner_spalling",
                    "anchorage_slip",
                    "lap_slip",
                    "splice_breaks",
                ),
            ),
            Param(
                "brittle",
                "yes: concrete from C60, or main steel without a yield point.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary concrete and bars",
            ),
            Param(
                "safety_class",
                "Safety class of the structure.",
                kind="choice",
                choices=("one", "two", "three"),
                default="two",
                default_reason="ordinary buildings",
            ),
            Param(
                "strength_factor",
                "Strength with the real bars over the design moment. More than 1 only if the design asks for a check of the real bars.",
                unit="1",
                symbol="η_s",
                default=1.0,
                default_reason="check to the code",
                hard_min=0.5,
                hard_max=5.0,
            ),
            positive(
                "prestress",
                "prestressed: compression from the prestress at the edge that cracks.",
                "MPa",
                "σ_pc",
                False,
            ),
            positive(
                "tension_strength",
                "prestressed: characteristic tensile strength of the concrete.",
                "MPa",
                "f_tk",
                False,
            ),
            positive(
                "edge_stress", "prestressed: tension at that edge from the characteristic loads.", "MPa", "σ_sc", False
            ),
            Param(
                "plastic_factor",
                "prestressed: factor γ for plastic tension (GB/T 50010, 7.2.4).",
                unit="1",
                symbol="γ_p",
                default=1.55,
                default_reason="rectangular section up to 800 mm deep",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("deflection_allowed", "Largest deflection in the test.", "mm", "a_a"),
            Output(
                "real_deflection",
                "Deflection without the settlement of the supports. Only with measured_middle.",
                "mm",
                "a_s",
            ),
            Output("utilization", "Deflection over the allowed one.", "percent", "η"),
            Output("crack_allowed", "Widest crack allowed in the test.", "mm", "w_a"),
            Output("service_test_load", "Load to add for the check of deflection and cracks.", "kPa", "Q_s"),
            Output(
                "limit_test_load", "Load to add at which the sign of failure may appear at the earliest.", "kPa", "Q_u"
            ),
            Output("largest_test_load", "Largest load to add in a strength test.", "kPa", "Q_max"),
            Output("needed_factor", "Total test load over design load at that sign.", "1", "k_u"),
            Output("load_factor", "Load factor of the sign (Table 7.3.3).", "1", "γ_u"),
            Output(
                "crack_factor", "prestressed: least load at the first crack over the characteristic load.", "1", "γ_cr"
            ),
            Output("crack_test_load", "prestressed: load to add before the first crack may appear.", "kPa", "Q_cr"),
        ),
        formulas=(
            "a_a = a_f/θ for reinforced members",
            "a_a = a_f·M_k/[M_q·(θ − 1) + M_k] for prestressed members",
            "a_a ≤ 1.2·a_c if the design asks for it",
            "a_s = v_m − (v_l + v_r)/2 + a_g, η = a_s/a_a",
            "w_a = 0.07, 0.15, 0.20, 0.25 mm for a design limit of 0.10, 0.20, 0.30, 0.40 mm",
            "Q_s = q_q − q_g for reinforced members, q_k − q_g for prestressed ones",
            "k_u = γ_0·γ_u·η_s, γ_0 = 1.1, 1.0, 0.9 for the safety classes one, two, three",
            "Q_u = k_u·q_d − q_g, Q_max = 1.60·γ_0·q_d − q_g",
            "γ_cr = 0.95·(σ_pc + γ_p·f_tk)/σ_sc, Q_cr = γ_cr·q_k − q_g",
        ),
        assumptions=(
            "The test load is spread like the loads of the design. With point loads, choose them so that the moments agree.",
        ),
        limitations=(
            "Follows GB/T 50152-2012. No newer edition was found in December 2026; check before use.",
            "The code gives no formula for the deflection without the settlement. It follows from geometry for a member on two supports. Not for cantilevers: there the turning of the support counts too (6.3.4).",
            "A test load is dangerous. Load in steps, hold each step and keep safe props under the member, as chapters 5 and 9 of the standard say.",
            "A member passes only if every sign of failure stays away until its own load. Run the calculation for each sign that can appear.",
        ),
        sources=(
            gb50152("7.3.3", "Signs of failure and their load factors."),
            gb50152("9.1.7", "Largest load of a test."),
            gb50152("9.3.1 to 9.3.7", "Limits for deflection, cracks and strength."),
        ),
        related=(
            "mechanical/R-2403",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
