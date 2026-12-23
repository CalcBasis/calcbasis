"""mechanical/A-6108 — pin connections in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, YOUNG, bad, choice, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-6108"


def _formula(v, ctx):
    size, middle, outer, gap = v["diameter"], v["middle_thickness"], v["outer_thickness"], v["gap"]
    force = v["force"]
    pin, tough, plate = v["pin_proof_strength"], v["pin_strength"], v["proof_strength"]
    if tough < pin * (1.0 - EPS):
        raise bad("The tensile strength of the pin is below its proof strength.", "Check the two strengths.")
    area, modulus = pi * size**2 / 4.0, pi * size**3 / 32.0
    weaker, wide = min(pin, plate), min(middle, 2.0 * outer)
    arm = (2.0 * outer + 4.0 * gap + middle) / 8.0
    shear = 0.6 * area * tough / v["gamma_mp"] / 1.0e3
    bearing = 1.5 * wide * size * weaker / v["gamma_m1"] / 1.0e3
    bending = 1.5 * modulus * pin / v["gamma_m1"] / 1.0e6
    moment = force * arm / 1.0e3
    joint = (moment / bending) ** 2 + (force / 2.0 / shear) ** 2
    uses = [force / 2.0 / shear, force / bearing, moment / bending, joint]
    out = {}
    if v["end_length"] is not None or v["side_width"] is not None:
        hole = need(v, "hole_diameter", "The size of the plates")
        base = force * 1.0e3 * v["gamma_m1"] / (2.0 * wide * plate)
        out["end_needed"], out["side_needed"] = base + 2.0 * hole / 3.0, base + hole / 3.0
        for name, least in (("end_length", out["end_needed"]), ("side_width", out["side_needed"])):
            if v[name] is not None:
                uses.append(least / v[name])
    if v["replaceable"] == "yes":
        service, hole = need(v, "service_force", "A replaceable pin"), need(v, "hole_diameter", "A replaceable pin")
        if hole < size:
            raise bad("The hole is smaller than the pin.", "Check hole_diameter.")
        safe = v["gamma_m6"]
        out["service_ratio"] = max(
            service * 1.0e3 * safe / (0.6 * wide * size * weaker),
            service * arm * 1.0e3 * safe / (0.8 * modulus * pin),
        )
        other = v["pin_modulus"]
        mixed = 2.0 * other * YOUNG / (other + YOUNG)
        stress = 0.591 * sqrt(mixed * service * 1.0e3 * (hole - size) / (size**2 * wide))
        out["contact_stress"] = stress
        uses += [out["service_ratio"], stress * safe / (2.5 * weaker)]
    use = max(uses)
    passes(ctx, use, "The pin connection")
    return {
        "utilization": use,
        "shear_resistance": shear,
        "bearing_resistance": bearing,
        "bending_resistance": bending,
        "pin_moment": moment,
        "interaction": joint,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pin connections in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Checks a pin with one middle and two outer aluminium plates by Eurocode 9: shear, bearing and "
            "bending of the pin, size of the plates, and the service checks for pins that must come out "
            "again."
        ),
        keywords=(
            "pin connection aluminium Eurocode 9",
            "clevis pin aluminum plate bearing bending",
            "EN 1999 8.5.14 pin replaceable contact stress",
            "铝合金 销轴 连接",
            "欧标 铝板 销轴 受弯 承压 可更换",
        ),
        inputs=(
            load("force", "Design force.", "kN", "F_Ed"),
            positive("diameter", "Pin diameter.", "mm", "d"),
            positive("middle_thickness", "Thickness of the middle plate.", "mm", "t_1"),
            positive("outer_thickness", "Thickness of each outer plate.", "mm", "t_2"),
            load("gap", "Gap between the plates on each side.", "mm", "e"),
            positive("pin_proof_strength", "Proof or yield strength of the pin.", "MPa", "f_op"),
            positive("pin_strength", "Tensile strength of the pin.", "MPa", "f_up"),
            positive("proof_strength", "0.2 % proof strength of the plates.", "MPa", "f_o"),
            positive("hole_diameter", "Diameter of the pin hole.", "mm", "d_0", required=False),
            positive(
                "end_length", "Metal from the edge of the hole to the end, along the force.", "mm", "a", required=False
            ),
            positive("side_width", "Metal beside the hole on each side.", "mm", "c", required=False),
            choice(
                "replaceable",
                "yes if the pin must come out again.",
                "no",
                "yes",
                default="no",
                default_reason="Pin stays in place.",
            ),
            load("service_force", "Force under service loads.", "kN", "F_ser", required=False),
            positive(
                "pin_modulus",
                "Elastic modulus of the pin.",
                "MPa",
                "E_p",
                default=210000.0,
                default_reason="Steel pin.",
            ),
            GAMMA_1,
            positive(
                "gamma_mp",
                "Partial factor for shear of the pin.",
                "1",
                "γ_Mp",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=2.0,
                default=1.25,
                default_reason="Recommended value; a national annex may set another.",
            ),
            positive(
                "gamma_m6",
                "Partial factor for the service checks.",
                "1",
                "γ_M6",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=2.0,
                default=1.0,
                default_reason="Recommended value; a national annex may set another.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the checks; at most 1.", "1", "U"),
            Output("shear_resistance", "Shear resistance of one shear plane.", "kN", "F_v,Rd"),
            Output("bearing_resistance", "Bearing resistance.", "kN", "F_b,Rd"),
            Output("bending_resistance", "Bending resistance of the pin.", "kN*m", "M_Rd"),
            Output("pin_moment", "Moment in the pin.", "kN*m", "M_Ed"),
            Output("interaction", "Bending with shear.", "1", "U_MV"),
            Output("end_needed", "Least metal behind the hole.", "mm", "a_min"),
            Output("side_needed", "Least metal beside the hole.", "mm", "c_min"),
            Output("service_ratio", "Service checks of bearing and bending.", "1", "U_ser"),
            Output("contact_stress", "Contact stress under service loads.", "MPa", "σ_h"),
        ),
        formulas=(
            "F_v,Rd = 0.6·A·f_up/γ_Mp, A = π·d²/4, two shear planes",
            "F_b,Rd = 1.5·t·d·f_min/γ_M1, t = min(t_1; 2·t_2), f_min = min(f_o; f_op)",
            "M_Rd = 1.5·W·f_op/γ_M1, W = π·d³/32",
            "M_Ed = F_Ed·(2·t_2 + 4·e + t_1)/8, U_MV = (M_Ed/M_Rd)² + (F_Ed/(2·F_v,Rd))² ≤ 1",
            "a_min = F_Ed·γ_M1/(2·t·f_o) + 2·d_0/3, c_min = F_Ed·γ_M1/(2·t·f_o) + d_0/3",
            "U_ser: F_ser·γ_M6 ≤ 0.6·t·d·f_min and M_ser·γ_M6 ≤ 0.8·W·f_op",
            "σ_h = 0.591·√(E_m·F_ser·(d_0 − d)/(d²·t)) ≤ 2.5·f_min/γ_M6",
            "E_m = 2·E_p·E/(E_p + E)",
        ),
        assumptions=(
            (
                "The middle plate takes the whole force, each outer plate half of it. The pin is supported over "
                "the width of the plates."
            ),
        ),
        limitations=(
            EN_NOTE,
            "Also check the net section of the plates at the hole.",
            "The pin must be held in place.",
        ),
        sources=(en1999("8.5.14, tables 8.7 and 8.8", "Pin connections."),),
        related=(
            "mechanical/A-6101",
            "mechanical/A-6106",
            "mechanical/A-2002",
        ),
        formula=_formula,
    )
)
