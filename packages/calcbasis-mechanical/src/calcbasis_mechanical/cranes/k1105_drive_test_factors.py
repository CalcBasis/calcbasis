"""mechanical/K-1105 — factors for drives, test loads and buffers, ISO 8686-1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import GRAVITY, OLD_ISO, positive

CALC_ID = "mechanical/K-1105"


def _formula(v, ctx):
    before, after, factor = v["force_before"], v["force_after"], v["drive_factor"]
    change = after - before
    out = {"force_change": change, "peak_force": before + factor * change, "elastic_part": (factor - 1.0) * change}
    if v["moving_mass"] is not None:
        out["acceleration"] = change / v["moving_mass"]
    if v["rated_mass"] is not None:
        weight = v["rated_mass"] * GRAVITY
        trial = 0.5 * (1.0 + v["hoist_factor"])
        moving, still, normal = (
            trial * v["dynamic_ratio"] * weight,
            v["static_ratio"] * weight,
            v["hoist_factor"] * weight,
        )
        out |= {
            "test_factor": trial,
            "dynamic_test_force": moving,
            "static_test_force": still,
            "service_force": normal,
            "test_ratio": max(moving, still) / normal,
        }
        if max(moving, still) > normal:
            ctx.warn(
                "test_governs",
                "A test loads the crane more than lifting the rated load. Check the test as its own load case.",
            )
    if v["buffer_force"] is not None:
        shock = 1.25 + 0.7 * max(v["buffer_shape"] - 0.5, 0.0)
        out |= {"buffer_factor": shock, "buffer_design_force": shock * v["buffer_force"]}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Factors for drives, test loads and buffers (ISO 8686-1)",
        version="1.0.0",
        summary="Peak force when a crane drive starts or brakes, with the elastic answer of the structure, the factored forces of the dynamic and static load test, and the factor for a buffer impact.",
        keywords=(
            "dynamic factor for crane drive acceleration ISO 8686",
            "how much higher is the force when a crane drive starts suddenly",
            "phi 6 test load factor crane",
            "phi 7 buffer force factor elastic",
            "起重机 驱动 加速 动载系数 φ5",
            "起重机 突然 启动 结构 受力 放大 多少",
            "试验载荷 动载系数 φ6",
            "缓冲器 碰撞 弹性系数 φ7",
        ),
        inputs=(
            Param(
                "force_before",
                "Drive force before the change, with sign.",
                unit="kN",
                symbol="F_0",
                default=0.0,
                default_reason="drive at rest",
            ),
            Param("force_after", "Drive force after the change, with the same sign rule.", unit="kN", symbol="F_1"),
            Param(
                "drive_factor",
                "Factor for the elastic answer: near 1 for a smooth drive, 2 for a sudden change.",
                unit="1",
                symbol="φ_5",
                default=2.0,
                default_reason="largest value of clause 6.1.4",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive("moving_mass", "Mass that the drive moves.", "t", "m", required=False),
            positive("rated_mass", "Rated load, for the load tests.", "t", "m_Q", required=False),
            Param(
                "hoist_factor",
                "Factor for lifting the rated load off the ground.",
                unit="1",
                symbol="φ_2",
                default=1.3,
                default_reason="example, enter the value of your crane",
                hard_min=1.0,
                hard_max=2.2,
            ),
            Param(
                "dynamic_ratio",
                "Dynamic test load over rated load.",
                unit="1",
                symbol="k_d",
                default=1.1,
                default_reason="ISO 4310",
                hard_min=1.0,
            ),
            Param(
                "static_ratio",
                "Static test load over rated load.",
                unit="1",
                symbol="k_s",
                default=1.25,
                default_reason="ISO 4310",
                hard_min=1.0,
            ),
            positive(
                "buffer_force", "Buffer force from the energy balance of a stiff crane.", "kN", "F_B", required=False
            ),
            Param(
                "buffer_shape",
                "Energy of the buffer over force times stroke: 0.5 for a spring, near 1 for a hydraulic buffer.",
                unit="1",
                symbol="η",
                default=1.0,
                default_reason="hydraulic buffer with constant force",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("peak_force", "Drive force to design the structure for.", "kN", "F"),
            Output("force_change", "Change of the drive force.", "kN", "ΔF"),
            Output("elastic_part", "Part that comes from the elastic answer.", "kN", "F_e"),
            Output("acceleration", "Acceleration of the stiff crane.", "m/s**2", "a"),
            Output("test_factor", "Factor for the dynamic test load.", "1", "φ_6"),
            Output("dynamic_test_force", "Dynamic test load with its factor.", "kN", "F_d"),
            Output("static_test_force", "Static test load.", "kN", "F_s"),
            Output("service_force", "Rated load with the hoisting factor.", "kN", "F_2"),
            Output("test_ratio", "Larger test force over the force in service.", "1", "κ"),
            Output("buffer_factor", "Factor for the buffer force.", "1", "φ_7"),
            Output("buffer_design_force", "Buffer force to design the structure for.", "kN", "F_Bd"),
        ),
        formulas=(
            "ΔF = F_1 − F_0, F = F_0 + φ_5·ΔF, 1 ≤ φ_5 ≤ 2",
            "F_e = (φ_5 − 1)·ΔF, a = ΔF/m",
            "φ_6 = 0.5·(1 + φ_2), F_d = φ_6·k_d·m_Q·g, F_s = k_s·m_Q·g",
            "F_2 = φ_2·m_Q·g, κ = max(F_d, F_s)/F_2",
            "φ_7 = 1.25 for η ≤ 0.5, φ_7 = 1.25 + 0.7·(η − 0.5) for η > 0.5, F_Bd = φ_7·F_B",
        ),
        assumptions=("The crane is first treated as stiff, and the factors add its elastic answer.",),
        limitations=(
            OLD_ISO,
            "For the force outward from slewing, take φ_5 as 1.",
            "For an emergency stop the standard asks for a value between 1.5 and 2.",
            "Backlash in the gears can raise the peak above 2. The factor does not cover it.",
            "The newer edition uses other values. Do not mix the two.",
        ),
        sources=(
            Source(
                title="ISO 8686-1:1989, Cranes: Design principles for loads and load combinations, Part 1: General",
                publisher="International Organization for Standardization",
                license_status="method_cited",
                year=1989,
                section="clauses 6.1.4, 6.3.2 and 6.3.3",
                url="https://archive.org/details/gov.in.is.iso.8686.1.1989",
                note="Factors for drives, test loads and buffers. Read as machine text in the identical Indian Standard.",
            ),
        ),
        related=(
            "mechanical/K-1102",
            "mechanical/K-1306",
            "mechanical/K-8201",
            "mechanical/K-1201",
        ),
        formula=_formula,
    )
)
