"""Catalog presentation of the concrete foundation calculations (IDs C-1xxx to C-9xxx).

Kept apart from presentation.py, which merges it in, so that the foundation batches do not collide
with edits to the other domains.
"""

FOUNDATION_GROUPS = {
    "foundation-soil": {
        "name": "Soil properties and field tests",
        "name_zh": "土的指标与原位测试",
        "description": (
            "Weights and voids of a soil, its name and state, stiffness from tests, and blow counts with the "
            "strength they stand for."
        ),
    },
    "foundation-bearing": {
        "name": "Soil pressure and bearing capacity",
        "name_zh": "基底压力与地基承载力",
        "description": (
            "Pressure below single and strip footings, bearing capacity of soil and rock, and a weak layer "
            "below the footing."
        ),
    },
    "foundation-stress": {
        "name": "Stress in the ground",
        "name_zh": "地基中的应力",
        "description": (
            "Stress from the weight of the soil and from loads on the ground, at a point and as a mean over the depth."
        ),
    },
    "foundation-stability": {
        "name": "Sliding, uplift and floating",
        "name_zh": "基础稳定：抗滑、抗倾覆、抗拔与抗浮",
        "description": (
            "Safety of footings against sliding, overturning, uplift and floating, and the distance from a slope."
        ),
    },
    "foundation-seismic": {
        "name": "Earthquakes and liquefaction",
        "name_zh": "地基抗震与液化",
        "description": ("Bearing capacity in an earthquake and the first check for liquefaction."),
    },
    "foundation-settlement": {
        "name": "Settlement and consolidation",
        "name_zh": "沉降与固结",
        "description": (
            "Settlement of footings by layers, with neighbours, on elastic ground, on sand and on clay, and "
            "its growth over time."
        ),
    },
    "foundation-concrete": {
        "name": "Concrete and reinforcement",
        "name_zh": "混凝土与钢筋",
        "description": (
            "Strength of concrete and bars, bending, shear, local pressure, anchorage and laps, as the "
            "footings need them."
        ),
    },
    "foundation-footings": {
        "name": "Spread footings",
        "name_zh": "扩展基础",
        "description": (
            "Plain and reinforced footings below walls and columns: height, punching, shear, moments, bars "
            "and detailing."
        ),
    },
    "foundation-rafts": {
        "name": "Rafts and elastic ground",
        "name_zh": "筏形基础与弹性地基",
        "description": (
            "Stiffness of the ground below rafts and long beams, beams on springs, and the layout and "
            "stiffness of rafts."
        ),
    },
    "foundation-basements": {
        "name": "Basement walls, uplift slabs and tanks",
        "name_zh": "地下室外墙、抗浮板与水池",
        "description": (
            "Earth and water pressure on basement walls with their moments, steel and cracks, slabs that hold "
            "back ground water, and empty tanks that may float."
        ),
    },
    "foundation-piles": {
        "name": "Pile foundations",
        "name_zh": "桩基础",
        "description": (
            "Loads on the heads of piles, number and spacing of piles, size of the cap, the axial "
            "capacity of bored, driven, belled, open and rock-socketed piles, pile groups, negative "
            "friction and uplift."
        ),
    },
    "foundation-lateral-piles": {
        "name": "Laterally loaded piles",
        "name_zh": "水平受荷桩",
        "description": (
            "Piles that are pushed sideways: resistance and movement of a single pile, short piles in clay "
            "and sand, depth of fixity, and the stiffness of the head."
        ),
    },
    "foundation-pile-bodies": {
        "name": "Strength of piles",
        "name_zh": "桩身结构",
        "description": (
            "The pile as a concrete member: compression, bending, shear and tension, pipe piles and their "
            "heads, lifting, and the least steel of bored piles."
        ),
    },
    "foundation-pile-caps": {
        "name": "Pile caps and anchors",
        "name_zh": "承台与锚杆",
        "description": (
            "Pile caps below columns: bending, punching, shear, trusses of struts and ties, and details. Also "
            "anchors in rock and in soil that hold a foundation down."
        ),
    },
    "foundation-machines": {
        "name": "Machine foundations",
        "name_zh": "动力机器基础",
        "description": (
            "Blocks below machines that shake: springs and damping of soil and piles, vibration in all "
            "directions, resonance, soil pressure and first sizes."
        ),
    },
    "foundation-ground-treatment": {
        "name": "Treated ground",
        "name_zh": "地基处理与复合地基",
        "description": (
            "Soft ground made stronger: compacted cushions, stone, soil cement and lean concrete columns, "
            "with capacity and settlement."
        ),
    },
    "foundation-mass-concrete": {
        "name": "Mass concrete and site work",
        "name_zh": "大体积混凝土与施工",
        "description": (
            "Heat, shrinkage and cracks in thick concrete, insulation, pumps and trucks, and quantities of "
            "concrete and soil."
        ),
    },
    "foundation-anchor-bolts": {
        "name": "Anchors and grout in concrete",
        "name_zh": "锚栓、植筋与灌浆",
        "description": (
            "Cast-in anchor bolts, anchors and bars that are fixed in holes in hard concrete, and the grout "
            "below base plates."
        ),
    },
    "foundation-equipment": {
        "name": "Foundations of equipment and tower cranes",
        "name_zh": "设备与塔机基础",
        "description": (
            "Loads and footings of pipe racks and heat exchangers, equipment legs on a ground slab, and tower "
            "crane bases."
        ),
    },
    "foundation-retaining-walls": {
        "name": "Retaining walls",
        "name_zh": "挡土墙",
        "description": ("Sliding, overturning and soil pressure of walls that hold back soil."),
    },
}

FOUNDATIONS = {
    "mechanical/C-3307": {
        "group": "foundation-settlement",
        "slug": "c-3307-settlement-with-frame",
        "guidance": (
            "Use this when separate footings settle by different amounts and you want to know how much the "
            "frame evens this out, and what that costs in moments and column loads. For the settlement of "
            "one footing use mechanical/C-3001 first. It is part of the hosted service."
        ),
    },
    "mechanical/C-4305": {
        "group": "foundation-footings",
        "slug": "c-4305-pad-footing-ec2",
        "guidance": (
            "Use this to design a pad footing to Eurocode 2 in one go. Leave out the size or the height and "
            "the calculation finds them. For IS 456 use mechanical/C-4308, for GB 50007 mechanical/C-4107. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/C-4308": {
        "group": "foundation-footings",
        "slug": "c-4308-pad-footing-is456",
        "guidance": (
            "Use this to design a pad footing to IS 456 in one go, with the bearing capacity to IS 6403. "
            "Leave out the size or the height and the calculation finds them. For Eurocode 2 use "
            "mechanical/C-4305, for GB 50007 mechanical/C-4107. It is part of the hosted service."
        ),
    },
    "mechanical/C-4605": {
        "group": "foundation-footings",
        "slug": "c-4605-double-cone-shell",
        "guidance": (
            "Use this for the shell foundation of a chimney made of an upper cone and an upturned lower "
            "cone. For a flat round or ring slab use mechanical/C-4601 or mechanical/C-4602. The code has a "
            "newer edition, so check the result against it. It is part of the hosted service."
        ),
    },
    "mechanical/C-4607": {
        "group": "foundation-footings",
        "slug": "c-4607-ring-foundation-slab",
        "guidance": (
            "Use this for the ring slab below a chimney, silo, water tower or round wall with an overturning "
            "moment. For the short rule of GB 50051 use mechanical/C-4602, for a full round slab "
            "mechanical/C-4608. It is part of the hosted service."
        ),
    },
    "mechanical/C-5112": {
        "group": "foundation-rafts",
        "slug": "c-5112-raft-plate-springs",
        "guidance": (
            "Use this for a raft with columns at any place, pads of other height or soft spots in the "
            "ground. For a raft that is stiff enough for a straight line of pressure use mechanical/C-5101, "
            "for one strip mechanical/C-5005. It is part of the hosted service."
        ),
    },
    "mechanical/C-5203": {
        "group": "foundation-rafts",
        "slug": "c-5203-box-foundation-bending",
        "guidance": (
            "Use this for a box foundation below a frame on uneven ground or with uneven loads, where JGJ 6 "
            "asks for overall bending as well as local bending. Check the size of the box with "
            "mechanical/C-5201 first. It is part of the hosted service."
        ),
    },
    "mechanical/C-5405": {
        "group": "foundation-basements",
        "slug": "c-5405-footing-with-slab",
        "guidance": (
            "Use this for a basement floor slab that is cast together with the pad footings, to see how much "
            "of the column load it takes and which bars it needs. If a soft layer keeps the column load away "
            "from the slab, the water alone is left, which mechanical/C-5404 covers with the shares of the "
            "code. It is part of the hosted service."
        ),
    },
    "mechanical/C-6113": {
        "group": "foundation-piles",
        "slug": "c-6113-bearing-layer-length",
        "guidance": (
            "Use this at the start of a pile design, when several boreholes are known and the bearing layer, "
            "the length and the number of piles are still open. Check the chosen pile with mechanical/C-6101 "
            "afterwards. It is part of the hosted service."
        ),
    },
    "mechanical/C-6212": {
        "group": "foundation-piles",
        "slug": "c-6212-wave-equation",
        "guidance": (
            "Use this to see whether a hammer can drive a pile to the resistance that is needed, and with "
            "which stresses. Take the allowed stresses from mechanical/C-6210. For a quick look at the blow "
            "count use mechanical/C-6211. It is part of the hosted service."
        ),
    },
    "mechanical/C-6605": {
        "group": "foundation-lateral-piles",
        "slug": "c-6605-pile-group-cap",
        "guidance": (
            "Use this to spread a lateral load, a moment and a vertical load over a group of piles below a "
            "stiff cap, with the help of the soil beside and below the cap. For the pile alone use "
            "mechanical/C-6604, for the strength of a single pile mechanical/C-6601. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/C-6609": {
        "group": "foundation-lateral-piles",
        "slug": "c-6609-p-y-analysis",
        "guidance": (
            "Use this when soft soil or a large load makes the soil yield, so that a pile on linear springs "
            "(mechanical/C-6604) moves too little. Give the layers with their p-y model; mechanical/C-6608 "
            "shows a single curve. It is part of the hosted service."
        ),
    },
    "mechanical/C-6703": {
        "group": "foundation-settlement",
        "slug": "c-6703-single-pile-settlement",
        "guidance": (
            "Use this for a pile below a single column, a row of piles, or piles farther apart than six "
            "diameters. For piles that stand close together use the equivalent block of mechanical/C-6701. "
            "It is part of the hosted service."
        ),
    },
    "mechanical/C-7106": {
        "group": "foundation-pile-caps",
        "slug": "c-7106-space-truss-cap",
        "guidance": (
            "Use this for a cap on more than four piles, on piles out of place, or with moments, to Eurocode "
            "2. For two, three or four piles in a regular cap mechanical/C-7102 is enough. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/C-7207": {
        "group": "foundation-pile-caps",
        "slug": "c-7207-raft-with-anchors",
        "guidance": (
            "Use this when anchors hold a base slab down against ground water and you need the force of each "
            "anchor and the moments of the slab. For the number of anchors at even forces use "
            "mechanical/C-7205 first. It is part of the hosted service."
        ),
    },
    "mechanical/C-8114": {
        "group": "foundation-machines",
        "slug": "c-8114-six-degree-block",
        "guidance": (
            "Use this when the centre of gravity, the springs or the force do not lie above each other, so "
            "that the usual formulas for each direction no longer hold. For a symmetric block "
            "mechanical/C-8101 to C-8104 need less input. It is part of the hosted service."
        ),
    },
    "mechanical/C-8205": {
        "group": "foundation-machines",
        "slug": "c-8205-space-frame-modes",
        "guidance": (
            "Use this for the frame foundation of a turbine or compressor when the check by simple models is "
            "not enough. Give nodes, members and masses; the calculation finds the modes and the largest "
            "vibration around the working speed. It is part of the hosted service."
        ),
    },
    "mechanical/C-8605": {
        "group": "foundation-equipment",
        "slug": "c-8605-sphere-ring-foundation",
        "guidance": (
            "Use this for the ring below the legs of a spherical gas or liquid tank. Get the seismic force "
            "from mechanical/L-8203 or the wind force from mechanical/L-4406 first. For a ring slab without "
            "a beam use mechanical/C-4607. It is part of the hosted service."
        ),
    },
    "mechanical/C-9006": {
        "group": "foundation-footings",
        "slug": "c-9006-wind-turbine-slab",
        "guidance": (
            "Use this for the round gravity foundation of a wind turbine: lift-off, stiffness against "
            "tilting and fatigue in one step. For the stiffness alone use mechanical/C-9007, for the design "
            "of the slab in one load case mechanical/C-4609. It is part of the hosted service."
        ),
    },
    "mechanical/C-9403": {
        "group": "foundation-retaining-walls",
        "slug": "c-9403-counterfort-wall-design",
        "guidance": (
            "Use this for a retaining wall above about 6 m, where a plain cantilever wall gets too thick. "
            "For lower walls use mechanical/C-9402. It is part of the hosted service."
        ),
    },
    "mechanical/C-9409": {
        "group": "foundation-basements",
        "slug": "c-9409-pit-walls-base",
        "guidance": (
            "Use this for a rectangular pit, sump or open caisson in the ground, with water. It gives the "
            "bars of walls and base slab, the safety against floating and, for a caisson, against stopping "
            "while it sinks. For a long basement wall use mechanical/C-5402. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/C-2002": {
        "group": "foundation-bearing",
        "slug": "c-2002-biaxial-base-pressure",
        "guidance": (
            "Use this when a rectangular footing has moments in both directions, or when a corner may lift "
            "off. It finds the real contact area, where the usual formula with two section moduli would give "
            "tension. For a moment in one direction mechanical/C-2001 is enough. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/C-2006": {
        "group": "foundation-bearing",
        "slug": "c-2006-polygon-base-pressure",
        "guidance": (
            "Use this for a rigid base with an outline that is not a rectangle, a circle or an octagon, or "
            "for a base with an opening. For a rectangle use mechanical/C-2002, which needs less input. "
            "Enter the corners in order; the results tell which corner is pressed most. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/C-2107": {
        "group": "foundation-bearing",
        "slug": "c-2107-footing-size-from-capacity",
        "guidance": (
            "Use this to find the size of an isolated footing from the column loads and the bearing "
            "capacity. It solves for the size with the weight of the footing and the width correction "
            "included. Then check settlement and weak layers, and design height and steel with "
            "mechanical/C-4107. It is part of the hosted service."
        ),
    },
    "mechanical/C-2404": {
        "group": "foundation-stability",
        "slug": "c-2404-slip-circle-stability",
        "guidance": (
            "Use this to check that a footing near a slope, a building on soft ground or a slope by itself "
            "does not slide along a circle. It searches for the worst circle by itself. For the distance "
            "from the edge of a stable slope alone use mechanical/C-2405, for a long thin slope of sand "
            "mechanical/C-2406. It is part of the hosted service."
        ),
    },
    "mechanical/C-3202": {
        "group": "foundation-settlement",
        "slug": "c-3202-layered-consolidation",
        "guidance": (
            "Use this when the clay has layers with different stiffness or permeability, when the added "
            "stress falls with depth, or when the load grows over months. For one even layer "
            "mechanical/C-3201 is enough, for vertical drains use mechanical/C-3204. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/C-4107": {
        "group": "foundation-footings",
        "slug": "c-4107-isolated-footing-design",
        "guidance": (
            "Use this for the whole design of a footing below one column in one step. It finds the base and "
            "the height if you leave them out, and gives soil pressure, punching or shear, moments, bars and "
            "settlement. The single steps are free: mechanical/C-4101 to C-4104. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/C-4406": {
        "group": "foundation-footings",
        "slug": "c-4406-strip-beam-elastic-soil",
        "guidance": (
            "Use this for a strip footing beam below several columns when the simple straight-line pressure "
            "of mechanical/C-4404 does not hold: soft or uneven spacing, unequal loads or a slender beam. It "
            "gives moments and shears along the beam, lift-off, and the steel at the bottom, the top and in "
            "the stirrups. It is part of the hosted service."
        ),
    },
    "mechanical/C-4609": {
        "group": "foundation-footings",
        "slug": "c-4609-octagonal-tower-foundation",
        "guidance": (
            "Use this for the eight-sided slab below a stack, a mast or a process tower when one load case "
            "decides. It finds width and height if you leave them out, and gives soil pressure with lift-"
            "off, punching, bars at the bottom and the top, and the anchor bolts. For several states of a "
            "vessel together use mechanical/C-8601. It is part of the hosted service."
        ),
    },
    "mechanical/C-5005": {
        "group": "foundation-rafts",
        "slug": "c-5005-beam-on-varied-soil",
        "guidance": (
            "Use this for a foundation beam when the soil or the section changes along it, over a soft spot "
            "or a hole, or when the ends may lift. For an even beam mechanical/C-5004 is enough. For a strip "
            "footing with bars to the Chinese code use mechanical/C-4406. It is part of the hosted service."
        ),
    },
    "mechanical/C-6006": {
        "group": "foundation-piles",
        "slug": "c-6006-pile-group-uplift",
        "guidance": (
            "Use this when a large moment would pull some piles that are not tied to the cap, or that may "
            "pull only up to a limit. The other piles then carry more than the usual formula says. If all "
            "piles stay pressed, mechanical/C-6001 gives the same loads. It is part of the hosted service."
        ),
    },
    "mechanical/C-6102": {
        "group": "foundation-piles",
        "slug": "c-6102-pile-resistance-tables",
        "guidance": (
            "Use this to read the side and tip resistance of a pile for each soil layer from the tables of "
            "JGJ 94, with the place inside the range found from the soil index. Then add the layers up with "
            "mechanical/C-6101, or with mechanical/C-6103 for piles of 0.8 m and more. Load tests always "
            "come first. It is part of the hosted service."
        ),
    },
    "mechanical/C-6604": {
        "group": "foundation-lateral-piles",
        "slug": "c-6604-lateral-pile-m-method",
        "guidance": (
            "Use this for the moments, shears and movements along a pile with a lateral load, with a free or "
            "a fixed head and with the head at or above the ground. It solves the equation of the m method "
            "directly, so no table factors are needed. For large movements use p-y curves, "
            "mechanical/C-6608. It is part of the hosted service."
        ),
    },
    "mechanical/C-7012": {
        "group": "foundation-pile-caps",
        "slug": "c-7012-pile-cap-design",
        "guidance": (
            "Use this for the whole design of a rectangular pile cap below one column with a symmetric pile "
            "pattern. It finds the smallest height if you leave it out, and gives pile loads, punching, "
            "corner punching, shear and bars. For other shapes take the single steps, mechanical/C-7001 to "
            "C-7006. It is part of the hosted service."
        ),
    },
    "mechanical/C-8105": {
        "group": "foundation-machines",
        "slug": "c-8105-compressor-block-foundation",
        "guidance": (
            "Use this for the whole vibration check of a rigid block below a reciprocating compressor. It "
            "takes the block as boxes and the machine as point masses, finds stiffness and damping of the "
            "ground or of piles, and adds the effects of all forces of the first and second order. The "
            "forces come from the maker or from mechanical/L-9011. It is part of the hosted service."
        ),
    },
    "mechanical/C-8601": {
        "group": "foundation-equipment",
        "slug": "c-8601-vertical-vessel-foundation",
        "guidance": (
            "Use this for the foundation of a column or a vertical vessel with its load cases in operation, "
            "water test, shutdown and earthquake. Each state has its own limit for the lift-off. The slab "
            "may have eight sides or be round or square. Take the loads on top of the pedestal from the "
            "design of the vessel. It is part of the hosted service."
        ),
    },
    "mechanical/C-8602": {
        "group": "foundation-equipment",
        "slug": "c-8602-horizontal-vessel-piers",
        "guidance": (
            "Use this for the two piers and footings below a horizontal vessel or a heat exchanger on "
            "saddles. It puts thermal friction, wind, bundle pulling, water test and earthquake together for "
            "the fixed and the sliding pier, and finds the size of the footings if you leave it out. The "
            "pulling load alone is mechanical/C-8603. It is part of the hosted service."
        ),
    },
    "mechanical/C-9402": {
        "group": "foundation-retaining-walls",
        "slug": "c-9402-cantilever-wall-design",
        "guidance": (
            "Use this for the whole design of a reinforced concrete cantilever wall with drained backfill. "
            "It finds the heel if you leave it out, checks sliding, tipping and soil pressure, and gives "
            "bars with their spacing and crack width for stem, toe and heel. For stability alone use "
            "mechanical/C-9401 or mechanical/C-9404. It is part of the hosted service."
        ),
    },
    "mechanical/C-9503": {
        "group": "foundation-mass-concrete",
        "slug": "c-9503-mass-concrete-temperature",
        "guidance": (
            "Use this to see how hot a thick slab gets day by day, and whether core and surface drift too "
            "far apart. Get the heat from mechanical/C-9501 and the insulation from mechanical/C-9506 first. "
            "The stresses then follow from mechanical/C-9504. It is part of the hosted service."
        ),
    },
    "mechanical/C-1001": {
        "group": "foundation-settlement",
        "slug": "c-1001-settlement-check-needed",
        "featured_case": "C-1001-V1",
        "guidance": (
            "Use this at the start of a project in China. Small, light buildings on fair ground may skip the "
            "settlement calculation. The answer compares the building with the table of the code and tells "
            "whether the calculation can be left out."
        ),
        "formulas_latex": [
            r"m = 0 \text{ if grade C, } \eta \le 100 \% \text{, } \eta_i \le 100 \% \text{ and no special case, otherwise } m = 1",
            r"\eta = \max \frac{X}{X_a}, \quad X_a \text{ from Table 3.0.3 by } f_{ak}",
            r"\text{storeys: } 5, 5, 6, 6, 7 \text{ for } f_{ak} \text{ from } 80, 100, 130, 160, 200 \text{ kPa}",
            r"\eta_i = \frac{i_s}{i_a}, \quad i_a = 5 \% \text{ for } f_{ak} < 100 \text{ kPa, } 10 \% \text{ above}",
        ],
    },
    "mechanical/C-1002": {
        "group": "foundation-footings",
        "slug": "c-1002-footing-load-combinations",
        "featured_case": "C-1002-V1",
        "guidance": (
            "Use this before you design a footing in China. The code wants a different mix of loads for each "
            "check: one for the size of the base, one for the settlement and one for the concrete and its "
            "bars. Enter each load once and get all of them."
        ),
        "formulas_latex": [
            r"N_k = N_G + N_1 + \sum \psi_{ci} N_i \text{, and } M_k \text{ likewise; action 1 leads}",
            r"N_q = N_G + \sum \psi_{qi} N_i \text{, and } M_q \text{ likewise}",
            r"N_d = \gamma_G N_G + \gamma_Q \left( N_1 + \sum \psi_{ci} N_i \right) \text{, and } M_d \text{ likewise}",
            r"N_{k2}, M_{k2}, N_{d2}, M_{d2} \text{: only actions that turn the same way}",
            r"e_k = \frac{|M_{k2}|}{N_{k2}}",
            r"N_s = 1.35 N_k, \quad k_d = \frac{N_d}{N_k}",
        ],
    },
    "mechanical/C-1003": {
        "group": "foundation-footings",
        "slug": "c-1003-footing-loads-aci-asce",
        "featured_case": "C-1003-V1",
        "guidance": (
            "Use this before you design a footing to American rules. The size of the base follows from the "
            "plain service loads, the concrete and its bars from loads with factors. The answer shows the "
            "heaviest case and the case whose load lies farthest from the centre."
        ),
        "formulas_latex": [
            r"\text{ACI size: } 1: D; \; 2: D+L+S; \; 3: D+L+S \pm W; \; 4: D \pm W; \; 5: D+L+S \pm E; \; 6: D \pm E",
            r"\text{ACI strength: } 1: 1.4 D + 1.7 (L+S); \; 2: 0.75 (1.4 D + 1.7 (L+S) \pm 1.7 W)",
            r"\text{ACI strength: } 3: 1.05 D \pm 1.275 W; \; 4: 0.9 D \pm 1.3 W; \; 5 \text{ to } 7: 1.1 E \text{ for } W",
            r"\text{ASCE size: } 1: D; \; 2: D+L; \; 3: D+S; \; 4: D+0.75(L+S); \; 5: D \pm W; \; 6: D \pm 0.7 E",
            r"\text{ASCE size: } 7: D+0.75(L+S \pm W); \; 8: D+0.75(L+S \pm 0.7 E); \; 9: 0.6 D \pm W; \; 10: 0.6 D \pm 0.7 E",
            r"\text{ASCE strength: } 1: 1.4 D; \; 2: 1.2 D+1.6 L+0.5 S; \; 3: 1.2 D+1.6 S+L; \; 4: 1.2 D+1.6 S \pm 0.8 W",
            r"\text{ASCE strength: } 5: 1.2 D \pm 1.6 W+L+0.5 S; \; 6: 1.2 D \pm E+L+0.2 S; \; 7: 0.9 D \pm 1.6 W; \; 8: 0.9 D \pm E",
            r"e_s = \frac{|M_{s2}|}{N_{s2}}, \quad k_u = \frac{N_u}{N_s}",
        ],
    },
    "mechanical/C-1005": {
        "group": "foundation-bearing",
        "slug": "c-1005-footing-weight",
        "featured_case": "C-1005-V1",
        "guidance": (
            "Use this for the weight G that the soil pressure needs. Only the part of the base below the "
            "water table gets buoyancy. For a first guess take 20 kN/m³ for concrete and soil together, then "
            "come back with the real sizes."
        ),
        "formulas_latex": [
            r"G_c = \gamma_c V_c, \quad G_s = \gamma_s (A d - V_c)",
            r"U = \gamma_w A h_w",
            r"G_k = G_c + G_s - U, \quad g_k = \frac{G_k}{A}, \quad \gamma_G = \frac{G_c + G_s}{A d}",
        ],
    },
    "mechanical/C-1006": {
        "group": "foundation-bearing",
        "slug": "c-1006-loads-at-the-base",
        "featured_case": "C-1006-V1",
        "guidance": (
            "Use this between the frame analysis and the footing. A horizontal force at the column foot "
            "becomes a moment at the base, because the footing has a height. Move the footing towards the "
            "side that is pressed, and the moment gets smaller."
        ),
        "formulas_latex": [
            r"N = F + G, \quad H = \sqrt{H_x^2 + H_y^2}",
            r"M_{bx} = M_x + H_x h + F a_x, \quad M_{by} = M_y + H_y h + F a_y, \quad M_b = \sqrt{M_{bx}^2 + M_{by}^2}",
            r"e_x = \frac{M_{bx}}{N}, \quad e_y = \frac{M_{by}}{N}",
        ],
    },
    "mechanical/C-1007": {
        "group": "foundation-footings",
        "slug": "c-1007-least-foundation-depth",
        "featured_case": "C-1007-V1",
        "guidance": (
            "Use this at the start, before the sizes of the footing are known. It joins the simple rules for "
            "the depth: half a metre on soil, a share of the height for tall buildings on rafts, and the "
            "frost. Going deeper than the neighbour can take the support from the old footing, so plan a "
            "distance or a support for it."
        ),
        "formulas_latex": [
            r"d_1 = 0.5 \text{ m on soil}, \quad 0 \text{ on rock}",
            r"d_2 = \frac{H_g}{15} \text{ raft or box}, \quad \frac{H_g}{18} \text{ with piles}",
            r"d_3 = d_f",
            r"d_{min} = \max(d_1, d_2, d_3), \quad m_d = d - d_{min}",
            r"d_b = \max(d, d_{min}) - d_n \ge 0",
        ],
    },
    "mechanical/C-1008": {
        "group": "foundation-footings",
        "slug": "c-1008-site-frost-depth",
        "featured_case": "C-1008-V1",
        "guidance": (
            "Use this where the ground freezes in winter. Water in the soil turns to ice, lifts the footing, "
            "and lets it sink again in spring. The map gives the depth for clay in open country; sand and "
            "stones freeze deeper, and a city is warmer. Put the base below the frost unless local experience "
            "allows less."
        ),
        "formulas_latex": [
            r"z_d = z_0 \psi_{zs} \psi_{zw} \psi_{ze}",
            r"\psi_{zs}: 1.00 \text{ clay}, \; 1.20 \text{ fine sand}, \; 1.30 \text{ coarser sand}, \; 1.40 \text{ stones}",
            r"\psi_{zw} = 1.00, \; 0.95, \; 0.90, \; 0.85, \; 0.80",
            r"\psi_{ze}: 1.00 \text{ country}, \; 0.95 \text{ city edge}, \; 0.90 \text{ city}",
            r"d_{min} = z_d - h_{max}",
        ],
    },
    "mechanical/C-1009": {
        "group": "foundation-seismic",
        "slug": "c-1009-capacity-design-foundation",
        "featured_case": "C-1009-V1",
        "guidance": (
            "Use this for a foundation under a building that is designed to yield in an earthquake. The "
            "structure above should give way first, never the footing. So the earthquake forces on the "
            "footing are raised by the strength that the structure has to spare."
        ),
        "formulas_latex": [
            r"\Omega = \min \left( \frac{R_{di}}{E_{di}} \right) \le q",
            r"\gamma_{Rd} = 1.0 \text{ for } q \le 3 \text{, else } 1.2",
            r"\gamma_\Omega = \gamma_{Rd} \Omega \text{; common foundation: } 1.4",
            r"N_{max} = N_G + \gamma_\Omega N_E, \quad N_{min} = N_G - \gamma_\Omega N_E",
            r"M_{Fd} = M_G + \gamma_\Omega M_E, \quad V_{Fd} = V_G + \gamma_\Omega V_E",
        ],
    },
    "mechanical/C-1101": {
        "group": "foundation-soil",
        "slug": "c-1101-phase-relations",
        "featured_case": "C-1101-V1",
        "guidance": (
            "Use this to get the values that other calculations ask for from three simple laboratory tests. "
            "The unit weight and the water content come from an undisturbed sample. The grains nearly always "
            "weigh 2.6 to 2.8 times as much as water. Below the water table use the buoyant unit weight."
        ),
        "formulas_latex": [
            r"\gamma_d = \frac{\gamma}{1 + w}",
            r"e = \frac{G_s \gamma_w}{\gamma_d} - 1, \quad n = \frac{e}{1 + e}",
            r"S_r = \frac{w G_s}{e}",
            r"\gamma_{sat} = \frac{(G_s + e) \gamma_w}{1 + e}",
            r"\gamma' = \gamma_{sat} - \gamma_w, \quad w_{sat} = \frac{e}{G_s}",
        ],
    },
    "mechanical/C-1102": {
        "group": "foundation-soil",
        "slug": "c-1102-plasticity-liquidity-index",
        "featured_case": "C-1102-V1",
        "guidance": (
            "Use this to name a fine soil from the limits in the soil report. The liquidity index says how "
            "close the soil is to flowing, and many tables for bearing capacity and piles start from it. Give "
            "the void ratio too, so that mud is found. Mud needs its own check."
        ),
        "formulas_latex": [
            r"I_P = w_L - w_P",
            r"I_L = \frac{w - w_P}{I_P}",
            r"K_s: \; I_P > 17 \text{ clay}, \quad 10 < I_P \le 17 \text{ silty clay}, \quad I_P \le 10 \text{ silt or sand}",
            r"K_c: \text{ limits of } I_L \text{ at } 0, \; 0.25, \; 0.75, \; 1",
            r"w > w_L: \; e \ge 1.5 \text{ mud}, \quad 1.0 \le e < 1.5 \text{ muddy soil}",
        ],
    },
    "mechanical/C-1103": {
        "group": "foundation-soil",
        "slug": "c-1103-density-from-blow-count",
        "featured_case": "C-1103-V1",
        "guidance": (
            "Use this to read the density of sand or gravel from a borehole log. For sand take the measured "
            "count without any correction. For gravel take the mean of the corrected counts of the heavy "
            "cone. The density class sets the earthquake factor and is a first sign of settlement."
        ),
        "formulas_latex": [
            r"\text{sand: limits of } N \text{ at } 10, \; 15, \; 30",
            r"\text{gravel: limits of } N_{63.5} \text{ at } 5, \; 10, \; 20",
            r"K_d = 1 + \text{number of limits below } N",
        ],
    },
    "mechanical/C-1104": {
        "group": "foundation-soil",
        "slug": "c-1104-rock-class",
        "featured_case": "C-1104-V1",
        "guidance": (
            "Use this to name a rock in a site report. A press breaks a wet core and gives the hardness. A "
            "wave that runs slower through the mass than through a whole piece shows how many cracks there "
            "are."
        ),
        "formulas_latex": [
            r"K_{v,u} = \left( \frac{v_{pm}}{v_{pr}} \right)^2 \text{, or } K_v \text{ when given}",
            r"K_h: \text{ limits of } f_{rk} \text{ at } 60, 30, 15 \text{ and } 5 \text{ MPa}",
            r"K_i: \text{ limits of } K_{v,u} \text{ at } 0.75, 0.55, 0.35 \text{ and } 0.15",
        ],
    },
    "mechanical/C-1105": {
        "group": "foundation-soil",
        "slug": "c-1105-unified-soil-class",
        "featured_case": "C-1105-V1",
        "guidance": (
            "Use this to turn a sieve test and the two water limits into the short name of a soil, such as SP "
            "or CL. Reports in the USA, India and many other countries use these names. The result is a "
            "number that stands for the name."
        ),
        "formulas_latex": [
            r"C_u = \frac{D_{60}}{D_{10}}, \quad C_c = \frac{D_{30}^2}{D_{10} D_{60}}",
            r"I_p = w_L - w_P, \quad I_A = 0.73 (w_L - 20)",
            r"\text{coarse for } p_f \le 50 \% \text{, gravel when } p_g \text{ is above half of the coarse part}",
            r"\text{well graded: } C_u > 4 \text{ for gravel, } C_u > 6 \text{ for sand, } 1 \le C_c \le 3",
            r"\text{silt for } I_p < I_A \text{ or } I_p < 4 \text{, clay for } I_p > 7 \text{, both in between}",
        ],
    },
    "mechanical/C-1106": {
        "group": "foundation-soil",
        "slug": "c-1106-compressibility-class",
        "featured_case": "C-1106-V1",
        "guidance": (
            "Use this to turn the curve of an oedometer test into the modulus for a settlement. The class "
            "only sorts soils and always uses the step from 100 to 200 kPa. For the settlement itself take "
            "the step that the soil will really get under the footing."
        ),
        "formulas_latex": [
            r"a = \frac{e_1 - e_2}{p_2 - p_1}",
            r"E_s = \frac{1 + e_0}{a}, \quad m_v = \frac{1}{E_s}",
            r"100 \text{ to } 200 \text{ kPa: } a < 0.1 \text{ low}, \quad 0.1 \le a < 0.5 \text{ medium}, \quad a \ge 0.5 \text{ high (1/MPa)}",
        ],
    },
    "mechanical/C-1107": {
        "group": "foundation-soil",
        "slug": "c-1107-preconsolidation-stress",
        "featured_case": "C-1107-V1",
        "guidance": (
            "Use this to find the highest pressure that a clay has felt in its past. Below this pressure the "
            "clay settles little, above it much more. Enter the steps of the oedometer test and say how many "
            "steps belong to each line."
        ),
        "formulas_latex": [
            r"W = \sum \frac{p_i + p_f}{2} (\varepsilon_f - \varepsilon_i), \quad \varepsilon = \frac{e_0 - e}{1 + e_0}",
            r"\sigma_p: \; W_1(\sigma_p) = W_2(\sigma_p) \text{, lines through the first } n_1 \text{ and last } n_2 \text{ steps}",
            r"C_c = - \frac{\Delta e}{\Delta \log p} \text{ over the last } n_2 \text{ steps}, \quad C_{c \varepsilon} = \frac{C_c}{1 + e_0}",
            r"C_r = - \frac{\Delta e}{\Delta \log p} \text{ over the loop}, \quad C_{r \varepsilon} = \frac{C_r}{1 + e_0}",
            r"\mathrm{OCR} = \frac{\sigma_p}{\sigma_{v0}}",
        ],
    },
    "mechanical/C-1108": {
        "group": "foundation-soil",
        "slug": "c-1108-elastic-constants",
        "featured_case": "C-1108-V1",
        "guidance": (
            "Use this when a formula wants another modulus than the one you have. Soil reports to Chinese "
            "codes give the compression modulus, while elastic formulas need the elastic modulus, which is "
            "smaller. Mixing the two makes the settlement too small. Poisson's ratio is about 0.3 for sand "
            "and higher for clay."
        ),
        "formulas_latex": [
            r"\beta = \frac{(1 + \nu)(1 - 2 \nu)}{1 - \nu}, \quad E = \beta E_s",
            r"G = \frac{E}{2 (1 + \nu)}",
            r"K = \frac{E}{3 (1 - 2 \nu)}",
            r"K_0 = \frac{\nu}{1 - \nu}",
        ],
    },
    "mechanical/C-1201": {
        "group": "foundation-soil",
        "slug": "c-1201-characteristic-shear-strength",
        "featured_case": "C-1201-V1",
        "guidance": (
            "Use this when a laboratory gives you six or more pairs of friction angle and cohesion from one "
            "layer. The code lowers the mean, more so when the tests scatter or are few. The results go into "
            "the bearing capacity."
        ),
        "formulas_latex": [
            r"\varphi_m = \frac{\sum \varphi_i}{n}, \quad \delta_\varphi = \frac{1}{\varphi_m} \sqrt{\frac{\sum \varphi_i^2 - n \varphi_m^2}{n - 1}}",
            r"\psi_\varphi = 1 - \left( \frac{1.704}{\sqrt{n}} + \frac{4.678}{n^2} \right) \delta_\varphi, \quad \varphi_k = \psi_\varphi \varphi_m",
            r"c_m = \frac{\sum c_i}{n}, \quad \delta_c = \frac{1}{c_m} \sqrt{\frac{\sum c_i^2 - n c_m^2}{n - 1}}",
            r"\psi_c = 1 - \left( \frac{1.704}{\sqrt{n}} + \frac{4.678}{n^2} \right) \delta_c, \quad c_k = \psi_c c_m",
        ],
    },
    "mechanical/C-1202": {
        "group": "foundation-soil",
        "slug": "c-1202-spt-correction",
        "featured_case": "C-1202-V1",
        "guidance": (
            "Use this before you compare blow counts with American charts and formulas. An automatic hammer "
            "passes on more energy than an old one, so it needs fewer blows in the same sand. The second "
            "correction makes tests at different depths comparable. Ask the driller for the measured energy "
            "of the hammer."
        ),
        "formulas_latex": [
            r"N_{60} = N C_E C_B C_S C_R, \quad C_E = \frac{E_R}{60}",
            r"\text{power: } C_{N0} = \left( \frac{p_a}{\sigma'_v} \right)^n, \quad p_a = 101.325 \text{ kPa}",
            r"\text{logarithm: } C_{N0} = 0.77 \lg \frac{40}{\sigma'_v}, \quad \sigma'_v \text{ in ksf}",
            r"C_N = \min(C_{N0}, C_m), \quad N_{160} = C_N N_{60}",
        ],
    },
    "mechanical/C-1203": {
        "group": "foundation-soil",
        "slug": "c-1203-sand-friction-from-spt",
        "featured_case": "C-1203-V1",
        "guidance": (
            "Use this to estimate the strength of sand, from which no good samples can be taken. Look at the "
            "spread of the results: it shows how rough such relations are. Take a value near the lower end "
            "for a bearing capacity, and compare it with experience from the area."
        ),
        "formulas_latex": [
            r"N_u = 15 + \frac{N_{60} - 15}{2} \text{ above } 15 \text{ in fine wet sand}, \quad \text{otherwise } N_{60}",
            r"N_{160} = N_u \sqrt{\frac{p_a}{\sigma'_v}}, \quad \sqrt{\frac{p_a}{\sigma'_v}} \le 2",
            r"\varphi_1, \varphi_2 \text{ from the AASHTO table with } N_{160}",
            r"\varphi_M, D_r \text{ from the table of Meyerhof with } N_u, \quad \varphi_M \mp 5^\circ",
            r"\varphi_H = \sqrt{15.4 N_{160}} + 20^\circ",
            r"\varphi_S = \arctan \left[ \left( \frac{N_u}{12.2 + 20.3 \sigma'_v / p_a} \right)^{0.34} \right]",
        ],
    },
    "mechanical/C-1204": {
        "group": "foundation-soil",
        "slug": "c-1204-cone-penetration-test",
        "featured_case": "C-1204-V1",
        "guidance": (
            "Use this to read a cone test at one depth. In sand it gives the friction angle, in clay the "
            "strength without drainage. For clay you must choose the cone factor, best from tests on the same "
            "site."
        ),
        "formulas_latex": [
            r"q_t = q_c + (1 - a_n) u_2, \quad q_n = q_t - \sigma_{v0}",
            r"F_R = \frac{f_s}{q_t}, \quad B_q = \frac{u_2 - u_0}{q_n}",
            r"\text{sand: } \varphi = \arctan \left( 0.1 + 0.38 \log \frac{q_t}{\sigma_{v0} - u_0} \right)",
            r"\text{clay: } s_u = \frac{q_n}{N_{kt}}",
            r"\text{clay: } \sigma_p = 0.33 q_n, \quad \mathrm{OCR} = \frac{\sigma_p}{\sigma_{v0} - u_0}",
        ],
    },
    "mechanical/C-1205": {
        "group": "foundation-soil",
        "slug": "c-1205-vane-shear-strength",
        "featured_case": "C-1205-V1",
        "guidance": (
            "Use this for soft clay. The vane turns in the ground until the clay shears off, and the torque "
            "gives the strength. For plastic clay the test shows too much, so the design value is lower."
        ),
        "formulas_latex": [
            r"K_v = \pi \left( \frac{D^2 H}{2} + \frac{D^3}{6} \right)",
            r"s_u = \frac{T_{max} - T_{rod}}{K_v}, \quad s_r = \frac{T_r - T_{rod}}{K_v}",
            r"S_t = \frac{s_u}{s_r} \text{, or } \frac{q_u}{q_r}",
            r"\mu = 2.5 I_p^{-0.3} \le 1.1, \quad s_d = \mu s_u",
            r"\text{unconfined compression: } s_u = \frac{q_u}{2}, \quad \mu = 1",
        ],
    },
    "mechanical/C-1206": {
        "group": "foundation-soil",
        "slug": "c-1206-clay-index-correlations",
        "featured_case": "C-1206-V1",
        "guidance": (
            "Use this for a first guess when you only have the simple tests on a clay. It gives how much the "
            "clay settles, its friction angle and its pressure at rest. Real tests must follow before the "
            "design is final."
        ),
        "formulas_latex": [
            r"C_{c1} = 0.009 (w_L - 10), \quad C_{c2} = 0.007 (w_L - 7)",
            r"C_{c3} = 0.30 (e_0 - 0.27), \quad C_{c4} = 0.01 w_n",
            r"C_c = \max(C_{c1}, C_{c3}, C_{c4}), \quad C_r = 0.2 C_c",
            r"\varphi: \text{ middle line of the figure for } I_p",
            r"s_r = \frac{\sin \varphi}{2} \mathrm{OCR}^{0.8}",
            r"K_0 = (1 - \sin \varphi) \mathrm{OCR}^{\sin \varphi}",
        ],
    },
    "mechanical/C-1207": {
        "group": "foundation-soil",
        "slug": "c-1207-small-strain-modulus",
        "featured_case": "C-1207-V1",
        "guidance": (
            "Use this for machine foundations, earthquakes and settlement. A soil is stiffest when it hardly "
            "moves, and it gets softer the more it is strained. Start from a measured wave speed if you have "
            "one."
        ),
        "formulas_latex": [
            r"\rho = \frac{\gamma}{g}",
            r"G_v = \rho v_s^2 \text{, or } 15560 N_{60}^{0.68} \text{, or } 1634 q_c^{0.25} \sigma_v^{0.375} \text{ in kPa}",
            r"G_0 = G_v r_p^m, \quad E_0 = 2 (1 + \nu) G_0",
            r"\text{footing: } r_G = 1 - r_q^{0.3}",
            r"\text{earthquake: } r_G = 0.80, 0.50, 0.36 \text{ at } \alpha_S = 0.1, 0.2, 0.3",
            r"G = r_G G_0, \quad E = 2 (1 + \nu) G, \quad v_G = \sqrt{\frac{G}{\rho}}",
        ],
    },
    "mechanical/C-1208": {
        "group": "foundation-soil",
        "slug": "c-1208-plate-load-test",
        "featured_case": "C-1208-V1",
        "guidance": (
            "Use this to read the pressure that the ground can carry from a plate test on site. Enter the "
            "readings step by step. With three tests or more the result is the value for the whole site."
        ),
        "formulas_latex": [
            r"p_s = p(s = r_s b_p) \le \frac{p_{max}}{2}",
            r"f_t = p_0 \text{, or } \frac{p_u}{2} \text{ when } p_u < 2 p_0 \text{, or } p_s \text{ without } p_0",
            r"E_0 = \frac{\omega (1 - \nu^2) f_t b_p}{s_t}, \quad \omega = 0.886 \text{ for a square, } 0.785 \text{ for a circle}",
            r"s_B = s_t \left[ \frac{B (b_p + 0.3)}{b_p (B + 0.3)} \right]^2 \text{, lengths in m}",
            r"f_{ak} = f_m \text{ when } r_f \le 30 \%",
        ],
    },
    "mechanical/C-1210": {
        "group": "foundation-soil",
        "slug": "c-1210-hoek-brown-rock-strength",
        "featured_case": "C-1210-V1",
        "guidance": (
            "Use this for rock with so many cracks that it acts like one weak mass. The result gives how much "
            "shear the rock can take at a given pressure. It also gives the friction angle and the cohesion "
            "for that pressure."
        ),
        "formulas_latex": [
            r"h = 1 + \frac{16\,(m\,\sigma' + s\,\sigma_c)}{3\,m^2\,\sigma_c}",
            r"\varphi_i = \arctan\frac{1}{\sqrt{4\,h\,\cos^2\left(30^\circ + \frac{1}{3}\arcsin h^{-1.5}\right) - 1}}",
            r"\tau = (\cot\varphi_i - \cos\varphi_i)\,\frac{m\,\sigma_c}{8}",
            r"c_i = \tau - \sigma'\,\tan\varphi_i",
            r"\sigma_1 = \sigma_3 + \sqrt{m\,\sigma_c\,\sigma_3 + s\,\sigma_c^2}",
            r"\sigma_m = \sigma_c\,\sqrt{s},\quad \sigma_t = \frac{\sigma_c}{2}\left(\sqrt{m^2 + 4\,s} - m\right)",
        ],
    },
    "mechanical/C-1301": {
        "group": "foundation-stress",
        "slug": "c-1301-soil-weight-stress",
        "featured_case": "C-1301-V1",
        "guidance": (
            "Use this first when you need settlements or a bearing capacity at some depth. The weight below "
            "the water table counts less, because the water carries a part. A lower water table makes the "
            "soil heavier and brings settlement of its own."
        ),
        "formulas_latex": [
            r"\sigma_z = q + \sum \gamma_i h_i, \quad \gamma_{sat} \text{ below the water table}",
            r"u = \gamma_w (z - z_w), \quad 0 \text{ above the water table}",
            r"\sigma'_z = \sigma_z - u",
            r"\gamma_m = \frac{\sigma'_z - q}{z}",
        ],
    },
    "mechanical/C-1302": {
        "group": "foundation-stress",
        "slug": "c-1302-point-line-load-stress",
        "featured_case": "C-1302-V1",
        "guidance": (
            "Use this for the effect of a single column or a wall on something in the ground, such as a pipe "
            "or an old cellar. The stress falls with the square of the depth, and quickly to the side. Close "
            "to a footing use the loaded rectangle instead."
        ),
        "formulas_latex": [
            r"\cos \psi = \frac{z}{\sqrt{z^2 + r^2}}",
            r"\text{point: } K = \frac{3}{2 \pi} \cos^5 \psi, \quad \sigma_z = K \frac{P}{z^2}",
            r"\text{line: } K = \frac{2}{\pi} \cos^4 \psi, \quad \sigma_z = K \frac{p_l}{z}",
            r"\sigma_0 = \sigma_z \text{ for } \psi = 0",
        ],
    },
    "mechanical/C-1303": {
        "group": "foundation-stress",
        "slug": "c-1303-rectangle-load-stress",
        "featured_case": "C-1303-V1",
        "guidance": (
            "Use this for the added stress below any point of a footing, or beside it. The code gives factors "
            "for corners only, and other points need four rectangles. This calculation does the split for "
            "you. Below the centre the stress is largest."
        ),
        "formulas_latex": [
            r"R = \sqrt{b^2 + l^2 + z^2}",
            r"\alpha = \frac{1}{2 \pi} \left[ \frac{b l z (b^2 + l^2 + 2 z^2)}{(l^2 + z^2)(b^2 + z^2) R} + \arctan \frac{b l}{z R} \right]",
            r"\sigma_k = \alpha p_0",
            r"K = \sum \pm \alpha \text{ for the four rectangles at the point}",
            r"\sigma_z = K p_0",
        ],
    },
    "mechanical/C-1304": {
        "group": "foundation-stress",
        "slug": "c-1304-triangular-load-stress",
        "featured_case": "C-1304-V1",
        "guidance": (
            "Use this below an eccentric footing, where the pressure is higher at one side, or below the "
            "slope of a fill. The difference between both sides fades with the depth, so a tilt comes mostly "
            "from the soil close to the base."
        ),
        "formulas_latex": [
            r"m = \frac{l}{b}, \quad n = \frac{z}{b}",
            r"\alpha_1 = \frac{m n}{2 \pi} \left[ \frac{1}{\sqrt{m^2 + n^2}} - \frac{n^2}{(1 + n^2) \sqrt{1 + m^2 + n^2}} \right]",
            r"\alpha_2 = \alpha - \alpha_1",
            r"\sigma_1 = p_1 \alpha + (p_2 - p_1) \alpha_1",
            r"\sigma_2 = p_1 \alpha + (p_2 - p_1) \alpha_2",
            r"\sigma_c = 4 \alpha_c \frac{p_1 + p_2}{2}, \quad \alpha_c \text{ for } \frac{b}{2}, \frac{l}{2}",
        ],
    },
    "mechanical/C-1305": {
        "group": "foundation-stress",
        "slug": "c-1305-circle-stress",
        "featured_case": "C-1305-V1",
        "guidance": (
            "Use this for a chimney, silo or tank on a round base. Wind makes the pressure larger on one "
            "side, and this gives the stress below any point. For a ring-shaped base enter the diameter of "
            "the hole."
        ),
        "formulas_latex": [
            r"\sigma_z = \frac{p_1 + p_2}{2} \alpha_e + \frac{p_2 - p_1}{2} \alpha_r",
            r"\alpha_e = \int \frac{3 z^3}{2 \pi s^5} \, dA, \quad \alpha_r = \int \frac{2 x_a}{d} \frac{3 z^3}{2 \pi s^5} \, dA",
            r"s^2 = (x - x_a)^2 + y_a^2 + z^2 \text{; ring: circle } d \text{ less circle } d_1",
            r"\sigma_m = \frac{1}{z} \int_0^z \sigma_z \, dz = \frac{p_1 + p_2}{2} \beta_e + \frac{p_2 - p_1}{2} \beta_r",
        ],
    },
    "mechanical/C-1306": {
        "group": "foundation-stress",
        "slug": "c-1306-strip-embankment-stress",
        "featured_case": "C-1306-V1",
        "guidance": (
            "Use this for a road bank, a dam or a long strip of load on the ground. The stress is highest "
            "below the middle and fades with the depth and to the sides. Use it for the settlement of a clay "
            "layer below."
        ),
        "formulas_latex": [
            r"\sigma_z = \int \frac{2 p(s) z^3}{\pi [(x - s)^2 + z^2]^2} \, ds",
            r"\text{strip: } I_z = \frac{\theta_2 + \sin \theta_2 \cos \theta_2 - \theta_1 - \sin \theta_1 \cos \theta_1}{\pi}",
            r"\tan \theta_1 = \frac{-b/2 - x}{z}, \quad \tan \theta_2 = \frac{b/2 - x}{z}",
            r"\text{slope: } p(s) = \frac{q (b/2 + a - |s|)}{a}",
            r"\sigma_z = q I_z, \quad p_l = q (b + a)",
        ],
    },
    "mechanical/C-1307": {
        "group": "foundation-stress",
        "slug": "c-1307-mean-stress-factor",
        "featured_case": "C-1307-V1",
        "guidance": (
            "Use this when you calculate a settlement by hand and need the factors of the code. It replaces "
            "reading and interpolating in the tables. For a whole settlement with several layers go straight "
            "to mechanical/C-3001."
        ),
        "formulas_latex": [
            r"\alpha \text{ at the depth } z \text{ as in C-1303 and C-1304}",
            r"\text{circle: } \alpha = 1 - \left[ 1 + \left( \frac{b}{2 z} \right)^2 \right]^{-3/2}",
            r"A_z = \int_0^z \alpha \, dz",
            r"\alpha_m = \frac{A_z}{z}",
        ],
    },
    "mechanical/C-1308": {
        "group": "foundation-stress",
        "slug": "c-1308-load-spread",
        "featured_case": "C-1308-V1",
        "guidance": (
            "Use this for a quick look at the stress on a deeper layer. The 2 to 1 rule is easy to remember "
            "and good for a mean value. The elastic value below the centre shows how much higher the stress "
            "is there."
        ),
        "formulas_latex": [
            r"N = p_0 b l",
            r"\sigma_{21} = \frac{N}{(b + z)(l + z)}",
            r"\sigma_\theta = \frac{N}{(b + 2 z \tan \theta)(l + 2 z \tan \theta)}",
            r"\sigma_c = 4 \alpha \left( \tfrac{b}{2}, \tfrac{l}{2}, z \right) p_0, \quad \sigma_k = \alpha(b, l, z) p_0",
            r"r = \frac{\sigma_c}{\sigma_{21}}",
        ],
    },
    "mechanical/C-1309": {
        "group": "foundation-stress",
        "slug": "c-1309-layered-soil-stress",
        "featured_case": "C-1309-V1",
        "guidance": (
            "Use this for a load on clay with thin hard layers, or on sand that gets firmer with depth. The "
            "usual theory takes the soil as even. The result gives the stress for your soil and for even soil "
            "side by side."
        ),
        "formulas_latex": [
            r"\eta = \sqrt{\frac{1 - 2\nu}{2 - 2\nu}}",
            r"\text{Westergaard, point load: } \sigma_z = \frac{Q\,\eta\,z}{2\pi\,(x^2 + y^2 + \eta^2 z^2)^{1.5}}",
            r"\text{Fröhlich, point load: } \sigma_z = \frac{2\,Q\,z^4}{\pi\,(x^2 + y^2 + z^2)^3}",
            r"\text{Westergaard, rectangle: } \sigma_z = \frac{q}{2\pi}\sum \arctan\frac{a\,b}{\eta\,z\,\sqrt{a^2 + b^2 + \eta^2 z^2}}",
        ],
    },
    "mechanical/C-1310": {
        "group": "foundation-stress",
        "slug": "c-1310-pile-stress-mindlin",
        "featured_case": "C-1310-V1",
        "guidance": (
            "Use this to see how much stress piles bring to a deep soft layer. The load does not start at the "
            "ground surface. It enters the soil along the shaft and at the tip, and this method follows that."
        ),
        "formulas_latex": [
            r"\sigma_z = \sigma_{zp} + \sigma_{z1} + \sigma_{z2}",
            r"\sigma_{zp} = \frac{\alpha Q}{l^2} I_p, \quad \sigma_{z1} = \frac{\beta Q}{l^2} I_{s1}, \quad \sigma_{z2} = \frac{(1 - \alpha - \beta) Q}{l^2} I_{s2}",
            r"I_p, I_{s1}, I_{s2} = \sum n_p I \left( \frac{z}{l}, \frac{r}{l}, \frac{d}{l} \right) \text{, Mindlin stress of a load of 1 over } \frac{1}{l^2}",
            r"I_p \text{: load spread over the base; } I_{s1}, I_{s2} \text{: load on the surface of the shaft}",
        ],
    },
    "mechanical/C-1401": {
        "group": "foundation-concrete",
        "slug": "c-1401-concrete-steel-strength",
        "featured_case": "C-1401-V1",
        "guidance": (
            "Use this to get the strengths that all checks of a footing to the Chinese codes ask for. Pick "
            "the grade of the concrete and of the bars. The design values already contain the safety of the "
            "material. Strong bars need strong concrete, so a warning comes up when the two do not fit."
        ),
        "formulas_latex": [
            r"f_c, \; f_t, \; f_{tk} \text{ from the tables}",
            r"f_{ck} = 0.88 \alpha_{c1} \alpha_{c2} f_{cu}",
            r"E_c = \frac{10^5}{2.2 + 34.7 / f_{cu}}",
            r"\varepsilon_{cu} = 0.0033 - (f_{cu} - 50) \cdot 10^{-5} \le 0.0033",
            r"\xi_b = \frac{\beta_1}{1 + \frac{f_y}{E_s \varepsilon_{cu}}}",
            r"\text{C50 to C80: } \alpha_1 = 1.0 \ldots 0.94, \; \beta_1 = 0.80 \ldots 0.74, \; \beta_c = 1.0 \ldots 0.8",
        ],
    },
    "mechanical/C-1402": {
        "group": "foundation-concrete",
        "slug": "c-1402-strength-by-code",
        "featured_case": "C-1402-V1",
        "guidance": (
            "Use this to compare what four codes make of the same concrete and the same bars. Watch the "
            "strength you enter: Europe and America test cylinders, India and Hong Kong test cubes, and a "
            "cube gives the higher number. ACI keeps its safety factor for the whole section, so its "
            "strengths look higher."
        ),
        "formulas_latex": [
            r"\text{EN: } f_c = \eta \alpha_{cc} \frac{f_{ck}}{1.5}, \quad f_{yd} = \frac{f_{yk}}{1.15}, \quad E_c = 22000 \left( \frac{f_{ck} + 8}{10} \right)^{0.3}",
            r"\text{EN: } f_t = 0.30 f_{ck}^{2/3} \text{ up to C50}, \quad f_{ctd} = \frac{0.7 f_t}{1.5}",
            r"\text{ACI (psi): } f_c = 0.85 f_{ck}, \quad E_c = 57000 \sqrt{f_{ck}}, \quad f_t = 7.5 \sqrt{f_{ck}}",
            r"\text{IS 456: } f_c = 0.67 \frac{f_{ck}}{1.5}, \quad f_{yd} = 0.87 f_{yk}, \quad E_c = 5000 \sqrt{f_{ck}}",
            r"\text{Hong Kong: } f_c = 0.67 \frac{f_{ck}}{1.5}, \quad f_{yd} = 0.87 f_{yk}, \quad E_c = 3460 \sqrt{f_{ck}} + 3210",
            r"\xi_{lim}: 0.448 \text{ EN}, \; 0.75 \text{ of balanced ACI}, \; \frac{0.0035}{0.0055 + f_{yd} / E_s} \text{ IS}, \; 0.5, 0.4 \text{ or } 0.33 \text{ HK}",
        ],
    },
    "mechanical/C-1403": {
        "group": "foundation-concrete",
        "slug": "c-1403-bending-reinforcement",
        "featured_case": "C-1403-V1",
        "guidance": (
            "Use this to find the bars for a bending moment in a footing, a raft strip or a foundation beam. "
            "The concrete takes the pressure on one side and the steel the pull on the other. In thick slabs "
            "the smallest reinforcement often decides. If the moment is too large, a deeper section helps "
            "more than steel on both sides."
        ),
        "formulas_latex": [
            r"h_0 = h - a_s, \quad M_1 = \alpha_1 f_c b h_0^2 \xi_b (1 - 0.5 \xi_b)",
            r"M \le M_1: \; x = h_0 \left( 1 - \sqrt{1 - \frac{2 M}{\alpha_1 f_c b h_0^2}} \right)",
            r"M > M_1: \; x = \xi_b h_0, \quad A'_s = \frac{M - M_1}{f_y (h_0 - a'_s)}",
            r"A_M = \frac{\alpha_1 f_c b x}{f_y} + A'_s",
            r"A_{min} = \rho_{min} b h, \quad A_s = \max(A_M, A_{min})",
            r"\rho_{min}: 0.15 \, \% \text{ on the ground, else } \max \left( 0.15 \text{ or } 0.20, \; 45 \frac{f_t}{f_y} \right) \%",
        ],
    },
    "mechanical/C-1404": {
        "group": "foundation-concrete",
        "slug": "c-1404-bending-reinforcement-aci",
        "featured_case": "C-1404-V1",
        "guidance": (
            "Use this to find the bars of a footing or a beam to the American code of 1995, which is free to "
            "read. Take the load factors from the same edition. For a new project check the current edition, "
            "whose load factors and strain limits differ. In thick footings the smallest reinforcement often "
            "decides."
        ),
        "formulas_latex": [
            r"d = h - a_s, \quad a = \beta_1 x, \quad 0.65 \le \beta_1 \le 0.85",
            r"\xi_{lim} = 0.75 \frac{87000}{87000 + f_{yk}}",
            r"M_1 = 0.90 \cdot 0.85 f_{ck} b a \left( d - \frac{a}{2} \right), \quad x = \xi_{lim} d",
            r"M_u = 0.90 A_M f_{yk} \left( d - \frac{a}{2} \right), \quad a = \frac{A_M f_{yk}}{0.85 f_{ck} b}",
            r"M_u > M_1: \; A'_s = \frac{M_u - M_1}{0.90 (\sigma'_s - 0.85 f_{ck}) (d - a'_s)}",
            r"A_{min} \text{ slab: } 0.0020 b h, \; \text{ from Grade 60 on } 0.0018 \frac{60000}{f_{yk}} b h \ge 0.0014 b h",
            r"A_{min} \text{ beam: } \frac{\max(3 \sqrt{f_{ck}}, 200)}{f_{yk}} b d \text{, or } \frac{4}{3} A_M",
        ],
    },
    "mechanical/C-1405": {
        "group": "foundation-concrete",
        "slug": "c-1405-bending-reinforcement-codes",
        "featured_case": "C-1405-V1",
        "guidance": (
            "Use this to find the bars of a footing strip or a beam to the European, the Indian or the Hong "
            "Kong code. The idea is the same in all three: the concrete presses at the top, the steel pulls "
            "at the bottom. The codes differ in the shape of the pressure, in the safety factors and in the "
            "smallest steel area."
        ),
        "formulas_latex": [
            r"M \le M_1: \; M = f b x (d - g x), \quad z = d - g x, \quad A_M = \frac{M}{f_{yd} z}",
            r"\text{EN: } f = \eta \lambda \alpha_{cc} \frac{f_{ck}}{1.5}, \quad g = \frac{\lambda}{2}, \quad \xi_{lim} = 0.448 \text{ up to C50}",
            r"\text{IS 456: } f = 0.36 f_{ck}, \quad g = 0.42, \quad \xi_{lim} = \frac{0.0035}{0.0055 + f_{yd} / E_s}",
            r"\text{Hong Kong: } f = 0.45 f_{ck} k, \quad g = \frac{k}{2}, \quad z \le 0.95 d, \quad M_1 = K' f_{ck} b d^2",
            r"M > M_1: \; A'_s = \frac{M - M_1}{\sigma'_s (d - a'_s)}",
            r"A_{min}: \; \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013 \right) b d \text{ EN}, \quad 0.0013 \text{ or } 0.0024 \, \alpha_{min} b h \text{ HK}",
            r"A_{min} \text{ IS 456: } 0.0012 \text{ or } 0.0015 \, b h \text{ slab}, \quad \frac{0.85}{f_{yk}} b d \text{ beam}",
        ],
    },
    "mechanical/C-1406": {
        "group": "foundation-concrete",
        "slug": "c-1406-slab-shear-capacity",
        "featured_case": "C-1406-V1",
        "guidance": (
            "Use this to see whether a slab or a raft is thick enough in shear, since such slabs normally "
            "have no stirrups. Thick slabs carry less per millimetre than thin ones, which the depth factor "
            "covers. If the slab is too thin, take the depth from the result and add the cover."
        ),
        "formulas_latex": [
            r"\beta_h = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
            r"V_u = 0.7 \beta_h f_t b h_0",
            r"\eta = \frac{V}{V_u}",
            r"h_v: \; V_u(h_v) = V",
        ],
    },
    "mechanical/C-1407": {
        "group": "foundation-concrete",
        "slug": "c-1407-slab-shear-codes",
        "featured_case": "C-1407-V1",
        "guidance": (
            "Use this for the shear across the whole width of a footing or a slab, at the distance of one "
            "effective depth from the column. Footings rarely get stirrups, so the concrete must do it alone. "
            "More bending steel helps in all codes except the old American one. If the slab fails, make it "
            "thicker."
        ),
        "formulas_latex": [
            r"V_c = v_c b d, \quad v = \frac{V}{b d}, \quad \eta = \frac{v}{v_c}",
            r"\text{EN: } v_c = 0.12 k (\rho_l f_{ck})^{1/3} \ge 0.035 k^{1.5} \sqrt{f_{ck}}, \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"\text{ACI (psi): } v_c = 0.85 \cdot 2 \sqrt{f_{ck}}",
            r"\text{Hong Kong: } v_c = \frac{0.79}{1.25} \rho_l^{1/3} \left( \frac{400}{d} \right)^{1/4} \left( \frac{f_{ck}}{25} \right)^{1/3}",
            r"\text{IS 456: } v_c = k \frac{0.85 \sqrt{0.8 f_{ck}} (\sqrt{1 + 5 \beta} - 1)}{6 \beta}, \quad \beta = \frac{0.8 f_{ck}}{6.89 \rho_l} \ge 1",
            r"\text{IS 456: } k = 1.6 - 0.002 h, \quad 1.0 \le k \le 1.3",
        ],
    },
    "mechanical/C-1408": {
        "group": "foundation-concrete",
        "slug": "c-1408-local-concrete-pressure",
        "featured_case": "C-1408-V1",
        "guidance": (
            "Use this below a column, a base plate or a jack, where a small area gets a large load. The "
            "concrete around it holds the loaded part together, so it carries more than in a column. The gain "
            "is lost at an edge or a corner. A mesh or spiral below the plate adds strength up to a limit."
        ),
        "formulas_latex": [
            r"A_b = (a + 2 \min(a, b, c_a)) (b + 2 \min(a, b, c_b))",
            r"\text{circle: } A_b = \frac{\pi}{4} (a + 2 \min(a, c_a, c_b))^2, \quad \beta_l = \sqrt{\frac{A_b}{A_l}}",
            r"\text{no steel: } F_u = \omega \beta_l \cdot 0.85 f_c A_l",
            r"\text{steel: } F_u = 0.9 (\beta_c \beta_l f_c + 2 \alpha \rho_v \beta_{cor} f_y) A_l \le F_{max}",
            r"F_{max} = 1.35 \beta_c \beta_l f_c A_l",
            r"\rho_v = \frac{(n_1 l_1 + n_2 l_2) \pi d^2 / 4}{l_1 l_2 s} \text{ mesh}, \quad \frac{\pi d^2}{l_1 s} \text{ spiral}",
        ],
    },
    "mechanical/C-1409": {
        "group": "foundation-concrete",
        "slug": "c-1409-concrete-bearing-codes",
        "featured_case": "C-1409-V1",
        "guidance": (
            "Use this where a column stands on a footing or a base plate on a pedestal. The footing is wider "
            "than the column, and the concrete around the loaded part holds it together. Eurocode 2 allows up "
            "to three times the plain strength, ACI and IS 456 twice. Near an edge the gain is lost."
        ),
        "formulas_latex": [
            r"F_u = \beta f_b A_1, \quad \beta = \sqrt{\frac{A_2}{A_1}}, \quad \eta = \frac{F}{F_u}",
            r"\text{EN: } f_b = \alpha_{cc} \frac{f_{ck}}{1.5}, \quad \beta \le 3, \quad A_2 = s^2 A_1",
            r"s = \min \left( 1 + \frac{2 c_a}{a}, \; 1 + \frac{2 c_b}{b}, \; 1 + \frac{h}{\max(a, b)}, \; 3 \right)",
            r"\text{ACI: } f_b = 0.70 \cdot 0.85 f_{ck}, \quad \text{IS 456: } f_b = 0.45 f_{ck}, \quad \beta \le 2",
            r"A_2 = (a + 2 e) (b + 2 e), \quad e = \min(c_a, c_b, 2 h)",
        ],
    },
    "mechanical/C-1410": {
        "group": "foundation-concrete",
        "slug": "c-1410-plain-concrete-section",
        "featured_case": "C-1410-V1",
        "guidance": (
            "Use this for blocks, thick footings and walls without steel bars. Plain concrete is strong when "
            "pressed and weak when bent. Keep the force close to the middle of the section."
        ),
        "formulas_latex": [
            r"\text{GB: } N_u = \varphi \cdot 0.85 f_c b (h - 2 e_0), \quad e_0 = \frac{M}{N} \le 0.45 h",
            r"\text{GB: } M_u = \frac{\gamma \cdot 0.55 f_t b h^2}{6}, \quad \gamma = 1.55 \left( 0.7 + \frac{120}{h} \right) \text{, } h \text{ from 400 to 1600 mm}",
            r"\text{GB, } e_0 \ge 0.225 h: N_{cr} = \frac{\varphi \gamma \cdot 0.55 f_t b h}{6 e_0 / h - 1}",
            r"\text{ACI: } M_u = 0.65 \cdot 5 \sqrt{f_c'} \frac{b h^2}{6}, \quad V_u = 0.65 \cdot \frac{4}{3} \sqrt{f_c'} b h \text{ (psi)}",
            r"\text{ACI: } N_u = 0.65 \cdot 0.60 f_c' \left( 1 - \left( \frac{l_0}{32 h} \right)^2 \right) b h",
            r"\text{ACI: } \eta = \max \left( \frac{N}{N_u} + \frac{M}{0.65 \cdot 0.85 f_c' S}, \frac{M / S - N / (b h)}{f_{ct}}, \frac{V}{V_u} \right)",
            r"\text{EN: } f_{cc} = \frac{0.8 f_{ck}}{1.5}, \quad f_{ct} = \frac{0.8 f_{ctk,0.05}}{1.5}, \quad N_u = f_{cc} b (h - 2 e_0)",
            r"\text{EN: } V_u = \sqrt{f_{ct}^2 + \sigma f_{ct} - \frac{(\sigma - \sigma_{lim})^2}{4}} \frac{b (h - 2 e_0)}{1.5}, \quad \sigma_{lim} = f_{cc} - 2 \sqrt{f_{ct} (f_{ct} + f_{cc})}",
        ],
    },
    "mechanical/C-1411": {
        "group": "foundation-concrete",
        "slug": "c-1411-anchorage-lap-length",
        "featured_case": "C-1411-V1",
        "guidance": (
            "Use this to find how far a bar must reach into the concrete before it can carry its full force, "
            "and how long two bars must overlap. Strong concrete makes the length shorter, strong steel "
            "longer. If a footing is too shallow for a straight bar, a hook needs only 60 % of the length. "
            "Lap few bars at the same place."
        ),
        "formulas_latex": [
            r"l_{ab} = \alpha \frac{f_y}{f_t} d, \quad \alpha = 0.14 \text{ ribbed}, \; 0.16 \text{ plain}",
            r"\zeta_a = 1.10 \cdot 1.25 \cdot 1.10 \cdot \text{cover} \cdot r_s \ge 0.6 \text{ (factors that apply)}",
            r"\text{cover: } 0.8 \text{ at } 3 d \text{ to } 0.7 \text{ from } 5 d",
            r"l_a = \zeta_a l_{ab} \ge 200 \text{ mm}, \quad l_h = 0.6 l_{ab}, \quad l_{ac} = 0.7 l_a",
            r"\zeta_l = 1.2, \; 1.4, \; 1.6 \text{ for } p_l = 25, \; 50, \; 100 \, \%",
            r"l_l = \zeta_l l_a \ge 300 \text{ mm}, \quad l_{lc} = 0.7 l_l \ge 200 \text{ mm}, \quad l_z = 1.3 l_l",
        ],
    },
    "mechanical/C-1412": {
        "group": "foundation-concrete",
        "slug": "c-1412-anchorage-lap-codes",
        "featured_case": "C-1412-V1",
        "guidance": (
            "Use this to find how far a ribbed bar must reach into the concrete, and how long two bars must "
            "overlap, to four codes. Give the cover and the distance between the bars: with enough concrete "
            "around them, Eurocode 2 and ACI allow shorter lengths. Bars at the top of a deep pour hold less "
            "well."
        ),
        "formulas_latex": [
            r"\text{EN, IS 456, Hong Kong: } l_r = \frac{\varphi}{4} \frac{\sigma_s}{f_{bd}}",
            r"\text{EN: } f_{bd} = 2.25 \eta_1 \eta_2 f_{ctd}, \quad l_b = \alpha_2 l_r, \quad l_0 = \alpha_2 \alpha_6 l_r",
            r"\text{EN: } \alpha_2 = 1 - 0.15 \frac{c_d - \varphi}{\varphi}, \quad c_d = \min \left( c, \frac{a}{2} \right), \quad \alpha_6 = \sqrt{\frac{\rho_1}{25}}",
            r"\text{ACI (psi): } l_r = \frac{3}{40} \frac{f_{yk}}{\sqrt{f_{ck}}} \frac{\alpha \beta \gamma}{(c + K) / \varphi} \varphi, \quad l_0 = 1.0 \text{ or } 1.3 \, l_r",
            r"\text{ACI (psi): } l_h = 1200 \frac{\varphi}{\sqrt{f_{ck}}} \frac{f_{yk}}{60000} r_s",
            r"\text{IS 456: } f_{bd} = 1.6 \tau_{bd}, \quad \sigma_s = 0.87 f_{yk} r_s, \quad l_0 = \alpha_6 \max(l_b, 30 \varphi)",
            r"\text{Hong Kong: } f_{bd} = 0.50 \sqrt{f_{ck}}, \quad \sigma_s = 0.87 f_{yk}, \quad l_0 = \alpha_6 l_b",
        ],
    },
    "mechanical/C-1413": {
        "group": "foundation-concrete",
        "slug": "c-1413-footing-minimum-steel",
        "featured_case": "C-1413-V1",
        "guidance": (
            "Use this to find the least steel in a footing and the largest distance between its bars. Every "
            "code has its own rules, and in thick footings they often decide. Give a bar size and you also "
            "get the spacing."
        ),
        "formulas_latex": [
            r"\text{GB: } A_{min} = 0.0015 b h, \quad s_{max} = 200, \; s_{max2} = 300, \; \varphi_{min} = 10 \text{ mm}, \; r_2 = 15 \%",
            r"\text{EN: } A_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013 \right) b d, \quad s_{max} = \min(3 h, 400 \text{ mm})",
            r"\text{ACI: } A_{min} = 0.0018 b h \text{ (414 MPa)}, \; 0.0020 b h \text{ (weaker)}, \quad s_{max} = \min(3 h, 18 \text{ in})",
            r"\text{IS: } A_{min} = 0.0012 b h \text{, plain bars } 0.0015 b h, \quad s_{max} = \min(3 d, 300 \text{ mm})",
            r"\text{HK: } A_{min} = 0.0013 b h \text{ (500)}, \; 0.0024 b h \text{ (250), times } \frac{40 f_{ck}^{2/3}}{f_{yk}} \ge 1",
            r"s_{max2} = 3.5 h, 450 \text{ mm (EN, HK)}; \; 5 h, 18 \text{ in (ACI)}; \; 5 d, 450 \text{ mm (IS)}",
            r"s = \min \left( \frac{1000 \pi \varphi^2}{4 \max(A_m, A_{min})}, s_{max} \right)",
        ],
    },
    "mechanical/C-1414": {
        "group": "foundation-concrete",
        "slug": "c-1414-concrete-crack-width",
        "featured_case": "C-1414-V1",
        "guidance": (
            "Use this to check that cracks in a footing, raft or wall stay narrow enough. Wide cracks let "
            "water reach the steel, and it rusts. Take the load of normal use, not the factored one."
        ),
        "formulas_latex": [
            r"w_{max} = \alpha_{cr} \psi \frac{\sigma_{sq}}{E_s} \left( 1.9 c_s + \frac{0.08 d}{\nu_i \rho_{te}} \right)",
            r"\psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma_{sq}}, \quad 0.2 \le \psi \le 1",
            r"\rho_{te} = \frac{A_s}{A_{te}} \ge 0.01, \quad A_{te} = 0.5 b h \text{, in axial tension } b h",
            r"\text{bending: } \sigma_{sq} = \frac{M_q}{0.87 h_0 A_s} \text{; tension: } \sigma_{sq} = \frac{N_q}{A_s}",
            r"\text{eccentric tension: } \sigma_{sq} = \frac{N_q (e_0 + h/2 - a_s)}{A_s (h_0 - a_s)}",
            r"\text{eccentric compression: } \sigma_{sq} = \frac{N_q (e - z)}{A_s z}, \quad e = \eta_s e_0 + \frac{h}{2} - a_s",
            r"z = \left[ 0.87 - 0.12 \left( \frac{h_0}{e} \right)^2 \right] h_0, \quad \eta_s = 1 + \frac{(l_0 / h)^2}{4000 e_0 / h_0}",
            r"\alpha_{cr} = 1.9 \text{ bending and compression, } 2.4 \text{ eccentric tension, } 2.7 \text{ tension}",
        ],
    },
    "mechanical/C-1415": {
        "group": "foundation-concrete",
        "slug": "c-1415-slab-crack-width",
        "featured_case": "C-1415-V1",
        "guidance": (
            "Use this for a slab, raft or footing in bending by a European, Hong Kong or Indian code. Bars "
            "that lie close together and near the surface keep the cracks narrow. Take the moment of normal "
            "use."
        ),
        "formulas_latex": [
            r"\frac{b x^2}{2} = \alpha_e A_s (d - x), \quad \sigma_s = \frac{M}{A_s (d - x/3)}, \quad d = h - c - \frac{\varphi}{2}",
            r"\text{EN 1992: } w_k = s_r \varepsilon_m, \quad s_r = 3.4 c + \frac{0.425 k_1 k_2 \varphi}{\rho_p}",
            r"\text{EN 1992: } \varepsilon_m = \frac{\sigma_s - k_t f_{ctm} (1 + \alpha_e \rho_p) / \rho_p}{E_s} \ge \frac{0.6 \sigma_s}{E_s}",
            r"\text{EN 1992: } \rho_p = \frac{A_s}{b \min[2.5 (h - d), (h - x)/3, h/2]}",
            r"\text{Hong Kong, IS 456: } w_k = \frac{3 a_{cr} \varepsilon_m}{1 + 2 (a_{cr} - c) / (h - x)}",
            r"\text{Hong Kong, IS 456: } \varepsilon_m = \left[ \frac{\sigma_s}{E_s} - \frac{b (h - x)}{3 E_s A_s} \right] \frac{h - x}{d - x}",
            r"a_{cr} = \sqrt{\left( \frac{s}{2} \right)^2 + \left( c + \frac{\varphi}{2} \right)^2} - \frac{\varphi}{2}",
        ],
    },
    "mechanical/C-1416": {
        "group": "foundation-concrete",
        "slug": "c-1416-concrete-cover-durability",
        "featured_case": "C-1416-V1",
        "guidance": (
            "Use this to choose the concrete cover and the lowest strength of the concrete. Bars rust when "
            "the cover is too thin or the concrete too weak for the place. Pick the code, the exposure and "
            "the kind of member."
        ),
        "formulas_latex": [
            r"\text{GB: } c = \max(c_{dur}, \varphi) \text{; footing } \ge 40 \text{ mm on blinding, } 70 \text{ mm on soil}",
            r"\text{GB: } c_{dur} = \text{table value, } +5 \text{ mm up to C25, } \times 1.4 \text{ for 100 years}",
            r"\text{EN: } c = \max(c_{dur}, \varphi, 10 \text{ mm}) + c_{dev} \text{, } \ge 40 \text{ mm on blinding, } 75 \text{ mm on soil}",
            r"\text{EN: } \varphi + 5 \text{ mm if } d_g > 32 \text{ mm; } c_{dur} \text{ from Table 4.4N by exposure and } S",
            r"\text{EN: } S = 4 \text{, } +2 \text{ for 100 years, } -1 \text{ each for strength, slab, quality}",
            r"\text{IS: } c = \max(c_{dur}, \varphi) \text{; footing } \ge 50 \text{ mm, column } \ge 40 \text{ mm}",
            r"c_r = c_g - c",
        ],
    },
    "mechanical/C-1417": {
        "group": "foundation-concrete",
        "slug": "c-1417-chemical-attack-concrete",
        "featured_case": "C-1417-V1",
        "guidance": (
            "Use this when a laboratory has tested the ground water or the soil on your site. Salts and acids "
            "slowly eat concrete and steel. The result tells you how strong the attack is under two Chinese "
            "standards."
        ),
        "formulas_latex": [
            r"K_V = \text{highest class of SO}_4 \text{, Mg, pH and CO}_2",
            r"K_V \text{ one lower, not below V-C: always under water, or tight ground}",
            r"K_V \text{ one higher: two substances in the same highest class}",
            r"K_{IV} \text{ from the chloride; under water IV-C}",
            r"G_c, G_s = \text{highest grade of the tables of GB 50021}",
            r"\text{sulfate limits of } G_c \text{: } \times 1.3 \text{ under water (site 1, 2), } \times 1.5 \text{ for soil}",
        ],
    },
    "mechanical/C-1418": {
        "group": "foundation-concrete",
        "slug": "c-1418-concrete-section-fatigue",
        "featured_case": "C-1418-V1",
        "guidance": (
            "Use this for footings of wind turbines, crane tracks and machines, where the load changes many "
            "times. Steel and concrete can break under many small loads that they would carry once. The check "
            "compares the change of stress with the limits of the code."
        ),
        "formulas_latex": [
            r"\frac{b x_0^2}{2} + \alpha_E A_{s2} (x_0 - a_{s2}) = \alpha_E A_s (h_0 - x_0), \quad \alpha_E = \frac{E_s}{E_{cf}}",
            r"I_0 = \frac{b x_0^3}{3} + \alpha_E A_{s2} (x_0 - a_{s2})^2 + \alpha_E A_s (h_0 - x_0)^2",
            r"\sigma_c = \frac{M_{max} x_0}{I_0} \le f_{cf} = \gamma_\rho f_c",
            r"\Delta \sigma_s = \frac{\alpha_E (M_{max} - M_{min}) (h_0 - x_0)}{I_0} \le \Delta f_y",
            r"\tau_f = \frac{V_{max}}{b z_0} \le 0.6 f_{tf}, \quad z_0 = h_0 - \frac{x_0}{3}",
            r"\text{else } \Delta \sigma_v = \frac{(\Delta V - 0.1 \eta_V f_{tf} b h_0) s_v}{A_{sv} z_0} \le \Delta f_v, \quad \eta_V = \frac{\Delta V}{V_{max}}",
        ],
    },
    "mechanical/C-2001": {
        "group": "foundation-bearing",
        "slug": "c-2001-rectangular-base-pressure",
        "featured_case": "C-2001-V1",
        "guidance": (
            "Use this first for a footing below a column: it turns the load and the moment into the soil "
            "pressure. When the resultant leaves the middle third, one edge lifts off and the pressure at the "
            "other edge grows fast. Take the moment at the underside of the footing, with the horizontal "
            "force times the footing height."
        ),
        "formulas_latex": [
            r"p_k = \frac{N_k}{A}, \quad N_k = F_k + G_k, \quad A = b l",
            r"e = \frac{M_k}{N_k}, \quad W = \frac{l b^2}{6}",
            r"e \le \frac{b}{6}: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > \frac{b}{6}: \; p_{kmax} = \frac{2 N_k}{3 l a}, \quad a = \frac{b}{2} - e, \quad b_c = 3 a, \quad p_{kmin} = 0",
        ],
    },
    "mechanical/C-2003": {
        "group": "foundation-bearing",
        "slug": "c-2003-round-base-pressure",
        "featured_case": "C-2003-V1",
        "guidance": (
            "Use this for the round footing of a tower, a mast or a silo. The whole base stays in contact up "
            "to an eccentricity of one eighth of the diameter. Beyond that the calculation finds the contact "
            "edge, so no table is needed."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad r_1 = \frac{d}{2}, \quad A = \pi r_1^2, \quad W = \frac{\pi r_1^3}{4}",
            r"e = \frac{M_k}{N_k}, \quad e_0 = \frac{W}{A} = \frac{d}{8}, \quad p_k = \frac{N_k}{A}",
            r"e \le e_0: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > e_0: \; p_{kmax} = \frac{N_k}{\xi r_1^2}, \quad p_{kmin} = 0, \quad \xi \text{ and } a_c \text{ from equilibrium}",
        ],
    },
    "mechanical/C-2004": {
        "group": "foundation-bearing",
        "slug": "c-2004-ring-base-pressure",
        "featured_case": "C-2004-V1",
        "guidance": (
            "Use this for the ring footing of a chimney or a cooling tower. A ring stays in full contact "
            "longer than a solid base of the same size, because its area lies far from the middle. Make the "
            "inner diameter smaller when the mean pressure decides."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad r_1 = \frac{d_1}{2}, \quad r_2 = \frac{d_2}{2}, \quad A = \pi (r_1^2 - r_2^2), \quad W = \frac{\pi (r_1^4 - r_2^4)}{4 r_1}",
            r"e = \frac{M_k}{N_k}, \quad e_0 = \frac{W}{A} = \frac{r_1^2 + r_2^2}{4 r_1}, \quad p_k = \frac{N_k}{A}",
            r"e \le e_0: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > e_0: \; p_{kmax} = \frac{N_k}{\xi r_1^2}, \quad p_{kmin} = 0, \quad \xi \text{ and } a_c \text{ from equilibrium}",
        ],
    },
    "mechanical/C-2005": {
        "group": "foundation-bearing",
        "slug": "c-2005-octagonal-base-pressure",
        "featured_case": "C-2005-V1",
        "guidance": (
            "Use this for the footing of a process tower, which is often eight-sided because the formwork is "
            "simpler than for a circle. Wind can come from any side, so look at the corner and at the flat "
            "side. When much of the base lifts off, the two results change places."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad A = 0.8284 b^2, \quad I = 0.05474 b^4",
            r"c = \frac{b}{2} \text{ for a side}, \quad c = 0.5412 b \text{ for a corner}, \quad W = \frac{I}{c}",
            r"e = \frac{M_k}{N_k}, \quad e_0 = \frac{W}{A}, \quad p_k = \frac{N_k}{A}",
            r"e \le e_0: \; p_{kmax} = p_k + \frac{M_k}{W}, \quad p_{kmin} = p_k - \frac{M_k}{W}",
            r"e > e_0: \; p_{kmin} = 0, \quad p_{kmax} \text{ and } a_c \text{ from equilibrium}",
        ],
    },
    "mechanical/C-2007": {
        "group": "foundation-bearing",
        "slug": "c-2007-effective-footing-area",
        "featured_case": "C-2007-V1",
        "guidance": (
            "Use this before a bearing capacity or settlement calculation when the load is off the centre. "
            "The footing then counts as a smaller one with an even pressure. Do not design the concrete with "
            "this pressure, because the real one is larger at the edge."
        ),
        "formulas_latex": [
            r"e_B = \frac{M_B}{N}, \quad e_L = \frac{M_L}{N}",
            r"B' = B_f - 2 e_B, \quad L' = L_f - 2 e_L, \quad A' = B' L'",
            r"q_{eu} = \frac{N}{A'}",
            r"\eta = \frac{\max(e_B / B_f, e_L / L_f)}{k}, \quad k = \frac{1}{6} \text{ on soil}, \quad \frac{1}{4} \text{ on rock}",
        ],
    },
    "mechanical/C-2008": {
        "group": "foundation-bearing",
        "slug": "c-2008-strip-base-pressure",
        "featured_case": "C-2008-V1",
        "guidance": (
            "Use this for a footing below a wall, one metre at a time. A wall that stands off the middle of "
            "its footing, as at a plot boundary, brings a moment of its own. Move the footing so that the "
            "resultant passes near its middle, and the soil pressure gets even."
        ),
        "formulas_latex": [
            r"N_k = F_k + G_k, \quad M_k = M_0 + F_k e_w + H_k h_H, \quad e = \frac{M_k}{N_k}",
            r"p_k = \frac{N_k}{b}",
            r"|e| \le \frac{b}{6}: \; p_{kmax} = p_k + \frac{6 |M_k|}{b^2}, \quad p_{kmin} = p_k - \frac{6 |M_k|}{b^2}",
            r"|e| > \frac{b}{6}: \; p_{kmax} = \frac{2 N_k}{3 a}, \quad a = \frac{b}{2} - |e|, \quad b_c = 3 a, \quad p_{kmin} = 0",
        ],
    },
    "mechanical/C-2009": {
        "group": "foundation-bearing",
        "slug": "c-2009-base-lift-off-limit",
        "featured_case": "C-2009-V1",
        "guidance": (
            "Use this after the soil pressure is known and one edge has lifted off. How much may lift off "
            "depends on the structure and on the load case. A tower with guests has to stay in full contact, "
            "a lattice mast may lose a quarter of its base."
        ),
        "formulas_latex": [
            r"\kappa_0 = 100 \, \% - \kappa",
            r"\kappa_T = 0, \; 15 \, \% \text{ or } 25 \, \% \text{ by structure and load case}",
            r"\kappa_{min} = 100 \, \% - \kappa_T, \quad \Delta \kappa = \kappa_T - \kappa_0",
        ],
    },
    "mechanical/C-2101": {
        "group": "foundation-bearing",
        "slug": "c-2101-corrected-bearing-capacity",
        "featured_case": "C-2101-V1",
        "guidance": (
            "Use this with the bearing capacity from the soil report, which holds for a small plate at the "
            "surface. A real footing is wider and deeper, and both help. Soft clay and fill gain only from "
            "the depth. Ask whether the value in the report already contains the depth before you add it."
        ),
        "formulas_latex": [
            r"f_a = f_{ak} + \Delta f_b + \Delta f_d",
            r"\Delta f_b = \eta_b \gamma (b_1 - 3), \quad b_1 = \min(\max(b, 3 \text{ m}), 6 \text{ m})",
            r"\Delta f_d = \eta_d \gamma_m (d - 0.5), \quad 0 \text{ for } d < 0.5 \text{ m}",
        ],
    },
    "mechanical/C-2102": {
        "group": "foundation-bearing",
        "slug": "c-2102-capacity-from-shear-strength",
        "featured_case": "C-2102-V1",
        "guidance": (
            "Use this when the soil report gives friction angle and cohesion but no bearing capacity. It "
            "allows a small plastic zone below the edges of the footing. The load has to be nearly centred. "
            "For friction angles above 22° enter the factor for the width from the table of the code, "
            "otherwise the result is low."
        ),
        "formulas_latex": [
            r"f_a = f_b + f_d + f_c = M_b \gamma b_1 + M_d \gamma_m d + M_c c_k",
            r"k = \frac{\pi}{\cot \varphi_k + \varphi_k - \pi / 2}, \quad M_b = \frac{k}{4}, \quad M_d = 1 + k, \quad M_c = k \cot \varphi_k",
            r"\varphi_k = 0: \; M_b = 0, \quad M_d = 1, \quad M_c = \pi",
            r"b_1 = \min(b, 6 \text{ m}), \text{ for sand not below } 3 \text{ m}; \quad e \le 0.033 b",
        ],
    },
    "mechanical/C-2103": {
        "group": "foundation-bearing",
        "slug": "c-2103-rock-bearing-capacity",
        "featured_case": "C-2103-V2",
        "guidance": (
            "Use this for a footing on rock when only samples were tested in the laboratory. The joints make "
            "the rock mass weaker than a sample, so a reduction factor counts. Without local experience take "
            "the lower end of its range. Enter the single tests to get the characteristic strength with them."
        ),
        "formulas_latex": [
            r"f_a = \psi_r f_{rk}",
            r"\psi_r = 0.5 \text{ intact}, \quad 0.2 \text{ to } 0.5 \text{ fairly intact}, \quad 0.1 \text{ to } 0.2 \text{ fairly broken}",
            r"f_{rk} = \psi f_m, \quad \psi = 1 - \left( \frac{1.704}{\sqrt{n}} + \frac{4.678}{n^2} \right) \delta",
        ],
    },
    "mechanical/C-2104": {
        "group": "foundation-bearing",
        "slug": "c-2104-soil-pressure-check",
        "featured_case": "C-2104-V1",
        "guidance": (
            "Use this after the soil pressure and the bearing capacity are known. Two limits hold together: "
            "the mean pressure must stay below the bearing capacity, and the pressure at the edge below 1.2 "
            "times this value. The needed capacity tells you what the soil report has to confirm."
        ),
        "formulas_latex": [
            r"\eta_1 = \frac{p_k}{f_a}",
            r"\eta_2 = \frac{p_{kmax}}{p_{lim}}, \quad p_{lim} = 1.2 f_a",
            r"\eta = \max(\eta_1, \eta_2), \quad f_{req} = \max \left( p_k, \frac{p_{kmax}}{1.2} \right)",
        ],
    },
    "mechanical/C-2105": {
        "group": "foundation-bearing",
        "slug": "c-2105-weak-layer-check",
        "featured_case": "C-2105-V1",
        "guidance": (
            "Use this when a soft layer lies under the good soil on which the footing stands. The load "
            "spreads on its way down, and more so when the upper layer is much stiffer. A shallower footing "
            "keeps more good soil between the base and the weak layer, which often helps more than a wider "
            "one."
        ),
        "formulas_latex": [
            r"p_t = p_z + p_{cz}, \quad \eta = \frac{p_t}{f_{az}}",
            r"\text{strip: } p_z = \frac{b (p_k - p_c)}{b_z}, \quad b_z = b + 2 z \tan \theta",
            r"\text{rectangle: } p_z = \frac{l b (p_k - p_c)}{b_z (l + 2 z \tan \theta)}",
            r"f_{az} = f_{ak} + \eta_d \gamma_m (d + z - 0.5), \quad \gamma_m = \frac{p_{cz}}{d + z}",
            r"\theta = 0 \text{ for } \frac{z}{b} < 0.25, \text{ then from } \alpha_E \text{ and } \frac{z}{b}, \text{ constant for } \frac{z}{b} > 0.5",
        ],
    },
    "mechanical/C-2108": {
        "group": "foundation-bearing",
        "slug": "c-2108-ultimate-capacity-jgjt72",
        "featured_case": "C-2108-V1",
        "guidance": (
            "Use this for the raft or box foundation of a tall building in China when you know the strength "
            "of the soil. It gives the load at which the ground would break and divides it by a safety "
            "factor. Depth and width are already in the result."
        ),
        "formulas_latex": [
            r"f_u = f_1 + f_2 + f_3, \quad f_{ak} = \frac{f_u}{K}",
            r"f_1 = 0.5 N_\gamma \zeta_\gamma b \gamma, \quad b \le 6 \text{ m}",
            r"f_2 = N_q \zeta_q \gamma_0 d, \quad f_3 = N_c \zeta_c c_k",
            r"N_q = e^{\pi \tan \varphi_k} \tan^2 \left( 45^\circ + \frac{\varphi_k}{2} \right)",
            r"N_c = (N_q - 1) \cot \varphi_k, \quad N_\gamma = 2 (N_q + 1) \tan \varphi_k \text{; } \varphi_k = 0: N_c = 5.14",
            r"\zeta_\gamma = 1 - 0.4 \frac{b}{l}, \quad \zeta_q = 1 + \frac{b}{l} \tan \varphi_k, \quad \zeta_c = 1 + \frac{b}{l} \frac{N_q}{N_c}",
        ],
    },
    "mechanical/C-2201": {
        "group": "foundation-bearing",
        "slug": "c-2201-terzaghi-bearing-capacity",
        "featured_case": "C-2201-V1",
        "guidance": (
            "Use this when friction angle and cohesion are known and you want to see how far the footing is "
            "from failure. Three parts add up: cohesion, the soil beside the footing and the soil below it. "
            "In sand the capacity grows with width and depth, in clay hardly at all. Check the settlement as "
            "well, because it often decides."
        ),
        "formulas_latex": [
            r"N_q = e^{\pi \tan \varphi} \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"N_c = \frac{N_q - 1}{\tan \varphi}, \quad 2 + \pi \text{ for } \varphi = 0; \quad N_\gamma = 2 (N_q + 1) \tan \varphi",
            r"q_1 = c N_c s_c b_c, \quad q_2 = \gamma_a D_f N_q C_{wq} s_q b_q d_q",
            r"q_3 = 0.5 \gamma B_f N_\gamma C_{w\gamma} s_\gamma b_q, \quad q_{ult} = q_1 + q_2 + q_3",
            r"s_c = 1 + \frac{B_f}{L_f} \frac{N_q}{N_c}, \quad s_q = 1 + \frac{B_f}{L_f} \tan \varphi, \quad s_\gamma = 1 - 0.4 \frac{B_f}{L_f}",
            r"\varphi = 0: \; s_c = 1 + \frac{B_f}{5 L_f}, \quad s_q = s_\gamma = 1",
            r"b_q = (1 - 0.017 \alpha \tan \varphi)^2, \quad b_c = b_q - \frac{1 - b_q}{N_c \tan \varphi}",
            r"\varphi = 0: \; b_q = 1, \quad b_c = 1 - \frac{\alpha}{147.3}",
            r"\text{local shear: } 0.67 c, \quad 0.67 \tan \varphi",
            r"q_{all} = \frac{q_{ult}}{F_S}, \quad q_{net} \text{ with } N_q - 1 \text{ in place of } N_q",
        ],
    },
    "mechanical/C-2202": {
        "group": "foundation-bearing",
        "slug": "c-2202-meyerhof-bearing-capacity",
        "featured_case": "C-2202-V1",
        "guidance": (
            "Use this for a footing with a load that is upright or leans a little. The capacity comes from "
            "three parts: the cohesion, the soil beside the footing and the soil below it. For a load off the "
            "centre enter the effective sides from mechanical/C-2007. The answer covers only the failure of "
            "the ground, so check the settlement too."
        ),
        "formulas_latex": [
            r"q_1 = c N_c s_c d_c i_c, \quad q_2 = \sigma_D N_q s_q d_q i_c",
            r"q_3 = 0.5 \gamma_m B N_\gamma s_q d_q i_\gamma, \quad q_{ult} = q_1 + q_2 + q_3",
            r"N_q = K_p e^{\pi \tan \varphi}, \quad K_p = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"N_c = \frac{N_q - 1}{\tan \varphi}, \; 2 + \pi \text{ for } \varphi = 0, \quad N_\gamma = (N_q - 1) \tan(1.4 \varphi)",
            r"s_c = 1 + 0.2 K_p \frac{B}{L}, \quad d_c = 1 + 0.2 \sqrt{K_p} \frac{D_f}{B_d}",
            r"\varphi > 10^\circ: \; s_q = 1 + 0.1 K_p \frac{B}{L}, \quad d_q = 1 + 0.1 \sqrt{K_p} \frac{D_f}{B_d}, \text{ else } 1",
            r"i_c = \left( 1 - \frac{\theta}{90^\circ} \right)^2, \quad i_\gamma = \left( 1 - \frac{\theta}{\varphi} \right)^2",
            r"\sigma_D = \gamma D_f \text{, less } \gamma_w \text{ below the water table}",
            r"\gamma_m = \gamma - \gamma_w \frac{D_f + B - D_w}{B}",
            r"q_{all} = \frac{q_{ult}}{F_S}, \quad q_{net} = q_{all} - \sigma_D",
        ],
    },
    "mechanical/C-2203": {
        "group": "foundation-bearing",
        "slug": "c-2203-hansen-bearing-capacity",
        "featured_case": "C-2203-V1",
        "guidance": (
            "Use this when a footing carries a real horizontal force, has a tilted base, or stands on sloping "
            "ground. A horizontal force lowers the capacity quickly: a tenth of the vertical load already "
            "costs a fifth or more. The calculation tries both directions of the footing and keeps the weaker "
            "one."
        ),
        "formulas_latex": [
            r"\varphi > 0: \; q_{ult} = \left( \sigma_D + \frac{c}{\tan \varphi} \right) N_q s_q d_q i_q b_q g_q - \frac{c}{\tan \varphi} + 0.5 \gamma_m B N_\gamma s_\gamma i_\gamma b_\gamma g_q",
            r"N_q = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right) e^{\pi \tan \varphi}, \quad N_\gamma = 1.5 (N_q - 1) \tan \varphi",
            r"s_q = 1 + \sin \varphi \, i_q \frac{B}{L}, \quad s_\gamma = 1 - 0.4 \frac{B}{L} \frac{i_{\gamma B}}{i_{\gamma L}} \ge 0.6",
            r"d_q = 1 + 2 k \tan \varphi (1 - \sin \varphi)^2",
            r"k = \frac{D_f}{B_d} \text{, from 1 on } \arctan \frac{D_f}{B_d}",
            r"i_q = \left( 1 - \frac{0.5 H}{V + A c_a / \tan \varphi} \right)^5",
            r"i_\gamma = \left( 1 - \frac{(0.7 - \eta / 450^\circ) H}{V + A c_a / \tan \varphi} \right)^5",
            r"b_q = e^{-2 \eta \tan \varphi}, \quad b_\gamma = e^{-2.7 \eta \tan \varphi}, \quad g_q = (1 - 0.5 \tan \beta)^5",
            r"\varphi = 0: \; q_{ult} = c (2 + \pi) \Psi_c + \sigma_D",
            r"\Psi_c = 1 + 0.2 \frac{B}{L} + 0.4 k - i_a - \frac{2 (\beta + \eta)}{2 + \pi}",
            r"i_a = 0.5 - 0.5 \sqrt{1 - \frac{H}{A c_a}}",
        ],
    },
    "mechanical/C-2205": {
        "group": "foundation-bearing",
        "slug": "c-2205-two-layer-bearing",
        "featured_case": "C-2205-V1",
        "guidance": (
            "Use this when the soil changes not far below a footing. A stiff layer over a soft one can break "
            "through like ice on a pond. The calculation covers clay on clay and sand on clay."
        ),
        "formulas_latex": [
            r"\text{clay: } q_{ult} = N_{cm} s_{u1} + \gamma D, \quad r_s = \frac{s_{u2}}{s_{u1}}",
            r"\text{strip: } N_{cs} = 1.5 \frac{H_1}{B} + 5.14 r_s \le 5.14",
            r"\text{circle: } N_{cc} = 3 \frac{H_1}{B} + 6.05 r_s \le 6.05",
            r"N_{cm} = N_{cc} \frac{B}{L} + N_{cs} \left( 1 - \frac{B}{L} \right) \text{; } \times 0.9 \text{ for } 0.7 < r_s < 1",
            r"\text{slip circles: } N_{cm} = \min \frac{R^2 (\theta_1 + r_s \theta_2)}{B (x - B/2)}",
            r"\text{sand: } q_1 = 5.14 s_{u2} + \gamma H_1^2 \left( 1 + \frac{2 D}{H_1} \right) \frac{K_s \tan \varphi}{B} + \gamma D",
            r"q_2 = \gamma D N_q + 0.5 \gamma B N_\gamma, \quad q_{ult} = \min(q_1, q_2)",
        ],
    },
    "mechanical/C-2206": {
        "group": "foundation-bearing",
        "slug": "c-2206-footing-near-slope",
        "featured_case": "C-2206-V1",
        "guidance": (
            "Use this for a footing in a slope or close to its edge, such as the footing of a bridge "
            "abutment. The soil can break out sideways into the slope, so the ground carries less than level "
            "ground. The result also shows how much is lost."
        ),
        "formulas_latex": [
            r"\text{clay: } q_{ult} = c N_{cq}",
            r"\text{sand: } q_{ult} = 0.5 \gamma B_f N_{\gamma q} C_w",
            r"N_0 = 0 \text{ for } B_f < H_s \text{, else } \frac{\gamma H_s}{c}",
            r"\frac{D_f}{B_f} \text{ from 0 to 1: straight line between the two sets of curves}",
            r"q_{all} = \frac{q_{ult}}{F_S}",
        ],
    },
    "mechanical/C-2208": {
        "group": "foundation-bearing",
        "slug": "c-2208-bearing-from-cone",
        "featured_case": "C-2208-V1",
        "guidance": (
            "Use this when you have cone tests and need the strength of the ground below a small footing. "
            "Sand uses a chart, clay goes through its undrained strength. Take the lowest of the mean values "
            "from your test points."
        ),
        "formulas_latex": [
            r"\text{sand: } q_d = k_c q_c \text{, } k_c \text{ from Figure 2 for } B \text{ and } t_D = \frac{D_f}{B} \le 1",
            r"\text{clay: } c = \frac{q_c}{18} \text{ to } c_2 = \frac{q_c}{15} \text{ (normally consolidated)}",
            r"\text{clay: } c = \frac{q_c}{26} \text{ to } c_2 = \frac{q_c}{22} \text{ (overconsolidated)}",
            r"\text{clay: } q_d = 5.14 c s_c, \quad s_c = 1 + 0.2 \frac{B}{L} \text{; square and circle } 1.3",
            r"q_{ns} = \frac{q_d}{F_S}",
        ],
    },
    "mechanical/C-2209": {
        "group": "foundation-bearing",
        "slug": "c-2209-presumed-bearing-pressure",
        "featured_case": "C-2209-V1",
        "guidance": (
            "Use this at the start of a design, before you have test results. Pick the kind of rock or soil "
            "and get a pressure that is usually safe. Broken rock carries far less than whole rock of the "
            "same kind."
        ),
        "formulas_latex": [
            r"q_t \text{: value for use from Table 8-9, for } B < 1 \text{ m times } \frac{B}{1 \text{ m}}",
            r"q_t \text{: Table 8-10, linear in } R_q \text{ between 0, 25, 50, 75, 90 and 100 \%}",
            r"q_t \text{: Table 2.1 of the Hong Kong code}",
            r"q_a = \min(q_t, q_u) \text{ for the FHWA tables}",
            r"\eta = \frac{p}{q_a}",
        ],
    },
    "mechanical/C-2210": {
        "group": "foundation-bearing",
        "slug": "c-2210-footing-lrfd",
        "featured_case": "C-2210-V1",
        "guidance": (
            "Use this for a bridge footing in the American way, with factors on loads and on strength. The "
            "factor for strength depends on how you found it. A load test earns a better factor than a blow "
            "count."
        ),
        "formulas_latex": [
            r"q_f = \frac{V}{B' L'}, \quad q_r = \varphi_b q_n, \quad \eta_b = \frac{q_f}{q_r}",
            r"R_r = \varphi_t R_t + \varphi_{ep} R_{ep}, \quad \varphi_{ep} = 0.50, \quad \eta_s = \frac{H}{R_r}",
            r"\varphi_b \text{ and } \varphi_t \text{: Table C-5; extreme limit state: all factors } 1",
        ],
    },
    "mechanical/C-2211": {
        "group": "foundation-stability",
        "slug": "c-2211-footing-uplift-cone",
        "featured_case": "C-2211-V1",
        "guidance": (
            "Use this for the leg of a tower or a pole that wind tries to pull out of the ground. The pad "
            "lifts a body of earth that gets wider toward the top. Weight is all that holds it, so a deeper "
            "pad helps a lot."
        ),
        "formulas_latex": [
            r"T_a = \frac{W_f + W_s}{F_S}, \quad \eta = \frac{T}{T_a}",
            r"F_S = 1.5 \text{, with an undercut } 1.0",
            r"V_e = D \left( B L + (B + L) D t + \frac{4}{3} (D t)^2 \right), \quad t = \tan \theta",
            r"W_s = \gamma (V_e - V_c) - \gamma_w V_e(D - D_w)",
            r"\theta = 30^\circ \text{ cohesive, } 20^\circ \text{ non-cohesive}",
        ],
    },
    "mechanical/C-2303": {
        "group": "foundation-bearing",
        "slug": "c-2303-hong-kong-bearing",
        "featured_case": "C-2303-V1",
        "guidance": (
            "Use this for footings in Hong Kong on soil. A slanted load, a tilted base or a slope in front "
            "all make the ground weaker. Near a slope, move the footing back from the edge and see how much "
            "you gain."
        ),
        "formulas_latex": [
            r"q_a = \frac{q_u - q_o}{F} + q_o, \quad q_o = \gamma_s D_f, \quad q_u \le 3000 \text{ kPa}",
            r"q_u = c' N_c \zeta_c + 0.5 B_e \gamma_s N_\gamma \zeta_\gamma + q N_q \zeta_q",
            r"B_e = B_f - 2 e_B, \quad L_e = L_f - 2 e_L, \quad q = \gamma_s \min(D_f, 3 \text{ m}, B_f)",
            r"N_q = e^{\pi \tan \varphi'} \tan^2 \left( 45^\circ + \frac{\varphi'}{2} \right), \quad N_c = (N_q - 1) \cot \varphi', \quad N_\gamma = 2 (N_q + 1) \tan \varphi'",
            r"\text{each } \zeta \text{: shape, inclination, tilt and slope factors of Table 2.3 multiplied}",
            r"\text{slope: } \zeta_{qg} = \zeta_{\gamma g} = (1 - \tan \omega)^2, \quad \zeta_{cg} = e^{-2 \omega \tan \varphi'} \text{; } \varphi' = 0: \zeta_{cg} = 1 - \frac{2 \omega}{\pi + 2}",
            r"q_u = q_2 + (q_1 - q_2) \frac{x_b + D_f \cot \omega}{4 B_f + D_f \cot \omega} \text{, at most } q_1",
        ],
    },
    "mechanical/C-2304": {
        "group": "foundation-bearing",
        "slug": "c-2304-is-6403-bearing-capacity",
        "featured_case": "C-2304-V1",
        "guidance": (
            "Use this for footings designed to Indian practice. The code works with net pressures, above the "
            "weight of the soil that was there before. In loose sand the ground gives way step by step, which "
            "the code calls local shear, and the capacity is much lower. With the density index the "
            "calculation finds the value between the two."
        ),
        "formulas_latex": [
            r"q_{dg} = c N_c s_c d_c i_c + q (N_q - 1) s_q d_q i_c + 0.5 B \gamma N_\gamma s_\gamma d_q i_\gamma W'",
            r"q_{dl}: \; \text{the same with } \frac{2}{3} c \text{ and the factors for } \arctan(0.67 \tan \varphi)",
            r"q_d = t q_{dg} + (1 - t) q_{dl}, \quad t = \frac{I_D - 20}{50}, \quad q_{ns} = \frac{q_d}{F_S}",
            r"N_q = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right) e^{\pi \tan \varphi}, \quad N_c = \frac{N_q - 1}{\tan \varphi}",
            r"N_\gamma = 2 (N_q + 1) \tan \varphi, \quad \varphi = 0: \; N_c = 2 + \pi",
            r"\text{rectangle: } s_c = s_q = 1 + 0.2 \frac{B}{L}, \quad s_\gamma = 1 - 0.4 \frac{B}{L}",
            r"d_c = 1 + 0.2 \frac{D_f}{B} \tan \left( 45^\circ + \frac{\varphi}{2} \right), \quad \varphi > 10^\circ: \; d_q = 1 + 0.1 \frac{D_f}{B} \tan \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"i_c = \left( 1 - \frac{\alpha}{90^\circ} \right)^2, \quad i_\gamma = \left( 1 - \frac{\alpha}{\varphi} \right)^2",
            r"W' = 0.5 \text{ with water at the base}, \; 1 \text{ from } D_f + B \text{ on}",
        ],
    },
    "mechanical/C-2305": {
        "group": "foundation-bearing",
        "slug": "c-2305-allowable-bearing-pressure",
        "featured_case": "C-2305-V1",
        "guidance": (
            "Use this for the last step of an Indian footing design. A footing must not break into the "
            "ground, and it must not settle too much. Compute the settlement for two or three trial pressures "
            "first. This calculation reads off the pressure that just meets the settlement limit and compares "
            "it with the shear limit."
        ),
        "formulas_latex": [
            r"q_{ns} = \frac{q_d}{F_S}",
            r"q_s: \; \text{straight lines through } (0, 0), (p_1, s_1), (p_2, s_2), (p_3, s_3) \text{, read at } s_a",
            r"q_a = \min(q_{ns}, q_s)",
            r"F_r = \frac{q_d}{q_a}, \quad A = \frac{N}{q_a}",
        ],
    },
    "mechanical/C-2306": {
        "group": "foundation-bearing",
        "slug": "c-2306-rock-bearing-is12070",
        "featured_case": "C-2306-V1",
        "guidance": (
            "Use this for a foundation on rock by the Indian code. Joints decide more than the stone itself, "
            "so give their spacing and opening if you know them. Water, caves and slopes make the value "
            "smaller."
        ),
        "formulas_latex": [
            r"q_s = k_c q_b, \quad \eta = \frac{p}{q_s}",
            r"q_b \text{: Table 2 by the kind of rock, or Table 3 linear in } R_m",
            r"q_b = q_o N_j, \quad N_j = \frac{3 + S / B_f}{10 \sqrt{1 + 300 \delta / S}} \le 0.4",
            r"q_b = \frac{\gamma D_f + K_d (p_L - \gamma D_f)}{3}",
            r"K_d = 0.8, 2.0, 3.6, 5.0 \text{ at } \frac{D_f}{R} = 0, 1, 4, 10, \quad R = \sqrt{\frac{B_f L_f}{\pi}}",
        ],
    },
    "mechanical/C-2307": {
        "group": "foundation-bearing",
        "slug": "c-2307-bearing-methods-compared",
        "featured_case": "C-2307-V1",
        "guidance": (
            "Use this to see how much the answer changes with the method. Five methods look at the same "
            "footing on the same soil. The result gives the safe pressure of each and how far they are apart."
        ),
        "formulas_latex": [
            r"q_a = \frac{q_u - q_0}{F_S} + q_0,\quad q_0 = \gamma\,D",
            r"q_u = c\,N_c\,s_c\,d_c + q_0\,N_q\,s_q\,d_q + 0.5\,\gamma\,B\,N_\gamma\,s_\gamma\,d_\gamma",
            r"f_a = M_b\,\gamma\,b + M_d\,\gamma\,D + M_c\,c \text{ (GB 50007)}",
            r"r_q = \frac{q_{max}}{q_{min}}",
        ],
    },
    "mechanical/C-2401": {
        "group": "foundation-stability",
        "slug": "c-2401-footing-sliding",
        "featured_case": "C-2401-V1",
        "guidance": (
            "Use this for footings with a large horizontal force and little weight, such as those of light "
            "halls and retaining walls. Take the smallest vertical load, not the largest. Count on the soil "
            "in front only when it stays there for the life of the building."
        ),
        "formulas_latex": [
            r"F_1 = \mu N, \quad R = F_1 + F_2 + E_p - E_a",
            r"K = \frac{R}{Q}, \quad \eta = \frac{K_s}{K}, \quad Q_{max} = \frac{R}{K_s}",
            r"N_{min} = \frac{K_s Q - F_2 - E_p + E_a}{\mu}",
        ],
    },
    "mechanical/C-2402": {
        "group": "foundation-stability",
        "slug": "c-2402-footing-overturning",
        "featured_case": "C-2402-V1",
        "guidance": (
            "Use this for tall and light structures, together with the soil pressure. Take the load case with "
            "the smallest weight and the largest moment. A wider base helps more than a heavier one, because "
            "the weight then gets a longer arm as well."
        ),
        "formulas_latex": [
            r"M_r = F x_F + \frac{G b}{2}",
            r"M_c = M + H h_H",
            r"K = \frac{M_r}{M_c}, \quad \eta = \frac{K_r}{K}, \quad M_{max} = \frac{M_r}{K_r}",
            r"a = \frac{M_r - M_c}{F + G}, \quad e = \frac{b}{2} - a",
        ],
    },
    "mechanical/C-2403": {
        "group": "foundation-stability",
        "slug": "c-2403-base-key-sliding",
        "featured_case": "C-2403-V1",
        "guidance": (
            "Use this when a retaining wall would slide on its base. A concrete tooth below the base must "
            "push a block of soil away before the wall can move. It helps in firm ground and does little in "
            "soft clay."
        ),
        "formulas_latex": [
            r"F_S = \frac{F_R}{H}, \quad F_R = F_b + k_p P_p",
            r"F_b = V \tan \delta_b + c_a (B - a_k) + c a_k",
            r"P_p = K_p \gamma h_k \left( D_c + \frac{h_k}{2} \right) + 2 c \sqrt{K_p} h_k, \quad K_p = \tan^2 \left( 45^\circ + \frac{\varphi}{2} \right)",
            r"F_0 = \frac{V \tan \delta_b + c_a B}{H}, \quad \eta = \frac{F_r}{F_S}",
            r"V_k = P_u = k_p P_p \text{, } M_k \text{: moment of } P_u \text{ about the base}",
        ],
    },
    "mechanical/C-2405": {
        "group": "foundation-stability",
        "slug": "c-2405-slope-edge-distance",
        "featured_case": "C-2405-V1",
        "guidance": (
            "Use this when a building stands at the top of a slope. The rule keeps the load of the footing "
            "away from the soil that can slip. A deeper base can stand closer to the edge. The slope has to "
            "be stable without the building."
        ),
        "formulas_latex": [
            r"\text{strip: } a_1 = 3.5 b - \frac{d}{\tan \beta}",
            r"\text{rectangle: } a_1 = 2.5 b - \frac{d}{\tan \beta}",
            r"a = \max(a_1, 2.5 \text{ m}), \quad \eta = \frac{a}{a_p}",
        ],
    },
    "mechanical/C-2406": {
        "group": "foundation-stability",
        "slug": "c-2406-infinite-slope",
        "featured_case": "C-2406-V1",
        "guidance": (
            "Use this for a long hillside where a thin layer of soil could slide down. Rain is the usual "
            "trigger: water in the slope can halve the safety. Try the slope dry and with water up to the "
            "surface."
        ),
        "formulas_latex": [
            r"F_S = \frac{\tau_f}{\tau}, \quad \tau_f = c' + (\sigma_n - u) \tan \varphi', \quad F_\varphi = \frac{(\sigma_n - u) \tan \varphi'}{\tau}",
            r"w = \gamma (z - h_w) + \gamma_{sat} h_w",
            r"\sigma_n = w \cos^2 \beta, \quad \tau = w \sin \beta \cos \beta, \quad u = \gamma_w h_w \cos^2 \beta",
            r"z_a = \frac{z c'}{F_r \tau - (\sigma_n - u) \tan \varphi'}",
        ],
    },
    "mechanical/C-2407": {
        "group": "foundation-stability",
        "slug": "c-2407-uplift-soil-weight",
        "featured_case": "C-2407-V1",
        "guidance": (
            "Use this for the footings of lattice towers and masts on the side that the wind pulls up. The "
            "footing lifts a body of soil that widens upwards. Deeper is usually cheaper than wider. When "
            "nobody checks the backfill, set the uplift angle to 0."
        ),
        "formulas_latex": [
            r"h_1 = \min(h_t, h_{cr}), \quad h_{cr} = 1.2 b \text{ to } 3.0 b",
            r"\text{square: } V_t = h_1 \left( b^2 + 2 b h_1 \tan \alpha_u + \frac{4}{3} h_1^2 \tan^2 \alpha_u \right) + b^2 (h_t - h_1)",
            r"\text{round: } \frac{\pi}{4} \text{ times the same expression}",
            r"G_e = \psi \gamma_u (V_t - V_0)",
            r"F_a = \frac{G_e}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}}, \quad \eta = \frac{F}{F_a}",
            r"\psi = 1.0 \text{ at } \frac{P_h}{F} = 0.15 \text{ to } 0.75 \text{ at } \frac{P_h}{F} = 1, \quad \text{times } 0.8 \text{ for } \alpha < 45^\circ",
            r"b_t = b + 2 h_1 \tan \alpha_u",
        ],
    },
    "mechanical/C-2408": {
        "group": "foundation-stability",
        "slug": "c-2408-uplift-shear-method",
        "featured_case": "C-2408-V1",
        "guidance": (
            "Use this when the footing is cast into a hole in undisturbed soil, for example with an "
            "underreamed base. The soil then has to shear before it lets go, which carries more than its "
            "weight alone. Read the two factors from the curves of the code first."
        ),
        "formulas_latex": [
            r"h_{cr} = k_{cr} d, \quad h_1 = \min(h_t, h_{cr})",
            r"V_e = \psi (0.4 A_1 c h_1^2 + 0.8 A_2 \gamma_t h_1^3)",
            r"G_e = \gamma_t \left[ \frac{\pi}{4} d^2 (h_t - h_1) - \Delta V_0 \right]",
            r"F_a = \frac{V_e + G_e}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}}, \quad \eta = \frac{F}{F_a}",
            r"\text{soft plastic clay: } V_e = 8 d^2 c, \quad G_e = 0",
        ],
    },
    "mechanical/C-2409": {
        "group": "foundation-stability",
        "slug": "c-2409-guy-anchor-plate",
        "featured_case": "C-2409-V1",
        "guidance": (
            "Use this for the ropes that hold a tall mast. Each rope ends at a plate buried in the ground, "
            "and the earth above it must be heavy enough. Steep ropes and flat ropes use different formulas."
        ),
        "formulas_latex": [
            r"\theta > 45^\circ: F_a = \frac{R_v}{\sin \theta}, \quad R_v = \frac{G_e}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}}",
            r"h = \min(h_t, h_{cr}), \quad t = \tan \alpha_0, \quad \theta_1 = 90^\circ - \theta",
            r"G_e = \gamma_0 \left( h \left( b l \cos \theta_1 + (b \cos \theta_1 + l) h t + \frac{4}{3} h^2 t^2 \right) + b l \cos \theta_1 (h_t - h) \right)",
            r"\theta \le 45^\circ: F_a = \frac{0.5 \gamma_0 b l s (a_1 h_t / b + a_2)}{\gamma_{R1}}, \quad s = \min(b, h_t, 1\,\mathrm{m})",
            r"F_v = F \sin \theta, \quad F_h = F \cos \theta, \quad \eta = \frac{F}{F_a}",
        ],
    },
    "mechanical/C-2412": {
        "group": "foundation-stability",
        "slug": "c-2412-ballast-against-floating",
        "featured_case": "C-2412-V1",
        "guidance": (
            "Use this for basements, pits and tanks below the water table. Check the empty structure, and the "
            "time before the upper floors and the soil are in place. Soil on an overhang of the base slab is "
            "often cheaper than thick concrete inside."
        ),
        "formulas_latex": [
            r"S = \gamma_w A h_w",
            r"G_s = A_s (\gamma_s h_1 + \gamma_{sat} h_2)",
            r"W = G + G_s + G_t + R, \quad K = \frac{W}{S}, \quad \eta = \frac{K_s}{K}",
            r"\Delta G = K_s S - W \ge 0, \quad t_b = \frac{\Delta G}{\gamma_b A_b}",
        ],
    },
    "mechanical/C-2414": {
        "group": "foundation-stability",
        "slug": "c-2414-frost-heave-stability",
        "featured_case": "C-2414-V1",
        "guidance": (
            "Use this for light buildings, poles and fences in cold regions. Frozen soil grips the foundation "
            "and lifts it a little each winter. Enough weight, or an anchor below the frost, keeps it down."
        ),
        "formulas_latex": [
            r"\eta_s = \frac{P_h}{R_h}, \quad R_h = 0.9 G_k + R_{ta}",
            r"P_h = \frac{\psi_t + 1}{2} \psi_h \tau_u U z_d, \quad \tau_u = \psi_r \tau_d",
            r"R_{ta} = 0.5 q_{sa} A_q + f_{ca} A_f + A_e R_e",
            r"\eta_b = \frac{p_h}{p_0}, \quad p_h = \frac{\psi_v \psi_h \sigma_{fh}}{\alpha_d}, \quad p_0 = \frac{0.9 G_k}{A}",
            r"\psi_v = \frac{\frac{\psi_t + 1}{2} z_d - d}{z_d - d}",
        ],
    },
    "mechanical/C-2501": {
        "group": "foundation-seismic",
        "slug": "c-2501-seismic-bearing-capacity",
        "featured_case": "C-2501-V1",
        "guidance": (
            "Use this after the check without the earthquake. Soil carries more for a short time, so its "
            "capacity is raised by up to half. The pressures now contain the earthquake. Firm soil gains more "
            "than soft soil, and mud gains nothing. Tall slender buildings must keep the whole base in "
            "contact."
        ),
        "formulas_latex": [
            r"f_{aE} = \zeta_a f_a, \quad \zeta_a \text{ from Table 4.2.3}",
            r"\eta_p = \frac{p}{f_{aE}}, \quad \eta_m = \frac{p_{max}}{1.2 f_{aE}}",
            r"\eta = \max(\eta_p, \eta_m)",
            r"r_a = 15 \, \%, \quad 0 \text{ for } h_b > 4",
        ],
    },
    "mechanical/C-2502": {
        "group": "foundation-seismic",
        "slug": "c-2502-liquefaction-screening",
        "featured_case": "C-2502-V1",
        "guidance": (
            "Use this first when there is sand or silt below the water table in an earthquake area. If one "
            "condition is met, you are done and need no blow counts. If none is met, the soil does not have "
            "to liquefy, but it needs the test with blow counts in mechanical/L-8008."
        ),
        "formulas_latex": [
            r"d_0 = 6, \; 7, \; 8 \text{ m (silt)}, \quad 7, \; 8, \; 9 \text{ m (sand) for intensity } 7, \; 8, \; 9",
            r"d_{bu} = \max(d_b, 2 \text{ m})",
            r"m_1 = d_u - (d_0 + d_{bu} - 2)",
            r"m_2 = d_w - (d_0 + d_{bu} - 3)",
            r"m_3 = d_u + d_w - (1.5 d_0 + 2 d_{bu} - 4.5)",
            r"K_2 = 1: \; \rho_c \ge 10, \; 13, \; 16 \, \% \text{ for intensity } 7, \; 8, \; 9",
            r"K_l = 1 \text{ for } K_1 = 1, \; K_2 = 1 \text{ or } \max(m_1, m_2, m_3) > 0",
        ],
    },
    "mechanical/C-2503": {
        "group": "foundation-seismic",
        "slug": "c-2503-liquefaction-measures",
        "featured_case": "C-2503-V1",
        "guidance": (
            "Use this after a check has shown that the sand below a building can turn to liquid in an "
            "earthquake. It tells you how much must be done for your building. It also gives the depth and "
            "the width of ground treatment and the length of piles."
        ),
        "formulas_latex": [
            r"\text{slight: } I_{lE} \le 6 \text{, moderate: } I_{lE} \le 18 \text{, else severe}",
            r"h_f = d_l - d_b, \quad w_f = \max \left( \frac{h_f}{2}, \frac{b}{5} \right)",
            r"d_f = d_l + 0.5 \text{ m}, \quad l_s = 0.8 \text{ m or } 1.5 \text{ m}",
            r"h_p = \max(d_0, b) \le h_f, \quad w_p = \max \left( \frac{h_p}{2}, \frac{b}{5} \right)",
        ],
    },
    "mechanical/C-2504": {
        "group": "foundation-seismic",
        "slug": "c-2504-cone-shear-wave-liquefaction",
        "featured_case": "C-2504-V1",
        "guidance": (
            "Use this to see if wet sand can turn to liquid in an earthquake. You need a cone test or the "
            "speed of waves in the soil. The result compares your test with the value that is safe."
        ),
        "formulas_latex": [
            r"q_{ccr} = q_{c0}\,\alpha_w\,\alpha_u\,\alpha_p",
            r"\alpha_w = 1 - 0.065\,(d_w - 2)",
            r"\alpha_u = 1 - 0.05\,(d_u - 2)",
            r"v_{scr} = v_{s0}\,\sqrt{d_s - 0.0133\,d_s^2}\,\left(1 - 0.185\,\frac{d_w}{d_s}\right)\sqrt{\frac{3}{\rho_c}}",
        ],
    },
    "mechanical/C-2505": {
        "group": "foundation-seismic",
        "slug": "c-2505-nceer-liquefaction",
        "featured_case": "C-2505-V1",
        "guidance": (
            "Use this to see whether sand at one depth can turn to liquid in an earthquake. It works with "
            "three common field tests. A result below 1 means that the sand liquefies."
        ),
        "formulas_latex": [
            r"CSR = 0.65 a_g \frac{\sigma_v}{\sigma_e} r_d",
            r"r_d = 1 - 0.00765 z \text{ to 9.15 m, then } 1.174 - 0.0267 z",
            r"\text{SPT: } x_1 = \alpha + \beta N_{60} \sqrt{\frac{100}{\sigma_e}} \text{, } CRR_0 \text{ below } x_1 = 30 \text{ from equation 4}",
            r"\text{CPT: } x_1 = K_c \frac{q_c}{100} \left( \frac{100}{\sigma_e} \right)^n",
            r"CRR_0 = 93 \left( \frac{x_1}{1000} \right)^3 + 0.08 \text{, for } x_1 < 50 \text{: } 0.833 \frac{x_1}{1000} + 0.05",
            r"\text{velocity: } CRR_0 = 0.03 \left( \frac{x_1}{100} \right)^2 + \frac{0.9}{V_c - x_1} - \frac{0.9}{V_c}",
            r"MSF = \frac{10^{2.24}}{M_w^{2.56}}, \quad F_L = \frac{CRR_0 \cdot MSF \cdot K_\sigma}{CSR}",
        ],
    },
    "mechanical/C-2506": {
        "group": "foundation-seismic",
        "slug": "c-2506-eurocode-liquefaction",
        "featured_case": "C-2506-V1",
        "guidance": (
            "Use this to check sand below a building under Eurocode 8. You need blow counts from the standard "
            "penetration test and the share of fine grains. The code asks for a safety factor of 1.25."
        ),
        "formulas_latex": [
            r"\tau_e = 0.65 \alpha S \sigma_v",
            r"N_1 = N_m \sqrt{\frac{100}{\sigma_e}} \frac{E_R}{60} \text{, root from 0.5 to 2}",
            r"\text{above 3 m: } 0.75 N_m",
            r"r_c = C_M r_{7.5}(N_1, FC)",
            r"F_L = \frac{r_c \sigma_e}{\tau_e} \ge \frac{1}{\lambda}",
        ],
    },
    "mechanical/C-2507": {
        "group": "foundation-seismic",
        "slug": "c-2507-liquefaction-settlement",
        "featured_case": "C-2507-V1",
        "guidance": (
            "Use this after you find that wet sand below a building can turn to liquid in an earthquake. The "
            "result gives how far the building may sink. It is an estimate."
        ),
        "formulas_latex": [
            r"\text{sand: } S_E = \sum \frac{0.44}{B}\,\xi\,S_0\,(d_1^2 - d_2^2)\,(0.01\,p)^{0.6}\left(\frac{1 - D_r}{0.5}\right)^{1.5}",
            r"\text{silt: } S_E = \sum \frac{0.44}{B}\,\xi\,k\,S_0\,(d_1^2 - d_2^2)\,(0.01\,p)^{0.6}",
            r"D_r = \sqrt{\frac{N}{0.23\,\sigma_v' + 16}}",
            r"\text{soft clay: } w_s \ge 0.9\,w_L,\quad I_L \ge 0.75,\quad I_P < 15",
        ],
    },
    "mechanical/C-2508": {
        "group": "foundation-seismic",
        "slug": "c-2508-soft-clay-earthquake",
        "featured_case": "C-2508-V1",
        "guidance": (
            "Use this when soft, wet clay lies below a building in an earthquake zone. Shaking can make such "
            "clay weak, and the building then sinks. The result tells you whether you must act and how thick "
            "a firm layer would be enough."
        ),
        "formulas_latex": [
            r"I_P = W_L - W_P, \quad I_L = \frac{W_S - W_P}{I_P}",
            r"\text{silty clay: } I_P < 15, \; W_S \ge 0.9 W_L, \; I_L \ge 0.75",
            r"\text{soft clay: } f_{ak} \text{ below } f_{lim} \text{ and } h_f < h_n",
            r"h_n \text{: } 0.5 b \text{ and 3 m, } 1.0 b \text{ and 5 m, } 1.5 b \text{ and 8 m at 7, 8, 9 degrees}",
            r"\text{GB 50191: } h_1 = h_n, \; h_2 = 0.75 h_n, \; w = \max \left( \frac{h}{3}, 2 \text{ m} \right)",
        ],
    },
    "mechanical/C-2509": {
        "group": "foundation-seismic",
        "slug": "c-2509-seismic-footing-sliding",
        "featured_case": "C-2509-V1",
        "guidance": (
            "Use this to see whether a footing slides in the design earthquake to Eurocode 8. Above the water "
            "table friction holds it; below the water table the quick strength of the soil counts. The soil "
            "in front may help, but only with 30 % of its full resistance and only when it lies tight against "
            "the concrete."
        ),
        "formulas_latex": [
            r"\text{above water: } F_{Rd} = \frac{N_{Ed} \tan \delta}{\gamma_\varphi}",
            r"\text{below water: } F_{Rd} = \frac{A c_u}{\gamma_{cu}}",
            r"E_{30} = 0.3 E_{pd}, \quad R_d = F_{Rd} + E_{30}, \quad \eta = \frac{V_{Ed}}{R_d}",
        ],
    },
    "mechanical/C-2510": {
        "group": "foundation-seismic",
        "slug": "c-2510-seismic-strip-capacity",
        "featured_case": "C-2510-V1",
        "guidance": (
            "Use this for a strip footing under Eurocode 8 when an earthquake pushes and tilts it. The ground "
            "below shakes as well, and that makes it weaker. One value tells you whether all forces together "
            "are safe."
        ),
        "formulas_latex": [
            r"\text{clay: } N_{max} = (\pi + 2) \frac{c_u}{\gamma_M} B, \quad F_i = \frac{\alpha S \gamma B}{c_u}",
            r"\text{sand: } N_{max} = 0.5 \gamma (1 \pm 0.5 \alpha S) B^2 N_\gamma, \quad F_i = \frac{\alpha S}{\tan \varphi_d}",
            r"n_N = \frac{\gamma_{Rd} N_{Ed}}{N_{max}}, \quad n_V = \frac{\gamma_{Rd} V_{Ed}}{N_{max}}",
            r"n_M = \frac{\gamma_{Rd} M_{Ed}}{B N_{max}}",
            r"T_V = \frac{(1 - e F_i)^{c_T} (\beta n_V)^{c_T}}{n_N^a (n_L - n_N)^b}",
            r"T_M = \frac{(1 - f F_i)^{c_m} (\gamma_m n_M)^{c_M}}{n_N^c (n_L - n_N)^d}",
            r"n_L = (1 - m F_i^k)^{k_1}, \quad I_F = T_V + T_M \le 1",
        ],
    },
    "mechanical/C-2512": {
        "group": "foundation-seismic",
        "slug": "c-2512-special-structure-seismic",
        "featured_case": "C-2512-V1",
        "guidance": (
            "Use this for towers, silos, chimneys and pipe racks in earthquake zones of China. They have "
            "their own code, with other limits than buildings. The result also tells you when you may skip "
            "the check."
        ),
        "formulas_latex": [
            r"f_{aE} = \zeta_a f_a",
            r"p \le f_{aE}, \quad p_{max} \le 1.2 f_{aE}",
            r"\text{piles: } N_k \le 1.25 R_a, \quad H_k \le 1.25 R_{ha}",
            r"\text{no check: } H \le 24 \text{ m and } f_{ak} \text{ above 80, 100, 120 kPa at 7, 8, 9 degrees}",
            r"z_a = 25 \, \% \text{ regular, } 15 \, \% \text{ irregular, 0 for } \frac{H}{B} > 4",
        ],
    },
    "mechanical/C-3001": {
        "group": "foundation-settlement",
        "slug": "c-3001-settlement-by-layers",
        "featured_case": "C-3001-V1",
        "guidance": (
            "Use this for the settlement of a single footing to the Chinese code. Enter the modulus of each "
            "layer for the stress it really gets. The experience factor corrects the theory with measured "
            "buildings: soft soil settles more, stiff soil much less. If the warning about the depth comes, "
            "add layers."
        ),
        "formulas_latex": [
            r"A_i = \int_{z_{i-1}}^{z_i} \alpha \, dz = z_i \bar{\alpha}_i - z_{i-1} \bar{\alpha}_{i-1}",
            r"s' = \sum \frac{p_0 A_i}{E_{si}}",
            r"E_m = \frac{\sum A_i}{\sum A_i / E_{si}}",
            r"s = \psi s', \quad \psi = \psi_s \text{ from } E_m \text{ and } \frac{p_0}{f_{ak}}",
            r"\delta_n = \frac{\Delta s'_n}{s'} \le 2.5 \, \%",
            r"\Delta z = 0.3, \; 0.6, \; 0.8, \; 1.0 \text{ m for } b \le 2, \; 4, \; 8, \; > 8 \text{ m}",
        ],
    },
    "mechanical/C-3002": {
        "group": "foundation-settlement",
        "slug": "c-3002-settlement-depth",
        "featured_case": "C-3002-V1",
        "guidance": (
            "Use this before you order borings: they have to reach at least this deep. The short formula "
            "looks at the width only. A long footing presses deeper than a square one, and the second result "
            "shows by how much."
        ),
        "formulas_latex": [
            r"z_n = b (2.5 - 0.4 \ln b), \quad 1 \le b \le 30 \text{ m}",
            r"\Delta z = 0.3, \; 0.6, \; 0.8, \; 1.0 \text{ m for } b \le 2, \; 4, \; 8, \; > 8 \text{ m}",
            r"A(z) = \int_0^z \alpha \, dz \text{ below the centre}",
            r"A(z_t) - A(z_t - \Delta z) = 0.025 A(z_t)",
            r"\delta_n = \frac{A(z_n) - A(z_n - \Delta z)}{A(z_n)}",
        ],
    },
    "mechanical/C-3003": {
        "group": "foundation-settlement",
        "slug": "c-3003-neighbour-settlement",
        "featured_case": "C-3003-V1",
        "guidance": (
            "Use this when a new building stands close to an old one, or when footings stand close together. "
            "Put the point where you want the settlement at zero and give the place of each load. Run it for "
            "both sides of the old building to see its tilt."
        ),
        "formulas_latex": [
            r"\sigma_z(z) = \sum K_j(z) p_j",
            r"s = \psi_s \sum_i \frac{1}{E_{si}} \int_{z_{i-1}}^{z_i} \sigma_z \, dz",
            r"s = s_1 + s_a",
            r"E_m = \frac{\int \sigma_z \, dz}{\sum_i \frac{1}{E_{si}} \int_i \sigma_z \, dz}",
            r"\delta_n = \frac{\Delta s_n}{s} \le 2.5 \, \%",
        ],
    },
    "mechanical/C-3004": {
        "group": "foundation-settlement",
        "slug": "c-3004-pit-rebound",
        "featured_case": "C-3004-V1",
        "guidance": (
            "Use this for a deep basement. When the soil is dug out, the ground below loses weight and comes "
            "up a little. The amount tells you how much the building will sink back later."
        ),
        "formulas_latex": [
            r"A_i = \int \alpha \, dz \text{ over layer } i = z_i \alpha_i - z_{i-1} \alpha_{i-1} \text{, } \alpha \text{ for the chosen point}",
            r"s_{c0} = \sum \frac{p_c A_i}{E_{ci}}, \quad s_c = \psi_c s_{c0}",
            r"E_m = \frac{\sum A_i}{\sum A_i / E_{ci}}",
            r"\sigma_n = \alpha(z_n) p_c",
            r"\delta_n = \frac{\Delta s_n}{s_{c0}} \text{, } \Delta s_n \text{ from the lowest } \Delta z",
        ],
    },
    "mechanical/C-3005": {
        "group": "foundation-settlement",
        "slug": "c-3005-recompression-settlement",
        "featured_case": "C-3005-V1",
        "guidance": (
            "Use this after the pit rebound is known. The building presses the ground back, and it ends a bit "
            "lower than the rebound alone would say. If the building is heavier than the soil you dug out, "
            "add the settlement of the rest."
        ),
        "formulas_latex": [
            r"p_r = \min(p, p_c), \quad p_0 = p - p_r",
            r"s_r = \frac{\psi s_c p_r}{p_c}",
            r"\psi = 1.19 \text{ for clay, } 1.10 \text{ for sand, or } \psi_t \text{ from a test}",
            r"s = s_r + s_2",
            r"R = \frac{p_r}{p_c}",
        ],
    },
    "mechanical/C-3006": {
        "group": "foundation-settlement",
        "slug": "c-3006-rock-below-soil",
        "featured_case": "C-3006-V1",
        "guidance": (
            "Use this when rock lies close below the footing. The stress cannot spread, so the soil above the "
            "rock settles more. A sloping rock face is worse, because one side of the building then sinks "
            "more than the other."
        ),
        "formulas_latex": [
            r"r_h = \frac{h}{b}",
            r"s_{gz} = \beta_{gz} s_z",
            r"\beta_{gz} = 1.26, 1.17, 1.12, 1.09, 1.00 \text{ at } r_h = 0.5, 1.0, 1.5, 2.0, 2.5",
            r"K_w = 1 \text{ when } i \le i_a \text{, for } i > 10 \% \text{ and } h > 1.5 \text{ m}",
        ],
    },
    "mechanical/C-3007": {
        "group": "foundation-settlement",
        "slug": "c-3007-raft-settlement-rebound",
        "featured_case": "C-3007-V1",
        "guidance": (
            "Use this for a building on a raft in a deep pit. When the pit is dug, the ground below rises a "
            "little. The new building first presses it back, and only the weight above that of the old soil "
            "squeezes the ground for the first time. The answer adds both parts."
        ),
        "formulas_latex": [
            r"s = s_1 + s_2",
            r"s_1 = \psi_r \sum \min(p, p_c) \frac{A_i}{E_{ri}} \text{ for the layers down to } z_r",
            r"s_2 = \psi \sum p_0 \frac{A_i}{E_{si}}, \quad p_0 = p - p_c \ge 0",
            r"A_i = z_i \alpha_i - z_{i-1} \alpha_{i-1}",
            r"z_r = z_m \text{, or } d \text{ without local records}",
            r"E_m = \frac{\sum A_i}{\sum A_i / E_{si}}, \quad \psi = \psi_s \text{ from GB 50007, Table 5.3.5, by } E_m \text{ and } \frac{p_0}{f_{ak}}",
        ],
    },
    "mechanical/C-3008": {
        "group": "foundation-settlement",
        "slug": "c-3008-raft-settlement-modulus",
        "featured_case": "C-3008-V1",
        "guidance": (
            "Use this for a tall building on a large raft or box when you know the deformation modulus from "
            "load tests. Read the settlement factors for your raft from the code table and enter one for each "
            "layer. The page also says how deep the layers must go."
        ),
        "formulas_latex": [
            r"z_n = (z_m + \xi b) \beta",
            r"m = \frac{2 z_l}{b}",
            r"s = p_k b \eta \sum \frac{\delta_i - \delta_{i-1}}{E_{0i}}, \quad \delta_0 = 0",
            r"\eta = 1.00, 0.95, 0.90, 0.80, 0.75, 0.70 \text{ for } m \le 0.5, 1, 2, 3, 5 \text{ and above}",
            r"E_m = \frac{\delta_n}{\sum (\delta_i - \delta_{i-1}) / E_{0i}}",
        ],
    },
    "mechanical/C-3009": {
        "group": "foundation-settlement",
        "slug": "c-3009-floor-load-settlement",
        "featured_case": "C-3009-V1",
        "guidance": (
            "Use this for a hall where heavy goods or new fill lie beside the columns. The load pulls the "
            "inner edge of each footing down, and the columns lean inward. Then the crane rails move closer "
            "together."
        ),
        "formulas_latex": [
            r"q_{eq} = 0.8 \left( \sum \beta_i q_i - \sum \beta_i p_i \right)",
            r"b_q = 5 b",
            r"s_g = \sum \frac{q_{eq} A_i}{E_{si}}, \quad A_i = \int \alpha_A \, dz \text{ over layer } i",
            r"G = \int (\alpha_A - \alpha_B) \, dz \text{ from } d \text{ to } z_n",
            r"s_a = \frac{0.008 b \int \alpha_A \, dz}{G} \text{, or } s_t \text{ when given}",
            r"\eta = \frac{s_g}{s_a}",
        ],
    },
    "mechanical/C-3010": {
        "group": "foundation-settlement",
        "slug": "c-3010-round-footing-settlement",
        "featured_case": "C-3010-V1",
        "guidance": (
            "Use this for the round or ring-shaped footing of a tower, a mast or a chimney. A moment presses "
            "one edge deeper than the other, and the tower leans. The answer gives the settlement in the "
            "middle and at both edges, and the tilt."
        ),
        "formulas_latex": [
            r"p_M = \frac{M}{W}, \quad W = \frac{\pi (d^4 - d_i^4)}{32 d}",
            r"s = \psi p_0 \sum \frac{A_i}{E_{si}} \text{ below } r_m, \quad r_m = 0 \text{, or } \frac{d + d_i}{4} \text{ for a ring}",
            r"s_1 = \psi \sum \frac{p_0 A_{ei} + p_M A_{mi}}{E_{si}}, \quad s_2 \text{ with } -p_M",
            r"A = \int \alpha \, dz \text{ over the layer, } \alpha \text{ from Boussinesq, circle less hole}",
            r"m_{\theta} = \frac{s_1 - s_2}{d}",
            r"\psi = \psi_s \text{ from GB 50007, Table 5.3.5, by } E_m \text{ and } \frac{p_0}{f_{ak}}",
        ],
    },
    "mechanical/C-3101": {
        "group": "foundation-settlement",
        "slug": "c-3101-elastic-settlement",
        "featured_case": "C-3101-V1",
        "guidance": (
            "Use this for a first estimate on deep, even ground, and for the quick part of the settlement of "
            "clay. The modulus decides the result, and it is hard to measure, so try a low and a high value. "
            "A stiff footing settles evenly, a little less than the centre of a flexible one."
        ),
        "formulas_latex": [
            r"S = \frac{p B (1 - \nu^2)}{E} I D_f",
            r"m = \frac{L}{B}: \; I_k = \frac{1}{\pi} \left[ m \operatorname{arsinh} \frac{1}{m} + \operatorname{arsinh} m \right], \quad I_c = 2 I_k",
            r"I_m = I_c + \frac{2 \left[ 1 + m^3 - (1 + m^2)^{3/2} \right]}{3 \pi m}",
            r"\text{circle: } I_c = 1, \quad I_k = \frac{2}{\pi}, \quad I_m = \frac{8}{3 \pi}",
            r"S_r = 0.8 S_c",
        ],
    },
    "mechanical/C-3102": {
        "group": "foundation-settlement",
        "slug": "c-3102-schmertmann-settlement",
        "featured_case": "C-3102-V1",
        "guidance": (
            "Use this for footings on sand, where samples for a compression test cannot be taken. The moduli "
            "come from blow counts or cone tests. Most of the settlement comes from the sand at about half to "
            "one width below the base. Sand also creeps, so look at the value after some years too."
        ),
        "formulas_latex": [
            r"\Delta p = p - p_o, \quad \lambda = \frac{L_f / B_f - 1}{9}, \quad 0 \le \lambda \le 1",
            r"I_{zB} = 0.1 + 0.1 \lambda, \quad D_{IP} = B_f (0.5 + 0.5 \lambda), \quad D_I = B_f (2 + 2 \lambda)",
            r"I_{zp} = 0.5 + 0.1 \sqrt{\frac{\Delta p}{p_{op}}}, \quad p_{op} = p_o + \gamma' D_{IP}",
            r"X = 1.25 + 0.5 \lambda \text{ from blow counts or cone tests}, \quad \text{otherwise } 1",
            r"C_1 = 1 - 0.5 \frac{p_o}{\Delta p} \ge 0.5, \quad C_2 = 1 + 0.2 \lg \frac{t}{0.1}",
            r"S_i = C_1 C_2 \Delta p \sum \frac{h_i I_z}{X E_i}, \quad S_0 \text{ the same with } C_2 = 1",
        ],
    },
    "mechanical/C-3103": {
        "group": "foundation-settlement",
        "slug": "c-3103-hough-settlement",
        "featured_case": "C-3103-V1",
        "guidance": (
            "Use this for a quick settlement of a bridge or building footing when you only have blow counts. "
            "Enter each layer with its kind of soil. The result is usually on the high side."
        ),
        "formulas_latex": [
            r"N_{ci} = N_i \sqrt{\frac{95.76}{\sigma_{0i}}} \text{, at most } 2 N_i \text{; } N_{ci} = N_i \text{ when corrected}",
            r"C_i \text{ from the curve of the soil at } N_{ci}",
            r"s_i = \frac{H_i}{C_i} \log \frac{\sigma_{0i} + \Delta \sigma_i}{\sigma_{0i}}",
            r"s = \sum s_i",
        ],
    },
    "mechanical/C-3104": {
        "group": "foundation-settlement",
        "slug": "c-3104-spt-settlement",
        "featured_case": "C-3104-V1",
        "guidance": (
            "Use this for a footing on sand by the Indian code. You need only the corrected blow count, the "
            "width and the pressure. Water close to the base can double the settlement."
        ),
        "formulas_latex": [
            r"s_u = c(N) f(B) \text{ from Figure 9}",
            r"s_d = \frac{s_u p}{98.07 \text{ kPa}}",
            r"W = 0.5 + \frac{0.5 d_w}{B} \text{, at most } 1",
            r"s = \frac{s_d}{W}",
            r"p_a = \frac{98.07 \text{ kPa} \cdot s_a W}{s_u}",
        ],
    },
    "mechanical/C-3105": {
        "group": "foundation-settlement",
        "slug": "c-3105-primary-consolidation",
        "featured_case": "C-3105-V1",
        "guidance": (
            "Use this for clay below the water table, with values from an oedometer test. Clay that carried "
            "more in the past, for example below ice or an old building, settles only little up to that "
            "stress. Beyond it the settlement grows about five to ten times faster."
        ),
        "formulas_latex": [
            r"p_f = p_i + \Delta p, \quad p_c = p_i \text{ when not given}",
            r"S_r = \sum \frac{H_i C_r}{1 + e_0} \lg \frac{\min(p_f, p_c)}{p_i}",
            r"S_v = \sum \frac{H_i C_c}{1 + e_0} \lg \frac{\max(p_f, p_c)}{p_c}",
            r"S_{oed} = S_r + S_v, \quad S_f = \lambda S_{oed}",
            r"\varepsilon = \frac{S_{oed}}{H}",
        ],
    },
    "mechanical/C-3106": {
        "group": "foundation-settlement",
        "slug": "c-3106-skempton-bjerrum",
        "featured_case": "C-3106-V1",
        "guidance": (
            "Use this after the settlement from oedometer tests. In the test the clay cannot move sideways, "
            "but below a footing it can. Stiff clay that was loaded before settles much less than the test "
            "says."
        ),
        "formulas_latex": [
            r"\alpha = \frac{\int \sigma_3 \, dz}{\int \sigma_1 \, dz} \text{ over the clay, below the centre}",
            r"\text{circle: } \lambda = A + \alpha (1 - A)",
            r"\text{strip: } N = \frac{\sqrt{3}}{2} \left( A - \frac{1}{3} \right) + \frac{1}{2}, \quad \lambda = N + \alpha (1 - N)",
            r"S_c = \lambda S_{oed}, \quad S_f = S_i + S_c",
            r"r_H = \frac{H_t}{B}",
        ],
    },
    "mechanical/C-3107": {
        "group": "foundation-settlement",
        "slug": "c-3107-secondary-compression",
        "featured_case": "C-3107-V1",
        "guidance": (
            "Use this for soft organic clay and peat. Even after the extra water has left, these soils go on "
            "sinking for many years. Enter the end of the first phase and the life of the building."
        ),
        "formulas_latex": [
            r"n_t = \log \frac{t}{t_p}",
            r"C_{\alpha,i} = r_\alpha C_i, \quad r_\alpha = 1 \text{ when measured}",
            r"s_s = \sum \frac{H_i C_{\alpha,i}}{1 + e_i} n_t",
            r"s_{10} = \frac{s_s}{n_t}, \quad \varepsilon_s = \frac{s_s}{\sum H_i}",
            r"v_s = \frac{s_{10}}{t \ln 10}",
        ],
    },
    "mechanical/C-3109": {
        "group": "foundation-settlement",
        "slug": "c-3109-depth-rigidity-correction",
        "featured_case": "C-3109-V1",
        "guidance": (
            "Use this when you worked out a settlement as if the base were at the surface and flexible. A "
            "deep base settles less, because the soil above helps to carry. A stiff raft settles less in its "
            "middle."
        ),
        "formulas_latex": [
            r"S_f = S_i + S_c",
            r"S_d = I_D k_r S_f",
            r"I_D = \frac{w_m(D)}{w_m(0)} \text{, } w_m \text{ from Mindlin's solution, mean over the base}",
            r"k_r = 0.8 \text{ for a rigid foundation, } 1 \text{ for a flexible one}",
            r"r_D = \frac{D}{\sqrt{B L}}",
        ],
    },
    "mechanical/C-3110": {
        "group": "foundation-settlement",
        "slug": "c-3110-settlement-on-rock",
        "featured_case": "C-3110-V1",
        "guidance": (
            "Use this for a footing that stands on rock. The strength of the rock and the cracks in it both "
            "count. The result gives how far the footing sinks."
        ),
        "formulas_latex": [
            r"\delta_v = \frac{C_d\,\Delta\sigma_v\,B_f\,(1 - \nu^2)}{\alpha_E\,E_{IR}}",
            r"\alpha_E = \max(0.0231\,RQD - 1.32,\ 0.15)",
            r"E_m = \alpha_E\,E_{IR}",
        ],
    },
    "mechanical/C-3201": {
        "group": "foundation-settlement",
        "slug": "c-3201-degree-of-consolidation",
        "featured_case": "C-3201-V1",
        "guidance": (
            "Use this to plan how long a preload must stay, or when a floor can be finished. The time grows "
            "with the square of the drainage path, so a sand seam in the middle of the clay cuts it to a "
            "quarter. Check on site with settlement marks."
        ),
        "formulas_latex": [
            r"H_d = \frac{H}{2} \text{ with drainage at both faces}, \quad H \text{ at one}",
            r"T_v = \frac{c_v t}{H_d^2}",
            r"U = 1 - \sum_{k=0}^{\infty} \frac{2}{M^2} e^{-M^2 T_v}, \quad M = \frac{\pi (2 k + 1)}{2}",
            r"S_t = U S_f, \quad S_e = S_f - S_t",
            r"t_w = \frac{T_w H_d^2}{c_v}, \quad U(T_w) = U_w",
        ],
    },
    "mechanical/C-3203": {
        "group": "foundation-settlement",
        "slug": "c-3203-staged-loading-consolidation",
        "featured_case": "C-3203-V1",
        "guidance": (
            "Use this when soft ground is loaded step by step, for example with a sand fill. It shows how far "
            "the ground has settled at any day and how much stronger it has become. Then you can tell when "
            "the next step is safe."
        ),
        "formulas_latex": [
            r"\beta_v = \frac{\pi^2 c_v}{4 H^2}, \quad \beta_r = \frac{8 c_h}{F d_e^2}, \quad \beta = \beta_v + \beta_r",
            r"\alpha = \frac{8}{\pi^2} \text{, or } 1 \text{ with radial flow only}",
            r"q_i = \frac{\Delta p_i}{t_{bi} - t_{ai}}, \quad T_i = \min(t, t_{bi})",
            r"g_i = \frac{\alpha}{\beta} \left( e^{-\beta (t - T_i)} - e^{-\beta (t - t_{ai})} \right)",
            r"\Delta \sigma_e = \sum q_i (T_i - t_{ai} - g_i)",
            r"U_t = \frac{\Delta \sigma_e}{p_s}, \quad U_p = \frac{\Delta \sigma_e}{p_t}, \quad s_t = U_t s_f",
            r"\Delta \tau = \Delta \sigma_e \tan \varphi_{cu}",
        ],
    },
    "mechanical/C-3204": {
        "group": "foundation-settlement",
        "slug": "c-3204-vertical-drains",
        "featured_case": "C-3204-V1",
        "guidance": (
            "Use this to choose the spacing of drains in soft clay. Close drains give the water a short way "
            "out, so the clay settles in months and not in years. Pushing the drains in smears the clay "
            "around them, and this slows the water down."
        ),
        "formulas_latex": [
            r"d_w = d_s \text{, or } \frac{2 (b_d + \delta_d)}{\pi} \text{ for a band drain}",
            r"d_e = 1.05 l \text{ in triangles, } 1.13 l \text{ in squares, } n = \frac{d_e}{d_w}",
            r"F_n = \ln n - \frac{3}{4} \text{ for } n \ge 15",
            r"F_n = \frac{n^2}{n^2 - 1} \ln n - \frac{3 n^2 - 1}{4 n^2} \text{ for } n < 15",
            r"F_s = (k_r - 1) \ln s_r, \quad F_r = \frac{\pi^2 L^2 k_h}{4 q_w}",
            r"F = F_n + F_s + F_r, \quad \beta_r = \frac{8 c_h}{F d_e^2}",
            r"U_r = 1 - e^{-\beta_r t}",
            r"U = 1 - \frac{8}{\pi^2} e^{-\left( \beta_r + \frac{\pi^2 c_v}{4 H^2} \right) t} \text{ with vertical flow, else } U_r",
            r"t_w \text{ from } U(t_w) = U_w",
        ],
    },
    "mechanical/C-3205": {
        "group": "foundation-settlement",
        "slug": "c-3205-final-settlement-forecast",
        "featured_case": "C-3205-V1",
        "guidance": (
            "Use this when you have measured how a building or a fill sinks over time. The result tells how "
            "far it will sink in the end and how much is still to come."
        ),
        "formulas_latex": [
            r"\text{hyperbolic: } \frac{t - t_0}{s - s_0} = a + b\,(t - t_0)",
            r"s_f = s_0 + \frac{1}{b}",
            r"\text{Asaoka: } s_n = \beta_0 + \beta_1\,s_{n-1}",
            r"s_f = \frac{\beta_0}{1 - \beta_1}",
            r"c_v = -\frac{4\,H_d^2\,\ln\beta_1}{\pi^2\,\Delta t}",
            r"U = \frac{s_{last}}{s_f}",
        ],
    },
    "mechanical/C-3301": {
        "group": "foundation-settlement",
        "slug": "c-3301-building-settlement-limits",
        "featured_case": "C-3301-V1",
        "guidance": (
            "Use this to judge the settlements that you have calculated. A building seldom suffers from "
            "settling as a whole. It cracks when one part sinks more than the next. The answer compares the "
            "difference between two points with the limits of the Chinese code."
        ),
        "formulas_latex": [
            r"\Delta s = |s_1 - s_2|, \quad \theta = \frac{\Delta s}{l}, \quad \eta = \frac{\theta}{\theta_a}, \quad \Delta s_a = \theta_a l",
            r"\text{frame: } \theta_a = 0.002 \text{, high compressibility } 0.003",
            r"\text{infilled edge columns: } 0.0007, 0.001 \text{; free structure: } 0.005",
            r"\text{masonry wall: } 0.002, 0.003",
            r"\text{whole building: } 0.004, 0.003, 0.0025, 0.002 \text{ for } H_g \le 24, \le 60, \le 100, > 100 \text{ m}",
        ],
    },
    "mechanical/C-3302": {
        "group": "foundation-settlement",
        "slug": "c-3302-tower-settlement-limits",
        "featured_case": "C-3302-V1",
        "guidance": (
            "Use this to find how far a tower, a mast or a wind turbine may settle and lean. Tall structures "
            "bear much less tilt than low ones, because their top moves with it. Enter the settlements of two "
            "opposite edges to check the tilt, or the difference between separate footings."
        ),
        "formulas_latex": [
            r"\tan \theta = \frac{|s_1 - s_2|}{b}",
            r"\text{tower: } s_a = 400 \text{ to } 150 \text{ mm}, \quad \theta_a = 0.008 \text{ to } 0.001 \text{ by the height } H",
            r"\text{petrochemical: } s_a = 200 \text{ mm}, \quad \theta_a = 0.004 \text{, fractionating with } d_0 > 3.2 \text{ m: } 0.0025",
            r"\text{wind turbine: } s_a = 100 \text{ mm}, \quad \theta_a = 0.004",
            r"\Delta s_a = 0.002 l, \; 0.003 l \text{ or } 0.005 l",
            r"\eta_s = \frac{s}{s_a}, \quad \eta_\theta = \frac{\tan \theta}{\theta_a}, \quad \eta_d = \frac{\Delta s}{\Delta s_a}",
        ],
    },
    "mechanical/C-3303": {
        "group": "foundation-settlement",
        "slug": "c-3303-bridge-angular-distortion",
        "featured_case": "C-3303-V1",
        "guidance": (
            "Use this to see whether a bridge stands the settlement of its supports. What counts is the "
            "difference between two neighbours over the length of the span. Short spans are the critical "
            "ones."
        ),
        "formulas_latex": [
            r"\Delta_j = \max(s_j, s_{j+1}) \text{, or } |s_j - s_{j+1}| \text{ when calculated}",
            r"\theta = \max \frac{\Delta_j}{x_{j+1} - x_j}",
            r"\theta_a = 0.004 \text{ for continuous spans, } 0.005 \text{ for single spans}",
            r"\eta = \frac{\theta}{\theta_a}, \quad \Delta_a = \theta_a \min(x_{j+1} - x_j)",
            r"\eta_h = \frac{\delta_h}{38 \text{ mm}}",
        ],
    },
    "mechanical/C-3304": {
        "group": "foundation-settlement",
        "slug": "c-3304-allowed-settlement",
        "featured_case": "C-3304-V1",
        "guidance": (
            "Use this to compare a settlement with the limits of the Indian or the Hong Kong code. Both the "
            "largest value and the difference between two columns must be small enough. Brick walls crack "
            "much earlier than steel frames."
        ),
        "formulas_latex": [
            r"\theta = \frac{\Delta s}{L}",
            r"\eta = \max \left( \frac{s}{s_a}, \frac{\theta}{\theta_a} \right), \quad \Delta s_a = \theta_a L",
            r"s_a \text{ and } \theta_a \text{ from Table 1 of IS 1904; Hong Kong: } s_a = 30 \text{ mm, } \theta_a = \frac{1}{500}",
            r"\eta_w = 500 \theta_w",
            r"\text{bearing walls: } \theta_a \text{ from } \frac{1}{5000} \text{ at } \frac{L}{H} = 2 \text{ to } \frac{1}{2500} \text{ at } \frac{L}{H} = 7",
        ],
    },
    "mechanical/C-3305": {
        "group": "foundation-settlement",
        "slug": "c-3305-footing-tilt-settlement",
        "featured_case": "C-3305-V1",
        "guidance": (
            "Use this to see how far a stiff footing leans under a moment, for example from wind on a mast. "
            "The ground is treated as one elastic body. For a quick load use the undrained modulus, for a "
            "lasting load the lower drained one. If one edge lifts off, the real tilt is larger."
        ),
        "formulas_latex": [
            r"G = \frac{E}{2 (1 + \nu)}, \quad b = \min(B, L), \quad l = \max(B, L)",
            r"K_z = \frac{G l}{1 - \nu} \left( 0.73 + 1.54 \left( \frac{b}{l} \right)^{0.75} \right)",
            r"\text{along } b: \; K = \frac{G}{1 - \nu} \left( \frac{l b^3}{12} \right)^{0.75} \left( \frac{l}{b} \right)^{0.25} \left( 2.4 + 0.5 \frac{b}{l} \right)",
            r"\text{along } l: \; K = \frac{G}{1 - \nu} \left( \frac{b l^3}{12} \right)^{0.75} 3 \left( \frac{l}{b} \right)^{0.15}",
            r"s_0 = \frac{N}{K_z}, \quad \theta_B = \frac{M_B}{K_B}, \quad \theta_L = \frac{M_L}{K_L}",
            r"s_{max}, s_{min} = s_0 \pm \frac{\theta_B B + \theta_L L}{2}",
        ],
    },
    "mechanical/C-3306": {
        "group": "foundation-settlement",
        "slug": "c-3306-tower-lean",
        "featured_case": "C-3306-V1",
        "guidance": (
            "Use this when a tower, column or stack has sunk more on one side. A small tilt at the base moves "
            "the top a lot. The leaning weight then bends the tower further, and soft ground lets it lean "
            "even more."
        ),
        "formulas_latex": [
            r"\theta_1 = \frac{\Delta s}{b}",
            r"\lambda_c = \frac{K_\varphi}{G h_g}, \quad k_a = \frac{1}{1 - 1 / \lambda_c} \text{, or } 1 \text{ without } K_\varphi",
            r"\theta = k_a \theta_1",
            r"u_t = \theta H, \quad e_g = \theta h_g",
            r"\Delta M = G e_g, \quad \Delta p = \frac{\Delta M}{W}, \quad r_M = \frac{\Delta M}{M_w}",
        ],
    },
    "mechanical/C-4001": {
        "group": "foundation-footings",
        "slug": "c-4001-plain-footing-height",
        "featured_case": "C-4001-V1",
        "guidance": (
            "Use this for small houses and walls, where a footing without steel is cheaper. The footing has "
            "to be high enough for its overhang, so that the load spreads inside the material and no part of "
            "it bends. When the height gets too large, change to a reinforced footing with mechanical/C-4005."
        ),
        "formulas_latex": [
            r"H_0 = \frac{b_2}{\tan \alpha}, \quad b_2 = \frac{b - b_0}{2}",
            r"\tan \alpha = \text{allowed overhang over height, by material and } p_k",
            r"\eta = \frac{H_0}{H}, \quad b_{max} = b_0 + 2 H \tan \alpha",
        ],
    },
    "mechanical/C-4002": {
        "group": "foundation-footings",
        "slug": "c-4002-plain-footing-shear",
        "featured_case": "C-4002-V1",
        "guidance": (
            "Use this when the soil below a plain footing is strong and the pressure goes above 300 kPa. The "
            "usual rule for the height covers bending only. If the shear is too large, make the footing "
            "higher or change to a reinforced one."
        ),
        "formulas_latex": [
            r"V_s = p_j b_2 l",
            r"V_c = 0.366 f_t A, \quad A = l H_0",
            r"\eta = \frac{V_s}{V_c}, \quad H_{min} = \eta H_0, \quad b_{max} = \frac{b_2}{\eta}",
        ],
    },
    "mechanical/C-4003": {
        "group": "foundation-footings",
        "slug": "c-4003-plain-footing-aci",
        "featured_case": "C-4003-V1",
        "guidance": (
            "Use this for a footing without steel bars below a column or a wall. The part that sticks out "
            "bends like a short shelf, and only its thickness makes it strong. The result also tells you the "
            "thickness you need."
        ),
        "formulas_latex": [
            r"q_u = \frac{P_u}{B L}, \quad h = t - 2 \text{ in. for concrete cast against soil}",
            r"f_b = 3 q_u \left( \frac{a}{h} \right)^2, \quad \eta_m = \frac{f_b}{0.65 \cdot 5 \sqrt{f_c'}} \text{ (psi)}",
            r"\eta_v = \frac{q_u (a - h) / h}{0.65 \cdot \frac{4}{3} \sqrt{f_c'}}",
            r"\eta_p = \frac{q_u (B L - (c_1 + h) (c_2 + h))}{0.65 v_n b_o h}, \quad b_o = 2 (c_1 + c_2 + 2 h)",
            r"v_n = \left( \frac{4}{3} + \frac{8}{3 \beta_c} \right) \sqrt{f_c'} \le 2.66 \sqrt{f_c'}, \quad \beta_c = \text{long over short side of the column}",
            r"\eta_b = \frac{P_u}{0.65 \cdot 0.85 f_c' k c_1 c_2}, \quad k = \sqrt{\frac{A_2}{A_1}} \le 2",
            r"t_n = a \sqrt{\frac{3 q_u}{0.65 \cdot 5 \sqrt{f_c'}}} + 2 \text{ in.}",
            r"\eta = \max(\eta_m, \eta_v, \eta_p, \eta_b)",
        ],
    },
    "mechanical/C-4004": {
        "group": "foundation-footings",
        "slug": "c-4004-plain-footing-eurocode",
        "featured_case": "C-4004-V1",
        "guidance": (
            "Use this for a small footing without bars below a wall or a column, to Eurocode 2. The overhang "
            "bends upwards like a short bracket, and the concrete alone must hold the pull at its lower face. "
            "More pressure or weaker concrete needs a thicker footing. If it gets too thick, reinforce it."
        ),
        "formulas_latex": [
            r"n = \frac{1}{0.85} \sqrt{\frac{3 \sigma_{gd}}{f_{ctd}}}, \quad h_{req} = n a",
            r"f_{ctd} = \alpha_{ct} \frac{0.7 f_{ctm}}{\gamma_c}",
            r"f_{ctm} = 0.30 f_{ck}^{2/3} \text{, above C50: } 2.12 \ln \left( 1 + \frac{f_{ck} + 8}{10} \right)",
            r"h_2 = 2 a, \quad \tan \theta = n, \quad \eta = \frac{h_{req}}{h_F}, \quad a_{max} = \frac{h_F}{n}",
        ],
    },
    "mechanical/C-4005": {
        "group": "foundation-footings",
        "slug": "c-4005-wall-strip-footing",
        "featured_case": "C-4005-V1",
        "guidance": (
            "Use this for the slab of a strip footing below a wall. Shear decides the thickness, because such "
            "slabs have no stirrups; the moment then gives the steel across the wall. For a wide footing with "
            "a light load the smallest steel decides. Put the distribution steel on top of the main bars, "
            "along the wall."
        ),
        "formulas_latex": [
            r"b_1 = \frac{b - b_w}{2}, \quad a_1 = b_1, \text{ for a brick wall } a_1 = b_1 + \frac{l_b}{4}",
            r"V_s = b_1 (p_m - g), \quad p_m = \text{mean pressure on the overhang}",
            r"V_c = 0.7 \beta_{hs} f_t h_0, \quad \beta_{hs} = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
            r"M = \frac{a_1^2 (2 p_{max} + p - 3 g)}{6}, \quad p = p_{max} - (p_{max} - p_{min}) \frac{a_1}{b}",
            r"A_{s1} = \frac{M}{0.9 f_y h_0}, \quad A_{smin} = 0.0015 h, \quad A_s = \max(A_{s1}, A_{smin}), \quad A_{sd} = 0.15 A_s",
        ],
    },
    "mechanical/C-4006": {
        "group": "foundation-footings",
        "slug": "c-4006-aci-wall-footing",
        "featured_case": "C-4006-V1",
        "guidance": (
            "Use this for a strip footing below a wall to the American code of 1995, which is free to read. "
            "The soil sets the width with the loads as they are; the concrete and the bars are checked with "
            "the loads times their factors. The thickness usually follows from the shear, since such footings "
            "get no stirrups."
        ),
        "formulas_latex": [
            r"q_s = \frac{D + L}{b}, \quad b_{req} = \frac{D + L}{q_a}, \quad \eta_s = \frac{q_s}{q_a}",
            r"q_u = \frac{1.4 D + 1.7 L}{b}, \quad b_1 = \frac{b - b_w}{2}, \quad d = h - a_s",
            r"V_u = q_u (b_1 - d), \quad V_c = 0.85 \cdot 2 \sqrt{f_c} \, d \text{ (psi)}, \quad \eta = \frac{V_u}{V_c}",
            r"M_u = \frac{q_u b_1^2}{2} \text{, for masonry } b_1 + \frac{b_w}{4} \text{ in place of } b_1",
            r"M_u = 0.9 A_{s1} f_{yk} \left( d - \frac{x_a}{2} \right), \quad x_a = \frac{A_{s1} f_{yk}}{0.85 f_c}",
            r"A_{smin} = 0.0018 h \text{ for bars of 414 MPa}, \; 0.0020 h \text{ for weaker ones}",
            r"A_s = \max(A_{s1}, A_{smin}), \quad s_{max} = \min(3 h, 457 \text{ mm})",
        ],
    },
    "mechanical/C-4101": {
        "group": "foundation-footings",
        "slug": "c-4101-footing-punching",
        "featured_case": "C-4101-V1",
        "guidance": (
            "Use this to find the thickness of a footing below a column. The column tries to push a cone out "
            "of the footing, and the soil outside this cone loads its faces. Check the side with the larger "
            "overhang and, with a moment, the side with the higher pressure. Check every step of a stepped "
            "footing too."
        ),
        "formulas_latex": [
            r"F_l = p_j A_l, \quad F_c = 0.7 \beta_{hp} f_t a_m h_0, \quad \eta = \frac{F_l}{F_c}",
            r"a_b = a_t + 2 h_0, \quad a_m = \frac{a_t + a_b}{2}",
            r"A_l = c l - s^2, \quad c = \frac{b - b_t}{2} - h_0, \quad s = \frac{l - a_b}{2} \le c",
            r"A_l = c (a_b + c) \text{ for } s > c",
            r"\beta_{hp} = 1.0 \text{ for } h \le 800 \text{ mm}, \quad 0.9 \text{ for } h \ge 2000 \text{ mm}, \text{ linear between}",
        ],
    },
    "mechanical/C-4102": {
        "group": "foundation-footings",
        "slug": "c-4102-footing-column-shear",
        "featured_case": "C-4102-V1",
        "guidance": (
            "Use this for a narrow footing, where the punching cone would reach past the sides. The overhang "
            "then shears off along the whole width at the column face. Steps and slopes make the section "
            "smaller, so enter the shape of the top. For wider footings punching decides, see "
            "mechanical/C-4101."
        ),
        "formulas_latex": [
            r"V_s = p_j A_j, \quad A_j = \frac{l (b - b_t)}{2}",
            r"V_c = 0.7 \beta_{hs} f_t A_0, \quad A_0 = b_e h_0, \quad \eta = \frac{V_s}{V_c}",
            r"\beta_{hs} = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
            r"\text{stepped: } b_e = \frac{l (h_0 - h_1) + b_2 h_1}{h_0}",
            r"\text{sloped: } b_e = l \left[ 1 - 0.5 \frac{h_1}{h_0} \left( 1 - \frac{b_2}{l} \right) \right]",
        ],
    },
    "mechanical/C-4103": {
        "group": "foundation-footings",
        "slug": "c-4103-footing-moments",
        "featured_case": "C-4103-V1",
        "guidance": (
            "Use this for the moments that the bottom bars of a footing have to carry. The base is divided "
            "from the column corners to the footing corners, and each part bends the footing at one column "
            "face. Enter the soil pressures with the weight and the weight itself, or net pressures without "
            "it. The steel follows with mechanical/C-4104."
        ),
        "formulas_latex": [
            r"M_1 = \frac{a_1^2}{12} \left[ (2 l + a_t)(p_{max} + p - 2 g) + (p_{max} - p) l \right]",
            r"M_2 = \frac{(l - a_t)^2 (2 b + b_t)(p_{max} + p_{min} - 2 g)}{48}",
            r"a_1 = \frac{b - b_t}{2}, \quad p = p_{max} - (p_{max} - p_{min}) \frac{a_1}{b}, \quad g = \frac{G}{b l}",
            r"m_1 = \frac{M_1}{l}, \quad m_2 = \frac{M_2}{b}, \quad r = \frac{\max(a_1, (l - a_t) / 2)}{h} \le 2.5",
        ],
    },
    "mechanical/C-4104": {
        "group": "foundation-footings",
        "slug": "c-4104-footing-reinforcement",
        "featured_case": "C-4104-V1",
        "guidance": (
            "Use this for the bars in each direction of a footing slab. Thick footings often need only the "
            "smallest steel. In a long footing the short bars belong closer together near the column, because "
            "the load enters there. Enter the chosen bars to see whether they are enough."
        ),
        "formulas_latex": [
            r"A_{s1} = \frac{M}{0.9 f_y h_0}, \quad A_{smin} = 0.0015 b_e h, \quad A_s = \max(A_{s1}, A_{smin}), \quad a_s = \frac{A_s}{l}",
            r"\text{stepped: } b_e = \frac{l (h_0 - h_1) + b_2 h_1}{h_0}",
            r"\text{sloped: } b_e = l \left[ 1 - 0.5 \frac{h_1}{h_0} \left( 1 - \frac{b_2}{l} \right) \right]",
            r"\omega = \frac{l}{b}, \quad 2 \le \omega \le 3: \; \lambda = 1 - \frac{\omega}{6}, \quad A_{sb} = \lambda A_s \text{ in the middle width } b_b = b",
            r"A_{sp} = \frac{\pi d_s^2}{4} \cdot \frac{l}{s}, \quad \eta = \frac{A_s}{A_{sp}}",
        ],
    },
    "mechanical/C-4105": {
        "group": "foundation-footings",
        "slug": "c-4105-weaker-footing-concrete",
        "featured_case": "C-4105-V1",
        "guidance": (
            "Use this when the column has stronger concrete than the footing below it. Right under the column "
            "the pressure is high. The concrete around it helps, so a small area can carry more than its own "
            "strength."
        ),
        "formulas_latex": [
            r"A_l = a b, \quad p_l = \frac{N}{A_l}",
            r"A_b = (a + 2 c_a) (b + 2 c_b), \quad c = \min(a, b, \text{distance to the edge})",
            r"\beta_l = \sqrt{\frac{A_b}{A_l}}",
            r"N_u = \omega \beta_l \times 0.85 f_c A_l, \quad \omega = 1 \text{ (even) or } 0.75 \text{ (uneven)}",
            r"N_m = 1.35 \beta_c \beta_l f_c A_l, \quad \beta_c = 1 \text{ to C50, } 0.8 \text{ at C80}",
            r"f_{req} = \frac{N}{0.85 \omega \beta_l A_l}, \quad \eta = \frac{N}{N_u}",
        ],
    },
    "mechanical/C-4106": {
        "group": "foundation-footings",
        "slug": "c-4106-footing-detailing",
        "featured_case": "C-4106-V1",
        "guidance": (
            "Use this to go through a footing drawing before it leaves the office. The strength checks do not "
            "cover these rules, yet a reviewer looks at them first. The warning lists every rule that is not "
            "met. Without lean concrete below the footing the cover grows from 40 to 70 mm."
        ),
        "formulas_latex": [
            r"a_s = \frac{\pi d_s^2}{4 s}, \quad \rho = \frac{a_s}{h} \ge 0.15 \, \%",
            r"\rho_d = \frac{d_1^2 / s_1}{d_s^2 / s} \ge 15 \, \%",
            r"c_{min} = 40 \text{ mm on lean concrete}, \quad 70 \text{ mm on soil}",
            r"b \ge 2.5 \text{ m}: \; l_s = 0.9 b, \text{ bars staggered}; \quad \text{otherwise } l_s = b - 2 c",
        ],
    },
    "mechanical/C-4108": {
        "group": "foundation-footings",
        "slug": "c-4108-footing-seismic-factor",
        "featured_case": "C-4108-V1",
        "guidance": (
            "Use this when you check a footing both for normal loads and for an earthquake. The code lets "
            "concrete carry a bit more in an earthquake, because it lasts only seconds. The result shows "
            "which case decides the size."
        ),
        "formulas_latex": [
            r"\text{without earthquake: } S_d \le R_d",
            r"\text{with earthquake: } S_E \le \frac{R_d}{\gamma_{RE}}",
            r"\gamma_{RE} = 0.75 \text{ bending, } 0.85 \text{ shear and punching, } 1.0 \text{ local pressure}",
            r"R_n = \max(S_d, \gamma_{RE} S_E)",
        ],
    },
    "mechanical/C-4109": {
        "group": "foundation-footings",
        "slug": "c-4109-uplift-top-bars",
        "featured_case": "C-4109-V1",
        "guidance": (
            "Use this for footings that are pulled up. The slab then bends the other way, and the tension is "
            "at its top, where ordinary footings have no bars. Take the soil weight from the uplift check, "
            "without its safety factor."
        ),
        "formulas_latex": [
            r"p = \frac{1.35 G}{b l}",
            r"M_1 = \frac{a_1^2 (2 l + a_t) p}{6}, \quad a_1 = \frac{b - b_t}{2}",
            r"M_2 = \frac{(l - a_t)^2 (2 b + b_t) p}{24}",
            r"a_{m1} = \frac{M_1}{0.9 f_y h_0 l}, \quad a_{m2} = \frac{M_2}{0.9 f_y h_0 b}, \quad a_{min} = \rho_{min} h",
            r"a_{s1} = \max(a_{m1}, a_{min}), \quad a_{s2} = \max(a_{m2}, a_{min})",
        ],
    },
    "mechanical/C-4201": {
        "group": "foundation-footings",
        "slug": "c-4201-aci-footing-pressure",
        "featured_case": "C-4201-V1",
        "guidance": (
            "Start a footing design to the American code here. The soil sets the size of the base with the "
            "loads as they are. The concrete is then checked with the loads times their factors. The answer "
            "also shows where to check moment, shear and punching, and gives the square that stands for a "
            "round column."
        ),
        "formulas_latex": [
            r"P_u = 1.4 D + 1.7 L_l, \quad q_u = \frac{P_u}{B L}",
            r"q_s = \frac{D + L_l}{B L}, \quad A_{req} = \frac{D + L_l}{q_a}, \quad \eta_s = \frac{q_s}{q_a}",
            r"\text{round or many-sided column: } c_{1e} = c_{2e} = \sqrt{A_c}",
            r"l_1 = \frac{L - c_{1e}}{2}, \quad l_2 = \frac{B - c_{2e}}{2}, \quad l_{v1} = l_1 - d, \quad l_{v2} = l_2 - d",
            r"b_0 = 2 (c_{1e} + c_{2e} + 2 d)",
            r"V_u = P_u - q_u (c_{1e} + d)(c_{2e} + d)",
        ],
    },
    "mechanical/C-4202": {
        "group": "foundation-footings",
        "slug": "c-4202-aci-footing-shear",
        "featured_case": "C-4202-V1",
        "guidance": (
            "Use this to see whether a footing is thick enough without stirrups. The column can push a block "
            "out of the footing, or the overhang can shear off across the whole width. Usually the first "
            "check decides. Enter the loads with their load factors."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad d = h - a_s",
            r"V_1 = B l_v \left( q + q_m \left( 1 - \frac{l_v}{L} \right) \right), \quad l_v = \frac{L - c_1}{2} - d, \quad V_2 = L q \left( \frac{B - c_2}{2} - d \right)",
            r"v_{c1} = 0.85 \cdot 2 \sqrt{f_{ck}} \text{ (psi)}, \quad \eta_1 = \frac{V_1}{B d v_{c1}}, \quad \eta_2 = \frac{V_2}{L d v_{c1}}",
            r"b_0 = 2 (c_1 + c_2 + 2 d), \quad V_u = N - q (c_1 + d)(c_2 + d)",
            r"v_u = \frac{V_u}{b_0 d} + \frac{\gamma_v M (c_1 + d)}{2 J_c}",
            r"\gamma_v = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{(c_1 + d) / (c_2 + d)}}",
            r"J_c = \frac{d (c_1 + d)^3}{6} + \frac{(c_1 + d) d^3}{6} + \frac{d (c_2 + d)(c_1 + d)^2}{2}",
            r"v_c = 0.85 k_c \sqrt{f_{ck}}, \quad k_c = \min \left( 4, \; 2 + \frac{4}{\beta_c}, \; \frac{40 d}{b_0} + 2 \right)",
            r"\beta_c = \text{long side over short side of the column}",
        ],
    },
    "mechanical/C-4203": {
        "group": "foundation-footings",
        "slug": "c-4203-aci-footing-steel",
        "featured_case": "C-4203-V1",
        "guidance": (
            "Use this for the bars at the bottom of a footing to the American code. The soil bends each "
            "overhang upwards about the face of the column. In a long footing the short bars must lie closer "
            "together below the column, in a band as wide as the short side."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"A_m: \; M = 0.9 A_m f_{yk} \left( d - \frac{x_a}{2} \right), \quad x_a = \frac{A_m f_{yk}}{0.85 f_{ck} b}, \quad d = h - a_s",
            r"A_{min} = 0.0018 b h \text{ for bars of 414 MPa}, \; 0.0020 b h \text{ for weaker ones}",
            r"A_s = \max(A_m, A_{min}), \quad s_{max} = \min(3 h, 457 \text{ mm})",
            r"\gamma_s = \frac{2}{\beta + 1}, \quad \beta = \frac{\text{long side}}{\text{short side}}, \quad A_{sb} = \gamma_s A_s \text{ (short bars)}, \quad b_s = \text{short side}",
        ],
    },
    "mechanical/C-4204": {
        "group": "foundation-footings",
        "slug": "c-4204-aci-column-dowels",
        "featured_case": "C-4204-V1",
        "guidance": (
            "Use this for the joint between a column and its footing. The concrete below the column can take "
            "a high pressure, because the wide footing around it holds it together. What it cannot take goes "
            "through steel bars across the joint. Some bars are needed even when the concrete is enough."
        ),
        "formulas_latex": [
            r"N_{b1} = 0.70 \cdot 0.85 f_{cc} c_1 c_2, \quad N_{b2} = 0.70 \cdot 0.85 f_{ck} c_1 c_2 k_b",
            r"k_b = \sqrt{\frac{A_2}{c_1 c_2}} \le 2, \quad A_2 = (c_1 + 2 r)(c_2 + 2 r)",
            r"r = \min \left( \frac{L - c_1}{2}, \frac{B - c_2}{2}, 2 h \right)",
            r"N_b = \min(N_{b1}, N_{b2}), \quad N_d = N - N_b, \quad \eta_b = \frac{N}{N_b}",
            r"A_{dmin} = 0.005 c_1 c_2",
            r"A_d = \max \left( \frac{N_d}{0.70 f_{yk}}, \frac{T_u}{0.90 f_{yk}}, A_{dmin} \right)",
            r"A_n = \frac{n \pi \varphi^2}{4}, \quad \eta_d = \frac{A_d}{A_n}",
            r"l_{dc} = \max \left( \frac{0.02 \varphi f_{yk}}{\sqrt{f_{ck}}}, 0.0003 \varphi f_{yk} \right) \text{ (psi), cut by } N_d, \ge 8 \text{ in}",
            r"l_{0c} = 0.0005 f_{yk} \varphi \text{ (psi)} \ge 12 \text{ in}",
        ],
    },
    "mechanical/C-4205": {
        "group": "foundation-footings",
        "slug": "c-4205-aci-footing-anchorage",
        "featured_case": "C-4205-V1",
        "guidance": (
            "Use this to see whether the bars of a footing are long enough beyond the face of the column. In "
            "a small footing thick bars may need more length than there is. Then use thinner bars, or bend "
            "the ends up into a hook."
        ),
        "formulas_latex": [
            r"l_a = \frac{L - c_1}{2} - c_e",
            r"l_d = \frac{3}{40} \frac{f_{yk}}{\sqrt{f_{ck}}} \frac{\beta \gamma}{k} \varphi r_s \text{ (psi)} \ge 12 \text{ in}",
            r"k = \frac{1}{\varphi} \min \left( c + \frac{\varphi}{2}, \frac{a + \varphi}{2} \right) = 1 \text{ to } 2.5, \quad \gamma = 0.8 \text{ up to No. 6 bars}",
            r"l_{dh} = \frac{1200 \varphi}{\sqrt{f_{ck}}} \frac{f_{yk}}{60000} r_s \text{ (psi)} \ge 8 \varphi \text{ and } 6 \text{ in}",
            r"\eta = \frac{l_d}{l_a}, \quad \eta_h = \frac{l_{dh}}{l_a}",
        ],
    },
    "mechanical/C-4301": {
        "group": "foundation-footings",
        "slug": "c-4301-eurocode-footing-punching",
        "featured_case": "C-4301-V1",
        "guidance": (
            "Use this for a footing without stirrups to Eurocode 2. In a footing the worst perimeter often "
            "lies closer than 2d to the column. The soil pressure inside helps, but the concrete is stronger "
            "there too. The calculation tries all distances and keeps the worst."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad d = h - a_s, \quad 0 < a \le 2 d \text{ and inside the footing}",
            r"u = 2 (c_1 + c_2) + 2 \pi a, \quad V_{red} = N - q (c_1 c_2 + 2 a (c_1 + c_2) + \pi a^2)",
            r"v_{Ed} = \frac{V_{red}}{u d} \left( 1 + k_1 \frac{M u}{V_{red} W} \right)",
            r"W = \frac{c_1^2}{2} + c_1 c_2 + 2 c_2 a + 4 a^2 + \pi a c_1",
            r"v_{Rdc} = 0.12 k (100 \rho_l f_{ck})^{1/3} \ge 0.035 k^{1.5} \sqrt{f_{ck}}, \quad k = 1 + \sqrt{\frac{200}{d}} \le 2",
            r"v_{Rd} = v_{Rdc} \frac{2 d}{a}, \quad \eta_p = \max \frac{v_{Ed}}{v_{Rd}}",
            r"v_0 = \frac{\beta N}{2 (c_1 + c_2) d}, \quad \beta = 1 + k_1 \frac{M}{N} \frac{u_1}{W_1} \text{ at } a = 2 d",
            r"v_{max} = 0.4 \cdot 0.6 \left( 1 - \frac{f_{ck}}{250} \right) \frac{f_{ck}}{1.5}",
            r"\eta_1, \eta_2 = \text{one-way shear at } d \text{ from the column over } v_{Rdc}",
        ],
    },
    "mechanical/C-4302": {
        "group": "foundation-footings",
        "slug": "c-4302-punching-beta-factor",
        "featured_case": "C-4302-V1",
        "guidance": (
            "Use this when a column brings a moment into a slab or a footing. The shear is then higher on one "
            "side of the column. Eurocode 2 covers this with a factor on the punching force. It also gives "
            "simple values for ordinary buildings, which are shown next to the exact one."
        ),
        "formulas_latex": [
            r"v_{Ed} = \frac{\beta V_{Ed}}{u_1 d}, \quad e_1 = \frac{M_1}{V_{Ed}}, \quad e_2 = \frac{M_2}{V_{Ed}}",
            r"\text{rectangle inside: } \beta = 1 + k e_1 \frac{u_1}{W_1}, \quad u_1 = 2 (c_1 + c_2) + 4 \pi d",
            r"W_1 = \frac{c_1^2}{2} + c_1 c_2 + 4 c_2 d + 16 d^2 + 2 \pi d c_1",
            r"\text{two moments: } \beta = 1 + 1.8 \sqrt{\left( \frac{e_1}{c_2 + 4 d} \right)^2 + \left( \frac{e_2}{c_1 + 4 d} \right)^2}",
            r"\text{circle inside: } \beta = 1 + 0.6 \pi \frac{e}{c_1 + 4 d}",
            r"\text{edge: } \beta = \frac{u_1}{u_r} + k e_2 \frac{u_1}{W_1}, \quad u_r = c_2 + 2 \min(1.5 d, 0.5 c_1) + 2 \pi d",
            r"\text{edge: } W_1 = \frac{c_2^2}{4} + c_1 c_2 + 4 c_1 d + 8 d^2 + \pi d c_2",
            r"\text{corner: } \beta = \frac{u_1}{u_r}, \quad u_r = \min(1.5 d, 0.5 c_1) + \min(1.5 d, 0.5 c_2) + \pi d",
            r"k = 0.45, 0.60, 0.70, 0.80 \text{ at } \frac{c_1}{c_2} = 0.5, 1, 2, 3 \text{; edge: } \frac{c_1}{2 c_2}",
        ],
    },
    "mechanical/C-4303": {
        "group": "foundation-footings",
        "slug": "c-4303-eurocode-footing-steel",
        "featured_case": "C-4303-V1",
        "guidance": (
            "Use this for the bars at the bottom of a footing to Eurocode 2. It gives the steel in both "
            "directions and then looks at the ends of the bars. Near the edge a sloping crack can open, and a "
            "short piece of bar must hold the pull. If it cannot, bend the ends up."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"A_m \text{ from } M \text{ with the stress block of 3.1.7}, \quad f_{cd} = \frac{f_{ck}}{1.5}, \quad f_{yd} = \frac{f_{yk}}{1.15}",
            r"A_{min} = \max \left( 0.26 \frac{f_{ctm}}{f_{yk}}, 0.0013 \right) b d, \quad A_s = \max(A_m, A_{min})",
            r"x = \frac{h}{2}, \quad l_b = x - c_e, \quad R = \text{soil force on the length } x",
            r"z_e = l + 0.15 c - \frac{x}{2}, \quad F_s = \frac{R z_e}{0.9 d}, \quad \sigma_s = \frac{F_s}{A_s}",
            r"l_{bd} = \frac{\varphi}{4} \frac{\sigma_s}{f_{bd}} \ge 10 \varphi \text{ and } 100 \text{ mm}, \quad \eta = \frac{l_{bd}}{l_b}",
        ],
    },
    "mechanical/C-4304": {
        "group": "foundation-footings",
        "slug": "c-4304-footing-rock-splitting",
        "featured_case": "C-4304-V1",
        "guidance": (
            "Use this for a column footing on rock. The load spreads inside the footing and tries to split "
            "it. The result gives the splitting force and the steel that holds the footing together."
        ),
        "formulas_latex": [
            r"h = \min(b,\ H)",
            r"F_s = 0.25\left(1 - \frac{c}{h}\right) N_{Ed}",
            r"A_s = \frac{F_s}{f_{yd}},\quad a_s = \frac{A_s}{h}",
            r"n = \frac{4\,A_s}{\pi\,\varphi^2} \text{, rounded up}",
            r"q = \frac{N_{Ed}}{b\,l}",
        ],
    },
    "mechanical/C-4306": {
        "group": "foundation-footings",
        "slug": "c-4306-hong-kong-pad-footing",
        "featured_case": "C-4306-V1",
        "guidance": (
            "Use this for a whole pad footing to the Hong Kong code. It gives the bars in both directions, "
            "says whether they must lie closer together below the column, and checks the shear across the "
            "width and around the column. The shear strength grows with the steel, so more bars can save a "
            "thin footing."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"A_m = \frac{M}{0.87 f_{yk} z}, \quad z \le 0.95 d, \quad A_s = \max(A_m, A_{min})",
            r"v_{c1}, v_{c2} = \frac{0.79}{1.25} \left( \frac{100 A_s}{b d} \right)^{1/3} \left( \frac{400}{d} \right)^{1/4} \left( \frac{f_{ck}}{25} \right)^{1/3}",
            r"\eta_1 = \max \frac{V(a)}{B d v_{c1}}, \quad v_{c1} \text{ times } \frac{2 d}{a} \text{ for } a < 2 d",
            r"u = 2 (c_1 + c_2) + 12 d, \quad V = N - q (c_1 + 3 d)(c_2 + 3 d)",
            r"V_{eff} = V + \frac{1.5 M}{c_2 + 3 d}, \quad v = \frac{V_{eff}}{u d}, \quad v_c = \frac{v_{c1} + v_{c2}}{2}",
            r"v_0 = \frac{N + 1.5 M / c_2}{2 (c_1 + c_2) d}, \quad v_{max} = \min(0.8 \sqrt{f_{ck}}, 7)",
            r"m = 1 \text{ if half the footing is above } \frac{3 c}{4} + \frac{9 d}{4}",
        ],
    },
    "mechanical/C-4307": {
        "group": "foundation-footings",
        "slug": "c-4307-is-456-pad-footing",
        "featured_case": "C-4307-V1",
        "guidance": (
            "Use this for a whole pad footing to the Indian code. It gives the bars in both directions, "
            "checks the shear across the width and around the column, and tells how much load the concrete "
            "below the column can take. The rest goes through bars across the joint."
        ),
        "formulas_latex": [
            r"q = \frac{N}{B L}, \quad q_m = \frac{6 M}{B L^2}, \quad l_1 = \frac{L - c_1}{2}, \quad l_2 = \frac{B - c_2}{2}",
            r"M_1 = B l_1^2 \left( \frac{q}{2} + \frac{q_m}{L} \left( \frac{c_1}{2} + \frac{2 l_1}{3} \right) \right), \quad M_2 = \frac{L q l_2^2}{2}",
            r"M = 0.87 f_{yk} A_m (d - 0.42 x), \quad 0.36 f_{ck} b x = 0.87 f_{yk} A_m, \quad A_s = \max(A_m, A_{min})",
            r"A_{min} = 0.0012 b h \text{, plain bars } 0.0015 b h, \quad \gamma_s = \frac{2}{\beta + 1}, \quad A_{sb} = \gamma_s A_s \text{ (short)}",
            r"\eta_1, \eta_2 = \text{shear force at } d \text{ from the column over } \tau_{c1} B d, \; \tau_{c2} L d",
            r"b_0 = 2 (c_1 + c_2 + 2 d), \quad V = N - q (c_1 + d)(c_2 + d)",
            r"\tau_v = \frac{V}{b_0 d} + \frac{\gamma_v M (c_1 + d)}{2 J}, \quad \gamma_v = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{(c_1 + d) / (c_2 + d)}}",
            r"\tau_p = \min \left( 0.5 + \frac{c_{min}}{c_{max}}, 1 \right) 0.25 \sqrt{f_{ck}}",
            r"N_b = 0.45 c_1 c_2 \min(f_{cc}, k_b f_{ck}), \quad k_b = \sqrt{\frac{A_1}{c_1 c_2}} \le 2",
            r"A_d = \max \left( \frac{N - N_b}{0.67 f_{yk}}, 0.005 c_1 c_2 \right)",
        ],
    },
    "mechanical/C-4309": {
        "group": "foundation-footings",
        "slug": "c-4309-pad-codes-compared",
        "featured_case": "C-4309-V1",
        "guidance": (
            "Use this to compare five codes for one footing. Each code has its own load factors and its own "
            "rules for shear. The result gives the height and the bars that each code asks for."
        ),
        "formulas_latex": [
            r"N = \gamma_G\,G_k + \gamma_Q\,Q_k",
            r"(\gamma_G, \gamma_Q) = (1.3, 1.5),\ (1.35, 1.5),\ (1.4, 1.7),\ (1.5, 1.5),\ (1.4, 1.6)",
            r"\eta_i = \max(\eta_{punching},\ \eta_{shear})",
            r"\eta_i(h_i) = 100\,\%",
        ],
    },
    "mechanical/C-4401": {
        "group": "foundation-footings",
        "slug": "c-4401-two-column-footing",
        "featured_case": "C-4401-V1",
        "guidance": (
            "Use this when two columns stand so close together, or so near the boundary, that they share one "
            "footing. The footing gets the length that puts its middle below the common load. Then the soil "
            "pressure is even. Between the columns the footing bends upwards, so it needs bars at the top."
        ),
        "formulas_latex": [
            r"x_r = a + \frac{Q_2 s}{Q_1 + Q_2}, \quad L = 2 x_r",
            r"B_{req} = \frac{Q_1 + Q_2}{q_a L}, \quad \eta = \frac{B_{req}}{B}, \quad q_s = \frac{Q_1 + Q_2}{B L}",
            r"p(x) = \frac{N_1 + N_2}{L} + \frac{12 M_0}{L^3} \left( x - \frac{L}{2} \right)",
            r"M_0 = N_1 \left( a - \frac{L}{2} \right) + N_2 \left( a + s - \frac{L}{2} \right)",
            r"q_u = \max \frac{p}{B}",
            r"M(x) = \int_0^x p(t) (x - t) \, dt - \sum N_i (x - x_i), \quad V(x) = \int_0^x p \, dt - \sum N_i",
            r"M_t = -\min M \text{ between the columns, where } V = 0; \quad M_b, V_f \text{ at the column faces}",
            r"M_{ci} = \frac{N_i}{2 B} \left( \frac{B - b_i}{2} \right)^2",
        ],
    },
    "mechanical/C-4402": {
        "group": "foundation-footings",
        "slug": "c-4402-trapezoid-footing",
        "featured_case": "C-4402-V1",
        "guidance": (
            "Use this when two columns share one footing and there is little room beyond the heavier one. The "
            "footing gets wider toward the heavier column, so the ground pressure stays even. The result "
            "gives both widths and the largest moments."
        ),
        "formulas_latex": [
            r"L = a_1 + s + a_2, \quad x_r = a_1 + \frac{Q_2 s}{Q_1 + Q_2}, \quad A = \frac{Q_1 + Q_2}{q_a}",
            r"B_1 = \frac{2 A}{L} \left( 2 - \frac{3 x_r}{L} \right), \quad B_2 = \frac{2 A}{L} \left( \frac{3 x_r}{L} - 1 \right)",
            r"I = \frac{L^3 (B_1^2 + 4 B_1 B_2 + B_2^2)}{36 (B_1 + B_2)}",
            r"q(x) = \frac{N_1 + N_2}{A} + \frac{(x - x_r) \sum N_i (x_i - x_r)}{I}",
            r"M(x) = \int q B (x - t) \, dt - \sum N_i (x - x_i), \quad V(x) = \int q B \, dt - \sum N_i",
        ],
    },
    "mechanical/C-4403": {
        "group": "foundation-footings",
        "slug": "c-4403-strap-footing",
        "featured_case": "C-4403-V1",
        "guidance": (
            "Use this when a column stands at the boundary of a plot and its footing cannot reach over the "
            "line. A stiff beam ties that footing to the next column and stops it from tipping. The result "
            "gives the size of both footings and the forces in the beam."
        ),
        "formulas_latex": [
            r"e = \frac{b_1}{2} - a",
            r"R_1 = \frac{Q_1 s}{s - e}, \quad R_2 = Q_1 + Q_2 - R_1",
            r"l_1 = \frac{R_1}{q_a b_1}, \quad A_2 = \frac{Q_2}{q_a}, \quad b_2 = \sqrt{A_2}",
            r"V = \frac{N_1 e}{s - e}, \quad M_s = V (s - b_1 + a)",
            r"x_0 = \frac{N_1 b_1}{R_{1d}}, \quad R_{1d} = \frac{N_1 s}{s - e}",
            r"M_{max} = N_1 (x_0 - a) - \frac{R_{1d} x_0^2}{2 b_1}",
        ],
    },
    "mechanical/C-4404": {
        "group": "foundation-footings",
        "slug": "c-4404-inverted-continuous-beam",
        "featured_case": "C-4404-V1",
        "guidance": (
            "Use this for the beam that joins a row of columns on a strip footing. Turn the picture upside "
            "down: the soil pressure is the load and the columns are the supports. This works for a stiff "
            "beam below a stiff building on even ground."
        ),
        "formulas_latex": [
            r"p(x) = \frac{\sum N_i}{L} + \frac{12 M_0}{L^3} \left( x - \frac{L}{2} \right), \quad M_0 = \sum \left( N_i \left( x_i - \frac{L}{2} \right) + M_i \right)",
            r"a M_{i-1} + 2 (a + b) M_i + b M_{i+1} = T_a + T_b",
            r"T_a = \frac{a^3 (7 p_{i-1} + 8 p_i)}{60}, \quad T_b = \frac{b^3 (8 p_i + 7 p_{i+1})}{60}",
            r"a, b \text{: spans left and right of column } i \text{; a column moment makes a step in } M",
            r"\text{end moments from the overhangs: } M = \int_0^{x_1} p(t) (x_1 - t) \, dt",
            r"\text{end spans and first inner columns times } k_e = 1.2",
            r"\delta = \max \frac{|N_i - R_i|}{N_i}, \quad h_{min} = \frac{l}{6}",
        ],
    },
    "mechanical/C-4405": {
        "group": "foundation-footings",
        "slug": "c-4405-strip-beam-statics",
        "featured_case": "C-4405-V1",
        "guidance": (
            "Use this next to the inverted beam method. It takes the real column loads and a straight line of "
            "soil pressure, and needs nothing but statics. It leaves out the stiffness of the building, so "
            "the moments are often larger. The truth lies in between."
        ),
        "formulas_latex": [
            r"p(x) = \frac{\sum N_i}{L} + \frac{12 M_0}{L^3} \left( x - \frac{L}{2} \right), \quad M_0 = \sum \left( N_i \left( x_i - \frac{L}{2} \right) + M_i \right)",
            r"V(x) = \int_0^x p \, dt - \sum N_i \text{ for the columns left of } x",
            r"M(x) = \int_0^x p(t) (x - t) \, dt - \sum N_i (x - x_i) + \sum M_i",
            r"M_b = \max M \text{ at a column}, \quad M_t = -\min M \text{ in a span, where } V = 0",
            r"x_r = \frac{L}{2} + \frac{M_0}{\sum N_i}",
        ],
    },
    "mechanical/C-4407": {
        "group": "foundation-footings",
        "slug": "c-4407-crossing-strips",
        "featured_case": "C-4407-V1",
        "guidance": (
            "Use this for a grid of strip footings below the columns of a building. At each crossing, two "
            "strips share the load of one column. The calculation splits the load so that both strips settle "
            "by the same amount."
        ),
        "formulas_latex": [
            r"\lambda = \left( \frac{k b}{4 EI} \right)^{1/4}, \quad S = \frac{1}{\lambda}",
            r"Z = 1 \text{ through; at an end } Z = 1 + e^{-2u} (2 + \cos 2u - \sin 2u), \; u = \lambda a",
            r"y = \frac{N_x \lambda_x Z_x}{2 k b_x} = \frac{N_y \lambda_y Z_y}{2 k b_y}, \quad N_x + N_y = N",
            r"M = \frac{N_i}{4 \lambda} Y \text{; } Y = 1 \text{ through, } 1 - e^{-2u} (\cos 2u + \sin 2u) \text{ at an end}",
            r"p = k y",
        ],
    },
    "mechanical/C-4408": {
        "group": "foundation-footings",
        "slug": "c-4408-strip-footing-section",
        "featured_case": "C-4408-V1",
        "guidance": (
            "Use this for the cross section of a strip footing with a beam. The flange on each side bends up "
            "like a short cantilever and must carry its shear without stirrups. The beam itself needs "
            "stirrups when its shear is more than the concrete can take."
        ),
        "formulas_latex": [
            r"l_f = \frac{b_f - b}{2}, \quad M_f = \frac{p_j l_f^2}{2}, \quad V_f = p_j l_f",
            r"V_{fu} = 0.7 \beta_{hs} f_t h_{f0}, \quad \beta_{hs} = \left( \frac{800}{h_{f0}} \right)^{1/4}, \; h_{f0} \text{ from } 800 \text{ to } 2000 \text{ mm}",
            r"A_m = \frac{M_f}{0.9 f_y h_{f0}}, \quad A_{min} = 0.0015 h_f, \quad A_s = \max(A_m, A_{min})",
            r"\eta_b = \frac{V}{k_w \beta_c f_c b h_0}, \quad k_w = 0.25 \text{ for } \frac{h_0 - h_f}{b} \le 4, \; 0.2 \text{ from } 6",
            r"V_c = 0.7 f_t b h_0",
            r"V > V_c \text{: } a_v = \max \left( \frac{V - V_c}{f_{yv} h_0}, \frac{0.24 f_t b}{f_{yv}} \right)",
            r"V_u = V_c + f_{yv} a_{vg} h_0, \quad \eta_v = \frac{V}{V_u}",
        ],
    },
    "mechanical/C-4409": {
        "group": "foundation-footings",
        "slug": "c-4409-foundation-tie-beam",
        "featured_case": "C-4409-V1",
        "guidance": (
            "Use this for the beam that holds two footings or pile caps at the same distance. In an "
            "earthquake it is pulled and pressed in turn. If a wall stands on it, it also bends. The answer "
            "gives equal bars at the top and at the bottom."
        ),
        "formulas_latex": [
            r"\text{JGJ 94: } N = V_c \text{, or roughly } N = \frac{N_c}{10}",
            r"\text{EN 1998-5: } N = 0.3 \alpha S N_c \text{ (ground B)}, \; 0.4 \text{ (C)}, \; 0.6 \text{ (D)}",
            r"M = \frac{q l^2}{8}",
            r"A_n = \frac{N}{2 f_y} + \frac{M}{f_y (h - 2 a_s)}",
            r"A_{min} = \max \left( 0.002, \frac{0.45 f_t}{f_y} \right) b h \ge 2 \text{ bars of } 12 \text{ mm}, \quad A_s = \max(A_n, A_{min})",
            r"N_u = 0.9 \varphi (f_c b h + 2 f_y' A_s), \quad \varphi \text{ by } \frac{l}{\min(b, h)}",
            r"h_{min} = \max \left( \frac{l}{15}, 400 \text{ mm} \right)",
        ],
    },
    "mechanical/C-4501": {
        "group": "foundation-footings",
        "slug": "c-4501-pedestal-bending-steel",
        "featured_case": "C-4501-V1",
        "guidance": (
            "Use this for the short column between a footing and a steel column or a tank leg. It carries a "
            "load and a moment. The answer gives the upright bars, their number, and the size and spacing of "
            "the ties."
        ),
        "formulas_latex": [
            r"e_i = \frac{M}{N} + \max \left( 20 \text{ mm}, \frac{h}{30} \right), \quad h_0 = h - a_s, \quad e = e_i + \frac{h}{2} - a_s",
            r"x = \frac{N}{\alpha_1 f_c b}, \quad z_s = h_0 - a_s",
            r"x \le \xi_b h_0 \text{: } A_{s1} = \frac{N e - N (h_0 - x / 2)}{f_y z_s}",
            r"x < 2 a_s \text{: } A_{s1} = \frac{N (e_i - h / 2 + a_s)}{f_y z_s}",
            r"x > \xi_b h_0 \text{: } A_{s1} = \frac{N e - \xi (1 - 0.5 \xi) \alpha_1 f_c b h_0^2}{f_y z_s}",
            r"\xi = \frac{N - \xi_b F}{\frac{N e - 0.43 F h_0}{(\beta_1 - \xi_b) z_s} + F} + \xi_b",
            r"F = \alpha_1 f_c b h_0",
            r"\text{circle: } N = \alpha \alpha_1 f_c A \left( 1 - \frac{\sin 2 \pi \alpha}{2 \pi \alpha} \right) + (\alpha - \alpha_t) f_y A_n",
            r"\text{circle: } N e_i = \frac{2}{3} \alpha_1 f_c A r \frac{\sin^3 \pi \alpha}{\pi} + f_y A_n r_s \frac{\sin \pi \alpha + \sin \pi \alpha_t}{\pi}",
            r"\text{circle: } \alpha_t = 1.25 - 2 \alpha \ge 0, \quad \theta_c = 2 \pi \alpha, \quad r_s = r - a_s",
            r"\text{axial: } A_n \ge \frac{N / 0.9 - f_c A}{f_y'} \text{, with } f_y' - f_c \text{ above } 3 \% \text{ steel}",
            r"A_{min} = 0.55 \% \, A \text{ (HRB400)}, \; 0.50 \% \text{ (HRB500)}, \; 0.60 \% \text{ (HPB300)}",
            r"d_v \ge \frac{d}{4}, 6 \text{ mm}; \; s \le 15 d, 400 \text{ mm, short side; for } \rho > 3 \% \text{: } 8 \text{ mm and } 10 d, 200 \text{ mm}",
        ],
    },
    "mechanical/C-4502": {
        "group": "foundation-footings",
        "slug": "c-4502-pedestal-bars-ties",
        "featured_case": "C-4502-V1",
        "guidance": (
            "Use this for the concrete pedestal below a steel column or a machine frame, to American rules. "
            "It checks the bars that you have chosen against the load and the moment, and gives the ties "
            "around them."
        ),
        "formulas_latex": [
            r"P_a = 0.80 \times 0.70 \left( 0.85 f_{ck} (b h - A_{st}) + f_{yk} A_{st} \right)",
            r"P_u = 0.70 \left( 0.85 f_{ck} b \beta_1 c + \sum A_i \sigma_i \right) \text{ gives } c",
            r"M_a = 0.70 \left( 0.85 f_{ck} b \beta_1 c \frac{h - \beta_1 c}{2} + \sum A_i \sigma_i \left( \frac{h}{2} - y_i \right) \right)",
            r"\sigma_i = 0.003 E_s \frac{c - y_i}{c}, \; |\sigma_i| \le f_{yk} \text{, less } 0.85 f_{ck} \text{ in the pressed zone}",
            r"\eta_p = \frac{P_u}{P_a}, \quad \eta_m = \frac{M_u}{M_a}",
            r"A_{min} = 0.01 b h, \quad A_d = 0.005 b h, \quad A_{st} \le 0.08 b h",
            r"d_t = 9.5 \text{ mm (No. 3) for bars up to No. 10, else } 12.7 \text{ mm (No. 4)}",
            r"s = \min(16 d, 48 d_v, b, h), \quad s_1 = \frac{s}{2}",
        ],
    },
    "mechanical/C-4503": {
        "group": "foundation-footings",
        "slug": "c-4503-anchor-tension-lap",
        "featured_case": "C-4503-V1",
        "guidance": (
            "Use this when anchor bolts in a pedestal are pulled up and the concrete alone cannot hold them. "
            "The upright bars beside the anchors then take the force. For that they must overlap far enough "
            "with the anchors. The answer gives the depth of the anchors and the steel."
        ),
        "formulas_latex": [
            r"A_n = \frac{T_u}{0.90 f_{yk}}, \quad A_{st} = \frac{n \pi d^2}{4}, \quad \eta_s = \frac{A_n}{A_{st}}",
            r"l_s = 1.3 l_d \ge 12 \text{ in (class B)}, \quad l_d \text{ from 12.2.3}",
            r"l_g = g \tan \theta",
            r"h_{req} = l_s + l_g + c_t, \quad \eta_h = \frac{h_{req}}{h_a}",
            r"l_v = h_a - l_g - c_t",
            r"H_u = \frac{T_u}{\tan \theta}",
        ],
    },
    "mechanical/C-4504": {
        "group": "foundation-footings",
        "slug": "c-4504-socket-footing",
        "featured_case": "C-4504-V1",
        "guidance": (
            "Use this for a precast column that stands in a socket of its footing. The column must go in deep "
            "enough to be held firmly. The answer also gives the sizes of the socket and tells whether its "
            "walls need bars."
        ),
        "formulas_latex": [
            r"h_t = h \text{ below } 800 \text{ mm}, \; \max(0.9 h, 800) \text{ to } 1000 \text{ mm}, \; \max(0.8 h, 1000) \text{ above}",
            r"h_1 = \max(h_t, l_a), \quad h_s = h_1 + 50 \text{ mm}",
            r"a_1 = 150, 200, 200, 250, 300 \text{ mm for } h \text{ from } 0, 500, 800, 1000, 1500 \text{ mm}",
            r"t_{min} = 150, 200, 300, 350, 400 \text{ mm for the same ranges of } h",
            r"h_o = h + 150 \text{ mm}, \quad b_o = b + 150 \text{ mm}, \quad H = h_s + a_1",
            r"r_t = \frac{t}{h_2}; \; m = 1 \text{ from } 0.65 \text{ (small) or } 0.75 \text{ (large)}, \; 2 \text{ from } 0.5 \text{ (small), else } 3",
        ],
    },
    "mechanical/C-4505": {
        "group": "foundation-footings",
        "slug": "c-4505-high-socket-pedestal",
        "featured_case": "C-4505-V1",
        "guidance": (
            "Use this for a precast column that stands in a socket on top of a high concrete pedestal. This "
            "is common in factory halls where the good ground is deep. The result gives the wall thickness "
            "and the smallest bars of the pedestal."
        ),
        "formulas_latex": [
            r"t_{min} = 250, 300, 350, 400 \text{ mm for } h \le 800, 1000, 1400, 1600 \text{ mm}",
            r"\frac{E_2 J_2}{E_1 J_1} \ge 10 \text{ for heavy cranes or wind}",
            r"r_\Delta = 1 + \frac{(1 + H/H_c)^3 - 1}{r_J} \le 1.1 \text{ for } H > 5 \text{ m}",
            r"d_l = 12 \text{ mm for } h_3 \le 1000 \text{ mm, else 16 mm}",
            r"A_s = 0.0005 b_3 h_3",
        ],
    },
    "mechanical/C-4506": {
        "group": "foundation-footings",
        "slug": "c-4506-eurocode-pocket",
        "featured_case": "C-4506-V1",
        "guidance": (
            "Use this for a precast column that is set into a pocket and grouted there. The load tries to tip "
            "the column, and the walls of the pocket hold it. The result gives the forces on the walls and "
            "the bars around the top."
        ),
        "formulas_latex": [
            r"F_1 = F_2 + H",
            r"H = F_h \text{, or } \frac{F_h + \mu F_v}{1 + \mu^2} \text{ with base friction}",
            r"F_2 = \frac{M + F_h l - H (0.9 l + \mu h / 2)}{0.8 l + \mu h} \ge 0",
            r"F_3 = F_v - \mu (F_1 - F_2)",
            r"V_c = \max(F_h, |F_1 - F_h|), \quad \sigma_1 = \frac{F_1}{0.2 l b}",
            r"A_s = \frac{F_1}{f_{yd}}, \quad M_w = 0.9 l F_1",
            r"\text{keyed: } l_s = l_0 + s \le l",
        ],
    },
    "mechanical/C-4507": {
        "group": "foundation-footings",
        "slug": "c-4507-column-starter-bars",
        "featured_case": "C-4507-V1",
        "guidance": (
            "Use this for the bars that stick out of a footing and join the column. They must be held well in "
            "the footing, and in an earthquake a little longer. If the footing is not high enough for a "
            "straight bar, the end is bent."
        ),
        "formulas_latex": [
            r"l_a \text{ from GB/T 50010, 8.3.1}",
            r"l_{aE} = 1.15 l_a \text{ (grades one and two)}, \; 1.05 l_a \text{ (three)}, \; l_a \text{ (four)}",
            r"l_s = h - a_s, \quad \eta = \frac{l_{aE}}{l_s}, \quad h_l = l_{aE} + a_s",
            r"\eta > 100 \% \text{: } l_s \ge l_{min} = 20 d, \quad l_w = \max(l_{aE} - l_s, 150 \text{ mm})",
            r"m_c = 1 \text{ for } h \ge 1200 \text{ mm (small eccentricity) or } 1400 \text{ mm (large)}",
        ],
    },
    "mechanical/C-4508": {
        "group": "foundation-concrete",
        "slug": "c-4508-embedded-plate-anchors",
        "featured_case": "C-4508-V1",
        "guidance": (
            "Use this for a steel plate that is cast into concrete, so that a bracket or a beam can be welded "
            "to it. Bars on its back hold it. The answer gives the area of these bars for any mix of shear, "
            "tension or compression, and bending."
        ),
        "formulas_latex": [
            r"\text{tension: } A_1 = \frac{V}{\alpha_r \alpha_v f_y} + \frac{N}{0.8 \alpha_b f_y} + \frac{M}{1.3 \alpha_r \alpha_b f_y z}",
            r"\text{tension: } A_2 = \frac{N}{0.8 \alpha_b f_y} + \frac{M}{0.4 \alpha_r \alpha_b f_y z}",
            r"\text{compression: } M_r = \max(M - 0.4 N_c z, 0), \quad V_r = V - 0.3 N_c \ge 0",
            r"\text{compression: } A_1 = \frac{V_r}{\alpha_r \alpha_v f_y} + \frac{M_r}{1.3 \alpha_r \alpha_b f_y z}",
            r"\text{compression: } A_2 = \frac{M_r}{0.4 \alpha_r \alpha_b f_y z}",
            r"A_s = \max(A_1, A_2), \quad \eta = \frac{A_s}{A_n}",
            r"\alpha_v = (4.0 - 0.08 d) \sqrt{\frac{f_c}{f_y}} \le 0.7, \quad \alpha_b = 0.6 + \frac{0.25 t}{d} \text{, } 1.0 \text{ if stiffened}",
            r"\alpha_r = 1.0, 0.9, 0.85 \text{ for } 2, 3, 4 \text{ layers}",
            r"A_{sb} = \frac{1.4 V}{f_y} - 1.25 \alpha_v A_n",
        ],
    },
    "mechanical/C-4509": {
        "group": "foundation-concrete",
        "slug": "c-4509-lifting-loops",
        "featured_case": "C-4509-V1",
        "guidance": (
            "Use this for the steel loops that lift a concrete part. The allowed stress is low because "
            "lifting comes with jerks. The result shows if the bar is thick enough and how deep it must go "
            "into the concrete."
        ),
        "formulas_latex": [
            r"n_c = n \text{ for up to 3 loops},\quad n_c = 3 \text{ for 4 loops},\quad n_c = n_w \text{ if given}",
            r"T = \frac{G_k}{n_c\,\sin\alpha}",
            r"\sigma = \frac{T}{2\,A_s},\quad A_s = \frac{\pi\,d^2}{4},\quad \eta = \frac{\sigma}{\sigma_a}",
            r"\sigma_a = 65\,\text{MPa for HPB300},\quad 50\,\text{MPa for Q235B}",
            r"d_n = \sqrt{\frac{2\,T}{\pi\,\sigma_a}}",
            r"l_n = 30\,d",
            r"G_a = 2\,A_s\,\sigma_a\,n_c\,\sin\alpha",
        ],
    },
    "mechanical/C-4510": {
        "group": "foundation-footings",
        "slug": "c-4510-encased-column-base",
        "featured_case": "C-4510-V1",
        "guidance": (
            "Use this when the foot of a steel column stands in a block of concrete. The concrete takes the "
            "bending from the column and brings it to the foundation. The result gives the size of the block, "
            "the bars and the ties."
        ),
        "formulas_latex": [
            r"D_e = h_s + 2\,c_e,\quad B_e = b_s + 2\,c_e,\quad L_r = H_e - a_t",
            r"H_{min} = 2\,h_s \text{ (H) or } 2.5\,\max(h_s,\ b_s),\quad \times 1.2 \text{ without a basement}",
            r"M = \alpha_1\,f_c\,B_e\,x\left(h_0 - \frac{x}{2}\right),\quad A_{s1} = \frac{\alpha_1\,f_c\,B_e\,x}{f_y},\quad h_0 = D_e - a_s",
            r"A_{s2} = \max\left(0.002,\ 0.45\,\frac{f_t}{f_y}\right) B_e\,D_e,\quad A_s = \max(A_{s1},\ A_{s2})",
            r"V_e = \max\left(\frac{M}{L_r},\ V\right)",
            r"V_{max} = 0.25\,\beta_c\,f_c\,(B_e - b_s)\,h_0,\quad V_c = 0.7\,f_t\,(B_e - b_s)\,h_0",
            r"\frac{A_{sv}}{100\,\text{mm}} = \max\left(\frac{V_e - V_c}{f_{yv}\,h_0},\ \frac{0.24\,f_t\,(B_e - b_s)}{f_{yv}}\right)",
        ],
    },
    "mechanical/C-4511": {
        "group": "foundation-footings",
        "slug": "c-4511-shear-friction-joint",
        "featured_case": "C-4511-V1",
        "guidance": (
            "Use this for a joint where one concrete part could slide on another, such as a column on its "
            "footing. Bars across the joint hold the parts together, and rough faces add grip. The result "
            "tells you if the bars are enough."
        ),
        "formulas_latex": [
            r"\mu = 1.4, 1.0, 0.6 \text{ or } 0.7 \text{ for the surface, times } \lambda \text{ for the concrete}",
            r"V_n = A_{vf} f_y (\mu \sin \alpha_f + \cos \alpha_f) + \mu N_c",
            r"V_n \le 0.2 f_c' A_c \text{ and } \le 5.52 \text{ MPa} \cdot A_c \text{ (800 psi)}",
            r"A_{req} = \frac{V_u / \varphi - \mu N_c}{f_y (\mu \sin \alpha_f + \cos \alpha_f)} + A_t, \quad \varphi = 0.85",
            r"A_t = \frac{N_t}{\varphi f_y \sin \alpha_f}",
        ],
    },
    "mechanical/C-4601": {
        "group": "foundation-footings",
        "slug": "c-4601-round-slab-bending",
        "featured_case": "C-4601-V1",
        "guidance": (
            "Use this for the round slab below a chimney, a tower or a silo on one ring-shaped wall. The slab "
            "bends up outside the wall and up inside it, like a plate on a ring. The answer gives the moments "
            "and, if you like, the bars."
        ),
        "formulas_latex": [
            r"r_z = \frac{r_2 + r_3}{2}",
            r"p = \frac{N}{A} + \frac{M}{I} \cdot \frac{r_1 + r_2}{2} \text{, or } p_n",
            r"\frac{r_1}{r_z} \le 1.8 \text{: } M_R = \frac{p (2 r_1^3 - 3 r_1^2 r_2 + r_2^3)}{3 (r_1 + r_2)}, \quad M_{\theta} = \frac{M_R}{2}",
            r"\frac{r_1}{r_z} > 1.8 \text{: } M_R = \frac{p}{12 r_2} (2 r_2^3 + 3 r_1^2 r_3 + r_1^2 r_2 - 3 r_1 r_2^2 - 3 r_1 r_2 r_3)",
            r"\frac{r_1}{r_z} > 1.8 \text{: } M_{\theta} = \frac{p}{12} (4 r_1^2 - 3 r_1 r_2 - 3 r_1 r_3)",
            r"M_T = \frac{p}{6} \left( r_z^2 - \frac{4 r_1^3 - 6 r_1^2 r_z + 2 r_z^3}{r_1 + r_z} \right)",
            r"\text{mesh: } M_R = M_{\theta} = \frac{p}{6 r_1} (2 r_1^3 - 3 r_1^2 r_2 + r_2^3)",
            r"\text{mesh: } M_T = \frac{p}{6} \left( r_z^2 - 2 r_1^2 + 3 r_1 r_z - \frac{r_z^3}{r_1} \right)",
            r"q = \frac{M r_1}{I} - \frac{N}{A} \ge 0, \quad M_q = \frac{q (r_1 - r_2)^2}{2}",
            r"A_s = \frac{M_i}{0.9 f_y h_0}",
            r"\text{mesh: } r_d = r_3 + r_2 - r_1 - 35 d",
        ],
    },
    "mechanical/C-4602": {
        "group": "foundation-footings",
        "slug": "c-4602-ring-slab-bending",
        "featured_case": "C-4602-V1",
        "guidance": (
            "Use this for a ring-shaped slab below a chimney or a tower. A ring saves concrete in the middle, "
            "where a round slab does little. The answer gives the moments at the bottom and at the top of the "
            "inner overhang, and the bars."
        ),
        "formulas_latex": [
            r"r_z = \frac{r_2 + r_3}{2}",
            r"A = \pi (r_1^2 - r_4^2), \quad I = \frac{\pi (r_1^4 - r_4^4)}{4}",
            r"p = \frac{N}{A} + \frac{M}{I} \cdot \frac{r_1 + r_2}{2} \text{, or } p_n",
            r"M_R = \frac{p (2 r_1^3 - 3 r_1^2 r_2 + r_2^3)}{3 (r_1 + r_2)}, \quad M_{\theta} = \frac{M_R}{2}",
            r"m_i = \frac{2 r_4^3 - 3 r_4^2 r_z + r_z^3}{r_z}",
            r"m_o = \frac{4 r_1^3 - 6 r_1^2 r_z + 2 r_z^3}{r_1 + r_z}",
            r"M_{\theta T} = \frac{p r_z}{6 (r_z - r_4)} (m_i - m_o)",
            r"q = \frac{M r_1}{I} - \frac{N}{A} \ge 0, \quad M_q = \frac{q (r_1 - r_2)^2}{2}",
            r"A_s = \frac{M_i}{0.9 f_y h_0}",
        ],
    },
    "mechanical/C-4603": {
        "group": "foundation-footings",
        "slug": "c-4603-round-slab-punching",
        "featured_case": "C-4603-V1",
        "guidance": (
            "Use this to choose the thickness and the shape of a round or ring-shaped footing. The wall tries "
            "to punch through the slab on both of its sides. The answer checks both, and tells which radii "
            "and thickness make a good outline."
        ),
        "formulas_latex": [
            r"p = \frac{N}{A} + \frac{M}{I} \cdot \frac{r_1 + r_2}{2} \text{, or } p_n",
            r"F_o = p \pi \left( r_1^2 - (r_2 + h_0)^2 \right)",
            r"F_i = p \pi \left( (r_3 - h_0)^2 - r_4^2 \right)",
            r"R_o = 0.35 \beta_h f_{tt} \times 2 \pi (2 r_2 + h_0) h_0",
            r"R_i = 0.35 \beta_h f_{tt} \times 2 \pi (2 r_3 - h_0) h_0",
            r"\beta_h = 1 \text{ for } h \le 800 \text{ mm, } 0.9 \text{ for } h \ge 2000 \text{ mm, linear between}",
            r"\eta = \max \left( \frac{F_o}{R_o}, \frac{F_i}{R_i} \right)",
            r"\text{ring: } h_{min} = \max \left( \frac{r_1 - r_2}{2.2}, \frac{r_3 - r_4}{3} \right), \quad r_{4o} = \beta r_z",
            r"\text{round: } h_{min} = \max \left( \frac{r_1 - r_2}{2.2}, \frac{r_3}{4} \right), \quad r_{1o} = 1.5 r_z",
            r"\beta = -3.9 \left( \frac{r_1}{r_z} \right)^3 + 12.9 \left( \frac{r_1}{r_z} \right)^2 - 15.3 \frac{r_1}{r_z} + 7.3 \ge 0",
            r"h_1 \ge \frac{h}{2}, \quad h_2 \ge \frac{h}{2}",
        ],
    },
    "mechanical/C-4604": {
        "group": "foundation-footings",
        "slug": "c-4604-hot-chimney-foundation",
        "featured_case": "C-4604-V1",
        "guidance": (
            "Use this for the base of a chimney with hot gas inside. Brick and insulation keep the heat away "
            "from the concrete. The result gives the temperature on both sides of the concrete."
        ),
        "formulas_latex": [
            r"T_j = T_g - \frac{T_g - T_a}{R_{tot}}\left(R_{in} + \sum R_i\right)",
            r"\text{ring wall: } R_i = \frac{1}{2\,\lambda_i}\,\ln\frac{d_i}{d_{i-1}}",
            r"\text{slab: } R_i = \frac{t_i}{\lambda_i}",
            r"H_s = 0.505\,H_w - 0.325 + 0.05\,D\,H_w",
            r"\lambda_i = \lambda_{0i} + b_i\,T_{mi}",
        ],
    },
    "mechanical/C-4606": {
        "group": "foundation-footings",
        "slug": "c-4606-shell-footing",
        "featured_case": "C-4606-V1",
        "guidance": (
            "Use this for a thin footing in the shape of a cone or a saddle. The shape carries the load with "
            "little concrete. The result gives the forces in the shell and the steel it needs."
        ),
        "formulas_latex": [
            r"p_v = \frac{P}{\pi\,r_2^2}",
            r"N_r = p_v\,\tan\alpha\,\frac{s_2^2 - s_1^2}{2\,s_1}",
            r"\text{normal pressure: } N_\theta = p_v\,s_2\,\tan\alpha",
            r"\text{vertical pressure: } N_\theta = p_v\,s_2\,\frac{\sin^3\alpha}{\cos\alpha}",
            r"\text{hypar: } t_s = \frac{p_v\,r_2^2}{2\,f}",
            r"T_e = t_s\,r_2",
            r"C_r = 2\,t_s\,\sqrt{r_2^2 + f^2}",
            r"P_u = \min\left(8 N_u f + \frac{12 N_b f}{r_2} + \frac{6 M_r}{r_2},\ 4 N_u f + \frac{8 N_b f}{r_2} + \frac{8}{\sqrt{2}}\,\frac{M_r}{r_2}\right)",
        ],
    },
    "mechanical/C-4608": {
        "group": "foundation-rafts",
        "slug": "c-4608-round-slab-moments",
        "featured_case": "C-4608-V1",
        "guidance": (
            "Use this for the round base slab of a tank, a tower or a chimney. The load can be a column, a "
            "round wall or an even load. The result shows how strongly the slab bends in both directions."
        ),
        "formulas_latex": [
            r"\text{ring load } W \text{ at } c \text{: } S = 0 \text{ for } r \le c",
            r"S = \frac{W}{8 \pi} \left( 2 \ln \frac{r}{c} - 1 + \frac{c^2}{r^2} \right), \quad T = \frac{W}{8 \pi} \left( 2 \ln \frac{r}{c} + 1 - \frac{c^2}{r^2} \right)",
            r"\text{even load } W \text{ on radius } c, \; r \le c \text{: } S = \frac{W r^2}{16 \pi c^2}, \quad T = 3 S",
            r"r > c \text{: } S = \frac{W}{4 \pi} \left( \ln \frac{r}{c} + \frac{c^2}{4 r^2} \right), \quad T = \frac{W}{4 \pi} \left( \ln \frac{r}{c} + 1 - \frac{c^2}{4 r^2} \right)",
            r"M_r = C - T - \nu S, \quad M_t = C - S - \nu T, \quad C \text{ from } M_r(a) = 0",
            r"p = \frac{N_c + N_r}{\pi a^2} + q, \quad R = \frac{N_c + N_r + q \pi a^2}{2 \pi b}",
        ],
    },
    "mechanical/C-5001": {
        "group": "foundation-rafts",
        "slug": "c-5001-subgrade-modulus-plate-test",
        "featured_case": "C-5001-V1",
        "guidance": (
            "Use this to get the stiffness of the ground from a plate load test. A small plate sinks less "
            "than a wide footing under the same pressure, because it feels only the soil near the surface. So "
            "the result of the test must be made smaller for the footing."
        ),
        "formulas_latex": [
            r"K_u = \frac{p}{s}, \quad K_v = K_u \frac{d}{d_s}",
            r"k_s = \psi_b \psi_l K_v",
            r"\text{jgj6, clay: } \psi_b = \frac{0.30}{b}, \quad \psi_l = \frac{2 l + b}{3 l}",
            r"\text{jgj6, sand: } \psi_b = \left( \frac{b + 0.30}{2 b} \right)^2, \quad \psi_l = 1",
            r"\text{ufc: } \psi_b = \left( \frac{B_p}{b} \right)^n, \quad n = 0.5 \text{ to } 0.7",
            r"\text{plate only: } \psi_b = \psi_l = 1",
        ],
    },
    "mechanical/C-5002": {
        "group": "foundation-rafts",
        "slug": "c-5002-subgrade-modulus-soil-modulus",
        "featured_case": "C-5002-V1",
        "guidance": (
            "Use this when you know the elastic modulus of the soil and need the stiffness of the ground for "
            "a beam or a raft. One formula also looks at how stiff the beam is. The other follows from the "
            "settlement of a stiff footing."
        ),
        "formulas_latex": [
            r"k_s = \frac{C_k E_s}{(1 - \mu^2) B}",
            r"\text{beam stiffness: } C_k = 0.65 R_E^{1/12}, \quad R_E = \frac{E_s B^4}{E I}",
            r"I = \frac{B t^3}{12} \text{ for a rectangular section}",
            r"\text{settlement: } C_k = \frac{1}{I_w}",
            r"k_B = k_s B",
        ],
    },
    "mechanical/C-5003": {
        "group": "foundation-rafts",
        "slug": "c-5003-subgrade-modulus-settlement",
        "featured_case": "C-5003-V1",
        "guidance": (
            "Use this when you have worked out how much a footing sinks and need springs for a structural "
            "model. Clay goes on sinking for years, so a lasting load feels softer ground than a quick one. "
            "The answer gives both."
        ),
        "formulas_latex": [
            r"q_m = q \text{, or } \frac{N}{A}",
            r"k_s = \frac{q_m}{s_i}",
            r"k_{sc} = \frac{q_m}{s_i + s_c}, \quad s_t = s_i + s_c",
            r"K_n = k_s A_n, \quad K_{nc} = k_{sc} A_n",
        ],
    },
    "mechanical/C-5004": {
        "group": "foundation-rafts",
        "slug": "c-5004-beam-on-springs",
        "featured_case": "C-5004-V1",
        "guidance": (
            "Use this for a strip footing that is too flexible for an even pressure. The soil pushes back "
            "where the beam sinks, so it presses hardest below the columns. The answer gives the moments, the "
            "shear, the settlement and the soil pressure."
        ),
        "formulas_latex": [
            r"\lambda = \sqrt[4]{\frac{k_s b}{4 E I}}, \quad L_e = \frac{1}{\lambda}, \quad I = \frac{b h^3}{12}",
            r"E I y^{(4)} + k_s b y = w(x)",
            r"\text{endless beam, load: } y = \frac{N_i \lambda}{2 k_s b} e^{-u} (\cos u + \sin u), \quad u = \lambda |x - x_i|",
            r"\text{endless beam, moment: } y = \pm \frac{M_i \lambda^2}{k_s b} e^{-u} \sin u",
            r"\text{endless beam, line load: } y = \frac{w_j}{2 k_s b} \left( 2 - e^{-u_a} \cos u_a - e^{-u_b} \cos u_b \right)",
            r"\text{ends: } + C_1 e^{-\lambda x} \cos \lambda x + C_2 e^{-\lambda x} \sin \lambda x \text{, the same from the right end}",
            r"C_1 \text{ to } C_4 \text{ make } M = V = 0 \text{ at } x = 0 \text{ and } x = L",
            r"M = -E I y^{(2)}, \quad V = -E I y^{(3)}, \quad p = k_s y",
        ],
    },
    "mechanical/C-5006": {
        "group": "foundation-rafts",
        "slug": "c-5006-round-slab-springs",
        "featured_case": "C-5006-V1",
        "guidance": (
            "Use this for a column on a slab that lies on soil and can bend. The ground below acts like a bed "
            "of springs, so the slab sinks most below the column. The result gives the settlement, the "
            "pressure and the bending moments."
        ),
        "formulas_latex": [
            r"D = \frac{E h^3}{12 (1 - \nu^2)}, \quad l = \left( \frac{D}{k} \right)^{1/4}",
            r"D \nabla^4 w + k w = \frac{N}{\pi c^2} \text{ for } r \le c \text{, 0 outside}",
            r"w = A_1 \, \text{ber} \frac{r}{l} + A_2 \, \text{bei} \frac{r}{l} + A_3 \, \text{ker} \frac{r}{l} + A_4 \, \text{kei} \frac{r}{l} \text{ outside}",
            r"M_r = -D \left( w'' + \nu \frac{w'}{r} \right), \quad M_t = -D \left( \nu w'' + \frac{w'}{r} \right)",
            r"\text{edge } r = a \text{: } M_r = 0 \text{ and no shear}",
            r"p = k w",
        ],
    },
    "mechanical/C-5007": {
        "group": "foundation-rafts",
        "slug": "c-5007-raft-relative-stiffness",
        "featured_case": "C-5007-V1",
        "guidance": (
            "Use this before you design a raft or a long footing. If it is stiff enough, you may take a "
            "straight line for the soil pressure, and the design stays simple. If not, the pressure gathers "
            "below the columns and you need a beam or a plate on springs."
        ),
        "formulas_latex": [
            r"\text{raft or beam: } K = \frac{E}{12 E_s} \left( \frac{d}{b} \right)^3",
            r"\text{round raft: } K = \frac{E}{12 E_s} \left( \frac{d}{2 R} \right)^3, \quad b = 2 R",
            r"\text{building: } K = \frac{EI}{E_s b^3 a}",
            r"\lambda = \sqrt[4]{\frac{k B}{4 E I}} = \sqrt[4]{\frac{3 k}{E d^3}}",
            r"l_{lim} = \frac{1.75}{\lambda}, \quad \eta = \frac{l}{l_{lim}}",
            r"R = 1 \text{ if } K > 0.5 \text{ or } l < l_{lim} \text{, otherwise } 0",
            r"\text{GB 50007: } d \ge d_{min} = \frac{l}{6}",
        ],
    },
    "mechanical/C-5101": {
        "group": "foundation-rafts",
        "slug": "c-5101-raft-load-eccentricity",
        "featured_case": "C-5101-V1",
        "guidance": (
            "Use this early, when you choose the outline of a raft. A building leans when its weight does not "
            "sit above the middle of its raft. Enter the column loads and their places. The answer shows how "
            "far off the centre they act and how much the raft must grow on one side."
        ),
        "formulas_latex": [
            r"N_t = \sum N_i + G",
            r"e_x = \frac{\sum \left( N_i (x_i - L/2) + M_{xi} \right)}{N_t}",
            r"e_y = \frac{\sum \left( N_i (y_i - B/2) + M_{yi} \right)}{N_t}",
            r"e \le 0.1 \frac{W}{A} \text{: } e_{xl} = \frac{L}{60}, \quad e_{yl} = \frac{B}{60}",
            r"\eta = \max \left( \frac{|e_x|}{e_{xl}}, \frac{|e_y|}{e_{yl}} \right)",
            r"\Delta L = 2 |e_x|, \quad \Delta B = 2 |e_y|",
            r"p_m = \frac{N_t}{L B}",
            r"p_{max}, p_{min} = p_m \left( 1 \pm \frac{6 |e_x|}{L} \pm \frac{6 |e_y|}{B} \right)",
        ],
    },
    "mechanical/C-5102": {
        "group": "foundation-rafts",
        "slug": "c-5102-raft-column-punching",
        "featured_case": "C-5102-V1",
        "guidance": (
            "Use this to find out whether a column punches through a flat raft. A moment in the column makes "
            "one side of the critical section work harder. Edge and corner columns have less concrete around "
            "them, so they often decide the thickness."
        ),
        "formulas_latex": [
            r"\tau_{max} = \frac{F_l}{u_m h_0} + \alpha_s \frac{M_{unb} c_{AB}}{I_s}",
            r"\tau_R = 0.7 \left( 0.4 + \frac{1.2}{\beta_s} \right) \beta_{hp} f_t \text{, over } 0.85 \text{ with an earthquake}",
            r"\alpha_s = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{c_1 / c_2}}",
            r"\text{interior: } c_1 = h_c + h_0, \quad c_2 = b_c + h_0, \quad u_m = 2 (c_1 + c_2)",
            r"\text{interior: } I_s = \frac{c_1 h_0^3}{6} + \frac{c_1^3 h_0}{6} + \frac{c_2 h_0 c_1^2}{2}",
            r"\text{interior: } F_l = N - p_n (h_c + 2 h_0)(b_c + 2 h_0), \quad c_{AB} = \frac{c_1}{2}",
            r"\text{edge: } c_1 = a_1 + h_c + \frac{h_0}{2}, \quad c_2 = b_c + h_0, \quad n = 2, \quad k = 1.1",
            r"\text{corner: } c_1 \text{ as edge}, \quad c_2 = a_2 + b_c + \frac{h_0}{2}, \quad n = 1, \quad k = 1.2",
            r"\text{edge, corner: } u_m = n c_1 + c_2, \quad X = \frac{n c_1^2}{2 u_m}, \quad c_{AB} = c_1 - X",
            r"I_s = n \left( \frac{c_1 h_0^3}{12} + \frac{c_1^3 h_0}{12} + c_1 h_0 \left( \frac{c_1}{2} - X \right)^2 \right) + c_2 h_0 X^2",
            r"F_l = k (N - P), \quad P = p_n c_1 c_2",
            r"M_{unb} = \left| N \left( c_{AB} - a_1 - \frac{h_c}{2} \right) - P \left( c_{AB} - \frac{c_1}{2} \right) + M_c \right|",
        ],
    },
    "mechanical/C-5103": {
        "group": "foundation-rafts",
        "slug": "c-5103-raft-core-punching",
        "featured_case": "C-5103-V1",
        "guidance": (
            "Use this for the raft below the core of a tall building. The core loads the raft along a very "
            "long line, and tests show that the concrete then carries less for each metre. The answer checks "
            "the raft and gives the depth that it needs."
        ),
        "formulas_latex": [
            r"F_l = N - p_n (a_c + 2 h_0)(b_c + 2 h_0)",
            r"c_1 = a_c + h_0, \quad c_2 = b_c + h_0, \quad u_m = 2 (c_1 + c_2)",
            r"\tau_{max} = \frac{F_l}{u_m h_0} + \alpha_s \frac{M c_1}{2 I_s}",
            r"\alpha_s = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{c_1 / c_2}}",
            r"I_s = \frac{c_1 h_0^3}{6} + \frac{c_1^3 h_0}{6} + \frac{c_2 h_0 c_1^2}{2}",
            r"\tau_R = \frac{0.7 \beta_{hp} f_t}{1.25}, \quad \eta = \frac{\tau_{max}}{\tau_R}",
            r"h_{0n} \text{: } N - p_n (a_c + 2 h)(b_c + 2 h) = 2 \tau_R (a_c + b_c + 2 h) h",
        ],
    },
    "mechanical/C-5104": {
        "group": "foundation-rafts",
        "slug": "c-5104-flat-raft-shear",
        "featured_case": "C-5104-V1",
        "guidance": (
            "Use this to check the shear of a flat raft close to a column or a core. The ground pushes the "
            "raft up between the columns, and this force must reach the column through the concrete. The "
            "corners of a raft need extra care."
        ),
        "formulas_latex": [
            r"V_s \le V_R = 0.7 \beta_{hs} f_t h_0",
            r"\beta_{hs} = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \text{ mm} \le h_0 \le 2000 \text{ mm}",
            r"\text{inner support: } V_s = p_n \left( \frac{l}{2} - \frac{c}{2} - h_0 \right)",
            r"\text{corner column: } V_s = 1.2 p_n \frac{A_p}{b_s} \text{, behind the line } x + y = s",
            r"s = x_c + y_c + \sqrt{2} h_0",
            r"A_p = x_p y_p - \frac{s^2 - \max(s - x_p, 0)^2 - \max(s - y_p, 0)^2}{2}",
            r"b_s = \sqrt{2} \left( \min(s, x_p) - \max(s - y_p, 0) \right)",
            r"\text{beside core: } V_s = \frac{p_n A - N_e}{b}",
        ],
    },
    "mechanical/C-5105": {
        "group": "foundation-rafts",
        "slug": "c-5105-beam-raft-slab",
        "featured_case": "C-5105-V1",
        "guidance": (
            "Use this for the slab between the beams of a raft. The ground tries to push the middle of the "
            "panel up between the beams. The answer checks punching and shear and tells how deep the slab "
            "must be."
        ),
        "formulas_latex": [
            r"F_l = p_n (l_{n1} - 2 h_0)(l_{n2} - 2 h_0)",
            r"R_p = 0.7 \beta_{hp} f_t u_m h_0, \quad u_m = 2 (l_{n1} + l_{n2} - 2 h_0)",
            r"h_{0n} = \frac{1}{4} \left( s - \sqrt{s^2 - \frac{4 p_n l_{n1} l_{n2}}{p_n + 0.7 \beta_{hp} f_t}} \right), \quad s = l_{n1} + l_{n2}",
            r"\text{two-way: } V_s = p_n \left( \frac{l_{n1}}{2} - h_0 \right) \frac{2 l_{n2} - l_{n1} - 2 h_0}{2}",
            r"\text{two-way: } V_R = 0.7 \beta_{hs} f_t (l_{n2} - 2 h_0) h_0",
            r"\text{one-way: } V_s = \frac{p_n l_{n1}}{2}, \quad V_R = 0.7 \beta_{hs} f_t h_0 \text{ per metre}",
            r"\beta_{hs} = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \text{ mm} \le h_0 \le 2000 \text{ mm}",
            r"\text{two-way: } h_{min} = \max \left( 400 \text{ mm}, \frac{l_{n1}}{14} \right); \quad \text{one-way: } h_{min} = 400 \text{ mm}",
            r"\eta = \max \left( \frac{F_l}{R_p}, \frac{V_s}{V_R} \right)",
        ],
    },
    "mechanical/C-5106": {
        "group": "foundation-rafts",
        "slug": "c-5106-raft-thickness-bars",
        "featured_case": "C-5106-V1",
        "guidance": (
            "Use this at the start of a raft design, or to check a drawing. It lists the smallest thickness, "
            "the concrete grade and the bars that must run through. Enter your bars to compare them with "
            "these limits."
        ),
        "formulas_latex": [
            r"\text{flat: } h \ge h_{min} = 500 \text{ mm}",
            r"\text{with beams: } h_{min} = \max \left( 400 \text{ mm}, \frac{l_{n1}}{14} \right)",
            r"h_1 = \frac{l}{6} \text{, for } h \text{ or } h_b",
            r"A_{sbt} \ge A_n = \max \left( \frac{A_{sb}}{3}, A_{min} \right)",
            r"A_{st} \ge A_{min} = 0.15 \% \cdot h",
            r"\rho_b = \frac{A_{sbt}}{h}, \quad \rho_t = \frac{A_{st}}{h}",
            r"h > 2000 \text{ mm: } A_m = \frac{\pi}{4} \cdot \frac{(12 \text{ mm})^2}{300 \text{ mm}}",
            r"\text{concrete} \ge \text{C30}",
        ],
    },
    "mechanical/C-5107": {
        "group": "foundation-rafts",
        "slug": "c-5107-raft-strip-moments",
        "featured_case": "C-5107-V1",
        "guidance": (
            "Use this for the bending moments of a flat raft with regular columns. Think of the raft as a "
            "floor turned upside down: the ground pushes up and the columns hold it. The strip along the "
            "columns takes most of the moment."
        ),
        "formulas_latex": [
            r"l_n = \max(l_1 - c_1, 0.65 l_1)",
            r"M_0 = \frac{p_n l_2 l_n^2}{8}",
            r"b_{cs} = \frac{\min(l_1, l_2)}{2}, \quad b_{ms} = l_2 - b_{cs}",
            r"M_{cs} = \frac{0.75 k_s M_0}{b_{cs}}, \quad M_{ms} = \frac{0.25 k_s M_0}{b_{ms}}",
            r"M_{cm} = \frac{0.60 k_m M_0}{b_{cs}}, \quad M_{mm} = \frac{0.40 k_m M_0}{b_{ms}}",
            r"M_e = \frac{k_e M_0}{b_{cs}}",
            r"\text{interior: } k_s = 0.65, \quad k_m = 0.35",
            r"\text{simply supported: } 0.75, 0.63, k_e = 0; \quad \text{slab edge: } 0.70, 0.52, 0.26",
            r"\text{edge beam: } 0.70, 0.50, k_e = 0.30; \quad \text{clamped: } 0.65, 0.35, 0.65",
            r"b_e = \min \left( c_2 + h, \frac{l}{4} \right) \text{, } l \text{ the shorter span}",
            r"M_{be} = \max(0.5 M_{cs} b_{cs}, M_b), \quad M_b = \alpha_m M_{unb}",
            r"\alpha_m = \frac{1}{1 + \frac{2}{3} \sqrt{(c_1 + h_0) / (c_2 + h_0)}}",
        ],
    },
    "mechanical/C-5108": {
        "group": "foundation-rafts",
        "slug": "c-5108-raft-column-band",
        "featured_case": "C-5108-V1",
        "guidance": (
            "Use this when you place the bars of a flat raft around a column. The column passes a part of its "
            "moment to the slab in a narrow band. That band needs more bars than the rest of the strip."
        ),
        "formulas_latex": [
            r"b_e = \min \left( b_c + h_0, \frac{l_2}{4} \right)",
            r"\alpha_m = \frac{1}{1 + \frac{2}{3} \sqrt{c_1 / c_2}}, \quad c_1 = h_c + h_0, \quad c_2 = b_c + h_0",
            r"M_e = \alpha_m M_{unb}, \quad A_m \text{ from bending of the width } b_e",
            r"A_h = \frac{A_{cs}}{2}, \quad A_e = \max(A_m, A_h, a_t b_e)",
            r"A_t = \frac{A_{cs}}{3}, \quad a_t = 0.0015 h \text{ per metre}",
        ],
    },
    "mechanical/C-5110": {
        "group": "foundation-rafts",
        "slug": "c-5110-raft-deflection-podium",
        "featured_case": "C-5110-V1",
        "guidance": (
            "Use this after you have worked out the settlement of a tall building with a low hall beside it. "
            "The raft must not bend too much, and the step to the hall must stay small. The result compares "
            "both with the limits of the code."
        ),
        "formulas_latex": [
            r"\Delta = s_m - \frac{s_1 + s_2}{2}, \quad \Delta_L = \frac{\Delta}{L} \le 0.5 \text{ mm/m}",
            r"i = \frac{|s_1 - s_2|}{L}",
            r"\delta_l = \frac{|s_t - s_p|}{l_p} \le 1 \text{ mm/m}",
        ],
    },
    "mechanical/C-5111": {
        "group": "foundation-rafts",
        "slug": "c-5111-pit-in-raft",
        "featured_case": "C-5111-V1",
        "guidance": (
            "Use this for a pit in a thick raft, for a lift or a pump. The bottom of the pit must hold the "
            "soil and the water. The result gives its height, its bars and the slope of its sides."
        ),
        "formulas_latex": [
            r"p = p_n + \gamma_{w1}\,\gamma_w\,t,\quad t = h_p + h - h_r",
            r"p\,(l_1 - 2 h_0)(l_2 - 2 h_0) \le 0.7\,\beta_{hp}\,f_t\cdot 2\,(l_1 + l_2 - 2 h_0)\,h_0",
            r"q_1 = \frac{p\,l_2^4}{l_1^4 + l_2^4},\quad q_2 = p - q_1",
            r"M_i = \frac{q_i\,l_i^2}{8},\quad M_{ie} = \frac{q_i\,l_i^2}{12}",
            r"l_s = \frac{t}{\sin\alpha},\quad l_b = l_s + 2\,l_a,\quad b_s = \frac{t}{\tan\alpha}",
        ],
    },
    "mechanical/C-5201": {
        "group": "foundation-rafts",
        "slug": "c-5201-box-foundation-size",
        "featured_case": "C-5201-V1",
        "guidance": (
            "Use this at the start of a design with a box foundation, a stiff concrete box below a tall "
            "building. Simple rules tell you how high the box must be and how much wall it needs. The result "
            "shows which rule decides."
        ),
        "formulas_latex": [
            r"H_{min} = \max \left( \frac{L}{20}, 3 \text{ m} \right)",
            r"A_{min} = \frac{L B}{12} \text{; for } \frac{L}{B} > 4 \text{ also } A_{wl} \ge \frac{L B}{18}",
            r"h_{min} = \max \left( 400 \text{ mm}, \frac{l_{n1}}{14} \right)",
            r"t_o \ge 250 \text{ mm}, \quad t_i \ge 200 \text{ mm}",
        ],
    },
    "mechanical/C-5204": {
        "group": "foundation-basements",
        "slug": "c-5204-box-foundation-lintel",
        "featured_case": "C-5204-V1",
        "guidance": (
            "Use this when a wall in a box foundation has a door. The parts of the wall above and below the "
            "door work as short beams. The result gives the force in each and if they are large enough."
        ),
        "formulas_latex": [
            r"\mu = \frac{1}{2}\left(\frac{b_1 h_1}{b_1 h_1 + b_2 h_2} + \frac{b_1 h_1^3}{b_1 h_1^3 + b_2 h_2^3}\right)",
            r"V_1 = \mu\,V + \frac{q_1\,l}{2}",
            r"V_2 = (1 - \mu)\,V + \frac{q_2\,l}{2}",
            r"M_1 = \frac{\mu\,V\,l}{2} + \frac{q_1\,l^2}{12}",
            r"M_2 = \frac{(1 - \mu)\,V\,l}{2} + \frac{q_2\,l^2}{12}",
            r"V_{max} = 0.25\,f_c\,A \ (h/b \le 4),\quad V_{max} = 0.20\,f_c\,A \ (h/b \ge 6)",
        ],
    },
    "mechanical/C-5301": {
        "group": "foundation-rafts",
        "slug": "c-5301-raft-punching-moment",
        "featured_case": "C-5301-V1",
        "guidance": (
            "Use this for a raft below a column that also brings a moment. The danger is that the column "
            "breaks through the raft, most of all at an edge or a corner. The result compares the highest "
            "shear stress with the strength of the concrete."
        ),
        "formulas_latex": [
            r"b_1 = c_1 + d \text{ inside, } c_1 + \frac{d}{2} + a_x \text{ at a free edge; } b_2 \text{ in the same way}",
            r"b_0 = n_x b_1 + n_y b_2, \quad n = 1 \text{ or } 2 \text{ sides}",
            r"V_u = N_u - q_u b_1 b_2",
            r"M_{gx} = M_x + N_u \left( e_1 - \frac{c_1 + d}{2} \right) - q_u b_1 b_2 \left( e_1 - \frac{b_1}{2} \right)",
            r"e_1 = \frac{n_x b_1^2}{2 b_0} \text{ at a free edge, else } \frac{b_1}{2}",
            r"J_x = n_x \left( \frac{d b_1^3}{12} + \frac{b_1 d^3}{12} + b_1 d \left( \frac{b_1}{2} - e_1 \right)^2 \right) + b_2 d e_1^2 + (n_y - 1) b_2 d (b_1 - e_1)^2",
            r"\gamma_x = 1 - \frac{1}{1 + \frac{2}{3} \sqrt{b_1 / b_2}}",
            r"v_u = \frac{V_u}{b_0 d} + \frac{\gamma_x M_{gx} e_1}{J_x} + \frac{\gamma_y M_{gy} e_2}{J_y}",
            r"v_c = 0.85 k_c \sqrt{f_c}, \quad k_c = \min \left( 4, 2 + \frac{4}{\beta_c}, \frac{\alpha_s d}{b_0} + 2 \right)",
            r"\alpha_s = 40 \text{ inner, } 30 \text{ edge, } 20 \text{ corner}, \quad w_x = c_2 + 3 h",
        ],
    },
    "mechanical/C-5302": {
        "group": "foundation-rafts",
        "slug": "c-5302-flexible-raft-strip",
        "featured_case": "C-5302-V1",
        "guidance": (
            "Use this for a strip of a raft that bends under its columns. The ground pushes harder below the "
            "columns than between them. The result gives the ground pressure and the moments below the "
            "columns and in the spans."
        ),
        "formulas_latex": [
            r"\lambda = \left( \frac{k B}{4 EI} \right)^{1/4}, \quad l \ge \frac{1.75}{\lambda}",
            r"M_i = -\frac{P_i}{4 \lambda} (0.24 \lambda l + 0.16), \quad p_i = \frac{5 P_i}{l} + \frac{48 M_i}{l^2}",
            r"p_{ml} = \frac{2 P_i l_r}{l_l l} - \frac{p_i l}{l_l}, \quad l = \frac{l_l + l_r}{2}",
            r"M_e = -\min \left( \frac{P}{4 \lambda} (0.13 \lambda l_1 + 1.06 \lambda C - 0.5), \; \frac{4 P - p_m l_1}{4 C + l_1} \cdot \frac{C^2}{2} \right)",
            r"p_e = \frac{4 P + 6 M_e / C - p_m l_1}{C + l_1}, \quad p_c = -\frac{3 M_e}{C^2} - \frac{p_e}{2}",
            r"M_m = \frac{l^2}{48} (p_l + 4 p_m + p_r) + \frac{M_l + M_r}{2}",
        ],
    },
    "mechanical/C-5304": {
        "group": "foundation-rafts",
        "slug": "c-5304-slab-wheel-loads",
        "featured_case": "C-5304-V1",
        "guidance": (
            "Use this for a floor slab on the ground below a forklift or the legs of a storage rack. Loads "
            "that stand close together bend the slab more than one load alone. The result gives the highest "
            "tension in the slab and the leg that causes it."
        ),
        "formulas_latex": [
            r"l = \left( \frac{E h^3}{12 (1 - \nu^2) k} \right)^{1/4}, \quad c_i = \sqrt{\frac{F_i}{\pi p_i}}",
            r"D \nabla^4 w + k w = p_i \text{ inside } c_i, \; 0 \text{ outside}",
            r"M_x = \sum (M_r \cos^2 \theta + M_t \sin^2 \theta), \quad M_y = \sum (M_r \sin^2 \theta + M_t \cos^2 \theta)",
            r"M_{xy} = \sum (M_r - M_t) \sin \theta \cos \theta",
            r"M_{max} = \frac{M_x + M_y}{2} + \sqrt{\left( \frac{M_x - M_y}{2} \right)^2 + M_{xy}^2}",
            r"\sigma_b = \frac{6 M_{max}}{h^2}",
        ],
    },
    "mechanical/C-5305": {
        "group": "foundation-rafts",
        "slug": "c-5305-floor-slab-joints",
        "featured_case": "C-5305-V1",
        "guidance": (
            "Use this for a concrete floor on the ground. Concrete shrinks when it dries, and saw cuts decide "
            "where it cracks. The result gives the distance between the cuts and the steel."
        ),
        "formulas_latex": [
            r"A_s = \frac{\mu\,\gamma_c\,h\,L}{2\,f_s}",
            r"f_s = \frac{2}{3}\,f_y \text{ (steel)},\quad f_s = 0.0012\,E_f \text{ (frp)}",
            r"L_r = \sqrt[3]{0.0109\,h\,(\rho\,f_y)^2} \le 23\ \text{m}",
            r"L_p \le \min(24\,h,\ 4.5\ \text{m}) \text{ with high shrinkage}",
        ],
    },
    "mechanical/C-5401": {
        "group": "foundation-basements",
        "slug": "c-5401-basement-wall-pressure",
        "featured_case": "C-5401-V1",
        "guidance": (
            "Use this for the outer wall of a basement. Soil, ground water and loads on the ground press on "
            "it from outside. The answer gives the pressure at the top and the base and the moments of a "
            "strip of the wall, one metre wide."
        ),
        "formulas_latex": [
            r"p(x) = K_0 \left( \gamma_E (\gamma z + \gamma' z_w) + \gamma_Q q \right) + \gamma_W \gamma_w z_w",
            r"z \text{ above and } z_w \text{ below the water at the depth } d_t + x, \quad \gamma_w = 10 \text{ kN/m}^3",
            r"E = \int p \, dx, \quad z_E = \frac{1}{E} \int p (H - x) \, dx",
            r"\text{propped: } M_B = \int p \frac{x (H^2 - x^2)}{2 H^2} dx, \quad M_T = 0",
            r"\text{clamped: } M_B = \int p \frac{x^2 (H - x)}{H^2} dx, \quad M_T = \int p \frac{x (H - x)^2}{H^2} dx",
            r"\text{cantilever: } M_B = \int p (H - x) \, dx, \quad V_T = 0",
            r"V_T = \frac{1}{H} \left( \int p (H - x) \, dx - M_B + M_T \right), \quad V_B = E - V_T",
            r"M_m = V_T x_m - M_T - \int_0^{x_m} p (x_m - x) \, dx, \quad \int_0^{x_m} p \, dx = V_T",
        ],
    },
    "mechanical/C-5402": {
        "group": "foundation-basements",
        "slug": "c-5402-basement-wall-bending",
        "featured_case": "C-5402-V1",
        "guidance": (
            "Use this when cross walls or columns with buttresses hold a basement wall on its sides too. The "
            "wall then bends both ways and needs less steel than a simple strip. The answer gives the moments "
            "and the bars for both faces."
        ),
        "formulas_latex": [
            r"D \nabla^4 w = p(y) \text{, } p \text{ from } p_T \text{ at the top to } p_B \text{ at the base}",
            r"M_x = -D \left( \frac{\partial^2 w}{\partial x^2} + \nu \frac{\partial^2 w}{\partial y^2} \right), \quad M_y = -D \left( \frac{\partial^2 w}{\partial y^2} + \nu \frac{\partial^2 w}{\partial x^2} \right)",
            r"\text{fixed edge: } w = 0 \text{ and no turn; pinned edge: } w = 0 \text{; free edge: no forces}",
            r"A = \frac{\alpha_1 f_c h_0}{f_y} \left( 1 - \sqrt{1 - \frac{2 M}{\alpha_1 f_c h_0^2}} \right)",
            r"A \ge A_{min} = \max \left( 0.20 \%, 0.45 \frac{f_t}{f_y} \right) h",
        ],
    },
    "mechanical/C-5403": {
        "group": "foundation-basements",
        "slug": "c-5403-wall-crack-width",
        "featured_case": "C-5403-V1",
        "guidance": (
            "Use this to check that a basement wall does not crack too wide. Wide cracks let water in and let "
            "the bars rust. The answer also checks the shear, because walls and slabs have no stirrups."
        ),
        "formulas_latex": [
            r"w_{max} = 1.9 \psi \frac{\sigma_s}{E_s} \left( 1.9 c_s + 0.08 \frac{d_{eq}}{\rho_{te}} \right)",
            r"\psi = 1.1 - 0.65 \frac{f_{tk}}{\rho_{te} \sigma_s}, \quad 0.2 \le \psi \le 1",
            r"\sigma_s = \frac{M_q}{0.87 h_0 A_s}, \quad h_0 = h - c_s - \frac{d}{2}",
            r"\rho_{te} = \frac{A_s}{0.5 h} \ge 0.01, \quad d_{eq} = d \text{, or } \frac{d}{0.7} \text{ for plain bars}",
            r"20 \text{ mm} \le c_s \le 65 \text{ mm in the formula}",
            r"\eta_w = \frac{w_{max}}{w_{lim}}",
            r"V_R = 0.7 \beta_h f_t h_0, \quad \beta_h = \left( \frac{800}{h_0} \right)^{1/4}, \quad 800 \le h_0 \le 2000 \text{ mm}",
        ],
    },
    "mechanical/C-5404": {
        "group": "foundation-basements",
        "slug": "c-5404-uplift-slab",
        "featured_case": "C-5404-V1",
        "guidance": (
            "Use this for a thin basement slab between separate footings, below the ground water. The "
            "footings carry the building, and the slab only keeps the water out. The water pushes it up, so "
            "its top needs steel in the middle of the spans."
        ),
        "formulas_latex": [
            r"q_n = \gamma_W p_w - \gamma_G g, \quad p_w = \gamma_w h_w, \quad \gamma_w = 10 \text{ kN/m}^3",
            r"l_n = \max(l_1 - c_1, 0.65 l_1)",
            r"M_0 = \frac{q_n l_2 l_n^2}{8}",
            r"b_{cs} = \frac{\min(l_1, l_2)}{2}, \quad b_{ms} = l_2 - b_{cs}",
            r"M_{cs} = \frac{0.75 k_s M_0}{b_{cs}}, \quad M_{ms} = \frac{0.25 k_s M_0}{b_{ms}}",
            r"M_{cm} = \frac{0.60 k_m M_0}{b_{cs}}, \quad M_{mm} = \frac{0.40 k_m M_0}{b_{ms}}",
            r"M_e = \frac{k_e M_0}{b_{cs}}",
            r"\text{interior: } k_s = 0.65, \quad k_m = 0.35",
            r"\text{simply supported: } 0.75, 0.63, k_e = 0; \quad \text{slab edge: } 0.70, 0.52, 0.26",
            r"\text{edge beam: } 0.70, 0.50, k_e = 0.30; \quad \text{clamped: } 0.65, 0.35, 0.65",
            r"A = \frac{\alpha_1 f_c h_0}{f_y} \left( 1 - \sqrt{1 - \frac{2 M}{\alpha_1 f_c h_0^2}} \right)",
            r"A \ge A_{min} = \max \left( 0.20 \%, 0.45 \frac{f_t}{f_y} \right) h",
            r"h \ge 350 \text{ mm}",
        ],
    },
    "mechanical/C-5406": {
        "group": "foundation-basements",
        "slug": "c-5406-tank-crack-control",
        "featured_case": "C-5406-V1",
        "guidance": (
            "Use this for the walls and the floor of a concrete water tank. Fine cracks let water through, so "
            "their width must stay small. The result gives the crack width from loads or from the cooling of "
            "young concrete."
        ),
        "formulas_latex": [
            r"a_{cr} = \sqrt{\left( \frac{s}{2} \right)^2 + \left( c + \frac{\varphi}{2} \right)^2} - \frac{\varphi}{2}, \quad A_f = \frac{\pi \varphi^2}{4} \cdot \frac{1000}{s}",
            r"\text{bending: } w = \frac{3 a_{cr} \varepsilon_m}{1 + 2 (a_{cr} - c) / (D - x)}",
            r"\varepsilon_1 = \frac{M}{A_f (d - x/3) E_s} \cdot \frac{D - x}{d - x}",
            r"0.2 \text{ mm: } \varepsilon_2 = \frac{1000 (D - x)^2}{3 E_s A_f (d - x)} \text{; } 0.1 \text{ mm: 1.5 times}",
            r"\text{tension: } w = 3 a_{cr} \varepsilon_m, \quad \varepsilon_1 = \frac{N}{2 A_f E_s}",
            r"0.2 \text{ mm: } \varepsilon_2 = \frac{2 \cdot 1000 D}{3 E_s \cdot 2 A_f} \text{; } 0.1 \text{ mm: 1.5 times}",
            r"\varepsilon_m = \varepsilon_1 - \varepsilon_2 \ge 0",
            r"\text{cooling: } S_{max} = \frac{r \varphi}{2 \rho}, \quad r = 1 \text{ plain, } \frac{2}{3} \text{ deformed}",
            r"w = S_{max} \frac{\alpha}{2} (T_1 + T_2), \quad \rho \ge \rho_{cr} = \frac{f_{ct}}{f_y}",
            r"\text{GB 50069: } \frac{N}{A_0} + \frac{M}{1.75 W} \le 0.87 f_{tk}",
        ],
    },
    "mechanical/C-5407": {
        "group": "foundation-basements",
        "slug": "c-5407-tank-flotation",
        "featured_case": "C-5407-V1",
        "guidance": (
            "Use this for a concrete tank or basin in wet ground. When such a tank stands empty, for example "
            "for cleaning, the ground water can lift it like a boat. The answer compares the weight with the "
            "uplift and tells what is missing."
        ),
        "formulas_latex": [
            r"F_w = \gamma_w h_w A_b, \quad \gamma_w = 10 \text{ kN/m}^3",
            r"A_b = k (L + 2 a)(B + 2 a), \quad A_o = k L B, \quad A_i = k (L - 2 t_w)(B - 2 t_w)",
            r"k = 1 \text{, or } \frac{\pi}{4} \text{ with } B = L \text{ for a round tank}",
            r"G_c = \gamma_c \left( A_b t_b + (A_o - A_i) H + A_o t_r \right) + G_e",
            r"G_s = (A_b - A_o) \left( \gamma_{sat} h_1 + \gamma_s (h_s - h_1) \right) \text{, } h_1 \text{ the part below the water}",
            r"G_r = A_o \left( \gamma_{sat} h_2 + \gamma_s (h_r - h_2) \right) \text{, } h_2 \text{ the part below the water}",
            r"K = \frac{G_c + G_s + G_r}{F_w} \ge K_s",
            r"\Delta G = \max(K_s F_w - G, 0)",
            r"h_{max} = \frac{G}{K_s \gamma_w A_b}, \quad q_b = \gamma_w h_w - \gamma_c t_b",
        ],
    },
    "mechanical/C-5408": {
        "group": "foundation-basements",
        "slug": "c-5408-small-trench",
        "featured_case": "C-5408-V1",
        "guidance": (
            "Use this for a small concrete trench in the ground for cables or pipes. The soil bends the walls "
            "and the floor. The result gives the bars, and shows if the trench can float up in ground water."
        ),
        "formulas_latex": [
            r"M_w = \frac{p_0\,H^2}{2} + \frac{K\,\gamma\,H^3}{6} + \frac{(1 - K)\,\gamma_w\,z_w^3}{6} - R_c\,H,\quad p_0 = K\,(q + \gamma\,h_0)",
            r"R_c = \frac{3\,p_0\,H}{8} + \frac{K\,\gamma\,H^2}{10} + \frac{(1 - K)\,\gamma_w\,(5\,H\,z_w^4 - z_w^5)}{40\,H^3} \text{ (propped wall)}",
            r"M_t = \frac{G_w + F_c}{b + 2\,t_w}\cdot\frac{(b + t_w)^2}{8},\quad M_n = M_t - M_w",
            r"A = \frac{M}{0.9\,f_y\,(t - a_s)}",
            r"F_f = \frac{G + G_c}{\gamma_w\,(b + 2\,t_w)\,h_w} \ge 1.05",
        ],
    },
    "mechanical/C-5409": {
        "group": "foundation-basements",
        "slug": "c-5409-movement-joint-spacing",
        "featured_case": "C-5409-V1",
        "guidance": (
            "Use this for a long building, wall or tank. It grows in summer and shrinks in winter, so it "
            "needs gaps. The result gives how far apart the gaps may be and how wide they should be."
        ),
        "formulas_latex": [
            r"n_s = \left\lceil \frac{L}{l_{max}} \right\rceil",
            r"\Delta_c = \alpha_c\,\Delta T_u\,l_j",
            r"\Delta_o = \left(\alpha_c\,\Delta T_d + \varepsilon_s\cdot 10^{-6}\right) l_j",
            r"w_{min} = \max\left(20\ \text{mm},\ \frac{\Delta_c}{c_f}\right) \text{ for a tank}",
        ],
    },
    "mechanical/C-6001": {
        "group": "foundation-piles",
        "slug": "c-6001-pile-head-loads",
        "featured_case": "C-6001-V1",
        "guidance": (
            "Use this when a column with a moment stands on a group of piles. The moment presses the piles on "
            "one side down and lifts the others. The answer gives the load on the most and the least loaded "
            "pile for any layout."
        ),
        "formulas_latex": [
            r"N_k = \frac{F_k + G_k}{n}",
            r"N_{ik} = N_k + a (x_i - x_c) + b (y_i - y_c)",
            r"a = \frac{M_{xg} S_{yy} - M_{yg} S_{xy}}{S_{xx} S_{yy} - S_{xy}^2}",
            r"b = \frac{M_{yg} S_{xx} - M_{xg} S_{xy}}{S_{xx} S_{yy} - S_{xy}^2}",
            r"M_{xg} = M_x + F_k (x_F - x_c) + H_x h, \quad M_{yg} = M_y + F_k (y_F - y_c) + H_y h",
            r"S_{xx} = \sum (x_i - x_c)^2, \quad S_{yy} = \sum (y_i - y_c)^2, \quad S_{xy} = \sum (x_i - x_c)(y_i - y_c)",
            r"H_{ik} = \frac{\sqrt{H_x^2 + H_y^2}}{n}",
        ],
    },
    "mechanical/C-6002": {
        "group": "foundation-piles",
        "slug": "c-6002-pile-load-check",
        "featured_case": "C-6002-V1",
        "guidance": (
            "Use this to compare the loads on your piles with what one pile can carry. The most loaded pile "
            "may carry a little more than the average, and a little more again in an earthquake."
        ),
        "formulas_latex": [
            r"N_k \le R_m, \quad N_{kmax} \le R_x, \quad H_{ik} \le R_h",
            r"\text{basic: } R_m = R, \quad R_x = 1.2 R",
            r"\text{earthquake: } R_m = 1.25 R, \quad R_x = 1.5 R",
            r"\text{pipe piles in an earthquake: } H_{ik} \le 1.25 R_h",
            r"R_n = \max \left( \frac{N_k}{R_m / R}, \frac{N_{kmax}}{R_x / R} \right)",
            r"\eta = \max \left( \frac{N_k}{R_m}, \frac{N_{kmax}}{R_x}, \frac{H_{ik}}{R_h} \right)",
        ],
    },
    "mechanical/C-6003": {
        "group": "foundation-piles",
        "slug": "c-6003-cap-soil-share",
        "featured_case": "C-6003-V1",
        "guidance": (
            "Use this when friction piles stand below a cap that rests firmly on the soil. The soil under the "
            "cap then carries a small part of the load. Wide pile spacing makes this part larger."
        ),
        "formulas_latex": [
            r"R = R_a + R_c",
            r"R_c = \eta_c f_{ak} A_c \text{; earthquake: } R_c = \frac{\zeta_a}{1.25} \eta_c f_{ak} A_c",
            r"A_c = \frac{A}{n} - A_{ps}",
            r"s_a = \sqrt{\frac{A}{n}} \text{ unless given}",
            r"\eta = \frac{N_k}{R} \text{; earthquake: } \eta = \frac{N_k}{1.25 R}",
            r"g_R = \frac{R_c}{R_a}",
        ],
    },
    "mechanical/C-6004": {
        "group": "foundation-piles",
        "slug": "c-6004-pile-spacing",
        "featured_case": "C-6004-V1",
        "guidance": (
            "Use this before you draw a pile layout. Piles that stand too close share the same soil and carry "
            "less, and driven piles push their neighbours aside. The answer gives the least distance between "
            "the centres."
        ),
        "formulas_latex": [
            r"\text{large group: } \ge 3 \text{ rows}, \ge 9 \text{ friction piles, equal spacing}",
            r"\text{bored: } s_{min} = 3 d \text{; end bearing: } 2.5 d",
            r"\text{partly displacing: } 3.5 d \text{ or } 3 d \text{, in saturated clay } 4 d \text{ or } 3.5 d",
            r"\text{displacing: } 4 d \text{ or } 3.5 d \text{, in saturated clay } 4.5 d \text{ or } 4 d",
            r"\text{bored bell: } 2 D \text{ or } 1.5 D \text{; for } D > 2 \text{ m: } D + 2 \text{ m or } D + 1.5 \text{ m}",
            r"\text{rammed bell: } \max(2.2 D, 4 d) \text{ or } \max(2 D, 3.5 d)",
            r"\text{rammed bell in saturated clay: } \max(2.5 D, 4.5 d) \text{ or } \max(2.2 D, 4 d)",
            r"\eta = \frac{s_{min}}{\min(s, s_2)}",
        ],
    },
    "mechanical/C-6005": {
        "group": "foundation-piles",
        "slug": "c-6005-raked-pile-group",
        "featured_case": "C-6005-V1",
        "guidance": (
            "Use this when some piles of a group stand at an angle, for example below a quay or a bridge "
            "pier. Raked piles take a sideways push along their axis. The result shows which row works "
            "hardest and whether a pile is pulled."
        ),
        "formulas_latex": [
            r"N_i = k_a \left( u \sin \beta_i + (w + \theta x_i) \cos \beta_i \right)",
            r"Q_i = k_l \left( u \cos \beta_i - (w + \theta x_i) \sin \beta_i \right)",
            r"H = \sum n_i (N_i \sin \beta_i + Q_i \cos \beta_i)",
            r"V = \sum n_i (N_i \cos \beta_i - Q_i \sin \beta_i)",
            r"M = \sum n_i x_i (N_i \cos \beta_i - Q_i \sin \beta_i)",
            r"\eta = \max \left( \frac{N_{max}}{R}, \frac{-N_{min}}{R_t} \right)",
        ],
    },
    "mechanical/C-6007": {
        "group": "foundation-piles",
        "slug": "c-6007-pile-count-cap",
        "featured_case": "C-6007-V1",
        "guidance": (
            "Use this at the start of a design to see how many piles a column needs and how large the cap "
            "becomes. It tries all regular layouts and takes the one with the fewest piles. The weight of the "
            "cap is part of the load."
        ),
        "formulas_latex": [
            r"n = n_x n_y \text{, the smallest } n \text{ with } \eta \le 1",
            r"L = (n_x - 1) s + 2 a_e, \quad B = (n_y - 1) s + 2 a_e \text{, both } \ge 0.5 \text{ m}",
            r"a_e = \max \left( d, \frac{d}{2} + 0.15 \text{ m} \right)",
            r"G_k = \gamma_G d_c L B, \quad N_k = \frac{F_k + G_k}{n}",
            r"N_{kmax} = N_k + \frac{6 M_x}{s n (n_x + 1)} + \frac{6 M_y}{s n (n_y + 1)}",
            r"\eta = \max \left( \frac{N_k}{R}, \frac{N_{kmax}}{1.2 R} \right)",
            r"\text{earthquake: } \eta = \max \left( \frac{N_k}{1.25 R}, \frac{N_{kmax}}{1.5 R} \right)",
            r"n_0 = \frac{F_k}{R}",
        ],
    },
    "mechanical/C-6101": {
        "group": "foundation-piles",
        "slug": "c-6101-pile-capacity",
        "featured_case": "C-6101-V1",
        "guidance": (
            "Use this for a first estimate of what one pile can carry. The soil holds the pile by friction "
            "along the shaft and by pressure below the tip. Take the resistances from the soil report, layer "
            "by layer."
        ),
        "formulas_latex": [
            r"Q_s = u \sum q_{si} l_i, \quad Q_p = q_p A_p",
            r"\text{ultimate values: } Q_{uk} = Q_s + Q_p, \quad R_a = \frac{Q_{uk}}{K}",
            r"\text{characteristic values: } R_a = Q_s + Q_p",
            r"\text{round: } u = \pi d, \quad A_p = \frac{\pi d^2}{4}; \quad \text{square: } u = 4 d, \quad A_p = d^2",
            r"\alpha_p = \frac{Q_p}{Q_s + Q_p}, \quad l = \sum l_i",
        ],
    },
    "mechanical/C-6103": {
        "group": "foundation-piles",
        "slug": "c-6103-large-bored-pile",
        "featured_case": "C-6103-V1",
        "guidance": (
            "Use this for bored piles of 0.8 m and more, with or without a wide foot. In large piles each "
            "square metre of shaft and tip carries less, and the soil just above the foot does not hold the "
            "shaft. The answer takes both into account."
        ),
        "formulas_latex": [
            r"Q_s = \pi d \sum \psi_{si} q_{si} l_i, \quad Q_p = \psi_p q_p A_p, \quad A_p = \frac{\pi D^2}{4}",
            r"\text{clay, silt: } \psi_c = \left( \frac{0.8}{d} \right)^{1/5}, \quad \psi_p = \left( \frac{0.8}{D} \right)^{1/4}",
            r"\text{sand, gravel: } \psi_s = \left( \frac{0.8}{d} \right)^{1/3}, \quad \psi_p = \left( \frac{0.8}{D} \right)^{1/3}",
            r"\text{jgj94: } Q_{uk} = Q_s + Q_p, \quad R_a = \frac{Q_{uk}}{K}",
            r"\text{jgjt225: all } \psi = 1, \quad R_a = Q_s + Q_p",
            r"\text{with a bell the last } 2 d \text{ of the shaft do not count}, \quad l_s = \sum l_i - 2 d",
        ],
    },
    "mechanical/C-6104": {
        "group": "foundation-piles",
        "slug": "c-6104-open-pile-plug",
        "featured_case": "C-6104-V1",
        "guidance": (
            "Use this for steel pipe piles and hollow concrete piles with an open end. While the pile goes "
            "down, soil moves into it and forms a plug. The deeper the tip stands in firm soil, the better "
            "the plug works."
        ),
        "formulas_latex": [
            r"Q_{uk} = u \sum q_{si} l_i + q_p A_w, \quad R_a = \frac{Q_{uk}}{K}",
            r"\text{steel pipe: } A_w = \lambda_p A_g, \quad A_g = \frac{\pi d^2}{4}",
            r"\text{hollow pile: } A_w = A_g - A_h + \lambda_p A_h, \quad A_h = \frac{\pi d_1^2}{4}",
            r"\text{open tip: } \lambda_p = \min \left( 0.16 \frac{h_b}{d_p}, 0.8 \right); \quad \text{closed tip: } \lambda_p = 1",
            r"\text{steel pipe: } d_p = \frac{d}{\sqrt{n_c}}; \quad \text{hollow pile: } d_p = d_1",
            r"h_5 = 5 d_p",
        ],
    },
    "mechanical/C-6105": {
        "group": "foundation-piles",
        "slug": "c-6105-rock-socket-pile",
        "featured_case": "C-6105-V1",
        "guidance": (
            "Use this for a bored pile whose foot stands in sound rock. One factor covers the side and the "
            "tip of the socket together. It grows with the depth in the rock, but more and more slowly."
        ),
        "formulas_latex": [
            r"Q_{uk} = Q_{sk} + Q_{rk}, \quad R_a = \frac{Q_{uk}}{K}",
            r"Q_{sk} = \pi d \sum q_{si} l_i",
            r"Q_{rk} = \zeta_r f_{rk} A_p, \quad A_p = \frac{\pi d^2}{4}",
            r"\text{mud: } \zeta_r = \zeta_t; \quad \text{dry or grouted: } \zeta_r = 1.2 \zeta_t",
            r"\zeta_t \text{ from Table 5.3.9 at } \frac{h_r}{d} \text{, linear between its values}",
            r"15 \text{ MPa} < f_{rk} < 30 \text{ MPa: linear between soft and hard rock}",
            r"\text{level rock: } h_{min} = \max(0.2 d, 0.2 \text{ m}); \quad \text{sloping: } \max(0.4 d, 0.5 \text{ m})",
        ],
    },
    "mechanical/C-6106": {
        "group": "foundation-piles",
        "slug": "c-6106-grouted-bored-pile",
        "featured_case": "C-6106-V1",
        "guidance": (
            "Use this for a bored pile that gets cement grout pumped around its tip after casting. The grout "
            "repairs loose soil and the pile carries much more. Give the sections on the shaft too if they "
            "are grouted."
        ),
        "formulas_latex": [
            r"R_a = \frac{Q_{uk}}{K}, \quad Q_{uk} = Q_{sk} + Q_{gsk} + Q_{gpk}",
            r"Q_{sk} = \pi d \sum \psi_{si} q_{si} l_j",
            r"Q_{gsk} = \pi d \sum \beta_{si} \psi_{si} q_{si} l_{gi}",
            r"Q_{gpk} = \beta_p \psi_p q_{pk} \frac{\pi d^2}{4}",
            r"d > 0.8 \text{ m, clay and silt: } \psi_s = \left( \frac{0.8}{d} \right)^{1/5}, \quad \psi_p = \left( \frac{0.8}{d} \right)^{1/4}",
            r"d > 0.8 \text{ m, sand, gravel, rock: } \psi_s = \psi_p = \left( \frac{0.8}{d} \right)^{1/3}",
            r"\text{wet: 12 m above the tip and above each section}",
            r"\text{dry: 6 m above the tip, 6 m up and down at each section}",
        ],
    },
    "mechanical/C-6107": {
        "group": "foundation-piles",
        "slug": "c-6107-pile-from-cone-test",
        "featured_case": "C-6107-V1",
        "guidance": (
            "Use this for driven concrete piles when you have a cone test at the site. The test is like a "
            "small pile, so its values lead straight to the strength of the real one. Pick the kind of cone "
            "first, because each kind has its own formulas."
        ),
        "formulas_latex": [
            r"R_a = \frac{Q_{uk}}{K}, \quad Q_{uk} = Q_{sk} + Q_{pk}",
            r"Q_{sk} = u \sum q_{si} l_i, \quad Q_{pk} = \alpha p_{sk} A_p",
            r"\text{single, upper 6 m: } q_s = 15 \text{ kPa}",
            r"\text{single, } S = 1: q_s = 0.05 p \text{ to } p = 1000 \text{ kPa, then } 0.025 p + 25 \le 125",
            r"\text{single, } S = 2: q_s = 0.05 p \text{ to } p = 600 \text{ kPa, then } 0.016 p + 20.45 \le 100",
            r"\text{single, } S = 3, 4: q_s = \eta_s \cdot 0.02 p \le 100 \eta_s",
            r"\text{single: } p_{sk} = \frac{p_1 + \beta C p_2}{2} \text{, or } C p_2 \text{ when it is below } p_1",
            r"\text{single: } \alpha = 0.75 \text{ to 15 m, } 0.90 \text{ from 30 m}",
            r"\text{double: } q_s = 10.04 f_s^{0.45} \text{ (clay, silt)}, \quad 5.05 f_s^{0.55} \text{ (sand)}",
            r"\text{double: } p_{sk} = \frac{p_1 + p_2}{2}, \quad \alpha = \frac{2}{3} \text{ (clay, silt)}, \; \frac{1}{2} \text{ (sand)}",
        ],
    },
    "mechanical/C-6108": {
        "group": "foundation-piles",
        "slug": "c-6108-pile-in-liquefied-soil",
        "featured_case": "C-6108-V1",
        "guidance": (
            "Use this when an earthquake can turn a sand layer around your piles into a liquid. The layer "
            "then holds the pile less, or not at all. The check looks at the shaking and at the time right "
            "after it."
        ),
        "formulas_latex": [
            r"R_a = \frac{Q_s + Q_p}{K}",
            r"R_{E1} = \frac{1.25 (Q_{s1} + Q_p)}{K}, \quad Q_{s1} = u \sum \psi_l q_{si} l_i",
            r"R_{E2} = \frac{1.25 (Q_{s2} + Q_p)}{K}",
            r"Q_{s2} \text{: without liquefied layers and without the first 2 m below the cap}",
            r"\frac{N_1}{N_{cr}} \le 0.6: \psi_l = 0 \text{ to a depth of 10 m, } \frac{1}{3} \text{ to 20 m}",
            r"\frac{N_1}{N_{cr}} \le 0.8: \psi_l = \frac{1}{3} \text{ to 10 m, } \frac{2}{3} \text{ to 20 m}",
            r"\frac{N_1}{N_{cr}} < 1.0: \psi_l = \frac{2}{3} \text{ to 10 m, } 1 \text{ to 20 m}",
            r"N_1 = N_i + 100 \rho \left( 1 - e^{-0.3 N_i} \right)",
            r"\eta = \max \left( \frac{N_{E1}}{R_{E1}}, \frac{N_{E2}}{R_{E2}} \right)",
        ],
    },
    "mechanical/C-6109": {
        "group": "foundation-piles",
        "slug": "c-6109-seismic-pile-check",
        "featured_case": "C-6109-V1",
        "guidance": (
            "Use this for buildings on piles in an earthquake region when the ground stays firm. Piles may "
            "carry a quarter more for a short shake. A deep basement also takes a part of the sideways push."
        ),
        "formulas_latex": [
            r"R_{aE} = 1.25 R_a, \quad R_{max} = 1.5 R_a",
            r"R_{hE} = 1.25 R_h",
            r"\lambda_f = \frac{0.2 \sqrt{H}}{d_f^{0.25}} \text{, } H \text{ and } d_f \text{ in m}",
            r"\text{with basement: } \lambda_p = \lambda_f \text{ within 0.3 to 0.9}",
            r"\text{piles only: } \lambda_p = 1",
            r"V_1 = \frac{\lambda_p V_0}{n}",
            r"\eta_1 = \frac{N_{Ek}}{R_{aE}}, \quad \eta_2 = \frac{N_{Emax}}{R_{max}}, \quad \eta_3 = \frac{V_1}{R_{hE}}",
            r"\eta = \max(\eta_1, \eta_2, \eta_3)",
        ],
    },
    "mechanical/C-6110": {
        "group": "foundation-piles",
        "slug": "c-6110-weak-layer-below-piles",
        "featured_case": "C-6110-V1",
        "guidance": (
            "Use this when soft soil lies below the firm layer that holds the pile tips. The whole group "
            "could push through. The load spreads on its way down, so a thick firm layer helps a lot."
        ),
        "formulas_latex": [
            r"p_z = \sigma_z + p_{cz}, \quad \eta = \frac{p_z}{f_{az}}",
            r"\sigma_z = \frac{F_k + G_k - Q_f}{(A_0 + 2 t \tan \theta)(B_0 + 2 t \tan \theta)}",
            r"Q_f = \frac{3}{2} (A_0 + B_0) \sum q_{si} l_i",
            r"p_{cz} = \gamma_m z, \quad z = \sum l_i + t",
            r"f_{az} = f_{ak} + \eta_d \gamma_m (z - 0.5)",
        ],
    },
    "mechanical/C-6111": {
        "group": "foundation-piles",
        "slug": "c-6111-pipe-pile-capacity",
        "featured_case": "C-6111-V1",
        "guidance": (
            "Use this for the common spun concrete pipe piles. It gives what the soil can carry and what the "
            "pile itself can carry. The smaller of the two decides."
        ),
        "formulas_latex": [
            r"Q_{uk} = Q_{sk} + Q_{pk}, \quad R_a = \frac{Q_{uk}}{K}",
            r"Q_{sk} = \pi d \sum q_{si} l_i, \quad Q_{pk} = q_p (A + \lambda_p A_{p1})",
            r"\text{open tip: } \lambda_p = \min \left( 0.16 \frac{h_b}{d}, 0.8 \right); \quad \text{closed tip: } \lambda_p = 1",
            r"d_1 = d - 2 t, \quad A = \frac{\pi (d^2 - d_1^2)}{4}, \quad A_{p1} = \frac{\pi d_1^2}{4}",
            r"N \le N_R = \psi_c f_c A",
            r"\text{hammered or clamped: } \psi_c = 0.70; \quad \text{jacked at the top: } 0.80; \quad \text{planted: } 0.85",
            r"\eta_g = \frac{N_k}{R_a}, \quad \eta_c = \frac{N}{N_R}, \quad \eta = \max(\eta_g, \eta_c)",
        ],
    },
    "mechanical/C-6112": {
        "group": "foundation-piles",
        "slug": "c-6112-composite-pile",
        "featured_case": "C-6112-V1",
        "guidance": (
            "Use this for a strong core in a column of soil mixed with cement. The core can slip in the "
            "column, or the column can slip in the soil. The result gives the load for both cases and takes "
            "the smaller one."
        ),
        "formulas_latex": [
            r"q_c = k_c\,f_{cu}",
            r"\text{stiff core: } R_c = u_c\,q_c\,l_c + u_c\sum q_{sj}\,l_j + q_{cp}\,A_c",
            r"\text{core inside the column: } R_s = \pi\,D\sum \xi_{si}\,q_{si}\,l_i + \alpha_p\,q_{pa}\,\frac{\pi\,D^2}{4}",
            r"\text{longer core: } R_s = \pi\,D\sum \xi_{si}\,q_{si}\,l_i + u_c\sum q_{sj}\,l_j + q_{cp}\,A_c",
            r"\text{pipe pile: } R_c = \frac{u_c\,q_c\,l_c}{2},\quad R_s = \frac{1}{2}\left(\pi\,D\sum \xi_{si}\,q_{si}\,l_i + q_{pa}\,\frac{\pi\,D^2}{4}\right)",
            r"R_a = \min(R_c,\ R_s)",
            r"\text{rammed base: } R_a = f_a\,A_e",
        ],
    },
    "mechanical/C-6201": {
        "group": "foundation-piles",
        "slug": "c-6201-nordlund-driven-pile",
        "featured_case": "C-6201-V1",
        "guidance": (
            "Use this for a steel, concrete or timber pile that is driven into sand. The result gives what "
            "the shaft and the toe can carry before the pile fails. Divide it by a safety factor to get the "
            "load you may use."
        ),
        "formulas_latex": [
            r"R_s = \sum K_\delta\,C_F\,p_d\,\sin\delta\;C_d\,\Delta d_i,\quad \delta = r_\delta\,\varphi_i",
            r"p_d = \text{effective soil pressure at the middle of the layer}",
            r"R_{t1} = \alpha_t\,N'_q\,A_t\,p_t,\quad p_t \le 3\,\text{ksf}",
            r"R_{t2} = q_L\,A_t,\quad R_t = \min(R_{t1},\ R_{t2})",
            r"Q_u = R_s + R_t,\quad Q_a = \frac{Q_u}{F_S}",
            r"\eta = \frac{N}{Q_a}",
        ],
    },
    "mechanical/C-6202": {
        "group": "foundation-piles",
        "slug": "c-6202-pile-alpha-method",
        "featured_case": "C-6202-V1",
        "guidance": (
            "Use this for piles that are driven into clay. The clay sticks to the pile, and in stiff clay it "
            "sticks less well than its strength suggests. The factor alpha says how much of the strength "
            "counts."
        ),
        "formulas_latex": [
            r"R_n = R_s + R_p",
            r"R_s = C_d \sum \alpha_i s_{ui} l_i",
            r"R_p = q_p A_p, \quad q_p = N_c s_u",
            r"\text{API: } \psi_i = \frac{s_{ui}}{\sigma_{vi}} \text{, with } \sigma_{vi} \text{ in the middle of the layer}",
            r"\psi_i \le 1: \quad \alpha_i = 0.5 \psi_i^{-0.5} \le 1",
            r"\psi_i > 1: \quad \alpha_i = 0.5 \psi_i^{-0.25}",
            r"\text{LRFD: } R_a = \varphi R_n; \quad \text{safety factor: } R_a = \frac{R_n}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6203": {
        "group": "foundation-piles",
        "slug": "c-6203-pile-beta-method",
        "featured_case": "C-6203-V1",
        "guidance": (
            "Use this for driven piles in sand, or for the long-term capacity in any soil. Both the friction "
            "and the pressure at the toe grow with the weight of the soil above."
        ),
        "formulas_latex": [
            r"R_n = R_s + R_p",
            r"R_s = C_d \sum \beta_i \sigma_{vi} l_i",
            r"R_p = q_p A_p, \quad q_p = N_t \sigma_p",
            r"\sigma_{vi} = p_0 + \sum_{j<i} \gamma_j l_j + \frac{\gamma_i l_i}{2}",
            r"\sigma_p = p_0 + \sum \gamma_i l_i",
            r"\text{LRFD: } R_a = \varphi R_n; \quad \text{safety factor: } R_a = \frac{R_n}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6204": {
        "group": "foundation-piles",
        "slug": "c-6204-pile-cone-capacity",
        "featured_case": "C-6204-V1",
        "guidance": (
            "Use this when a cone test was done where you plan to drive a pile. The cone is a small model of "
            "the pile, so its readings tell how strong the soil is. The result gives the resistance of the "
            "shaft and of the tip."
        ),
        "formulas_latex": [
            r"\text{Eslami: } q_E = q_c + u_2 (1 - a) - u_2 = q_c - a u_2",
            r"R_s = U \sum \frac{C_i}{100} \int q_E \, dz",
            r"q_{Eg} = \exp ( \text{mean of } \ln q_E ) \text{ from } 4 d \text{ below to } 8 d \text{ above the tip}",
            r"q_p = C_p q_{Eg}, \quad C_p = 1 \text{, above 16 in: } \frac{12 \text{ in}}{d}",
            r"\text{Sleeve, sand: } R_s = K_s U \left( \frac{1}{2} \int f_s \, dz \text{ to } 8 d + \int f_s \, dz \text{ below} \right)",
            r"\text{Sleeve, clay: } R_s = \alpha' U \int f_s \, dz",
            r"\text{Cone: } R_s = C_f U \int q_c \, dz, \quad C_f = 0.012, 0.018, 0.012, 0.008",
            r"q_p = \frac{q_{c1} + q_{c2}}{2} \le q_{lim} \text{, both along the lowest path}",
            r"q_{c1} \text{: least mean for } x \text{ from } 0.7 \text{ to } 3.75, \quad R_n = R_s + q_p A_p",
        ],
    },
    "mechanical/C-6205": {
        "group": "foundation-piles",
        "slug": "c-6205-spt-pile-brown",
        "featured_case": "C-6205-V1",
        "guidance": (
            "Use this for a driven pile when you have blow counts from a standard penetration test. The "
            "method comes from many load tests and works for sand, clay, gravel and soft rock. It also covers "
            "piles in tension and piles that a vibrator pushes in."
        ),
        "formulas_latex": [
            r"R_n = R_s + R_p",
            r"R_s = p \sum F_{vs} (A_b + B_b N_i) l_i",
            r"R_p = q_p (A_p + A_{pp} F_p)",
            r"q_p = 3.55 \text{ ksf} \cdot N_t \text{, times 0.56 for vibrated piles}",
            r"3 \le N \le 50",
            r"R_a = \varphi R_n \text{ or } \frac{R_n}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6206": {
        "group": "foundation-piles",
        "slug": "c-6206-driven-pile-on-rock",
        "featured_case": "C-6206-V1",
        "guidance": (
            "Use this for a pile that you drive down to rock. The result gives how much the rock below the "
            "tip can carry. It also shows if the pile itself is the weaker part."
        ),
        "formulas_latex": [
            r"RQD \le 70\,\%:\quad k_r = 0.33",
            r"RQD \text{ from 70 to 100 \%}:\quad k_r = 0.33 + 0.47\,\frac{RQD - 70}{30}",
            r"q_{p1} = k_r\,q_u",
            r"q_{p2} = P_s\,s_u\,N_c + \gamma\,D\,N_q + P_t\,b\,N_\gamma\,\frac{\gamma}{2}",
            r"\text{round: } P_s = 1.2,\ P_t = 0.7;\quad \text{square: } P_s = 1.25,\ P_t = 0.8",
            r"R_p = q_p\,A_p,\quad P_n = F_y\,A_p",
        ],
    },
    "mechanical/C-6207": {
        "group": "foundation-piles",
        "slug": "c-6207-pile-group-efficiency",
        "featured_case": "C-6207-V1",
        "guidance": (
            "Use this when several driven piles stand close together. In soft clay they hold less than the "
            "same number of single piles. The whole group can also sink as one block with the soil between "
            "the piles."
        ),
        "formulas_latex": [
            r"R_g = \min(R_1, R_{ng}) \text{, sand without a weak layer: } R_g = R_1",
            r"R_1 = E_g n R_n",
            r"\text{clay, } s_{u1} < 95.8 \text{ kPa, cap free: } E_g = 0.65 + 0.35 \frac{s/b - 2.5}{3.5} \le 1",
            r"\text{all other cases: } E_g = 1",
            r"R_{ng} = R_{bs} + R_{bb}, \quad R_{bs} = 2 D (B + Z) s_{u1}, \quad R_{bb} = B Z s_{u2} N_c",
            r"N_c = 5 \left( 1 + \frac{D}{5 B} \right) \left( 1 + \frac{B}{5 Z} \right) \le 9",
            r"\text{LRFD: } R_a = \varphi R_g; \quad \text{safety factor: } R_a = \frac{R_g}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6208": {
        "group": "foundation-piles",
        "slug": "c-6208-pile-group-uplift",
        "featured_case": "C-6208-V1",
        "guidance": (
            "Use this when wind, water or an earthquake pulls on driven piles. Each pile holds by friction. A "
            "group cannot hold more than the block of soil that it lifts."
        ),
        "formulas_latex": [
            r"R_r = \min(R_1, R_2) \text{, single pile: } R_r = R_1",
            r"R_1 = \varphi_{up} n R_s, \quad R_2 = 0.50 R_{ug}",
            r"\varphi_{up}: \alpha \text{ method } 0.25 \text{, Nordlund } 0.35 \text{, dynamic test } 0.50 \text{, load test } 0.60",
            r"\text{clay: } R_{ug} = 2 D (B + Z) s_u + W_g, \quad W_g = \gamma B Z D + W_c",
            r"\text{sand: } R_{ug} = W_g, \quad W_g = \gamma \left( B Z D + \frac{(B + Z) D^2}{4} + \frac{D^3}{12} \right) + W_c",
            r"\eta = \frac{N_t}{R_r}",
        ],
    },
    "mechanical/C-6209": {
        "group": "foundation-piles",
        "slug": "c-6209-open-pipe-pile-plug",
        "featured_case": "C-6209-V1",
        "guidance": (
            "Use this for a steel pipe pile that is open at its foot. Soil can fill the pipe and stick, or "
            "the pipe can cut through the soil. The result gives the load for both cases and the gain in the "
            "days after driving."
        ),
        "formulas_latex": [
            r"R_{so} = f_{so}\,\pi\,D\,L,\quad R_{si} = r_i\,f_{so}\,\pi\,d_i\,L_p,\quad d_i = D - 2\,t",
            r"R_{pl} = R_{so} + q_p\,\frac{\pi\,D^2}{4}",
            r"R_{un} = R_{so} + R_{si} + q_p\,\frac{\pi\,(D^2 - d_i^2)}{4} - \gamma_p\,\frac{\pi\,d_i^2}{4}\,L_p",
            r"R_n = \min(R_{pl},\ R_{un})",
            r"k_t = 1 + A_1\,\log\frac{t_d}{t_0} \text{, sand: } A_1 = 0.2,\ t_0 = 0.5 \text{ days, clay: } A_1 = 0.6,\ t_0 = 1 \text{ day}",
            r"R_t = k_t\,R_0",
        ],
    },
    "mechanical/C-6210": {
        "group": "foundation-pile-bodies",
        "slug": "c-6210-driving-stress-limits",
        "featured_case": "C-6210-V1",
        "guidance": (
            "Use this to see whether the hammer can damage a pile. The blows press the pile hard, and in soft "
            "soil a pull wave comes back up. Compare the stresses from a driving study with the limits here."
        ),
        "formulas_latex": [
            r"\text{steel: } \sigma_d = 0.25 f_y \text{, with load tests } 0.33 f_y \text{; } \sigma_c = \sigma_t = 0.9 f_y",
            r"\text{filled pipe: } P_d = 0.25 f_y A_s + 0.40 f_c A_c",
            r"\text{prestressed: } \sigma_d = 0.33 f_c - 0.27 f_{pe}",
            r"\text{prestressed: } \sigma_c = 0.85 f_c - f_{pe}, \; \sigma_t = f_{pe} + 0.25 \sqrt{f_c} \text{; corrosive: } \sigma_t = f_{pe}",
            r"\text{ordinary bars: } \sigma_d = 0.33 f_c, \; \sigma_c = 0.85 f_c, \; \sigma_t = 0.7 f_y",
            r"\text{timber: } \sigma_c = \sigma_t = 3 \sigma_a",
            r"\eta_c = \frac{\sigma_{dc}}{\sigma_c}, \quad \eta_t = \frac{\sigma_{dt}}{\sigma_t}",
        ],
    },
    "mechanical/C-6211": {
        "group": "foundation-piles",
        "slug": "c-6211-gates-pile-formula",
        "featured_case": "C-6211-V1",
        "guidance": (
            "Use this on site for a quick look at a driven pile. Measure how far the pile sinks under the "
            "last blows, and the formula gives its strength. The result is rough, so a load test is better "
            "for an important job."
        ),
        "formulas_latex": [
            r"\text{Gates: } R_u = 1.75 \sqrt{E_r} \log_{10} \left( \frac{10 \cdot 25.4 \text{ mm}}{s} \right) - 100 \text{ (kip, ft·lb)}",
            r"P_a = \frac{R_u}{F_S}",
            r"\text{Engineering News: } P_a = \frac{2 E_r}{s + k} \text{ (kip, ft·kip, in)}",
            r"N_b = \frac{304.8 \text{ mm}}{s}",
            r"\eta = \frac{N}{P_a}",
            r"\text{Gates: } s_w = \frac{254 \text{ mm}}{10^x}, \quad x = \frac{F_S P_w + 100}{1.75 \sqrt{E_r}}",
        ],
    },
    "mechanical/C-6301": {
        "group": "foundation-piles",
        "slug": "c-6301-drilled-shaft-clay",
        "featured_case": "C-6301-V1",
        "guidance": (
            "Use this for a bored pile in clay. The clay holds the shaft along its side and below its tip. "
            "The top and the bottom of the side do not count, because the soil there is loose or moves with "
            "the tip."
        ),
        "formulas_latex": [
            r"Q_u = Q_s + Q_t - W, \quad Q_{up} = 0.7 Q_s + W",
            r"Q_s = \pi D \sum \alpha_i s_{ui} l_{ci} \text{, } l_{ci} \text{ without } t_1 \text{ and } t_2",
            r"s_{ui} \le 1.5 p_a: \alpha_i = 0.55; \quad \text{above: } \alpha_i = 0.55 - 0.1 \left( \frac{s_{ui}}{p_a} - 1.5 \right)",
            r"Q_t = q_t \frac{\pi D^2}{4}, \quad q_t = N_c s_{ut} \le 3830 \text{ kPa}",
            r"N_c = 6 \left( 1 + 0.2 \frac{L}{D} \right) \le 9; \quad s_{ut} < 23.9 \text{ kPa: } 0.67 N_c",
            r"p_a = 101 \text{ kPa}, \quad t_2 = \max(1.524 \text{ m}, D)",
            r"\text{LRFD: } R_a = \varphi Q_u; \quad \text{safety factor: } R_a = \frac{Q_u}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6302": {
        "group": "foundation-piles",
        "slug": "c-6302-drilled-shaft-sand",
        "featured_case": "C-6302-V1",
        "guidance": (
            "Use this for a bored pile in sand. The friction grows with the weight of the soil above, but the "
            "factor beta gets smaller with depth. The pressure at the tip comes from the blow count of the "
            "standard penetration test."
        ),
        "formulas_latex": [
            r"Q_u = Q_s + Q_t - W, \quad Q_{up} = 0.7 Q_s + W",
            r"Q_s = \pi D \sum k_i f_i l_i, \quad f_i = \beta_i \sigma_{vi} \le 191 \text{ kPa}",
            r"\beta_i = 1.5 - 0.135 \sqrt{\frac{z_i}{0.3048 \text{ m}}}, \quad 0.25 \le \beta_i \le 1.2",
            r"\sigma_{vi} \text{ and } z_i \text{ in the middle of layer } i",
            r"Q_t = q_t \frac{\pi D^2}{4}",
            r"q_t = 57.5 \text{ kPa} \cdot N_{60}, \quad N_{60} \le 75",
            r"\text{LRFD: } R_a = \varphi Q_u; \quad \text{safety factor: } R_a = \frac{Q_u}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6303": {
        "group": "foundation-piles",
        "slug": "c-6303-shaft-in-rock",
        "featured_case": "C-6303-V1",
        "guidance": (
            "Use this for a drilled shaft that ends in rock. The rough wall of the socket holds most of the "
            "load. Cracks in the rock lower that hold, and weak concrete can also set the limit."
        ),
        "formulas_latex": [
            r"Q_{sr} = \pi D_r L_r q_{sr}",
            r"q_{sr} = 0.65 \alpha_1 p_a \sqrt{\frac{q_u}{p_a}} \le 0.65 p_a \sqrt{\frac{f_c}{p_a}}",
            r"Q_{tr} = 2.5 q_u \frac{\pi D_r^2}{4}",
            r"Q_u = Q_{sr}, \; Q_{tr} \text{ or } Q_{sr} + Q_{tr}",
            r"\alpha_1 = \alpha_E \text{, or } \frac{E_M}{E_R} \text{ by RQD}",
            r"R_a = \varphi Q_u \text{ or } \frac{Q_u}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6304": {
        "group": "foundation-piles",
        "slug": "c-6304-drilled-shaft-settlement",
        "featured_case": "C-6304-V1",
        "guidance": (
            "Use this when you know the strength of a drilled shaft and want to know how far it settles. The "
            "result gives a likely settlement and a range. It also shows how much of the load reaches the "
            "base."
        ),
        "formulas_latex": [
            r"Q = R_{sc}\,f_c(s_r) + R_{ss}\,f_s(s_r) + R_{sg}\,f_g(s_r) + R_b\,f_b(s_r)",
            r"s = s_r\,D",
            r"\eta = \frac{s_{max}}{s_a}",
        ],
    },
    "mechanical/C-6305": {
        "group": "foundation-piles",
        "slug": "c-6305-cfa-pile",
        "featured_case": "C-6305-V1",
        "guidance": (
            "Use this for piles that a long screw drills in one go, with concrete pumped in as the screw "
            "comes out. They are fast and quiet to build. The method follows the soil layers, both clay and "
            "sand."
        ),
        "formulas_latex": [
            r"R_n = \pi D \sum f_i l_i + q_p \frac{\pi D^2}{4}",
            r"\text{clay: } f_i = \alpha s_{ui}, \; \alpha = 0.55 \text{ to } \frac{s_u}{p_a} = 1.5 \text{, then down to 0.45 at 2.5}",
            r"\text{sand: } f_i = \beta \sigma_v \le 200 \text{ kPa}",
            r"\beta = 1.5 - 0.135 \sqrt{Z} \text{ (Z in ft)}, \; 0.25 \le \beta \le 1.2 \text{; N below 15: } \frac{\beta N}{15}",
            r"\text{clay: } q_p = N_c s_{ut} \text{; L below } 3 D \text{: times } \frac{2}{3} \left( 1 + \frac{L}{6 D} \right)",
            r"\text{sand: } q_p = 0.6 \text{ tsf} \cdot N_t, \; N_t \le 75",
            r"R_a = \varphi R_n \text{ or } \frac{R_n}{F_S}",
            r"\eta = \frac{N}{R_a}",
        ],
    },
    "mechanical/C-6306": {
        "group": "foundation-piles",
        "slug": "c-6306-drilled-displacement-pile",
        "featured_case": "C-6306-V1",
        "guidance": (
            "Use this for a pile made with a thick screw that pushes the soil aside. The soil gets denser, so "
            "the pile carries more. The result gives the load from test values of the soil."
        ),
        "formulas_latex": [
            r"\text{SPT, kPa: } f_s = 5\,N + 50\,g,\ N \le 50",
            r"\text{CPT, kPa: } f_s = 10\,q_c + 50\,g,\ q_c \text{ in MPa},\ \le 20",
            r"f_s \le 160 + 50\,g",
            r"\text{SPT, kPa: } q_p = 190\,N_t + 1340\,g_t",
            r"\text{CPT, kPa: } q_p = 400\,q_c + 1340\,g_t",
            r"q_p \le 7200 + 1420\,g_t",
            r"R_T = \pi\,D\,\sum f_s\,\Delta L + q_p\,\frac{\pi\,D^2}{4},\quad R_{all} = \frac{R_T}{F_S}",
        ],
    },
    "mechanical/C-6308": {
        "group": "foundation-pile-bodies",
        "slug": "c-6308-micropile-strength",
        "featured_case": "C-6308-V1",
        "guidance": (
            "Use this for thin drilled piles with a steel tube and a steel bar in grout. Steel carries most "
            "of the load. The part without the tube is often the weak point, so both parts are checked."
        ),
        "formulas_latex": [
            r"\text{compression: } P_c = 0.40 f_c A_g + 0.47 F_y (A_b + A_c)",
            r"\text{tension: } P_c = 0.55 F_y (A_b + A_c)",
            r"F_y = \min(F_{yc}, F_{yb}) \text{, in compression at most 600 MPa}",
            r"P_u = 0.40 f_c \left( \frac{\pi D_b^2}{4} - A_b \right) + 0.47 F_{yb} A_b \text{; tension: } 0.55 F_{yb} A_b",
            r"M_a = 0.55 F_{yc} W \text{, W for the outer diameter } D_o - 2 t_s",
            r"\eta_c = \frac{P}{P_c} + \frac{M}{M_a}, \quad \eta_u = \frac{P}{P_u}",
        ],
    },
    "mechanical/C-6309": {
        "group": "foundation-piles",
        "slug": "c-6309-micropile-bond-length",
        "featured_case": "C-6309-V1",
        "guidance": (
            "Use this to find how long the grouted part of a micropile must be. It also checks a whole group, "
            "because piles close together can sink as one block. The bond values are typical ranges, so "
            "confirm them with tests on site."
        ),
        "formulas_latex": [
            r"L_n = \frac{P F_S}{\alpha_1 \pi D_b}",
            r"P_a = \frac{\alpha_1 \pi D_b L_b}{F_S}",
            r"\text{compression: } Q_G = \min(\eta_g n P_a, Q_b)",
            r"Q_b = \frac{2 (B_g + L_g) D s_{u1} + B_g L_g N_c s_{u2}}{2}",
            r"N_c = 5 \left( 1 + 0.2 \frac{B_g}{L_g} \right) \left( 1 + 0.2 \frac{D}{B_g} \right) \text{; } \frac{D}{B_g} > 2.5: 7.5 \left( 1 + 0.2 \frac{B_g}{L_g} \right)",
            r"\text{uplift, clay: } Q_b = \frac{2 D (B_g + L_g) s_{u1} + W_g}{2}",
            r"\text{uplift, sand: } Q_b = \frac{(A_1 + A_2 + \sqrt{A_1 A_2}) D \gamma}{3}",
            r"A_1 = B_g L_g, \quad A_2 = \left( B_g + \frac{D}{2} \right) \left( L_g + \frac{D}{2} \right)",
        ],
    },
    "mechanical/C-6310": {
        "group": "foundation-piles",
        "slug": "c-6310-micropile-buckling",
        "featured_case": "C-6310-V1",
        "guidance": (
            "Use this for a thin steel pile that passes through very weak soil, water or a hole. There the "
            "pile can bend out sideways. The result shows if this can happen and how much load the pile can "
            "still carry."
        ),
        "formulas_latex": [
            r"E_{lim} = \frac{1}{\frac{4\,I}{A_c^2} \cdot \frac{E}{F_y^2}}",
            r"E_s \ge E_{lim}: \quad k_b = 1",
            r"E_s < E_{lim}: \quad k_b = \frac{F_a}{0.47\,F_y} \le 1",
            r"\lambda = \frac{K\,l}{\sqrt{I/A_c}},\quad C_c = \sqrt{\frac{2\,\pi^2\,E}{F_y}}",
            r"\lambda \le C_c:\ F_a = \frac{F_y}{FS}\left(1 - \frac{\lambda^2}{2\,C_c^2}\right);\quad \lambda > C_c:\ F_a = \frac{\pi^2\,E}{FS\,\lambda^2}",
            r"P_0 = 0.4\,f'_c\,A_g + 0.47\,F_y\,(A_b + A_c),\quad P_a = k_b\,P_0",
            r"P_{cr} = \frac{\pi^2\,E\,I}{l^2} + \frac{E_s\,l^2}{\pi^2}",
        ],
    },
    "mechanical/C-6311": {
        "group": "foundation-piles",
        "slug": "c-6311-small-piles",
        "featured_case": "C-6311-V1",
        "guidance": (
            "Use this for thin piles that help an old building or a small new one. Cement that is pressed in "
            "a second time makes them grip better. The result gives the load of one pile."
        ),
        "formulas_latex": [
            r"R_a = k_g\,u_p\sum q_{si}\,l_i + \alpha_p\,q_p\,A_p",
            r"k_g = 1.2 \ldots 1.4 \text{ (root pile)},\quad k_g = 1.3 \text{ (steel pipe)},\quad \text{with a second grouting}",
            r"\sigma_c = \frac{R_a}{A_p}",
        ],
    },
    "mechanical/C-6401": {
        "group": "foundation-piles",
        "slug": "c-6401-rock-pile-hong-kong",
        "featured_case": "C-6401-V1",
        "guidance": (
            "Use this for piles that stand in rock under the Hong Kong foundation code. Pick the class of the "
            "rock and the kind of pile. The code gives fixed safe values, so the result needs no further "
            "safety factor."
        ),
        "formulas_latex": [
            r"P_b = q_a \frac{\pi D_b^2}{4} \text{ (straight pile: } D_s \text{)}",
            r"P_s = \tau_a \pi D_s L_2, \; L_2 \le 2 D_s \text{ and 6 m; bell-out: } L_2 \le D_s \text{ and 3 m}",
            r"P_a = P_b, \; P_b + P_s \text{, or } \tau_a \pi D_s L_1",
            r"\text{mini-pile: } P_a = \min(P_{st}, \tau_a \pi D_s L_1, P_g)",
            r"P_{st} = 0.475 f_y n \frac{\pi d^2}{4}",
            r"P_g = 0.8 \text{ MPa} \cdot u_b L_1",
            r"T_a = \tau_t \pi D_s L_1 \text{; mini-pile: also } P_{st} \text{ and } P_g",
            r"\eta = \max \left( \frac{N}{P_a}, \frac{T}{T_a} \right)",
        ],
    },
    "mechanical/C-6402": {
        "group": "foundation-piles",
        "slug": "c-6402-hiley-formula",
        "featured_case": "C-6402-V1",
        "guidance": (
            "Use this to set the stop rule for pile driving in Hong Kong. It gives the depth that the pile "
            "may still sink in the last ten blows. You can also turn a measured value into a safe load."
        ),
        "formulas_latex": [
            r"P_u = \frac{E_1}{s + 0.5 (c_c + c_{pq})}, \quad s = \frac{S}{10}",
            r"E_1 = E_h W_h h \frac{W_h + e^2 (W_p + W_r)}{W_h + W_p + W_r}",
            r"P_a = \frac{P_u}{F}",
            r"S_c = 10 \left( \frac{E_1}{F P_w} - 0.5 (c_c + c_{pq}) \right)",
            r"S_f = \min(S_c, 50 \text{ mm}), \quad S_c \ge 25 \text{ mm}",
            r"r_c = \frac{c_{pq}}{L}",
            r"\eta = \frac{P_w}{P_a}",
        ],
    },
    "mechanical/C-6403": {
        "group": "foundation-piles",
        "slug": "c-6403-h-pile-uplift-hk",
        "featured_case": "C-6403-V1",
        "guidance": (
            "Use this for steel piles in sand that something pulls upward, by the rules of Hong Kong. The "
            "soil grips the sides of the pile. The result gives the pull that is safe and the pull at which "
            "the pile comes out."
        ),
        "formulas_latex": [
            r"\text{uniform: } \tau_s = 2\,f_a",
            r"\text{beta: } \tau_s = \min(\beta\,\sigma_v',\ 120\ \text{kPa})",
            r"\text{spt: } \tau_s = \min(1.5\,N_i,\ 120\ \text{kPa}),\quad \text{without trial piles } \min(0.75\,N_i,\ 60\ \text{kPa})",
            r"Q_u = U\sum \tau_s\,l_i,\quad \text{half of it for permanent load with beta and spt}",
            r"Q_a = \frac{\min(Q_u,\ W_g)}{F_s},\quad F_s = 2 \text{ for uniform}",
            r"R_u = \min(Q_u,\ W_g) + W_p,\quad R_a = Q_a + W_p",
            r"n_h = R_g\,n_{h1}",
        ],
    },
    "mechanical/C-6404": {
        "group": "foundation-piles",
        "slug": "c-6404-pile-capacity-is2911",
        "featured_case": "C-6404-V1",
        "guidance": (
            "Use this for a bored pile designed to the Indian code. Sand holds the pile by friction, clay by "
            "sticking to it. You can also start from blow counts."
        ),
        "formulas_latex": [
            r"Q_a = \frac{Q_u}{F_s}, \quad Q_u = Q_p + Q_s",
            r"\text{sand at the tip: } Q_p = A_p \left( \frac{D \gamma N_\gamma}{2} + P_D N_q \right)",
            r"\text{clay at the tip: } Q_p = 9 c_p A_p",
            r"Q_s = Q_f + Q_c, \quad Q_f = u \sum K_i P_{Di} \tan(\delta_i) l_i, \quad Q_c = u \sum \alpha_i c_i l_i",
            r"z_c = 15 D \text{ for } \phi \le 30^\circ \text{, } 20 D \text{ for } \phi \ge 40^\circ \text{, linear between}",
            r"N_\gamma = 2 (N_{q1} + 1) \tan \phi, \quad N_{q1} = e^{\pi \tan \phi} \tan^2 \left( 45^\circ + \frac{\phi}{2} \right)",
            r"\text{blow count: } Q_p = \min \left( 13 \frac{L_b}{D}, 130 \right) N A_p, \quad Q_s = \frac{N_s u L}{0.50}",
            r"\text{fine soil: } Q_p = \min \left( 10 \frac{L_b}{D}, 130 \right) N A_p, \quad Q_s = \frac{N_s u L}{0.60}",
            r"\eta = \frac{Q}{Q_a}",
        ],
    },
    "mechanical/C-6405": {
        "group": "foundation-piles",
        "slug": "c-6405-under-reamed-pile",
        "featured_case": "C-6405-V1",
        "guidance": (
            "Use this for a bored pile with wide bulbs near its foot, as used in swelling soil. The bulbs "
            "help against pushing and pulling. The result gives the safe load in both directions."
        ),
        "formulas_latex": [
            r"A_p = \frac{\pi\,D^2}{4},\quad A_a = \frac{\pi\,(D_u^2 - D^2)}{4},\quad d_n = d_1 + (n - 1)\,s_b",
            r"Q_p = 9\,C_p\,A_p,\quad Q_b = 9\,C_b\,A_a,\quad Q_c = C_b\,\pi\,D_u\,(d_n - d_1),\quad Q_f = 0.5\,C_a\,\pi\,D\,(d_f - d_n + d_1) \text{ (clay)}",
            r"Q_p = A_p\,\gamma\,(0.5\,D\,N_\gamma + d_f\,N_q),\quad Q_b = A_a\,\gamma\,(0.5\,D_u\,n\,N_\gamma + N_q\,\Sigma d_r) \text{ (sand)}",
            r"Q_f = 0.5\,\pi\,D\,\gamma\,K\,\tan\varphi_1\,(d_1^2 + d_f^2 - d_n^2),\quad K = 1.75 \text{ (sand)}",
            r"\varphi_1 = \frac{\varphi + 40^\circ}{2},\ K = 3 \text{ (compaction pile)};\quad \varphi_1 = \varphi \text{ (others)}",
            r"Q_u = Q_p + Q_b + Q_c + Q_f,\quad T_u = Q_b + Q_c + Q_f",
            r"P_s = \frac{Q_u}{F},\quad T_s = \frac{T_u}{F_u}",
        ],
    },
    "mechanical/C-6406": {
        "group": "foundation-piles",
        "slug": "c-6406-rock-socket-pile",
        "featured_case": "C-6406-V1",
        "guidance": (
            "Use this for a bored pile that ends in rock. You can start from the strength of a rock core, "
            "from a test in the hole or from the shear strength. The result gives the safe load of the tip "
            "and of the sides."
        ),
        "formulas_latex": [
            r"Q_s = Q_b + Q_f,\quad A_p = \frac{\pi\,D^2}{4},\quad Q_f = f_s\,\pi\,D\,l_f",
            r"Q_b = q_c\,N_j\,N_d\,A_p,\quad N_d = 0.8 + 0.2\,\frac{l_s}{D} \le 2,\quad f_s = \frac{q_c\,\alpha\,\beta}{F_s} \text{ (core strength)}",
            r"N_j = \frac{3 + S/D}{10\,\sqrt{1 + 300\,\delta/S}} \le 0.4 \text{, or } N_t",
            r"q_c = \sigma_{cs},\ N_j = 0.3,\ N_d = 1,\ \alpha = 0.05,\ \beta = 1 \text{ (strong rock)}",
            r"Q_b = \frac{(p_0 + K_b\,(p_l - p_0))\,A_p}{F},\quad l_f = l_s - 0.3\,\text{m} - \frac{D}{2} \text{ (pressuremeter)}",
            r"f_l = \frac{p_l}{3} + 3\,\text{t/m}^2 \text{ (moderately), Figure 3 (highly)},\quad f_s = \frac{\min(f_l,\ 0.05\,\sigma_{cs})}{F}",
            r"Q_b = \frac{9\,c_u\,A_p}{F},\quad f_s = \frac{0.9\,C_s}{F} \text{ (shear strength)}",
            r"\frac{l_s}{D} = 0,\ 1,\ 2,\ 3,\ 5,\ 7:\quad K_b = 0.8,\ 2.8,\ 3.6,\ 4.2,\ 4.9,\ 5.2",
        ],
    },
    "mechanical/C-6408": {
        "group": "foundation-piles",
        "slug": "c-6408-pile-methods-compared",
        "featured_case": "C-6408-V1",
        "guidance": (
            "Use this to compare several ways to find the strength of one pile. Each way comes from tests in "
            "its own soils. The result gives each value and a safe load from the lowest."
        ),
        "formulas_latex": [
            r"Q_u = Q_s + Q_p",
            r"\text{driven: } Q_s = \pi\,d\sum(\alpha_i\,s_{ui} + \beta_i\,\sigma_{vi}')\,l_i,\quad Q_p = A\,(9\,s_u \text{ or } N_t\,\sigma_v')",
            r"\text{drilled: } \alpha = 0.55,\quad 0.25 \le \beta = 1.5 - 0.135\sqrt{\frac{z}{0.3048\ \text{m}}} \le 1.2",
            r"\text{IS 2911: } Q_p = A\,(9\,c \text{ or } 0.5\,d\,\gamma\,N_\gamma + \sigma_v'\,N_q)",
            r"\text{JGJ 94: } Q_s = \pi\,d\sum q_{sik}\,l_i,\quad Q_p = A\,q_{pk}",
            r"Q_{safe} = \frac{Q_{min}}{F_S}",
        ],
    },
    "mechanical/C-6501": {
        "group": "foundation-piles",
        "slug": "c-6501-negative-skin-friction",
        "featured_case": "C-6501-V1",
        "guidance": (
            "Use this when the ground around a pile settles more than the pile, for example below new fill. "
            "The soil then hangs on the pile and pulls it down. The answer gives this extra load and what the "
            "lower part of the pile can still carry."
        ),
        "formulas_latex": [
            r"q_{ni} = \min(\xi_i \sigma_i, q_{si}), \quad \sigma_i = p + \sigma_{\gamma i} \text{ in the middle of layer } i",
            r"Q_{gn} = \eta_n \pi d \sum q_{ni} l_i \text{, layers above } l_n",
            r"\eta_n = \frac{s_{ax} s_{ay}}{\pi d \left( \frac{q_n}{\gamma_m} + \frac{d}{4} \right)} \le 1 \text{, single pile: } \eta_n = 1",
            r"l_n = k_s r l_0 \text{, } r \text{: clay, silt } 0.6 \text{; dense sand } 0.8 \text{; gravel } 0.9 \text{; rock } 1.0",
            r"\text{loess: } 1.1 l_n \text{, not on rock}",
            r"R_a = \frac{\pi d \sum q_{si} l_i + q_p \pi d^2 / 4}{K} \text{, layers below } l_n",
            r"\text{friction pile: } \eta = \frac{N_k}{R_a}",
            r"\text{end-bearing pile: } \eta = \frac{N_k + Q_{gn}}{R_a}, \quad N_{max} = N_k + Q_{gn}",
        ],
    },
    "mechanical/C-6502": {
        "group": "foundation-piles",
        "slug": "c-6502-neutral-plane",
        "featured_case": "C-6502-V1",
        "guidance": (
            "Use this when soft soil around a pile still settles, for example below new fill. The soil then "
            "hangs on the pile and adds load. The result shows the depth where the pull turns into support "
            "and the largest force in the pile."
        ),
        "formulas_latex": [
            r"\text{fhwa: } G + F_n(z) = R_s - F_n(z) + R_1 \text{ at } z = z_n",
            r"F_n = p \sum q_{si} l_i \text{ above } z_n \text{ (Hong Kong: above } l_c \text{, times } \eta_n \text{)}",
            r"q_{si} = \beta \sigma_v \text{ where no value is given}, \quad R_1 = m_t R_t",
            r"N_m = G + F_n \text{; Hong Kong: } G + Q + W + F_n",
            r"N_u = 1.25 G + \gamma_p F_n, \quad \eta = \frac{N_u}{P_s}",
            r"\text{hk\_conventional: } G + Q + F_n \le P_c \text{; } G + Q + W + F_n \le P_{cw}",
            r"\text{hk\_alternative: } G + Q \le P_c \text{; } G + Q + W \le P_{cw} \text{; } G + Q + F_n \le P_s \text{; with } W \le P_{sw}",
            r"P_t = 2 P_c + F_n",
        ],
    },
    "mechanical/C-6503": {
        "group": "foundation-piles",
        "slug": "c-6503-pile-uplift-resistance",
        "featured_case": "C-6503-V1",
        "guidance": (
            "Use this when a pile is pulled up, by wind on a mast or by ground water. The pile can slip out "
            "of the soil alone, or a whole group can lift the soil between the piles. The smaller answer "
            "counts."
        ),
        "formulas_latex": [
            r"N_a = \min(N_1, N_2), \quad N_1 = \frac{T_{uk}}{2} + G_p, \quad N_2 = \frac{T_{gk}}{2} + G_{gp}",
            r"T_{uk} = \sum \lambda_i q_{si} u_i l_i",
            r"u_i = \pi D \text{ within } k_b d \text{ above the toe of a belled pile, otherwise } \pi d",
            r"T_{gk} = \frac{2 (A + B) \sum \lambda_i q_{si} l_i}{n}",
            r"G_p = \gamma_p \frac{\pi d^2}{4} l \text{, with a bell } + \gamma_s \frac{\pi (D^2 - d^2)}{4} k_b d",
            r"G_{gp} = \frac{\gamma_s A B l}{n}",
            r"\eta = \frac{N_k}{N_a}",
        ],
    },
    "mechanical/C-6504": {
        "group": "foundation-piles",
        "slug": "c-6504-frost-swelling-pile",
        "featured_case": "C-6504-V1",
        "guidance": (
            "Use this for a short pile under a light building. Frozen or wet swelling soil can pull such a "
            "pile out of the ground. The result shows if load, weight and friction are enough to hold it."
        ),
        "formulas_latex": [
            r"F_u = \eta_f\,q_{fs}\,\pi\,d\,z_0,\quad q_{fs} = k_s\,q_f \text{ (frost)}",
            r"F_u = \pi\,d\,\Sigma\,q_{ei}\,l_{ei} \text{ (swelling)}",
            r"\eta_f = 1.0\ (z_0 \le 2\,\text{m}),\ 0.9\ (z_0 \le 3\,\text{m}),\ 0.8 \text{ (above)}",
            r"R_u = \frac{T_{uk}}{2} + N_G + G_p,\quad R_g = \frac{T_{gk}}{2} + N_G + G_{gp}",
            r"T_{min} = 2\,(F_u - N_G - G_p) \ge 0",
        ],
    },
    "mechanical/C-6505": {
        "group": "foundation-piles",
        "slug": "c-6505-pile-in-loess",
        "featured_case": "C-6505-V1",
        "guidance": (
            "Use this for a pile through loess that sinks when it gets wet. The sinking soil then hangs on "
            "the pile and adds load. The result gives the load that the pile can carry."
        ),
        "formulas_latex": [
            r"Q_p = \frac{q_{pa}\,\pi\,d^2}{4},\quad Q_s = \pi\,d\,q_{sa}\,(l - z)",
            r"Q_n = \pi\,d\,q_{nu}\,z,\quad R_a = Q_p + Q_s - Q_n \text{ (self-weight)}",
            r"Q_l = \pi\,d\,q_{ss}\,z,\quad R_a = Q_p + Q_s + Q_l \text{ (other)}",
            r"Q_g = 2\,\eta_n\,Q_n,\quad \eta_n = \frac{s_{ax}\,s_{ay}}{\pi\,d\left(\frac{2\,q_{nu}}{\gamma_s} + \frac{d}{4}\right)} \le 1",
            r"I_L = \frac{0.85\,e/d_s - w_P}{w_L - w_P}",
        ],
    },
    "mechanical/C-6506": {
        "group": "foundation-piles",
        "slug": "c-6506-pile-in-permafrost",
        "featured_case": "C-6506-V1",
        "guidance": (
            "Use this for a pile in ground that is frozen all year. The ice holds the pile. In summer the top "
            "layer thaws and can drag the pile down, and the result counts that too."
        ),
        "formulas_latex": [
            r"R_a = q_{fpa}\,A_p + U_p\left(\sum f_{cia}\,l_i + \sum q_{sja}\,l_j\right)",
        ],
    },
    "mechanical/C-6507": {
        "group": "foundation-piles",
        "slug": "c-6507-anti-flotation-pile",
        "featured_case": "C-6507-V1",
        "guidance": (
            "Use this when a basement would float up in high ground water and piles must hold it down. It "
            "gives what one pile can hold, how much floor it can hold down, and the steel in the pile."
        ),
        "formulas_latex": [
            r"Q_{tk} = \frac{Q_{uk}}{2}, \quad Q_{uk} = \pi d \sum \lambda_i \psi_i q_{si} l_i",
            r"N_k = p_f s_x s_y, \quad A_m = \frac{Q_{tk}}{p_f}",
            r"G_g = \gamma_s s_x s_y l",
            r"\eta = \max(\eta_1, \eta_2), \quad \eta_1 = \frac{N_k}{Q_{tk}}, \quad \eta_2 = \frac{N_k}{G_g}",
            r"\text{bored: } s_{min} = 3 d \text{; displacement: } s_{min} = 4 d",
            r"A_s = \frac{N}{f_y}",
            r"H = \frac{N}{f_n \pi d_1} \ge 3 \text{ m}",
        ],
    },
    "mechanical/C-6508": {
        "group": "foundation-piles",
        "slug": "c-6508-pile-after-scour",
        "featured_case": "C-6508-V1",
        "guidance": (
            "Use this for a pile in a river. A flood washes soil away around the pile. The result gives the "
            "load the pile can still carry and the length that stands free in the water."
        ),
        "formulas_latex": [
            r"z_s = z_g + z_l",
            r"\sigma_v'(z) = \sum \gamma_i'\,l_i - \sum \gamma_g'\,z_g",
            r"R_s = U\int_{z_s}^{L} (\beta_i\,\sigma_v' + f_i)\,dz",
            r"R_t = A_t\,(N_t\,\sigma_v' + q_t)",
            r"R_n = R_s + R_t",
            r"R_d = \frac{Q}{\varphi} + R_0 - R_n",
            r"l_u = z_s + h_0",
        ],
    },
    "mechanical/C-6601": {
        "group": "foundation-lateral-piles",
        "slug": "c-6601-pile-lateral-resistance",
        "featured_case": "C-6601-V1",
        "guidance": (
            "Use this when wind, earth pressure or an earthquake pushes a pile sideways. A pile with little "
            "steel cracks first. A pile with more steel moves too far first. The answer is the smaller force "
            "that you may put on the head."
        ),
        "formulas_latex": [
            r"\text{strength: } R_{ha} = \frac{0.75 \alpha \gamma_m f_t W_0}{\nu_M} (1.25 + 22 \rho_g) k_N",
            r"k_N = 1 + \frac{0.5 N}{\gamma_m f_t A_n} \text{, or } 1 + \frac{N}{\gamma_m f_t A_n} \text{ for tension}",
            r"N = N_k - T_k",
            r"\text{movement: } R_{ha} = 0.75 \frac{\alpha^3 EI}{\nu_x} \chi_{0a}",
            r"\text{round: } W_0 = \frac{\pi d}{32} \left( d^2 + 2 \left( \frac{E_s}{E_c} - 1 \right) \rho_g d_0^2 \right), \quad \gamma_m = 2",
            r"\text{square: } W_0 = \frac{d}{6} \left( d^2 + 2 \left( \frac{E_s}{E_c} - 1 \right) \rho_g d_0^2 \right), \quad \gamma_m = 1.75",
            r"A_n = A \left( 1 + \left( \frac{E_s}{E_c} - 1 \right) \rho_g \right), \quad d_0 = d - 2 c",
            r"EI = \frac{0.85 E_c W_0 d_0}{2}",
            r"\alpha = \left( \frac{m b_0}{EI} \right)^{0.2}",
            r"\text{round: } b_0 = 0.9 (1.5 d + 0.5) \text{ up to 1 m, above } 0.9 (d + 1)",
            r"\text{square: } b_0 = 1.5 d + 0.5 \text{ up to 1 m, above } d + 1",
            r"\text{permanent load: } 0.8 R_{ha} \text{; earthquake: } 1.25 R_{ha} \text{ (strength only)}",
            r"\eta = \frac{H_k}{R_{ha}}",
        ],
    },
    "mechanical/C-6602": {
        "group": "foundation-lateral-piles",
        "slug": "c-6602-pile-deformation-factor",
        "featured_case": "C-6602-V1",
        "guidance": (
            "Use this before you check a pile that is pushed sideways. The factor alpha compares the soil "
            "with the pile. It tells you how deep the pile bends, and whether the pile counts as long."
        ),
        "formulas_latex": [
            r"\alpha = \left( \frac{m b_0}{EI} \right)^{0.2}, \quad T = \frac{1}{\alpha}",
            r"m_0 = \frac{\sum m_i (z_i^2 - z_{i-1}^2)}{h_m^2} \text{, } z_i \text{ is the depth of the bottom of layer } i",
            r"h_m = 2 (d + 1) \text{, } d \text{ in m}",
            r"\text{short load: } m = m_0 \text{; permanent load: } m = 0.4 m_0",
            r"\text{round: } b_0 = 0.9 (1.5 d + 0.5) \text{ up to 1 m, above } 0.9 (d + 1)",
            r"\text{square: } b_0 = 1.5 d + 0.5 \text{ up to 1 m, above } d + 1",
        ],
    },
    "mechanical/C-6603": {
        "group": "foundation-lateral-piles",
        "slug": "c-6603-lateral-pile-group",
        "featured_case": "C-6603-V1",
        "guidance": (
            "Use this when wind or an earthquake pushes a group of piles sideways. Piles close together share "
            "the same soil and get weaker, but the cap holds their heads and pushes on the soil in front. The "
            "result joins these effects in one factor."
        ),
        "formulas_latex": [
            r"R_h = \eta_h R_{ha}, \quad R_g = n_1 n_2 R_h",
            r"\eta_h = \eta_i \eta_r + \eta_l + \eta_b",
            r"\eta_i = \frac{(s_a / d)^{0.015 n_2 + 0.45}}{0.15 n_1 + 0.10 n_2 + 1.9} \le 1",
            r"\eta_l = \frac{m \chi_{0a} (B_c + 1) h_c^2}{2 n_1 n_2 R_{ha}}",
            r"\eta_b = \frac{\mu P_c}{n_1 n_2 R_{ha}} \text{; earthquake and } \frac{s_a}{d} \le 6: \eta_b = 0",
            r"\eta = \frac{H_k}{R_g}",
        ],
    },
    "mechanical/C-6606": {
        "group": "foundation-lateral-piles",
        "slug": "c-6606-broms-short-pile",
        "featured_case": "C-6606-V1",
        "guidance": (
            "Use this for a short stiff pile, such as the shaft below a sign or a noise wall. When it fails "
            "it turns in the ground like a stick. The answer gives the load that the soil can hold, or the "
            "length that you need."
        ),
        "formulas_latex": [
            r"P_a = \frac{P_u}{F_S}, \quad P_u = \min(P_1, P_2)",
            r"\text{clay: } P_1 = 9 k s_u B_b f, \quad g^2 = 2 f^2 + 4 f (e + 1.5 B_b)",
            r"\text{clay: } g = L - 1.5 B_b - f, \quad z_0 = 1.5 B_b + f",
            r"\text{clay: } M_1 = P_1 \left( e + 1.5 B_b + \frac{f}{2} \right) = 2.25 k s_u B_b g^2",
            r"\text{sand: } P_1 = \frac{\gamma B_b K_p L^3}{2 (e + L)}",
            r"\text{sand: } K_p = \tan^2 \left( 45^\circ + \frac{\phi_1}{2} \right), \quad \tan \phi_1 = k \tan \phi",
            r"\text{sand: } z_0 = f = \sqrt{\frac{P_1}{1.5 \gamma B_b K_p}}, \quad M_1 = P_1 \left( e + \frac{2 f}{3} \right)",
            r"P_2 \text{: load that gives the moment } M_y \text{ in the same formulas}",
            r"L_{min} \text{ and } M_{max} \text{: same formulas with the load } F_S P",
            r"\eta = \frac{P}{P_a}",
        ],
    },
    "mechanical/C-6607": {
        "group": "foundation-lateral-piles",
        "slug": "c-6607-pile-depth-fixity",
        "featured_case": "C-6607-V1",
        "guidance": (
            "Use this when a pile stands free above the ground, for example in water below a pier. It "
            "replaces the pile and the soil by a cantilever that is held fast some way below the ground. You "
            "can put this simple bar in a frame model."
        ),
        "formulas_latex": [
            r"L_e = e + z_f",
            r"\text{fhwa, sand: } z_f = 1.8 T, \quad T = \left( \frac{EI}{k_s n_h} \right)^{0.2}",
            r"\text{fhwa, clay: } z_f = 1.4 T, \quad T = \left( \frac{EI}{k_s E_s} \right)^{0.25}, \quad E_s = 67 s_u",
            r"\frac{s}{b} \le 3: k_s = 0.25 \text{; } \frac{s}{b} \ge 8: k_s = 1 \text{; linear between}",
            r"\text{is2911, sand: } T = \left( \frac{EI}{n_h} \right)^{0.2}, \quad \frac{z_f}{T} \text{ from Fig. 4}",
            r"\text{is2911, clay: } T = \left( \frac{EI}{K B} \right)^{0.25}, \quad K = \frac{k_1}{1.5} \cdot \frac{0.3 \text{ m}}{B}, \quad \frac{z_f}{T} \text{ from Fig. 4}",
            r"\text{free head: } y = \frac{H L_e^3}{3 EI}, \quad M_F = H L_e",
            r"\text{fixed head: } y = \frac{H L_e^3}{12 EI}, \quad M_F = \frac{H L_e}{2}",
            r"M = m M_F \text{, } m \text{ from Fig. 5}",
        ],
    },
    "mechanical/C-6608": {
        "group": "foundation-lateral-piles",
        "slug": "c-6608-p-y-curve",
        "featured_case": "C-6608-V1",
        "guidance": (
            "Use this to get one point of the curve that links the push of the soil to the movement of a "
            "pile. Such curves feed the springs in a program for piles under side loads. Soft clay, stiff "
            "clay, sand, weak rock and liquefied sand each have their own rules."
        ),
        "formulas_latex": [
            r"\text{soft clay: } p_u = \min \left( 3 + \frac{\gamma z}{s_u} + \frac{J z}{D}, 9 \right) s_u D",
            r"\text{soft clay: } p = 0.5 p_u \left( \frac{y}{y_r} \right)^{1/3} \le p_u, \quad y_r = 2.5 \varepsilon_{50} D",
            r"\text{stiff clay: } p = p_u \left( \frac{y}{y_r (16 + 9.6 \log_{10} N)} \right)^{1/4}",
            r"\text{stiff clay, water: } p_c = \min \left( (2 D + 2.83 z) s_a + \gamma D z, 11 s_u D \right)",
            r"\text{stiff clay, water: } p = \min \left( k z y, 0.5 p_c \sqrt{\frac{y}{y_r}} \right) \text{, then equations A-12 to A-18}",
            r"\text{sand: } p = \min(k z y, C y^{1/n}) \text{ up to } \frac{D}{60} \text{, straight on to } p_u = A p_s \text{ at } \frac{3 D}{80}",
            r"\text{rock: } p_u = \left( 1 - \frac{RQD}{150 \, \%} \right) q_u D \left( 1 + 1.4 \frac{z}{D} \right), \quad z \le 3 D",
            r"\text{rock: } p = K y \text{, then } 0.5 p_u \left( \frac{y}{y_r} \right)^{1/4} \text{; } K = \left( 100 + \frac{400 z}{3 D} \right) E_m",
            r"\text{liquefied: } p = 3 \cdot 10^{-7} (z + 1)^{6.05} (B y)^C (3.81 \ln D + 5.6)",
            r"\text{all results are multiplied by } P_m",
        ],
    },
    "mechanical/C-6610": {
        "group": "foundation-lateral-piles",
        "slug": "c-6610-p-multipliers",
        "featured_case": "C-6610-V1",
        "guidance": (
            "Use this when a group of piles takes a push from the side. The back rows push on soil that the "
            "front rows have already moved, so they hold less. Multiply the soil curves of a single pile by "
            "these factors."
        ),
        "formulas_latex": [
            r"P_1 = 0.8 \text{ at } 3 B, \; 1.0 \text{ at } 5 B",
            r"P_2 = 0.4 \text{ at } 3 B, \; 0.85 \text{ at } 5 B",
            r"P_3 = 0.3 \text{ at } 3 B, \; 0.7 \text{ at } 5 B",
            r"P_{mean} = \frac{P_1 + P_2 + (n_r - 2) P_3}{n_r}",
            r"p_1 = P_1 p",
            r"p_G = n_p n_r P_{mean} p",
        ],
    },
    "mechanical/C-6611": {
        "group": "foundation-lateral-piles",
        "slug": "c-6611-cap-passive-resistance",
        "featured_case": "C-6611-V1",
        "guidance": (
            "Use this to count the soil in front of a pile cap when a load pushes sideways. The cap can take "
            "a good share away from the piles. Leave out the soil that water can wash away or that someone "
            "may dig out later."
        ),
        "formulas_latex": [
            r"p(z) = K_1 \gamma (z - z_0) + 2 c \sqrt{K_1}",
            r"P_p = B \int p(z) \, dz \text{ over the face below } z_0",
            r"K_1 = K_p \text{, or } \tan^2 \left( 45^{\circ} + \frac{\varphi}{2} \right)",
            r"\text{straight: } P = K y \le P_p, \quad K = \frac{P_p}{y_{max}}, \quad y_{max} = F_w H_b",
            r"\text{hyperbolic: } P = \frac{A y}{1 + C y}, \quad K = \frac{P_p}{2 y_{50}}",
            r"A = 2 K - \frac{P_p}{y_{max}}, \quad C = 2 \left( \frac{K}{P_p} - \frac{1}{y_{max}} \right)",
            r"y_{max} = 0.05 H_b \text{, in silt and clay } 0.10 H_b",
            r"P_a = \frac{P}{F_S}, \quad \eta = \frac{H}{P_a}",
        ],
    },
    "mechanical/C-6612": {
        "group": "foundation-lateral-piles",
        "slug": "c-6612-pile-head-stiffness",
        "featured_case": "C-6612-V1",
        "guidance": (
            "Use this when a frame or bridge model needs springs in place of its piles. It gives the force "
            "and the moment at the head for a unit of movement or turning. It can also give the spring along "
            "the pile."
        ),
        "formulas_latex": [
            r"\text{gec3: } T = \left( \frac{EI}{f} \right)^{0.2}",
            r"\text{gec3: } K_{HH} = 1.0765 \frac{EI}{T^3}, \quad K_{MM} = 1.499 \frac{EI}{T}, \quad K_{HM} = 0.999 \frac{EI}{T^2}",
            r"\text{en1998, linear: } K_{HH} = 0.60 d E_s r^{0.35}, \quad K_{MM} = 0.14 d^3 E_s r^{0.80}",
            r"\text{en1998, linear: } K_{HM} = 0.17 d^2 E_s r^{0.60}, \quad r = \frac{E_p}{E_s}",
            r"\text{square root: } 0.79 r^{0.28}, \quad 0.15 r^{0.77}, \quad 0.24 r^{0.53}",
            r"\text{constant: } 1.08 r^{0.21}, \quad 0.16 r^{0.75}, \quad 0.22 r^{0.50}",
            r"K_{free} = K_{HH} - \frac{K_{HM}^2}{K_{MM}}",
            r"K_V = \frac{Q}{\delta}, \quad \delta = \delta_r + \frac{\delta_c}{2}, \quad \delta_c = \frac{Q L}{E A}",
        ],
    },
    "mechanical/C-6614": {
        "group": "foundation-lateral-piles",
        "slug": "c-6614-lateral-spreading-on-piles",
        "featured_case": "C-6614-V1",
        "guidance": (
            "Use this for piles near a river in an earthquake. The firm soil on top can slide on wet sand and "
            "push on the piles. The result gives the push, or how much the piles bend."
        ),
        "formulas_latex": [
            r"K_p = \tan^2\left(45^\circ + \frac{\varphi}{2}\right)",
            r"p(z) = K_p\,(q + \gamma\,z) + 2\,c\,\sqrt{K_p}",
            r"P_c = b\int_0^h p(z)\,dz,\quad b = W \text{, or } 2D \text{ and } 3D \text{ for each pile, } B_c + 2\,d_c \text{ for the cap}",
            r"P_l = W\int_0^T \frac{q + \gamma\,h + \gamma_s\,z}{3}\,dz",
            r"\beta = \frac{E_s\,T^2\,D^2}{EI}",
            r"L_m = D\,(0.5 - \log_{10}\beta)",
            r"M_{max} = 0.09\,\beta^{0.45}\,\frac{EI\,\Delta}{T\,D}",
            r"V_{max} = 0.17\,\beta^{0.68}\,\frac{EI\,\Delta}{T^2\,D}",
        ],
    },
    "mechanical/C-6701": {
        "group": "foundation-piles",
        "slug": "c-6701-pile-group-settlement",
        "featured_case": "C-6701-V1",
        "guidance": (
            "Use this for a building on a group of piles that stand close together. The load passes down to "
            "the pile tips and presses the soil below them together. The answer is how far the cap settles in "
            "the long run."
        ),
        "formulas_latex": [
            r"s = \psi \psi_i \psi_e s_1",
            r"s_1 = 4 p_0 \sum \frac{z_i a_i - z_{i-1} a_{i-1}}{E_{si}}",
            r"a_i \text{: mean stress factor below the corner of } \frac{L_c}{2} \text{ by } \frac{B_c}{2} \text{, over the depth } z_i",
            r"\psi_e = C_0 + \frac{n_b - 1}{C_1 (n_b - 1) + C_2}",
            r"n_b = \sqrt{\frac{n B_c}{L_c}} \text{ without short row}",
            r"E_m = \frac{\sum A_i}{\sum A_i / E_{si}} \text{, } A_i \text{: area of the stress in layer } i",
            r"\psi \text{ from } E_m \text{: 10 MPa } 1.2 \text{; 15 MPa } 0.9 \text{; 20 MPa } 0.65 \text{; 35 MPa } 0.5 \text{; 50 MPa } 0.4",
            r"\text{round: } \frac{s_a}{d} = \frac{\sqrt{A / n}}{d} \text{; square: } \frac{s_a}{d} = \frac{0.886 \sqrt{A / n}}{d}",
            r"\text{depth: } \sigma_z \le 0.2 \sigma_c",
        ],
    },
    "mechanical/C-6702": {
        "group": "foundation-piles",
        "slug": "c-6702-pile-group-settlement-gb50007",
        "featured_case": "C-6702-V1",
        "guidance": (
            "Use this to see how far a building on piles sinks over the years. The block method treats the "
            "piles and the soil between them as one deep footing. The Mindlin method follows every pile and "
            "also suits groups of any shape."
        ),
        "formulas_latex": [
            r"s = \psi s_0, \quad s_0 = \sum \int \frac{\sigma_z}{E_{si}} \, dz",
            r"\text{block: } a = a_0 + 2 l \tan \frac{\varphi}{4}, \quad b = b_0 + 2 l \tan \frac{\varphi}{4}",
            r"\text{block: } p_0 = \frac{Q_0}{a b}, \quad \sigma_z = 4 p_0 K_c \left( \frac{a}{2}, \frac{b}{2}, z \right)",
            r"\text{mindlin: } \sigma_z = \frac{Q}{l^2} \sum \left( \alpha I_p + (1 - \alpha) I_{s2} \right)",
            r"\text{block: } \psi = 0.5, 0.4, 0.35, 0.25 \text{ for } E_{sm} = 15, 25, 35, 45 \text{ MPa}",
            r"\text{mindlin: } \psi = 1.0, 0.8, 0.6, 0.3 \text{ for } E_{sm} = 15, 25, 35, 40 \text{ MPa}",
        ],
    },
    "mechanical/C-6704": {
        "group": "foundation-settlement",
        "slug": "c-6704-settlement-reducing-piles",
        "featured_case": "C-6704-V1",
        "guidance": (
            "Use this when a few piles help a wide footing on soft soil. The soil and the piles share the "
            "load. The result gives how far the middle of the building settles."
        ),
        "formulas_latex": [
            r"p_0 = \eta_p\,\frac{F - n\,R_a}{A_c},\quad \eta_p = 1.0 \text{ (sand)},\ 1.15 \text{ (silt)},\ 1.30 \text{ (clay)}",
            r"B_c = \sqrt{\frac{A_c\,B}{L}},\quad L_c = \frac{A_c}{B_c}",
            r"s_s = \sum \frac{A_i}{E_{si}}",
            r"r_a = \frac{\sqrt{B\,L/n}}{b_p},\ d = b_p \text{ (round)};\quad r_a = \frac{0.886\,\sqrt{B\,L/n}}{b_p},\ d = 1.27\,b_p \text{ (square)}",
            r"s_{sp} = 280\,\frac{q_{su}}{E_s} \cdot \frac{d}{r_a^2}",
            r"s = \psi\,(s_s + s_{sp})",
        ],
    },
    "mechanical/C-6705": {
        "group": "foundation-piles",
        "slug": "c-6705-pile-elastic-shortening",
        "featured_case": "C-6705-V1",
        "guidance": (
            "Use this to find how much a pile gets shorter under its load. In a long pile this can be a large "
            "part of the settlement of the head. A pile that hands its load to the soil on the way down "
            "shortens less."
        ),
        "formulas_latex": [
            r"s_e = \xi_e s_0, \quad s_0 = \frac{Q l}{E_c A_{ps}}",
            r"\text{end-bearing pile, and gec12: } \xi_e = 1",
            r"\text{friction pile: } \frac{l}{d} \le 30: \xi_e = \frac{2}{3} \text{; } \frac{l}{d} \ge 50: \xi_e = \frac{1}{2} \text{; linear between}",
            r"\sigma = \frac{Q}{A_{ps}}, \quad k = \frac{Q}{s_e}",
        ],
    },
    "mechanical/C-6706": {
        "group": "foundation-piles",
        "slug": "c-6706-group-settlement-sand",
        "featured_case": "C-6706-V1",
        "guidance": (
            "Use this for a first estimate of how far a group of piles settles in sand. All it needs is the "
            "load, the size of the group and a blow count or a cone test. The result is rough."
        ),
        "formulas_latex": [
            r"s = s_1 + s_e, \quad p_f = \frac{Q}{B Z}",
            r"I_f = 1 - \frac{D}{12 B} \text{, at least } 0.5",
            r"\text{ufc: } s_1 = 25.4 \text{ mm} \cdot \frac{p_f}{47.9 \text{ kPa}} \sqrt{\frac{B}{0.3048 \text{ m}}} \frac{I_f}{N}",
            r"\text{silty sand: } 2 s_1 \text{; fhwa: } 4 s_1",
            r"\text{cone: } s_1 = \frac{p_f B I_f}{2 q_{ca}}",
            r"\eta = \frac{s}{s_a}",
        ],
    },
    "mechanical/C-6707": {
        "group": "foundation-settlement",
        "slug": "c-6707-pile-group-clay",
        "featured_case": "C-6707-V1",
        "guidance": (
            "Use this for a group of piles in clay. The group settles much more than one pile, because it "
            "loads the clay to a great depth. The calculation replaces the group by a raft deep in the "
            "ground."
        ),
        "formulas_latex": [
            r"z_r = \frac{2}{3} D_p \text{ for friction, } D_p \text{ for end bearing}",
            r"\Delta p = \frac{P}{(B + z)(L + z)} \text{, } z \text{: middle of the layer below the raft}",
            r"S_{oed} = \sum m_{vi} \, \Delta p \, H_i",
            r"S_{oed} = \sum \frac{C_{ci} H_i}{1 + e_{0i}} \log_{10} \frac{p_{0i} + \Delta p}{p_{0i}}",
            r"S_c = \lambda S_{oed}",
            r"S_i = \frac{p B (1 - 0.5^2) I}{E}",
            r"I = \frac{2}{\pi} \left( m \ln \frac{1 + \sqrt{1 + m^2}}{m} + \ln \left( m + \sqrt{1 + m^2} \right) \right), \quad m = \frac{L}{B}",
            r"S_s = \frac{P_1 + P_b}{2} \cdot \frac{D_p}{A E}",
        ],
    },
    "mechanical/C-6708": {
        "group": "foundation-settlement",
        "slug": "c-6708-belled-pile-settlement",
        "featured_case": "C-6708-V1",
        "guidance": (
            "Use this for a pile with a wide foot. The shaft gets a little shorter and the soil below the "
            "foot gives way. The result gives how far the pile goes down."
        ),
        "formulas_latex": [
            r"p_b = \frac{N_k + G_{fk} - \pi\,d\,q_{sk}\,L}{A_p} - \gamma_0\,l_m,\quad A_p = \frac{\pi\,D^2}{4}",
            r"s_1 = \frac{Q\,L}{E_c\,A_{ps}},\quad A_{ps} = \frac{\pi\,d^2}{4}",
            r"s_2 = \frac{D\,I_\rho\,p_b}{2\,E_0}",
            r"E_0 = \beta_0\,E_s \text{ without a plate test}",
            r"s = s_1 + s_2",
        ],
    },
    "mechanical/C-6709": {
        "group": "foundation-piles",
        "slug": "c-6709-pile-settlement-limits",
        "featured_case": "C-6709-V1",
        "guidance": (
            "Use this after you have the settlements of two points. It tells you whether the structure can "
            "bear the difference. Tall and stiff structures allow less tilt than low and flexible ones."
        ),
        "formulas_latex": [
            r"\Delta s = |s_1 - s_2|, \quad i = \frac{\Delta s}{l_0}, \quad \Delta s_{lim} = i_{lim} l_0",
            r"\eta = \max \left( \frac{i}{i_{lim}}, \frac{s_{max}}{s_{lim}} \right)",
            r"\text{walls, frames: } i_{lim} = 0.002 \text{; infilled edge columns } 0.0007 \text{; free } 0.005",
            r"\text{crane rails: } i_{lim} = 0.004 \text{ along, } 0.003 \text{ across; bents: } s_{lim} = 120 \text{ mm}",
            r"\text{building up to 24, 60, 100 m and above: } i_{lim} = 0.004, 0.003, 0.0025, 0.002",
            r"\text{tower up to 20, 50, 100 m: } i_{lim} = 0.008, 0.006, 0.005",
            r"\text{tower up to 150, 200, 250 m: } i_{lim} = 0.004, 0.003, 0.002",
            r"\text{tower up to 100, 200, 250 m: } s_{lim} = 350, 250, 150 \text{ mm}",
            r"\text{simple tall shear wall building: } s_{lim} = 200 \text{ mm}",
        ],
    },
    "mechanical/C-6801": {
        "group": "foundation-pile-bodies",
        "slug": "c-6801-pile-body-compression",
        "featured_case": "C-6801-V1",
        "guidance": (
            "Use this to check that the pile itself does not break under its load. The way a pile is made "
            "matters: concrete that is poured under slurry counts for less. A pile that stands free above the "
            "ground can also buckle."
        ),
        "formulas_latex": [
            r"N_R = \varphi (\psi_c f_c A_{ps} + 0.9 f_y A_s) \text{, } A_s \text{ only with close ties}",
            r"\psi_c \text{: precast } 0.85 \text{; dry\_bored } 0.90 \text{; wet\_bored } 0.7 \text{ to } 0.8 \text{; soft\_ground } 0.6",
            r"\psi_c \text{: pipe\_driven } 0.70 \text{; pipe\_top\_jacked } 0.80 \text{; pipe\_embedded } 0.85",
            r"\text{round: } A_{ps} = \frac{\pi (d^2 - d_1^2)}{4} \text{; square: } A_{ps} = d^2",
            r"h < \frac{4}{\alpha}: l_c = k_1 (l_0 + h) \text{; } h \ge \frac{4}{\alpha}: l_c = k_2 \left( l_0 + \frac{4}{\alpha} \right)",
            r"\text{pinned: } k_1 = 1.0, k_2 = 0.7 \text{; fixed: } k_1 = 0.7, k_2 = 0.5",
            r"\text{rock: pinned } k_1 = k_2 = 0.7 \text{; fixed } k_1 = k_2 = 0.5",
            r"\varphi \text{ from } \frac{l_c}{d} \text{ in Table 5.8.4-2}",
            r"\eta = \frac{N}{N_R}",
        ],
    },
    "mechanical/C-6803": {
        "group": "foundation-pile-bodies",
        "slug": "c-6803-round-section-bending",
        "featured_case": "C-6803-V1",
        "guidance": (
            "Use this for a bored pile that is bent, such as a pile in a retaining wall or below a bridge. It "
            "gives the moment that the pile can take with its bars, or the steel that your moment needs. A "
            "load along the pile may act at the same time."
        ),
        "formulas_latex": [
            r"N = \alpha_1 f_c A \left( \alpha - \frac{\sin 2 \pi \alpha}{2 \pi} \right) + (\alpha - \alpha_t) f_y A_s",
            r"M_u = \frac{2}{3} \alpha_1 f_c A r \frac{\sin^3 \pi \alpha}{\pi} + f_y A_s r_s \frac{\sin \pi \alpha + \sin \pi \alpha_t}{\pi}",
            r"\alpha_t = 1.25 - 2 \alpha \text{, between 0 and 1}",
            r"\text{compression: } M_R = \frac{M_u}{\eta_s} - N e_a, \quad e_a = \max \left( 20 \text{ mm}, \frac{D}{30} \right)",
            r"\text{bending alone: } N = 0, \quad M_R = M_u",
            r"\text{tension: } M_R = M_u \left( 1 - \frac{N_t}{f_y A_s} \right) \text{, } M_u \text{ at } N = 0",
            r"r = \frac{D}{2}, \quad r_s = \frac{D_s}{2}, \quad A = \frac{\pi D^2}{4}",
            r"A_{s1} \text{: least steel with } M_R = M",
            r"\alpha_1 = 1.0 \text{ up to C50, } 0.94 \text{ at C80, linear between}",
        ],
    },
    "mechanical/C-6804": {
        "group": "foundation-pile-bodies",
        "slug": "c-6804-round-section-shear",
        "featured_case": "C-6804-V1",
        "guidance": (
            "Use this for a round pile that is pushed sideways. The code treats the round section as a "
            "rectangle that is a little smaller. The answer is the shear that the pile can take, and how "
            "close the ties must stand."
        ),
        "formulas_latex": [
            r"b = 1.76 r, \quad h_0 = 1.6 r, \quad r = \frac{D}{2}",
            r"V_R = \min(V_c + V_s + V_N, V_{max})",
            r"V_c = \frac{1.75}{\lambda + 1} f_t b h_0 \text{, } \lambda \text{ from 1.5 to 3}",
            r"V_s = \frac{f_{yv} A_{sv}}{s_v} h_0, \quad A_{sv} = \frac{2 \pi d_v^2}{4}",
            r"V_N = 0.07 N, \quad N \le 0.3 f_c A \text{; tension: } V_N = -0.2 N_t",
            r"\text{tension: } V_R \ge V_s, \quad V_s \ge 0.36 f_t b h_0",
            r"V_{max} = 0.25 \beta_c f_c b h_0",
            r"s_{max} = \frac{f_{yv} A_{sv} h_0}{V - V_c - V_N}",
            r"\eta = \frac{V}{V_R}",
        ],
    },
    "mechanical/C-6805": {
        "group": "foundation-pile-bodies",
        "slug": "c-6805-uplift-pile-steel",
        "featured_case": "C-6805-V1",
        "guidance": (
            "Use this for a pile that holds a building down, for example below a basement in ground water. "
            "The bars must carry the whole pull. Often the crack width asks for more bars than the strength "
            "does."
        ),
        "formulas_latex": [
            r"N_R = f_y A_s + f_{py} A_{py}, \quad A_s = \frac{n \pi d_b^2}{4}",
            r"\text{third: } w_{max} = 2.7 \psi \frac{\sigma_s}{E_s} \left( 1.9 c_s + 0.08 \frac{d_b}{\nu \rho_{te}} \right) \le w_{lim}",
            r"\psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma_s} \text{, from 0.2 to 1.0}",
            r"\sigma_s = \frac{N_k}{A_s}, \quad \rho_{te} = \frac{A_s}{A} \ge 0.01",
            r"\nu = 1.0 \text{ for ribbed, } 0.7 \text{ for plain bars}",
            r"\text{second: } \frac{N_k}{A} - \sigma_{pc} \le f_{tk}, \quad \frac{N_q}{A} - \sigma_{pc} \le 0",
            r"\text{first: } \frac{N_k}{A} - \sigma_{pc} \le 0",
            r"\eta = \frac{N}{N_R}, \quad \eta_w = \frac{w_{max}}{w_{lim}}",
        ],
    },
    "mechanical/C-6806": {
        "group": "foundation-pile-bodies",
        "slug": "c-6806-pipe-pile-section",
        "featured_case": "C-6806-V1",
        "guidance": (
            "Use this when a pipe pile is bent, pushed sideways or pulled. The bars in a pipe pile are "
            "stretched before the concrete sets, so the concrete is pressed and cracks late. Near a cut end "
            "this pressure is partly lost."
        ),
        "formulas_latex": [
            r"M_R = \left( \alpha_1 f_c A \frac{r_1 + r_2}{2} + f_{pc} A_{py} r_p \right) S + (f_{py} - \sigma_{p0}) A_{py} r_p S_t",
            r"S = \frac{\sin \pi \alpha}{\pi}, \quad S_t = \frac{\sin \pi \alpha_t}{\pi}, \quad \alpha_t = 0.45 (1 - \alpha)",
            r"\alpha = \frac{(0.55 \sigma_{p0} + 0.45 f_{py}) A_{py}}{\alpha_1 f_c A + f_{pc} A_{py} + 0.45 (f_{py} - \sigma_{p0}) A_{py}}",
            r"M_u \text{: the same with } f_{ck} \text{ and } f_{ptk}",
            r"M_{cr} = \left( \sigma_{pc} + \frac{N}{A_0} + \gamma f_{tk} \right) W_0, \quad W_0 = \frac{2 I_0}{d}",
            r"I_0 = \frac{\pi}{64} (d^4 - d_1^4) + \left( \frac{E_s}{E_c} - 1 \right) \frac{A_{py} r_p^2}{2}",
            r"R_v = \min(V_c + V_s + V_1, V_{max}), \quad V_{max} = 0.12 \beta_c f_c (d^2 - d_1^2)",
            r"V_c = \frac{0.7 t I}{s_0} \sqrt{(\sigma + 2 f_t)^2 - \sigma^2}, \quad \sigma = \mu \sigma_{pc} + \frac{N}{A_0}",
            r"I = \frac{\pi}{64} (d^4 - d_1^4), \quad s_0 = \frac{d^3 - d_1^3}{12}",
            r"V_s = \frac{\pi}{2} f_{yv} A_{sv} \sin \theta \frac{d}{s_v}, \quad V_1 = 0.3 f_{t1} d_1^2",
            r"\mu = \frac{m}{l_{tr}} \le 1, \quad l_{tr} = 0.14 \frac{\sigma_{pe}}{f_{tk}} d_e, \quad \sigma_{pe} = \sigma_{p0} - \frac{E_s}{E_c} \sigma_{pc}",
            r"N_R = 0.85 f_{py} A_{py}, \quad N_0 = \sigma_{pc} A_0, \quad \sigma_{p0} = \frac{\sigma_{pc} A_0}{A_{py}}",
            r"A_0 = A + \left( \frac{E_s}{E_c} - 1 \right) A_{py}",
        ],
    },
    "mechanical/C-6807": {
        "group": "foundation-pile-bodies",
        "slug": "c-6807-pipe-pile-head",
        "featured_case": "C-6807-V1",
        "guidance": (
            "Use this to tie a pipe pile to its pile cap. The top of the hollow pile is filled with concrete, "
            "and bars stand in this core. For uplift the core must be long enough not to slip out."
        ),
        "formulas_latex": [
            r"N_1 = 0.8 \pi d_1 L_a f_n",
            r"N_2 = A_{sd} f_y, \quad A_{sd} = \frac{n \pi d_b^2}{4}",
            r"N_3 = \frac{\pi}{4} (d_5^2 - d_6^2) f_w",
            r"N_4 = n_1 \pi (d_3 + d_4) \left( t_s - \frac{h_1 + h_2}{2} \right) \frac{f_v}{2}",
            r"N_R = \min(N_1, N_2, N_3, N_4) \text{ of the parts that are given}",
            r"\text{compression: } L_{min} = \max(3 d, 1.5 \text{ m})",
            r"\text{uplift: } L_{min} = \max \left( 3 \text{ m}, \frac{N_t}{0.8 \pi d_1 f_n} \right), \quad A_{min} = \frac{N_t}{f_y}",
            r"\text{lateral: } L_{min} = \max(6 d, 3 \text{ m})",
            r"\text{compression and lateral: } A_{min} = 0.006 \frac{\pi d^2}{4}, \quad l_a = 35 d_b",
            r"\eta = \frac{N_t}{N_R}",
        ],
    },
    "mechanical/C-6808": {
        "group": "foundation-pile-bodies",
        "slug": "c-6808-steel-pile-wall",
        "featured_case": "C-6808-V1",
        "guidance": (
            "Use this for driven steel pipes and H piles. A thin pipe can dent under the hammer, and rust "
            "eats steel year after year. Rust is fastest where the water level goes up and down."
        ),
        "formulas_latex": [
            r"c = v_c (T_y - T_p)",
            r"\text{pipe: } t_e = t - c \text{, or } t - 2 c \text{ when the inside is open}",
            r"\text{H section: } t_e = \min(t_w, t_f) - 2 c",
            r"600 < d < 900 \text{ mm: } \rho_{min} = \frac{f_y}{0.388 E}",
            r"d \ge 900 \text{ mm: } \rho_{min} = \max \left( \frac{f_y}{0.388 E}, \sqrt{\frac{f_y}{14.5 E}} \right)",
            r"d \le 600 \text{ mm: } \rho_{min} = \frac{1}{80}",
            r"t_{min} = \rho_{min} d, \quad \eta_t = \frac{t_{min}}{t}",
            r"N_e = A_e f_y, \quad \eta = \frac{N}{N_e}, \quad g_A = 1 - \frac{A_e}{A_0}",
        ],
    },
    "mechanical/C-6809": {
        "group": "foundation-pile-bodies",
        "slug": "c-6809-pile-lifting",
        "featured_case": "C-6809-V1",
        "guidance": (
            "Use this before a crane lifts a precast pile. A long pile can crack under its own weight when "
            "the ropes sit in the wrong place. The best place makes the moment at the rope as large as the "
            "moment in the span."
        ),
        "formulas_latex": [
            r"q = k_d g, \quad g = \gamma_c A",
            r"\text{one point: } a_0 = (1 - \sqrt{0.5}) L = 0.293 L, \quad F_0 = \frac{q L (L / 2 - a_1)}{L - a_1}, \quad M_2 = \frac{F_0^2}{2 q}",
            r"\text{two points: } a_0 = 0.207 L, \quad M_2 = \frac{q (L - 2 a_1)^2}{8} - M_1, \quad F_1 = \frac{q L}{2}",
            r"\text{three points: } a_0 = 0.145 L, \quad l = \frac{L - 2 a_1}{2}, \quad M_3 = \frac{q l^2}{8} - \frac{M_1}{2}",
            r"\text{three points: } V = \frac{q l}{2} + \frac{M_1 - M_3}{l}, \quad M_2 = \frac{V^2}{2 q} - M_1, \quad F_1 = q a_1 + V",
            r"\text{three points: } F_2 = q L - 2 F_1",
            r"M_1 = \frac{q a_1^2}{2}",
            r"M_{max} = \max(M_1, M_2, M_3)",
            r"\sigma = \frac{M_{max}}{W}",
        ],
    },
    "mechanical/C-6810": {
        "group": "foundation-pile-bodies",
        "slug": "c-6810-pile-driving-stress",
        "featured_case": "C-6810-V1",
        "guidance": (
            "Use this before you drive a concrete pile with a hammer. Each blow sends a wave through the "
            "pile. The result gives the largest push and pull in the concrete, so that you can choose the "
            "drop and the cushion."
        ),
        "formulas_latex": [
            r"k_1 = 1 + \frac{A_c}{A_H}\,\sqrt{\frac{E_c\,\gamma_c}{E_H\,\gamma_H}}",
            r"k_2 = 1 + \frac{A}{A_c}\,\sqrt{\frac{E\,\gamma_p}{E_c\,\gamma_c}}",
            r"\sigma_p = \frac{\alpha\,\sqrt{2\,e\,E\,\gamma_p\,H}}{k_1\,k_2}",
            r"\alpha = 1.0,\ e = 0.6 \text{ (drop hammer)};\quad \alpha = 1.4,\ e = 0.8 \text{ (diesel hammer)}",
            r"\sigma_{tl} = 0.33\,\sigma_p,\quad \sigma_t = 0.5\,\sigma_p,\quad \sigma_h = 0.25\,\sigma_p \text{ (pipe)}",
            r"\sigma_{tl} = 0.25\,\sigma_p,\quad \sigma_t = 0.33\,\sigma_p,\quad \sigma_h = 0.25\,\sigma_p \text{ (solid)}",
            r"\eta_c = \frac{\sigma_p}{f_c},\quad \eta_t = \frac{\max(\sigma_t - \sigma_{pc},\ \sigma_h)}{f_t}",
            r"F_p = \sigma_p\,A",
        ],
    },
    "mechanical/C-6811": {
        "group": "foundation-pile-bodies",
        "slug": "c-6811-diesel-hammer-choice",
        "featured_case": "C-6811-V1",
        "guidance": (
            "Use this to choose a diesel hammer before you drive piles. The size of the pile and the load it "
            "must carry both count. The result gives the hammer and how far the pile should still move at the "
            "end."
        ),
        "formulas_latex": [
            r"M_Q:\ \text{smallest hammer whose range of capacity reaches } Q_{uk}",
            r"M_d:\ \text{smallest hammer whose range of pile size reaches } d",
            r"M_r = \max(M_Q,\ M_d)",
            r"e_b = \frac{e_1}{10}",
        ],
    },
    "mechanical/C-6812": {
        "group": "foundation-pile-bodies",
        "slug": "c-6812-bored-pile-minimum-steel",
        "featured_case": "C-6812-V1",
        "guidance": (
            "Use this when you draw the cage of a bored pile. The code sets the least steel, the number of "
            "bars and how deep the cage must reach. Give your own bars and the calculation checks them."
        ),
        "formulas_latex": [
            r"\rho_{min} = 0.65 \% \text{ at 300 mm, } 0.2 \% \text{ at 2000 mm, linear between}",
            r"A_{min} = \max \left( \rho_{min} \frac{\pi d^2}{4}, n_{min} \frac{\pi d_{min}^2}{4} \right)",
            r"n_{min} = 6 \text{, with a lateral load } 8",
            r"d_{min} = 12 \text{ mm, } 16 \text{ mm where the ground attacks concrete}",
            r"\text{friction: } L_s = \frac{2}{3} L \text{, with a lateral load at least } \frac{4}{\alpha}",
            r"\text{end-bearing, uplift, slope or strong earthquake: } L_s = L",
            r"\text{soft layer: } L_s \ge z_s + k d, \quad k = 3 \text{; liquefiable\_other: } k = 5",
            r"\text{pit: } L_s \ge 1.5 H_p",
            r"s_n = (d - 2 c - d_b) \sin \frac{\pi}{n} - d_b \ge 60 \text{ mm}",
            r"L_d = 5 d, \quad s_1 = 100 \text{ mm for dense ties, else } 300 \text{ mm}",
        ],
    },
    "mechanical/C-6813": {
        "group": "foundation-pile-bodies",
        "slug": "c-6813-pile-allowed-stress",
        "featured_case": "C-6813-V1",
        "guidance": (
            "Use this to check whether the pile itself can carry the load, without looking at the soil. Codes "
            "allow only a low stress, since a pile is cast or driven where nobody can see it. The result "
            "gives the allowed load and the least steel."
        ),
        "formulas_latex": [
            r"\text{IS 2911 bored: } \sigma_a = 0.25 f_{cu}, \quad A_s = 0.004 A",
            r"\text{IS 2911 precast: } A_s = 0.0125 A \text{ for } L/d < 30 \text{, else } 0.015 A",
            r"\text{IS 2911 prestressed: } \sigma_a = 0.25 f_{cu} - \sigma_{cp}, \quad \sigma_{min} = 0.07 \frac{L}{d}",
            r"\text{Hong Kong precast, driven: } \sigma_a = 0.2 f_{cu}",
            r"\text{Hong Kong under water: } f_{cd} = 0.8 f_{cu}",
            r"\text{Hong Kong steel: } \sigma_a = 0.3 f_y \text{ driven, } 0.5 f_y \text{ bored or jacked}",
            r"L_b = \frac{N}{\tau_a U_s}, \quad \tau_a = 400, 320 \text{, with studs } 600, 480 \text{ kPa}",
        ],
    },
    "mechanical/C-6814": {
        "group": "foundation-pile-bodies",
        "slug": "c-6814-bored-pile-quantities",
        "featured_case": "C-6814-V1",
        "guidance": (
            "Use this to order concrete and steel for bored piles. The hole takes more concrete than its "
            "drawing shows, and the cage needs laps, spirals and rings. The result gives the amounts for one "
            "pile and for all of them."
        ),
        "formulas_latex": [
            r"V = \frac{\pi D^2 L}{4} + V_b, \quad V_b = \frac{\pi h_c}{12} (D_b^2 + D_b D + D^2) + \frac{\pi D_b^2 h_f}{4} - \frac{\pi D^2 (h_c + h_f)}{4}",
            r"V_p = k_f \left( V + \frac{\pi D^2 h_e}{4} \right)",
            r"G_m = n_b (L_c + n_l l_l) \frac{\pi \varphi^2}{4} \cdot 7850 \text{ kg/m}^3",
            r"\text{turn of the spiral: } \sqrt{(\pi D_s)^2 + s^2}, \quad D_s = D - 2 c - \varphi_s",
            r"l_w = \frac{l_d}{s_d} \sqrt{(\pi D_s)^2 + s_d^2} + \frac{L_c - l_p - l_d}{s} \sqrt{(\pi D_s)^2 + s^2}",
            r"\text{rings: } \left\lfloor \frac{L_c - l_p}{s_r} \right\rfloor + 1 \text{, each } \pi D_r + 10 \varphi_r",
            r"\rho = \frac{n_b \varphi^2}{D^2}",
        ],
    },
    "mechanical/C-6901": {
        "group": "foundation-piles",
        "slug": "c-6901-pile-compression-test",
        "featured_case": "C-6901-V1",
        "guidance": (
            "Use this after a load test on a pile. You enter the loads and the settlements, and the rules of "
            "the code find the ultimate load. With more than one test you also get the value for the design."
        ),
        "formulas_latex": [
            r"1: \; \Delta s_i > 5 \, \Delta s_{i-1} \text{ and } s_i > 40 \text{ mm: } Q_u = Q_{i-1}",
            r"2: \; \Delta s_i \ge 2 \, \Delta s_{i-1} \text{ and no rest within 24 h: } Q_u = Q_{i-1}",
            r"3: \; Q_u \text{ at } s_{lim} = 40 \text{ mm, from } D = 0.8 \text{ m on } 0.05 D \text{, plus } s_e",
            r"\delta = \frac{Q_{max} - Q_{min}}{Q_m} \le 30 \, \% \text{: } Q_{us} = Q_m",
            r"\text{up to 3 piles below the cap or fewer than 3 tests: } Q_{us} = Q_{min}",
            r"R_a = \frac{Q_{us}}{2}",
        ],
    },
    "mechanical/C-6902": {
        "group": "foundation-piles",
        "slug": "c-6902-pile-uplift-test",
        "featured_case": "C-6902-V1",
        "guidance": (
            "Use this after a test in which a pile was pulled up or pushed sideways. The result gives the "
            "load you may use in the design. For a sideways test you also get the stiffness of the soil."
        ),
        "formulas_latex": [
            r"\text{uplift: } \Delta \delta_i > 5 \, \Delta \delta_{i-1} \text{ or } \delta_i > 100 \text{ mm: } U_u = U_{i-1} \le N_y",
            r"R_a = \frac{U_u}{2} \text{, without cracks also } \le H_{cr}",
            r"\text{lateral: } m = \frac{(\nu_y H_a)^{5/3}}{b_0 Y_a^{5/3} (EI)^{2/3}}",
            r"\alpha = \left( \frac{m b_0}{EI} \right)^{1/5}, \quad \nu_y \text{ from } \alpha h \text{ by the table of 6.4.2}",
            r"\text{round: } b_0 = 0.9 (1.5 D + 0.5) \text{, above 1 m } 0.9 (D + 1)",
            r"\text{square: } b_0 = 1.5 D + 0.5 \text{, above 1 m } D + 1",
            r"R_a = 0.75 H_a \text{, without cracks or for } \rho < 0.65 \, \% \text{: } 0.75 H_{cr}",
        ],
    },
    "mechanical/C-6903": {
        "group": "foundation-piles",
        "slug": "c-6903-pile-load-test",
        "featured_case": "C-6903-V1",
        "guidance": (
            "Use this after a load test on a pile. Type in the loads and the settlements, and get the failure "
            "load in three common ways. It also warns you when the pile was not loaded far enough."
        ),
        "formulas_latex": [
            r"\text{Davisson: } s_f = \frac{Q L}{EA} + x_D",
            r"x_D = 3.81 \text{ mm} + \frac{b}{120} \text{ for } b \le 610 \text{ mm; above that } \frac{b}{30}",
            r"Q_a = \frac{Q_f}{F_S}",
            r"\text{IS 2911: } Q_s = \min \left( \frac{2}{3} Q_{12}, \frac{1}{2} Q_{10} \right)",
            r"\text{hyperbola: } \frac{s}{Q} = \frac{1}{k_0} + \frac{s}{Q_h}",
            r"\eta = \frac{N}{Q_a}",
        ],
    },
    "mechanical/C-6904": {
        "group": "foundation-piles",
        "slug": "c-6904-case-method",
        "featured_case": "C-6904-V1",
        "guidance": (
            "Use this to read the capacity of a pile from one hammer blow. Sensors near the top measure the "
            "force and the speed. The result gives a quick value that a load test must confirm."
        ),
        "formulas_latex": [
            r"E = \rho\,c^2,\quad Z = \frac{E\,A}{c}",
            r"F_d = \frac{F_1 + Z\,V_1}{2},\quad F_u = \frac{F_2 - Z\,V_2}{2}",
            r"R_c = (1 - J_c)\,F_d + (1 + J_c)\,F_u",
            r"R_T = F_d + F_u,\quad R_a = 0.5\,R_c,\quad \eta = \frac{N_k}{R_a}",
            r"t_L = \frac{2\,L}{c},\quad r_F = \frac{F_1}{Z\,V_1}",
        ],
    },
    "mechanical/C-6905": {
        "group": "foundation-piles",
        "slug": "c-6905-low-strain-test",
        "featured_case": "C-6905-V1",
        "guidance": (
            "Use this to read a test where a light hammer taps the head of a pile. The wave runs down and "
            "comes back. The result gives the speed of the wave and the depth of a weak place."
        ),
        "formulas_latex": [
            r"c_i = \frac{2\,L_i}{\Delta T_i},\quad c_m = \frac{\Sigma\,c_i}{n}",
            r"c = c_x \text{, or } c_m \text{ without it}",
            r"x = \frac{c\,\Delta t_x}{2} \text{, or } x = \frac{c}{2\,\Delta f'}",
            r"\Delta x = x\,e_c",
            r"\Delta T = \frac{2\,L}{c},\quad \Delta f = \frac{c}{2\,L}",
        ],
    },
    "mechanical/C-6906": {
        "group": "foundation-piles",
        "slug": "c-6906-bidirectional-pile-test",
        "featured_case": "C-6906-V1",
        "guidance": (
            "Use this for a pile test with a flat jack inside the pile. The jack pushes the upper part up and "
            "the lower part down. The result gives the load that the whole pile can carry."
        ),
        "formulas_latex": [
            r"\text{compression: } Q_u = \frac{Q_{uu} - W}{\gamma_1} + Q_{um} + Q_{ud}",
            r"\text{tension: } Q_u = \frac{Q_{uu}}{\gamma_2}",
            r"R_a = \frac{Q_u}{2}",
            r"Q = \frac{Q_{u,s} - W}{\gamma_1} + Q_{d,s}",
            r"\Delta s = \left(\frac{Q_{u,s} - W}{\gamma_1} + 2\,Q_{d,s}\right)\frac{L_u}{2\,E_p\,A_p},\quad s = s_d + \Delta s",
        ],
    },
    "mechanical/C-7001": {
        "group": "foundation-pile-caps",
        "slug": "c-7001-pile-cap-moments",
        "featured_case": "C-7001-V1",
        "guidance": (
            "Use this to find the bars at the bottom of a rectangular pile cap. The piles push up and bend "
            "the cap over the edge of the column. Check a step in the cap in the same way, with the size of "
            "the step in place of the column."
        ),
        "formulas_latex": [
            r"M_y = \Sigma N_i \left( x_i - \frac{c_x}{2} \right) \text{, piles beyond one face, larger side}",
            r"M_x = \Sigma N_i \left( y_i - \frac{c_y}{2} \right) \text{, piles beyond one face, larger side}",
            r"\text{round column: } c_x = c_y = 0.8 d_c \text{ (jgj94) or } 0.886 d_c \text{ (gb50007)}",
            r"A_{sx} = \max \left( \frac{M_y}{0.9 f_y h_0}, 0.0015 B_y h \right)",
            r"A_{sy} = \max \left( \frac{M_x}{0.9 f_y h_0}, 0.0015 B_x h \right)",
        ],
    },
    "mechanical/C-7002": {
        "group": "foundation-pile-caps",
        "slug": "c-7002-three-pile-cap",
        "featured_case": "C-7002-V1",
        "guidance": (
            "Use this for a cap in the shape of a triangle on three piles. The bars lie in three bands from "
            "pile to pile. Each band carries the moment between the middle of the cap and its edge."
        ),
        "formulas_latex": [
            r"\text{three equal sides: } M_1 = \frac{N_{max}}{3} \left( s_a - \frac{\sqrt{3}}{4} c_1 \right)",
            r"\text{two equal sides: } M_1 = \frac{N_{max}}{3} \left( s_a - \frac{0.75}{\sqrt{4 - \alpha^2}} c_1 \right)",
            r"\text{two equal sides: } M_2 = \frac{N_{max}}{3} \left( \alpha s_a - \frac{0.75}{\sqrt{4 - \alpha^2}} c_2 \right), \quad \alpha = \frac{s_b}{s_a}",
            r"\text{round column: } c_1 = c_2 = 0.8 d_c \text{ (jgj94) or } 0.886 d_c \text{ (gb50007)}",
            r"A_s = \frac{M}{0.9 f_y h_0}",
        ],
    },
    "mechanical/C-7003": {
        "group": "foundation-pile-caps",
        "slug": "c-7003-pile-cap-punching",
        "featured_case": "C-7003-V1",
        "guidance": (
            "Use this to see if the column can punch through the pile cap. The crack runs from the edge of "
            "the column to the inner edge of the piles. In most caps this check sets the height."
        ),
        "formulas_latex": [
            r"F_l = F - Q_i \le F_R",
            r"F_R = 2 \left[ \beta_{0x} (b_c + a_{0y}) + \beta_{0y} (h_c + a_{0x}) \right] \beta_{hp} f_t h_0",
            r"\beta_{0x} = \frac{0.84}{\lambda_{0x} + 0.2}, \quad \beta_{0y} = \frac{0.84}{\lambda_{0y} + 0.2}",
            r"\lambda_{0x} = \frac{a_{0x}}{h_0}, \quad \lambda_{0y} = \frac{a_{0y}}{h_0} \text{, from 0.25 (gb50007: 0.2) to 1.0}",
            r"\beta_{hp} = 1.0 \text{ up to } h = 800 \text{ mm, } 0.9 \text{ from } 2000 \text{ mm, linear between}",
            r"\text{round column: } h_c = b_c = 0.8 d_c \text{ (jgj94) or } 0.886 d_c \text{ (gb50007)}",
            r"\eta = \frac{F_l}{F_R}",
        ],
    },
    "mechanical/C-7004": {
        "group": "foundation-pile-caps",
        "slug": "c-7004-corner-pile-punching",
        "featured_case": "C-7004-V1",
        "guidance": (
            "Use this to see if one pile can push up through the cap. A pile at a corner is the worst case, "
            "because the crack around it is short. The check also covers triangular caps and piles below a "
            "thick slab."
        ),
        "formulas_latex": [
            r"\text{rectangular\_corner: } N_R = \left[ \beta_{1x} \left( c_2 + \frac{a_{1y}}{2} \right) + \beta_{1y} \left( c_1 + \frac{a_{1x}}{2} \right) \right] \beta_{hp} f_t h_0",
            r"\text{triangle\_corner: } N_R = \beta_{1x} (2 c_1 + a_{1x}) \tan \frac{\theta}{2} \beta_{hp} f_t h_0",
            r"\text{inner\_pile: } N_R = 2.8 (b_p + h_0) \beta_{hp} f_t h_0",
            r"\beta_{1x} = \frac{0.56}{\lambda_{1x} + 0.2}, \quad \beta_{1y} = \frac{0.56}{\lambda_{1y} + 0.2}",
            r"\lambda_{1x} = \frac{a_{1x}}{h_0}, \quad \lambda_{1y} = \frac{a_{1y}}{h_0} \text{, from 0.25 (gb50007: 0.2) to 1.0}",
            r"\beta_{hp} = 1.0 \text{ up to } h = 800 \text{ mm, } 0.9 \text{ from } 2000 \text{ mm, linear between}",
            r"\eta = \frac{N_l}{N_R}",
        ],
    },
    "mechanical/C-7005": {
        "group": "foundation-pile-caps",
        "slug": "c-7005-raft-punching-by-piles",
        "featured_case": "C-7005-V1",
        "guidance": (
            "Use this for a raft or a box on piles. Piles that stand between the walls push the slab up and "
            "can break through it. One pile alone and the whole group are both checked."
        ),
        "formulas_latex": [
            r"R_1 = 2.8 (b_p + h_0) \beta_{hp} f_t h_0",
            r"R_2 = 2 \left( \beta_{0x} (b_y + a_{0y}) + \beta_{0y} (b_x + a_{0x}) \right) \beta_{hp} f_t h_0",
            r"\beta_{0x} = \frac{0.84}{\lambda_{0x} + 0.2}, \quad \beta_{0y} = \frac{0.84}{\lambda_{0y} + 0.2}",
            r"\lambda_{0x} = \frac{a_{0x}}{h_0}, \quad \lambda_{0y} = \frac{a_{0y}}{h_0} \text{, both within 0.25 and 1.0}",
            r"\text{round pile: } b_p = 0.8 d",
            r"\beta_{hp} = 1 \text{ up to } h = 800 \text{ mm, } 0.9 \text{ from 2000 mm}",
            r"\eta_1 = \frac{N_l}{R_1}, \quad \eta_2 = \frac{N_g}{R_2}, \quad \eta = \max(\eta_1, \eta_2)",
        ],
    },
    "mechanical/C-7006": {
        "group": "foundation-pile-caps",
        "slug": "c-7006-pile-cap-shear",
        "featured_case": "C-7006-V1",
        "guidance": (
            "Use this to check a pile cap for shear next to the column. The piles beyond the section push up, "
            "and the concrete alone must hold. The strength grows when the piles stand close to the column."
        ),
        "formulas_latex": [
            r"V_R = \beta_{hs} \alpha f_t b_0 h_0",
            r"\alpha = \frac{1.75}{\lambda + 1}",
            r"\lambda = \frac{a_x}{h_0} \text{, from 0.25 (gb50007: 0.3) to 3}",
            r"\beta_{hs} = \left( \frac{800}{h_0} \right)^{0.25} \text{, } h_0 \text{ from 800 to 2000 mm}",
            r"\text{rectangle: } b_0 = b_1",
            r"\text{stepped: } b_0 = \frac{b_1 (h_0 - h_1) + b_2 h_1}{h_0}",
            r"\text{sloped: } b_0 = \left[ 1 - 0.5 \frac{h_1}{h_0} \left( 1 - \frac{b_2}{b_1} \right) \right] b_1",
            r"\eta = \frac{V}{V_R}",
        ],
    },
    "mechanical/C-7007": {
        "group": "foundation-pile-caps",
        "slug": "c-7007-cap-local-pressure",
        "featured_case": "C-7007-V1",
        "guidance": (
            "Use this when the cap has weaker concrete than the column or the piles. The small area under the "
            "column could crush the cap. It also turns the uses from other cap checks into uses for an "
            "earthquake."
        ),
        "formulas_latex": [
            r"F = \beta_l \cdot 0.85 f_c A_l, \quad \beta_l = \sqrt{\frac{A_b}{A_l}}",
            r"A_b \text{: loaded area with the short side added all round, at most to the edge}",
            r"\eta_c = \frac{N_c}{F_c}, \quad \eta_p = \frac{N_p}{F_p}",
            r"\gamma_{RE} = 0.75 \text{ (bending)}, \; 0.85 \text{ (punching, shear)}, \; 1.0 \text{ (local pressure)}",
            r"\eta_m = 0.75 u_m, \quad \eta_q = 0.85 u_p, \quad \eta_v = 0.85 u_v",
        ],
    },
    "mechanical/C-7008": {
        "group": "foundation-pile-caps",
        "slug": "c-7008-two-pile-cap",
        "featured_case": "C-7008-V1",
        "guidance": (
            "Use this for a cap on two piles. Such a cap is short and high, so the rules for long beams do "
            "not fit. The code treats it as a deep beam, with its own lever arm and its own shear formula."
        ),
        "formulas_latex": [
            r"M = \frac{N_1 (s_a - h_c)}{2}, \quad l_0 = 1.15 l_n, \quad l_n = s_a - d",
            r"A_s = \max \left( \frac{M}{f_y z}, \rho_{min} b h \right)",
            r"z = \alpha_d (h_0 - 0.5 x), \quad \alpha_d = 0.80 + 0.04 \frac{l_0}{h}, \quad x \ge 0.2 h_0 \text{; } l_0 < h: z = 0.6 l_0",
            r"\alpha_1 f_c b x = f_y A_s",
            r"\frac{l_0}{h} \le 2: h_0 = 0.9 h \text{; above: } h_0 = h - a_s",
            r"V_R = \min(V_c + V_v + V_h, V_{max}), \quad V_c = \frac{1.75}{\lambda + 1} f_t b h_0",
            r"V_v = \frac{l_0 / h - 2}{3} f_{yv} A_v h_0, \quad V_h = \frac{5 - l_0 / h}{6} f_{yv} A_h h_0",
            r"\lambda = 0.25 \text{ for } \frac{l_0}{h} \le 2 \text{, above: } \lambda = \frac{a}{h_0}, \quad a = \frac{s_a - d - h_c}{2}",
            r"0.42 \frac{l_0}{h} - 0.58 \le \lambda \le 0.92 \frac{l_0}{h} - 1.58",
            r"V_{max} = \frac{10 + l_0 / h}{60} \beta_c f_c b h_0 \text{ for } \frac{h_0}{b} \le 4",
            r"\eta = \frac{N_1}{V_R}",
        ],
    },
    "mechanical/C-7009": {
        "group": "foundation-pile-caps",
        "slug": "c-7009-wall-cap-beam",
        "featured_case": "C-7009-V1",
        "guidance": (
            "Use this for a beam that carries a brick wall over a row of piles. The wall helps, because it "
            "arches over the gap between the piles. The result gives the moments in the beam and the pressure "
            "on the bricks."
        ),
        "formulas_latex": [
            r"L_c = 1.05 L, \quad I = \frac{b h^3}{12}",
            r"a_0 = 3.14 \left( \frac{E_n I}{E_k b_k} \right)^{1/3} \text{ inner spans, } 2.4 \text{ for end spans}",
            r"p_0 = \frac{q L_c}{a_0}",
            r"a_0 < L_c \text{: } M_s = \frac{p_0 a_0^2}{12} \left( 2 - \frac{a_0}{L_c} \right)",
            r"a_0 < \frac{L_c}{2} \text{: } M_m = \frac{p_0 a_0^3}{12 L_c}",
            r"\frac{L_c}{2} \le a_0 < L_c \text{: } M_m = \frac{p_0}{12} \left( L_c \left( 6 a_0 - 3 L_c + \frac{0.5 L_c^2}{a_0} \right) - a_0^2 \left( 4 - \frac{a_0}{L_c} \right) \right)",
            r"a_0 \ge L_c \text{: } M_s = \frac{q L_c^2}{12}, \quad M_m = \frac{q L_c^2}{24}",
            r"V = \frac{q L_c}{2}, \quad \sigma_k = \frac{p_0}{b_k}",
        ],
    },
    "mechanical/C-7010": {
        "group": "foundation-pile-caps",
        "slug": "c-7010-pile-cap-details",
        "featured_case": "C-7010-V1",
        "guidance": (
            "Use this when you draw a pile cap. It lists the least sizes that the code asks for, and checks "
            "your cap against them. It also tells you if the bottom bars must bend up at their ends."
        ),
        "formulas_latex": [
            r"a_{min} = \max \left( d, \frac{d}{2} + 150 \text{ mm} \right), \quad B \ge 500 \text{ mm}, \quad h \ge 300 \text{ mm}",
            r"e_{min} = 50 \text{ mm, for piles from 800 mm } 100 \text{ mm}",
            r"\text{jgj94: } c_{min} = 50 \text{ mm on lean concrete, else } 70 \text{ mm, and at least } e_p",
            r"\text{gb50007: } c_{min} = 40 \text{ mm on lean concrete, else } 70 \text{ mm}",
            r"l_a = 35 d_g, \quad l_1 = a_e + \frac{d_s}{2} - c_s",
            r"\text{round pile: } d_s = 0.8 d \text{ (jgj94) or } 0.886 d \text{ (gb50007); square: } d_s = d",
            r"l_1 < l_a \text{: bend } l_2 = 10 d_g \text{ and } l_1 \ge 25 d_g",
            r"\rho = \frac{\pi d_g^2}{4 s_g h} \ge 0.15 \% , \quad s_g \le 200 \text{ mm}, \quad d_g \ge 12 \text{ mm (gb50007: 10 mm)}",
        ],
    },
    "mechanical/C-7013": {
        "group": "foundation-pile-caps",
        "slug": "c-7013-round-pile-cap",
        "featured_case": "C-7013-V1",
        "guidance": (
            "Use this for the pile cap of a chimney or a tower with piles in circles. The result gives the "
            "most and the least loaded pile. It also gives the bending of the cap where it sticks out from "
            "the wall."
        ),
        "formulas_latex": [
            r"N_k = \frac{F_k + G_k}{n},\quad n = \sum n_i",
            r"N_{kmax}, N_{kmin} = N_k \pm \frac{M_k\,r_{max}}{\frac{1}{2}\sum n_i\,r_i^2}",
            r"\eta = \max\left(\frac{N_k}{R_a},\ \frac{N_{kmax}}{1.2\,R_a}\right)",
            r"N_i = \frac{F}{n} + \frac{M\,r_i}{\frac{1}{2}\sum n_i\,r_i^2}",
            r"v_o = \frac{\sum n_i\,N_i}{2\pi\,r_o},\quad m_o = \frac{\sum n_i\,N_i\,(r_i - r_o)}{2\pi\,r_o},\quad r_i > r_o",
            r"v_n = \frac{\sum n_i\,N_i}{2\pi\,r_n},\quad m_n = \frac{\sum n_i\,N_i\,(r_n - r_i)}{2\pi\,r_n},\quad r_i < r_n",
        ],
    },
    "mechanical/C-7101": {
        "group": "foundation-pile-caps",
        "slug": "c-7101-pile-cap-aci",
        "featured_case": "C-7101-V1",
        "guidance": (
            "Use this for a pile cap in the United States. A pile that stands close to the column sends its "
            "load straight into it, so only a part of it counts for shear. The calculation checks shear, "
            "punching and the bars in one go."
        ),
        "formulas_latex": [
            r"\text{share of a pile} = \frac{t}{d_p} + 0.5 \text{, from 0 to 1, } t \text{: centre beyond the section}",
            r"V_x \text{: section at } \frac{c_1}{2} + d \text{; } \eta_x = \frac{V_x}{0.85 \cdot 2 \sqrt{f_c} B d}, \quad \sqrt{f_c} \text{ in psi}",
            r"V_c \text{: section at } \frac{d}{2} \text{ from the column, } b_0 = 2 (c_1 + c_2) + 4 d",
            r"k_c = \min \left( 4, 2 + \frac{4}{\beta}, \frac{40 d}{b_0} + 2 \right), \quad \beta \text{: long over short side}",
            r"\eta_c = \frac{V_c}{0.85 k_c \sqrt{f_c} b_0 d}",
            r"\text{inner pile: } b_p = \pi (d_p + d) \text{, edge: } \frac{\pi (d_p + d)}{2} + 2 e \text{, corner: } \frac{\pi (d_p + d)}{4} + e_x + e_y",
            r"V_p = 0.85 \min \left( 4, \frac{\alpha_s d}{b_p} + 2 \right) \sqrt{f_c} b_p d, \quad \alpha_s = 40, 30, 20",
            r"M_x = \Sigma R_i \left( x_i - \frac{c_1}{2} \right) \text{, piles beyond the face}",
            r"A_{sx} \text{ from } \frac{M_x}{0.9} \text{, at least } 0.0018 B h \text{ (Grade 60)}",
        ],
    },
    "mechanical/C-7102": {
        "group": "foundation-pile-caps",
        "slug": "c-7102-pile-cap-strut-tie",
        "featured_case": "C-7102-V1",
        "guidance": (
            "Use this for a pile cap in Europe that is high compared with the distance of its piles. The load "
            "runs through sloping struts of concrete, and bars tie the piles together. The calculation gives "
            "the bars and checks the concrete at the ends of the struts."
        ),
        "formulas_latex": [
            r"L_h = \sqrt{\left( \frac{s_x}{2} - \frac{c_x}{4} \right)^2 + \left( \frac{s_y}{2} - \frac{c_y}{4} \right)^2} \text{ for four piles}",
            r"\text{two piles: } L_h = \frac{s_x}{2} - \frac{c_x}{4} \text{; three piles: } L_h = \frac{s_x}{\sqrt{3}}",
            r"P = \frac{N}{n}, \quad S = \sqrt{P^2 + H^2}, \quad H = \frac{P L_h}{z_1}, \quad \theta = \arctan \frac{z_1}{L_h}, \quad z_1 = z \text{ or } 0.9 d",
            r"\text{two piles: } T_x = H \text{; three piles: } T_x = \frac{H}{\sqrt{3}}",
            r"\text{four piles: } T_x = \frac{P}{z_1} \left( \frac{s_x}{2} - \frac{c_x}{4} \right), \quad T_y = \frac{P}{z_1} \left( \frac{s_y}{2} - \frac{c_y}{4} \right)",
            r"A_x = \frac{T_x \gamma_s}{f_{yk}}, \quad A_y = \frac{T_y \gamma_s}{f_{yk}}",
            r"\sigma_p = \frac{P}{A_p \sin^2 \theta} \le \sigma_{Rp} = k \nu f_{cd}, \quad k = 0.85 \text{ for two piles, else } 0.75",
            r"\sigma_c = \frac{N}{c_x c_y \sin^2 \theta} \le \sigma_{Rc} = \nu f_{cd}",
            r"\nu = 1 - \frac{f_{ck}}{250}, \quad f_{cd} = \frac{\alpha_{cc} f_{ck}}{\gamma_c}",
        ],
    },
    "mechanical/C-7103": {
        "group": "foundation-pile-caps",
        "slug": "c-7103-pile-cap-hong-kong",
        "featured_case": "C-7103-V1",
        "guidance": (
            "Use this for a pile cap that you design to the concrete code of Hong Kong. You enter where the "
            "piles stand and what load each one takes. The result gives the bars and shows whether the cap is "
            "thick enough."
        ),
        "formulas_latex": [
            r"\text{section across } x \text{ at } |x_i| - 0.3 d_p, \quad a_v = |x_i| - 0.3 d_p - \frac{c_1}{2}",
            r"V_x = \sum R_j \text{ of all piles beyond the section}",
            r"\text{even: } v = \frac{V_x}{B d} \le v_c",
            r"\text{strips: } v = \frac{R}{w d} \le v_c \frac{2 d}{a_v}, \quad w \le 2 d \text{ and } \le 3 d_p",
            r"v_c = \frac{0.79}{1.25} \rho^{1/3} \left( \frac{400}{d} \right)^{1/4} \left( \frac{f_{cu}}{25} \right)^{1/3}, \quad \rho \text{ in percent}",
            r"v_{lim} = \min \left( 0.8 \sqrt{f_{cu}}, 7 \text{ MPa} \right), \quad v_{col} = \frac{\sum R_i}{2 (c_1 + c_2) d}",
            r"\text{bending: } M_x = \sum R_i \left( |x_i| - \frac{c_1}{2} \right), \quad A_{sx} \text{ from } M_x",
            r"\text{truss: } T_x = \frac{\sum R_i |x_i|}{d}, \quad A_{sx} = \frac{T_x}{0.87 f_y}",
            r"s_p > 3 d_p \text{: } \frac{V_p}{u d} \le v_c, \quad u \text{ at } 1.5 d \text{ from the column}",
        ],
    },
    "mechanical/C-7104": {
        "group": "foundation-pile-caps",
        "slug": "c-7104-pile-cap-india",
        "featured_case": "C-7104-V1",
        "guidance": (
            "Use this for a pile cap that you design to the Indian codes. The calculation checks bending at "
            "the column, shear across the cap and the column or a pile breaking through. The result gives the "
            "bars in both directions."
        ),
        "formulas_latex": [
            r"\text{share of a pile} = \frac{t}{d_p} + 0.5 \text{, from 0 to 1, } t \text{: centre beyond the section}",
            r"V_x = \sum \text{share} \cdot R_i \text{ at } \frac{c_1}{2} + d, \quad \eta_x = \frac{V_x}{B d \tau_{cx}}",
            r"M_x = \sum R_i \left( x_i - \frac{c_1}{2} \right)",
            r"M_{ox} \text{: pile loads on } x_i \pm \frac{d_p + h}{2} \text{, column load on } \pm \frac{c_1 + h}{2} \text{, moment at } x = 0",
            r"A_{sx} \text{ from the larger of } M_x \text{ and } M_{ox} \text{, at least } 0.0012 B h \text{ (Fe 415, Fe 500)}",
            r"V_p = \sum \text{share} \cdot R_i \text{ at } \frac{d}{2} \text{ from the column}, \quad b_0 = 2 (c_1 + c_2) + 4 d",
            r"\tau_p = \min (0.5 + \beta, 1) \cdot 0.25 \sqrt{f_{ck}}, \quad \beta = \text{short over long side}",
            r"\text{pile: } \frac{R_i}{b_p d} \le 0.25 \sqrt{f_{ck}}",
            r"b_p = \min \left( \pi (d_p + d), \frac{\pi (d_p + d)}{2} + 2 e, \frac{\pi (d_p + d)}{4} + e_x + e_y \right)",
        ],
    },
    "mechanical/C-7105": {
        "group": "foundation-pile-caps",
        "slug": "c-7105-pile-cap-truss",
        "featured_case": "C-7105-V1",
        "guidance": (
            "Use this to see how a pile cap carries the load of its column. Sloping struts press on the "
            "piles, and ties at the bottom keep the piles from moving apart. The higher the cap, the smaller "
            "the pull in the ties."
        ),
        "formulas_latex": [
            r"L_h = \sqrt{\left( \frac{s_x}{2} - \frac{c_x}{4} \right)^2 + \left( \frac{s_y}{2} - \frac{c_y}{4} \right)^2} \text{ for four piles}",
            r"\text{two piles: } L_h = \frac{s_x}{2} - \frac{c_x}{4} \text{; three piles: } L_h = \frac{s_x}{\sqrt{3}}",
            r"P = \frac{N}{n}, \quad S = \sqrt{P^2 + H^2}, \quad H = \frac{P L_h}{z}, \quad \theta = \arctan \frac{z}{L_h}",
            r"\text{two piles: } T_x = H",
            r"\text{three piles: } T_x = \frac{H}{\sqrt{3}}",
            r"\text{four piles: } T_x = \frac{P}{z} \left( \frac{s_x}{2} - \frac{c_x}{4} \right), \quad T_y = \frac{P}{z} \left( \frac{s_y}{2} - \frac{c_y}{4} \right)",
            r"A_x = \frac{T_x}{f_{yd}}, \quad A_y = \frac{T_y}{f_{yd}}",
        ],
    },
    "mechanical/C-7201": {
        "group": "foundation-pile-caps",
        "slug": "c-7201-rock-anchor-footing",
        "featured_case": "C-7201-V1",
        "guidance": (
            "Use this for a footing that is tied to rock, such as the footing of a mast. Uplift or a moment "
            "pulls on the anchors. The calculation finds the largest pull and checks that the anchor does not "
            "slip out of the rock."
        ),
        "formulas_latex": [
            r"N_i = \frac{F_k + G_k}{n} + \frac{M_x x_i}{\Sigma x_i^2} + \frac{M_y y_i}{\Sigma y_i^2}",
            r"N_t = -\min(N_i) \text{, at least 0, } x_i \text{ and } y_i \text{ from the centre of the anchors}",
            r"R_t = 0.8 \pi d_1 l f",
            r"l_{min} = \frac{N_t}{0.8 \pi d_1 f}",
            r"\eta = \frac{N_t}{R_t}",
        ],
    },
    "mechanical/C-7202": {
        "group": "foundation-pile-caps",
        "slug": "c-7202-tower-rock-anchors",
        "featured_case": "C-7202-V1",
        "guidance": (
            "Use this when a mast or tower stands on rock and steel bars hold its foundation down. The result "
            "gives the pull in the worst anchor and what one anchor can hold. It also checks the hole and the "
            "bar."
        ),
        "formulas_latex": [
            r"N_i = \frac{F_k + G_k}{n} + \frac{M_x\,x_i}{\sum x_i^2} + \frac{M_y\,y_i}{\sum y_i^2}",
            r"N_t = \max(-\min N_i,\ 0)",
            r"R_t = 0.8\,\pi\,d_1\,l_c\,f,\quad l_c = \min(l,\ 13\,d_1)",
            r"\eta = \frac{N_t}{R_t}",
            r"A_s = \frac{N_d}{f_y},\quad \eta_s = \frac{A_s}{\pi\,d^2/4}",
        ],
    },
    "mechanical/C-7203": {
        "group": "foundation-pile-caps",
        "slug": "c-7203-prestressed-rock-anchor",
        "featured_case": "C-7203-V1",
        "guidance": (
            "Use this for rock anchors that are tightened before the wind loads come, as below a wind "
            "turbine. The result gives how hard to tighten them and what pull each one may carry. You need "
            "the strength of the bar and of its end in the rock."
        ),
        "formulas_latex": [
            r"P = \min(0.63\,R_{tk},\ 0.5\,R_{tkl})",
            r"R_t = 0.8\,P",
            r"\eta = \frac{N_t}{R_t},\quad P_r = P - N_t",
            r"R_b = \frac{0.63\,R_{tk}}{0.5}",
            r"n = \left\lceil \frac{T}{R_t} \right\rceil",
        ],
    },
    "mechanical/C-7204": {
        "group": "foundation-pile-caps",
        "slug": "c-7204-flotation-anchor-length",
        "featured_case": "C-7204-V1",
        "guidance": (
            "Use this to size an anchor that keeps a basement from floating up. The grout must hold in the "
            "ground, and the bars must carry the pull. Both parts have a safety factor of 2."
        ),
        "formulas_latex": [
            r"\text{rock: } l_a = \frac{K N_t}{0.8 \pi d f_{rb}}",
            r"\text{soil: } l_a = \frac{K N_t}{\pi d f_{rb}}",
            r"A_s = \frac{K_t N_t}{f_y}",
            r"R_t = 0.8 \pi d l_1 f_{rb} \text{ in rock, } \pi d l_1 f_{rb} \text{ in soil}",
            r"N_{ka} = \frac{R_t}{2}",
            r"s_{min} = \max(8 d, 1.5 \text{ m})",
        ],
    },
    "mechanical/C-7205": {
        "group": "foundation-pile-caps",
        "slug": "c-7205-flotation-anchor-group",
        "featured_case": "C-7205-V1",
        "guidance": (
            "Use this when many anchors stand close together below a basement. The whole block of ground "
            "between them can then lift. The strength of an anchor is the smaller of its bond and the weight "
            "of its block."
        ),
        "formulas_latex": [
            r"\text{rock: } R_1 = 0.8 \pi d \Sigma \lambda_i q_i l_i, \quad \lambda_i = 1 \text{; soil: } R_1 = \pi d \Sigma \lambda_i q_i l_i",
            r"r = \frac{a + b}{4}, \quad h_m = \frac{r}{\tan \varphi} \text{, } \varphi \text{ from 30° to 45°, } H = \Sigma l_i + L_f",
            r"W_w = \gamma_b \left[ a b (H - h_m) + \frac{\pi r^2 h_m}{3} \right]",
            r"R_{mc} = f_{tk} \pi r^2",
            r"R_2 = W_w + R_{mc}, \quad R_t = \min(R_1, R_2)",
            r"N_{ka} = \frac{R_t}{2}, \quad \eta = \frac{N_t}{N_{ka}}",
            r"K_w = \frac{g a b + W_w}{p_w a b}",
        ],
    },
    "mechanical/C-7206": {
        "group": "foundation-pile-caps",
        "slug": "c-7206-flotation-anchor-cracks",
        "featured_case": "C-7206-V1",
        "guidance": (
            "Use this for the anchors that hold a basement down against ground water. The grout around the "
            "steel should not crack much, or water will rust the bars. The most important buildings allow no "
            "tension in the grout at all."
        ),
        "formulas_latex": [
            r"\sigma_{ck} = \frac{4 N_k}{\pi D^2}",
            r"\text{A: } \sigma_{ck} - \sigma_{pc} \le 0, \quad \eta = \frac{\sigma_{ck}}{\sigma_{pc}}",
            r"\text{B: } \sigma_{ck} - \sigma_{pc} \le f_{tk}, \quad \eta = \frac{\sigma_{ck}}{\sigma_{pc} + f_{tk}}",
            r"\text{C: } w_{max} \le w_{lim}, \quad \eta = \frac{w_{max}}{w_{lim}}",
            r"w_{max} = 2.7 \psi \frac{\sigma_s}{E_s} \left( 1.9 c_s + 0.08 \frac{d}{\rho_{te}} \right)",
            r"\psi = 1.1 - \frac{0.65 f_{tk}}{\rho_{te} \sigma_s}, \quad 0.2 \le \psi \le 1",
            r"\rho_{te} = \frac{A_s}{A} \ge 0.01, \quad \sigma_s = \frac{N_k}{A_s}",
            r"\text{corrosive and permanent: class I, two layers; otherwise class II, one layer}",
        ],
    },
    "mechanical/C-7208": {
        "group": "foundation-pile-caps",
        "slug": "c-7208-ground-anchor",
        "featured_case": "C-7208-V1",
        "guidance": (
            "Use this for the first size of an anchor that holds back a wall or ties down a slab. The result "
            "gives the lengths of the anchor and the number of steel strands. Every anchor still needs a load "
            "test."
        ),
        "formulas_latex": [
            r"L_n = \frac{T_d\,F_s}{q},\quad F_s = 2 \text{ (soil, weak rock)},\ 3 \text{ (rock)}",
            r"L_b = \max(L_n,\ 4.5\,\text{m}) \text{ (soil)},\quad \max(L_n,\ 3\,\text{m}) \text{ (rock)}",
            r"L_u = \max\left(x_s + \max\left(\frac{H}{5},\ 1.5\,\text{m}\right),\ L_{min}\right),\quad L_{min} = 4.5\,\text{m (strand)},\ 3\,\text{m (bar)}",
            r"T_a = n\,\min\left(0.6,\ \frac{0.8}{f_t}\right) F_{pu}",
            r"T_t = f_t\,T_d,\quad T_l = 0.7\,n\,F_{pu}",
            r"z_b = z_h + \left(L_u + \frac{L_b}{2}\right)\sin\alpha",
            r"\eta = \frac{T_d}{T_a},\quad L = L_u + L_b",
        ],
    },
    "mechanical/C-7209": {
        "group": "foundation-pile-caps",
        "slug": "c-7209-ground-anchor-test",
        "featured_case": "C-7209-V1",
        "guidance": (
            "Use this after the test of a ground anchor. It checks how far the steel stretched and how much "
            "the anchor kept moving under a steady load. The result tells you if the anchor passes."
        ),
        "formulas_latex": [
            r"L_a = \frac{A_t\,E_s\,\delta_e}{P_t - P_a}",
            r"L_{min} = L_j + 0.8\,L_u,\quad L_{max} = L_j + L_u + 0.5\,L_b",
            r"\eta_L = \frac{L_{min}}{L_a},\quad \eta_c = \frac{\delta_c}{\delta_a}",
            r"\delta_a = 1\,\text{mm (1 to 10 min)},\quad 2\,\text{mm (6 to 60 min)},\quad 1\,\text{mm (1 to 60 min after grouting again)}",
            r"k_c = \delta_{10} \text{ or } \delta_{60},\quad r_P = \frac{P_t}{P_d}",
            r"P_r = 0.5\,P_t \text{ for a short free length},\quad 0.5\,P_s \text{ for creep}",
        ],
    },
    "mechanical/C-7210": {
        "group": "foundation-machines",
        "slug": "c-7210-machine-rock-anchors",
        "featured_case": "C-7210-V1",
        "guidance": (
            "Use this when a machine block stands on good rock and is tied to it with steel bars. The result "
            "gives how many anchors you need and a layout that fits the block. It also gives how deep to "
            "drill."
        ),
        "formulas_latex": [
            r"A_r = \rho\,L\,B",
            r"a = n_b\,\frac{\pi\,d^2}{4},\quad n_b = 1 \text{ (single bar)}",
            r"n_r = \left\lceil \max\left(\frac{A_r}{a},\ \frac{T_b}{a\,f_y}\right) \right\rceil",
            r"s_{min} = \max(6\,D,\ 400\,\text{mm}),\quad s_{max} = 1200\,\text{mm}",
            r"s_x = \frac{L - 2\,c - D}{n_x - 1},\quad s_y = \frac{B - 2\,c - D}{n_y - 1}",
            r"n = n_x\,n_y \ge n_r,\quad A_s = n\,a,\quad T = n\,a\,f_y",
            r"h_r = 15\,D \text{ (cage)},\quad 20\,D \text{ (single bar)}",
            r"h_f = 25\,d",
        ],
    },
    "mechanical/C-8001": {
        "group": "foundation-machines",
        "slug": "c-8001-ground-stiffness-coefficient",
        "featured_case": "C-8001-V1",
        "guidance": (
            "Use this as the first step for a machine foundation on soil. The result says how stiff the soil "
            "is against a block that moves up and down. All other springs of the soil follow from it."
        ),
        "formulas_latex": [
            r"\text{one soil: } C_{z0} \text{ from Table 3.4.2 by soil and } f_{ak}",
            r"\text{layers: } C_{z0} = \frac{2 / 3}{\Sigma \frac{1}{C_{zi}} \left( \frac{1}{1 + 2 h_j / h_d} - \frac{1}{1 + 2 h_i / h_d} \right)}, \quad j = i - 1",
            r"h_d = 2 \sqrt{A}",
            r"\beta_r = \left( \frac{20}{A} \right)^{1/3} \text{ for } A < 20 \text{ m}^2 \text{, else } 1",
            r"C_z = \beta_r C_{z0}",
        ],
    },
    "mechanical/C-8002": {
        "group": "foundation-machines",
        "slug": "c-8002-machine-ground-stiffness",
        "featured_case": "C-8002-V1",
        "guidance": (
            "Use this to get the springs of the soil below a machine foundation. The block can move up and "
            "down, slide, rock and twist, and each movement has its own spring. Soil around the block and a "
            "floor joined to it make the springs stiffer."
        ),
        "formulas_latex": [
            r"K_z = \alpha_z C_z A",
            r"K_x = K_y = \alpha_t \cdot 0.7 C_z A",
            r"K_\theta = \alpha_t \cdot 2.15 C_z I_x, \quad K_\varphi = \alpha_t \cdot 2.15 C_z I_y",
            r"K_\psi = \alpha_t \cdot 1.05 C_z (I_x + I_y)",
            r"\delta_d = \frac{h_t}{\sqrt{A}} \le 0.6",
            r"\alpha_z = (1 + 0.4 \delta_d)^2, \quad \alpha_t = \alpha_1 (1 + 1.2 \delta_d)^2",
            r"\text{rectangle: } I_x = \frac{a b^3}{12}, \quad I_y = \frac{b a^3}{12} \text{; round: } I_x = I_y = \frac{\pi a^4}{64}",
        ],
    },
    "mechanical/C-8003": {
        "group": "foundation-machines",
        "slug": "c-8003-machine-ground-damping",
        "featured_case": "C-8003-V1",
        "guidance": (
            "Use this to see how fast the soil calms the vibration of a machine foundation. A light block on "
            "a large base is damped well. A tall and heavy block keeps shaking for longer."
        ),
        "formulas_latex": [
            r"m_r = \frac{m}{\rho A \sqrt{A}}",
            r"\text{clay: } \zeta_z = \beta_z \frac{0.16}{\sqrt{m_r}}",
            r"\text{silt or sand: } \zeta_z = \beta_z \frac{0.11}{\sqrt{m_r}}",
            r"\zeta_h = \zeta_\psi = \beta \cdot 0.5 \frac{\zeta_z}{\beta_z}",
            r"\delta_d = \frac{h_t}{\sqrt{A}} \le 0.6, \quad \beta_z = 1 + \delta_d, \quad \beta = 1 + 2 \delta_d",
        ],
    },
    "mechanical/C-8004": {
        "group": "foundation-machines",
        "slug": "c-8004-machine-pile-stiffness",
        "featured_case": "C-8004-V1",
        "guidance": (
            "Use this when a machine foundation stands on piles. The soil holds each pile along its shaft and "
            "at its tip, and both act as springs. The places of the piles set how well the block resists "
            "rocking."
        ),
        "formulas_latex": [
            r"k_{pz} = \Sigma C_{si} u l_i + C_{pz} A_p, \quad u \text{ the perimeter, } A_p \text{ the section}",
            r"K_{pz} = n_p k_{pz}",
            r"K_{p\theta} = k_{pz} \Sigma y_i^2, \quad K_{p\varphi} = k_{pz} \Sigma x_i^2",
            r"K_{px} = K_x (0.4 + \alpha \alpha_1) \text{, raked piles: } K_x (0.6 + \alpha \alpha_1)",
            r"K_{p\psi} = K_\psi (0.4 + \alpha \alpha_1)",
            r"\text{end\_bearing: } K_{px} \le K_x \alpha \alpha_1, \quad K_{p\psi} \le K_\psi \alpha \alpha_1",
        ],
    },
    "mechanical/C-8005": {
        "group": "foundation-machines",
        "slug": "c-8005-machine-pile-mass",
        "featured_case": "C-8005-V1",
        "guidance": (
            "Use this when a machine foundation stands on piles. Part of the soil between the piles shakes "
            "with the block, so the moving mass is larger. The result also gives the damping, which limits "
            "the vibration near resonance."
        ),
        "formulas_latex": [
            r"l_t = 1.8\,\mathrm{m}\ (l \le 10\,\mathrm{m}),\quad 2.4\,\mathrm{m}\ (l \ge 15\,\mathrm{m})",
            r"m_0 = l_t\,a\,b\,\rho_p,\quad m_{pz} = m + m_0,\quad m_{px} = m + 0.4\,m_0",
            r"\kappa = 1 + 0.4\,\frac{m_0}{m},\quad J_p = \kappa\,J",
            r"m_r = \frac{m}{\rho\,A\,\sqrt{A}},\quad A = a\,b",
            r"\zeta_{pz} = \beta_z\,\frac{c_z}{\sqrt{m_r}},\quad c_z = 0.20,\ 0.14,\ 0.10",
            r"\zeta_{ph} = \zeta_{p\psi} = \beta\,\frac{0.5\,c_z}{\sqrt{m_r}}",
            r"\beta_z = 1 + 0.8\,\delta_d,\ \beta = 1 + 1.6\,\delta_d\ \text{(friction)};\quad \beta_z = 1 + \delta_d,\ \beta = 1 + 1.4\,\delta_d\ \text{(end bearing)}",
            r"\delta_d = \frac{h_t}{\sqrt{A}} \le 0.6",
        ],
    },
    "mechanical/C-8006": {
        "group": "foundation-machines",
        "slug": "c-8006-machine-soil-pressure",
        "featured_case": "C-8006-V1",
        "guidance": (
            "Use this to check the soil pressure below a machine foundation. Soil that shakes all the time "
            "carries less than soil at rest, so the code reduces the allowed pressure. For a forging hammer "
            "the reduction depends on how hard the block shakes."
        ),
        "formulas_latex": [
            r"p \le p_a = \alpha_v f_a",
            r"\text{rotating: } \alpha_v = 0.8",
            r"\text{hammer: } \alpha_v = \frac{1}{1 + \beta_v a / g}, \quad g = 9.8 \text{ m/s}^2",
            r"\text{other: } \alpha_v = 1.0",
            r"\beta_v = 1.0, 1.3, 2.0, 3.0 \text{ for soil class 1, 2, 3, 4}",
            r"\eta = \frac{p}{p_a}",
        ],
    },
    "mechanical/C-8007": {
        "group": "foundation-machines",
        "slug": "c-8007-machine-block-inertia",
        "featured_case": "C-8007-V1",
        "guidance": (
            "Use this to find the centre of gravity of a foundation with its machine, and how hard it is to "
            "rock and twist. Cut the concrete into boxes and give each machine as a point. The vibration "
            "calculations need these numbers."
        ),
        "formulas_latex": [
            r"m = \Sigma m_i \text{, box: } m_i = \rho_i a_i b_i h_i",
            r"x_c = \frac{\Sigma m_i x_i}{m}, \quad y_c = \frac{\Sigma m_i y_i}{m}, \quad h_2 = \frac{\Sigma m_i z_i}{m}",
            r"\varepsilon_x = \frac{|x_c|}{a}, \quad \varepsilon_y = \frac{|y_c|}{b}",
            r"J_\theta = \Sigma m_i \left[ \frac{b_i^2 + h_i^2}{12} + (y_i - y_c)^2 + (z_i - h_2)^2 \right]",
            r"J_\varphi = \Sigma m_i \left[ \frac{a_i^2 + h_i^2}{12} + (x_i - x_c)^2 + (z_i - h_2)^2 \right]",
            r"J_\psi = \Sigma m_i \left[ \frac{a_i^2 + b_i^2}{12} + (x_i - x_c)^2 + (y_i - y_c)^2 \right]",
            r"J_{\theta 0} = J_\theta + m h_2^2, \quad J_{\varphi 0} = J_\varphi + m h_2^2",
        ],
    },
    "mechanical/C-8008": {
        "group": "foundation-machines",
        "slug": "c-8008-foundation-vibration-limits",
        "featured_case": "C-8008-V1",
        "guidance": (
            "Use this to compare the vibration of a foundation with its limits. Limits come as displacement, "
            "velocity or acceleration. From one of them and the speed you get the other two."
        ),
        "formulas_latex": [
            r"\omega = \frac{2 \pi n}{60}",
            r"v = \omega u, \quad a = \omega^2 u",
            r"u \le [u], \quad v \le [v], \quad a \le [a]",
            r"\eta = \max \left( \frac{u}{[u]}, \frac{v}{[v]}, \frac{a}{[a]} \right)",
        ],
    },
    "mechanical/C-8101": {
        "group": "foundation-machines",
        "slug": "c-8101-block-vertical-vibration",
        "featured_case": "C-8101-V1",
        "guidance": (
            "Use this to see how far a block moves up and down when its machine pushes with a steady rhythm. "
            "The movement grows a lot when the speed meets the natural frequency of the block. Keep the two "
            "well apart."
        ),
        "formulas_latex": [
            r"m = m_f + m_m + m_s",
            r"\omega_{nz} = \sqrt{\frac{K_z}{m}}, \quad f_{nz} = \frac{\omega_{nz}}{2 \pi}, \quad \omega = \frac{2 \pi n}{60}, \quad r = \frac{\omega}{\omega_{nz}}",
            r"D = \frac{1}{\sqrt{(1 - r^2)^2 + 4 \zeta_z^2 r^2}}",
            r"u_{zz} = k \frac{F_{vz}}{K_z} D",
            r"k = 0.7 \text{ for calculated\_ground (3.4.11), else } 1.0",
            r"v_z = \omega u_{zz}, \quad a_z = \omega^2 u_{zz}",
        ],
    },
    "mechanical/C-8102": {
        "group": "foundation-machines",
        "slug": "c-8102-block-twisting-vibration",
        "featured_case": "C-8102-V1",
        "guidance": (
            "Use this when a machine tries to turn its foundation about the vertical axis. This happens when "
            "forces act beside the centre of gravity. Points far from the axis move the most."
        ),
        "formulas_latex": [
            r"M_t = M_\psi + F_{vx} e_y",
            r"\omega_{n\psi} = \sqrt{\frac{K_\psi}{J_\psi}}, \quad f_{n\psi} = \frac{\omega_{n\psi}}{2 \pi}, \quad \omega = \frac{2 \pi n}{60}, \quad r = \frac{\omega}{\omega_{n\psi}}",
            r"D = \frac{1}{\sqrt{(1 - r^2)^2 + 4 \zeta_\psi^2 r^2}}",
            r"u_\psi = k \frac{M_t}{K_\psi} D, \quad k = 0.85 \text{ for calculated\_ground (3.4.11), else } 1.0",
            r"u_{x\psi} = u_\psi l_y, \quad u_{y\psi} = u_\psi l_x, \quad u_h = \sqrt{u_{x\psi}^2 + u_{y\psi}^2}",
        ],
    },
    "mechanical/C-8103": {
        "group": "foundation-machines",
        "slug": "c-8103-block-rocking-vibration",
        "featured_case": "C-8103-V1",
        "guidance": (
            "Use this when a machine pushes its foundation sideways. The block then slides and rocks at the "
            "same time, because the force acts high above the base. The two movements mix and give two "
            "natural frequencies."
        ),
        "formulas_latex": [
            r"\omega_{nx}^2 = \frac{K_x}{m}, \quad \omega_{n\varphi}^2 = \frac{K_\varphi + K_x h_2^2}{J_\varphi}, \quad f = \frac{\omega}{2 \pi}",
            r"\omega_{n1}^2, \omega_{n2}^2 = \frac{1}{2} \left[ (\omega_{nx}^2 + \omega_{n\varphi}^2) \mp \sqrt{(\omega_{nx}^2 - \omega_{n\varphi}^2)^2 + \frac{4 m h_2^2 \omega_{nx}^4}{J_\varphi}} \right]",
            r"\rho_1 = \frac{\omega_{nx}^2 h_2}{\omega_{nx}^2 - \omega_{n1}^2}, \quad \rho_2 = \frac{\omega_{nx}^2 h_2}{\omega_{n2}^2 - \omega_{nx}^2}",
            r"M_1 = F_{vx} (h_1 + h_0 + \rho_1) + F_{vz} e_x + M_\theta",
            r"M_2 = F_{vx} (h_1 + h_0 - \rho_2) + F_{vz} e_x + M_\theta",
            r"D_i = \frac{1}{\sqrt{\left( 1 - \frac{\omega^2}{\omega_{ni}^2} \right)^2 + 4 \zeta_{hi}^2 \frac{\omega^2}{\omega_{ni}^2}}}, \quad \omega = \frac{2 \pi n}{60}",
            r"u_{\varphi i} = \frac{M_i}{(J_\varphi + m \rho_i^2) \omega_{ni}^2} D_i",
            r"u_{x\varphi} = |u_{\varphi 1} (\rho_1 + h_1) + u_{\varphi 2} (h_1 - \rho_2)| \text{, times 0.85 for calculated\_ground}",
            r"u_{z\varphi} = |u_{\varphi 1} + u_{\varphi 2}| l_x \text{, times 0.7 for calculated\_ground}",
        ],
    },
    "mechanical/C-8104": {
        "group": "foundation-machines",
        "slug": "c-8104-total-foundation-vibration",
        "featured_case": "C-8104-V1",
        "guidance": (
            "Use this to add up the vibration at one point from several forces of a machine. A piston machine "
            "pushes once and twice in each turn. Parts with the same rhythm add up in full, the two rhythms "
            "do not."
        ),
        "formulas_latex": [
            r"u_1 = \Sigma u_j, \quad u_2 = \Sigma u_k",
            r"u = \sqrt{u_1^2 + u_2^2}",
            r"\omega = \frac{2 \pi n}{60}",
            r"v = \sqrt{(\omega u_1)^2 + (2 \omega u_2)^2}",
            r"u_m = u_1 + u_2, \quad v_m = \omega (u_1 + 2 u_2)",
        ],
    },
    "mechanical/C-8106": {
        "group": "foundation-machines",
        "slug": "c-8106-machines-on-one-slab",
        "featured_case": "C-8106-V1",
        "guidance": (
            "Use this when two or three machines of the same kind stand on one long slab. A thick slab lets "
            "you treat them as one stiff block. The result shows if the slab is thick enough and the machine "
            "slow enough."
        ),
        "formulas_latex": [
            r"h_{min} = \max(r_{min}\,L_1,\ 0.6\ \text{m},\ 0.15\,H_0)",
            r"n_{max} = 1.3\cdot 60\,f_n",
            r"u = \sqrt{\sum u_i^2}",
        ],
    },
    "mechanical/C-8107": {
        "group": "foundation-machines",
        "slug": "c-8107-no-dynamic-calculation",
        "featured_case": "C-8107-V1",
        "guidance": (
            "Use this first for a small machine. The code lets you skip the vibration calculation when the "
            "machine is weak, the block is heavy and the soil is far from its limit."
        ),
        "formulas_latex": [
            r"\text{reciprocating: } \eta_P = \frac{P}{80 \text{ kW}} \text{; balanced\_opposed: } \eta_P = \frac{P}{500 \text{ kW}}",
            r"\eta_m = \frac{5 m_m}{m_f}",
            r"\eta_p = \frac{p}{0.5 f_a}",
            r"\text{rotating\_compressor: } \eta_F = \frac{F_v}{20 \text{ kN}}",
            r"c = 0 \text{ when all values stay below 100 \% , else } c = 1",
            r"\text{vertical\_compressor: } c = 1",
        ],
    },
    "mechanical/C-8108": {
        "group": "foundation-machines",
        "slug": "c-8108-machine-block-size",
        "featured_case": "C-8108-V1",
        "guidance": (
            "Use this to get the first size of a block for a machine. The block must be heavy enough, wide "
            "enough for the frame and deep enough for the bolts. Check the vibration afterwards."
        ),
        "formulas_latex": [
            r"a = \max(a_m + 2 c, s_x + 2 c_b), \quad b = \max(b_m + 2 c, s_y + 2 c_b)",
            r"c_b = \max(5 d, 150 \text{ mm})",
            r"l_a = 25 d \text{, type III: } 20 d",
            r"h_m = \frac{r_m m_m}{\rho_c a b}",
            r"h_b = l_a + 50 \text{ mm, in\_holes: } l_a + 100 \text{ mm}",
            r"h = \max(h_m, h_b, h_{min})",
            r"\text{vertical machines: } b \ge h + h_s",
            r"m_f = \rho_c a b h, \quad r_f = \frac{m_f}{m_m}",
        ],
    },
    "mechanical/C-8109": {
        "group": "foundation-machines",
        "slug": "c-8109-reciprocating-block-india",
        "featured_case": "C-8109-V1",
        "guidance": (
            "Use this for a block below a piston compressor or an engine that you design to the Indian code. "
            "The result gives the natural frequencies and the vibration at the top of the block. A good block "
            "has natural frequencies far away from the speed of the machine."
        ),
        "formulas_latex": [
            r"f_{nz}^2 = \frac{C_u A}{4\pi^2 m},\quad f_{nx}^2 = \frac{C_\tau A}{4\pi^2 m}",
            r"f_{n\varphi}^2 = \frac{C_\varphi I - W L}{4\pi^2 M_{mo}},\quad M_{mo} = M_m + m L^2,\quad W = m\,g",
            r"f_{n1,2}^2 = \frac{f_{n\varphi}^2 + f_{nx}^2 \mp \sqrt{(f_{n\varphi}^2 + f_{nx}^2)^2 - 4\gamma f_{n\varphi}^2 f_{nx}^2}}{2\gamma},\quad \gamma = \frac{M_m}{M_{mo}}",
            r"A_z = \frac{P_z}{\sqrt{(k - m\omega^2)^2 + C^2\omega^2}},\quad k = C_u A,\quad C = 2\zeta\sqrt{k\,m}",
            r"\Delta = 16\pi^4\,m\,M_m\,(f_{n1}^2 - f^2)(f_{n2}^2 - f^2)",
            r"A_x = \frac{(C_\varphi I - W L + C_\tau A L^2 - M_m\omega^2)\,P_x + C_\tau A L\,M_i}{\Delta}",
            r"A_\varphi = \frac{C_\tau A L\,P_x + (C_\tau A - m\omega^2)\,M_i}{\Delta}",
            r"A_t = A_x + h\,A_\varphi",
            r"\varepsilon^2 f_n^2 = i\,\frac{(f_{nz}^2 - f_n^2)(f_{n1}^2 - f_n^2)(f_{n2}^2 - f_n^2)}{(f_{nx}^2 - f_n^2)\,f_{nz}^2},\quad i = \frac{M_m}{m}",
        ],
    },
    "mechanical/C-8110": {
        "group": "foundation-machines",
        "slug": "c-8110-crusher-pump-foundation",
        "featured_case": "C-8110-V1",
        "guidance": (
            "Use this for the foundation of a crusher, a mill, a pump or a motor generator. The code gives "
            "the shaking force for common crushers, so you can start before the maker answers. The result "
            "also shows how much vibration is allowed and whether the block is heavy enough."
        ),
        "formulas_latex": [
            r"P_o = P_t\left(\frac{n}{n_t}\right)^2\ \text{(flat cone, jaw)}",
            r"P_o = S_u\,\omega^2,\quad \omega = \frac{2\pi n}{60}\ \text{(steep cone)}",
            r"P_o = m_r\,e_r\,\omega^2,\quad e_r = 1\ \text{or}\ 2\,\mathrm{mm}\ \text{(hammer crusher)}",
            r"P_o = 0.1\,m_r\,g\ (L_d \le 2\,D_d),\quad 0.2\,m_r\,g\ (L_d > 2\,D_d)",
            r"f_p = \frac{N_b\,n}{60}",
            r"M_t = 2\cdot\frac{2\pi}{60}\,I_r\,\alpha_n",
            r"W_d = k_d\,m_m\,g,\quad k_d = 5,\ 3,\ 2",
            r"r_m = \frac{m_f}{m_m} \ge 2.5,\quad p = \frac{(m_m + m_f)\,g}{A} \le 0.8\,p_a",
            r"\delta_f = \left|\frac{60\,f_n}{n} - 1\right| \ge 20\,\%",
        ],
    },
    "mechanical/C-8111": {
        "group": "foundation-machines",
        "slug": "c-8111-half-space-springs",
        "featured_case": "C-8111-V1",
        "guidance": (
            "Use this when you know the shear modulus of the soil, for example from the speed of its waves. "
            "The soil acts as a spring, and waves that run away through it act as a damper. Both follow from "
            "the size of the base."
        ),
        "formulas_latex": [
            r"r_0 = \sqrt{\frac{B L}{\pi}}, \quad r_r = \left( \frac{B^3 L}{3 \pi} \right)^{1/4}, \quad r_t = \left[ \frac{B L (B^2 + L^2)}{6 \pi} \right]^{1/4}",
            r"K_v = \frac{4 G r_0}{1 - \nu}, \quad K_h = \frac{32 (1 - \nu) G r_0}{7 - 8 \nu}",
            r"K_r = \frac{8 G r_r^3}{3 (1 - \nu)}, \quad K_t = \frac{16 G r_t^3}{3}",
            r"C_v = \frac{3.4 r_0^2 \sqrt{\rho G}}{1 - \nu}, \quad C_h = \frac{18.4 (1 - \nu) r_0^2 \sqrt{\rho G}}{7 - 8 \nu}",
            r"B_v = \frac{(1 - \nu) m}{4 \rho r_0^3}, \quad B_h = \frac{(7 - 8 \nu) m}{32 (1 - \nu) \rho r_0^3}",
            r"B_r = \frac{3 (1 - \nu) I_\psi}{8 \rho r_r^5}, \quad B_t = \frac{I_t}{\rho r_t^5}",
            r"C_r = \frac{0.8 r_r^4 \sqrt{\rho G}}{(1 - \nu) (1 + B_r)}, \quad C_t = \frac{\sqrt{K_t I_t}}{1 + 2 B_t}",
            r"\zeta_v = \frac{0.425}{\sqrt{B_v}}, \quad \zeta_h = \frac{0.288}{\sqrt{B_h}}",
            r"\zeta_r = \frac{0.15}{(1 + B_r) \sqrt{B_r}}, \quad \zeta_t = \frac{0.5}{1 + 2 B_t}",
        ],
    },
    "mechanical/C-8112": {
        "group": "foundation-machines",
        "slug": "c-8112-embedded-footing-springs",
        "featured_case": "C-8112-V1",
        "guidance": (
            "Use this when a model of a machine or a bridge needs springs in place of the ground. The result "
            "gives one spring for each way the footing can move. A footing that lies deeper in the ground is "
            "stiffer."
        ),
        "formulas_latex": [
            r"K_{z0} = \frac{G L}{1 - \nu}\left(0.73 + 1.54\left(\frac{B}{L}\right)^{0.75}\right)",
            r"K_{y0} = \frac{G L}{2 - \nu}\left(2 + 2.5\left(\frac{B}{L}\right)^{0.85}\right),\quad K_{x0} = K_{y0} - \frac{G L}{0.75 - \nu}\cdot 0.1\left(1 - \frac{B}{L}\right)",
            r"K_{rx0} = \frac{G}{1 - \nu}\,I_x^{0.75}\left(\frac{L}{B}\right)^{0.25}\left(2.4 + 0.5\,\frac{B}{L}\right),\quad I_x = \frac{L B^3}{12}",
            r"K_{ry0} = \frac{G}{1 - \nu}\,I_y^{0.75}\cdot 3\left(\frac{L}{B}\right)^{0.15},\quad I_y = \frac{B L^3}{12}",
            r"e_z = \left(1 + 0.095\,\frac{D}{B}\left(1 + 1.3\,\frac{B}{L}\right)\right)\left(1 + 0.2\left(\frac{2(L + B)\,d}{L B}\right)^{0.67}\right)",
            r"e_y = \left(1 + 0.15\sqrt{\frac{2D}{B}}\right)\left(1 + 0.52\left(\frac{16\,(D - d/2)(L + B)\,d}{B L^2}\right)^{0.4}\right)",
            r"e_x = \left(1 + 0.15\sqrt{\frac{2D}{L}}\right)\left(1 + 0.52\left(\frac{16\,(D - d/2)(L + B)\,d}{L B^2}\right)^{0.4}\right)",
            r"e_{rx} = 1 + 2.52\,\frac{d}{B}\left(1 + \frac{2d}{B}\left(\frac{d}{D}\right)^{-0.2}\sqrt{\frac{B}{L}}\right)",
            r"e_{ry} = 1 + 0.92\left(\frac{2d}{L}\right)^{0.6}\left(1.5 + \left(\frac{2d}{L}\right)^{1.9}\left(\frac{d}{D}\right)^{-0.6}\right)",
            r"\lambda = 1 + c\,\frac{R}{H},\quad R = \sqrt{\frac{B L}{\pi}},\quad c = 1.3,\ 0.5,\ 0.17",
            r"G = k_G\,G_0,\quad k_G = 0.5\ (F_v S_1 \le 0.3),\quad 0.25\ (F_v S_1 \ge 0.5)",
            r"K = K_0\,e\,\lambda",
        ],
    },
    "mechanical/C-8115": {
        "group": "foundation-machines",
        "slug": "c-8115-foundation-frequency-ratio",
        "featured_case": "C-8115-V1",
        "guidance": (
            "Use this to see if a machine foundation stays clear of resonance. A stiff foundation has natural "
            "frequencies far above the speed of the machine, a soft one far below. Between them the vibration "
            "can grow large."
        ),
        "formulas_latex": [
            r"f_1 = \frac{n_1}{60}, \quad f_2 = \frac{n_2}{60}",
            r"\text{is2974\_1: } f_i \le f_b = \frac{f_1}{1.5} \text{ or } f_i \ge f_a = \frac{f_2}{0.4}",
            r"\text{is2974\_4: } f_i \le f_b = \frac{f_1}{1.25} \text{ or } f_i \ge f_a = \frac{f_2}{0.8}",
            r"r = \frac{f_2}{f_w} \text{ above, } \frac{f_1}{f_w} \text{ below, 1 inside the range}",
        ],
    },
    "mechanical/C-8116": {
        "group": "foundation-machines",
        "slug": "c-8116-rotor-unbalance-response",
        "featured_case": "C-8116-V1",
        "guidance": (
            "Use this for a fan or another rotor that is not quite in balance. It gives the vibration, the "
            "force that reaches the floor, and the peak when the machine runs up. Soft springs keep the force "
            "away from the floor at full speed."
        ),
        "formulas_latex": [
            r"\omega = \frac{2 \pi n}{60}, \quad \omega_n = \sqrt{\frac{K}{M}}, \quad f_n = \frac{\omega_n}{2 \pi}, \quad r = \frac{\omega}{\omega_n}",
            r"F_0 = m_r e \omega^2",
            r"u = \frac{m_r e}{M} r^2 D, \quad D = \frac{1}{\sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
            r"T = D \sqrt{1 + (2 \zeta r)^2}, \quad F_T = T F_0",
            r"\tan \theta = \frac{2 \zeta r}{1 - r^2}",
            r"u_h = \frac{m_r e}{M}, \quad u_p = \frac{u_h}{2 \zeta \sqrt{1 - \zeta^2}}",
            r"n_p = \frac{60 f_n}{\sqrt{1 - 2 \zeta^2}}",
        ],
    },
    "mechanical/C-8201": {
        "group": "foundation-machines",
        "slug": "c-8201-frame-analysis-waiver",
        "featured_case": "C-8201-V1",
        "guidance": (
            "Use this for a machine that stands on a table of concrete with columns. Small sets need no "
            "vibration analysis if the table is heavy enough. The result tells you whether that holds and "
            "gives simple loads for the strength of the frame."
        ),
        "formulas_latex": [
            r"n = 3000\ \mathrm{r/min},\quad P \le 125\,\mathrm{MW},\quad G_i \ge 6\,G_{gi}\ \text{(middle)},\quad G_i \ge 10\,G_{gi}\ \text{(edge)}",
            r"P \le 25\,\mathrm{MW}:\quad F_{zi} = 10\,G_{gi},\quad F_x = 2\sum G_{gi}",
            r"25\,\mathrm{MW} < P \le 125\,\mathrm{MW}:\quad F_{zi} = 6\,G_{gi},\quad F_x = \sum G_{gi}",
            r"F_v < 20\,\mathrm{kN}\ \text{(compressor)}",
            r"h_{s1} = \max\left(\frac{L_s}{12},\ h_c,\ h_t\right)",
            r"b_{c1} = \max\left(\frac{H_c}{10},\ 0.45\,\mathrm{m}\right)",
            r"h_{t1} = \max\left(\frac{l_t}{5},\ 0.8\,\mathrm{m}\right)",
        ],
    },
    "mechanical/C-8202": {
        "group": "foundation-machines",
        "slug": "c-8202-rotor-force-sum",
        "featured_case": "C-8202-V1",
        "guidance": (
            "Use this to find the shaking force of a rotor while it speeds up. It also adds the effects of "
            "several rotors at one point. Rotors do not swing together, so their effects add up to less than "
            "the plain sum."
        ),
        "formulas_latex": [
            r"F_{0i} = F_{gi}\left(\frac{n_0}{n}\right)^2",
            r"u_i = \sqrt{\sum u_{ik}^2}",
            r"v = \sqrt{\sum v_i^2}",
            r"S_i = \sqrt{\sum S_{ik}^2}",
        ],
    },
    "mechanical/C-8203": {
        "group": "foundation-machines",
        "slug": "c-8203-turbine-cross-frame",
        "featured_case": "C-8203-V1",
        "guidance": (
            "Use this for one cross frame of a turbine foundation. The frame is replaced by two weights on "
            "two springs, so you get a quick answer by hand. The result gives the natural frequencies and how "
            "much the beam shakes."
        ),
        "formulas_latex": [
            r"\delta = \frac{h_p\,I_b}{l_f\,I_c}",
            r"K_1 = \frac{1}{\dfrac{l_f^3}{96\,E_c I_b}\cdot\dfrac{1 + 2\delta}{2 + \delta} + \dfrac{3\,l_f}{5\,E_c A_b}},\quad K_2 = \frac{2\,E_c A_c}{h_p}",
            r"m_1 = m_m + 0.5\,m_b,\quad m_2 = m_N + 0.5\,(m_c + m_b)",
            r"\omega_{n1,2}^2 = \frac{1}{2}\left(\frac{K_1}{m_1} + \frac{K_1 + K_2}{m_2} \mp \sqrt{\left(\frac{K_1}{m_1} + \frac{K_1 + K_2}{m_2}\right)^2 - \frac{4\,K_1 K_2}{m_1 m_2}}\right),\quad f = \frac{\omega_n}{2\pi}",
            r"X_{2j} = \frac{K_1 - m_1\,\omega_{nj}^2}{K_1}",
            r"u_{1j} = \alpha_p\,\beta_j\,\eta_{max}\,\frac{\sqrt{m_{g1}^2 + (m_{g2}\,X_{2j})^2}}{m_1 + m_2\,X_{2j}^2},\quad u_{2j} = u_{1j}\,|X_{2j}|,\quad \eta_{max} = 8",
            r"\alpha_p = 0.02\,\mathrm{mm}\ (3000\ \mathrm{r/min}),\quad 0.064\,\mathrm{mm}\ (1500\ \mathrm{r/min})",
            r"\beta_1 = \beta_2 = 1.30\ \text{(edge)},\quad \beta_1 = 1.00,\ \beta_2 = 0.70\ \text{(middle)}",
            r"\omega_{n2} \le 0.131\,n",
        ],
    },
    "mechanical/C-8204": {
        "group": "foundation-machines",
        "slug": "c-8204-turbine-equivalent-loads",
        "featured_case": "C-8204-V1",
        "guidance": (
            "Use this to check the strength of the beams and columns below a turbine. Static loads stand for "
            "the shaking, so a normal frame program can do the rest. The result gives the loads up and down, "
            "across and along the shaft."
        ),
        "formulas_latex": [
            r"F_{z0} = 8\,F_{gi}\left(\frac{\omega_{n1}}{\omega}\right)^2\eta_{max},\quad \eta_{max} = 8,\quad \omega_{n1} = 2\pi f_{n1},\quad \omega = \frac{2\pi n}{60}",
            r"F_{zi} = \max(F_{z0},\ 4\,G_{gi})",
            r"F_x = \max\left(\xi_x\,\frac{\sum G_g}{G_t}\sum K_x,\ \sum G_g\right),\quad F_{xj} = F_x\,\frac{K_{xj}}{\sum K_x}",
            r"F_y = \max\left(\xi_y\,\frac{\sum G_g}{G_t}\sum K_y,\ \sum G_g\right),\quad F_{yj} = F_y\,\frac{K_{yj}}{\sum K_y}",
            r"\xi_x = 12.8\cdot 10^{-4}\,\mathrm{m}\ (3000\ \mathrm{r/min}),\quad 40\cdot 10^{-4}\,\mathrm{m}\ (1500\ \mathrm{r/min}),\quad \xi_y = \frac{\xi_x}{2}",
            r"F_{zh} = F_{xh} = 0.8\,G_{ci},\quad F_{yh} = 0.4\,G_{ci}",
        ],
    },
    "mechanical/C-8206": {
        "group": "foundation-machines",
        "slug": "c-8206-frame-load-combinations",
        "featured_case": "C-8206-V1",
        "guidance": (
            "Use this to add up the moments in a beam or column below a large machine. The code asks for "
            "several cases: normal running, setting up the machine, a short circuit and an earthquake. The "
            "result gives the highest and the lowest moment to design for."
        ),
        "formulas_latex": [
            r"M = \gamma_G M_G + \gamma_m M_m + \gamma_a (M_a + M_T) + 1.5\,M_q + 1.5\,M_v",
            r"M = \gamma_G M_G + \gamma_m M_m + \gamma_e M_e",
            r"M = \gamma_G M_G + \gamma_m M_m + \gamma_a (M_a + M_T) + 1.5\,M_q + 0.25\cdot 1.5\,M_v + 1.0\,M_k",
            r"M = \gamma_G M_G + \gamma_m M_m + \gamma_a (M_a + M_T) + 1.5\,M_q + 0.25\cdot 1.5\,M_v + 1.3\,M_E",
            r"\gamma_G = \gamma_m = \gamma_a = 1.3\ (1.35),\quad \gamma_e = 1.5\ \text{(turbine)}",
            r"\gamma_G = 1.3,\quad \gamma_m = \gamma_a = 1.5,\quad \gamma_e = 1.4\ \text{(compressor)}",
            r"\gamma = 1.0\ \text{(weight that helps)},\quad \gamma = 0\ \text{(other loads that help)}",
            r"M_0 = \frac{70\,P}{n},\quad F_0 = \frac{2\,M_0}{l},\quad F_a = 100\,A_t",
        ],
    },
    "mechanical/C-8207": {
        "group": "foundation-machines",
        "slug": "c-8207-motor-frame-foundation",
        "featured_case": "C-8207-V1",
        "guidance": (
            "Use this for a large motor on a slab with several cross frames. The motor pushes the slab "
            "sideways, so it moves and turns. The result gives how far a point on the slab moves."
        ),
        "formulas_latex": [
            r"\delta = \frac{h\,I_b}{0.9\,s\,I_c}",
            r"K_{xj} = \frac{12\,E_c\,I_c}{h^3}\cdot\frac{1 + 6\,\delta}{2 + 3\,\delta}",
            r"K_{sx} = \frac{1}{\frac{1}{K_x} + \frac{h_4^2}{K_\varphi} + \frac{1}{\sum K_{xj}}},\quad K_{s\psi} = \sum K_{xj}\,l_0^2",
            r"m_e = m_m + m_s + 0.3\,m_c,\quad J_w = 0.1\,m_e\,l_d^2",
            r"\omega_x = \sqrt{\frac{K_{sx}}{m_e}},\quad \omega_\psi = \sqrt{\frac{K_{s\psi}}{J_w}},\quad \omega = \frac{2\,\pi\,n}{60}",
            r"u_x = \frac{F_v}{K_{sx}\,\sqrt{\left(1 - \frac{\omega^2}{\omega_x^2}\right)^2 + \frac{\omega^2}{64\,\omega_x^2}}}",
            r"u_\psi = \frac{F_v\,l_\psi}{2\,K_{s\psi}\,\sqrt{\left(1 - \frac{\omega^2}{\omega_\psi^2}\right)^2 + \frac{\omega^2}{64\,\omega_\psi^2}}}",
            r"u = u_x + u_\psi\,l_\psi",
        ],
    },
    "mechanical/C-8208": {
        "group": "foundation-machines",
        "slug": "c-8208-turbine-generator-forces",
        "featured_case": "C-8208-V1",
        "guidance": (
            "Use this for a foundation below a turbine and its generator. A rotor is never in perfect balance "
            "and shakes the deck. The result gives this force and the twist from a short circuit."
        ),
        "formulas_latex": [
            r"e = \frac{G_d}{\omega}",
            r"F_u = m_r\,e\,\omega^2",
            r"F_d = k_f\,F_u",
            r"M(t) = T_n\left(10\,e^{-t/0.4}\sin\omega_e t - 5\,e^{-t/0.4}\sin 2\omega_e t + e^{-t/0.15}\right)",
            r"r_n < 0.8 \quad\text{or}\quad r_n > 1.2",
        ],
    },
    "mechanical/C-8209": {
        "group": "foundation-machines",
        "slug": "c-8209-turbine-frame-sizes",
        "featured_case": "C-8209-V1",
        "guidance": (
            "Use this for the first sketch of a frame that carries a turbine. Rules from long practice give "
            "the sizes of beams, columns and base. The result shows which part is outside the rules."
        ),
        "formulas_latex": [
            r"f_i = \frac{\beta_i^2}{2\pi\,H_c^2}\sqrt{\frac{E_d\,I_c}{\rho_c\,A_c}},\quad \beta_1 = 4.730,\ \beta_2 = 7.853",
            r"\text{IS 2974, on soil: } t_{min} = 0.07\,L_m^{4/3}",
            r"\text{GB 50040: } t_{min} = \max\left(\frac{L_t}{12},\ h_c,\ h_g\right)",
            r"r_s = \frac{b_m\,t_m^3 / L_m}{b_c\,h_c^3 / H_c}",
            r"\text{GB 50040: } b_{min} = \max\left(\frac{H_c}{10},\ 0.45\ \text{m}\right)",
        ],
    },
    "mechanical/C-8301": {
        "group": "foundation-machines",
        "slug": "c-8301-hammer-foundation-vibration",
        "featured_case": "C-8301-V1",
        "guidance": (
            "Use this for the block below a forging hammer. Each blow kicks the block down, and it swings "
            "back on the soil. The result gives how far and how hard it moves, to compare with the limits."
        ),
        "formulas_latex": [
            r"v_0 = 0.9\sqrt{2\,g\,H}",
            r"v_0 = 0.65\sqrt{2\,g\,H\,\frac{P_0 A_0 + G_0}{G_0}}",
            r"v_0 = \sqrt{\frac{2.2\,g\,E_1}{G_0}}",
            r"u_z = \eta_\mu\,\frac{\psi_e\,v_0\,G_0}{\sqrt{K_z\,G}}",
            r"u_{ez} = u_z\left(1 + 3\,\frac{e_h}{b_h}\right)",
            r"\omega_{nz} = \eta_\lambda\sqrt{\frac{K_z\,g}{G}},\quad f_{nz} = \frac{\omega_{nz}}{2\pi},\quad a_z = u_{ez}\,\omega_{nz}^2",
            r"\eta_\mu = 0.6,\ \eta_\lambda = 1.6\ \text{(natural ground)};\quad \eta_\mu = \eta_\lambda = 1\ \text{(piles)}",
            r"\psi_e = 0.5,\ 0.35,\ 0.4\ \mathrm{s/m^{1/2}}",
        ],
    },
    "mechanical/C-8302": {
        "group": "foundation-machines",
        "slug": "c-8302-hammer-anvil-pad",
        "featured_case": "C-8302-V1",
        "guidance": (
            "Use this for the timber or rubber pad between the anvil and the concrete. The pad softens the "
            "blow, but a pad that is too thin gets crushed. The result gives the thickness and how much the "
            "anvil moves."
        ),
        "formulas_latex": [
            r"v_0 = 0.9\sqrt{2\,g\,H}",
            r"v_0 = 0.65\sqrt{2\,g\,H\,\frac{P_0 A_0 + G_0}{G_0}}",
            r"v_0 = \sqrt{\frac{2.2\,g\,E_1}{G_0}}",
            r"d_0 = \frac{\psi_e^2\,G_0^2\,v_0^2\,E}{f_c^2\,G_h\,A_1}",
            r"d_{min} = \max(d_0,\ d_t)",
            r"u_{z1} = \psi_e\,G_0\,v_0\sqrt{\frac{d_u}{E\,G_h\,A_1}}",
            r"\sigma_p = \frac{E\,u_{z1}}{d_u}",
            r"\psi_e = 0.5,\ 0.35,\ 0.4\ \mathrm{s/m^{1/2}}",
        ],
    },
    "mechanical/C-8303": {
        "group": "foundation-machines",
        "slug": "c-8303-drop-weight-pit",
        "featured_case": "C-8303-V1",
        "guidance": (
            "Use this for a pit where a heavy ball falls on scrap iron. The result gives how far the "
            "foundation moves and how hard it shakes. Compare both with the limits for the soil."
        ),
        "formulas_latex": [
            r"u_z = 1.4\,G_0\,\sqrt{\frac{H}{G\,K_z}}",
            r"\omega_{nz} = \sqrt{\frac{K_z\,g}{G}},\quad f_{nz} = \frac{\omega_{nz}}{2\,\pi}",
            r"a = u_z\,\omega_{nz}^2",
            r"\eta = \max\left(\frac{u_z}{2.5\,\text{mm}},\ \frac{a}{a_a}\right)",
            r"E_0 = G_0\,H,\quad h_f = 1.0\,\text{m up to 1200 kJ, else } 1.5\,\text{m}",
        ],
    },
    "mechanical/C-8304": {
        "group": "foundation-machines",
        "slug": "c-8304-shock-factor",
        "featured_case": "C-8304-V1",
        "guidance": (
            "Use this for a machine foundation that takes a short, single push. A short push can move it more "
            "or less than the same force at rest. The result gives that factor."
        ),
        "formulas_latex": [
            r"r_t = \frac{t_0}{T_n}",
            r"\ddot{x} + 2\,\zeta\,\omega\,\dot{x} + \omega^2\,x = \omega^2\,f(t),\quad \omega = \frac{2\,\pi}{T_n}",
            r"\eta_{max} = \max |x|,\quad \eta_f = \max |x| \text{ for } t \ge t_0",
            r"P_e = \eta_{max}\,P,\quad u_{max} = \frac{P_e}{K}",
        ],
    },
    "mechanical/C-8305": {
        "group": "foundation-machines",
        "slug": "c-8305-hammer-two-mass",
        "featured_case": "C-8305-V1",
        "guidance": (
            "Use this for a hammer foundation that you design to the Indian code. Anvil and block move "
            "against each other, because a soft pad lies between them. The result gives both movements and "
            "the pressure on pad and soil."
        ),
        "formulas_latex": [
            r"V_t = \sqrt{2\,g\,h},\quad V_t = 0.65\sqrt{2\,g\,h\,\frac{m_t\,g + p\,A_p}{m_t\,g}}\ \text{(double acting)}",
            r"V_1 = V_t\,\frac{1 + e}{1 + m_a/m_t}",
            r"k_1 = \frac{E_1\,A_a}{t_1}",
            r"k_s = C_u\,A_b\quad\text{or}\quad k_s = 7.6\,G\,r,\quad r = \sqrt{\frac{A_b}{\pi}}",
            r"k_2 = k_s,\quad k_2 = \frac{k_p\,k_s}{k_p + k_s}",
            r"\omega_a^2 = \frac{k_1}{m_a},\quad \omega_b^2 = \frac{k_2}{m_a + m_b},\quad \beta = \frac{m_a}{m_b}",
            r"\omega^4 - (\omega_a^2 + \omega_b^2)(1 + \beta)\,\omega^2 + (1 + \beta)\,\omega_a^2\,\omega_b^2 = 0,\quad f = \frac{\omega}{2\pi}",
            r"a_a = \frac{|\omega_a^2 - \omega_1^2|}{(\omega_1^2 - \omega_2^2)\,\omega_2}\,V_1",
            r"a_b = \frac{|(\omega_a^2 - \omega_2^2)(\omega_a^2 - \omega_1^2)|}{\omega_a^2\,(\omega_1^2 - \omega_2^2)\,\omega_2}\,V_1",
            r"a_{a2} = a_a + \frac{|\omega_a^2 - \omega_2^2|}{(\omega_1^2 - \omega_2^2)\,\omega_1}\,V_1,\quad a_{b2} = a_b\left(1 + \frac{\omega_2}{\omega_1}\right)",
            r"\delta_1 = \frac{m_a\,g}{k_1} + \frac{V_1}{\omega_a},\quad \sigma_1 = \frac{k_1\,\delta_1}{A_a}",
            r"\sigma_2 = \frac{1}{A_b}\left(g\,(m_a + m_b) + k_2\,\frac{V_1\,(1 + e)}{(1 + m_b/m_a)\,\omega_b}\right)",
            r"\delta_s = \frac{V_t\,(1 + e)}{(1 + (m_a + m_b)/m_t)\,\omega_b}",
        ],
    },
    "mechanical/C-8306": {
        "group": "foundation-machines",
        "slug": "c-8306-impact-machine-foundation",
        "featured_case": "C-8306-V1",
        "guidance": (
            "Use this for a machine that strikes, such as a press. Each blow makes its block move and pushes "
            "on the soil. The result gives the movement and the force for the design."
        ),
        "formulas_latex": [
            r"T = 2\,\pi\,\sqrt{\frac{m}{k}},\quad T_1 = \frac{60}{n_m}",
            r"I = \frac{W_0}{g}\,v_0",
            r"\text{repeated blows: } A_z = \frac{I}{2\,\sqrt{k\,m}\,\left|\sin\left(\pi\,\frac{T_1}{T}\right)\right|},\quad F_d = \xi\,k\,A_z",
            r"\text{one blow: } \eta = \text{largest value of the response of a mass on a spring to the pulse}",
            r"A_z = \frac{\eta\,P_d}{k},\quad F_d = \xi\,\eta\,P_d",
            r"\text{press on columns: } \eta = \frac{V}{\sqrt{g\,\delta}},\quad V = 2\,\pi\,\frac{n_m}{60}\,S,\quad \delta = \frac{W\,h}{E\,A}",
            r"p = \frac{G + F_d}{A_b}",
        ],
    },
    "mechanical/C-8307": {
        "group": "foundation-machines",
        "slug": "c-8307-forging-press-vibration",
        "featured_case": "C-8307-V1",
        "guidance": (
            "Use this for the foundation of a press that forges or stamps metal. It covers the start of the "
            "press, the stroke, and presses with a screw. The result gives how far the foundation moves and "
            "turns."
        ),
        "formulas_latex": [
            r"u_z = \frac{0.6\,F_{vz}}{K_z}\,\eta_z,\quad \omega_z^2 = \frac{K_z}{m},\quad f = \frac{\omega}{2\,\pi}",
            r"\omega_x^2 = \frac{K_x}{m},\quad \omega_\varphi^2 = \frac{K_\varphi + K_x\,h_2^2}{J_\varphi}",
            r"\omega_{1,2}^2 = \frac{1}{2}\left(\omega_x^2 + \omega_\varphi^2 \mp \sqrt{(\omega_x^2 - \omega_\varphi^2)^2 + \frac{4\,m\,h_2^2}{J_\varphi}\,\omega_x^4}\right)",
            r"\rho_1 = \frac{\omega_x^2\,h_2}{\omega_x^2 - \omega_1^2},\quad \rho_2 = \frac{\omega_x^2\,h_2}{\omega_2^2 - \omega_x^2}",
            r"M_1 = M_\varphi + F_{vx}\,(h_1 + h_0 + \rho_1) + F_{vz}\,e_x,\quad M_2 = M_\varphi + F_{vx}\,(h_1 + h_0 - \rho_2) + F_{vz}\,e_x",
            r"u_1 = \frac{0.9\,M_1\,\eta_1}{(J_\varphi + m\,\rho_1^2)\,\omega_1^2},\quad u_2 = \frac{0.9\,M_2\,\eta_2}{(J_\varphi + m\,\rho_2^2)\,\omega_2^2}",
            r"u_{ze} = u_z + (|u_1| + |u_2|)\,l_x,\quad u_{xe} = |u_1|\,(h_1 + \rho_1) + |u_2\,(h_1 - \rho_2)|",
            r"u_z = 1.2\,\frac{F_H}{K_z} \cdot \frac{\omega_z^2}{\omega_m^2 - \omega_z^2},\quad \omega_m^2 = \frac{K_1}{m_1} \text{ (forging)}",
            r"u_\psi = \frac{0.6\,M_\psi\,\eta_\psi}{K_\psi},\quad \omega_\psi^2 = \frac{K_\psi}{J_\psi},\quad u_c = u_\psi\,l_x \text{ (screw)}",
        ],
    },
    "mechanical/C-8401": {
        "group": "foundation-machines",
        "slug": "c-8401-crusher-foundation",
        "featured_case": "C-8401-V1",
        "guidance": (
            "Use this for a machine that breaks stone. The result gives the pressure on the soil. It also "
            "gives the least sizes of the walls and slabs below the machine."
        ),
        "formulas_latex": [
            r"p_k = \frac{G_k + k_v\,F_v}{A}",
            r"t_w = \max\left(0.4\ \text{m},\ \frac{h_w}{6}\right) \text{ along the force},\quad \max\left(0.5\ \text{m},\ \frac{h_w}{4}\right) \text{ across it}",
            r"t_s = \max\left(0.5\ \text{m},\ \frac{l_s}{6}\right)",
            r"t_r = \max(0.6\ \text{m},\ t_w) \text{, and 0.8 m or more for several crushers}",
            r"l_c = 2.5\,t_r",
        ],
    },
    "mechanical/C-8402": {
        "group": "foundation-machines",
        "slug": "c-8402-mill-foundation",
        "featured_case": "C-8402-V1",
        "guidance": (
            "Use this for a mill that grinds with steel balls. The balls lift to one side and push the "
            "foundation sideways. The result gives the pressure on the soil at both edges."
        ),
        "formulas_latex": [
            r"P_x = 0.15\,W_r",
            r"M_k = P_x\,h_r + M_0",
            r"p_{max},\ p_{min} = \frac{G_k}{b\,l} \pm \frac{6\,M_k}{l\,b^2} \text{ as long as } e = \frac{M_k}{G_k} \le \frac{b}{6}",
            r"p_{max} = \frac{2\,G_k}{3\,l\left(\frac{b}{2} - e\right)} \text{ if } e > \frac{b}{6}",
            r"\eta = \max\left(\frac{p_k}{f},\ \frac{p_{max}}{1.2\,f}\right),\quad f = \alpha_f\,f_a",
        ],
    },
    "mechanical/C-8403": {
        "group": "foundation-machines",
        "slug": "c-8403-shaking-table-foundation",
        "featured_case": "C-8403-V1",
        "guidance": (
            "Use this for the block below a table that shakes things for a test. The block must be much "
            "heavier than the force of the table. The result gives the weight and the thickness that you "
            "need."
        ),
        "formulas_latex": [
            r"G = \gamma_c\,a\,b\,h",
            r"G_{min} = 10\,F_v \text{ (hydraulic, vertical)},\ 15\,F_v \text{ (hydraulic, several directions)},\ 3.5\,F_v \text{ (electrodynamic)}",
            r"h_{min} = \max\left(2.0\ \text{m or}\ 1.0\ \text{m},\ \frac{G_{min}}{\gamma_c\,a\,b}\right)",
            r"r_s = \frac{\max(a, b)}{\min(a, b)},\quad r_h = \frac{h}{\min(a, b)},\quad P_v = \beta_d\,F_v",
        ],
    },
    "mechanical/C-8404": {
        "group": "foundation-machines",
        "slug": "c-8404-machine-tool-foundation",
        "featured_case": "C-8404-V1",
        "guidance": (
            "Use this for the concrete block below a lathe, a mill, a drill or another machine tool. The size "
            "of the machine sets the thickness. The result gives the thickness and the steel that the "
            "standard asks for."
        ),
        "formulas_latex": [
            r"t = 0.3 + 0.070\,L \text{ (horizontal lathe)},\quad t = 0.5 + 0.150\,h \text{ (vertical lathe)}",
            r"t = 0.2 + 0.150\,L \text{ (mill)},\quad t = 0.3 + 0.075\,L \text{ (gantry mill)},\quad t = 0.3 + 0.150\,h \text{ (slotting machine)}",
            r"t = 0.3 + 0.070\,L \text{ (gantry planer)},\quad t = 0.6 \text{ to } 1.0 \text{ (shaper)}",
            r"t = 0.3 + 0.080\,L \text{ (internal, centerless, surface)},\quad t = 0.4 + 0.080\,L \text{ (guideway)},\quad t = 0.4 + 0.100\,L \text{ (thread, gear, precision)}",
            r"t = 0.2 + 0.130\,h \text{ (radial drill)},\quad t = 0.3 + 0.050\,L \text{ (deep hole drill)},\quad t = 0.3 \text{ to } 0.6 \text{ (column drill)}",
            r"t = 0.5 + 0.150\,L \text{ (jig borer)},\quad t = 0.3 + 0.120\,L \text{ (horizontal, floor borer)}",
            r"t = 0.3 + 0.050\,L \text{ (broaching)},\quad t = 0.3 + 0.150\,L \text{ (gear cutting)}",
            r"G_b = 25\,l_b\,b_b\,t,\quad p = \frac{G_m + G_w + G_b}{l_b\,b_b},\quad P_v = 2\,(G_m + G_w)",
        ],
    },
    "mechanical/C-8405": {
        "group": "foundation-machines",
        "slug": "c-8405-pump-fan-foundation",
        "featured_case": "C-8405-V1",
        "guidance": (
            "Use this for the simple block below a pump or a fan. A heavy block in the right place is mostly "
            "enough. Give the stiffness of the soil as well and you also see how much the block shakes."
        ),
        "formulas_latex": [
            r"m_f = \rho_c a b h, \quad r_m = \frac{m_f}{m_m}, \quad \eta_m = \frac{2.5}{r_m}",
            r"p = \frac{g (m_f + m_m)}{a b}, \quad \eta_p = \frac{p}{0.8 f_a}",
            r"\varepsilon = \max \left( \frac{x_m}{a}, \frac{y_m}{b} \right) \frac{m_m}{m_f + m_m}, \quad \eta_\varepsilon = \frac{\varepsilon}{5 \% }",
            r"f_n = \frac{1}{2 \pi} \sqrt{\frac{C_z a b}{m_f + m_m}}, \quad r = \frac{n}{60 f_n}",
            r"u = \frac{F_v}{C_z a b} \cdot \frac{1}{\sqrt{(1 - r^2)^2 + 4 \zeta_z^2 r^2}}, \quad \eta_u = \frac{u}{u_a}",
            r"\eta = \max(\eta_m, \eta_p, \eta_\varepsilon, \eta_u)",
        ],
    },
    "mechanical/C-8501": {
        "group": "foundation-machines",
        "slug": "c-8501-ground-vibration-decay",
        "featured_case": "C-8501-V1",
        "guidance": (
            "Use this to see how much of the vibration of a machine reaches a building or a sensitive device. "
            "The waves fade with distance. You can also ask for the distance at which the vibration falls "
            "below a limit."
        ),
        "formulas_latex": [
            r"r_0 = \mu_1\sqrt{\frac{A}{\pi}}",
            r"\mu_1 = 1.00,\ 0.96,\ 0.92,\ 0.88,\ 0.80\quad (A \le 10,\ 12,\ 14,\ 16,\ \ge 20\,\mathrm{m^2})",
            r"u_r = u_0\left(\frac{r_0}{r}\,\xi_0 + \sqrt{\frac{r_0}{r}}\,(1 - \xi_0)\right)e^{-f_0\,\alpha_0\,(r - r_0)}",
            r"v_r = 2\pi f_0\,u_r",
        ],
    },
    "mechanical/C-8502": {
        "group": "foundation-machines",
        "slug": "c-8502-inertia-block",
        "featured_case": "C-8502-V1",
        "guidance": (
            "Use this for a fan, pump or generator on springs. A heavy concrete block below the machine keeps "
            "it calm. The result says how heavy the block must be and how stiff the springs are."
        ),
        "formulas_latex": [
            r"\omega = 2 \pi n, \quad \omega_n = \frac{\omega}{r}, \quad f_n = \frac{\omega_n}{2 \pi}",
            r"A = \frac{F_0 r^2}{(m_m + m_i) \omega^2 \sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}",
            r"m_n = \frac{F_0 r^2}{A_0 \omega^2 \sqrt{(1 - r^2)^2 + (2 \zeta r)^2}} - m_m \ge 0",
            r"m_i = \max(m_n, \kappa m_m) \text{, or } m_b \text{ when given}",
            r"K = (m_m + m_i) \omega_n^2, \quad k_s = \frac{K}{n_s}, \quad \delta_s = \frac{g}{\omega_n^2}",
            r"T = \frac{\sqrt{1 + (2 \zeta r)^2}}{\sqrt{(1 - r^2)^2 + (2 \zeta r)^2}}, \quad F_T = T F_0",
        ],
    },
    "mechanical/C-8503": {
        "group": "foundation-machines",
        "slug": "c-8503-isolation-trench",
        "featured_case": "C-8503-V1",
        "guidance": (
            "Use this for an open trench that stops shaking in the ground. A slow shake has long waves and "
            "needs a deep trench. The result gives the least depth."
        ),
        "formulas_latex": [
            r"v_s = \sqrt{\frac{G}{\rho}}",
            r"L = \frac{v_s}{f}",
            r"H_{min} = 0.6\,L",
            r"f_{min} = \frac{0.6\,v_s}{H}",
        ],
    },
    "mechanical/C-8504": {
        "group": "foundation-machines",
        "slug": "c-8504-pile-driving-vibration",
        "featured_case": "C-8504-V1",
        "guidance": (
            "Use this before you drive piles near a house. The blows shake the ground and can make sand sink. "
            "The result gives the shaking at the house and how far away the piles must stay."
        ),
        "formulas_latex": [
            r"r = \sqrt{x^2 + y^2}",
            r"v_{res} = k_p\,\frac{\sqrt{W_e}}{r^{1.3}},\quad W_e \text{ in J},\ r \text{ in m},\ v_{res} \text{ in mm/s}",
            r"S_{max} = \alpha\,(D + 6\,b)",
            r"S_{avg} = \frac{\alpha\,(D + 3\,b)}{3}",
            r"R_s = 3\,b + \frac{D}{2}",
        ],
    },
    "mechanical/C-8603": {
        "group": "foundation-equipment",
        "slug": "c-8603-bundle-pulling-piers",
        "featured_case": "C-8603-V1",
        "guidance": (
            "Use this for the piers of a heat exchanger. For cleaning, a crew pulls the tube bundle out, and "
            "the shell must hold against this pull. The pull also presses one pier down and lifts the other."
        ),
        "formulas_latex": [
            r"F_{bk} = k_b G_{bk}",
            r"\Delta N = \frac{F_{bk} h_c}{L}",
            r"N_{f1} = s_f G + \Delta N, \quad N_{f2} = s_f G - \Delta N",
            r"N_{s1} = (1 - s_f) G + \Delta N, \quad N_{s2} = (1 - s_f) G - \Delta N",
            r"V_k = F_{bk}, \quad M_k = F_{bk} H",
            r"V_d = \gamma_Q V_k, \quad M_d = \gamma_Q M_k",
        ],
    },
    "mechanical/C-8604": {
        "group": "foundation-equipment",
        "slug": "c-8604-pipe-rack-footing",
        "featured_case": "C-8604-V1",
        "guidance": (
            "Use this for the footing below a column of a pipe rack. It goes through operation, shutdown and "
            "water test with wind from both sides. Without a size it finds the smallest footing that passes."
        ),
        "formulas_latex": [
            r"\text{operation: } N = G_k + O_k + \psi_Q Q_k \pm \psi_W N_W",
            r"\text{shutdown: } N = G_k + \psi_Q Q_k \pm \psi_W N_W",
            r"\text{water test: } N = G_k + T_k + \psi_Q Q_k \pm s_w \psi_W N_W",
            r"(\psi_W, \psi_Q) = (1.0, 0.7), (1.0, 0) \text{ and } (0.6, 1.0)",
            r"V = V_O + \psi_W V_W, \quad M = M_O + \psi_W M_W + V d",
            r"p_k = \frac{N + G_f}{b l} \le f_a, \quad p_{max} \le 1.2 f_a, \quad G_f = \gamma_G b l d",
            r"K_s = \frac{\mu (N + G_f)}{V} \ge 1.3, \quad K_o = \frac{(N + G_f) b}{2 M} \ge 1.5",
        ],
    },
    "mechanical/C-8606": {
        "group": "foundation-equipment",
        "slug": "c-8606-leg-on-slab",
        "featured_case": "C-8606-V1",
        "guidance": (
            "Use this when a tank, vessel or rack stands with its legs on a plain ground slab. The slab bends "
            "under each leg and the soil holds it like a bed of springs. You see if the slab can carry the "
            "leg without its own footing."
        ),
        "formulas_latex": [
            r"L_s = \left[ \frac{E_c h^3}{12 (1 - \nu^2) k_s} \right]^{1/4}, \quad \alpha = \frac{a}{L_s}, \quad a \text{ the radius of the plate}",
            r"m_0 = \frac{(1 + \nu) P \operatorname{kei}'(\alpha)}{2 \pi \alpha}",
            r"p_s = q [1 + \alpha \operatorname{ker}'(\alpha)], \quad w_0 = \frac{p_s}{k_s}",
            r"m_n = \frac{n P}{2 \pi} \max \left( \operatorname{kei}'' + \nu \frac{\operatorname{kei}'}{x}, \frac{\operatorname{kei}'}{x} + \nu \operatorname{kei}'' \right), \quad x = \frac{s}{L_s}",
            r"m_d = m_0 + m_n \le m_R = \frac{\gamma f_{ct} h^2}{6}, \quad f_{ct} = 0.55 f_t",
            r"\gamma = 1.55 \left( 0.7 + \frac{120 \text{ mm}}{h} \right), \quad h \text{ from 400 to 1600 mm}",
            r"F_R = 0.7 f_{ct} \pi (2 a + h) h",
        ],
    },
    "mechanical/C-8701": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8701-anchor-bolt-layout",
        "featured_case": "C-8701-V1",
        "guidance": (
            "Use this to place the bolts that hold a machine on its foundation. The rules say how deep a bolt "
            "goes, how far it stays from the edge and how much concrete lies below it. You can also check a "
            "drawing."
        ),
        "formulas_latex": [
            r"l_{min} = 25 d \text{ (types 1 and 2), } 20 d \text{ (type 3)}",
            r"c_{min} = \max(5 d, 150 \text{ mm}) \text{, with a pocket also } \frac{a_p}{2} + 100 \text{ mm}",
            r"h_{min} = \max(l_{min}, l) + 50 \text{ mm (cast in)}, \quad h_p + 100 \text{ mm (pocket)}",
        ],
    },
    "mechanical/C-8703": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8703-anchor-group-tension",
        "featured_case": "C-8703-V1",
        "guidance": (
            "Use this when a steel plate is held to concrete by several anchors and the load also bends it. "
            "The result gives the pull in the worst anchor and in the whole group. You need these values to "
            "check the concrete."
        ),
        "formulas_latex": [
            r"M_c = M + N\,(y_N - y_c)",
            r"N_i = \frac{N}{n} + \frac{M_c\,(y_i - y_c)}{\sum (y_i - y_c)^2} \quad \text{if no } N_i < 0",
            r"N_i = \frac{(N\,L + M)\,y_i'}{\sum y_i'^2} \text{ otherwise},\quad L = y_N - y_{min},\quad y_i' = y_i - y_{min}",
            r"N_g = \sum N_i,\quad C = N_g - N",
            r"N_h = \max\left(N_i,\ 1.1\,\frac{N}{n}\right)",
            r"e_N = \left|\frac{\sum N_i\,y_i}{N_g} - \bar{y}\right| \text{ (pulled anchors)}",
        ],
    },
    "mechanical/C-8704": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8704-anchor-tension",
        "featured_case": "C-8704-V1",
        "guidance": (
            "Use this for anchors that you set into drilled holes in old concrete and that are pulled. The "
            "bolt can break, a cone of concrete can come out, the concrete can split, or the glue can fail. "
            "The weakest of these decides."
        ),
        "formulas_latex": [
            r"N_{Rds} = \frac{k f_{yk} A_s}{\gamma_{Rs}} \ge N_h, \quad N_h = \frac{1.1 N_g}{n} \text{ when not given}",
            r"N_{Rkc} = k_c \sqrt{f_{cu}} h_{ef}^{1.5} \frac{A_{cN}}{A_{0,cN}} \psi_s \psi_{re} \psi_{ec}, \quad A_{0,cN} = (3 h_{ef})^2",
            r"k_c = 7.0 \text{ cracked, 9.8 uncracked; } f_{cu} \text{ times 0.95 from 45 to 60 MPa}",
            r"\psi_s = 0.7 + \frac{0.3 c}{1.5 h_{ef}} \le 1, \quad \psi_{re} = 0.5 + \frac{h_{ef}}{200} \le 1, \quad \psi_{ec} = \frac{1}{1 + 2 e / (3 h_{ef})}",
            r"N_{Rdc} = \frac{k N_{Rkc}}{\gamma_{Rc}} \ge N_g",
            r"\text{splitting: } N_{Rkc} \text{ with } 2 c_{crsp} \text{ for } 3 h_{ef} \text{, times } \left( \frac{h}{h_{min}} \right)^{2/3}",
            r"N_{Rkp} = \pi d h_{ef} \tau_{Rk} \frac{A_{pN}}{A_{0,pN}} \psi_s \psi_g \psi_{ec} \psi_{re}, \quad s_{crNp} = 20 d \sqrt{\frac{\tau_{ucr}}{7.5}} \le 3 h_{ef}",
            r"N_l \le \frac{0.55 \pi d h_{ef} \tau_{Rk}}{\gamma_{Rp}}",
        ],
    },
    "mechanical/C-8705": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8705-anchor-shear",
        "featured_case": "C-8705-V1",
        "guidance": (
            "Use this for anchors in drilled holes that are pushed sideways. Near an edge a wedge of concrete "
            "can break off. The result also joins the shear with the tension from C-8704."
        ),
        "formulas_latex": [
            r"V_{Rks} = 0.5 f_{yk} A_s \text{, times 0.8 in a group with brittle steel}",
            r"V_{Rkm} = \frac{\alpha_M \cdot 1.2 W_{el} f_{yk} (1 - N_{sd} / N_{Rds})}{l_0}, \quad l_0 = l \text{, or } l + 0.5 d_{nom} \text{ not clamped}",
            r"V_{Rkc} = V_0 \frac{A_{cV}}{A_{0,cV}} \psi_s \psi_h \psi_\alpha \psi_{re} \psi_{ec}, \quad A_{0,cV} = 4.5 c_1^2",
            r"V_0 = k_v d_{nom}^\alpha l_f^\beta \sqrt{f_{cu}} c_1^{1.5}, \quad k_v = 1.35 \text{ cracked, 1.9 uncracked}",
            r"\alpha = 0.1 \sqrt{\frac{l_f}{c_1}}, \quad \beta = 0.1 \left( \frac{d_{nom}}{c_1} \right)^{0.2}, \quad l_f = h_{ef} \le 8 d_{nom}",
            r"\psi_h = \sqrt{\frac{1.5 c_1}{h}} \ge 1, \quad \psi_\alpha = \frac{1}{\sqrt{\cos^2 \alpha_V + (\sin \alpha_V / 2.5)^2}}, \quad \psi_{ec} = \frac{1}{1 + 2 e_V / (3 c_1)}",
            r"V_{Rkcp} = k N_{Rkc}, \quad k = 1 \text{ below 60 mm, otherwise 2}",
            r"\left( \frac{N}{N_{Rds}} \right)^2 + \left( \frac{V}{V_{Rds}} \right)^2 \le 1, \quad \left( \frac{N}{N_{Rdc}} \right)^{1.5} + \left( \frac{V}{V_{Rdc}} \right)^{1.5} \le 1",
        ],
    },
    "mechanical/C-8706": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8706-post-installed-rebar",
        "featured_case": "C-8706-V1",
        "guidance": (
            "Use this to join new reinforced concrete to old concrete. You drill a hole, fill it with "
            "adhesive and push a bar in. The result is how deep the bar must go and how wide the hole is."
        ),
        "formulas_latex": [
            r"l_s = \frac{0.2 \alpha_{spt} d f_y}{f_{bd}}",
            r"l_d = \psi_{br} \psi_w \psi_{ae} l_s, \quad \psi_{br} = 1.5 \text{ cantilever, 1.15 splice, 1.0 other}",
            r"l_{min} = \max(0.3 l_s, 10 d, 100 \text{ mm}), \quad 0.6 l_s \text{ in compression, times 1.5 for a cantilever}",
            r"l_{req} = \max(l_d, l_{min}), \quad h_{min} = l_{req} + 2 D",
            r"N_{Rd} = \frac{f_y \pi d^2}{4}",
        ],
    },
    "mechanical/C-8707": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8707-anchor-seismic-check",
        "featured_case": "C-8707-V1",
        "guidance": (
            "Use this for anchors in an area with earthquakes. Steel stretches before it breaks, but concrete "
            "breaks at once. The result tells you whether the steel gives way first."
        ),
        "formulas_latex": [
            r"E_d = 1.2\,\frac{f_{stk}}{f_{yk}}\,N_{Rks}\,\frac{N_g}{N_h} \text{ (anchor steel; } N_g/N_h = 1 \text{ for one anchor)}",
            r"R_e = k_e\,N_{Rkm} \text{ (anchor steel)}",
            r"E_d = \eta_b\,R_L,\quad \eta_b = 1.0,\ 1.1,\ 1.2 \text{ for intensity 6, 7, 8 (attached member)}",
            r"R_e = \frac{k_e\,R_d}{\gamma_{RE}},\quad \gamma_{RE} = 1.0 \text{ (attached member)}",
            r"\eta = \frac{E_d}{R_e}",
            r"l_s = 8\,d",
        ],
    },
    "mechanical/C-8708": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8708-base-plate-grout",
        "featured_case": "C-8708-V1",
        "guidance": (
            "Use this to order the grout below a machine or a column. It fills the gap below the base plate "
            "and the pockets of the bolts. You can also check if the concrete below can carry the plate."
        ),
        "formulas_latex": [
            r"V_l = n_p (L + 2 m_g) (B + 2 m_g) t_g",
            r"V_p = n_k \left( a_p^2 - \frac{\pi d^2}{4} \right) h_p \text{, round: } \frac{\pi a_p^2}{4} \text{ for } a_p^2",
            r"V_n = V_l + V_p, \quad V_o = V_n (1 + w)",
            r"F_R = \omega \beta_l \cdot 0.85 f_c L B, \quad \omega = 1 \text{ even, 0.75 uneven}",
            r"\beta_l = \sqrt{\frac{(L + 2 b_r) (B + 2 b_r)}{L B}}, \quad b_r = \min(c, L, B)",
        ],
    },
    "mechanical/C-8709": {
        "group": "foundation-anchor-bolts",
        "slug": "c-8709-pocket-bars",
        "featured_case": "C-8709-V1",
        "guidance": (
            "Use this for the bars around a hole that is left in the concrete for a bolt or a steel key. The "
            "hole is filled with grout later. The result gives the ties, the upright bars and the hairpins."
        ),
        "formulas_latex": [
            r"\text{square: } \tau_b = \frac{N}{4\,a\,h},\quad \text{round: } \tau_b = \frac{N}{\pi\,a\,h}",
            r"\text{square: } T_1 = \frac{N\,\tan\theta}{8},\quad \text{round: } T_1 = \frac{N\,\tan\theta}{2\pi},\quad A_t = \frac{T_1}{f_y}",
            r"A_v = \frac{N}{f_y}",
            r"\sigma_k = \frac{V}{b_k\,(h_k - t_g)},\quad M_k = V\left(t_g + \frac{h_k - t_g}{2}\right)",
            r"T_h = V\left(1 + \frac{e}{z}\right),\quad e = d_h - \frac{h_k - t_g}{2} \ge 0,\quad A_h = \frac{T_h}{f_y}",
        ],
    },
    "mechanical/C-9002": {
        "group": "foundation-footings",
        "slug": "c-9002-tower-leg-piers",
        "featured_case": "C-9002-V1",
        "guidance": (
            "Use this for the short concrete columns below the legs of a steel tower. The legs push sideways "
            "and bend these columns. The result shows how much a beam between them, or a lean, takes away."
        ),
        "formulas_latex": [
            r"H_{e1} = H_1 + N_1\,s,\quad H_{e2} = H_2 - N_2\,s",
            r"M_{01} = H_{e1}\,h,\quad M_{02} = H_{e2}\,h,\quad M_i = M_{0i} \text{ without a beam}",
            r"H_s = \frac{H_{e1} - H_{e2}}{2},\quad H_a = \frac{H_{e1} + H_{e2}}{2}",
            r"H_s = \left(\frac{12\,I_p}{c^3} + \frac{2\,A_b}{l}\right) u - \frac{6\,I_p}{c^2}\,\theta,\quad c = h - t",
            r"H_s\,t + \frac{g\,l^2}{12} = -\frac{6\,I_p}{c^2}\,u + \left(\frac{4\,I_p}{c} + \frac{2\,I_b}{l}\right)\theta",
            r"H_a = \frac{12\,I_p}{c^3}\,u - \frac{6\,I_p}{c^2}\,\theta,\quad H_a\,t = -\frac{6\,I_p}{c^2}\,u + \left(\frac{4\,I_p}{c} + \frac{6\,I_b}{l}\right)\theta",
            r"M_1,\ M_2 = \text{sum and difference of both parts},\quad M = V\,c + M_t",
        ],
    },
    "mechanical/C-9004": {
        "group": "foundation-footings",
        "slug": "c-9004-tower-base-on-ground",
        "featured_case": "C-9004-V1",
        "guidance": (
            "Use this for a phone mast on a heavy concrete base that lies on the ground. The wind can push it "
            "along or lift one edge. The result shows if the base is heavy enough."
        ),
        "formulas_latex": [
            r"K_s = \frac{(N + G)\,\mu}{P_h}",
            r"e = \frac{M + P_h\,h}{N + G}",
            r"r_o = 1 - \frac{3\left(\frac{b}{2} - e\right)}{b},\quad 0 \text{ for } e \text{ below } \frac{b}{6}",
            r"G_{min} = \max\left(\frac{1.5\,P_h}{\mu},\ \frac{4\,(M + P_h\,h)}{b}\right) - N",
        ],
    },
    "mechanical/C-9005": {
        "group": "foundation-bearing",
        "slug": "c-9005-chimney-foundation",
        "featured_case": "C-9005-V1",
        "guidance": (
            "Use this for the round or ring foundation of a chimney. The result gives the pressure on the "
            "soil and tells you whether an edge would lift. For plain concrete it also gives the least "
            "height."
        ),
        "formulas_latex": [
            r"A = \pi\,(r_1^2 - r_4^2),\quad W = \frac{\pi\,(r_1^4 - r_4^4)}{4\,r_1}",
            r"p_k = \frac{N_k + G_k}{A} \le f_a",
            r"p_{kmax} = p_k + \frac{M_k}{W} \le 1.2\,f_a",
            r"p_{kmin} = p_k - \frac{M_k}{W} \ge 0 \text{ (slab)},\quad \frac{N_k}{A} - \frac{M_k}{W} \ge 0 \text{ (shell)}",
            r"h_1 = \frac{b_1}{0.8\,t_a}",
            r"h_2 = \frac{b_2}{t_a} \text{ (ring)},\quad \frac{D}{3\,t_a} \text{ (full circle)}",
            r"h_{min} = \max(h_1,\ h_2)",
        ],
    },
    "mechanical/C-9007": {
        "group": "foundation-footings",
        "slug": "c-9007-wind-turbine-stiffness",
        "featured_case": "C-9007-V1",
        "guidance": (
            "Use this to check that the foundation of a wind turbine is stiff enough. The maker gives the "
            "least stiffness, because a soft foundation changes how the tower swings. The result also gives "
            "the radius you would need."
        ),
        "formulas_latex": [
            r"G = k_G\,G_0",
            r"K_\varphi = \frac{8\,G\,R^3}{3\,(1 - \nu)}",
            r"K_h = \frac{32\,(1 - \nu)\,G\,R}{7 - 8\,\nu},\quad K_v = \frac{4\,G\,R}{1 - \nu}",
            r"G_n = \frac{3\,(1 - \nu)\,K_{min}}{8\,R^3},\quad R_n = \left(\frac{3\,(1 - \nu)\,K_{min}}{8\,G}\right)^{1/3}",
            r"\varphi = \frac{M}{K_\varphi},\quad u_h = \varphi\,H",
            r"K_1 = \frac{K_\varphi}{2},\quad K_2 = 2\,K_\varphi",
        ],
    },
    "mechanical/C-9008": {
        "group": "foundation-footings",
        "slug": "c-9008-tower-ring-footing",
        "featured_case": "C-9008-V1",
        "guidance": (
            "Use this for the ring of concrete below a cooling tower or a water tower. Wind and earthquakes "
            "press one side down and lift the other. The result gives the soil pressure and the pull in the "
            "ring."
        ),
        "formulas_latex": [
            r"N = 2\pi\,r_s\,q_0 + g_f\,\pi\,(r_2^2 - r_1^2),\quad M = \pi\,r_s^2\,q_1 + H\,h_f",
            r"p_{max},\ p_{min} = \frac{N}{A} \pm \frac{M}{W},\quad W = \frac{\pi\,(r_2^4 - r_1^4)}{4\,r_2}",
            r"\theta_0 \le 30^\circ",
            r"p_e = \frac{N}{A} + 0.5\,\frac{M}{W}",
            r"T = t_0\,r_s",
            r"M_r = q_0\,r_s\,(r_p - r_s) - t_0\,r_s\,z_t,\quad r_p = \frac{2\,(r_2^3 - r_1^3)}{3\,(r_2^2 - r_1^2)}",
        ],
    },
    "mechanical/C-9009": {
        "group": "foundation-equipment",
        "slug": "c-9009-tower-crane-foundation",
        "featured_case": "C-9009-V1",
        "guidance": (
            "Use this for the concrete base of a tower crane that stands on soil. The crane pulls to one side "
            "with its load, and in a storm the wind does. The base must be heavy and wide enough so that it "
            "does not tip."
        ),
        "formulas_latex": [
            r"G_k = A (h \gamma_c + q_c), \quad e = \frac{M_k + F_{vk} h}{F_k + G_k} \le \frac{b}{4}",
            r"p_k = \frac{F_k + G_k}{A} \le f_a, \quad p_{kmax} \le 1.2 f_a",
            r"p_{kmax} = p_k + \frac{M_k + F_{vk} h}{W} \text{ for } e \le \frac{b}{6} \text{ of a rectangle}",
            r"p_{kmax} = \frac{2 (F_k + G_k)}{3 l (b/2 - e)} \text{ for } e > \frac{b}{6}",
            r"p_c = p_k \left( 1 + \frac{6 e_d}{b} + \frac{6 e_d}{l} \right), \quad e_d = \frac{e}{\sqrt{2}}",
            r"p_c = \frac{F_k + G_k}{3 (b/2 - e_d) (l/2 - e_d)} \text{ when a part lifts off}",
            r"M_d = \gamma_F \cdot (\text{moment of the pressure} - \text{moment of } G_k / A) \text{ beyond the mast}",
        ],
    },
    "mechanical/C-9010": {
        "group": "foundation-pile-caps",
        "slug": "c-9010-tower-crane-piles",
        "featured_case": "C-9010-V1",
        "guidance": (
            "Use this when a tower crane stands on piles. The crane turns, so the result looks for the worst "
            "direction of its arm. It gives the largest load on a pile, the largest pull and the bending of "
            "the cap."
        ),
        "formulas_latex": [
            r"N_k = \frac{F_k + G_k}{n},\quad M_g = M_k + F_{vk}\,h",
            r"N_i = N_k + a_i\,M_{gx} + b_i\,M_{gy},\quad a_i = \frac{S_{yy}\,x_i - S_{xy}\,y_i}{S_{xx}\,S_{yy} - S_{xy}^2},\quad b_i = \frac{S_{xx}\,y_i - S_{xy}\,x_i}{S_{xx}\,S_{yy} - S_{xy}^2}",
            r"N_{kmax}, N_{kmin} = N_k \pm M_g\,\sqrt{a_i^2 + b_i^2}",
            r"N_{kmax} = N_k + \frac{M_g}{\sqrt{2}\,s} \text{ (four piles in a square with side } s\text{)}",
            r"\eta = \max\left(\frac{N_k}{R_a},\ \frac{N_{kmax}}{1.2\,R_a}\right)",
            r"M_d = \gamma_F \sum \left(N_i - \frac{G_k}{n}\right)\left(x_i - \frac{b_m}{2}\right)",
        ],
    },
    "mechanical/C-9011": {
        "group": "foundation-footings",
        "slug": "c-9011-antenna-tower-footings",
        "featured_case": "C-9011-V1",
        "guidance": (
            "Use this for a mast that carries a radar, a dish or a TV antenna and stands on three or four "
            "legs. The wind pulls on one leg and presses on another. The result shows if each footing holds."
        ),
        "formulas_latex": [
            r"P_c = \frac{V}{n} + \frac{M}{a_M},\quad P_t = \frac{M}{a_M} - \frac{V}{n}",
            r"a_M = \sqrt{2}\,a \text{ (4 legs)},\quad a_M = \frac{\sqrt{3}}{2}\,a \text{ (3 legs)}",
            r"R_t = W_c + \gamma\,(V_e - V_c) \ge F_{req}\,P_t",
            r"V_e = D\left(B^2 + 2\,B\,D\,\tan\alpha + \frac{4}{3}\,(D\,\tan\alpha)^2\right)",
            r"F_s = \frac{E_p + \mu\,N}{H_1} \ge 2,\quad E_p = \frac{1}{2}\,K_p\,\gamma\,B\left(D^2 - (D - t)^2\right)",
            r"q_m = \frac{P_c + W}{B^2} \le q_s,\quad q_e = q_m + \frac{6\,H_1\,D}{B^3} \le 1.25\,q_s",
        ],
    },
    "mechanical/C-9101": {
        "group": "foundation-stability",
        "slug": "c-9101-uplift-shear-method",
        "featured_case": "C-9101-V1",
        "guidance": (
            "Use this for the footing of a power line tower that the wind pulls up. It is for holes that are "
            "cut into firm soil, not for backfill. The result gives the largest uplift that the soil can "
            "hold."
        ),
        "formulas_latex": [
            r"V_e = 0.4\,A_1\,c\,h^2 + 0.8\,A_2\,\gamma_t\,h^3,\quad h = \min(h_t,\ h_{cr})",
            r"G_e = \left(\frac{\pi}{4}\,d^2\,(h_t - h_{cr}) - \Delta V_0\right)\gamma_t,\quad h_t > h_{cr}",
            r"F_a = \frac{\psi\,(V_e + G_e)}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}}",
            r"F_a = \frac{8\,\psi\,d^2\,c}{\gamma_{R1}} + \frac{G_f}{\gamma_{R2}} \text{ (soft clay)}",
            r"\eta = \frac{F}{F_a}",
        ],
    },
    "mechanical/C-9102": {
        "group": "foundation-footings",
        "slug": "c-9102-tower-footing-pier",
        "featured_case": "C-9102-V1",
        "guidance": (
            "Use this for the short concrete pier between a tower leg and its pad. The leg presses, pulls and "
            "pushes to the side. The result shows if the bars and the stirrups are enough."
        ),
        "formulas_latex": [
            r"\left(\frac{M_{ux}}{M_{ux1}}\right)^{\alpha_n} + \left(\frac{M_{uy}}{M_{uy1}}\right)^{\alpha_n} \le 1,\quad M_{ux} = H_x\,h,\ M_{uy} = H_y\,h",
            r"\alpha_n = 1 \ (P_u \le 0.2\,P_{uz}),\quad \alpha_n = 2 \ (P_u \ge 0.8\,P_{uz})",
            r"P_{uz} = 0.45\,f_{ck}\,A_c + 0.75\,f_y\,A_{sc},\quad P_{ut} = 0.87\,f_y\,A_{sc}",
            r"a_{sv} = \frac{(\tau_v - \delta\,\tau_c)\,b}{0.87\,f_y},\quad \delta = 1 + \frac{3\,P_u}{A_g\,f_{ck}} \le 1.5",
            r"\tau_v = \frac{H}{b\,d}",
        ],
    },
    "mechanical/C-9104": {
        "group": "foundation-footings",
        "slug": "c-9104-solar-support-foundation",
        "featured_case": "C-9104-V1",
        "guidance": (
            "Use this for the footing of a solar panel in a field. The panel is light, so the wind may lift "
            "it or tip it over. The result shows if a short pile or a block is heavy enough."
        ),
        "formulas_latex": [
            r"\text{pile: } T_k \le \frac{T_{uk}}{2} + G_p,\quad T_{uk} = \sum \lambda_i\,q_{sik}\,\pi\,d\,l_i",
            r"\text{block: } F_u = \frac{G}{T_k} \ge K_u",
            r"F_s = \frac{\mu\,(G - T_k) + E_p}{H_k} \ge 1.3",
            r"F_t = \frac{G\,b/2}{H_k\,z_H + M_k + T_k\,(b/2 + e_p)} \ge 1.6",
            r"e = \frac{H_k\,z_H + M_k + T_k\,e_p}{G - T_k}",
        ],
    },
    "mechanical/C-9106": {
        "group": "foundation-stability",
        "slug": "c-9106-pipe-thrust-block",
        "featured_case": "C-9106-V1",
        "guidance": (
            "Use this for the concrete block behind a pipe bend or at the end of a pipe. The water pressure "
            "pushes the block sideways. The result shows if it slides or tips over, and how much weight is "
            "missing."
        ),
        "formulas_latex": [
            r"N = L\,B\,h\,\gamma_c + k_c\,L\,B\,t\,\gamma - U,\quad t = d - h",
            r"K = \tan^2\left(45^\circ + \frac{\varphi}{2}\right),\quad E = \frac{1}{2}\,\gamma\,(d^2 - t^2)\,B,\quad E_a = \frac{E}{K},\quad E_p = k_p\,K\,E",
            r"K_s = \frac{\mu\,N + E_p}{T + E_a}",
            r"z_e = \frac{(d - t)(2\,t + d)}{3\,(t + d)}",
            r"K_o = \frac{N\,L/2 + E_p\,z_e}{T\,z_T + E_a\,z_e}",
            r"\Delta W = \frac{F_s\,(T + E_a) - E_p}{\mu} - N \ge 0",
            r"e = \frac{T\,z_T + E_a\,z_e - E_p\,z_e}{N}",
        ],
    },
    "mechanical/C-9201": {
        "group": "foundation-settlement",
        "slug": "c-9201-loess-collapse",
        "featured_case": "C-9201-V1",
        "guidance": (
            "Use this when you build on loess, a soil that can suddenly sink when it gets wet. The result "
            "gives how much the ground sinks under its own weight and below your foundation. You need the "
            "collapse tests of each layer."
        ),
        "formulas_latex": [
            r"\Delta_{zs} = \beta_0 \sum \delta_{zsi}\,h_i,\quad \delta_{zsi} \ge 0.015",
            r"\Delta_{zs} > 70\,\mathrm{mm}:\ \text{self-weight collapse}",
            r"\Delta_s = \sum \alpha\,\beta\,\delta_{si}\,h_i,\quad \delta_{si} \ge 0.015",
            r"\beta_0 = 1.5,\ 1.2,\ 0.9,\ 0.5",
            r"\beta = 1.5\ (\le 5\,\mathrm{m}),\quad 1.0\ \text{or}\ \max(\beta_0, 1)\ (\le 10\,\mathrm{m}),\quad \beta_0\ \text{or}\ 1.0\ (> 10\,\mathrm{m})",
            r"\alpha = 1.0\ (\le 10\,\mathrm{m}),\quad 0.9\ (\le 20\,\mathrm{m}),\quad 0.6\ (\le 25\,\mathrm{m}),\quad 0.5",
        ],
    },
    "mechanical/C-9202": {
        "group": "foundation-ground-treatment",
        "slug": "c-9202-loess-treatment-depth",
        "featured_case": "C-9202-V1",
        "guidance": (
            "Use this after the collapse tests of a loess site. The result gives the grade of the ground and "
            "how deep you must treat it for your kind of building. It also tells you how far to treat beyond "
            "the walls."
        ),
        "formulas_latex": [
            r"G_s = G_s(\Delta_s, \Delta_{zs})\quad \text{(Table 4.4.6)}",
            r"\text{class a: } t_z = z_s,\quad \text{or } \min(z_s, z_n)",
            r"\text{class b: } t_z = \tfrac{2}{3}\,z_n,\quad \text{or } \tfrac{2}{3}\,z_s \text{ with } \Delta_r \le 150\,\mathrm{mm}",
            r"\text{class c: } t_z \text{ from Table 6.1.5}",
            r"\Delta_r = \sum_{z > t_z} \alpha\,\beta\,\delta_{si}\,h_i",
            r"a_f = \max\left(\frac{t_z}{2}, 2\,\mathrm{m}\right),\quad a_l = \max\left(\frac{b}{4}, 0.5\,\mathrm{m}\right)",
        ],
    },
    "mechanical/C-9203": {
        "group": "foundation-bearing",
        "slug": "c-9203-loess-bearing-capacity",
        "featured_case": "C-9203-V1",
        "guidance": (
            "Use this for a footing on loess, a soil of fine dust. A deeper or wider footing can carry a bit "
            "more pressure. The result gives the pressure that you may use."
        ),
        "formulas_latex": [
            r"f_a = f_{ak} + \eta_b\,\gamma\,(b_c - 3\,\text{m}) + \eta_d\,\gamma_m\,(d - 1.5\,\text{m})",
            r"b_c = b \text{, from 3 m to 6 m}",
            r"\Delta_b = \eta_b\,\gamma\,(b_c - 3\,\text{m}),\quad \Delta_d = \eta_d\,\gamma_m\,(d - 1.5\,\text{m}),\quad d \ge 1.5\,\text{m}",
            r"\eta = \frac{p_k}{f_a}",
        ],
    },
    "mechanical/C-9204": {
        "group": "foundation-settlement",
        "slug": "c-9204-expansive-soil-movement",
        "featured_case": "C-9204-V1",
        "guidance": (
            "Use this for a house on clay that swells in the rain and shrinks in the dry season. The result "
            "gives how much the ground below the footing can move. If it moves too much, go deeper or replace "
            "the soil."
        ),
        "formulas_latex": [
            r"S_e = \sum \delta_{epi}\,h_i",
            r"\Delta w_1 = w_1 - \psi_w\,w_p",
            r"\Delta w_i = \Delta w_1 - (\Delta w_1 - 0.01)\,\frac{z_i - 1\,\mathrm{m}}{z_{sn} - 1\,\mathrm{m}}",
            r"S_s = \sum \lambda_{si}\,\Delta w_i\,h_i",
            r"s_c = \psi_u S_e,\quad \psi_u S_s,\quad \psi_u\,(S_e + S_s)",
            r"\psi_u = 0.6,\ 0.8,\ 0.7",
            r"G_e = 1\ (\ge 15\,\mathrm{mm}),\quad 2\ (\ge 35\,\mathrm{mm}),\quad 3\ (\ge 70\,\mathrm{mm})",
        ],
    },
    "mechanical/C-9205": {
        "group": "foundation-footings",
        "slug": "c-9205-expansive-soil-depth",
        "featured_case": "C-9205-V1",
        "guidance": (
            "Use this to choose the depth of a footing in swelling clay. The weather changes the water in the "
            "soil only down to some depth, and the footing should stand below the worst part. You can enter "
            "monthly rain and evaporation of your town."
        ),
        "formulas_latex": [
            r"\psi_u = 1.152 - 0.726\,\alpha - 0.00107\,c",
            r"d_a = 5.0,\ 4.0,\ 3.5,\ 3.0\,\mathrm{m}\quad (\psi_u = 0.6,\ 0.7,\ 0.8,\ 0.9)",
            r"d_s = 0.45\,d_a",
            r"\text{flat: } d_{min} = \max(d_s, 1\,\mathrm{m})",
            r"\text{slope: } d_{min} = d_s + (10\,\mathrm{m} - l_p)\tan\beta + 0.30\,\mathrm{m}",
            r"f_a = f_{ak} + \gamma_m\,(d - 1\,\mathrm{m})",
        ],
    },
    "mechanical/C-9206": {
        "group": "foundation-ground-treatment",
        "slug": "c-9206-permafrost-thaw-settlement",
        "featured_case": "C-9206-V1",
        "guidance": (
            "Use this for a building on ground that is frozen all year. A warm building thaws the ground and "
            "then sinks. The result gives how deep the ground thaws and how far the footing sinks."
        ),
        "formulas_latex": [
            r"z_0 = 0.134\,\sqrt{\Sigma T_m} + 0.882 \text{ in the northeast},\quad 0.195\,\sqrt{\Sigma T_m} + 0.882 \text{ in Qinghai and Tibet}",
            r"\text{northeast: } \Sigma T_m = \frac{7532.8 - 90.96\,L_a - 93.57\,H/100}{30}",
            r"\text{Qinghai: } \Sigma T_m = \frac{10722.7 - 141.25\,L_a - 114.00\,H/100}{30}",
            r"\text{Tibet: } \Sigma T_m = \frac{9757.7 - 71.81\,L_a - 140.48\,H/100}{30}",
            r"z_d = z_0\,\psi_s\,\psi_w\,\psi_t\,\psi_c,\quad d_{min} = z_d + 1\ \text{m, grade C: } z_d",
            r"p_{0i} = \frac{\alpha_i + \alpha_{i-1}}{2}\,p_0",
            r"S = \sum \delta_0\,(h - \Delta_i) + \sum m_v\,(h - \Delta_i)\,p_{ci} + \sum m_v\,(h - \Delta_i)\,p_{0i} + \sum \Delta_i",
        ],
    },
    "mechanical/C-9207": {
        "group": "foundation-bearing",
        "slug": "c-9207-permafrost-footing-vents",
        "featured_case": "C-9207-V1",
        "guidance": (
            "Use this for a house on frozen ground with a cold space below the floor. The result gives the "
            "pressure below a footing. It also gives how much opening the wind needs to keep the ground "
            "frozen."
        ),
        "formulas_latex": [
            r"M_c = f_{ca}\,h_b\,L\,(b + 0.5\,L),\quad M_b = \max(M_k - M_c,\ 0)",
            r"p_{max},\ p_{min} = \frac{F_k + G_k}{b\,L} \pm \frac{6\,M_b}{b\,L^2}",
            r"p_k \le f_a,\quad p_{max} \le 1.2\,f_a",
            r"\eta_w = 1 - \frac{t_\alpha\,\delta}{\sqrt{n}}",
            r"\mu = \eta_f\,\eta_n\,\mu_1\,\frac{2\,\sqrt{1 + \eta_b}}{v\,\eta_w} \text{, louvres: } \eta_b = 2 \text{, wire mesh: } \eta_b = 0",
            r"A_v = A\,\mu",
        ],
    },
    "mechanical/C-9208": {
        "group": "foundation-ground-treatment",
        "slug": "c-9208-compacted-fill",
        "featured_case": "C-9208-V1",
        "guidance": (
            "Use this to plan and check fill that will carry a building. The result gives the dry density "
            "that the roller must reach. Enter a field test to see whether a layer is dense enough."
        ),
        "formulas_latex": [
            r"\lambda_c = 0.97,\ 0.96\ \text{(main zone)};\quad 0.95,\ 0.94\ \text{(below)}",
            r"\lambda_c = 0.94\ \text{(below floors)}",
            r"\rho_u = \frac{\eta_c\,\rho_w\,d_s}{1 + 0.01\,w_u\,d_s},\quad \eta_c = 0.96,\ 0.97",
            r"w_u = w_p + 2\,\%",
            r"\rho_{dc} = \lambda_c\,\rho_u",
            r"\rho_{df} = \frac{\rho}{1 + 0.01\,w},\quad \lambda_f = \frac{\rho_{df}}{\rho_u}",
        ],
    },
    "mechanical/C-9209": {
        "group": "foundation-footings",
        "slug": "c-9209-cave-below-footing",
        "featured_case": "C-9209-V1",
        "guidance": (
            "Use this for a building above limestone with caves. A cave can be left out when the rock above "
            "it is thick or the soil is deep. The result tells which rule holds, or that you need a closer "
            "look."
        ),
        "formulas_latex": [
            r"h_r \ge l_c \text{ (hard rock)}",
            r"h_s > 3\,b \text{ (pad)},\quad h_s > 6\,b \text{ (strip)}",
            r"f_{ak} > 150\ \text{kPa, hole filled, no washing out}",
            r"\omega < 25\,\%,\quad \frac{p_k}{1 - \omega} \le f_a",
            r"\sigma_r = \frac{q_r\,l_c^2}{2\,h_r^2},\quad \tau_r = \frac{0.75\,q_r\,l_c}{h_r}",
            r"a_b > 1.5\,h_b",
        ],
    },
    "mechanical/C-9301": {
        "group": "foundation-ground-treatment",
        "slug": "c-9301-soil-replacement-cushion",
        "featured_case": "C-9301-V1",
        "guidance": (
            "Use this when you dig out soft soil below a footing and fill the hole with gravel or lime soil. "
            "The load spreads in the cushion, so the soft soil below it gets less pressure. The result says "
            "if the cushion is thick enough and how wide it must be."
        ),
        "formulas_latex": [
            r"\text{strip: } p_z = \frac{b (p_k - p_c)}{b + 2 z \tan \theta_u}",
            r"\text{rectangle: } p_z = \frac{b l (p_k - p_c)}{(b + 2 z \tan \theta_u) (l + 2 z \tan \theta_u)}",
            r"f_{az} = f_{ak} + \eta_d \frac{p_{cz}}{d + z} (d + z - 0.5 \text{ m})",
            r"p_t = p_z + p_{cz} \le f_{az}, \quad \eta = \frac{p_t}{f_{az}}",
            r"b_1 = b + 2 z \tan \theta, \quad l_1 = l + 2 z \tan \theta",
            r"b_2 = b + 0.6 \text{ m}, \quad l_2 = l + 0.6 \text{ m}",
        ],
    },
    "mechanical/C-9302": {
        "group": "foundation-ground-treatment",
        "slug": "c-9302-composite-ground-capacity",
        "featured_case": "C-9302-V1",
        "guidance": (
            "Use this for soil that columns make stronger. Stone columns lean on the soil around them, soil "
            "cement and lean concrete columns carry load on their own. The result is the pressure that soil "
            "and columns carry together."
        ),
        "formulas_latex": [
            r"\text{triangle: } d_e = 1.05 s \text{, square: } d_e = 1.13 s",
            r"\text{rectangle: } d_e = 1.13 \sqrt{s s_2}",
            r"m = \frac{d^2}{d_e^2}, \quad A_p = \frac{\pi d^2}{4}, \quad A_e = \frac{A_p}{m}",
            r"\text{granular: } f_{spk} = [1 + m (n - 1)] f_{sk}",
            r"\text{bonded: } f_{spk} = \lambda m \frac{R_a}{A_p} + \beta (1 - m) f_{sk}",
            r"f_{spa} = f_{spk} + \gamma_m (d_b - 0.5 \text{ m})",
            r"\eta = \frac{p_k}{f_{spa}}",
        ],
    },
    "mechanical/C-9303": {
        "group": "foundation-ground-treatment",
        "slug": "c-9303-treatment-column-capacity",
        "featured_case": "C-9303-V1",
        "guidance": (
            "Use this for one column of soil cement or lean concrete in soft ground. The soil holds the "
            "column along its shaft and at its tip. The material of the column must be strong enough for the "
            "same load."
        ),
        "formulas_latex": [
            r"A_p = \frac{\pi d^2}{4}",
            r"R_s = \pi d \Sigma (q_{si} l_{pi}), \quad R_p = \alpha_p q_p A_p",
            r"R_a = R_s + R_p",
            r"k_d = 1 + \frac{\gamma_m (d_b - 0.5 \text{ m})}{f_{spa}} \text{, 1 without the gain from the depth}",
            r"f_n = \frac{4 \lambda R_a k_d}{A_p}",
            r"\eta = \frac{f_n}{f_{cu}}, \quad R_m = R_a \frac{f_{cu}}{f_n}",
        ],
    },
    "mechanical/C-9304": {
        "group": "foundation-ground-treatment",
        "slug": "c-9304-composite-ground-settlement",
        "featured_case": "C-9304-V1",
        "guidance": (
            "Use this to see how far a building on improved ground sinks. The soil between the columns counts "
            "as stiffer, in the same ratio as it became stronger. Soil below the columns stays as it is."
        ),
        "formulas_latex": [
            r"\zeta = \frac{f_{spk}}{f_{ak}}",
            r"\text{soil with columns: } E_{spi} = \zeta E_{si}",
            r"s_1 = p_0 \Sigma \frac{A_i}{E_i}, \quad A_i = \int \alpha \, dz \text{ over layer } i",
            r"E_m = \frac{\Sigma A_i}{\Sigma (A_i / E_i)}",
            r"\psi \text{ from Table 7.1.8 by } E_m \text{: 1.0 at 4 MPa, 0.7 at 7, 0.4 at 15, 0.25 at 20, 0.2 at 35}",
            r"s = \psi s_1",
        ],
    },
    "mechanical/C-9305": {
        "group": "foundation-ground-treatment",
        "slug": "c-9305-cfg-columns",
        "featured_case": "C-9305-V1",
        "guidance": (
            "Use this to design lean concrete columns, called CFG columns, below a raft or a footing. A thin "
            "cushion of sand or gravel on top shares the load between columns and soil. You get the capacity, "
            "the number of columns and the strength of the mix."
        ),
        "formulas_latex": [
            r"m = \frac{d^2}{d_e^2}, \quad d_e = 1.05 s \text{ in triangles, } 1.13 s \text{ in squares, } 1.13 \sqrt{s s_2} \text{ in rectangles}",
            r"A_p = \frac{\pi d^2}{4}, \quad R_a = \pi d \Sigma (q_{si} l_{pi}) + q_p A_p",
            r"f_{spk} = \lambda m \frac{R_a}{A_p} + \beta (1 - m) f_{sk}",
            r"f_{spa} = f_{spk} + \gamma_m (d_b - 0.5 \text{ m}), \quad \eta = \frac{p_k}{f_{spa}}",
            r"f_n = \frac{4 \lambda R_a}{A_p} \left[ 1 + \frac{\gamma_m (d_b - 0.5 \text{ m})}{f_{spa}} \right]",
            r"n_c = \frac{m A}{A_p} \text{, rounded up}",
            r"h_1 = 0.4 d, \quad h_2 = 0.6 d",
        ],
    },
    "mechanical/C-9306": {
        "group": "foundation-ground-treatment",
        "slug": "c-9306-soil-cement-columns",
        "featured_case": "C-9306-V1",
        "guidance": (
            "Use this when you mix cement into soft soil to make columns. A column can fail because the soil "
            "around it gives way or because its own material breaks. The result gives both values and what "
            "the ground can carry."
        ),
        "formulas_latex": [
            r"m = \frac{d^2}{d_e^2},\quad d_e = 1.05\,s,\ 1.13\,s,\ 1.13\sqrt{s\,s_2}",
            r"A_p = \frac{\pi d^2}{4},\quad A_e = \frac{A_p}{m}",
            r"R_s = \pi d \sum q_{si}\,l_{pi} + \alpha_p\,q_p\,A_p",
            r"\text{mixing: } R_m = \eta_c\,f_{cu}\,A_p",
            r"\text{jet grouting: } f_{cu} = \frac{4\lambda R_m}{A_p}\left[1 + \frac{\gamma_m\,(d_b - 0.5\,\mathrm{m})}{f_{spa}}\right]",
            r"R_a = \min(R_s, R_m)",
            r"f_{spk} = \lambda\,m\,\frac{R_a}{A_p} + \beta\,(1 - m)\,f_{sk},\quad f_{spa} = f_{spk} + \gamma_m\,(d_b - 0.5\,\mathrm{m})",
            r"\zeta = \frac{f_{spk}}{f_{ak}}",
        ],
    },
    "mechanical/C-9307": {
        "group": "foundation-ground-treatment",
        "slug": "c-9307-stone-column-spacing",
        "featured_case": "C-9307-V1",
        "guidance": (
            "Use this to choose the distance between sand or stone columns in loose sand. Each column pushes "
            "the sand together. The result gives the largest distance that still makes the sand dense enough."
        ),
        "formulas_latex": [
            r"e_1 = e_{max} - D_{r1}\,(e_{max} - e_{min})",
            r"\text{triangle: } s_{max} = 0.95\,\xi\,d\,\sqrt{\frac{1 + e_0}{e_0 - e_1}}",
            r"\text{square: } s_{max} = 0.89\,\xi\,d\,\sqrt{\frac{1 + e_0}{e_0 - e_1}}",
            r"e_a = e_0 - (1 + e_0)\left(\frac{0.95\,\xi\,d}{s_u}\right)^2\quad \text{(square: 0.89)}",
            r"D_{ra} = \frac{e_{max} - e_a}{e_{max} - e_{min}}",
            r"m = \frac{d^2}{d_e^2},\quad d_e = 1.05\,s_u,\ 1.13\,s_u",
            r"f_{spk} = [1 + m\,(n - 1)]\,f_{sk}",
            r"a_e = \max\left(\frac{h_l}{2}, 5\,\mathrm{m}\right)",
        ],
    },
    "mechanical/C-9308": {
        "group": "foundation-ground-treatment",
        "slug": "c-9308-lime-soil-compaction-columns",
        "featured_case": "C-9308-V1",
        "guidance": (
            "Use this when loose or collapsible soil gets columns of lime-soil or soil. The columns push the "
            "soil aside and make it denser. The result gives the spacing, the number of columns and the water "
            "to add first."
        ),
        "formulas_latex": [
            r"s = 0.95\,d\,\sqrt{\frac{\eta_c\,\rho_{dmax}}{\eta_c\,\rho_{dmax} - \rho_d}}",
            r"\rho_{d1} = \frac{\rho_d}{1 - \left(\frac{0.95\,d}{s_u}\right)^2},\quad \eta_r = \frac{\rho_{d1}}{\rho_{dmax}}",
            r"A_e = \frac{\pi\,(1.05\,s_u)^2}{4},\quad n = \frac{A}{A_e} \text{, rounded up}",
            r"b_m = \max\left(\frac{H}{2},\ 2\,\text{m}\right),\quad A = (L + 2\,b_m)(B + 2\,b_m)",
            r"V_1 = \frac{\pi\,d^2\,H}{4},\quad V_t = n\,V_1",
            r"Q = A\,H\,\rho_d\,(w_{op} - w)\,k",
        ],
    },
    "mechanical/C-9309": {
        "group": "foundation-ground-treatment",
        "slug": "c-9309-two-column-types",
        "featured_case": "C-9309-V1",
        "guidance": (
            "Use this when the ground below a building gets two kinds of columns, such as long ones and short "
            "ones. The result gives the pressure that the ground can carry. It also shows the share of each "
            "kind."
        ),
        "formulas_latex": [
            r"m_1 = \frac{\pi\,d_1^2}{8\,s_1\,s_2},\quad m_2 = \frac{\pi\,d_2^2}{8\,s_1\,s_2} \text{ (rectangle)}",
            r"m_1 = \frac{\pi\,d_1^2}{8\,s_1^2},\quad m_2 = \frac{\pi\,d_2^2}{8\,s_1^2} \text{ (diagonal)}",
            r"m_1 = \frac{n_1\,\pi\,d_1^2}{4\,A},\quad m_2 = \frac{n_2\,\pi\,d_2^2}{4\,A} \text{ (count)}",
            r"f_1 = \frac{m_1\,\lambda_1\,R_{a1}}{A_{p1}},\quad f_s = \beta\,(1 - m_1 - m_2)\,f_{sk}",
            r"f_2 = \frac{m_2\,\lambda_2\,R_{a2}}{A_{p2}} \text{ (bonded)}",
            r"f_2 = \beta\,m_2\,n\,f_{sk} \text{ (granular)}",
            r"f_{spk} = f_1 + f_2 + f_s,\quad \eta = \frac{p_k}{f_{spk}}",
            r"f_{spk1} = f_1 + \beta\,(1 - m_1)\,f_{sk}",
            r"\zeta_1 = \frac{f_{spk}}{f_{ak}},\quad \zeta_2 = \frac{f_{spk1}}{f_{ak}}",
        ],
    },
    "mechanical/C-9311": {
        "group": "foundation-ground-treatment",
        "slug": "c-9311-preload-strength-time",
        "featured_case": "C-9311-V1",
        "guidance": (
            "Use this when you press soft clay with a bank of soil or a vacuum before you build. The clay "
            "gets stronger and sinks early. The result tells you how strong it is now and when you may take "
            "the load away."
        ),
        "formulas_latex": [
            r"U_u = 1 - \alpha\,e^{-\beta t}",
            r"t_w = \frac{1}{\beta}\,\ln\frac{\alpha}{1 - U_w}",
            r"\Delta \tau = \Delta \sigma_z\,U_u\,\tan\varphi_{cu}",
            r"\tau_{ft} = \tau_{f0} + \Delta \tau",
            r"s_f = \xi_u \sum \frac{e_{0i} - e_{1i}}{1 + e_{0i}}\,h_i",
            r"s_t = U_u\,s_f,\quad s_r = s_f - s_t",
        ],
    },
    "mechanical/C-9312": {
        "group": "foundation-ground-treatment",
        "slug": "c-9312-dynamic-compaction",
        "featured_case": "C-9312-V1",
        "guidance": (
            "Use this to plan ground improvement with a heavy falling weight. The result gives how deep the "
            "blows work, the distance of the drop points and when to stop at one point. Always do a trial on "
            "site."
        ),
        "formulas_latex": [
            r"E_u = M\,g\,h",
            r"z_1, z_2\ \text{from Table 6.3.3-1}",
            r"E_w:\ z_1(E_w) = z_w",
            r"s_l = 2.5\,D,\quad s_m = 3.5\,D",
            r"a_e = \max\left(\tfrac{2}{3}\,z, 3\,\mathrm{m}\right),\quad \ge 5\,\mathrm{m}\ \text{(liquefaction)}",
            r"p_h = \frac{M\,g}{\pi D^2/4}",
            r"s_2 = 50,\ 100,\ 150,\ 200\,\mathrm{mm}",
        ],
    },
    "mechanical/C-9313": {
        "group": "foundation-ground-treatment",
        "slug": "c-9313-silicate-lye-grouting",
        "featured_case": "C-9313-V1",
        "guidance": (
            "Use this when a liquid is pumped into soil to make it stronger. It covers sodium silicate and "
            "lye. The result gives how much liquid you need and how much water to add."
        ),
        "formulas_latex": [
            r"V = \alpha\,n\,V_s,\quad Q = V\,d_{N1} \text{ (silicate)}",
            r"q = \frac{V\,(d_{N1} - 1)}{d_N - 1},\quad Q_w = \frac{q\,(d_N - d_{N1})}{d_{N1} - 1},\quad r_w = \frac{Q_w}{q}",
            r"V = 1.1\,\alpha\,\pi\,r^2\,(l + r)\,n,\quad h = l + r \text{ (lye)}",
            r"r_c = 0.6\,\sqrt{\frac{V}{n\,l}}",
            r"G_s = \frac{M\,V}{P}",
        ],
    },
    "mechanical/C-9314": {
        "group": "foundation-ground-treatment",
        "slug": "c-9314-stone-columns-india",
        "featured_case": "C-9314-V1",
        "guidance": (
            "Use this for stone columns in soft clay that you design to the Indian standard. A column carries "
            "load because the clay around it pushes back. The result gives the safe load and how much the "
            "ground will settle."
        ),
        "formulas_latex": [
            r"A = 0.866\,S^2\ \text{or}\ S^2,\quad A_s = \frac{\pi D^2}{4},\quad a_s = \frac{A_s}{A}",
            r"K_c = \tan^2\left(45^{\circ} + \frac{\varphi_c}{2}\right)",
            r"\text{clay: } \sigma_v = (K_0\,\gamma\,2D + 4\,C_u)\,K_c,\quad K_0 = 0.6\ \text{or}\ 1 - \sin\varphi_g",
            r"\text{mixed: } \sigma_v = (\gamma\,2D\,k_p + 2\,C_u\sqrt{k_p})\,K_c,\quad k_p = \tan^2\left(45^{\circ} + \frac{\varphi_g}{2}\right)",
            r"Q_1 = \frac{\sigma_v\,A_s}{2}",
            r"q_g = \frac{C_u\,N_c}{2.5}",
            r"Q_2 = K_c\,\frac{q_g}{3}\,(1 + 2 K_0)\,F_q\,\frac{A_s}{2},\quad F_q = 1\ \text{or}\ \frac{1 + \sin\varphi_g}{1 - \sin\varphi_g}",
            r"Q_3 = q_g\,(A - A_s),\quad Q = Q_1 + Q_2 + Q_3,\quad q_t = \frac{Q}{A}",
            r"\mu_g = \frac{1}{1 + (n - 1)\,a_s},\quad \sigma_g = \mu_g\,\sigma,\quad \sigma_s = n\,\mu_g\,\sigma",
            r"S_0 = m_v\,\sigma\,H,\quad S_t = \mu_g\,S_0",
        ],
    },
    "mechanical/C-9401": {
        "group": "foundation-retaining-walls",
        "slug": "c-9401-gravity-wall-stability",
        "featured_case": "C-9401-V1",
        "guidance": (
            "Use this for a wall of stone or plain concrete that holds soil with its own weight. The soil "
            "tries to push it away and to tip it over. The result compares this with the limits of the "
            "Chinese code."
        ),
        "formulas_latex": [
            r"K_s = \frac{(G_n + E_{an}) \mu}{E_{at} - G_t} \ge 1.3",
            r"G_n = G \cos \alpha_0, \quad G_t = G \sin \alpha_0",
            r"E_{at} = E_a \sin(\alpha - \alpha_0 - \delta), \quad E_{an} = E_a \cos(\alpha - \alpha_0 - \delta)",
            r"K_t = \frac{G x_0 + E_{az} x_f}{E_{ax} z_f} \ge 1.6",
            r"E_{ax} = E_a \sin(\alpha - \delta), \quad E_{az} = E_a \cos(\alpha - \delta)",
            r"x_f = b - \frac{z}{\tan \alpha}, \quad z_f = z - b \tan \alpha_0",
            r"e = \frac{b_1}{2} - \frac{G x_0 + E_{az} x_f - E_{ax} z_f}{G_n + E_{an}} \le 0.25 b_1, \quad b_1 = \frac{b}{\cos \alpha_0}",
        ],
    },
    "mechanical/C-9404": {
        "group": "foundation-retaining-walls",
        "slug": "c-9404-cantilever-wall-stability",
        "featured_case": "C-9404-V1",
        "guidance": (
            "Use this for a reinforced concrete wall with a base plate. The soil on the heel of the plate "
            "helps to hold the wall. The method comes from a manual of the US highway agency, with safety "
            "factors."
        ),
        "formulas_latex": [
            r"H = D_b + H_s + L_h \tan \beta",
            r"K_a = \frac{\cos^2 \varphi}{\cos \beta \left[ 1 + \frac{\sqrt{\sin(\varphi + \beta) \sin(\varphi - \beta)}}{\cos \beta} \right]^2}",
            r"P_a = K_a \left( \frac{\gamma H^2}{2} + q_s H \right), \quad P_h = P_a \cos \beta, \quad P_v = P_a \sin \beta, \quad V = W + P_v",
            r"FS_s = \frac{V \tan \delta_b + c_a B}{P_h} \ge 1.5",
            r"d = \frac{\Sigma W_i x_i + P_v B - M_h}{V}, \quad M_h = K_a \cos \beta \left( \frac{\gamma H^3}{6} + \frac{q_s H^2}{2} \right)",
            r"e = \frac{B}{2} - d \le \frac{B}{6} \text{ on soil, } \frac{B}{4} \text{ on rock}",
            r"q_{max} = \frac{V}{B} \left( 1 + \frac{6 e}{B} \right), \quad q_{min} = \frac{V}{B} \left( 1 - \frac{6 e}{B} \right), \quad q_{eq} = \frac{V}{B - 2 e}",
            r"FS_{bc} = \frac{q_{ult}}{q_{max}} \ge 3",
        ],
    },
    "mechanical/C-9405": {
        "group": "foundation-retaining-walls",
        "slug": "c-9405-seismic-retaining-wall",
        "featured_case": "C-9405-V1",
        "guidance": (
            "Use this to check a retaining wall in an earthquake. The soil then pushes harder, and the wall "
            "pushes on itself. The result gives the safety against sliding and tipping for the worse "
            "direction of the shaking."
        ),
        "formulas_latex": [
            r"k_h = \frac{a_s}{r},\quad r = 2,\ 1.5 \text{ or } 1;\quad k_v = 0.5\,k_h \text{ or } 0.33\,k_h \text{ (EN 1998-5)}",
            r"k_h = r\,\alpha_H\,a_s,\quad r = 0.5 \text{ or } 1,\quad k_v = 0,\quad \alpha_H = 1 + 0.01\,H\left(0.5\,\frac{S_v}{a_s} - 1\right) \text{ (GEC 3, } H \text{ in ft)}",
            r"\tan\theta = \frac{k_h}{1 \pm k_v},\quad \tan\varphi_d = \frac{\tan\varphi}{\gamma_\varphi}",
            r"K = \frac{\sin^2(\psi + \varphi_d - \theta)}{\cos\theta\,\sin^2\psi\,\sin(\psi - \theta - \delta)\left(1 + \sqrt{\frac{\sin(\varphi_d + \delta)\,\sin(\varphi_d - \beta - \theta)}{\sin(\psi - \theta - \delta)\,\sin(\psi + \beta)}}\right)^2}",
            r"E_d = \frac{1}{2}\,\gamma\,(1 \pm k_v)\,K\,H^2",
            r"z_E = \frac{E_s\,H/3 + (E_d - E_s)\,\eta_h\,H}{E_d}",
            r"N_d = W\,(1 \pm k_v) + E_d\cos(\psi - \delta),\quad H_d = E_d\sin(\psi - \delta) + k_h\,W",
            r"K_s = \frac{\mu\,N_d}{H_d}",
            r"K_o = \frac{W\,(1 \pm k_v)\,x_W + E_d\cos(\psi - \delta)\left(B - \frac{z_E}{\tan\psi}\right)}{E_d\sin(\psi - \delta)\,z_E + k_h\,W\,y_W}",
        ],
    },
    "mechanical/C-9406": {
        "group": "foundation-retaining-walls",
        "slug": "c-9406-hillside-retaining-wall",
        "featured_case": "C-9406-V1",
        "guidance": (
            "Use this for a stone wall that holds a hillside, for example next to a mountain road. The base "
            "can dip toward the hill, which helps against sliding. The result gives the safety and the "
            "pressure on the soil."
        ),
        "formulas_latex": [
            r"P_a = K_a\left(\frac{\gamma\,h^2}{2} + q\,h\,\frac{\cos\theta\,\cos\beta}{\cos(\beta - \theta)}\right)",
            r"P_w = \frac{r_w\,\gamma_w\,h_w^2}{2}",
            r"U = \frac{r_w\,\gamma_w\,h_w\,L_b}{2}",
            r"F_o = \frac{\sum M_{hold}}{\sum M_{tip}}",
            r"F_s = \frac{N\,\tan\delta_b + c_b\,L_b}{T}",
            r"p_t = \frac{N}{L_b}\left(1 + \frac{6\,e}{L_b}\right)",
        ],
    },
    "mechanical/C-9407": {
        "group": "foundation-retaining-walls",
        "slug": "c-9407-wall-load-pressure",
        "featured_case": "C-9407-V1",
        "guidance": (
            "Use this when a wheel, a crane or a row of loads stands behind a wall. The load presses on the "
            "wall through the ground. The result gives the pressure at any depth and the push on the whole "
            "wall."
        ),
        "formulas_latex": [
            r"m = \frac{x}{H},\quad n = \frac{z}{H}",
            r"\text{point, } m \le 0.4:\ p = 0.28\,\frac{Q_p}{H^2}\,\frac{n^2}{(0.16 + n^2)^3}",
            r"\text{point, } m > 0.4:\ p = 1.77\,\frac{Q_p}{H^2}\,\frac{m^2 n^2}{(m^2 + n^2)^3}",
            r"p' = p\,\cos^2(1.1\,\theta),\quad \tan\theta = \frac{y_p}{x_p}",
            r"\text{line, } m \le 0.4:\ p = 0.20\,\frac{Q_l}{H}\,\frac{n}{(0.16 + n^2)^2}",
            r"\text{line, } m > 0.4:\ p = 1.28\,\frac{Q_l}{H}\,\frac{m^2 n}{(m^2 + n^2)^2}",
            r"P_h = \int_0^H p\,dz,\quad M_h = \int_0^H p\,(H - z)\,dz,\quad z_h = \frac{M_h}{P_h}",
        ],
    },
    "mechanical/C-9408": {
        "group": "foundation-retaining-walls",
        "slug": "c-9408-water-behind-wall",
        "featured_case": "C-9408-V1",
        "guidance": (
            "Use this for a wall with ground water behind it, for example when a drain is blocked. Water "
            "pushes much harder than wet soil. The result gives the push and compares it with a wall that has "
            "good drains."
        ),
        "formulas_latex": [
            r"p_1 = K\,(q + \gamma\,(H - h_w)),\quad p_2 = p_1 + K\,(\gamma_s - \gamma_w\,(1 - i))\,h_w",
            r"u_1 = \gamma_w\,h_w\,(1 - i),\quad u_2 = \gamma_w\,h_f\,(1 + i)",
            r"i = \frac{h_w - h_f}{h_w + B + h_f} \text{ with seepage, otherwise } 0",
            r"E = E_a + E_w,\quad E_w = \frac{u_1\,h_w}{2}",
            r"U = \frac{B\,(u_1 + u_2)}{2}",
            r"E_d = K\left(q\,H + \frac{\gamma\,H^2}{2}\right)",
        ],
    },
    "mechanical/C-9501": {
        "group": "foundation-mass-concrete",
        "slug": "c-9501-concrete-temperature-rise",
        "featured_case": "C-9501-V1",
        "guidance": (
            "Use this to see how hot thick concrete can get. Cement gives off heat while it hardens, and in a "
            "thick block this heat cannot leave. Fly ash and slag make the concrete cooler."
        ),
        "formulas_latex": [
            r"Q_c = Q_0 \text{ or } \frac{4}{7 / Q_7 - 3 / Q_3}",
            r"k = k_1 + k_2 - 1, \quad Q = k Q_c",
            r"m_0 = A_0 \lambda W_c + B_0, \quad m = k m_0",
            r"T_{max} = \frac{W Q}{C \rho}",
            r"T_t = T_{max} (1 - e^{-m t})",
            r"T_c = T_0 + T_t",
        ],
    },
    "mechanical/C-9502": {
        "group": "foundation-mass-concrete",
        "slug": "c-9502-young-concrete-shrinkage",
        "featured_case": "C-9502-V1",
        "guidance": (
            "Use this for two numbers that the stress calculation of young concrete needs. Concrete shrinks "
            "as it dries, and this counts as an extra drop in temperature. It also gets stiffer from day to "
            "day."
        ),
        "formulas_latex": [
            r"M = M_1 M_2 \cdots M_{11}",
            r"\varepsilon_u = \varepsilon_0 M, \quad \varepsilon_y = \varepsilon_u (1 - e^{-0.01 t})",
            r"T_y = \frac{\varepsilon_y}{\alpha}, \quad \alpha = 1.0 \cdot 10^{-5} \text{ per K}",
            r"\beta = \beta_1 \beta_2",
            r"E_t = \beta E_0 (1 - e^{-0.09 t})",
            r"t \text{ in days}",
        ],
    },
    "mechanical/C-9504": {
        "group": "foundation-mass-concrete",
        "slug": "c-9504-mass-concrete-stress",
        "featured_case": "C-9504-V1",
        "guidance": (
            "Use this with measured or predicted temperatures of a thick block. The hot core pulls on the "
            "cooler surface, and later the ground holds the block when it cools and shortens. Both cause "
            "tension that can crack the concrete."
        ),
        "formulas_latex": [
            r"\Delta T_1 = T_m - T_b, \quad \Delta T_2 = \frac{4 T_m + T_b + T_d}{6} + T_y - T_w",
            r"\sigma_z = \frac{\alpha}{2} \Sigma (\Delta T_{1i} E_i H_i), \quad \Delta T_{1i} = \Delta T_1(t_i) - \Delta T_1(t_j), \quad j = i - 1",
            r"\sigma_x = \frac{\alpha}{1 - \mu} \Sigma (\Delta T_{2i} E_i H_i R_i)",
            r"T_a = \frac{4 T_m + T_b + T_d}{6}",
            r"\Delta T_{2i} = T_a(t_j) - T_a(t_i) + T_y(t_i) - T_y(t_j)",
            r"R_i = 1 - \frac{1}{\cosh \left( \sqrt{\frac{C_x}{H E_i}} \cdot \frac{L}{2} \right)}",
            r"\alpha = 1.0 \cdot 10^{-5} \text{ per K}",
        ],
    },
    "mechanical/C-9505": {
        "group": "foundation-mass-concrete",
        "slug": "c-9505-thermal-crack-check",
        "featured_case": "C-9505-V1",
        "guidance": (
            "Use this to see if thick concrete is likely to crack while it cools. Young concrete has little "
            "strength in tension, and it gains strength each day. The stress must stay below this strength "
            "with some margin."
        ),
        "formulas_latex": [
            r"f_t = f_{tk} (1 - e^{-\gamma t}), \quad t \text{ in days}",
            r"\sigma_a = \frac{f_t}{K}",
            r"\eta_z = \frac{\sigma_z}{\sigma_a}, \quad \eta_x = \frac{\sigma_x}{\sigma_a}",
            r"\eta = \max(\eta_z, \eta_x), \quad K_r = \frac{K}{\eta / 100 \% }",
        ],
    },
    "mechanical/C-9506": {
        "group": "foundation-mass-concrete",
        "slug": "c-9506-curing-insulation",
        "featured_case": "C-9506-V1",
        "guidance": (
            "Use this to choose the cover that keeps the surface of fresh concrete warm. A warm surface means "
            "a smaller difference to the hot core, and so fewer cracks. Wind makes a thicker cover necessary."
        ),
        "formulas_latex": [
            r"\delta = \frac{0.5 h \lambda_i \Delta T_s}{\lambda_0 \Delta T_c} K_b",
            r"R_s = \Sigma \frac{\delta_j}{\lambda_j} + \frac{1}{\beta_\mu} \text{, without layers } \frac{\delta}{\lambda_i} + \frac{1}{\beta_\mu}",
            r"\beta_s = \frac{1}{R_s}, \quad h_v = \frac{\lambda_0}{\beta_s}",
            r"H = h + h_v",
        ],
    },
    "mechanical/C-9507": {
        "group": "foundation-mass-concrete",
        "slug": "c-9507-concrete-pumps-trucks",
        "featured_case": "C-9507-V1",
        "guidance": (
            "Use this to plan a large pour. A pump gives less than its maker says, because of pipes and "
            "breaks. The result says how many trucks keep it busy and how long the pour takes."
        ),
        "formulas_latex": [
            r"Q_1 = Q_m \alpha_1 \eta_w",
            r"t_r = \frac{L}{S} + T_t",
            r"N_1 = \frac{Q_1}{V} t_r, \quad N = N_1 \text{ rounded up}",
            r"Q_s = n_p Q_1, \quad N_s = n_p N_1 \text{ rounded up}",
            r"t_v = \frac{V}{Q_1}, \quad t_c = \frac{V_c}{Q_s}",
        ],
    },
    "mechanical/C-9508": {
        "group": "foundation-mass-concrete",
        "slug": "c-9508-pour-layer-time",
        "featured_case": "C-9508-V1",
        "guidance": (
            "Use this when you pour a thick slab in layers. Each layer must be covered before the one below "
            "it sets. The result gives the time you have and the pump output you need."
        ),
        "formulas_latex": [
            r"A_l = L\,B,\quad n = \left\lceil \frac{H}{t} \right\rceil \text{ (full layers)}",
            r"A_l = B\,H\,\sqrt{1 + m_f^2},\quad n = \left\lceil \frac{V}{A_l\,t} \right\rceil \text{ (sloped)}",
            r"t_i = \frac{A_l\,t}{Q},\quad t_a = t_s - t_0",
            r"\eta = \frac{t_i}{t_a},\quad Q_n = \frac{A_l\,t}{t_a}",
            r"A_{max} = \frac{Q\,t_a}{t}",
            r"V = L\,B\,H,\quad T = \frac{V}{Q}",
        ],
    },
    "mechanical/C-9509": {
        "group": "foundation-mass-concrete",
        "slug": "c-9509-foundation-quantities",
        "featured_case": "C-9509-V1",
        "guidance": (
            "Use this to order concrete and to plan the digging for a foundation. Describe the foundation as "
            "boxes on top of each other. The pit can have straight or sloped sides."
        ),
        "formulas_latex": [
            r"V_c = n \Sigma (a_i b_i h_i), \quad A_f = n \Sigma [2 (a_i + b_i) h_i]",
            r"V_b = n (a_1 + 2 e_b) (b_1 + 2 e_b) t_b",
            r"H = d + t_b, \quad A = a_1 + 2 c, \quad B = b_1 + 2 c",
            r"V_e = n \left[ A B H + k (A + B) H^2 + \frac{4}{3} k^2 H^3 \right]",
            r"V_f = V_e - V_b - V_u, \quad V_u \text{ the concrete below the ground}",
            r"a_t = A + 2 k H, \quad b_t = B + 2 k H",
            r"m_s = \rho_s V_c",
        ],
    },
    "mechanical/C-9510": {
        "group": "foundation-mass-concrete",
        "slug": "c-9510-sloped-pit-volume",
        "featured_case": "C-9510-V1",
        "guidance": (
            "Use this to find how much soil comes out of a pit with sloping sides. The pit can have benches. "
            "The result also gives the size at the top and the soil to carry away."
        ),
        "formulas_latex": [
            r"a_0 = L + 2\,c,\quad b_0 = B + 2\,c",
            r"a_i = a + 2\,e_i,\quad b_i = b + 2\,e_i \text{ (start of stage } i)",
            r"V = \sum \left(a_i\,b_i\,z_i + k_i\,(a_i + b_i)\,z_i^2 + \frac{4}{3}\,k_i^2\,z_i^3\right)",
            r"a = a_i + 2\,k_i\,z_i,\quad b = b_i + 2\,k_i\,z_i \text{ (end of stage } i)",
            r"V_b = V - V_f,\quad V_n = \frac{V_b}{k_c}",
            r"V_s = k_s\,V,\quad V_w = k_s\,(V - V_n)",
        ],
    },
    "mechanical/C-9511": {
        "group": "foundation-mass-concrete",
        "slug": "c-9511-pit-dewatering-wells",
        "featured_case": "C-9511-V1",
        "guidance": (
            "Use this when a pit goes below the ground water. Wells around the pit then pump the water away. "
            "The result gives the water per day and the number of wells."
        ),
        "formulas_latex": [
            r"r_0 = \sqrt{\frac{A}{\pi}},\quad W = \ln\left(1 + \frac{R_u}{r_0}\right)",
            r"R_u = 2\,s\,\sqrt{k\,H_a} \text{ (free)},\quad R_u = 10\,s\,\sqrt{k} \text{ (confined)},\quad s = \max(s_w,\ 10\,\text{m})",
            r"Q = \frac{\pi\,k\,(2\,H_a - s_d)\,s_d}{W} \text{ (free, full)}",
            r"Q = \frac{\pi\,k\,(H_a^2 - h^2)}{W + \frac{h_m - l}{l}\,\ln\left(1 + 0.2\,\frac{h_m}{r_0}\right)},\quad h = H_a - s_d,\quad h_m = \frac{H_a + h}{2} \text{ (free, partial)}",
            r"Q = \frac{2\,\pi\,k\,H_a\,s_d}{W} \text{ (confined, full)}",
            r"Q = \frac{2\,\pi\,k\,H_a\,s_d}{W + \frac{H_a - l}{l}\,\ln\left(1 + 0.2\,\frac{H_a}{r_0}\right)} \text{ (confined, partial)}",
            r"Q = \frac{\pi\,k\left((2\,H_0 - H_a)\,H_a - (H_0 - s_d)^2\right)}{W} \text{ (confined to free)}",
            r"q_0 = 120\,\pi\,\frac{d_s}{2}\,l\,\sqrt[3]{k}",
            r"n = \frac{1.1\,Q}{q_0} \text{, rounded up},\quad q = \frac{1.1\,Q}{n_w},\quad \eta = \frac{q}{q_0}",
            r"a_w = \frac{u}{n_w}",
        ],
    },
    "mechanical/C-9512": {
        "group": "foundation-stability",
        "slug": "c-9512-excavation-base-stability",
        "featured_case": "C-9512-V1",
        "guidance": (
            "Use this to check the bottom of a deep excavation with walls around it. Soft soil can push up "
            "from below, and so can water under pressure. The result compares the safety for each danger with "
            "the value you need."
        ),
        "formulas_latex": [
            r"N_q = \tan^2\left(45^{\circ} + \frac{\varphi}{2}\right) e^{\pi\tan\varphi},\quad N_c = \frac{N_q - 1}{\tan\varphi},\quad 5.14\ (\varphi = 0)",
            r"K_b = \frac{\gamma_{m2}\,l_d\,N_q + c\,N_c}{\gamma_{m1}\,(h + l_d) + q_0}",
            r"K_h = \frac{D\,\gamma_c}{h_w\,\gamma_w}",
            r"K_f = \frac{(2\,l_c + 0.8\,D_1)\,\gamma'}{\Delta h\,\gamma_w}",
            r"K_{bn} = 1.8,\ 1.6,\ 1.4;\quad K_{hn} = 1.1;\quad K_{fn} = 1.6,\ 1.5,\ 1.4",
            r"h_a = \frac{D\,\gamma_c}{1.1\,\gamma_w}",
            r"l_{min} = \frac{1}{2}\left(\frac{K_{fn}\,\Delta h\,\gamma_w}{\gamma'} - 0.8\,D_1\right)",
        ],
    },
    "mechanical/C-9601": {
        "group": "foundation-bearing",
        "slug": "c-9601-enlarged-footing",
        "featured_case": "C-9601-V1",
        "guidance": (
            "Use this when a building gets heavier and its footing gets new strips of concrete. The result "
            "gives the new pressure on the soil. It also shows how far to shift the footing when the load is "
            "not in the middle."
        ),
        "formulas_latex": [
            r"l = l_0 + a_1 + a_2,\quad b = b_0 + 2\,a_3,\quad A = l\,b",
            r"s_c = \frac{a_1 - a_2}{2},\quad M_n = M_k - F_k\,s_c",
            r"p_k = \frac{F_k + G_k}{A},\quad p_{kmax}, p_{kmin} = p_k \pm \frac{6\,M_n}{b\,l^2}",
            r"p_{kmax} = \frac{2\,(F_k + G_k)}{3\,b\,(l/2 - e)},\quad e = \frac{|M_n|}{F_k + G_k} > \frac{l}{6}",
            r"\eta = \max\left(\frac{p_k}{f_a},\ \frac{p_{kmax}}{1.2\,f_a}\right)",
            r"s_b = \frac{M_k}{F_k}",
            r"r_c = \frac{\max(a_1,\ a_2,\ a_3)}{h_c}",
        ],
    },
    "mechanical/C-9602": {
        "group": "foundation-settlement",
        "slug": "c-9602-added-load-settlement",
        "featured_case": "C-9602-V1",
        "guidance": (
            "Use this when an old building gets more load, such as a new storey. The result gives how much "
            "further it will settle. It keeps the old settlement and the new settlement apart."
        ),
        "formulas_latex": [
            r"s = s_0 + s_1 + s_2",
            r"\Delta p = \frac{\Delta F}{l\,b}",
            r"s_1 = \psi_s\,\Delta p \sum \frac{z_i\,\bar{\alpha}_i - z_{i-1}\,\bar{\alpha}_{i-1}}{E_i}",
            r"s_2 = s_r \text{ or } s_2 = \frac{s_0\,(1 - U)}{U} \text{ or } 0 \text{ for a building at rest}",
            r"s_f = s_1 + s_2,\quad \eta = \frac{s_f}{s_a}",
        ],
    },
    "mechanical/C-9603": {
        "group": "foundation-piles",
        "slug": "c-9603-pressed-piles",
        "featured_case": "C-9603-V1",
        "guidance": (
            "Use this when an old building needs new piles below it. The piles are pressed in piece by piece, "
            "and the building itself holds the press down. The result gives the number of piles and shows if "
            "the building is heavy enough."
        ),
        "formulas_latex": [
            r"n = \left\lceil \frac{F_k}{R_a} \right\rceil",
            r"Q_k = \frac{F_k}{n_u},\quad \eta = \frac{Q_k}{R_a}",
            r"P_p = K_p\,R_a,\quad K_p \ge 2.0",
            r"\eta_w = \frac{P_p}{W},\quad n_p = \left\lfloor \frac{W}{P_p} \right\rfloor",
            r"n_s = \left\lceil \frac{L}{l_s} \right\rceil",
            r"T_a = \frac{P_p}{n_a},\quad l_m = \max(12\,M,\ 300\,\text{mm})",
        ],
    },
    "mechanical/C-9604": {
        "group": "foundation-footings",
        "slug": "c-9604-needle-beam",
        "featured_case": "C-9604-V1",
        "guidance": (
            "Use this for a beam that passes through a wall and holds it up while you work below it. The "
            "result gives the forces in the beam and at its two supports. It also shows if the wall above the "
            "beam is strong enough."
        ),
        "formulas_latex": [
            r"P = q\,s,\quad L = a + b",
            r"R_1 = \frac{P\,b}{L} + \frac{g_b\,L}{2},\quad R_2 = \frac{P\,a}{L} + \frac{g_b\,L}{2}",
            r"M = R_1\,x_M - \frac{g_b\,x_M^2}{2} - \frac{P}{2\,t}\left\langle x_M - a + \frac{t}{2}\right\rangle^2,\quad V = 0 \text{ at } x_M",
            r"V = \max(R_1,\ R_2)",
            r"\sigma_c = \frac{P}{t\,b_b},\quad \eta = \frac{\sigma_c}{f_l}",
            r"l_n = s - b_b",
        ],
    },
    "mechanical/C-9605": {
        "group": "foundation-footings",
        "slug": "c-9605-righting-tilted-building",
        "featured_case": "C-9605-V1",
        "guidance": (
            "Use this to bring a leaning building back upright. You can lower the high side or lift the low "
            "side with jacks. The result gives how far each side must move, how long it takes and how many "
            "jacks you need."
        ),
        "formulas_latex": [
            r"\Delta i = i_0 - i_t + i_e",
            r"s_m = \Delta i\,B,\quad s_x = \Delta i\,x",
            r"u_0 = i_0\,H_g,\quad u_1 = (i_0 - \Delta i)\,H_g,\quad u_m = \Delta i\,H_g",
            r"T = \frac{s_m}{v_s}",
            r"s_j = s_m + s_e",
            r"N_a = 0.8\,N_r,\quad n \ge \frac{2.0\,Q}{N_a},\quad n \ge \frac{l_w}{1.5\,\text{m}}",
            r"Q_j = \frac{Q}{n},\quad a_j = \frac{l_w}{n}",
        ],
    },
    "mechanical/C-9606": {
        "group": "foundation-footings",
        "slug": "c-9606-old-new-concrete-shear",
        "featured_case": "C-9606-V1",
        "guidance": (
            "Use this when new concrete is cast on an old footing to make it stronger. The two parts work "
            "together only if the joint holds. The result tells you if you need dowels and how many."
        ),
        "formulas_latex": [
            r"\tau = \frac{V}{b\,h_0}",
            r"V_0 = 0.4\,\text{MPa}\cdot b\,h_0 \text{ (no dowels)}",
            r"V_u = (1.2\,f_t + 0.85\,f_{yv}\,\rho_v)\,b\,h_0,\quad \rho_v = \frac{\pi\,d^2}{4\,s\,s_b}",
            r"\rho_n = \max\left(\frac{\tau - 1.2\,f_t}{0.85\,f_{yv}},\ 0.24\,\frac{f_t}{f_{yv}}\right),\quad \rho_n = 0 \text{ for } \tau \le 0.4\,\text{MPa}",
        ],
    },
    "mechanical/C-9607": {
        "group": "foundation-piles",
        "slug": "c-9607-top-down-piles",
        "featured_case": "C-9607-V1",
        "guidance": (
            "Use this when a building goes up before its piles are in. The soil carries the first floors, and "
            "the piles help later. The result gives the share of the piles and how far the building sinks."
        ),
        "formulas_latex": [
            r"\lambda_s = \frac{(1 - \alpha_{rp})\,K_r}{K_p + K_r\,(1 - 2\,\alpha_{rp})}",
            r"P_s = F_1 + F_2 + G + \lambda_s\,F_3 - (1 - \lambda_s)(1 - U_{t2})(F_1 + F_2)",
            r"n_{min} = \frac{F_k - \xi\,f_a\,A_c}{\zeta\,Q_{uk}}",
            r"K_r = \frac{E_0\,B_c}{(1 - \nu^2)\,p_m}",
            r"K_p = n^{1 - \omega}\,k_p",
            r"\alpha_{rp} = 1 - \frac{\ln(r_r / r_p)}{\ln(r_m / r_p)}",
            r"s = s_1 - s_2 + s_3 + s_4",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
FOUNDATION_SYMBOLS = {
    "1/tan α": r"1 / \tan \alpha",
    "A'": r"A'",
    "A'/A": r"A' / A",
    "A_1e": r"A_{1e}",
    "A_B1": r"A_{B1}",
    "A_B2": r"A_{B2}",
    "A_B3": r"A_{B3}",
    "A_B4": r"A_{B4}",
    "A_B5": r"A_{B5}",
    "A_L1": r"A_{L1}",
    "A_L2": r"A_{L2}",
    "A_L3": r"A_{L3}",
    "A_L4": r"A_{L4}",
    "A_L5": r"A_{L5}",
    "A_cm": r"A_{cm}",
    "A_cs": r"A_{cs}",
    "A_dmin": r"A_{dmin}",
    "A_m1": r"A_{m1}",
    "A_m2": r"A_{m2}",
    "A_max": r"A_{max}",
    "A_min": r"A_{min}",
    "A_min1": r"A_{min1}",
    "A_min2": r"A_{min2}",
    "A_mm": r"A_{mm}",
    "A_ms": r"A_{ms}",
    "A_p1": r"A_{p1}",
    "A_pp": r"A_{pp}",
    "A_ps": r"A_{ps}",
    "A_py": r"A_{py}",
    "A_req": r"A_{req}",
    "A_s0": r"A_{s0}",
    "A_s1": r"A_{s1}",
    "A_s2": r"A_{s2}",
    "A_sb": r"A_{sb}",
    "A_sbt": r"A_{sbt}",
    "A_sc": r"A_{sc}",
    "A_sd": r"A_{sd}",
    "A_sl": r"A_{sl}",
    "A_smin": r"A_{smin}",
    "A_sp": r"A_{sp}",
    "A_st": r"A_{st}",
    "A_sv": r"A_{sv}",
    "A_sx": r"A_{sx}",
    "A_sy": r"A_{sy}",
    "A_vf": r"A_{vf}",
    "A_wl": r"A_{wl}",
    "A_x0": r"A_{x0}",
    "A_x1": r"A_{x1}",
    "A_y0": r"A_{y0}",
    "A_y1": r"A_{y1}",
    "A_θ": r"A_{\theta}",
    "A_φ": r"A_{\varphi}",
    "B'": r"B'",
    "B_min": r"B_{min}",
    "B_req": r"B_{req}",
    "C_N0": r"C_{N0}",
    "C_c1": r"C_{c1}",
    "C_c2": r"C_{c2}",
    "C_c3": r"C_{c3}",
    "C_c4": r"C_{c4}",
    "C_ci": r"C_{ci}",
    "C_cε": r"C_{c\varepsilon}",
    "C_pz": r"C_{pz}",
    "C_pτi": r"C_{si}",
    "C_rε": r"C_{r\varepsilon}",
    "C_wq": r"C_{wq}",
    "C_wγ": r"C_{w\gamma}",
    "C_z0": r"C_{z0}",
    "C_zi": r"C_{zi}",
    "C_τ": r"C_{\tau}",
    "C_φ": r"C_{\varphi}",
    "D_10": r"D_{10}",
    "D_30": r"D_{30}",
    "D_60": r"D_{60}",
    "D_IP": r"D_{IP}",
    "D_min": r"D_{min}",
    "D_r1": r"D_{r1}",
    "D_ra": r"D_{ra}",
    "E_0i": r"E_{0i}",
    "E_30": r"E_{30}",
    "E_IR": r"E_{IR}",
    "E_ci": r"E_{ci}",
    "E_lim": r"E_{lim}",
    "E_pd": r"E_{pd}",
    "E_ri": r"E_{ri}",
    "E_si": r"E_{si}",
    "E_sm": r"E_{sm}",
    "FS_bc": r"FS_{bc}",
    "F_01": r"F_{01}",
    "F_0max": r"F_{0max}",
    "F_3q": r"F_{3q}",
    "F_Rd": r"F_{Rd}",
    "F_bk": r"F_{bk}",
    "F_gi": r"F_{gi}",
    "F_max": r"F_{max}",
    "F_pu": r"F_{pu}",
    "F_req": r"F_{req}",
    "F_vS_1": r"F_{vS_1}",
    "F_vk": r"F_{vk}",
    "F_vx": r"F_{vx}",
    "F_vz": r"F_{vz}",
    "F_xg": r"F_{xg}",
    "F_xh": r"F_{xh}",
    "F_xj": r"F_{xj}",
    "F_yb": r"F_{yb}",
    "F_yc": r"F_{yc}",
    "F_yg": r"F_{yg}",
    "F_yh": r"F_{yh}",
    "F_yj": r"F_{yj}",
    "F_z0": r"F_{z0}",
    "F_zg": r"F_{zg}",
    "F_zh": r"F_{zh}",
    "F_zi": r"F_{zi}",
    "F_φ": r"F_{\varphi}",
    "G_all": r"G_{all}",
    "G_bk": r"G_{bk}",
    "G_ci": r"G_{ci}",
    "G_fk": r"G_{fk}",
    "G_gi": r"G_{gi}",
    "G_gp": r"G_{gp}",
    "G_min": r"G_{min}",
    "H_cr": r"H_{cr}",
    "H_e1": r"H_{e1}",
    "H_e2": r"H_{e2}",
    "H_ik": r"H_{ik}",
    "H_min": r"H_{min}",
    "I_lE": r"I_{lE}",
    "I_s1": r"I_{s1}",
    "I_s2": r"I_{s2}",
    "I_zp": r"I_{zp}",
    "I_ρ": r"I_{\rho}",
    "I_ψ": r"I_{\psi}",
    "J_pθ": r"J_{p\theta}",
    "J_pφ": r"J_{p\varphi}",
    "J_pψ": r"J_{p\psi}",
    "J_θ": r"J_{\theta}",
    "J_θ0": r"J_{\theta 0}",
    "J_φ": r"J_{\varphi}",
    "J_φ0": r"J_{\varphi 0}",
    "J_ψ": r"J_{\psi}",
    "K_HH": r"K_{HH}",
    "K_HM": r"K_{HM}",
    "K_IV": r"K_{IV}",
    "K_MM": r"K_{MM}",
    "K_bn": r"K_{bn}",
    "K_fn": r"K_{fn}",
    "K_free": r"K_{free}",
    "K_hn": r"K_{hn}",
    "K_min": r"K_{min}",
    "K_nc": r"K_{nc}",
    "K_px": r"K_{px}",
    "K_pz": r"K_{pz}",
    "K_pθ": r"K_{p\theta}",
    "K_pφ": r"K_{p\varphi}",
    "K_pψ": r"K_{p\psi}",
    "K_rx": r"K_{rx}",
    "K_rx0": r"K_{rx0}",
    "K_ry": r"K_{ry}",
    "K_ry0": r"K_{ry0}",
    "K_sx": r"K_{sx}",
    "K_sψ": r"K_{s\psi}",
    "K_x0": r"K_{x0}",
    "K_xj": r"K_{xj}",
    "K_y0": r"K_{y0}",
    "K_yj": r"K_{yj}",
    "K_z0": r"K_{z0}",
    "K_θ": r"K_{\theta}",
    "K_σ": r"K_{\sigma}",
    "K_φ": r"K_{\varphi}",
    "K_ψ": r"K_{\psi}",
    "L'": r"L'",
    "L_max": r"L_{max}",
    "L_min": r"L_{min}",
    "M_01": r"M_{01}",
    "M_02": r"M_{02}",
    "M_10": r"M_{10}",
    "M_11": r"M_{11}",
    "M_1e": r"M_{1e}",
    "M_2e": r"M_{2e}",
    "M_Ed": r"M_{Ed}",
    "M_Fd": r"M_{Fd}",
    "M_a1": r"M_{a1}",
    "M_a2": r"M_{a2}",
    "M_b0": r"M_{b0}",
    "M_b1": r"M_{b1}",
    "M_b2": r"M_{b2}",
    "M_be": r"M_{be}",
    "M_bm": r"M_{bm}",
    "M_bx": r"M_{bx}",
    "M_by": r"M_{by}",
    "M_c1": r"M_{c1}",
    "M_c2": r"M_{c2}",
    "M_cm": r"M_{cm}",
    "M_cr": r"M_{cr}",
    "M_cs": r"M_{cs}",
    "M_d2": r"M_{d2}",
    "M_e1": r"M_{e1}",
    "M_e2": r"M_{e2}",
    "M_gx": r"M_{gx}",
    "M_gy": r"M_{gy}",
    "M_k2": r"M_{k2}",
    "M_m1": r"M_{m1}",
    "M_m2": r"M_{m2}",
    "M_max": r"M_{max}",
    "M_min": r"M_{min}",
    "M_mm": r"M_{mm}",
    "M_ms": r"M_{ms}",
    "M_ox": r"M_{ox}",
    "M_oy": r"M_{oy}",
    "M_s1": r"M_{s1}",
    "M_s2": r"M_{s2}",
    "M_ta": r"M_{ta}",
    "M_top": r"M_{top}",
    "M_u2": r"M_{u2}",
    "M_unb": r"M_{unb}",
    "M_ux1": r"M_{ux1}",
    "M_uy1": r"M_{uy1}",
    "M_x2": r"M_{x2}",
    "M_xg": r"M_{xg}",
    "M_xi": r"M_{xi}",
    "M_y2": r"M_{y2}",
    "M_yg": r"M_{yg}",
    "M_yi": r"M_{yi}",
    "M_θ": r"M_{\theta}",
    "M_θT": r"M_{\theta T}",
    "M_φ": r"M_{\varphi}",
    "M_ψ": r"M_{\psi}",
    "N_160": r"N_{1,60}",
    "N_60": r"N_{60}",
    "N_E1": r"N_{E1}",
    "N_E2": r"N_{E2}",
    "N_Ed": r"N_{Ed}",
    "N_Ek": r"N_{Ek}",
    "N_Emax": r"N_{Emax}",
    "N_Rd": r"N_{Rd}",
    "N_Rdc": r"N_{Rdc}",
    "N_Rdp": r"N_{Rdp}",
    "N_Rds": r"N_{Rds}",
    "N_Rdsp": r"N_{Rdsp}",
    "N_Rkc": r"N_{Rkc}",
    "N_Rkm": r"N_{Rkm}",
    "N_Rkp": r"N_{Rkp}",
    "N_Rks": r"N_{Rks}",
    "N_b1": r"N_{b1}",
    "N_b2": r"N_{b2}",
    "N_c1": r"N_{c1}",
    "N_cm": r"N_{cm}",
    "N_cr": r"N_{cr}",
    "N_d2": r"N_{d2}",
    "N_f1": r"N_{f1}",
    "N_f2": r"N_{f2}",
    "N_k2": r"N_{k2}",
    "N_ka": r"N_{ka}",
    "N_kmax": r"N_{kmax}",
    "N_kmin": r"N_{kmin}",
    "N_kt": r"N_{kt}",
    "N_max": r"N_{max}",
    "N_min": r"N_{min}",
    "N_q0": r"N_{q0}",
    "N_rθ": r"N_{r\theta}",
    "N_s1": r"N_{s1}",
    "N_s2": r"N_{s2}",
    "N_t0": r"N_{t0}",
    "N_u2": r"N_{u2}",
    "N_γ": r"N_{\gamma}",
    "N_θ": r"N_{\theta}",
    "P_cr": r"P_{cr}",
    "P_cw": r"P_{cw}",
    "P_mean": r"P_{mean}",
    "P_st": r"P_{st}",
    "P_sw": r"P_{sw}",
    "P_ut": r"P_{ut}",
    "P_uz": r"P_{uz}",
    "Q_10": r"Q_{10}",
    "Q_12": r"Q_{12}",
    "Q_gn": r"Q_{gn}",
    "Q_gpk": r"Q_{gpk}",
    "Q_gsk": r"Q_{gsk}",
    "Q_max": r"Q_{max}",
    "Q_min": r"Q_{min}",
    "Q_p1": r"Q_{p1}",
    "Q_p2": r"Q_{p2}",
    "Q_p3": r"Q_{p3}",
    "Q_p4": r"Q_{p4}",
    "Q_pk": r"Q_{pk}",
    "Q_rk": r"Q_{rk}",
    "Q_s1": r"Q_{s1}",
    "Q_s2": r"Q_{s2}",
    "Q_s3": r"Q_{s3}",
    "Q_s4": r"Q_{s4}",
    "Q_sk": r"Q_{sk}",
    "Q_sr": r"Q_{sr}",
    "Q_tk": r"Q_{tk}",
    "Q_tr": r"Q_{tr}",
    "Q_u1": r"Q_{u1}",
    "Q_u2": r"Q_{u2}",
    "Q_u3": r"Q_{u3}",
    "Q_u4": r"Q_{u4}",
    "Q_ud": r"Q_{ud}",
    "Q_uk": r"Q_{uk}",
    "Q_um": r"Q_{um}",
    "Q_un": r"Q_{un}",
    "Q_up": r"Q_{up}",
    "Q_us": r"Q_{us}",
    "Q_uu": r"Q_{uu}",
    "R_2d": r"R_{2d}",
    "R_E1": r"R_{E1}",
    "R_E2": r"R_{E2}",
    "R_a1": r"R_{a1}",
    "R_a2": r"R_{a2}",
    "R_aE": r"R_{aE}",
    "R_all": r"R_{all}",
    "R_bb": r"R_{bb}",
    "R_bs": r"R_{bs}",
    "R_ep": r"R_{ep}",
    "R_hE": r"R_{hE}",
    "R_ha": r"R_{ha}",
    "R_max": r"R_{max}",
    "R_mc": r"R_{mc}",
    "R_ng": r"R_{ng}",
    "R_pl": r"R_{pl}",
    "R_sc": r"R_{sc}",
    "R_sg": r"R_{sg}",
    "R_si": r"R_{si}",
    "R_so": r"R_{so}",
    "R_ss": r"R_{ss}",
    "R_t1": r"R_{t1}",
    "R_t2": r"R_{t2}",
    "R_ta": r"R_{ta}",
    "R_tk": r"R_{tk}",
    "R_tkl": r"R_{tkl}",
    "R_ug": r"R_{ug}",
    "R_un": r"R_{un}",
    "S_avg": r"S_{avg}",
    "S_ik": r"S_{ik}",
    "S_max": r"S_{max}",
    "S_oed": r"S_{oed}",
    "S_xx": r"S_{xx}",
    "S_xy": r"S_{xy}",
    "S_yy": r"S_{yy}",
    "T_bi": r"T_{bi}",
    "T_di": r"T_{di}",
    "T_gk": r"T_{gk}",
    "T_lim": r"T_{lim}",
    "T_max": r"T_{max}",
    "T_mi": r"T_{mi}",
    "T_min": r"T_{min}",
    "T_rod": r"T_{rod}",
    "T_uk": r"T_{uk}",
    "T_yi": r"T_{yi}",
    "U_t1": r"U_{t1}",
    "U_t2": r"U_{t2}",
    "V_Ed": r"V_{Ed}",
    "V_Fd": r"V_{Fd}",
    "V_Rdc": r"V_{Rdc}",
    "V_Rdcp": r"V_{Rdcp}",
    "V_Rdm": r"V_{Rdm}",
    "V_Rds": r"V_{Rds}",
    "V_all": r"V_{all}",
    "V_eff": r"V_{eff}",
    "V_fu": r"V_{fu}",
    "V_max": r"V_{max}",
    "V_max1": r"V_{max1}",
    "V_max2": r"V_{max2}",
    "V_min": r"V_{min}",
    "V_red": r"V_{red}",
    "X_21": r"X_{21}",
    "X_22": r"X_{22}",
    "a_01": r"a_{01}",
    "a_02": r"a_{02}",
    "a_0x": r"a_{0x}",
    "a_0y": r"a_{0y}",
    "a_1x": r"a_{1x}",
    "a_1y": r"a_{1y}",
    "a_a2": r"a_{a2}",
    "a_alim": r"a_{alim}",
    "a_b2": r"a_{b2}",
    "a_blim": r"a_{blim}",
    "a_cr": r"a_{cr}",
    "a_lim": r"a_{lim}",
    "a_m1": r"a_{m1}",
    "a_m2": r"a_{m2}",
    "a_max": r"a_{max}",
    "a_min": r"a_{min}",
    "a_s1": r"a_{s1}",
    "a_s2": r"a_{s2}",
    "a_sv": r"a_{sv}",
    "a_vg": r"a_{vg}",
    "b_c1": r"b_{c1}",
    "b_cs": r"b_{cs}",
    "b_max": r"b_{max}",
    "b_min": r"b_{min}",
    "b_ms": r"b_{ms}",
    "b_req": r"b_{req}",
    "b_γ": r"b_{\gamma}",
    "c_1e": r"c_{1e}",
    "c_1f": r"c_{1f}",
    "c_2a": r"c_{2a}",
    "c_2b": r"c_{2b}",
    "c_2e": r"c_{2e}",
    "c_2f": r"c_{2f}",
    "c_AB": r"c_{AB}",
    "c_CO2": r"c_{CO2}",
    "c_Cl": r"c_{Cl}",
    "c_Mg": r"c_{Mg}",
    "c_dev": r"c_{dev}",
    "c_dur": r"c_{dur}",
    "c_max": r"c_{max}",
    "c_min": r"c_{min}",
    "c_pq": r"c_{pq}",
    "d_N1": r"d_{N1}",
    "d_bu": r"d_{bu}",
    "d_h1": r"d_{h1}",
    "d_h2": r"d_{h2}",
    "d_min": r"d_{min}",
    "d_nom": r"d_{nom}",
    "e/b": r"e / b",
    "e_0i": r"e_{0i}",
    "e_0u": r"e_{0u}",
    "e_1i": r"e_{1i}",
    "e_1t": r"e_{1t}",
    "e_max": r"e_{max}",
    "e_min": r"e_{min}",
    "e_rx": r"e_{rx}",
    "e_ry": r"e_{ry}",
    "e_xl": r"e_{xl}",
    "e_yl": r"e_{yl}",
    "f_a1": r"f_{a1}",
    "f_a2": r"f_{a2}",
    "f_aE": r"f_{aE}",
    "f_ak": r"f_{ak}",
    "f_az": r"f_{az}",
    "f_bd": r"f_{bd}",
    "f_ca": r"f_{ca}",
    "f_cb": r"f_{cb}",
    "f_cc": r"f_{cc}",
    "f_cd": r"f_{cd}",
    "f_cf": r"f_{cf}",
    "f_cia": r"f_{cia}",
    "f_ck": r"f_{ck}",
    "f_ct": r"f_{ct}",
    "f_ctd": r"f_{ctd}",
    "f_cu": r"f_{cu}",
    "f_j1": r"f_{j1}",
    "f_j2": r"f_{j2}",
    "f_j3": r"f_{j3}",
    "f_lim": r"f_{lim}",
    "f_min": r"f_{min}",
    "f_n1": r"f_{n1}",
    "f_n2": r"f_{n2}",
    "f_nm": r"f_{nm}",
    "f_nx": r"f_{nx}",
    "f_nz": r"f_{nz}",
    "f_nφ": r"f_{n\varphi}",
    "f_nψ": r"f_{n\psi}",
    "f_pc": r"f_{pc}",
    "f_pe": r"f_{pe}",
    "f_ptk": r"f_{ptk}",
    "f_py": r"f_{py}",
    "f_rb": r"f_{rb}",
    "f_req": r"f_{req}",
    "f_rk": r"f_{rk}",
    "f_rk0": r"f_{rk0}",
    "f_rt": r"f_{rt}",
    "f_si": r"f_{si}",
    "f_sk": r"f_{sk}",
    "f_so": r"f_{so}",
    "f_spa": r"f_{spa}",
    "f_spk": r"f_{spk}",
    "f_spk1": r"f_{spk1}",
    "f_stk": r"f_{stk}",
    "f_t1": r"f_{t1}",
    "f_tf": r"f_{tf}",
    "f_tk": r"f_{tk}",
    "f_tt": r"f_{tt}",
    "f_yd": r"f_{yd}",
    "f_yk": r"f_{yk}",
    "f_yv": r"f_{yv}",
    "f_ψ": r"f_{\psi}",
    "h_0n": r"h_{0n}",
    "h_cr": r"h_{cr}",
    "h_cr1": r"h_{cr1}",
    "h_ef": r"h_{ef}",
    "h_f0": r"h_{f0}",
    "h_max": r"h_{max}",
    "h_min": r"h_{min}",
    "h_r0": r"h_{r0}",
    "h_req": r"h_{req}",
    "h_s0": r"h_{s0}",
    "h_s1": r"h_{s1}",
    "h_t/d": r"h_t / d",
    "h_t1": r"h_{t1}",
    "i_lim": r"i_{lim}",
    "i_max": r"i_{max}",
    "i_min": r"i_{min}",
    "i_γ": r"i_{\gamma}",
    "k_cr": r"k_{cr}",
    "k_h1": r"k_{h1}",
    "k_ok": r"k_{ok}",
    "k_pz": r"k_{pz}",
    "k_rm": r"k_{rm}",
    "k_sc": r"k_{sc}",
    "l_0c": r"l_{0c}",
    "l_aE": r"l_{aE}",
    "l_ab": r"l_{ab}",
    "l_ac": r"l_{ac}",
    "l_b/φ": r"l_b / \varphi",
    "l_bd": r"l_{bd}",
    "l_dc": r"l_{dc}",
    "l_dh": r"l_{dh}",
    "l_ei": r"l_{ei}",
    "l_lc": r"l_{lc}",
    "l_lim": r"l_{lim}",
    "l_max": r"l_{max}",
    "l_min": r"l_{min}",
    "l_n0": r"l_{n0}",
    "l_n1": r"l_{n1}",
    "l_n2": r"l_{n2}",
    "l_pi": r"l_{pi}",
    "l_req": r"l_{req}",
    "l_rig": r"l_{rig}",
    "l_tr": r"l_{tr}",
    "l_v1": r"l_{v1}",
    "l_v2": r"l_{v2}",
    "l_ψ": r"l_{\psi}",
    "m_g1": r"m_{g1}",
    "m_g2": r"m_{g2}",
    "m_px": r"m_{px}",
    "m_pz": r"m_{pz}",
    "m_vi": r"m_{vi}",
    "m_θ": r"m_{\theta}",
    "n_b0": r"n_{b0}",
    "n_h1": r"n_{h1}",
    "n_max": r"n_{max}",
    "n_min": r"n_{min}",
    "n_s2": r"n_{s2}",
    "n_u2": r"n_{u2}",
    "p_01": r"p_{01}",
    "p_02": r"p_{02}",
    "p_0i": r"p_{0i}",
    "p_c0": r"p_{c0}",
    "p_cz": r"p_{cz}",
    "p_kmax": r"p_{kmax}",
    "p_kmin": r"p_{kmin}",
    "p_lim": r"p_{lim}",
    "p_max": r"p_{max}",
    "p_min": r"p_{min}",
    "p_sk": r"p_{sk}",
    "p_sl": r"p_{sl}",
    "q_Eg": r"q_{Eg}",
    "q_a1": r"q_{a1}",
    "q_a2": r"q_{a2}",
    "q_a3": r"q_{a3}",
    "q_a4": r"q_{a4}",
    "q_all": r"q_{all}",
    "q_an": r"q_{an}",
    "q_c0": r"q_{c0}",
    "q_c1": r"q_{c1}",
    "q_c2": r"q_{c2}",
    "q_ca": r"q_{ca}",
    "q_ccr": r"q_{ccr}",
    "q_ci": r"q_{ci}",
    "q_cp": r"q_{cp}",
    "q_dg": r"q_{dg}",
    "q_dl": r"q_{dl}",
    "q_ei": r"q_{ei}",
    "q_eq": r"q_{eq}",
    "q_eu": r"q_{eu}",
    "q_fpa": r"q_{fpa}",
    "q_fs": r"q_{fs}",
    "q_lim": r"q_{lim}",
    "q_max": r"q_{max}",
    "q_min": r"q_{min}",
    "q_net": r"q_{net}",
    "q_ns": r"q_{ns}",
    "q_nu": r"q_{nu}",
    "q_p1": r"q_{p1}",
    "q_p2": r"q_{p2}",
    "q_pa": r"q_{pa}",
    "q_pk": r"q_{pk}",
    "q_sa": r"q_{sa}",
    "q_si": r"q_{si}",
    "q_sik": r"q_{sik}",
    "q_sj": r"q_{sj}",
    "q_sja": r"q_{sja}",
    "q_sk": r"q_{sk}",
    "q_sm": r"q_{sm}",
    "q_sr": r"q_{sr}",
    "q_ss": r"q_{ss}",
    "q_su": r"q_{su}",
    "q_tr": r"q_{tr}",
    "q_u1": r"q_{u1}",
    "q_u2": r"q_{u2}",
    "q_u3": r"q_{u3}",
    "q_u4": r"q_{u4}",
    "q_ult": r"q_{ult}",
    "r_1o": r"r_{1o}",
    "r_4o": r"r_{4o}",
    "r_edge": r"r_{edge}",
    "r_max": r"r_{max}",
    "r_mid": r"r_{mid}",
    "r_min": r"r_{min}",
    "r_Δ": r"r_{\Delta}",
    "r_α": r"r_{\alpha}",
    "r_δ": r"r_{\delta}",
    "r_ρ": r"r_{\rho}",
    "r_σ": r"r_{\sigma}",
    "s'": r"s'",
    "s_10": r"s_{10}",
    "s_ax": r"s_{ax}",
    "s_ay": r"s_{ay}",
    "s_c0": r"s_{c0}",
    "s_gz": r"s_{gz}",
    "s_lim": r"s_{lim}",
    "s_max": r"s_{max}",
    "s_max2": r"s_{max2}",
    "s_min": r"s_{min}",
    "s_sp": r"s_{sp}",
    "s_u1": r"s_{u1}",
    "s_u2": r"s_{u2}",
    "s_ui": r"s_{ui}",
    "s_ut": r"s_{ut}",
    "s_γ": r"s_{\gamma}",
    "t_ai": r"t_{ai}",
    "t_bi": r"t_{bi}",
    "t_min": r"t_{min}",
    "tan θ": r"tan \theta",
    "u_11": r"u_{11}",
    "u_12": r"u_{12}",
    "u_21": r"u_{21}",
    "u_22": r"u_{22}",
    "u_2i": r"u_{2i}",
    "u_ez": r"u_{ez}",
    "u_ik": r"u_{ik}",
    "u_max": r"u_{max}",
    "u_st": r"u_{st}",
    "u_xe": r"u_{xe}",
    "u_xφ": r"u_{x\varphi}",
    "u_xψ": r"u_{x\psi}",
    "u_yψ": r"u_{y\psi}",
    "u_z1": r"u_{z1}",
    "u_ze": r"u_{ze}",
    "u_zz": r"u_{zz}",
    "u_zφ": r"u_{z\varphi}",
    "u_φ1": r"u_{\varphi 1}",
    "u_φ2": r"u_{\varphi 2}",
    "u_ψ": r"u_{\psi}",
    "v_Ed": r"v_{Ed}",
    "v_Rd": r"v_{Rd}",
    "v_Rdc": r"v_{Rdc}",
    "v_c1": r"v_{c1}",
    "v_c2": r"v_{c2}",
    "v_col": r"v_{col}",
    "v_cx": r"v_{cx}",
    "v_cy": r"v_{cy}",
    "v_lim": r"v_{lim}",
    "v_max": r"v_{max}",
    "v_pm": r"v_{pm}",
    "v_pr": r"v_{pr}",
    "v_res": r"v_{res}",
    "v_scr": r"v_{scr}",
    "w_Cl": r"w_{Cl}",
    "w_lim": r"w_{lim}",
    "w_max": r"w_{max}",
    "w_min": r"w_{min}",
    "w_op": r"w_{op}",
    "w_sat": r"w_{sat}",
    "y_50": r"y_{50}",
    "y_max": r"y_{max}",
    "y_min": r"y_{min}",
    "z/b": r"z / b",
    "z_max": r"z_{max}",
    "z_n/b": r"z_n / b",
    "z_sn": r"z_{sn}",
    "Δ": r"\Delta",
    "ΔA": r"\Delta A",
    "ΔB": r"\Delta B",
    "ΔF": r"\Delta F",
    "ΔG": r"\Delta G",
    "ΔL": r"\Delta L",
    "ΔM": r"\Delta M",
    "ΔN": r"\Delta N",
    "ΔR": r"\Delta R",
    "ΔT": r"\Delta T",
    "ΔT_1": r"\Delta T_1",
    "ΔT_2": r"\Delta T_2",
    "ΔT_c": r"\Delta T_c",
    "ΔT_d": r"\Delta T_d",
    "ΔT_i": r"\Delta T_i",
    "ΔT_m": r"\Delta T_m",
    "ΔT_s": r"\Delta T_s",
    "ΔT_u": r"\Delta T_u",
    "ΔV_0": r"\Delta V_0",
    "ΔW": r"\Delta W",
    "Δ_L": r"\Delta_L",
    "Δ_a": r"\Delta_a",
    "Δ_b": r"\Delta_b",
    "Δ_c": r"\Delta_c",
    "Δ_d": r"\Delta_d",
    "Δ_i": r"\Delta_i",
    "Δ_o": r"\Delta_o",
    "Δ_r": r"\Delta_r",
    "Δ_s": r"\Delta_s",
    "Δ_zs": r"\Delta_{zs}",
    "Δd_i": r"\Delta d_i",
    "Δf": r"\Delta f",
    "Δf'": r"\Delta f'",
    "Δf_b": r"\Delta f_b",
    "Δf_d": r"\Delta f_d",
    "Δf_v": r"\Delta f_v",
    "Δf_y": r"\Delta f_y",
    "Δh": r"\Delta h",
    "Δi": r"\Delta i",
    "Δp": r"\Delta p",
    "Δp_1": r"\Delta p_1",
    "Δp_i": r"\Delta p_i",
    "Δs": r"\Delta s",
    "Δs_a": r"\Delta s_a",
    "Δs_lim": r"\Delta s_{lim}",
    "Δt_x": r"\Delta t_x",
    "Δw_1": r"\Delta w_1",
    "Δx": r"\Delta x",
    "Δz": r"\Delta z",
    "Δκ": r"\Delta \kappa",
    "Δσ_e": r"\Delta \sigma_e",
    "Δσ_i": r"\Delta \sigma_i",
    "Δσ_s": r"\Delta \sigma_s",
    "Δσ_v": r"\Delta \sigma_v",
    "Δσ_z": r"\Delta \sigma_z",
    "Δτ": r"\Delta \tau",
    "ΣF_0": r"\Sigma F_0",
    "ΣG_g": r"\Sigma G_g",
    "ΣK_x": r"\Sigma K_x",
    "ΣK_y": r"\Sigma K_y",
    "ΣT_m": r"\Sigma T_m",
    "α": r"\alpha",
    "α_0": r"\alpha_0",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
    "α_6": r"\alpha_6",
    "α_E": r"\alpha_E",
    "α_M": r"\alpha_M",
    "α_S": r"\alpha_S",
    "α_V": r"\alpha_V",
    "α_b": r"\alpha_b",
    "α_c": r"\alpha_c",
    "α_cc": r"\alpha_{cc}",
    "α_ct": r"\alpha_{ct}",
    "α_d": r"\alpha_d",
    "α_e": r"\alpha_e",
    "α_f": r"\alpha_f",
    "α_f·f_a": r"\alpha_{f·f_a}",
    "α_h": r"\alpha_h",
    "α_i": r"\alpha_i",
    "α_m": r"\alpha_m",
    "α_max": r"\alpha_{max}",
    "α_min": r"\alpha_{min}",
    "α_n": r"\alpha_n",
    "α_p": r"\alpha_p",
    "α_r": r"\alpha_r",
    "α_rp": r"\alpha_{rp}",
    "α_s": r"\alpha_s",
    "α_spt": r"\alpha_{spt}",
    "α_t": r"\alpha_t",
    "α_u": r"\alpha_u",
    "α_v": r"\alpha_v",
    "α_w": r"\alpha_w",
    "α_z": r"\alpha_z",
    "α·h": r"\alpha ·h",
    "β": r"\beta",
    "β_0": r"\beta_0",
    "β_0x": r"\beta_{0x}",
    "β_0y": r"\beta_{0y}",
    "β_1": r"\beta_1",
    "β_1x": r"\beta_{1x}",
    "β_1y": r"\beta_{1y}",
    "β_c": r"\beta_c",
    "β_cor": r"\beta_{cor}",
    "β_d": r"\beta_d",
    "β_e": r"\beta_e",
    "β_gz": r"\beta_{gz}",
    "β_h": r"\beta_h",
    "β_hp": r"\beta_{hp}",
    "β_hs": r"\beta_{hs}",
    "β_i": r"\beta_i",
    "β_l": r"\beta_l",
    "β_lc": r"\beta_{lc}",
    "β_lp": r"\beta_{lp}",
    "β_max": r"\beta_{max}",
    "β_min": r"\beta_{min}",
    "β_p": r"\beta_p",
    "β_r": r"\beta_r",
    "β_s": r"\beta_s",
    "β_v": r"\beta_v",
    "β_z": r"\beta_z",
    "β_μ": r"\beta_{\mu}",
    "γ": r"\gamma",
    "γ'": r"\gamma'",
    "γ_0": r"\gamma_0",
    "γ_1": r"\gamma_1",
    "γ_2": r"\gamma_2",
    "γ_E": r"\gamma_E",
    "γ_F": r"\gamma_F",
    "γ_G": r"\gamma_G",
    "γ_H": r"\gamma_H",
    "γ_M": r"\gamma_M",
    "γ_Q": r"\gamma_Q",
    "γ_R1": r"\gamma_{R1}",
    "γ_R2": r"\gamma_{R2}",
    "γ_RE": r"\gamma_{RE}",
    "γ_Rd": r"\gamma_{Rd}",
    "γ_W": r"\gamma_W",
    "γ_a": r"\gamma_a",
    "γ_b": r"\gamma_b",
    "γ_c": r"\gamma_c",
    "γ_cu": r"\gamma_{cu}",
    "γ_d": r"\gamma_d",
    "γ_i": r"\gamma_i",
    "γ_i'": r"\gamma_{i'}",
    "γ_m": r"\gamma_m",
    "γ_m1": r"\gamma_{m1}",
    "γ_m2": r"\gamma_{m2}",
    "γ_p": r"\gamma_p",
    "γ_s": r"\gamma_s",
    "γ_sat": r"\gamma_{sat}",
    "γ_t": r"\gamma_t",
    "γ_u": r"\gamma_u",
    "γ_v": r"\gamma_v",
    "γ_w": r"\gamma_w",
    "γ_w1": r"\gamma_{w1}",
    "γ_x": r"\gamma_x",
    "γ_y": r"\gamma_y",
    "γ_Ω": r"\gamma_Ω",
    "γ_φ": r"\gamma_{\varphi}",
    "δ": r"\delta",
    "δ_0": r"\delta_0",
    "δ_1": r"\delta_1",
    "δ_10": r"\delta_{10}",
    "δ_1h": r"\delta_{1h}",
    "δ_60": r"\delta_{60}",
    "δ_a": r"\delta_a",
    "δ_b": r"\delta_b",
    "δ_c": r"\delta_c",
    "δ_d": r"\delta_d",
    "δ_e": r"\delta_e",
    "δ_epi": r"\delta_{epi}",
    "δ_f": r"\delta_f",
    "δ_h": r"\delta_h",
    "δ_i": r"\delta_i",
    "δ_j": r"\delta_j",
    "δ_l": r"\delta_l",
    "δ_lim": r"\delta_{lim}",
    "δ_n": r"\delta_n",
    "δ_r": r"\delta_r",
    "δ_s": r"\delta_s",
    "δ_si": r"\delta_{si}",
    "δ_v": r"\delta_v",
    "δ_zsi": r"\delta_{zsi}",
    "δ_φ": r"\delta_{\varphi}",
    "ε": r"\varepsilon",
    "ε_0": r"\varepsilon_0",
    "ε_1": r"\varepsilon_1",
    "ε_2": r"\varepsilon_2",
    "ε_50": r"\varepsilon_{50}",
    "ε_cu": r"\varepsilon_{cu}",
    "ε_m": r"\varepsilon_m",
    "ε_s": r"\varepsilon_s",
    "ε_u": r"\varepsilon_u",
    "ε_x": r"\varepsilon_x",
    "ε_y": r"\varepsilon_y",
    "ζ": r"\zeta",
    "ζ_1": r"\zeta_1",
    "ζ_2": r"\zeta_2",
    "ζ_a": r"\zeta_a",
    "ζ_c": r"\zeta_c",
    "ζ_h": r"\zeta_h",
    "ζ_h1": r"\zeta_{h1}",
    "ζ_h2": r"\zeta_{h2}",
    "ζ_l": r"\zeta_l",
    "ζ_ph": r"\zeta_{ph}",
    "ζ_pz": r"\zeta_{pz}",
    "ζ_pψ": r"\zeta_{p\psi}",
    "ζ_q": r"\zeta_q",
    "ζ_r": r"\zeta_r",
    "ζ_t": r"\zeta_t",
    "ζ_v": r"\zeta_v",
    "ζ_z": r"\zeta_z",
    "ζ_γ": r"\zeta_{\gamma}",
    "ζ_ψ": r"\zeta_{\psi}",
    "η": r"\eta",
    "η_0": r"\eta_0",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "η_3": r"\eta_3",
    "η_4": r"\eta_4",
    "η_5": r"\eta_5",
    "η_F": r"\eta_F",
    "η_G": r"\eta_G",
    "η_H": r"\eta_H",
    "η_L": r"\eta_L",
    "η_M": r"\eta_M",
    "η_N": r"\eta_N",
    "η_Nc": r"\eta_{Nc}",
    "η_Ns": r"\eta_{Ns}",
    "η_P": r"\eta_P",
    "η_S": r"\eta_S",
    "η_V": r"\eta_V",
    "η_a": r"\eta_a",
    "η_b": r"\eta_b",
    "η_b0": r"\eta_{b0}",
    "η_c": r"\eta_c",
    "η_cp": r"\eta_{cp}",
    "η_d": r"\eta_d",
    "η_d0": r"\eta_{d0}",
    "η_e": r"\eta_e",
    "η_f": r"\eta_f",
    "η_g": r"\eta_g",
    "η_h": r"\eta_h",
    "η_i": r"\eta_i",
    "η_k": r"\eta_k",
    "η_kc": r"\eta_{kc}",
    "η_ks": r"\eta_{ks}",
    "η_l": r"\eta_l",
    "η_m": r"\eta_m",
    "η_max": r"\eta_{max}",
    "η_min": r"\eta_{min}",
    "η_n": r"\eta_n",
    "η_o": r"\eta_o",
    "η_p": r"\eta_p",
    "η_q": r"\eta_q",
    "η_r": r"\eta_r",
    "η_s": r"\eta_s",
    "η_sp": r"\eta_{sp}",
    "η_t": r"\eta_t",
    "η_u": r"\eta_u",
    "η_v": r"\eta_v",
    "η_w": r"\eta_w",
    "η_x": r"\eta_x",
    "η_y": r"\eta_y",
    "η_z": r"\eta_z",
    "η_ε": r"\eta_{\varepsilon}",
    "η_θ": r"\eta_{\theta}",
    "η_σ": r"\eta_{\sigma}",
    "η_ψ": r"\eta_{\psi}",
    "θ": r"\theta",
    "θ_0": r"\theta_0",
    "θ_1": r"\theta_1",
    "θ_B": r"\theta_B",
    "θ_L": r"\theta_L",
    "θ_a": r"\theta_a",
    "θ_c": r"\theta_c",
    "θ_u": r"\theta_u",
    "θ_w": r"\theta_w",
    "κ": r"\kappa",
    "κ_0": r"\kappa_0",
    "κ_T": r"\kappa_T",
    "κ_i": r"\kappa_i",
    "κ_min": r"\kappa_{min}",
    "κ_r": r"\kappa_r",
    "λ": r"\lambda",
    "λ_0": r"\lambda_0",
    "λ_0x": r"\lambda_{0x}",
    "λ_0y": r"\lambda_{0y}",
    "λ_1": r"\lambda_1",
    "λ_1x": r"\lambda_{1x}",
    "λ_1y": r"\lambda_{1y}",
    "λ_2": r"\lambda_2",
    "λ_c": r"\lambda_c",
    "λ_d": r"\lambda_d",
    "λ_f": r"\lambda_f",
    "λ_i": r"\lambda_i",
    "λ_j": r"\lambda_j",
    "λ_p": r"\lambda_p",
    "λ_s": r"\lambda_s",
    "λ_si": r"\lambda_{si}",
    "λ_z": r"\lambda_z",
    "λ·L": r"\lambda ·L",
    "μ": r"\mu",
    "μ_1": r"\mu_1",
    "μ_g": r"\mu_g",
    "ν": r"\nu",
    "ν_M": r"\nu_M",
    "ν_x": r"\nu_x",
    "ν_y": r"\nu_y",
    "ξ": r"\xi",
    "ξ_0": r"\xi_0",
    "ξ_b": r"\xi_b",
    "ξ_e": r"\xi_e",
    "ξ_i": r"\xi_i",
    "ξ_lim": r"\xi_{lim}",
    "ξ_si": r"\xi_{si}",
    "ξ_t": r"\xi_t",
    "ξ_u": r"\xi_u",
    "ρ": r"\rho",
    "ρ_1": r"\rho_1",
    "ρ_2": r"\rho_2",
    "ρ_b": r"\rho_b",
    "ρ_c": r"\rho_c",
    "ρ_cr": r"\rho_{cr}",
    "ρ_d": r"\rho_d",
    "ρ_d1": r"\rho_{d1}",
    "ρ_dc": r"\rho_{dc}",
    "ρ_df": r"\rho_{df}",
    "ρ_dmax": r"\rho_{dmax}",
    "ρ_g": r"\rho_g",
    "ρ_i": r"\rho_i",
    "ρ_l": r"\rho_l",
    "ρ_min": r"\rho_{min}",
    "ρ_n": r"\rho_n",
    "ρ_p": r"\rho_p",
    "ρ_s": r"\rho_s",
    "ρ_t": r"\rho_t",
    "ρ_te": r"\rho_{te}",
    "ρ_u": r"\rho_u",
    "ρ_v": r"\rho_v",
    "ρ_w": r"\rho_w",
    "ρ_σ": r"\rho_{\sigma}",
    "σ": r"\sigma",
    "σ'": r"\sigma '",
    "σ'_s": r"\sigma '_s",
    "σ'_v": r"\sigma'_v",
    "σ'_z": r"\sigma'_z",
    "σ_0": r"\sigma_0",
    "σ_0i": r"\sigma_{0i}",
    "σ_1": r"\sigma_1",
    "σ_2": r"\sigma_2",
    "σ_21": r"\sigma_{21}",
    "σ_3": r"\sigma_3",
    "σ_D": r"\sigma_D",
    "σ_Rc": r"\sigma_{Rc}",
    "σ_Rp": r"\sigma_{Rp}",
    "σ_a": r"\sigma_a",
    "σ_b": r"\sigma_b",
    "σ_c": r"\sigma_c",
    "σ_c0": r"\sigma_{c0}",
    "σ_ck": r"\sigma_{ck}",
    "σ_cp": r"\sigma_{cp}",
    "σ_cs": r"\sigma_{cs}",
    "σ_ct": r"\sigma_{ct}",
    "σ_d": r"\sigma_d",
    "σ_dc": r"\sigma_{dc}",
    "σ_dt": r"\sigma_{dt}",
    "σ_e": r"\sigma_e",
    "σ_fh": r"\sigma_{fh}",
    "σ_g": r"\sigma_g",
    "σ_gd": r"\sigma_{gd}",
    "σ_h": r"\sigma_h",
    "σ_k": r"\sigma_k",
    "σ_m": r"\sigma_m",
    "σ_min": r"\sigma_{min}",
    "σ_n": r"\sigma_n",
    "σ_p": r"\sigma_p",
    "σ_p0": r"\sigma_{p0}",
    "σ_pa": r"\sigma_{pa}",
    "σ_pc": r"\sigma_{pc}",
    "σ_r": r"\sigma_r",
    "σ_s": r"\sigma_s",
    "σ_sq": r"\sigma_{sq}",
    "σ_t": r"\sigma_t",
    "σ_tl": r"\sigma_{tl}",
    "σ_v": r"\sigma_v",
    "σ_v'": r"\sigma_{v'}",
    "σ_v0": r"\sigma_{v0}",
    "σ_w": r"\sigma_w",
    "σ_x": r"\sigma_x",
    "σ_xp": r"\sigma_{xp}",
    "σ_z": r"\sigma_z",
    "σ_z1": r"\sigma_{z1}",
    "σ_z2": r"\sigma_{z2}",
    "σ_zB": r"\sigma_{zB}",
    "σ_zp": r"\sigma_{zp}",
    "σ_θ": r"\sigma_{\theta}",
    "τ": r"\tau",
    "τ_F": r"\tau_F",
    "τ_M": r"\tau_M",
    "τ_R": r"\tau_R",
    "τ_Rk": r"\tau_{Rk}",
    "τ_a": r"\tau_a",
    "τ_b": r"\tau_b",
    "τ_c1": r"\tau_{c1}",
    "τ_c2": r"\tau_{c2}",
    "τ_cr": r"\tau_{cr}",
    "τ_cx": r"\tau_{cx}",
    "τ_cy": r"\tau_{cy}",
    "τ_d": r"\tau_d",
    "τ_e": r"\tau_e",
    "τ_f": r"\tau_f",
    "τ_f0": r"\tau_{f0}",
    "τ_ft": r"\tau_{ft}",
    "τ_max": r"\tau_{max}",
    "τ_p": r"\tau_p",
    "τ_r": r"\tau_r",
    "τ_u": r"\tau_u",
    "τ_ucr": r"\tau_{ucr}",
    "τ_v": r"\tau_v",
    "φ": r"\varphi",
    "φ'": r"\varphi '",
    "φR_n": r"\varphi R_n",
    "φV_max": r"\varphi V_{max}",
    "φV_n": r"\varphi V_n",
    "φ_1": r"\varphi_1",
    "φ_2": r"\varphi_2",
    "φ_H": r"\varphi_H",
    "φ_M": r"\varphi_M",
    "φ_S": r"\varphi_S",
    "φ_b": r"\varphi_b",
    "φ_c": r"\varphi_c",
    "φ_cu": r"\varphi_{cu}",
    "φ_g": r"\varphi_g",
    "φ_i": r"\varphi_i",
    "φ_k": r"\varphi_k",
    "φ_m": r"\varphi_m",
    "φ_min": r"\varphi_{min}",
    "φ_r": r"\varphi_r",
    "φ_s": r"\varphi_s",
    "φ_t": r"\varphi_t",
    "φ_u": r"\varphi_u",
    "φ_up": r"\varphi_{up}",
    "χ_0": r"\chi_0",
    "χ_0a": r"\chi_{0a}",
    "ψ": r"\psi",
    "ψ_0": r"\psi_0",
    "ψ_b": r"\psi_b",
    "ψ_c": r"\psi_c",
    "ψ_ci": r"\psi_{ci}",
    "ψ_e": r"\psi_e",
    "ψ_g": r"\psi_g",
    "ψ_h": r"\psi_h",
    "ψ_i": r"\psi_i",
    "ψ_l": r"\psi_l",
    "ψ_p": r"\psi_p",
    "ψ_qi": r"\psi_{qi}",
    "ψ_r": r"\psi_r",
    "ψ_r0": r"\psi_{r0}",
    "ψ_s": r"\psi_s",
    "ψ_t": r"\psi_t",
    "ψ_u": r"\psi_u",
    "ψ_v": r"\psi_v",
    "ψ_w": r"\psi_w",
    "ψ_ze": r"\psi_{ze}",
    "ψ_zs": r"\psi_{zs}",
    "ψ_zw": r"\psi_{zw}",
    "ψ_φ": r"\psi_{\varphi}",
    "ω": r"\omega",
    "ω_r": r"\omega_r",
}
