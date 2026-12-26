"""mechanical/N-3212 — fresh air of an underground metro station."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50157_VENT

CALC_ID = "mechanical/N-3212"


def _formula(v, ctx):
    people = v["occupants"]
    present = v["present_occupants"]
    if present is None:
        present = people
    staff = v["room"] == "staff"
    per_person = 30.0 if (staff or v["mode"] == "open") else 12.6
    design = per_person * people
    out = {"design_flow": design, "per_person_flow": per_person}
    governing = design
    supply = v["supply_flow"]
    if supply is not None:
        share = 0.1 * supply
        out["minimum_share"] = share
        if share > design:
            governing = share
            ctx.warn(
                "tenth_of_the_supply_governs",
                "A tenth of the air the system supplies is more than the fresh air the people need, so clause "
                "13.2.6 is what sets the fresh air.",
            )
    out["governing_flow"] = governing
    rate = v["carbon_dioxide_rate"]
    if rate is not None:
        limit = 0.0010 if staff else 0.0015
        concentration = v["outdoor_concentration"] + present * rate / (1000.0 * governing) if governing > 0.0 else None
        out["carbon_dioxide_limit"] = limit
        if concentration is not None:
            out["carbon_dioxide"] = concentration
            out["margin"] = limit - concentration
            if concentration > limit:
                ctx.warn(
                    "above_the_limit",
                    "The carbon dioxide settles above the limit of the clause, so the fresh air has to be raised.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Fresh air an underground metro station and its tunnels need, and the carbon dioxide it holds down to "
            "(GB 50157)"
        ),
        version="1.0.0",
        summary=(
            "Fresh air an underground metro station needs after clause 13.2 of GB 50157 of China: 12.6 m³/h for "
            "each passenger while the station runs in the closed mode and 30 m³/h while it runs in the open mode, "
            "30 m³/h for each member of staff in the rooms they work in, never less than a tenth of the air the "
            "system supplies, and the carbon dioxide the people in it give off divided by that air says whether "
            "the concentration stays under the limit of the clause."
        ),
        keywords=(
            "fresh air of a metro station",
            "underground station ventilation",
            "closed mode and open mode",
            "carbon dioxide in a station",
            "metro tunnel ventilation",
            "地铁车站新风量",
            "地下车站通风",
            "闭式运行与开式运行",
            "车站二氧化碳浓度",
            "区间隧道通风",
        ),
        inputs=(
            Param(
                "mode",
                "How the station runs. In the closed mode the platform is shut off from the outside air and the air conditioning runs; in the open mode the trains push outside air through it.",
                kind="choice",
                choices=["closed", "open"],
                default="closed",
                default_reason="the closed mode, which is what an air conditioned station runs in",
            ),
            Param(
                "room",
                "Where the air is wanted. The public part is the hall and the platform; the staff part is the rooms the staff work in, which the clause gives a tighter limit of carbon dioxide.",
                kind="choice",
                choices=["public", "staff"],
                default="public",
                default_reason="the hall and the platform",
            ),
            Param(
                "occupants",
                "People the part handles at the busiest time: passengers in the public part, staff in their rooms. The fresh air of the clause follows this number.",
                symbol="n",
                hard_min=1.0,
                hard_max=200000.0,
                whole=True,
            ),
            Param(
                "present_occupants",
                "People who are really in the part at one moment, which the carbon dioxide follows. A passenger stands on a platform for a few minutes, so this is far below the number the station handles in an hour. Leave it out to take the number above.",
                symbol="n_p",
                hard_min=0.0,
                hard_max=200000.0,
                whole=True,
                required=False,
            ),
            Param(
                "supply_flow",
                "Air the system supplies to that part. Leave it out not to check the tenth of clause 13.2.6.",
                unit="m**3/h",
                symbol="L_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e7,
                required=False,
            ),
            Param(
                "carbon_dioxide_rate",
                "Carbon dioxide one person gives off. Leave it out not to check the concentration.",
                unit="L/h",
                symbol="g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                default=19.0,
                default_reason="a person who walks about, which is what a passenger does",
                required=False,
            ),
            Param(
                "outdoor_concentration",
                "Carbon dioxide of the outside air, by volume.",
                unit="1",
                symbol="C_o",
                hard_min=0.0,
                hard_max=0.002,
                default=0.0004,
                default_reason="0.4 ‰, the usual outdoor value",
            ),
        ),
        outputs=(
            Output("design_flow", "Fresh air the part needs.", "m**3/h", "L_x"),
            Output("per_person_flow", "Fresh air each person gets.", "m**3/h", "L_p"),
            Output(
                "minimum_share", "Fresh air a tenth of the supply comes to, where the supply is given.", "m**3/h", "L_m"
            ),
            Output("governing_flow", "Larger of the two, which is what the system has to give.", "m**3/h", "L_g"),
            Output("carbon_dioxide", "Carbon dioxide the part settles at with that air, by volume.", "1", "C"),
            Output("carbon_dioxide_limit", "Limit of the clause for that part, by volume.", "1", "C_l"),
            Output("margin", "Limit less the concentration. Below zero the air is not enough.", "1", "ΔC"),
        ),
        formulas=(
            "closed mode, passengers: L_x = 12.6·n",
            "open mode, passengers, and staff rooms: L_x = 30·n",
            "L_m = 0.1·L_s, and the system gives the larger of L_x and L_m",
            "C = C_o + n·g/(1000·L_x)",
            "limit 1.5 ‰ in the public part, 1.0 ‰ in the staff rooms",
        ),
        assumptions=(
            ("The people are all in the part at once, which is the busiest quarter of an hour the clause designs for."),
            "The air of the part is well mixed, which is what one concentration for the whole of it means.",
            (
                "The fresh air is the only thing that carries the carbon dioxide away, with nothing taking it out of "
                "the air."
            ),
        ),
        limitations=(
            (
                "The clause also sets the temperature, the dust and the air speed of the platform, which this does "
                "not check: 30 °C on the platform and 33 °C in the tunnel in summer in the closed mode, dust under "
                "0.25 mg/m³ and the air on the platform under 5 m/s."
            ),
            (
                "The 12.6 m³/h of the closed mode is for a passenger in a station or a tunnel. A station that runs on "
                "outside air alone is designed by its air changes instead."
            ),
            (
                "The rate of carbon dioxide one person gives off is not in this standard. The default of 19 L/h is "
                "the value for light activity that mechanical/N-1201 uses, and the clause itself only sets the limit."
            ),
            (
                "The 12.6 m³/h of the clause is for each passenger the station handles in the design hour, while the "
                "carbon dioxide follows the people who stand in it at one moment. Handing the same number to both, "
                "which is what happens where the second number is left out, puts the concentration far too high: a "
                "platform really holds a small part of the passengers of an hour at a time."
            ),
            (
                "The standard is for metro lines in China. A station elsewhere follows its own code, such as the "
                "standard for subway environment of the United States, which was not read."
            ),
        ),
        sources=(GB_50157_VENT,),
        related=(
            "mechanical/N-1201",
            "mechanical/N-3201",
            "mechanical/N-3202",
            "mechanical/N-1203",
        ),
        formula=_formula,
    )
)
