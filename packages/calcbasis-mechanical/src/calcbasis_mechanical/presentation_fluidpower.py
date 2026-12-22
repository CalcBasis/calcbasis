"""Catalog presentation of the fluid power calculations (IDs F-1xxx to F-9xxx).

Kept apart from presentation.py, which merges it in, so that the fluid power batches do not collide with
edits to the other domains.
"""

FLUID_POWER_GROUPS = {
    "fluid-power-basics": {
        "name": "Fluid power basics",
        "name_zh": "流体动力基础",
        "description": "Pressure, flow and power of hydraulic oil, and the basic relations that pumps, cylinders "
        "and valves share.",
    },
    "hydraulic-pumps-motors": {
        "name": "Hydraulic pumps and motors",
        "name_zh": "液压泵与液压马达",
        "description": "Flow, torque, power and efficiency of positive-displacement pumps and hydraulic motors "
        "from their displacement, speed and pressure.",
    },
    "hydraulic-cylinders": {
        "name": "Hydraulic cylinders",
        "name_zh": "液压缸",
        "description": "Areas, force, speed and return flow of single-rod hydraulic cylinders, and the "
        "regenerative connection for rapid advance.",
    },
    "pneumatics": {
        "name": "Pneumatics",
        "name_zh": "气动",
        "description": "Force, load ratio and air consumption of pneumatic cylinders.",
    },
}

FLUID_POWER_SYMBOLS = {
    "V_g": r"V_g",
    "η_t": r"\eta_t",
    "η_v": r"\eta_v",
    "η_hm": r"\eta_{hm}",
    "P_in": r"P_{in}",
    "P_out": r"P_{out}",
    "Q_th": r"Q_{th}",
    "T_th": r"T_{th}",
    "n_th": r"n_{th}",
    "Q_r1": r"Q_{r1}",
    "Q_r2": r"Q_{r2}",
    "Δp_L": r"\Delta p_L",
    "F_1,max": r"F_{1,max}",
    "F_2,max": r"F_{2,max}",
    "η_max": r"\eta_{max}",
    "p_atm": r"p_{atm}",
}

FLUID_POWER = {
    "mechanical/F-1003": {
        "group": "fluid-power-basics",
        "slug": "f-1003-hydraulic-power",
        "featured_case": "F-1003-V1",
        "guidance": (
            "Use this for the power carried by a flow of oil, or for the pressure or flow that a given power "
            "allows: give any two of the three. With the overall efficiency of the pump it also gives the shaft "
            "power. Use the pressure drop of a valve instead of the pump pressure to get the heat it releases. "
            "For a pump known by its displacement use mechanical/F-2003."
        ),
        "formulas_latex": [
            r"P = \Delta p\, Q \quad \left( P\,[\text{kW}] = \frac{\Delta p\,[\text{bar}]\; Q\,[\text{L/min}]}{600} \right)",
            r"P_{in} = \frac{P}{\eta_t}",
        ],
    },
    "mechanical/F-2001": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2001-hydraulic-pump-flow",
        "featured_case": "F-2001-V1",
        "guidance": (
            "Use this to get the flow a hydraulic pump delivers at a shaft speed. Give the displacement per "
            "revolution and the volumetric efficiency at the working pressure from the data sheet. The result "
            "feeds the cylinder speed, mechanical/F-3003, or the motor speed, mechanical/F-2201. For the power "
            "and torque of the drive use mechanical/F-2003."
        ),
        "formulas_latex": [
            r"Q_{th} = V_g\, n",
            r"Q = Q_{th}\, \eta_v",
            r"Q_L = Q_{th} - Q",
        ],
    },
    "mechanical/F-2002": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2002-hydraulic-pump-efficiency",
        "featured_case": "F-2002-V1",
        "guidance": (
            "Use this to evaluate a pump test or to judge whether a pump is worn: give the displacement, the "
            "speed, the pressure difference, the measured flow and the shaft torque, all at the same working "
            "point. A volumetric efficiency well below the data sheet points to internal leakage. A result above "
            "1 is refused, because the measured values then cannot belong together."
        ),
        "formulas_latex": [
            r"\eta_v = \frac{Q}{V_g\, n}",
            r"\eta_{hm} = \frac{V_g\, \Delta p}{2 \pi T}",
            r"\eta_t = \eta_v\, \eta_{hm} = \frac{\Delta p\, Q}{2 \pi n T}",
            r"P_L = 2 \pi n T - \Delta p\, Q",
        ],
    },
    "mechanical/F-2003": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2003-hydraulic-pump-torque-power",
        "featured_case": "F-2003-V1",
        "guidance": (
            "Use this to choose the electric motor, engine or coupling for a hydraulic pump: it gives the shaft "
            "torque and the input power at a pressure and speed. Take both efficiencies from the data sheet at "
            "that working point. Torque depends on the hydromechanical efficiency only; the volumetric "
            "efficiency lowers the flow."
        ),
        "formulas_latex": [
            r"T = \frac{V_g\, \Delta p}{2 \pi\, \eta_{hm}}",
            r"P_{in} = 2 \pi n T = \frac{\Delta p\, Q}{\eta_v\, \eta_{hm}}",
            r"Q = V_g\, n\, \eta_v",
        ],
    },
    "mechanical/F-2201": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2201-hydraulic-motor-speed",
        "featured_case": "F-2201-V1",
        "guidance": (
            "Use this for the shaft speed of a hydraulic motor fed with a known flow. Give the displacement per "
            "revolution and the volumetric efficiency of the motor. For the torque at that speed use "
            "mechanical/F-2202."
        ),
        "formulas_latex": [
            r"n = \frac{Q\, \eta_v}{V_g}",
            r"n_{th} = \frac{Q}{V_g}",
            r"Q_L = Q\, (1 - \eta_v)",
        ],
    },
    "mechanical/F-2202": {
        "group": "hydraulic-pumps-motors",
        "slug": "f-2202-hydraulic-motor-torque",
        "featured_case": "F-2202-V1",
        "guidance": (
            "Use this for the torque a hydraulic motor gives at a pressure difference across its ports; subtract "
            "the back pressure in the return line first. Give the speed as well to get the output power. The "
            "result is the running torque; a motor starts with less."
        ),
        "formulas_latex": [
            r"T_{th} = \frac{V_g\, \Delta p}{2 \pi}",
            r"T = T_{th}\, \eta_{hm}",
            r"P_{out} = 2 \pi n T",
        ],
    },
    "mechanical/F-3001": {
        "group": "hydraulic-cylinders",
        "slug": "f-3001-hydraulic-cylinder-area-ratio",
        "featured_case": "F-3001-V1",
        "guidance": (
            "Use this for the areas of a cylinder from its bore and rod diameter. The area ratio decides how "
            "much faster and weaker the cylinder is when it retracts. Give the stroke to get the oil volumes: "
            "the rod volume is what the oil level in the tank changes by over a stroke. For force use "
            "mechanical/F-3002, for speed mechanical/F-3003."
        ),
        "formulas_latex": [
            r"A_1 = \frac{\pi D^2}{4}",
            r"A_2 = \frac{\pi (D^2 - d^2)}{4}",
            r"A_r = \frac{\pi d^2}{4}",
            r"\varphi = \frac{A_1}{A_2}",
            r"V_1 = A_1 L, \quad V_2 = A_2 L, \quad V_r = A_r L",
        ],
    },
    "mechanical/F-3002": {
        "group": "hydraulic-cylinders",
        "slug": "f-3002-hydraulic-cylinder-force",
        "featured_case": "F-3002-V1",
        "guidance": (
            "Use this for the force of a hydraulic cylinder at a pressure, or for the pressure a load needs; "
            "give one of the two. Back pressure in the outlet side takes force away, and counts more when the "
            "cylinder pulls. The default efficiency of 1.0 gives the theoretical force; enter the efficiency of "
            "the cylinder for the force that reaches the load. Check a long rod in compression for buckling."
        ),
        "formulas_latex": [
            r"F_1 = (p\, A_1 - p_b\, A_2)\, \eta",
            r"F_2 = (p\, A_2 - p_b\, A_1)\, \eta",
            r"p_1 = \frac{F/\eta + p_b\, A_2}{A_1}",
            r"p_2 = \frac{F/\eta + p_b\, A_1}{A_2}",
        ],
    },
    "mechanical/F-3003": {
        "group": "hydraulic-cylinders",
        "slug": "f-3003-hydraulic-cylinder-speed",
        "featured_case": "F-3003-V1",
        "guidance": (
            "Use this to get the speed of a cylinder from the flow it receives, or the flow for a wanted speed; "
            "give one of the two. Give the stroke for the time out and back. The cylinder retracts faster than "
            "it extends on the same flow. The flow that comes back is in mechanical/F-3004."
        ),
        "formulas_latex": [
            r"v_1 = \frac{Q}{A_1}, \quad v_2 = \frac{Q}{A_2}",
            r"Q_1 = v\, A_1, \quad Q_2 = v\, A_2",
            r"t_1 = \frac{L}{v_1}, \quad t_2 = \frac{L}{v_2}",
        ],
    },
    "mechanical/F-3004": {
        "group": "hydraulic-cylinders",
        "slug": "f-3004-hydraulic-cylinder-return-flow",
        "featured_case": "F-3004-V1",
        "guidance": (
            "Use this before choosing the return filter, the return line and the directional valve of a cylinder "
            "with a single rod. When it retracts, the piston side pushes out more oil than the pump puts in, by "
            "the area ratio. Give the rated flow of the component to have it compared."
        ),
        "formulas_latex": [
            r"\varphi = \frac{D^2}{D^2 - d^2}",
            r"Q_{r1} = \frac{Q}{\varphi}",
            r"Q_{r2} = Q\, \varphi",
        ],
    },
    "mechanical/F-3005": {
        "group": "hydraulic-cylinders",
        "slug": "f-3005-regenerative-cylinder-circuit",
        "featured_case": "F-3005-V1",
        "guidance": (
            "Use this for rapid advance with a small pump: the rod side is connected to the piston side and only "
            "the rod area counts, for speed and for force. A rod area of half the piston area makes the cylinder "
            "go out as fast as it comes back. Size the regeneration valve for the loop flow, not for the pump "
            "flow, and give its pressure loss, which takes force away."
        ),
        "formulas_latex": [
            r"v_d = \frac{Q}{A_r}",
            r"F_d = (p\, A_r - \Delta p_L\, A_2)\, \eta",
            r"v_1 = \frac{Q}{A_1}, \quad F_1 = p\, A_1\, \eta, \quad v_2 = \frac{Q}{A_2}",
            r"Q_c = Q\, \frac{A_1}{A_r}, \quad Q_a = Q\, \frac{A_2}{A_r}",
            r"p_a = p + \Delta p_L",
            r"k = \frac{A_1}{A_r}",
        ],
    },
    "mechanical/F-9101": {
        "group": "pneumatics",
        "slug": "f-9101-pneumatic-cylinder-force",
        "featured_case": "F-9101-V1",
        "guidance": (
            "Use this to choose or check the bore of an air cylinder. Give the load and the kind of work: the "
            "load should stay well below the theoretical force, because the pressure in a moving air cylinder "
            "is lower than the supply. When the load is pulled, look at the pull side. For the air it uses go "
            "on to mechanical/F-9103."
        ),
        "formulas_latex": [
            r"F_1 = p\, \frac{\pi D^2}{4}",
            r"F_2 = p\, \frac{\pi (D^2 - d^2)}{4}",
            r"\eta_1 = \frac{F}{F_1}, \quad \eta_2 = \frac{F}{F_2}",
            r"F_{1,max} = \eta_{max} F_1, \quad F_{2,max} = \eta_{max} F_2",
        ],
    },
    "mechanical/F-9103": {
        "group": "pneumatics",
        "slug": "f-9103-pneumatic-cylinder-air-consumption",
        "featured_case": "F-9103-V1",
        "guidance": (
            "Use this for the compressed air a cylinder uses at a cycle rate, as free air, to add up the load on "
            "a compressor or the cost of a machine. Give the length and inside diameter of the tubes as well: "
            "they are filled and vented on every stroke. The result is an average; the valve and the tubes have "
            "to pass the higher flow during the stroke."
        ),
        "formulas_latex": [
            r"V_s = (A_1 + A_2)\, L \quad \text{(single-acting: } A_1 L\text{)}",
            r"r = \frac{p + p_{atm}}{p_{atm}}",
            r"V_c = V_s\, r",
            r"V_t = 2\, \frac{\pi d_t^2}{4}\, l\, \frac{p}{p_{atm}} \quad \text{(single-acting: one tube)}",
            r"V = V_c + V_t",
            r"Q = V\, N\, z",
        ],
    },
}
