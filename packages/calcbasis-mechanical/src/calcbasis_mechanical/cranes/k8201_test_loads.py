"""mechanical/K-8201 — test loads of cranes (ISO 4310)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import OLD_ISO, iso, optional_zero, positive

CALC_ID = "mechanical/K-8201"


def _formula(v, ctx):
    load, gear = v["rated_mass"], v["gear_mass"]
    if gear >= load:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hook block is as heavy as the rated load.",
            hint="gear_mass must be smaller than rated_mass.",
        )
    static, dynamic = v["static_factor"] * load, v["dynamic_factor"] * load
    out = {
        "static_load": static,
        "static_weights": static - gear,
        "dynamic_load": dynamic,
        "dynamic_weights": dynamic - gear,
    }
    jib = v["jib_mass"], v["jib_centre"], v["jib_radius"]
    if any(x is not None for x in jib):
        if None in jib:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the stability test needs three values of the jib.",
                hint="Enter jib_mass, jib_centre and jib_radius, or none of them.",
            )
        mass, centre, radius = jib
        head = (mass * centre + v["fly_mass"] * (radius + v["fly_centre"])) / (radius + v["fly_radius"])
        stable = 1.25 * load + 0.1 * head
        out |= {
            "head_mass": head,
            "stability_load": stable,
            "stability_weights": stable - gear,
            "stability_share": 100.0 * stable / load,
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Test loads of a crane (ISO 4310)",
        version="1.0.0",
        summary="Loads for the static, dynamic and stability test of a crane, and the weights to hang on the hook, with the jib weight brought to the jib head for mobile cranes, by ISO 4310.",
        keywords=(
            "crane load test 125 percent",
            "crane static test dynamic test load",
            "mobile crane stability test load 1.25P + 0.1F",
            "ISO 4310",
            "起重机 静载试验 动载试验",
            "1.25 倍 额定载荷 试验",
            "流动式起重机 稳定性试验载荷",
        ),
        inputs=(
            positive(
                "rated_mass",
                "Rated load. For mobile cranes it includes hook block and slings.",
                "t",
                "P",
            ),
            optional_zero(
                "gear_mass",
                "Hook block and slings that the rated load includes.",
                "t",
                "m_h",
                "rated load without hook block",
            ),
            positive(
                "static_factor",
                "Factor of the static test.",
                None,
                "k_1",
                default=1.25,
                default_reason="clause 3.3.1.3",
            ),
            positive(
                "dynamic_factor",
                "Factor of the dynamic test.",
                None,
                "k_2",
                default=1.1,
                default_reason="clause 3.3.2.3",
            ),
            positive("jib_mass", "Mass of the jib, for the stability test.", "t", "G", required=False),
            positive("jib_centre", "Jib foot to the centre of the jib, level.", "m", "m", required=False),
            positive("jib_radius", "Jib foot to the jib head, level.", "m", "j", required=False),
            optional_zero("fly_mass", "Mass of the fly jib.", "t", "G_f", "no fly jib"),
            optional_zero("fly_centre", "Jib head to the centre of the fly jib, level.", "m", "n", "no fly jib"),
            optional_zero(
                "fly_radius",
                "Jib head to the head of the fly jib, level. Zero if the load hangs on the main jib.",
                "m",
                "k",
                "load on the main jib",
            ),
        ),
        outputs=(
            Output("static_load", "Load of the static test.", "t", "T_1"),
            Output("static_weights", "Weights to hang on the hook for it.", "t", "A_1"),
            Output("dynamic_load", "Load of the dynamic test.", "t", "T_2"),
            Output("dynamic_weights", "Weights to hang on the hook for it.", "t", "A_2"),
            Output("head_mass", "Jib and fly jib brought to the head that lifts.", "t", "F"),
            Output("stability_load", "Load of the stability test.", "t", "T_3"),
            Output("stability_weights", "Weights to hang on the hook for it.", "t", "A_3"),
            Output("stability_share", "Load of the stability test over the rated load.", "percent", "κ"),
        ),
        formulas=(
            "T_1 = k_1·P, T_2 = k_2·P",
            "F = [m·G + G_f·(j + n)]/(j + k)",
            "T_3 = 1.25·P + 0.1·F",
            "A_1 = T_1 − m_h, A_2 = T_2 − m_h, A_3 = T_3 − m_h, κ = T_3/P",
        ),
        assumptions=(
            "Radii are level distances at the boom angle of the test.",
            "The static test lifts the load 100 to 200 mm and holds it for at least 10 minutes.",
        ),
        limitations=(
            OLD_ISO,
            "National rules and the purchase contract can ask for higher loads. They count first.",
            "Cranes that are not mobile often need no stability test.",
            "Do not run a test at a wind above 8.3 m/s. Only trained people may test a crane, with the area closed off.",
            "A very heavy jib with a light fly jib is not tested for stability with this load. ISO 4310 asks for a calculation instead.",
        ),
        sources=(
            iso(
                "4310",
                1981,
                "Cranes: Test code and procedures",
                "IS 14470:1997",
                "is.14470.1997",
                "clauses 3.3 and 4.4",
                "Test loads, and the jib weight brought to its head.",
            ),
        ),
        related=("mechanical/K-7003", "mechanical/K-7002", "mechanical/K-1504", "mechanical/K-8204"),
        formula=_formula,
    )
)
