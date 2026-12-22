"""mechanical/M-4706 — planetary gear sets with stepped planets and two suns or two ring gears."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._gear_train import WILLIS
from ._strength import need, optional

CALC_ID = "mechanical/M-4706"
LOSS = Source(
    title="Torques and losses of stepped planets in the frame of the carrier",
    license_status="own_derivation",
    note="Seen from the carrier the gears run like an ordinary train. Each mesh passes on η_z of the power that flows through it there. "
    "The balance of the planet and the balance of all outside torques give the torques of all members, and with their real speeds the efficiency.",
)


def _free_carrier(speeds: tuple[float, float, float], efficiency: float) -> tuple[float, float]:
    """Torques of gear 1 and gear 2 for a torque of 1 on the sun; the speeds are relative to the carrier, which has no torque."""

    def solve(eta: tuple[float, ...]) -> tuple[float, float]:
        sun, first, second = (w * e for w, e in zip(speeds, eta, strict=True))
        output = (first - sun) / (second - first)
        return -1.0 - output, output

    lossless = solve((1.0, 1.0, 1.0))
    first = lossless[0]
    result = lossless
    for _ in range(3):  # the held torque can turn round when the losses are large; the load on gear 2 cannot
        torques = (1.0, first, lossless[1])
        result = solve(
            tuple(efficiency if t * w > 0.0 else 1.0 / efficiency for t, w in zip(torques, speeds, strict=True))
        )
        if result[0] * first >= 0.0:
            break
        first = result[0]
    return result


def _held(speed_2: float, speed_1: float, torque_2: float, eta: float) -> float:
    """Torque of the held gear 1 from the balance of the planets, with speeds relative to the carrier."""
    into = torque_2 * speed_2 > 0.0
    factor = eta * eta if into else 1.0 / (eta * eta)
    return -torque_2 * speed_2 * factor / speed_1


def _formula(v, ctx):
    three = v["arrangement"] == "sun_two_rings"
    inside = v["arrangement"] != "two_suns"
    names = ["gear_1_teeth", "planet_1_teeth", "planet_2_teeth", "gear_2_teeth"]
    z1, p1, p2, z2 = (whole(CALC_ID, v[name], f"the input {name}", 3) for name in names)
    if inside and (z1 <= p1 or z2 <= p2):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a planet has more teeth than its ring gear.",
            hint="A ring gear needs more teeth than the planet in it.",
        )
    if z1 * p2 == p1 * z2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both gears turn alike, so with gear 1 held gear 2 stands still.",
            hint="Change one number of teeth; z_1·z_p2 and z_p1·z_2 have to differ.",
        )
    basic = p1 * z2 / (z1 * p2)
    out_per_carrier = 1.0 - 1.0 / basic
    eta = v["mesh_efficiency"] / 100.0
    speed = v["input_speed"]
    if three:
        need(CALC_ID, v, "sun_two_rings", "sun_teeth")
        sun = whole(CALC_ID, v["sun_teeth"], "the input sun_teeth", 3)
        ratio = (1.0 + z1 / sun) / out_per_carrier
        carrier, output = speed / (1.0 + z1 / sun), speed / ratio
        held, t_2 = _free_carrier((speed - carrier, -carrier, output - carrier), eta)
        gain = -t_2
    elif v["input_member"] == "carrier":
        ratio = 1.0 / out_per_carrier
        carrier, output = speed, speed / ratio
        t_2 = -1.0 if output > 0.0 else 1.0  # against the motion, because gear 2 gives off power
        t_1 = _held(output - carrier, -carrier, t_2, eta)
        t_c = -(t_1 + t_2)
        gain, held = -t_2 / t_c, t_1 / t_c
    else:
        ratio = out_per_carrier
        carrier = output = speed / ratio
        t_2 = 1.0
        t_1 = _held(speed - carrier, -carrier, t_2, eta)
        gain, held = t_1 + t_2, t_1
    efficiency = gain / ratio
    result = {
        "ratio": ratio,
        "output_speed": output,
        "carrier_speed": carrier,
        "planet_bearing_speed": carrier * z1 / p1,
        "basic_ratio": basic,
    }
    driven = efficiency > 0.0
    if driven:
        result["efficiency"] = 100.0 * efficiency
    else:
        ctx.warn(
            "cannot_drive",
            "The friction in the meshes is larger than the drive. The set locks and cannot be driven from this side.",
        )
    if v["input_torque"] is not None and driven:
        result["output_torque"] = gain * v["input_torque"]
        result["held_torque"] = held * v["input_torque"]
    modules = v["module_1"], v["module_2"]
    if modules[0] is not None:
        side = -1.0 if inside else 1.0
        result["centre_distance_1"] = modules[0] * (z1 + side * p1) / 2.0
        second = modules[1] if modules[1] is not None else modules[0]
        result["centre_distance_2"] = second * (z2 + side * p2) / 2.0
        places = [result["centre_distance_1"], result["centre_distance_2"]]
        if three:
            places.append(modules[0] * (v["sun_teeth"] + p1) / 2.0)
        if max(places) - min(places) > 1e-6 * max(places):
            ctx.warn(
                "needs_profile_shift",
                "The meshes have different centre distances. They only fit on one carrier with profile shift.",
            )
    if driven and efficiency < 0.5:
        ctx.warn(
            "low_efficiency", "Less than half of the power comes out. Such a set suits small drives that seldom run."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compound planetary gear: two suns or two ring gears",
        version="1.0.0",
        summary="Ratio, speeds, efficiency and torques of planetary sets with stepped planets that mesh with two suns or two ring gears, "
        "also with a sun as input (Wolfrom or 3K gear).",
        keywords=(
            "compound planetary gear",
            "stepped planet gear ratio",
            "Wolfrom gear",
            "3K planetary gear",
            "two ring gears",
            "two suns planetary",
            "high ratio planetary efficiency",
            "复合行星传动",
            "双联行星轮",
            "3K 行星传动",
            "双内啮合行星",
            "双外啮合行星",
        ),
        inputs=(
            Param(
                "arrangement",
                "Which gears mesh with the stepped planets. Gear 1 is always held. sun_two_rings: a sun drives planet step 1, the carrier "
                "runs free and ring gear 2 is the output.",
                kind="choice",
                choices=("sun_two_rings", "two_rings", "two_suns"),
            ),
            positive("gear_1_teeth", "Teeth of the held gear 1, a ring gear or a sun.", None, "z_1"),
            positive("planet_1_teeth", "Teeth of the planet step in gear 1.", None, "z_p1"),
            positive("planet_2_teeth", "Teeth of the planet step in gear 2.", None, "z_p2"),
            positive("gear_2_teeth", "Teeth of gear 2, of the same kind as gear 1.", None, "z_2"),
            optional("sun_teeth", "Teeth of the sun, for sun_two_rings.", None, "z_s"),
            Param(
                "input_member",
                "Input of a set with two gears; the output is the other one. Not used for sun_two_rings.",
                kind="choice",
                choices=("carrier", "gear_2"),
                default="carrier",
                default_reason="usual for a high reduction",
            ),
            positive("input_speed", "Speed of the input.", "rpm", "n_1"),
            optional("input_torque", "Torque of the input.", "N*m", "T_1"),
            Param(
                "mesh_efficiency",
                "Efficiency of one mesh, with the carrier at rest.",
                unit="percent",
                symbol="η_z",
                default=100.0,
                default_reason="without losses",
                hard_min=50.0,
                hard_max=100.0,
            ),
            optional(
                "module_1", "Transverse module of the mesh with gear 1, to compare the centre distances.", "mm", "m_1"
            ),
            optional("module_2", "Transverse module of the mesh with gear 2, if it differs.", "mm", "m_2"),
        ),
        outputs=(
            Output("ratio", "Input speed over output speed; negative if the direction turns round.", "1", "i"),
            Output("output_speed", "Speed of the output.", "rpm", "n_2"),
            Output("carrier_speed", "Speed of the carrier.", "rpm", "n_c"),
            Output("planet_bearing_speed", "Speed of the planets on their pins.", "rpm", "n_pc"),
            Output("efficiency", "Output power over input power.", "percent", "η"),
            Output(
                "output_torque",
                "Torque that the set gives off at the output, positive in the direction of the input.",
                "N*m",
                "T_2",
            ),
            Output("held_torque", "Torque that holds gear 1.", "N*m", "T_h"),
            Output("basic_ratio", "Speed of gear 1 over gear 2 with the carrier at rest.", "1", "i_0"),
            Output("centre_distance_1", "Centre distance of the mesh with gear 1.", "mm", "a_1"),
            Output("centre_distance_2", "Centre distance of the mesh with gear 2.", "mm", "a_2"),
        ),
        formulas=(
            "i_0 = z_p1·z_2/(z_1·z_p2), gear 1 held: n_2/n_c = 1 − 1/i_0",
            "input carrier: i = 1/(1 − 1/i_0); input gear 2: i = 1 − 1/i_0",
            "sun_two_rings: i = (1 + z_1/z_s)/(1 − 1/i_0), n_c = n_1/(1 + z_1/z_s)",
            "n_pc = n_c·z_1/z_p1",
            "planets: Σ T_j·(n_j − n_c)·η_j = 0, η_j = η_z for power into the planet, else 1/η_z",
            "all torques together: Σ T_j = 0; sun_two_rings: no torque on the carrier",
            "η = T_2/(T_1·i)",
            "a = m·(z − z_p)/2 for a ring gear, m·(z + z_p)/2 for a sun",
        ),
        assumptions=(
            "Both steps of a planet are one piece.",
            "Only the losses in the meshes are counted, all with the same efficiency.",
            "All planets share the load evenly.",
        ),
        limitations=(
            "Bearings, seals and churning oil take more power, above all at a high ratio.",
            "Whether several planets can be assembled depends on the position of the two steps to each other; check it with the maker.",
            "Ravigneaux sets with meshing planet pairs are not covered.",
        ),
        sources=(WILLIS, LOSS),
        related=("mechanical/M-4701", "mechanical/M-4702", "mechanical/M-4704"),
        formula=_formula,
    )
)
