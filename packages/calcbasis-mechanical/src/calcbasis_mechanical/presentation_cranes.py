"""Catalog presentation of the crane structure calculations (IDs K-1xxx to K-8xxx).

Kept apart from presentation.py, which merges it in, so that the crane batches do not collide
with edits to the other domains.
"""

CRANE_GROUPS = {
    "crane-loads": {
        "name": "Crane duty and loads",
        "name_zh": "起重机工作级别与载荷",
        "description": (
            "Group of a crane from its lifts, forces from starting, braking and slewing, slewing inertia, "
            "starting a boom, driven wheels that slip, side forces from skewing, also for each wheel, buffer "
            "forces at the end stops and between two cranes, the swing of the hook load, lifting off the "
            "ground, temperature forces in a frame, wind on the hook load, girders, frames, lattice towers "
            "and whole cranes, gusts at the head of a mobile crane, earthquake forces, hoisting and release "
            "factors, factors for drives, load tests and buffers, rail steps, loads that fall into a slack "
            "rope, collision of a rigid mast, load cases with impact and duty factors, wind and load "
            "combinations of the Japanese standard, and factors, heel and trim of ship cranes."
        ),
    },
    "crane-members": {
        "name": "Crane strength and buckling",
        "name_zh": "起重机强度与稳定",
        "description": (
            "Allowable stresses, also by the Japanese standard, combined stress, welds, friction grip bolts, "
            "web splices, leg flanges, fatigue, equivalent stress range from the load history, buckling of "
            "plate panels, and compression members: single, built-up and tapered, the mast of a stacker "
            "crane, the crosshead and side plates of a hook block, drum supports, container spreaders, beams "
            "with magnets, strength, buckling and pedestals of ship cranes, stresses from strain gauges, and "
            "strain gauge tests of booms."
        ),
    },
    "crane-girders": {
        "name": "Crane girders and wheel loads",
        "name_zh": "起重机主梁与轮压",
        "description": (
            "Wheel loads of bridge cranes, trolleys on and beside the girder, equalizer beams, wheel base, "
            "end carriages and their bolted joint to the girder, the bridge frame under skewing forces, "
            "frames, lower cross beams, overhangs, corner loads and braking of gantry cranes, semi-gantry "
            "cranes with one leg, cranes on tyres, light gantries pushed by hand, corner loads on uneven "
            "rails, largest girder moments, section properties, proportions and stresses of box girders, "
            "torsion from an offset rail and from side loads, air pressure and water in a closed box, wheel "
            "load below the rail, diaphragms, hangers of underslung runways, light rails on hangers, walkways "
            "and hand rails, festoon cables, plates that strengthen an old girder, girders with a lower end, "
            "corroded girders, lifting a sagging girder with heat, deflection and camber, camber from cutting "
            "to full load, four girders of ladle cranes, deflection of gantries with their legs, launching "
            "girders for bridges, turning a ship block with two trolleys, sideways movement of gantries, the "
            "natural frequency, and the time until a vibration dies down."
        ),
    },
    "crane-booms": {
        "name": "Booms, jibs and ropes of cranes",
        "name_zh": "起重机臂架、悬臂与拉索",
        "description": (
            "Forces in lattice and telescopic booms, sections, stresses and buckling of telescopic booms, "
            "section, slenderness and foot section of lattice booms, counterweights of luffing booms, "
            "buckling of booms on ropes, sideways and in the luffing plane, sag from the own weight, luffing "
            "cylinders, A-frames, lifting a boom off the ground, stops against falling over backward, "
            "level-luffing jibs and their forces, guide pulleys for level luffing, wall, pillar, "
            "floor-to-ceiling, articulated and wall travelling jib cranes, rollers of a pillar jib, turning a "
            "jib by hand, slewing columns and jib stresses of harbor cranes, anchor bolts of a column base, "
            "folding booms with two cylinders, stays of quay cranes, support loads of bridge girder erecting "
            "machines, guyed and stiff-leg derricks, two ship derricks on one hook, gin poles, overall "
            "buckling of lattice masts, jibs and poles, track ropes and towers of cable cranes, guyed lifting "
            "towers with jacks, the reach of a boom, and its clearance to a wide load."
        ),
    },
    "crane-towers": {
        "name": "Tower crane masts and ties",
        "name_zh": "塔式起重机塔身与附着",
        "description": (
            "Loads at the mast foot, cross bases with ballast, travelling bases on rails, cast-in anchor "
            "legs, cranes that climb inside a building and their support beams, masts and ties of "
            "construction hoists, load curve, forces in the chords and diagonals of a mast and a jib, jibs on "
            "one or two ties, luffing jibs, flat-top jibs, the tower head, bending of a chord under the "
            "trolley, balance during climbing, the counterweight, turning with the wind out of service, the "
            "sway of the mast, reactions of its ties to a building, and forces in three or four tie rods, "
            "buckling of these rods and of mast chords, and the bolts of the ties at the building."
        ),
    },
    "crane-stability": {
        "name": "Crane stability and supports",
        "name_zh": "起重机稳定性与支承",
        "description": (
            "Safety against tipping for fixed and mobile cranes and about every edge, the Japanese stability "
            "rules, tower cranes during erection, the tipping angle of mobile cranes, mobile cranes on a "
            "slope and their tipping curve, rated load from tipping load, test loads, used life of a hoist, "
            "ballast, loads on the slewing ring, roller turntables, corner loads of portal slewing cranes, "
            "leg loads of quay cranes, outrigger loads, beams and pads, driving with a load, the heel of "
            "floating cranes, ground pressure below crawler tracks and mats, track frames and cross beams of "
            "crawler cranes, support loads from a table of load cases, rails on the ground, wheel loads per "
            "metre of quay, lifts with two cranes, and brakes, rail clamps, rail skates, anchor pins, storm "
            "ropes and storm ties against the wind, and legs of hydraulic gantries."
        ),
    },
}

CRANES = {
    "mechanical/K-4111": {
        "group": "crane-booms",
        "slug": "k-4111-telescopic-boom-supports",
        "guidance": (
            "Use this for a truck crane boom that an inner cylinder and ropes extend. First run it without "
            "cylinders and ropes, then add them to see how much they change the buckling factors. The hoist "
            "rope helps to the side, because its pull points back to the foot. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-8212": {
        "group": "crane-booms",
        "slug": "k-8212-luffing-boom-report",
        "guidance": (
            "Use this as the last step of a boom design or for a quick review of a boom that exists. It runs "
            "all checks with one set of inputs and names those that fail. Run it for the longest radius, for "
            "the steepest boom and with wind. It is part of the hosted service."
        ),
    },
    "mechanical/K-3010": {
        "group": "crane-girders",
        "slug": "k-3010-box-girder-distortion",
        "guidance": (
            "Use this when the crane rail stands over one web of a box girder, or to choose the distance and "
            "thickness of the diaphragms. Without diaphragms a thin box loses its shape easily. A few thin "
            "full plates near the wheels are enough to hold it. It is part of the hosted service."
        ),
    },
    "mechanical/K-4014": {
        "group": "crane-booms",
        "slug": "k-4014-superlift-boom-mast",
        "guidance": (
            "Use this to plan a heavy lift with a superlift mast, or to see how much counterweight a longer "
            "radius needs. A larger mast radius lowers the needed weight, but it raises the pull of the back "
            "stay. Run the case without load as well, because the hanging weight must then rest on the "
            "ground. It is part of the hosted service."
        ),
    },
    "mechanical/K-6006": {
        "group": "crane-stability",
        "slug": "k-6006-turntable-frame-strength",
        "guidance": (
            "Use this for the turntable of a truck, crawler or harbour crane with two main beams. Enter the "
            "forces of one load case, first with the load and then without it. The section behind the ring "
            "often governs without load, because only the counterweight acts there. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-6101": {
        "group": "crane-stability",
        "slug": "k-6101-crossed-portal-frame",
        "guidance": (
            "Use this for the first sizing of a harbour crane portal with four legs below a slewing ring. "
            "Compare the result with and without ties, because ties lower the moment of the legs and the "
            "spread of the feet. Check the tilt of the ring against the limit of its maker. It is part of "
            "the hosted service."
        ),
    },
    "mechanical/K-6107": {
        "group": "crane-stability",
        "slug": "k-6107-quay-portal-sway",
        "guidance": (
            "Use this for the frame of a quay crane along the rail, for wind along the quay, for braking of "
            "the travel drive or to compare the sway stiffness of two designs. A higher portal beam lets "
            "taller trucks pass but makes the crane softer. The upper legs often govern. It is part of the "
            "hosted service."
        ),
    },
    "mechanical/K-6113": {
        "group": "crane-girders",
        "slug": "k-6113-unloader-bridge-girder",
        "guidance": (
            "Use this for a ship unloader, a stockyard bridge or a gantry crane with long overhangs. Look at "
            "the smallest leg loads too, because the trolley at one tip can lift the other leg. The stress "
            "range over the legs is the start of a fatigue check. It is part of the hosted service."
        ),
    },
    "mechanical/K-8007": {
        "group": "crane-stability",
        "slug": "k-8007-slewing-ring-raceway",
        "guidance": (
            "Use this to compare slewing rings or to check a ring when the crane gets a new boom. Take the "
            "allowable pressure from the maker, with a margin for supports that bend. Play raises the load "
            "of the worst ball, so run the check with the play of a worn ring too. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-2214": {
        "group": "crane-members",
        "slug": "k-2214-girder-fatigue-life",
        "guidance": (
            "Use this for a crane whose lifts are known, for example a process crane or an old crane with a "
            "log of its loads. One row for each kind of lift is enough. The worst row shows which lifts use "
            "up the life, and often a lower load or another path of the trolley there helps most. It is part "
            "of the hosted service."
        ),
    },
    "mechanical/K-2314": {
        "group": "crane-girders",
        "slug": "k-2314-web-panels-span",
        "guidance": (
            "Use this to place cross stiffeners and long stiffeners on the webs of a crane box girder. If "
            "the panels at midspan fail, a long stiffener near the top helps more than closer diaphragms. If "
            "the end panels fail, use closer stiffeners or a thicker web there. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-3012": {
        "group": "crane-girders",
        "slug": "k-3012-box-girder-sections",
        "guidance": (
            "Use this for the strength check of a welded box girder. Enter one row for midspan, one for each "
            "place where a plate gets thinner and one near the support, where shear is largest. Rows with a "
            "large reserve show where thinner plates are enough. It is part of the hosted service."
        ),
    },
    "mechanical/K-3015": {
        "group": "crane-girders",
        "slug": "k-3015-lightest-box-girder",
        "guidance": (
            "Use this for the first size of a box girder. Look at the limit that governs: if it is "
            "deflection, a higher strength of steel saves nothing, and more depth does. Then refine the "
            "plates along the span with K-3012 and the stiffeners with K-2314. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-3208": {
        "group": "crane-girders",
        "slug": "k-3208-four-truss-bridge",
        "guidance": (
            "Use this for old and light bridge cranes with a walkway beside the rail. The rail chord usually "
            "governs, because it bends between the nodes as well. Shorter panels or extra posts below the "
            "rail lower this bending more than a larger area does. It is part of the hosted service."
        ),
    },
    "mechanical/K-4013": {
        "group": "crane-booms",
        "slug": "k-4013-boom-strength-load",
        "guidance": (
            "Use this to see which part of a load chart comes from the strength of the boom, and how much "
            "side load, wind and lean take away. If the axial part is small, bending to the side governs, "
            "and a wider boom helps more than stronger chords. It is part of the hosted service."
        ),
    },
    "mechanical/K-5211": {
        "group": "crane-towers",
        "slug": "k-5211-climbing-cage-strength",
        "guidance": (
            "Use this before a tower crane climbs, or to check a repaired crossbeam or step. First bring the "
            "offset of the lifted parts close to the balance offset with K-5210. Then look at the step and "
            "its weld, because one step carries half of the crane top. It is part of the hosted service."
        ),
    },
    "mechanical/K-6005": {
        "group": "crane-stability",
        "slug": "k-6005-mobile-crane-chassis",
        "guidance": (
            "Use this for the box frame of a truck crane or all-terrain crane on its jacks. Look at the "
            "angle and the place that govern. A frame that is stiff in torsion spreads the side moment over "
            "both axles, and a soft one leaves it with the nearer and stiffer axle. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-6105": {
        "group": "crane-girders",
        "slug": "k-6105-quay-crane-girder",
        "guidance": (
            "Use this for the first sizes of girder, boom and stays of a ship-to-shore crane. Move the "
            "anchors of the stays until the sagging and hogging moments of the boom are alike. Take the "
            "loads on the legs into the wheel loads and the uplift check. It is part of the hosted service."
        ),
    },
    "mechanical/K-8207": {
        "group": "crane-stability",
        "slug": "k-8207-crane-uprating-check",
        "guidance": (
            "Use this when a plant wants a higher rated load on an old crane, or to find the load to which a "
            "weak crane must be derated. Copy one row for each check from the old calculation. The limiting "
            "row shows which part to strengthen first. It is part of the hosted service."
        ),
    },
    "mechanical/K-8211": {
        "group": "crane-girders",
        "slug": "k-8211-bridge-girder-report",
        "guidance": (
            "Use this as the last step of a girder design or for a quick review of a girder that exists. It "
            "runs all checks with one set of inputs and names those that fail. Open the single pages for the "
            "panel, section or lift that governs. It is part of the hosted service."
        ),
    },
    "mechanical/K-3210": {
        "group": "crane-girders",
        "slug": "k-3210-vierendeel-crane-girder",
        "guidance": (
            "Use this for a girder without diagonals, for example with a walkway or drives inside. If it "
            "bends too much, first compare the deflection with the one for panels that do not rack: shorter "
            "panels or stiffer posts then help more than larger chords. It is part of the hosted service."
        ),
    },
    "mechanical/K-3309": {
        "group": "crane-girders",
        "slug": "k-3309-trolley-frame-grid",
        "guidance": (
            "Use this for a trolley frame with several cross beams. Put the drum bearings, the sheaves and "
            "the gearbox in as loads on their cross beams. Leave the torsion constant of the side beams out "
            "for open sections, and give it for box sections. It is part of the hosted service."
        ),
    },
    "mechanical/K-3311": {
        "group": "crane-girders",
        "slug": "k-3311-double-girder-bridge-grid",
        "guidance": (
            "Use this when the two girders of a bridge carry different trolley loads or when the joint at "
            "the end carriage must be designed. Girders with the same load do not help each other. Take the "
            "moment at the girder end into the check of the bolted or welded joint. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-3403": {
        "group": "crane-girders",
        "slug": "k-3403-gantry-leg-plane",
        "guidance": (
            "Use this to compare leg shapes of a gantry crane or to size one leg and its sill beam. L and C "
            "legs give room for the load to pass, but their foot carries the full moment. A and U legs share "
            "it. Run braking in both directions, because the load beside the middle adds to one of them. It "
            "is part of the hosted service."
        ),
    },
    "mechanical/K-4005": {
        "group": "crane-booms",
        "slug": "k-4005-boom-second-order",
        "guidance": (
            "Use this for a long crawler or truck crane boom with side load. Start with a lean of 1 to 2 mm "
            "for each metre and the rope share from K-4004. If the moment grows by more than about a half, a "
            "stiffer boom helps more than a stronger steel. It is part of the hosted service."
        ),
    },
    "mechanical/K-4010": {
        "group": "crane-booms",
        "slug": "k-4010-boom-jib-forces",
        "guidance": (
            "Use this for a fixed or luffing jib on a lattice boom. Take the push and the cross force at the "
            "boom head into the check of the boom. A longer strut lowers the pull of the stays and the push "
            "in the jib. It is part of the hosted service."
        ),
    },
    "mechanical/K-4110": {
        "group": "crane-booms",
        "slug": "k-4110-telescopic-boom-deflection",
        "guidance": (
            "Use this for the shift of the head of a telescopic boom under load, once in the luffing plane "
            "and once to the side. If the part from play is large, longer overlaps help more than thicker "
            "plates. Take the largest moment into the check of the section. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-5002": {
        "group": "crane-towers",
        "slug": "k-5002-tower-second-order",
        "guidance": (
            "Use this for a tower crane that stands free, before the first wall tie. Run the case at work "
            "and the storm case. Give the stiffness of the base if the crane stands on soil or on a cross "
            "base, because a base that turns adds a lot to the shift of the top. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-5202": {
        "group": "crane-towers",
        "slug": "k-5202-mast-elastic-ties",
        "guidance": (
            "Use this for a tower crane that is tied to a building. Compare the top tie with the value for "
            "stiff ties: soft ties move load down to the next tie. Take the stiffness from the tie bars and "
            "the wall together, and repeat the run for every climbing stage. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-5206": {
        "group": "crane-towers",
        "slug": "k-5206-tower-crane-tie-spacing",
        "guidance": (
            "Use this at the start of a high-rise project to see how many wall ties a tower crane needs. Run "
            "the case at work and the storm case and take the smaller height. Then check the chosen ties "
            "with K-5202, because real ties and walls give way. It is part of the hosted service."
        ),
    },
    "mechanical/K-6002": {
        "group": "crane-stability",
        "slug": "k-6002-outriggers-flexible-chassis",
        "guidance": (
            "Use this for the largest outrigger load of a truck crane whose chassis twists. Leave the "
            "slewing angle out to search all angles. If you do not know the torsional stiffness, run a low "
            "and a high value and size the pads for the larger load. It is part of the hosted service."
        ),
    },
    "mechanical/K-6302": {
        "group": "crane-booms",
        "slug": "k-6302-guy-pretension",
        "guidance": (
            "Use this to choose the pretension of the guys of a derrick or lifting mast. A guy with too "
            "little pretension hangs through and holds the mast only after a large movement. If the modulus "
            "with sag is far below the modulus of the rope, raise the pretension. It is part of the hosted "
            "service."
        ),
    },
    "mechanical/K-6308": {
        "group": "crane-booms",
        "slug": "k-6308-track-rope-tension-state",
        "guidance": (
            "Use this for the track rope of a cable crane that is fixed at both ends. Run the coldest day "
            "for the largest pull and the warmest day for the largest sag. If the safety is too low, more "
            "sag lowers the pull more cheaply than a thicker rope. It is part of the hosted service."
        ),
    },
    "mechanical/K-1001": {
        "group": "crane-loads",
        "slug": "k-1001-crane-classification",
        "featured_case": "K-1001-V1",
        "guidance": (
            "Use this first when you order or design a crane: the group says how hard the crane will work, "
            "and many later choices depend on it. Write down how often it lifts each size of load over its "
            "life. A crane that seldom lifts its full load gets a lower group than one with the same number "
            "of full lifts."
        ),
        "formulas_latex": [
            r"C_T = \sum C_i, \quad K_p = \sum \frac{C_i}{C_T} \varphi_i^3, \quad \varphi_i = \frac{P_i}{P_{max}}",
            r"K_{pn} = \begin{cases} 0.125 & Q1 \\ 0.25 & Q2 \\ 0.5 & Q3 \\ 1.0 & Q4 \end{cases}, \quad K_p \le K_{pn}",
            r"\frac{C_T}{10^4} \le \begin{cases} 1.6, \; 3.2, \; 6.3 & U0, U1, U2 \\ 12.5, \; 25, \; 50 & U3, U4, U5 \\ 100, \; 200, \; 400 & U6, U7, U8 \end{cases}",
            r"A = U + Q - 2, \quad 1 \le A \le 8",
            r"C_e = K_p C_T, \quad Y = \frac{C_T}{n_y}",
        ],
    },
    "mechanical/K-1102": {
        "group": "crane-loads",
        "slug": "k-1102-crane-hoist-factors",
        "featured_case": "K-1102-V1",
        "guidance": (
            "Use this for a crane that lifts loads off the ground or drops part of them, such as a grab or a "
            "magnet crane. The hoist factor covers the jerk when the rope pulls tight. Slow hoisting at first "
            "keeps it small. If the force after a release points up, check the parts that normally only carry "
            "load downward, such as ropes, rails and hold-down bolts."
        ),
        "formulas_latex": [
            r"\varphi_1 = 1 \pm \alpha, \quad 0 \le \alpha \le 0.1",
            r"\varphi_2 = \varphi_{2min} + \beta_2 (v_h - 0.2) \le \varphi_{2max}, \quad \varphi_2 = \varphi_{2min} \ (v_h \le 0.2)",
            r"\begin{aligned} \beta_2 &= 0.2, \ 0.4, \ 0.6, \ 0.8 \\ \varphi_{2min} &= 1.00, \ 1.05, \ 1.10, \ 1.15 \\ \varphi_{2max} &= 1.3, \ 1.6, \ 1.9, \ 2.2 \ \text{(HC1 to HC4)} \end{aligned}",
            r"\varphi_3 = 1 - \frac{\Delta m}{m} (1 + \beta_3), \quad \beta_3 = 0.5 \ \text{(slow)}, \ 1.0 \ \text{(fast)}",
            r"\begin{aligned} F_2 &= \varphi_2 m g, \quad F = F_2 + (1 + \alpha) m_G g \\ F_3 &= \varphi_3 m g, \quad F_{min} = F_3 + (1 - \alpha) m_G g \end{aligned}",
        ],
    },
    "mechanical/K-1104": {
        "group": "crane-loads",
        "slug": "k-1104-crane-rail-step",
        "featured_case": "K-1104-V1",
        "guidance": (
            "Use this to see how much a poor rail joint costs. A small step at normal speed often adds more "
            "to the wheel load than people expect, because the wheel climbs it in a few milliseconds. "
            "Grinding the joint helps more than driving slowly. Take the frequency from a measurement or from "
            "the stiffness of the girder, and try a higher value too, since a stiffer crane gets a harder "
            "blow."
        ),
        "formulas_latex": [
            r"\begin{aligned} e &= \sqrt{2 r h_s - h_s^2}, \quad h = h_s, \quad \Omega = \frac{\pi}{t_0} \ \text{(step)} \\ e &= h_s, \quad h = r - \sqrt{r^2 - \frac{h_s^2}{4}}, \quad \Omega = \frac{2 \pi}{t_0} \ \text{(gap)} \end{aligned}",
            r"t_0 = \frac{e}{v}, \quad \omega = 2 \pi f, \quad \alpha = f t_0",
            r"a_0 = \frac{h}{2} \cdot \frac{\omega^2 \Omega^2}{|\omega^2 - \Omega^2|}",
            r"a_1 = \max |a_0 (\cos \Omega t - \cos \omega t)|, \quad 0 \le t \le t_0",
            r"a_2 = a_0 \sqrt{2 + 2 \cos \omega t_0} \ \text{(step)}, \quad a_2 = a_0 \sqrt{2 - 2 \cos \omega t_0} \ \text{(gap)}",
            r"\varphi_4 = 1 + \frac{\max(a_1, a_2)}{g}, \quad \varphi_{4min} = 1 - \frac{\max(a_1, a_2)}{g}, \quad P_{max} = \varphi_4 P",
        ],
    },
    "mechanical/K-1105": {
        "group": "crane-loads",
        "slug": "k-1105-crane-drive-factors",
        "featured_case": "K-1105-V1",
        "guidance": (
            "Use this after you have the drive forces of a stiff crane. A real crane swings when a drive "
            "starts or stops, so the peak force in the steel is higher than the motor force. Smooth controls "
            "keep the factor low, and hard switching brings it close to 2. Look at the load tests as well. "
            "For a crane with a low hoisting factor, the static test can load the structure more than daily "
            "work."
        ),
        "formulas_latex": [
            r"\Delta F = F_1 - F_0, \quad F = F_0 + \varphi_5 \Delta F, \quad 1 \le \varphi_5 \le 2",
            r"F_e = (\varphi_5 - 1) \Delta F, \quad a = \frac{\Delta F}{m}",
            r"\varphi_6 = 0.5 (1 + \varphi_2), \quad F_d = \varphi_6 k_d m_Q g, \quad F_s = k_s m_Q g",
            r"F_2 = \varphi_2 m_Q g, \quad \kappa = \frac{\max(F_d, F_s)}{F_2}",
            r"\begin{aligned} \varphi_7 &= 1.25 \ (\eta \le 0.5), \quad \varphi_7 = 1.25 + 0.7 (\eta - 0.5) \ (\eta > 0.5) \\ F_{Bd} &= \varphi_7 F_B \end{aligned}",
        ],
    },
    "mechanical/K-1108": {
        "group": "crane-loads",
        "slug": "k-1108-japan-crane-load-combinations",
        "featured_case": "K-1108-V1",
        "guidance": (
            "Use this for cranes that must meet the Japanese structural standard. First work out the stress "
            "at one point from each load on its own, without any factor. The page then adds the factors and "
            "compares the five combinations on the same scale. The duty factor rises when a crane lifts near "
            "its rated load most of the time or lifts very often. Repeat this for each point that could "
            "govern."
        ),
        "formulas_latex": [
            r"\begin{aligned} \psi &= 1 + 0.3 V, \quad 1.10 \le \psi \le 1.30 \ \text{(jib)} \\ \psi &= 1 + 0.6 V, \quad 1.10 \le \psi \le 1.60 \ \text{(other)} \end{aligned}",
            r"1.00 \le M \le 1.20",
            r"\sigma_1 = M (\psi \sigma_Q + \sigma_G + \sigma_H) + \sigma_T, \quad \sigma_2 = \sigma_1 + \sigma_W",
            r"\begin{aligned} \sigma_3 &= \sigma_Q + \sigma_G + \sigma_T + \sigma_E \\ \sigma_4 &= \sigma_Q + \sigma_G + \sigma_T + \sigma_C \\ \sigma_5 &= \sigma_G + \sigma_T + \sigma_S \end{aligned}",
            r"\sigma_v = \max \left( \sigma_1, \frac{\sigma_2}{1.15}, \frac{\sigma_3}{1.3}, \frac{\sigma_4}{1.3}, \frac{\sigma_5}{1.3} \right), \quad \eta = \frac{\sigma_v}{\sigma_a}",
        ],
    },
    "mechanical/K-1110": {
        "group": "crane-loads",
        "slug": "k-1110-hoisting-shock-factor",
        "featured_case": "K-1110-V1",
        "guidance": (
            "Use this to see why a load jerks when it leaves the ground. A soft girder and long ropes make "
            "the lift gentle, and a fast hoist makes it hard. The simple model with one mass is good for a "
            "first look, but the mass of the girder adds a second, faster swing on top. Compare the result "
            "with the hoisting factor of your code."
        ),
        "formulas_latex": [
            r"m_1 \ddot{y} + (c_1 + c_2) y = c_2 v t \quad \text{until } c_2 (v t - y) = m_Q g",
            r"\begin{aligned} m_1 \ddot{y} &= F - c_1 y, \quad m_Q \ddot{z} = F - m_Q g \\ F &= c_2 (v t - y - z) \end{aligned}",
            r"\begin{aligned} \omega^2 &= \frac{a + b}{2} \pm \sqrt{\frac{(a - b)^2}{4} + \frac{b c_2}{m_1}} \\ a &= \frac{c_1 + c_2}{m_1}, \quad b = \frac{c_2}{m_Q}, \quad f = \frac{\omega}{2 \pi} \end{aligned}",
            r"\begin{aligned} F_{max} &= m_Q g + c_2 (A_1 + A_2) \\ S_{max} &= m_Q g + c_1 (B_1 + B_2) \end{aligned}",
            r"\varphi_2 = \frac{F_{max}}{m_Q g}, \quad \varphi_1 = \frac{S_{max}}{m_Q g}",
            r"\varphi_0 = 1 + \frac{v}{g} \sqrt{\frac{c}{m_Q}}, \quad \frac{1}{c} = \frac{1}{c_1} + \frac{1}{c_2}",
        ],
    },
    "mechanical/K-1111": {
        "group": "crane-loads",
        "slug": "k-1111-slack-rope-drop",
        "featured_case": "K-1111-V1",
        "guidance": (
            "Use this to see why a rope must never go slack under a load. Even a fall of a few centimetres "
            "gives several times the weight, because rope and crane are stiff. Take the shortest rope that "
            "can occur, since it is the stiffest. Choose hanging for a load that is lowered and stopped at "
            "once. A slip clutch limits the force, but the hook then runs on for some way, so keep that space "
            "free."
        ),
        "formulas_latex": [
            r"G = m g, \quad x_0 = \frac{G}{c}, \quad v_1 = \sqrt{v^2 + 2 g h}",
            r"\text{slack: } F = G + \sqrt{G^2 + c m v_1^2}",
            r"\text{hanging: } F = G + v \sqrt{c m}",
            r"\psi = \frac{F}{G}, \quad x = \frac{F}{c}, \quad f = \frac{1}{2 \pi} \sqrt{\frac{c}{m}}",
            r"F_g = \min(F, F_s), \quad s = \frac{(F - G)^2 - (F_s - G)^2}{2 c (F_s - G)} \ge 0",
            r"\eta = \frac{F_g}{F_a}",
        ],
    },
    "mechanical/K-1201": {
        "group": "crane-loads",
        "slug": "k-1201-travel-inertia-force",
        "featured_case": "K-1201-V1",
        "guidance": (
            "Use this for the side bending of the bridge girders and for the drives. The harder a crane "
            "starts, the more its mass pushes back. The wheels can only pass on what their grip allows, so "
            "the driven wheels set an upper limit. If the page warns that the wheels slip, choose a longer "
            "start or drive more wheels."
        ),
        "formulas_latex": [
            r"\beta = 0.01 \sqrt{v} \; (v \text{ in m/min}), \quad H_1 = \beta m g",
            r"H_2 = 0.15 \, R_d, \quad H = \min(H_1, H_2)",
            r"t_u = t_a \text{ or table 8} (v, \text{condition}), \quad a = \frac{v}{t_u}",
            r"F_a = m a, \quad F_{\mu} = \mu R_d, \quad \eta = \frac{F_a}{F_{\mu}}",
        ],
    },
    "mechanical/K-1204": {
        "group": "crane-loads",
        "slug": "k-1204-crane-load-swing",
        "featured_case": "K-1204-V1",
        "guidance": (
            "Use this to see how far a hanging load swings when a trolley or crane starts or stops. A short "
            "ramp makes the load swing on after the drive has settled. If the ramp lasts just one period, the "
            "load hangs still again at the end. Take the largest force for the check of side loads, and keep "
            "people clear of the largest offset."
        ),
        "formulas_latex": [
            r"a = \frac{\Delta v}{t_a}, \quad T = 2 \pi \sqrt{\frac{l}{g}}, \quad \beta_m = \frac{a}{g}",
            r"\beta_a = \begin{cases} 2 \beta_m & t_a \ge T/2 \\ \beta_m \left( 1 - \cos \frac{2 \pi t_a}{T} \right) & t_a < T/2 \end{cases}",
            r"\beta_r = 2 \beta_m \left| \sin \frac{\pi t_a}{T} \right|, \quad \beta_{max} = \max(\beta_a, \beta_r)",
            r"x = l \beta, \quad F_m = m_Q a, \quad F_{max} = m_Q g \beta_{max}",
            r"t_0 = n T, \quad n = 1, 2, 3 \ldots, \quad t_0 \ge t_a",
        ],
    },
    "mechanical/K-1205": {
        "group": "crane-loads",
        "slug": "k-1205-slewing-forces",
        "featured_case": "K-1205-V1",
        "guidance": (
            "Use this for tower cranes, jib cranes and harbour cranes that turn with a load. The side force "
            "bends the jib and twists the mast. The outward force lets the load fly out a little and adds to "
            "the reach. A longer start lowers the side force, a slower turn lowers both."
        ),
        "formulas_latex": [
            r"V = 2 \pi n R",
            r"\beta = 0.006 \sqrt{V} \; (V \text{ in m/min}), \quad H_1 = \beta m g",
            r"a = \frac{V}{t_a}, \quad H_2 = m a, \quad H = \max(H_1, H_2)",
            r"F = \frac{m V^2}{R}, \quad F_r = \sqrt{H^2 + F^2}",
            r"M_z = H R, \quad \theta = \arctan \frac{F}{m g}",
        ],
    },
    "mechanical/K-1206": {
        "group": "crane-loads",
        "slug": "k-1206-slewing-inertia",
        "featured_case": "K-1206-V1",
        "guidance": (
            "Use this to size a slewing drive or brake, and to get the side force on the jib from starting "
            "and stopping. Heavy parts close to the axis hardly count, but the jib and the load do. The "
            "reduced mass lets you replace the whole crane by one mass at the jib head. A longer starting "
            "time lowers torque and side force in proportion."
        ),
        "formulas_latex": [
            r"J_0 = \sum m_i \left( r_i^2 + \frac{l_i^2}{12} \right), \quad J_Q = m_Q R^2, \quad J = J_0 + J_Q, \quad m_r = \frac{J_0}{R^2}",
            r"\omega = 2 \pi n, \quad \varepsilon = \frac{\omega}{t_a}",
            r"M_1 = J \varepsilon + M_r, \quad M_2 = J \varepsilon - M_r",
            r"F_Q = m_Q \varepsilon R, \quad F_t = \frac{J \varepsilon}{R}, \quad F_c = m_Q \omega^2 R",
            r"E = \frac{J \omega^2}{2}, \quad \varphi = \frac{\omega t_a}{2}",
        ],
    },
    "mechanical/K-1208": {
        "group": "crane-loads",
        "slug": "k-1208-luffing-inertia-force",
        "featured_case": "K-1208-V1",
        "guidance": (
            "Use this for the luffing gear and for the boom of a crane that changes its angle under load. The "
            "load at the head usually matters far more than the boom itself. With level luffing the load "
            "moves only sideways, so the gear has less to speed up. If the ratio to the moment at rest is "
            "high, start more slowly, or let the drive ramp up over a longer time."
        ),
        "formulas_latex": [
            r"a = \frac{v}{t}, \quad \varepsilon = \frac{a}{L}",
            r"J_b = m_b \left( r_b^2 + \frac{L^2}{12} \right)",
            r"\begin{aligned} J_Q &= m_Q L^2 \ \text{(with the head)} \\ J_Q &= m_Q L^2 \sin^2 \varphi \ \text{(level)} \end{aligned}",
            r"M_b = J_b \varepsilon, \quad M_Q = J_Q \varepsilon, \quad M = M_b + M_Q, \quad F_h = \frac{M}{L}",
            r"\begin{aligned} M_s &= (m_b r_b + m_Q L) g \cos \varphi \ \text{(with the head)} \\ M_s &= m_b r_b g \cos \varphi \ \text{(level)} \end{aligned}",
            r"\kappa = \frac{M}{M_s}",
            r"H_Q = m_Q a \sin \varphi, \quad V_Q = m_Q a \cos \varphi \ \text{(with the head)}, \quad F_c = \frac{m_Q v^2}{L}",
        ],
    },
    "mechanical/K-1301": {
        "group": "crane-loads",
        "slug": "k-1301-skewing-force",
        "featured_case": "K-1301-V1",
        "guidance": (
            "Use this for the end carriages, the wheel flanges and the rails of a bridge or gantry crane. A "
            "crane with a short wheel base runs skew more easily, so its wheels press harder against the "
            "rail. Run it for the largest wheel load. If the side force is too high, a longer wheel base "
            "helps most."
        ),
        "formulas_latex": [
            r"a = a_o, \quad a = a_s \text{ for more than 8 wheels on a rail without guide rollers}",
            r"\lambda = 0.15 + 0.02035 \left( \frac{l}{a} - 8 \right) \text{ for } 2.3 \le \frac{l}{a} \le 8.7, \quad \lambda = 0.034 \text{ below}",
            r"S_F = \lambda R, \quad M_h = S_F \, a",
        ],
    },
    "mechanical/K-1303": {
        "group": "crane-loads",
        "slug": "k-1303-crane-skew-slip-centre",
        "featured_case": "K-1303-V1",
        "guidance": (
            "Use this when you want the side force of every wheel and not only one total. The front guide "
            "pushes, and all wheels resist by turning the crane about one point on the way back. A longer "
            "wheel base moves that point away and lowers the force. Run it with the trolley at midspan and "
            "close to each rail. If the wheels of a pair run in step, the crane also twists along the rails."
        ),
        "formulas_latex": [
            r"\xi_2 = 1 - \xi_1, \quad f = 0.3 (1 - e^{-250 \alpha}), \quad \alpha \le 0.015",
            r"\zeta = 1 \ \text{(far wheels fixed)}, \quad \zeta = \xi_1 \ \text{(movable)}",
            r"h = \frac{\xi_1 \xi_2 l^2 \sum c_i W_i + \zeta \sum W_i e_i^2}{\zeta \sum W_i e_i}",
            r"F_{1i} = f \xi_1 W_i \left( 1 - \frac{e_i}{h} \right), \quad F_{2i} = f \xi_2 W_i \left( 1 - \frac{e_i}{h} \right) \ (0 \ \text{if movable})",
            r"S = \sum F_{1i} + \sum F_{2i}, \quad H = \sum F_{2i}, \quad \kappa = \frac{S}{\sum W_i}",
            r"K = \frac{f \xi_1 \xi_2 l \sum c_i W_i}{h}",
        ],
    },
    "mechanical/K-1306": {
        "group": "crane-loads",
        "slug": "k-1306-buffer-force",
        "featured_case": "K-1306-V1",
        "guidance": (
            "Use this to choose the buffers at the end of a crane or trolley track. Longer stroke means less "
            "force on the end stop and on the crane. A hydraulic buffer pushes with nearly the same force all "
            "the way, so it needs about half the stroke of a spring. Do not count a load that swings on "
            "ropes."
        ),
        "formulas_latex": [
            r"v = f_v v_r, \quad E_k = \frac{m v^2}{2}",
            r"s_{min} = \frac{E_k}{\xi (m a_{all} + T) - T}",
            r"s_u = s \text{ or } s_{min}, \quad \text{spring: } s_u = \frac{T + \sqrt{T^2 + 2 n c E_k}}{n c}",
            r"E_1 = \frac{E_k + T s_u}{n}, \quad F_t = \frac{n E_1}{\xi s_u}, \quad F = \frac{F_t}{n}",
            r"a = \frac{F_t - T}{m}, \quad \eta = \frac{a}{a_{all}}",
        ],
    },
    "mechanical/K-1308": {
        "group": "crane-loads",
        "slug": "k-1308-crane-collision",
        "featured_case": "K-1308-V1",
        "guidance": (
            "Use this when two cranes share one runway and could meet at speed. The collision is milder than "
            "it looks, because both cranes move away after it, so only a part of the mass counts. Compare the "
            "force with the one at the end stop, which is often larger. Spring and rubber buffers fit this "
            "page better than hydraulic ones."
        ),
        "formulas_latex": [
            r"m_e = \frac{m_1 m_2}{m_1 + m_2}, \quad v = v_1 + v_2, \quad E = \frac{m_e v^2}{2}",
            r"c = \frac{n}{1 / c_1 + 1 / c_2}",
            r"F = v \sqrt{c \, m_e}, \quad F_1 = \frac{F}{n}",
            r"u_1 = \frac{F_1}{c_1}, \quad u_2 = \frac{F_1}{c_2}",
            r"a_1 = \frac{F}{m_1}, \quad a_2 = \frac{F}{m_2}, \quad t_c = \pi \sqrt{\frac{m_e}{c}}",
            r"F_w = v_1 \sqrt{n \, c_1 m_1}",
        ],
    },
    "mechanical/K-1309": {
        "group": "crane-loads",
        "slug": "k-1309-crane-rigid-mast-collision",
        "featured_case": "K-1309-V1",
        "guidance": (
            "Use this for stacking cranes, clamp cranes and other cranes that guide the load on a stiff mast. "
            "A load on ropes would swing away, but a rigid mast passes the blow to the trolley. The force can "
            "only grow until one axle lifts, and that sets the limit. Use the largest load depth for the "
            "wheels and the smallest one for the force itself. Enter friction only if you are sure that the "
            "wheels can slip."
        ),
        "formulas_latex": [
            r"M_G = (m_t x_t + m_Q x_Q) g",
            r"H_k = \frac{M_G}{z}, \quad P = \frac{(m_t + m_Q) g}{2}",
            r"H_\mu = \mu (m_t + m_Q) g, \quad H = \min(H_k, H_\mu) \quad (H = H_k \ \text{without} \ \mu)",
            r"M = H (z - z_1), \quad a = \frac{H_k}{m_t + m_Q}",
        ],
    },
    "mechanical/K-1312": {
        "group": "crane-loads",
        "slug": "k-1312-crane-earthquake-force",
        "featured_case": "K-1312-V1",
        "guidance": (
            "Use this for cranes in earthquake regions, both across the rails and along them. Run it once for "
            "each direction, because a gantry crane is often narrow along its rails. A crane that stands on "
            "four corners rarely tips at 20 percent, but a tall crane on a narrow base can. If friction is "
            "not enough, the wheel flanges or storm anchors take the force, so check them for it."
        ),
        "formulas_latex": [
            r"m_G = \sum m_i, \quad H = k m_G g, \quad M = k g \sum m_i h_i, \quad h_s = \frac{M}{H}",
            r"V_2 = \frac{g (\sum m_i x_i + m_Q x_Q)}{B}, \quad V_1 = (m_G + m_Q) g - V_2",
            r"\begin{aligned} \Delta V &= \frac{M}{B}, \quad V_{max} = \max(V_1, V_2) + \Delta V \\ V_{min} &= \min(V_1, V_2) - \Delta V \end{aligned}",
            r"k_t = \frac{k \min(V_1, V_2)}{\Delta V}",
            r"\mu_0 = \frac{H}{(m_G + m_Q) g}, \quad \nu_s = \frac{\mu}{\mu_0}",
        ],
    },
    "mechanical/K-1401": {
        "group": "crane-loads",
        "slug": "k-1401-service-wind",
        "featured_case": "K-1401-V2",
        "guidance": (
            "Use this for the wind that a crane must work in, and before you lift something light and large, "
            "such as a panel or a blade. The design counts on a small wind force on the load. A large area "
            "catches much more, so the lift has to stop at a lower wind speed than the crane itself allows."
        ),
        "formulas_latex": [
            r"p = 125, \; 250 \text{ or } 500 \text{ Pa at } 14, \; 20 \text{ or } 28.5 \text{ m/s}, \quad \text{otherwise } p = 0.613 \, v_s^2",
            r"f_{min} = 0.015, \; 0.03 \text{ or } 0.06 \cdot m g, \quad g = 10 \text{ m/s}^2",
            r"f_A = A \, p \, C_f, \quad f = \max(f_{min}, f_A)",
            r"\theta = \arctan \frac{f}{9.80665 \, m}",
            r"v_{max} = \sqrt{\frac{f_{min}}{0.613 \, A \, C_f}}",
        ],
    },
    "mechanical/K-1402": {
        "group": "crane-loads",
        "slug": "k-1402-member-wind-force",
        "featured_case": "K-1402-V1",
        "guidance": (
            "Use this for each part of a crane that stands in the wind: girders, legs, booms, cabs. Slender "
            "parts catch more wind for their area than short ones, and tubes less than angles. For two "
            "girders side by side, enter both at once: the second one stands partly in the shelter of the "
            "first."
        ),
        "formulas_latex": [
            r"p = 0.613 \, v_s^2",
            r"A = b l \text{ for members and houses}, \quad A = \varphi b l \text{ for lattice frames}",
            r"C_f = \text{table 2} \left( \frac{l}{b}, \frac{b}{d}, D v_s \right), \quad \text{frames } 1.7, \; 1.2 \text{ or } 0.8, \quad \text{houses } 1.1",
            r"F_1 = A \, p \, C_f \sin^2 \theta",
            r"k_n = 1 + \eta + \sum_{k=2}^{n-1} \max \left( \eta^{\min(k, 8)}, \; 0.10 \right), \quad \eta = \text{table 3} \left( \frac{a}{b}, \varphi \right)",
            r"F = k_n F_1",
        ],
    },
    "mechanical/K-1404": {
        "group": "crane-loads",
        "slug": "k-1404-lattice-tower-wind",
        "featured_case": "K-1404-V1",
        "guidance": (
            "Use this for the mast of a tower crane or another square lattice tower. The front and the rear "
            "face both catch wind, and a wind on a corner gives a fifth more. Take the moment to the "
            "foundation or to the stability check. For storms, split the tower into parts, because the wind "
            "is stronger higher up."
        ),
        "formulas_latex": [
            r"p = 0.613 \, v_s^2, \quad A = \varphi b H",
            r"C_f = \begin{cases} 1.7 \, (1 + \eta) & \text{flat members} \\ 1.2 \, (1 + \eta) & \text{tubes, } D v_s < 6 \text{ m}^2/\text{s} \\ 1.4 & \text{tubes, } D v_s \ge 6 \text{ m}^2/\text{s} \end{cases}",
            r"F_f = A \, p \, C_f, \quad w = \frac{F_f}{H}, \quad F_c = 1.2 \, F_f",
            r"M_f = \frac{F_f H}{2}, \quad M_c = \frac{F_c H}{2}",
        ],
    },
    "mechanical/K-1406": {
        "group": "crane-loads",
        "slug": "k-1406-crane-total-wind",
        "featured_case": "K-1406-V2",
        "guidance": (
            "Use this to add up the wind on all parts of a crane before you check drives, rail clamps and "
            "tipping. Enter each part once with its area from both directions. A leg that stands behind "
            "another one gets a smaller coefficient, because the front leg shelters it. Wind at an angle "
            "never gives more total force than the worse straight direction, but it loads the corner of the "
            "crane from two sides."
        ),
        "formulas_latex": [
            r"p_i = 0.613 (k_i v)^2, \quad p = 0.613 v^2",
            r"F_1 = \sum p_i A_{1i} C_{1i}, \quad M_1 = \sum p_i A_{1i} C_{1i} h_i",
            r"\begin{aligned} F &= F_1 \cos^2 \beta + F_2 \sin^2 \beta \\ M &= M_1 \cos^2 \beta + M_2 \sin^2 \beta, \quad h_w = \frac{M}{F} \end{aligned}",
            r"F_a = F \cos \beta, \quad F_b = F \sin \beta, \quad M_a = M \cos \beta, \quad M_b = M \sin \beta",
        ],
    },
    "mechanical/K-1408": {
        "group": "crane-loads",
        "slug": "k-1408-mobile-crane-gust",
        "featured_case": "K-1408-V1",
        "guidance": (
            "Use this before you lift with a long jib on a windy day. The weather report gives a mean wind at "
            "10 m height, but the crane feels short gusts at the jib head, and these can be almost twice as "
            "fast. Enter the limit of the load chart to see at which reported wind you must stop. Large flat "
            "loads catch more wind than the chart assumes, so enter their real area."
        ),
        "formulas_latex": [
            r"v_z = k_z v_m, \quad k_z = \left( \frac{z}{10} \right)^{0.14} + 0.4, \quad q_z = 0.625 v_z^2",
            r"v_{10} = 1.4 v_m, \quad v_{mp} = \frac{v_a}{k_z}, \quad v_{p10} = 1.4 v_{mp}",
            r"F_s = q_z c_f A, \quad \kappa = 1 - \frac{F_J}{F_s}",
            r"F_J = \frac{c_f A}{z - z_0} \int_{z_0}^{z} q(\zeta) \, d\zeta",
            r"M_J = \frac{c_f A}{z - z_0} \int_{z_0}^{z} q(\zeta) (\zeta - z_0) \, d\zeta",
            r"F_Q = q_z c_Q a_Q m_Q",
        ],
    },
    "mechanical/K-1409": {
        "group": "crane-loads",
        "slug": "k-1409-japan-crane-wind",
        "featured_case": "K-1409-V1",
        "guidance": (
            "Use this for one part of a crane at a time: a girder, a leg, a jib or a cab. The storm pressure "
            "is almost twelve times the pressure at work, so the parked crane often decides anchors and "
            "ballast. Enter only the steel area of a truss, not the area of its outline. If a second girder "
            "stands behind the first one, a shielding factor of 1 is safe but heavy."
        ),
        "formulas_latex": [
            r"q_w = 83 \sqrt[4]{h}, \quad q_s = 980 \sqrt[4]{h}, \quad q_a = 1180 \sqrt[4]{h}, \quad h \ge 16",
            r"C = C(\varphi), \ C(\lambda) \ \text{or} \ C(k), \quad k = D \sqrt{q_s}",
            r"A_e = A + \eta A_2",
            r"W_w = q_w C A_e, \quad W_s = q_s C A_e, \quad W_a = q_a C A_e",
        ],
    },
    "mechanical/K-1413": {
        "group": "crane-loads",
        "slug": "k-1413-gantry-frame-temperature",
        "featured_case": "K-1413-V1",
        "guidance": (
            "Use this for gantry frames whose feet cannot slide, such as cranes on wheels with tight flanges "
            "or frames bolted to the ground. Low, stiff legs on a long span suffer most. If the force is too "
            "large, let one leg hinge or give its wheels some play. Take the change of temperature from the "
            "day the frame was built, not from freezing point."
        ),
        "formulas_latex": [
            r"\delta = \alpha_T \Delta T \, l, \quad k_b = \frac{E I_b}{l}, \quad k_c = \frac{E I_c}{h}",
            r"H = \frac{\delta}{\frac{2 h^2}{3 k_c} + \frac{h^2}{k_b}}, \quad M_1 = H h, \quad M_2 = 0 \quad \text{(pinned)}",
            r"\theta = \frac{3 k_c \delta}{2 h (2 k_c + k_b)}, \quad M_1 = 2 k_b \theta \quad \text{(fixed)}",
            r"M_2 = \frac{3 k_c \delta}{h} - 2 k_c \theta, \quad H = \frac{M_1 + M_2}{h}",
            r"\sigma_c = \frac{\max(M_1, M_2)}{W_c}, \quad \sigma_b = \frac{M_1}{W_b}",
        ],
    },
    "mechanical/K-1504": {
        "group": "crane-loads",
        "slug": "k-1504-crane-load-cases",
        "featured_case": "K-1504-V1",
        "guidance": (
            "Use this after you know the stress from each single load at one point of a member. The page "
            "forms the three load cases, tries every sign and also the empty hook. A member that the load "
            "relieves, such as a back tie, can get its worst stress when the load is set down or in a storm. "
            "Case I often counts for busy cranes, and case III for light ones."
        ),
        "formulas_latex": [
            r"\text{case I:} \quad \sigma = M (\sigma_G + x \sigma_L \pm \sigma_H), \quad x = 0, 1, \Psi",
            r"x = \frac{1 - \Psi}{2} \quad (\sigma_G \sigma_L < 0)",
            r"\text{case II:} \quad \sigma = M (\sigma_G + x \sigma_L \pm \sigma_H) \pm \sigma_W \pm \sigma_T",
            r"\begin{aligned} \text{case III:} \quad \sigma &= \sigma_G \pm \sigma_S, \quad \sigma_G \pm \sigma_B, \quad \sigma_G + \sigma_L \pm \sigma_B, \\ \sigma &= \sigma_G + \max(\Psi \rho_1, \rho_2) \sigma_L \end{aligned}",
            r"\begin{aligned} \sigma_a &= \min \left( \frac{f_y}{k_y}, \frac{f_u}{k_u} \right) \\ k_y &= 1.5, 1.3, 1.15, \quad k_u = 1.8, 1.5, 1.4 \end{aligned}",
            r"\eta_j = \frac{\max(\sigma_{tj}, 1.15 \sigma_{cj})}{\sigma_a}, \quad \eta = \max(\eta_1, \eta_2, \eta_3)",
        ],
    },
    "mechanical/K-2002": {
        "group": "crane-members",
        "slug": "k-2002-allowable-stresses",
        "featured_case": "K-2002-V1",
        "guidance": (
            "Start a strength check here. The load case sets the safety: normal work needs the most, a rare "
            "event such as a storm or a test the least. Take the basic stress to the pages on girders, welds "
            "and members. For bolts and pins, enter the strength of the bolt or pin, not of the plate."
        ),
        "formulas_latex": [
            r"\sigma_a = \min \left( \frac{f_y}{k_y}, \frac{f_u}{k_u} \right), \quad (k_y, k_u) = \begin{cases} (1.5, \; 1.8) & \text{I} \\ (1.3, \; 1.5) & \text{II} \\ (1.15, \; 1.4) & \text{III} \end{cases}",
            r"\sigma_{ca} = \frac{\sigma_a}{1.15}, \quad \tau_a = \frac{\sigma_a}{\sqrt{3}}, \quad \tau_{wa} = \frac{\sigma_a}{\sqrt{2}}",
            r"\sigma_{ba} = 1.4 \, \sigma_a, \quad \sigma_{sa} = 0.5 \, \sigma_{ba}",
            r"\tau_{fa} = 0.21 \, \sigma_a, \quad \sigma_{na} = 0.6 \, \sigma_a, \quad \tau_{na} = 0.35 \, \sigma_a",
        ],
    },
    "mechanical/K-2003": {
        "group": "crane-members",
        "slug": "k-2003-japan-crane-stress",
        "featured_case": "K-2003-V1",
        "guidance": (
            "Use this to get all the permissible stresses for one steel at once, and compare them with the "
            "stresses from the load combinations. High yield steels are often limited by their tensile "
            "strength, so a higher yield strength brings less than you expect. Choose class A for welds only "
            "if the standard lists your steel grade. Take the buckling factor for the same steel, because it "
            "differs between grades."
        ),
        "formulas_latex": [
            r"\sigma_a = \min \left( \frac{f_y}{1.5}, \frac{f_u}{1.8} \right)",
            r"\sigma_t = k \sigma_a, \quad k = 1, \ 1.15, \ 1.3",
            r"\sigma_c = \frac{\sigma_t}{1.15}, \quad \tau = \frac{\sigma_t}{\sqrt{3}}, \quad \sigma_d = 1.42 \sigma_t",
            r"\sigma_k = \sigma_c \ (\lambda < 20), \quad \sigma_k = \frac{\sigma_c}{\omega} \ (20 \le \lambda \le 200)",
            r"\begin{aligned} \sigma_{wt} &= 0.84 \sigma_t, \quad \sigma_{wc} = 0.945 \sigma_c \\ \tau_w &= \tau_f = 0.84 \tau \ \text{(class A)} \end{aligned}",
            r"\begin{aligned} \sigma_{wt} &= 0.80 \sigma_t, \quad \sigma_{wc} = 0.90 \sigma_c \\ \tau_w &= \tau_f = 0.80 \tau \ \text{(class B)} \end{aligned}",
        ],
    },
    "mechanical/K-2007": {
        "group": "crane-members",
        "slug": "k-2007-ship-crane-strength",
        "featured_case": "K-2007-V1",
        "guidance": (
            "Use this for one point of a jib, mast or frame of a ship crane that a classification society "
            "approves. Put the dynamic factors into the stresses first, and then choose the load case that "
            "fits. High strength steel gives less than you may expect, because the tensile strength also "
            "limits the design stress. For a member in compression, run both directions of buckling and keep "
            "the worse one."
        ),
        "formulas_latex": [
            r"\begin{aligned} R_e &= \min(R_{eH}, R_m / 1.2), \quad \sigma_a = \eta R_e \\ \eta &= 0.67 \ \text{(no wind)}, \ 0.75 \ \text{(wind)}, \ 0.90 \ \text{(exceptional)} \end{aligned}",
            r"\text{tension: } \sigma_v = \sqrt{(\sigma_N + \sigma_b)^2 + 3 \tau^2} \le \sigma_a",
            r"\text{compression: } \sigma_v = \sqrt{(\omega |\sigma_N| + \sigma_b)^2 + 3 \tau^2} \le \sigma_a",
            r"\lambda = \frac{S}{i}, \quad \lambda_r = \lambda \sqrt{\frac{R_e}{235}}, \quad \omega = 1 \ (\lambda_r < 20)",
            r"\begin{aligned} A &= 112.8 \cdot 10^{-6} \lambda_r^2, \quad B = 0.5 (1 + A) + \zeta (\sqrt{A} - 0.2) \\ \omega &= B + \sqrt{B^2 - A}, \quad \zeta = 0.1 \ \text{(closed)}, \ 0.17 \ \text{(open)} \end{aligned}",
            r"\tau_a = \frac{\sigma_a}{\sqrt{3}}, \quad \sigma_{ca} = \frac{\sigma_a}{\omega}",
        ],
    },
    "mechanical/K-2010": {
        "group": "crane-members",
        "slug": "k-2010-crane-combined-stress",
        "featured_case": "K-2010-V1",
        "guidance": (
            "Use this after the pages for bending, wheel pressure and torsion of a girder. The upper edge of "
            "the web below the wheel is often the worst place, because pressure from the wheel meets the "
            "bending stress there. Enter the stresses of one moment in time, with their signs. A pull along "
            "the girder with pressure across it raises the equivalent stress."
        ),
        "formulas_latex": [
            r"\sigma_v = \sqrt{\sigma_x^2 + \sigma_y^2 - \sigma_x \sigma_y + 3 \tau^2}",
            r"\sigma_{1,2} = \frac{\sigma_x + \sigma_y}{2} \pm \sqrt{\frac{(\sigma_x - \sigma_y)^2}{4} + \tau^2}",
            r"\tau_{max} = \tfrac{1}{2} \max(|\sigma_1 - \sigma_2|, |\sigma_1|, |\sigma_2|)",
            r"\sigma_a = \frac{R_e}{\nu}, \quad \nu_v = \frac{R_e}{\sigma_v}",
            r"U = \max \left( \frac{\sigma_v}{k \sigma_a}, \frac{|\sigma_x|}{\sigma_a}, \frac{|\sigma_y|}{\sigma_a}, \frac{\sqrt{3} |\tau|}{\sigma_a} \right)",
        ],
    },
    "mechanical/K-2101": {
        "group": "crane-members",
        "slug": "k-2101-weld-combined-stress",
        "featured_case": "K-2101-V1",
        "guidance": (
            "Use this for a bracket, an end plate or the long weld between flange and web. Work out the "
            "section values of the weld lines first, with the throat as the width. Then check the points that "
            "matter: far out for bending, and the end of the web weld for bending and shear together."
        ),
        "formulas_latex": [
            r"\sigma_b = \frac{M y}{I}, \quad \sigma_n = \frac{N}{A_w}, \quad \sigma = \sigma_b + \sigma_n",
            r"\tau = \frac{V S}{I a} \text{ with } S \text{ and } a, \quad \text{otherwise } \tau = \frac{V}{A_s}",
            r"\sigma_v = \sqrt{\sigma^2 + 2 \tau^2}, \quad \eta = \frac{\sigma_v}{\sigma_a}",
            r"\tau_{wa} = \frac{\sigma_a}{\sqrt{2}}, \quad \eta_{\tau} = \frac{\tau}{\tau_{wa}}",
        ],
    },
    "mechanical/K-2105": {
        "group": "crane-members",
        "slug": "k-2105-crane-friction-bolts",
        "featured_case": "K-2105-V5",
        "guidance": (
            "Use this for site joints of booms, masts and girders that must not slip. The bolts press the "
            "plates together, and friction carries the load, so the surfaces matter as much as the bolts. "
            "Paint or oil in the joint spoils it. Check the tightening torque on a sample, since dry or "
            "greased threads change it a lot."
        ),
        "formulas_latex": [
            r"F = 0.8 \, \sigma_E A_s \text{ or } 0.7 \, \sigma_E A_s",
            r"P_t = 1.1 \, C d F",
            r"T_1 = \frac{\mu F}{\nu}, \quad \nu = 1.5,\ 1.33,\ 1.1",
            r"T = m T_1, \quad n_{req} = \lceil N / T \rceil",
            r"\sigma_{Rmin} = 1.15,\ 1.12,\ 1.10 \cdot \sigma_E",
        ],
    },
    "mechanical/K-2107": {
        "group": "crane-members",
        "slug": "k-2107-crane-web-splice-bolts",
        "featured_case": "K-2107-V1",
        "guidance": (
            "Use this where a long crane girder is bolted together on site. The web carries only its share of "
            "the moment, and the flange splice takes the rest. For a box girder run it for one web with half "
            "of the shear force. More rows help more than more bolt lines, because the outer rows have the "
            "longest lever arm. Place the splice away from midspan if you can."
        ),
        "formulas_latex": [
            r"M_w = M \frac{I_w}{I}",
            r"\begin{aligned} n &= n_r n_c, \quad y_j = e + \left( j - \frac{n_r + 1}{2} \right) p \\ y_n &= \max |y_j|, \quad S_y = n_c \sum y_j^2 \end{aligned}",
            r"R_F = \frac{F}{n}, \quad R_M = \frac{M_w y_n}{S_y}, \quad R = \sqrt{R_F^2 + R_M^2}",
            r"R_r = R_a \frac{y_n}{y_f} \ \text{(reduced)}, \quad R_r = R_a \ \text{(not reduced)}, \quad \eta = \frac{R}{R_r}",
        ],
    },
    "mechanical/K-2201": {
        "group": "crane-members",
        "slug": "k-2201-fatigue-stress-range",
        "featured_case": "K-2201-V1",
        "guidance": (
            "Use this for each welded detail of a crane that works often. Cracks start at welds, and they "
            "grow with every lift, even if the stress looks harmless. What counts is the change between the "
            "largest and the smallest stress. If a detail fails, grind the weld, move it to a quieter place "
            "or make the plate thicker."
        ),
        "formulas_latex": [
            r"\Delta \sigma = \sigma_{max} - \sigma_{min}, \quad \Delta \tau = \tau_{max} - \tau_{min}, \quad K = \frac{\sigma_{\text{smaller}}}{\sigma_{\text{larger}}}",
            r"F_J = \begin{cases} 1.5 & a \\ 1.3 & b \\ 1.0 & c \\ 0.7 & d \end{cases}, \quad F_L = \text{table 20} (\text{group}, \text{class})",
            r"\Delta \sigma_a = F_J F_L \sigma_d",
            r"\Delta \tau_a = \frac{F_J F_L \sigma_d}{\sqrt{3}} \text{ in the plate}, \quad \Delta \tau_a = \frac{F_J(a) \, F_L(a) \, \sigma_d}{\sqrt{2}} \text{ in the weld}",
            r"\eta = \max \left( \frac{\Delta \sigma}{\Delta \sigma_a}, \frac{\Delta \tau}{\Delta \tau_a} \right)",
        ],
    },
    "mechanical/K-2208": {
        "group": "crane-members",
        "slug": "k-2208-crane-equivalent-stress-range",
        "featured_case": "K-2208-V2",
        "guidance": (
            "Use this when you know the lifts of a crane and want to check one welded detail. Work out the "
            "stress range of the detail for each group of lifts first, with the page for section stresses. "
            "Mind the repeats: a detail near the rail can see a full range for every trolley wheel. The "
            "heaviest group causes most of the damage, even if it is rare."
        ),
        "formulas_latex": [
            r"N = C \sum p_i n_i",
            r"k_m = \frac{\sum p_i n_i \left( \Delta\sigma_i / \Delta\sigma_{max} \right)^m}{\sum p_i n_i}",
            r"\Delta\sigma_e = \Delta\sigma_{max} \, k_m^{1/m}",
            r"\Delta\sigma_{E2} = \Delta\sigma_e \left( \frac{N}{2 \cdot 10^6} \right)^{1/m}",
            r"D = \left( \frac{\gamma \Delta\sigma_{E2}}{\Delta\sigma_C} \right)^m, \quad U = \frac{\gamma \Delta\sigma_{E2}}{\Delta\sigma_C}, \quad C_{max} = \frac{C}{D}",
        ],
    },
    "mechanical/K-2301": {
        "group": "crane-members",
        "slug": "k-2301-plate-panel-buckling",
        "featured_case": "K-2301-V1",
        "guidance": (
            "Use this for each field of the web and of the compression flange between two stiffeners. Thin "
            "plates bulge out before the steel yields. Bending is much less dangerous than even compression, "
            "so enter the stress ratio with care. If a panel fails, add a stiffener to make it narrower. That "
            "often saves more steel than a thicker plate."
        ),
        "formulas_latex": [
            r"\alpha = \frac{a}{b}, \quad \sigma_c = \frac{\pi^2 E}{12 (1 - 0.3^2)} \left( \frac{t}{b} \right)^2",
            r"0 \le \psi \le 1: \quad K_{\sigma} = \begin{cases} \dfrac{8.4}{\psi + 1.1} & \alpha \ge 1 \\ \left( \alpha + \dfrac{1}{\alpha} \right)^2 \dfrac{2.1}{\psi + 1.1} & \alpha < 1 \end{cases}",
            r"\psi \le -1: \quad K_{\sigma} = \begin{cases} 23.9 & \alpha \ge 2/3 \\ 15.87 + \dfrac{1.87}{\alpha^2} + 8.6 \, \alpha^2 & \alpha < 2/3 \end{cases}",
            r"-1 < \psi < 0: \quad K_{\sigma} = (1 + \psi) K_{\sigma}(0) - \psi K_{\sigma}(-1) + 10 \psi (1 + \psi)",
            r"K_{\tau} = \begin{cases} 5.34 + 4 / \alpha^2 & \alpha \ge 1 \\ 4 + 5.34 / \alpha^2 & \alpha < 1 \end{cases}",
            r"\sigma_{1ki} = K_{\sigma} \sigma_c, \quad \tau_{ki} = K_{\tau} \sigma_c, \quad \sigma_v = \sqrt{\sigma_1^2 + 3 \tau^2}",
            r"x = \frac{\sigma_1}{\sigma_{1ki}}, \; y = \frac{\tau}{\tau_{ki}}, \quad \sigma_{vki} = \frac{\sigma_v}{\frac{1 + \psi}{4} x + \sqrt{\left( \frac{3 - \psi}{4} x \right)^2 + y^2}}",
            r"\sigma_u = \min(\sigma_{vki}, f_y), \quad s = \frac{\sigma_u}{\sigma_v}, \quad \eta = \frac{s_{req}}{s}",
            r"\text{between stiffeners: } s_{req} = \begin{cases} 1.5 + 0.075 \, (\psi - 1) & \text{I} \\ 1.35 + 0.05 \, (\psi - 1) & \text{II} \\ 1.25 + 0.025 \, (\psi - 1) & \text{III} \end{cases}",
            r"\text{whole plate: } s_{req} = \begin{cases} 1.71 + 0.18 \, (\psi - 1) & \text{I} \\ 1.5 + 0.125 \, (\psi - 1) & \text{II} \\ 1.35 + 0.075 \, (\psi - 1) & \text{III} \end{cases}",
            r"t_{min} = t \sqrt{\frac{s_{req} \sigma_v}{\sigma_{vki}}}",
        ],
    },
    "mechanical/K-2309": {
        "group": "crane-girders",
        "slug": "k-2309-box-girder-proportions",
        "featured_case": "K-2309-V1",
        "guidance": (
            "Use this at the start of a box girder, before you calculate stresses in detail. It tells you if "
            "the girder is deep and wide enough for its span, and if the plates are thick enough not to "
            "buckle. If only the web fails, one stiffener along the web costs less than a thicker plate."
        ),
        "formulas_latex": [
            r"\frac{l}{h} \le 25, \quad \frac{l}{b} \le 60, \quad \frac{b}{c} \le 60",
            r"\lambda_w = C \left( \frac{f_t}{f_c} + 1 \right) \sqrt{\frac{121.1 \text{ MPa}}{f_c}} \le M, \quad (C, M) = \begin{cases} (81, 188) & \text{plain} \\ (162, 376) & \text{one} \\ (243, 564) & \text{two} \end{cases}",
            r"f_{all} = 121.1 \text{ MPa for } \frac{b}{c} \le 38, \quad f_{all} = 121.1 \text{ MPa} \sqrt{\left( \frac{38}{b / c} \right)^3} \text{ above}",
            r"\eta = \max \left( \frac{l / h}{25}, \frac{l / b}{60}, \frac{b / c}{60}, \frac{h_w / t}{\lambda_w}, \eta_c \right), \; t_{min} = \frac{h_w}{\lambda_w}, \; \eta_c = \frac{f_c}{f_{all}}",
        ],
    },
    "mechanical/K-2401": {
        "group": "crane-members",
        "slug": "k-2401-compression-member",
        "featured_case": "K-2401-V1",
        "guidance": (
            "Use this for the diagonals, posts and chords of a crane truss or for a leg. A long thin strut "
            "bends sideways long before the steel is used up. Run the page once to get the slenderness, read "
            "the buckling factor from the table of the standard, and run it again. Check both directions with "
            "their own length."
        ),
        "formulas_latex": [
            r"l_k = \beta l, \quad \beta = 1, \; 0.8, \; 0.7, \quad \beta \le 0.75 + 0.25 \frac{N_2}{N}",
            r"\lambda = \frac{l_k}{i} \le \lambda_{max} = \begin{cases} 150 & \text{main} \\ 240 & \text{auxiliary} \end{cases}",
            r"\sigma_n = \frac{N}{A}, \quad \sigma_{\omega} = \omega \sigma_n, \quad \sigma_{ca} = \frac{\sigma_a}{1.15}, \quad \eta_1 = \frac{\sigma_{\omega}}{\sigma_{ca}}",
            r"\sigma_b = \frac{M}{W}, \quad \sigma_c = \sigma_{\omega} + 0.9 \, \sigma_b, \quad \eta_2 = \frac{\sigma_c}{\sigma_a}",
            r"\eta = \max(\eta_1, \eta_2)",
        ],
    },
    "mechanical/K-2406": {
        "group": "crane-members",
        "slug": "k-2406-built-up-member",
        "featured_case": "K-2406-V1",
        "guidance": (
            "Use this for masts, booms and legs made of two chords. The thin parts between the chords let "
            "them slide a little, so the member buckles earlier than a solid one. Diagonals hold much better "
            "than battens. The page also gives the forces that the diagonals or battens and their welds must "
            "carry."
        ),
        "formulas_latex": [
            r"i = \sqrt{i_y^2 + \frac{e^2}{4}}, \quad \lambda = \frac{l_k}{i}, \quad \lambda_c = \frac{l_1}{i_1}",
            r"\lambda_1 = \begin{cases} \pi \sqrt{\dfrac{2 A_1}{z A_d} \cdot \dfrac{d^3}{l_1 e^2}}, \; d = \sqrt{e^2 + l_1^2} & \text{lacing} \\ l_1 / i_1 & \text{battens} \end{cases}",
            r"\lambda_i = \sqrt{\lambda^2 + \lambda_1^2}, \quad \kappa = \frac{\lambda_i}{\lambda}",
            r"F_t = \frac{2 A_1 \sigma_{ca}}{80}, \quad \text{battens: } \times \max \left( 1, \frac{e}{20 \, i_1} \right)",
            r"D = \frac{F_t \, d}{z e}, \quad \sigma_D = \frac{D}{A_d}",
            r"T = \frac{F_t \, l_1}{z e}, \quad M_T = \frac{T e}{2}",
        ],
    },
    "mechanical/K-2407": {
        "group": "crane-members",
        "slug": "k-2407-tapered-member",
        "featured_case": "K-2407-V1",
        "guidance": (
            "Use this for a lattice boom that is pointed at both ends, or for a gantry leg that gets narrow "
            "at the bottom. Narrow ends cost little buckling strength when the middle part is long. The "
            "result is one constant section that buckles at the same force. Take its slenderness to the page "
            "on compression members."
        ),
        "formulas_latex": [
            r"r = \sqrt{\frac{I_0}{I_{max}}} \ge 0.1, \quad m = \min \left( \frac{l_1}{l}, 0.5 \right)",
            r"\text{both ends: } C = 0.17 + 0.33 r + 0.5 \sqrt{r} + m \, (0.62 + \sqrt{r} - 1.62 r)",
            r"\text{one end: } C = 0.08 + 0.92 r + m^2 \, (0.32 + 4 \sqrt{r} - 4.32 r)",
            r"\text{parabola: } C = \begin{cases} 0.48 + 0.02 r + 0.5 \sqrt{r} & \text{both ends} \\ 0.18 + 0.32 r + 0.5 \sqrt{r} & \text{one end} \end{cases}",
            r"0.5 < \frac{l_1}{l} < 0.8: \quad C = C_{0.5} + (1 - C_{0.5}) \frac{l_1 / l - 0.5}{0.3}, \quad C = 1 \text{ above}",
            r"I_e = C I_{max}, \quad i_e = \sqrt{\frac{I_e}{A}}, \quad \lambda = \frac{l}{i_e}, \quad \mu = \frac{1}{\sqrt{C}}",
            r"N_{cr} = \frac{\pi^2 E I_e}{l^2}",
        ],
    },
    "mechanical/K-2501": {
        "group": "crane-girders",
        "slug": "k-2501-girder-deflection-camber",
        "featured_case": "K-2501-V1",
        "guidance": (
            "Use this to size a crane girder: on long spans the deflection, not the strength, often decides. "
            "A girder that sags makes the trolley roll downhill to the middle. The camber bends the girder up "
            "in the shop, so that it is nearly level with half of the load. Enter the load that one girder "
            "carries."
        ),
        "formulas_latex": [
            r"\delta_G = \frac{5 q g l^4}{384 E I}",
            r"\delta_Q = \frac{(m_Q + m_t) g}{2} \cdot \frac{e (3 l^2 - 4 e^2)}{24 E I}, \quad e = \frac{l - a}{2}",
            r"\delta = \delta_G + \delta_Q \le \delta_{all} = \begin{cases} l / 750 & l \ge 12 \text{ m} \\ l / 600 & l < 12 \text{ m} \end{cases}",
            r"\eta = \frac{\delta}{\delta_{all}}, \quad I_{req} = I \eta",
            r"c_0 = \delta_G + \frac{\delta_Q}{2}, \quad c_4 = 0.75 \, c_0",
        ],
    },
    "mechanical/K-2503": {
        "group": "crane-girders",
        "slug": "k-2503-girder-camber-stages",
        "featured_case": "K-2503-V1",
        "guidance": (
            "Use this in the workshop to choose the camber for cutting the webs. Welding and the own weight "
            "both change it before the crane is ready. Enter the wanted camber to get the value to cut. The "
            "shrinking force of the welds is the hard part. Measure the camber of one girder before and after "
            "welding, and adjust the force until this page gives the same change. Then use it for similar "
            "girders."
        ),
        "formulas_latex": [
            r"\delta_G = \frac{5 q g l^4}{384 E I}, \quad \delta_t = \frac{m_t g l^3}{48 E I}, \quad \delta_Q = \frac{m_Q g l^3}{48 E I}",
            r"\delta_w = \frac{T e l^2}{8 E I}",
            r"\begin{aligned} c_2 &= c_1 + \delta_w, \quad c_3 = c_2 - \delta_G \\ c_4 &= c_3 - \delta_t, \quad c_5 = c_4 - \delta_Q \end{aligned}",
            r"c_n = c_t + \delta_G - \delta_w",
            r"\begin{aligned} \xi &= \frac{x}{l}, \quad c_{x1} = 4 \xi (1 - \xi) c_1 \\ c_{x3} &= 4 \xi (1 - \xi) c_2 - \frac{16}{5} \xi (1 - 2 \xi^2 + \xi^3) \delta_G \end{aligned}",
        ],
    },
    "mechanical/K-2505": {
        "group": "crane-girders",
        "slug": "k-2505-girder-natural-frequency",
        "featured_case": "K-2505-V1",
        "guidance": (
            "Use this when the crane feels soft or the load keeps bouncing after a stop. Short ropes are "
            "stiff and leave the girder to set the pace, while long ropes make the load bounce slowly on its "
            "own. Run it with the hook high and low. A deeper girder raises the frequency more than a heavier "
            "one."
        ),
        "formulas_latex": [
            r"k_g = \frac{48 E I}{S^3}, \quad k_r = \frac{n E_r A_r}{l_r}",
            r"m_1 = \tfrac{17}{35} m_g + m_t",
            r"\begin{aligned} B &= m_1 k_r + m_Q (k_g + k_r) \\ (2 \pi f)^2 &= \frac{B \pm \sqrt{B^2 - 4 m_1 m_Q k_g k_r}}{2 m_1 m_Q} \end{aligned}",
            r"f_0 = \frac{1}{2 \pi} \sqrt{\frac{k_g}{m_1}}",
            r"\delta_g = \frac{(m_t + m_Q) g}{k_g}, \quad \delta_Q = m_Q g \left( \frac{1}{k_g} + \frac{1}{k_r} \right)",
        ],
    },
    "mechanical/K-2506": {
        "group": "crane-girders",
        "slug": "k-2506-girder-vibration-decay",
        "featured_case": "K-2506-V1",
        "guidance": (
            "Use this if a driver has to wait until the hook is quiet, for example in assembly work. Get the "
            "frequency from the page for the natural frequency of the girder. A stiffer girder swings faster "
            "and with a smaller amplitude, so it is quiet sooner. If you have a measured curve, count a few "
            "swings and read two peaks to find the real damping."
        ),
        "formulas_latex": [
            r"\delta = \frac{2 \pi \zeta}{\sqrt{1 - \zeta^2}}, \quad \zeta_1 = \zeta \quad \text{(given)}",
            r"\delta = \frac{\ln(A_a / A_b)}{N_m}, \quad \zeta_1 = \frac{\delta}{\sqrt{4 \pi^2 + \delta^2}} \quad \text{(measured)}",
            r"N = \frac{\ln(A_0 / A_1)}{\delta}, \quad t = \frac{N}{f}, \quad q = e^{-\delta}",
            r"t_h = \frac{\ln 2}{\delta f}, \quad A_w = A_0 e^{-\delta f t_w}",
            r"a = (2 \pi f)^2 A_0",
        ],
    },
    "mechanical/K-2508": {
        "group": "crane-girders",
        "slug": "k-2508-gantry-frame-sway",
        "featured_case": "K-2508-V1",
        "guidance": (
            "Use this to see if a gantry crane feels stiff enough when its trolley starts and stops. A frame "
            "with one hinged leg is much softer than one with two stiff legs, because one leg takes the whole "
            "force. The girder counts as well, since it turns at the corner. Compare the ratio of height to "
            "movement with the limit in your code."
        ),
        "formulas_latex": [
            r"k_b = \frac{E I_b}{l}, \quad k_c = \frac{E I_c}{h}",
            r"u = \frac{F h^2}{3} \left( \frac{1}{k_c} + \frac{1}{k_b} \right), \quad M_e = F h \quad \text{(one stiff leg)}",
            r"u = \frac{F h^2}{12} \left( \frac{2}{k_c} + \frac{1}{k_b} \right), \quad M_e = \frac{F h}{2} \quad \text{(two stiff legs)}",
            r"u = \frac{F h^2}{12 k_c} \cdot \frac{2 k_c + 3 k_b}{k_c + 6 k_b} \quad \text{(fixed feet)}",
            r"M_e = \frac{18 k_b k_c u}{h (2 k_c + 3 k_b)}, \quad M_f = \frac{F h}{2} - M_e \quad \text{(fixed feet)}",
            r"k = \frac{F}{u}, \quad n = \frac{h}{u}, \quad f = \frac{1}{2 \pi} \sqrt{\frac{k}{m}}, \quad T = \frac{1}{f}",
        ],
    },
    "mechanical/K-3002": {
        "group": "crane-girders",
        "slug": "k-3002-box-girder-section",
        "featured_case": "K-3002-V2",
        "guidance": (
            "Use this before the pages for stress, deflection and torsion of a box girder. Welded crane "
            "girders often have a thicker web below the rail and a wider top flange, so the center moves and "
            "the four corners get different stresses. Add stiffeners only if they run through all diaphragms. "
            "Leave out a rail that is only clamped."
        ),
        "formulas_latex": [
            r"A = \sum A_i, \quad y_c = \frac{\sum A_i y_i}{A}, \quad x_c = \frac{\sum A_i x_i}{A}",
            r"\begin{aligned} I_x &= \sum \left[ I_{xi} + A_i (y_i - y_c)^2 \right] \\ I_y &= \sum \left[ I_{yi} + A_i (x_i - x_c)^2 \right] \end{aligned}",
            r"W_o = \frac{I_x}{y_c}, \quad W_u = \frac{I_x}{H - y_c}, \quad W_1 = \frac{I_y}{e_1}, \quad W_2 = \frac{I_y}{e_2}",
            r"\begin{aligned} I_{xy} &= \sum A_i (x_i - x_c)(y_i - y_c) \\ \tan 2\alpha &= \frac{-2 I_{xy}}{I_x - I_y} \end{aligned}",
            r"\begin{aligned} h_m &= h_w + \tfrac{1}{2} (t_o + t_u) \\ I_t &= \frac{4 (b h_m)^2}{h_m / t_1 + h_m / t_2 + b / t_o + b / t_u} \end{aligned}",
            r"m = \rho A",
        ],
    },
    "mechanical/K-3004": {
        "group": "crane-girders",
        "slug": "k-3004-girder-moment-and-shear",
        "featured_case": "K-3004-V2",
        "guidance": (
            "Use this for one girder of a bridge crane before you choose its section. Enter only the wheels "
            "that run on this girder. The largest moment sits under the heavier wheel, close to the middle of "
            "the span but not in it. A heavy cab or drive at one side moves it. Multiply the loads by the "
            "dynamic factors of your code first."
        ),
        "formulas_latex": [
            r"M_f(x) = \frac{q x (S - x)}{2} + \sum F \frac{\min(x (S - a), a (S - x))}{S}",
            r"M = \max_{x} \left( M_f(x) + M_P(x) \right)",
            r"\begin{aligned} R_L &= \tfrac{q S}{2} + \sum F \left( 1 - \tfrac{a}{S} \right) \\ &+ P_1 \left( 1 - \tfrac{e}{S} \right) + P_2 \left( 1 - \tfrac{e + c}{S} \right) \end{aligned}",
            r"\begin{aligned} R_R &= \tfrac{q S}{2} + \sum F \tfrac{a}{S} \\ &+ P_1 \left( 1 - \tfrac{e + c}{S} \right) + P_2 \left( 1 - \tfrac{e}{S} \right) \end{aligned}",
        ],
    },
    "mechanical/K-3006": {
        "group": "crane-girders",
        "slug": "k-3006-bridge-skew-frame",
        "featured_case": "K-3006-V2",
        "guidance": (
            "Use this for the joints between girders and end carriages of a bridge crane that runs skew. "
            "First get the side force from the page for skewing forces. If the wheels have flanges on both "
            "rails, both carriages can be pushed. If only one rail guides the crane, choose one. The largest "
            "moment sits at the girder end next to the guided carriage or in that carriage itself."
        ),
        "formulas_latex": [
            r"c = \frac{W - b}{2}",
            r"M_1 = M_2 = \frac{S W}{2}, \quad T = \frac{2 S W}{L} \quad \text{(both)}",
            r"M_1 = \frac{S W}{4} + M_s, \quad M_2 = \frac{S W}{4} - M_s, \quad T = \frac{S W}{L} \quad \text{(one)}",
            r"M_s = \frac{S c}{2 \left( 1 + \dfrac{3 L I_c}{b I_g} \right)}",
            r"Q = \frac{T}{2}, \quad N = \frac{|S W - 2 M_1|}{b}",
            r"\begin{aligned} M_c &= \max(S c, |S c - M_1|) \ \text{(both)} \\ M_c &= \max(S c, |S c - M_1|, M_2) \ \text{(one)} \end{aligned}",
            r"\sigma_g = \frac{M_1}{W_g}, \quad \sigma_c = \frac{M_c}{W_c}",
        ],
    },
    "mechanical/K-3007": {
        "group": "crane-girders",
        "slug": "k-3007-box-girder-stress",
        "featured_case": "K-3007-V1",
        "guidance": (
            "Use this for the main girder of an overhead or gantry crane once you have chosen the plates. "
            "Take the vertical moment with the trolley near the middle, the side moment from starting and "
            "braking, and torsion if the rail does not stand over the middle of the box. If the top edge "
            "fails, a wider top flange helps most."
        ),
        "formulas_latex": [
            r"A, \; y_0, \; I_x, \; I_y \text{ from two webs } h_w \times t_w \text{ at } b_0 \text{ and flanges } b \times t_1, \; b \times t_2",
            r"\sigma_c = \frac{M_x (h_w + t_1 + t_2 - y_0)}{I_x} + \frac{M_y b}{2 I_y} \le \sigma_{ca} = \frac{\sigma_a}{1.15}",
            r"\sigma_t = \frac{1}{\nu} \left( \frac{M_x y_0}{I_x} + \frac{M_y b}{2 I_y} \right) \le \sigma_a",
            r"A_0 = b_0 \left( h_w + \frac{t_1 + t_2}{2} \right), \quad \tau_t = \frac{M_t}{2 A_0 \min(t_w, t_1, t_2)}",
            r"\tau = \frac{V}{2 h_w t_w} + \frac{M_t}{2 A_0 t_w}, \quad \max(\tau, \tau_t) \le \tau_a = \frac{\sigma_a}{\sqrt{3}}",
            r"\theta = \frac{M_t}{4 A_0^2 G} \left( \frac{2 h_w + t_1 + t_2}{t_w} + \frac{b_0}{t_1} + \frac{b_0}{t_2} \right)",
            r"\eta = \max \left( \frac{\sigma_t}{\sigma_a}, \frac{\sigma_c}{\sigma_{ca}}, \frac{\max(\tau, \tau_t)}{\tau_a} \right)",
        ],
    },
    "mechanical/K-3011": {
        "group": "crane-girders",
        "slug": "k-3011-offset-rail-box-girder",
        "featured_case": "K-3011-V4",
        "guidance": (
            "Use this for girders with the rail over one web, a common choice because it needs fewer "
            "diaphragms below the rail. The box then twists under every wheel, and the web below the rail "
            "takes most of the load. A thicker rail web pulls the shear center toward the rail and lowers the "
            "torsion. Check the wheel load on that web too."
        ),
        "formulas_latex": [
            r"I = \frac{B t_f h^2}{2} + \frac{(t_1 + t_2) h^3}{12}, \quad u = \frac{B - b}{2}",
            r"y_0 = \frac{h (b + u) / t_2 - h u / t_1 + b^2 / t_f}{h / t_1 + h / t_2 + 2 b / t_f}",
            r"\begin{aligned} Q_1 &= \tfrac{t_f h}{2} (y_0 + u) \\ Q_2 &= \tfrac{t_f h}{2} (b - y_0 + u) \end{aligned}",
            r"\begin{aligned} k_1 &= \frac{h (Q_1 + t_1 h^2 / 12)}{I} \\ x_s &= (1 - k_1) b - \frac{t_f h^2 \left( y_0^2 - (b - y_0)^2 \right)}{4 I} \end{aligned}",
            r"T = V (x_s - x_r) + H h_r, \quad q_T = \frac{T}{2 b h}",
            r"V_1 = k_1 V + q_T h, \quad V_2 = (1 - k_1) V - q_T h",
            r"\begin{aligned} \tau_1 &= \frac{1}{t_1} \left| \frac{V (Q_1 + t_1 h^2 / 8)}{I} + q_T \right| \\ \tau_2 &= \frac{1}{t_2} \left| \frac{V (Q_2 + t_2 h^2 / 8)}{I} - q_T \right| \end{aligned}",
            r"I_t = \frac{4 b^2 h^2}{h / t_1 + h / t_2 + 2 b / t_f}, \quad \theta' = \frac{T}{G I_t}",
        ],
    },
    "mechanical/K-3014": {
        "group": "crane-girders",
        "slug": "k-3014-stepped-girder-end",
        "featured_case": "K-3014-V1",
        "guidance": (
            "Use this for bridge cranes whose girders get lower toward the end carriages. The moment grows "
            "from the support, but the depth grows too, so the largest stress can sit in the middle of the "
            "slope. Where the bottom flange bends down it pulls away from the webs, and where it turns level "
            "again it presses on them. Both places need a diaphragm or a stiffener."
        ),
        "formulas_latex": [
            r"\tan \alpha = \frac{h_2 - h_1}{x_2 - x_1}, \quad h(x) = h_1 + (x - x_1) \tan \alpha",
            r"M(x) = R x - \frac{q x^2}{2}",
            r"W(h) = \frac{b h^3 - (b - t_w)(h - 2 t_f)^3}{6 h}",
            r"\sigma(x) = \frac{M(x)}{W(h(x)) \cos^2 \alpha}, \quad \sigma_{max} = \sigma(x_m) = \max_{x_1 \le x \le x_2} \sigma(x)",
            r"\tau = \frac{R}{t_w (h_1 - 2 t_f)}",
            r"K_1 = \frac{M(x_1) \tan \alpha}{h_1 - t_f}, \quad K_2 = \frac{M(x_2) \tan \alpha}{h_2 - t_f}",
            r"p = \frac{1}{r \cos \alpha} \max \left[ \frac{M(x_1)}{h_1 - t_f}, \frac{M(x_2)}{h_2 - t_f} \right]",
            r"\sigma_b = \frac{6 p b_0^2}{8 b t_f^2}",
        ],
    },
    "mechanical/K-3101": {
        "group": "crane-girders",
        "slug": "k-3101-wheel-load-web",
        "featured_case": "K-3101-V1",
        "guidance": (
            "Use this for a girder with the rail right above a web. The wheel presses on a short piece of the "
            "web only. A higher rail spreads the load over a longer piece. Take the lowest height that the "
            "rail may have after wear. The weld below the rail also carries this load, and it cracks first on "
            "busy cranes."
        ),
        "formulas_latex": [
            r"c = 50 \text{ mm} + 2 (h_r + t_f) \le a_w",
            r"q = \frac{\varphi P}{c}, \quad \sigma_z = \frac{\varphi P}{c \, t_w}, \quad \eta_w = \frac{\sigma_z}{\sigma_a}",
            r"\tau_v = \frac{\varphi P}{2 a c}, \quad \tau_h = \frac{V S}{2 a I}, \quad \tau_w = \sqrt{\tau_v^2 + \tau_h^2}",
            r"\eta_a = \frac{\sqrt{2} \, \tau_w}{\sigma_a}, \quad \eta = \max(\eta_w, \eta_a)",
        ],
    },
    "mechanical/K-3102": {
        "group": "crane-girders",
        "slug": "k-3102-rail-diaphragm-spacing",
        "featured_case": "K-3102-V1",
        "guidance": (
            "Use this for a box girder with the trolley rail in the middle of the top flange. The plate alone "
            "is too weak for the wheels, so diaphragms carry the rail. Put short diaphragms between the full "
            "ones until the distance is small enough. A heavier rail lets you use fewer of them."
        ),
        "formulas_latex": [
            r"a_{max} = 7600 \, \frac{\text{kgf}}{\text{cm}^2} \cdot \frac{S}{W} = 745.3 \text{ MPa} \cdot \frac{S}{W}",
            r"\eta = \frac{a}{a_{max}}, \quad S_{req} = \frac{W a}{745.3 \text{ MPa}}",
            r"\sigma_1 = \frac{W a}{6 S}, \quad \sigma_2 = \frac{W a}{4 S}, \quad \sigma_{lim} = \frac{745.3 \text{ MPa}}{6}",
        ],
    },
    "mechanical/K-3104": {
        "group": "crane-girders",
        "slug": "k-3104-girder-diaphragm",
        "featured_case": "K-3104-V1",
        "guidance": (
            "Use this for the plates inside a box girder that hold up the rail. The top edge must take the "
            "wheel load on a short width, so a thin diaphragm often fails in bearing first. The welds to the "
            "webs carry the load on. If the rail sits over one web, that web takes nearly everything. For an "
            "opening for cables or inspection, check the strip above it."
        ),
        "formulas_latex": [
            r"s = \min(f + 2 t_f \tan \alpha, b), \quad \sigma_b = \frac{\varphi P}{s t}",
            r"R = \varphi P \frac{\max(x, b - x)}{b}, \quad \tau = \frac{R}{d t}, \quad \tau_w = \frac{R}{2 a d}",
            r"M = \frac{\varphi P x (b - x)}{b}, \quad \sigma_1 = \frac{6 M}{t d^2}",
            r"\sigma_2 = \frac{6 \varphi P b_o}{8 t h_s^2}, \quad \tau_2 = \frac{\varphi P}{2 t h_s}",
        ],
    },
    "mechanical/K-3110": {
        "group": "crane-girders",
        "slug": "k-3110-side-load-torsion",
        "featured_case": "K-3110-V1",
        "guidance": (
            "Use this when walkway, pipes or a cabinet hang on one side of a box girder. Each of them twists "
            "the girder, and the ends must hold that torque. Give a negative lever to parts on the other "
            "side, because they help. Look at the shift of the rail: a high rail moves sideways when the "
            "girder twists. Then add the torque of the wheels if the rail is off the middle."
        ),
        "formulas_latex": [
            r"t_q = (m_w g + p) e_w + m_p g e_p, \quad T_k = m_k g e_k",
            r"T_1 = \frac{t_q l}{2} + \frac{T_k (l - a)}{l}, \quad T_2 = \frac{t_q l}{2} + \frac{T_k a}{l}",
            r"T = \max |T_1 - t_q x - T_k (x > a)|",
            r"q_s = \frac{T}{2 A_m}, \quad \tau = \frac{q_s}{t}",
            r"\varphi = \frac{t_q l^2 / 8 + T_k \min(a, l - a) / 2}{G J}, \quad u = \varphi h_r",
            r"M = \frac{[(m_w + m_p) g + p] l^2}{8} + \frac{m_k g \min(a, l - a)}{2}",
        ],
    },
    "mechanical/K-3212": {
        "group": "crane-girders",
        "slug": "k-3212-underslung-hanger",
        "featured_case": "K-3212-V1",
        "guidance": (
            "Use this for ceiling tracks and underslung cranes. The hanger gets the most when one trolley "
            "stands right below it and the other one close by on the longer span. Trolleys that can run close "
            "together therefore raise the load a lot. Rods that hang straight down swing with a side force. "
            "Spread rods stop this, but the force in one of them grows."
        ),
        "formulas_latex": [
            r"l = \max(l_1, l_2), \quad R = \varphi P \left[ 1 + \max \left( 0, 1 - \frac{s}{l} \right) \right] + \frac{w g (l_1 + l_2)}{2}",
            r"M = \max \left[ \frac{\varphi P l}{4}, \frac{\varphi P (l - s/2)^2}{2 l} \ (s < l) \right] + \frac{w g l^2}{8}",
            r"N_{1,2} = \frac{R}{2 \cos \gamma} \pm \frac{H}{2 \sin \gamma} \quad (\gamma > 0)",
            r"N_1 = N_2 = \frac{\sqrt{R^2 + H^2}}{2}, \quad \tan \theta = \frac{H}{R} \quad (\gamma = 0)",
            r"\sigma_1 = \frac{N_1}{A}, \quad \sigma_2 = \frac{M}{W}",
        ],
    },
    "mechanical/K-3301": {
        "group": "crane-girders",
        "slug": "k-3301-wheel-base",
        "featured_case": "K-3301-V1",
        "guidance": (
            "Use this at the very start, when you lay out a bridge crane. A crane with a long span on a short "
            "wheel base runs skew, and its wheel flanges wear fast. A longer wheel base needs more room at "
            "the ends of the hall. Go on with the page on side forces from skewing."
        ),
        "formulas_latex": [
            r"w_{min} = \begin{cases} l / 6 & l \le 21 \text{ m} \\ 3.5 \text{ m} & 21 \text{ m} < l \le 24.5 \text{ m} \\ l / 7 & l > 24.5 \text{ m} \end{cases}",
            r"\kappa = \frac{w_{min}}{l}, \quad \eta = \frac{w_{min}}{w}",
            r"\lambda = \frac{l}{w}, \quad \Delta w = \max(w_{min} - w, \; 0)",
        ],
    },
    "mechanical/K-3302": {
        "group": "crane-girders",
        "slug": "k-3302-end-carriage",
        "featured_case": "K-3302-V1",
        "guidance": (
            "Use this for the short beams at the ends of a bridge crane that hold the wheels. Put the trolley "
            "at its end position, so that this carriage gets the largest load. Girders close to the wheels "
            "keep the bending small. The section above a wheel is often cut down, so enter the web area there "
            "for the shear check."
        ),
        "formulas_latex": [
            r"P_B = \frac{R_1 x_1 + R_2 x_2}{w}, \quad P_A = R_1 + R_2 - P_B",
            r"M_x = \max \left( P_A x_1, \; P_B (w - x_2) \right)",
            r"M_y \text{ from } H_1 \text{ and } H_2 \text{ in the same way}, \quad M_y \ge M_s",
            r"\sigma = \sigma_x + \sigma_y = \frac{M_x}{W_x} + \frac{M_y}{W_y}, \quad \tau = \frac{\max(P_A, P_B)}{A_w}",
            r"\eta = \max \left( \frac{1.15 \, \sigma}{\sigma_a}, \frac{\sqrt{3} \, \tau}{\sigma_a} \right)",
        ],
    },
    "mechanical/K-3305": {
        "group": "crane-girders",
        "slug": "k-3305-crane-wheel-loads",
        "featured_case": "K-3305-V1",
        "guidance": (
            "Use this when the maker has not given the wheel loads yet, or to check the numbers on a data "
            "sheet. The largest wheel load sizes the wheels, the rail and the runway beam. The smallest one "
            "matters for uplift and for driving wheels that could slip. Add impact and side forces "
            "afterwards."
        ),
        "formulas_latex": [
            r"R_{max} = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c (l - x_c)}{l} + \frac{(m_t + m_Q)(l - e)}{l} \right]",
            r"R_2 = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c x_c}{l} + \frac{(m_t + m_Q) e}{l} \right]",
            r"R_{min} = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c x_c}{l} + \frac{m_t e}{l} \right]",
            r"R_m = \frac{g}{n} \left[ \frac{m_b}{2} + \frac{m_c (l - x_c)}{l} + \frac{m_t + m_Q}{2} \right]",
            r"R_e = \frac{2 R_{max} + R_{min}}{3}, \quad V = n R_{max}, \quad W = g (m_b + m_t + m_Q + m_c)",
        ],
    },
    "mechanical/K-3306": {
        "group": "crane-girders",
        "slug": "k-3306-equalizer-beam",
        "featured_case": "K-3306-V1",
        "guidance": (
            "Use this when a crane corner is too heavy for one or two wheels. The beam turns on its pin, so "
            "all wheels stay on an uneven rail and get fixed shares. Set the pin closer to the side with more "
            "wheels. A high pin moves load from one side to the other when the crane brakes, so keep it low."
        ),
        "formulas_latex": [
            r"\Delta R = \frac{H h}{a_1 + a_2}",
            r"R_1 = \frac{V a_2}{a_1 + a_2} - \Delta R, \quad R_2 = \frac{V a_1}{a_1 + a_2} + \Delta R",
            r"P_1 = \frac{R_1}{n_1}, \quad P_2 = \frac{R_2}{n_2}, \quad P_{max} = \max(P_1, P_2), \quad \delta = \frac{P_{max} (n_1 + n_2)}{V} - 1",
            r"M = \max(R_1 a_1, \; R_2 a_2)",
            r"a_{eq} = \frac{(a_1 + a_2) \, n_2}{n_1 + n_2}",
        ],
    },
    "mechanical/K-3307": {
        "group": "crane-girders",
        "slug": "k-3307-uneven-crane-rail",
        "featured_case": "K-3307-V1",
        "guidance": (
            "Use this when a crane or trolley with four corners runs on rails that are not level. A frame on "
            "four points is like a table with one short leg: two corners on a diagonal take more, and the "
            "other two take less. A stiff frame on stiff rails suffers most. A softer frame or an equalizer "
            "beam evens out the loads."
        ),
        "formulas_latex": [
            r"G = m g, \quad R_{i0} = G \left( \frac{1}{4} \pm \frac{e_x}{2 S} \pm \frac{e_y}{2 B} \right)",
            r"X = \frac{\delta}{4 / c + f}",
            r"\begin{aligned} R_1 &= R_{10} + X, \quad R_3 = R_{30} + X \\ R_2 &= R_{20} - X, \quad R_4 = R_{40} - X \end{aligned}",
            r"\delta_0 = \min(R_{20}, R_{40}) \left( \frac{4}{c} + f \right) \; (\delta > 0), \quad \min(R_{10}, R_{30}) \left( \frac{4}{c} + f \right) \; (\delta < 0)",
        ],
    },
    "mechanical/K-3308": {
        "group": "crane-girders",
        "slug": "k-3308-trolley-wheel-loads",
        "featured_case": "K-3308-V2",
        "guidance": (
            "Use this when the hoist does not sit in the middle of the trolley. The hook has the largest "
            "effect: a small offset loads one girder much more than the other. Run it with the load and once "
            "with a load of zero, since the empty trolley can be uneven the other way."
        ),
        "formulas_latex": [
            r"G = m_t g, \quad Q = \varphi m_Q g",
            r"\begin{aligned} P(\pm, \pm) &= G \left( \tfrac{1}{2} \pm \tfrac{x_t}{w} \right) \left( \tfrac{1}{2} \pm \tfrac{y_t}{k} \right) \\ &+ Q \left( \tfrac{1}{2} \pm \tfrac{x_Q}{w} \right) \left( \tfrac{1}{2} \pm \tfrac{y_Q}{k} \right) \pm \tfrac{F h}{2 w} \end{aligned}",
            r"R_L = P_{FL} + P_{RL}, \quad R_R = P_{FR} + P_{RR}",
            r"\delta = \frac{4 P_{max}}{G + Q} - 1",
        ],
    },
    "mechanical/K-3312": {
        "group": "crane-girders",
        "slug": "k-3312-girder-carriage-joint",
        "featured_case": "K-3312-V1",
        "guidance": (
            "Use this for the flat bolted joint where a bridge girder sits on its end carriage. The frame of "
            "a skewing or braking crane bends this joint in the horizontal plane, and the corner bolts get "
            "the most. Spreading the bolts wider helps much more than adding bolts near the middle. Enter two "
            "plates if the top and the bottom flange are both joined. The vertical load must go through a "
            "seat, not through these bolts."
        ),
        "formulas_latex": [
            r"I_p = \frac{n_2 p_1^2 n_1 (n_1^2 - 1)}{12} + \frac{n_1 p_2^2 n_2 (n_2^2 - 1)}{12}",
            r"y = \frac{(n_1 - 1) p_1}{2}, \quad x = \frac{(n_2 - 1) p_2}{2}",
            r"F_1 = \frac{1}{k} \left( \frac{H_1}{n_1 n_2} + \frac{M_h x}{I_p} \right), \quad F_2 = \frac{1}{k} \left( \frac{H_2}{n_1 n_2} + \frac{M_h y}{I_p} \right)",
            r"F_b = \sqrt{F_1^2 + F_2^2}, \quad F_M = \frac{M_h \sqrt{x^2 + y^2}}{k I_p}, \quad F_H = \frac{\sqrt{H_1^2 + H_2^2}}{k n_1 n_2}",
            r"\eta = \frac{F_b}{F_a}, \quad \tau = \frac{4 F_b}{\pi d^2}, \quad \sigma_l = \frac{F_b}{d t}, \quad n = k n_1 n_2",
        ],
    },
    "mechanical/K-3402": {
        "group": "crane-girders",
        "slug": "k-3402-gantry-frame",
        "featured_case": "K-3402-V1",
        "guidance": (
            "Use this for the first layout of a gantry crane. Two stiff legs help the girder, but they push "
            "the feet apart and get large moments at the top. With one hinged leg the thrust is gone, and the "
            "girder must carry the load alone. Try both, because real wheels slide a little and lie between "
            "the two."
        ),
        "formulas_latex": [
            r"k = \frac{I_1 h}{I_2 l}, \quad N = 2k + 3, \quad x_{1,2} = x \mp \frac{s}{2}",
            r"H = \begin{cases} \dfrac{3 (P/2) \sum x_i (l - x_i)}{2 h l N} + \dfrac{q l^2}{4 h N} & \text{two rigid legs} \\ 0 & \text{one hinged leg} \end{cases}",
            r"V_D = \frac{P x}{l} + \frac{q l}{2} + \frac{F h}{l}, \quad V_A = P + q l - V_D",
            r"(H_A, H_D) = \begin{cases} \left( H - \frac{F}{2}, \; H + \frac{F}{2} \right) & \text{two rigid legs} \\ (-F, \; 0) & \text{one hinged leg} \end{cases}",
            r"M_B = -H_A h, \quad M_C = -H_D h, \quad M_l = \max(|M_B|, |M_C|)",
            r"M_g = \max_z \left( M_B + V_A z - \frac{q z^2}{2} - \frac{P}{2} \sum (z - x_i) \right)",
        ],
    },
    "mechanical/K-3404": {
        "group": "crane-girders",
        "slug": "k-3404-gantry-crane-braking",
        "featured_case": "K-3404-V2",
        "guidance": (
            "Use this for the legs, sills and corner wheels of a gantry crane that travels with a load. If "
            "both sides brake equally but the trolley stands at one end, the crane wants to turn, and the "
            "wheel flanges press on the rails. Two drives that share the load by control lower this effect. A "
            "wider wheel base lowers the leg force, the corner load and the side force at once."
        ),
        "formulas_latex": [
            r"\begin{aligned} F_g &= m_g a, \quad F_l = m_l a, \quad F_t = (m_t + \varphi m_Q) a \\ F &= F_g + F_t + 2 F_l \end{aligned}",
            r"F_{01} = \frac{F_g}{2} + F_t \left( 1 - \frac{x}{S} \right), \quad F_{02} = \frac{F_g}{2} + F_t \frac{x}{S}",
            r"\begin{aligned} F_1 &= \delta F, \quad F_2 = (1 - \delta) F \\ F_1 &= F_{01} + F_l, \quad F_2 = F_{02} + F_l \ \text{(without } \delta \text{)} \end{aligned}",
            r"T_1 = F_1 - F_l, \quad T_2 = F_2 - F_l, \quad T = \max(|T_1|, |T_2|)",
            r"N = \frac{T}{B} \sqrt{h^2 + \left( \frac{B}{2} \right)^2} \ \text{(A-frame)}",
            r"N = \frac{T h}{B}, \quad M_l = \frac{T h}{2}, \quad Q_l = \frac{T}{2} \ \text{(portal)}",
            r"\Delta V_1 = \frac{T_1 h + F_l h_l}{B}, \quad \Delta V_2 = \frac{T_2 h + F_l h_l}{B}",
            r"M_s = |T_1 - F_{01}| S, \quad H_s = \frac{M_s}{B}",
            r"\mu_0 = \frac{F}{(m_g + 2 m_l + m_t + m_Q) g}",
        ],
    },
    "mechanical/K-3405": {
        "group": "crane-girders",
        "slug": "k-3405-overhang-girder",
        "featured_case": "K-3405-V1",
        "guidance": (
            "Use this for a gantry crane that reaches out over a road or a rail track beside it. The trolley "
            "in the span bends the girder down, the trolley at the end bends it up at the leg. A good layout "
            "makes both moments about equal. Watch the smallest reaction: a long overhang can lift the leg on "
            "the other side."
        ),
        "formulas_latex": [
            r"M_q(x) = \frac{q}{2} \left( x (l - x) - c_1^2 \left( 1 - \frac{x}{l} \right) - c_2^2 \frac{x}{l} \right)",
            r"\text{left axle at } x: \quad M(x) = \frac{P_1 x (l - x) + P_2 x (l - x - s)}{l} + M_q(x)",
            r"\text{right axle at } x: \quad M(x) = \frac{P_2 x (l - x) + P_1 (x - s) (l - x)}{l} + M_q(x)",
            r"M_f = \max_x M(x) = M(x_m)",
            r"r = \max(c_1 - e, 0), \quad M_1 = P_1 r + P_2 \max(r - s, 0) + \frac{q c_1^2}{2}",
            r"G_2 = \frac{q (l + c_1 + c_2)(l + c_2 - c_1)}{2 l}, \quad G_1 = q (l + c_1 + c_2) - G_2",
            r"T_1 = P_1 r + P_2 (r - s)",
            r"R_{max} = P_1 + P_2 + \max \left( G_1 + \frac{T_1}{l}, \; G_2 + \frac{T_2}{l} \right)",
            r"R_{min} = \min \left( G_1 - \frac{T_2}{l}, \; G_2 - \frac{T_1}{l} \right)",
        ],
    },
    "mechanical/K-3408": {
        "group": "crane-girders",
        "slug": "k-3408-gantry-sill-beam",
        "featured_case": "K-3408-V2",
        "guidance": (
            "Use this for the beam that joins the two legs of one side and stands on the bogies. Legs close "
            "to the bogies keep the moment small. Braking of the crane and wind along the rail bring moments "
            "from the legs, so give them as well. They load one end more and take weight off the other. Get "
            "leg loads from the pages for gantry frames and quay cranes."
        ),
        "formulas_latex": [
            r"R_r = \sum \frac{P_i x_i + M_i}{a} + \frac{w g a}{2}, \quad R_l = \sum P_i + w g a - R_r",
            r"M(x) = R_l x - \frac{w g x^2}{2} - \sum_{x_i < x} \left[ P_i (x - x_i) - M_i \right]",
            r"M_1 = \max M(x), \quad M_2 = \min M(x), \quad Q = \max(|R_l|, |R_r|)",
            r"\sigma = \frac{\max(M_1, -M_2)}{W}, \quad \tau = \frac{Q}{A_w}, \quad R_1 = \frac{\max(R_l, R_r)}{n}",
        ],
    },
    "mechanical/K-3409": {
        "group": "crane-members",
        "slug": "k-3409-gantry-leg-flange",
        "featured_case": "K-3409-V1",
        "guidance": (
            "Use this for the flange between girder and stiff leg, and for flanges that join two halves of an "
            "end carriage or a leg. The weight of the girder presses the joint together and helps, so also "
            "check the load case with the least weight. Keep the smallest pressure above zero, because a "
            "joint that opens lets water in and wears out its bolts. Bolts close to the box walls work best."
        ),
        "formulas_latex": [
            r"n = 2 (n_x + n_y) - 4 \ \text{(edge)}, \quad n = n_x n_y \ \text{(full)}",
            r"F_t = \max \left( \frac{M_x d_y}{2 \sum y^2} + \frac{M_y d_x}{2 \sum x^2} - \frac{N}{n}, 0 \right), \quad \kappa = \frac{F_t}{F_p}",
            r"\begin{aligned} A &= L b - L_0 b_0 \\ W_x &= \frac{b L^3 - b_0 L_0^3}{6 L}, \quad W_y = \frac{L b^3 - L_0 b_0^3}{6 b} \end{aligned}",
            r"p_0 = \frac{n F_p + N}{A}, \quad p_M = \frac{M_x}{W_x} + \frac{M_y}{W_y}",
            r"p_{min} = p_0 - p_M, \quad p_{max} = p_0 + p_M, \quad \nu_g = \frac{p_0}{p_M}",
            r"r = \sqrt{\frac{\sum x^2 + \sum y^2}{n}}, \quad Q = \sqrt{Q_x^2 + Q_y^2} + \frac{T}{r}",
            r"\nu_s = \frac{\mu (n F_p + N)}{Q}",
        ],
    },
    "mechanical/K-3410": {
        "group": "crane-girders",
        "slug": "k-3410-gantry-girder-deflection",
        "featured_case": "K-3410-V1",
        "guidance": (
            "Use this for the stiffness check of a gantry crane. Stiff legs clamp the girder and make it sink "
            "less in the middle, but only as long as the feet cannot slide. On an overhang, the rotation of "
            "the corner often moves the end more than the bending of the overhang itself. Compare both ratios "
            "with the limits of your code."
        ),
        "formulas_latex": [
            r"k_b = \frac{E I_b}{l}, \quad k_c = \frac{E I_c}{h}, \quad \text{hinged legs: } k_c = 0",
            r"M_e = \frac{P l}{8} \cdot \frac{3 k_c}{3 k_c + 2 k_b}, \quad H = \frac{M_e}{h}",
            r"f_1 = \frac{P l^3}{48 E I_b} - \frac{M_e l^2}{8 E I_b}, \quad n_1 = \frac{l}{f_1}",
            r"\theta = \frac{P c \, a}{a^2 - b^2}, \quad a = \tfrac{3}{2} k_c + 4 k_b, \quad b = 2 k_b - \tfrac{3}{2} k_c",
            r"f_2 = \theta c + \frac{P c^3}{3 E I_b}, \quad n_2 = \frac{c}{f_2}",
        ],
    },
    "mechanical/K-3411": {
        "group": "crane-girders",
        "slug": "k-3411-gantry-corner-loads",
        "featured_case": "K-3411-V2",
        "guidance": (
            "Use this for the rails and the wheels of a gantry crane. Put the trolley at both ends of its way "
            "and turn the wind and the braking around, since each corner has its own worst case. Then run it "
            "with the empty trolley and storm wind: the smallest corner load shows whether the crane stays on "
            "its rails."
        ),
        "formulas_latex": [
            r"a = 1 - \frac{x}{S} \text{ (left)}, \quad a = \frac{x}{S} \text{ (right)}",
            r"M_t = W h_W + F h_F",
            r"\begin{aligned} R &= G a_G \left( \tfrac{1}{2} \pm \tfrac{y_G}{B} \right) + P a_P \left( \tfrac{1}{2} \pm \tfrac{y_P}{B} \right) \\ &\pm \tfrac{M_t}{2 B} \pm \tfrac{C h_C}{2 S} \end{aligned}",
            r"P_w = \frac{R_{max}}{n}",
        ],
    },
    "mechanical/K-3412": {
        "group": "crane-girders",
        "slug": "k-3412-side-trolley-loads",
        "featured_case": "K-3412-V1",
        "guidance": (
            "Use this for gantry cranes with one box girder and the trolley at its side. The load wants to "
            "tip the trolley off the girder, and a pair of rollers holds it. A larger distance between the "
            "rollers makes their load smaller. The torque goes on to the page for shear and torsion of a box "
            "girder, together with the bending moment."
        ),
        "formulas_latex": [
            r"G = g (\varphi m_Q + m_T), \quad M_K = g (\varphi m_Q a_Q + m_T a_T)",
            r"H = \frac{M_K}{b}",
            r"V = G \text{ (side rollers)}, \quad V = G + H \text{ (upward rollers)}",
            r"P = \frac{V}{n}, \quad P_r = \frac{H}{n_r}",
            r"T = M_K + G e",
        ],
    },
    "mechanical/K-3413": {
        "group": "crane-girders",
        "slug": "k-3413-semi-gantry-frame",
        "featured_case": "K-3413-V1",
        "guidance": (
            "Use this for a workshop crane that runs on a wall runway on one side and on a leg on the other. "
            "The wheels on the runway may slide sideways a little, or flanges may hold them. The two cases "
            "give very different moments at the corner and in the leg, so look at both. Give the stiffness "
            "ratio to get the held case. Then move the trolley and turn the side force around."
        ),
        "formulas_latex": [
            r"b = L - a, \quad V_0 = \frac{P b}{L} + \frac{w L}{2}, \quad M_0 = V_0 a - \frac{w a^2}{2}",
            r"V_A = V_0 - \frac{F h}{L}, \quad V_B = P + w L + G_L - V_A",
            r"M_P = M_0 - \frac{F h a}{L}, \quad M_C = -F h",
            r"T = \frac{\frac{P a b (L + a)}{2 L} + \frac{w L^3}{8}}{h (L + k_I h)}, \quad T_A = T - F",
            r"V_{Ah} = V_0 - \frac{T h}{L}, \quad V_{Bh} = P + w L + G_L - V_{Ah}",
            r"M_{Ph} = M_0 - \frac{T h a}{L}, \quad M_{Ch} = -T h",
        ],
    },
    "mechanical/K-3414": {
        "group": "crane-girders",
        "slug": "k-3414-ship-block-turning",
        "featured_case": "K-3414-V1",
        "guidance": (
            "Use this to plan how a goliath crane turns a ship block in the air with its upper and lower "
            "trolley. One hook takes over more and more of the weight as the block turns, and at one angle it "
            "carries everything. Compare the largest force with the rating of that hook, not with the rating "
            "of the whole crane. Step through several angles, and check the lugs for the changing direction "
            "of pull."
        ),
        "formulas_latex": [
            r"\begin{aligned} x_A &= -a_1 \cos \theta + c_1 \sin \theta \\ x_B &= a_2 \cos \theta + c_2 \sin \theta, \quad e = x_B - x_A \end{aligned}",
            r"F_1 = m g \frac{x_B}{e}, \quad F_2 = -m g \frac{x_A}{e}",
            r"\Delta h = -(a_1 + a_2) \sin \theta + (c_2 - c_1) \cos \theta",
            r"F_{1max} = \max_{0 \ldots \theta} F_1, \quad F_{2max} = \max_{0 \ldots \theta} F_2",
            r"\tan \theta_0 = \frac{a_1}{c_1}",
            r"\begin{aligned} R_2 &= \frac{F_1 x_1 + F_2 (x_1 + e)}{S}, \quad R_1 = F_1 + F_2 - R_2 \\ M &= \max [R_1 x_1, R_2 (S - x_1 - e)] \end{aligned}",
        ],
    },
    "mechanical/K-3415": {
        "group": "crane-girders",
        "slug": "k-3415-rubber-tyred-gantry",
        "featured_case": "K-3415-V1",
        "guidance": (
            "Use this for container and boat cranes on tyres. Put the trolley at its nearest place to one "
            "side to get the largest corner load. The tyre pressure sets how large the area on the ground is, "
            "so it also sets the load on the pavement. The torque is for wheels that turn while the crane "
            "stands still, which is the hardest case for the steering and for the tyres."
        ),
        "formulas_latex": [
            r"V = \frac{m_c g}{2} + (m_t + m_Q) g k, \quad k = 1 - \frac{y}{S} \text{ or } \frac{y}{S}",
            r"M = \left[ \frac{m_c h_c}{2} + (m_t + m_Q) k h_t \right] a + \frac{H h_w}{2}",
            r"R = \frac{V}{2} + \frac{M}{B}, \quad R_m = \min \left( \frac{V}{2} - \frac{M}{B} \right), \quad F = \frac{R}{n}",
            r"A = \frac{F}{p}, \quad s = \frac{A}{b}",
            r"\begin{aligned} d &= \sqrt{s^2 + b^2} \\ r_m &= \frac{1}{6} \left[ d + \frac{s^2}{2 b} \ln \frac{b + d}{s} + \frac{b^2}{2 s} \ln \frac{s + d}{b} \right] \end{aligned}",
            r"T_1 = \mu F r_m, \quad T = n (T_1 + f F c), \quad F_z = \frac{T}{r}",
            r"\eta = \frac{F}{F_a}",
        ],
    },
    "mechanical/K-3416": {
        "group": "crane-girders",
        "slug": "k-3416-light-mobile-gantry",
        "featured_case": "K-3416-V1",
        "guidance": (
            "Use this before you push a small gantry with a load on it. A high load and a short wheel base "
            "tip easily when a castor meets a sill. Compare the push force with what the people can hold on "
            "the slope, also on the way down. If the safety against tipping is low, lower the load close to "
            "the floor, move slowly, or set the load down and move it in another way."
        ),
        "formulas_latex": [
            r"\begin{aligned} \alpha &= \arctan \frac{i}{100}, \quad G = (m_Q + m_g) g \\ L &= (m_Q h + m_g h_g) g \end{aligned}",
            r"F = G (f \cos \alpha + \sin \alpha)",
            r"M_h = \frac{G \cos \alpha B}{2}, \quad M_t = L \left( \sin \alpha + \frac{a}{g} \right), \quad \nu = \frac{M_h}{M_t}",
            r"\begin{aligned} m_1 &= m_Q \left( 1 - \frac{x}{S} \right) \\ R &= \frac{(m_1 + m_g / 2) g \cos \alpha}{2} + \frac{(m_1 h + m_g h_g / 2) g}{B} \left( \sin \alpha + \frac{a}{g} \right) \end{aligned}",
            r"a_t = g \left( \frac{M_h}{L} - \sin \alpha \right), \quad i_t = \frac{100 G B}{2 L}, \quad H_t = \frac{M_h - M_t}{h}",
            r"M = \frac{(1 + \psi) m_Q g S}{4} + \frac{q g S^2}{8}, \quad \sigma = \frac{M}{W}",
            r"\delta = \frac{m_Q g S^3}{48 E I} + \frac{5 q g S^4}{384 E I}",
        ],
    },
    "mechanical/K-4001": {
        "group": "crane-booms",
        "slug": "k-4001-lattice-boom-forces",
        "featured_case": "K-4001-V1",
        "guidance": (
            "Use this for crawler cranes and other cranes with a boom on ropes. Such a boom mostly works as a "
            "strut. A small angle between ropes and boom makes the pull and the compression very large. Few "
            "parts of hoist rope add compression too. Side loads look small, but over a long boom they often "
            "decide."
        ),
        "formulas_latex": [
            r"F_Q = \varphi m_Q g, \quad G = m_b g, \quad S = \frac{F_Q}{n \eta}, \quad r = L \cos \theta",
            r"T = \frac{(F_Q L + G r_b) \cos \theta}{L \sin \beta}",
            r"N_h = F_Q \sin \theta + S + T \cos \beta, \quad N_f = N_h + G \sin \theta",
            r"M_g = \frac{G L \cos \theta}{8}",
            r"M_s = F_s L + \frac{w L^2}{2}, \quad V_s = F_s + w L",
            r"Q_f = (F_Q + G) \cos \theta - T \sin \beta, \quad R_f = \sqrt{N_f^2 + Q_f^2}",
        ],
    },
    "mechanical/K-4002": {
        "group": "crane-booms",
        "slug": "k-4002-lattice-boom-section",
        "featured_case": "K-4002-V1",
        "guidance": (
            "Use this for lattice booms and masts before the buckling check. Thin diagonals make a boom "
            "softer than its chords suggest, and the effective slenderness shows by how much. The effect is "
            "large for short, wide booms and small for long ones. Take the buckling lengths from the pages "
            "for booms on ropes or for free masts."
        ),
        "formulas_latex": [
            r"\begin{aligned} A &= 4 A_c, \quad I_y = 4 I_c + A_c h^2 \\ I_z &= 4 I_c + A_c b^2 \end{aligned}",
            r"\begin{aligned} A &= 2 A_c + A_1, \quad z_c = \frac{2 A_c h}{A} \\ I_y &= 2 I_c + I_1 + 2 A_c (h - z_c)^2 + A_1 z_c^2 \\ I_z &= 2 I_c + I_1 + \tfrac{1}{2} A_c b^2 \end{aligned}",
            r"\frac{1}{S} = \frac{1}{E A_d \sin^2 \alpha \cos \alpha} + \frac{\tan \alpha}{E A_p}",
            r"S_y = 2 S, \quad S_z = 2 S_f",
            r"\begin{aligned} S_y &= 2 S \cos^2 \beta, \quad \tan \beta = \frac{b}{2 h} \\ S_z &= 2 S \sin^2 \beta + S_f \end{aligned}",
            r"\lambda = \frac{l}{i}, \quad \lambda_e = \sqrt{\lambda^2 + \frac{\pi^2 E A}{S}}, \quad N = \frac{\pi^2 E A}{\lambda_e^2}",
        ],
    },
    "mechanical/K-4003": {
        "group": "crane-booms",
        "slug": "k-4003-boom-luffing-plane",
        "featured_case": "K-4003-V1",
        "guidance": (
            "Use this for the plane in which the boom goes up and down. A long, low boom sags under its own "
            "weight, and the axial force from the ropes makes this moment grow. Take the axial force from the "
            "page for lattice booms on luffing ropes. Then check the chord forces against buckling between "
            "two joints, and check the sideways direction too."
        ),
        "formulas_latex": [
            r"q = m g \cos \theta, \quad N_{cr} = \frac{\pi^2 E I}{L^2}, \quad k = \sqrt{\frac{N}{E I}}",
            r"M_1 = \max_x \left( \frac{q x (L - x)}{2} + \frac{M_h x}{L} \right)",
            r"M(x) = \frac{q}{k^2} (\cos k x - 1) + D \sin k x",
            r"D = \frac{M_h + \frac{q}{k^2} (1 - \cos k L)}{\sin k L}, \quad M_2 = \max |M(x)|",
            r"f = \frac{1}{N} \left( M(\tfrac{L}{2}) - \frac{q L^2}{8} - \frac{M_h}{2} \right)",
            r"F_c = \frac{1}{n} \left( \frac{N}{2} + \frac{|M_2|}{h} \right), \quad F_t = \frac{1}{n} \left( \frac{|M_2|}{h} - \frac{N}{2} \right)",
        ],
    },
    "mechanical/K-4004": {
        "group": "crane-booms",
        "slug": "k-4004-boom-sideways-buckling",
        "featured_case": "K-4004-V3",
        "guidance": (
            "Use this for the sideways stability of a boom that hangs on ropes. A boom that moves sideways "
            "pulls its ropes along, and they pull it back. So the buckling length is shorter than twice the "
            "boom. Long pendants to a far point help less than short ones. Take the axial force from the page "
            "for lattice booms on luffing ropes."
        ),
        "formulas_latex": [
            r"\kappa = \left( \frac{T}{l_T} + \frac{S}{l_S} \right) \frac{L}{N}",
            r"(1 - \kappa) \cos u + \kappa \frac{\sin u}{u} = 0",
            r"\mu = \frac{\pi}{u}, \quad l_0 = \mu L",
            r"N_{cr} = \frac{\pi^2 E I_z}{(\mu L)^2}, \quad \nu = \frac{N_{cr}}{N}",
            r"\lambda = \frac{l_0}{\sqrt{I_z / A}}",
            r"k_a = \frac{1}{1 - N / N_{cr}}",
        ],
    },
    "mechanical/K-4008": {
        "group": "crane-booms",
        "slug": "k-4008-lattice-boom-foot",
        "featured_case": "K-4008-V1",
        "guidance": (
            "Use this for the section of a lattice boom that narrows toward its foot pins. Take compression, "
            "moment and shear at the foot from the page for the boom as a whole. The chords bend where the "
            "taper starts, and there they push outward, so this place needs a stiff frame. A head section "
            "that narrows toward the sheaves works in the same way."
        ),
        "formulas_latex": [
            r"P_1 = \frac{N}{2} + \frac{M}{B_f}, \quad P_2 = \frac{N}{2} - \frac{M}{B_f}, \quad M_0 = |M - Q l|",
            r"u = \frac{B - B_f}{2 l}, \quad w = \frac{H - H_f}{2 l}, \quad \tan \alpha = \sqrt{u^2 + w^2}",
            r"S = \left[ \frac{N}{4} + \max \left( \frac{M_0}{2 B}, \frac{M}{2 B_f} \right) \right] \sqrt{1 + u^2 + w^2}",
            r"K_1 = \left( \frac{N}{4} + \frac{M_0}{2 B} \right) |u|, \quad K_2 = \left( \frac{N}{4} + \frac{M_0}{2 B} \right) w",
            r"M_b = \frac{Q a}{4}, \quad V_b = \frac{Q a}{2 \min(B, B_f)}",
            r"\sigma_1 = \frac{S}{A}, \quad \sigma_2 = \frac{M_b}{W}",
        ],
    },
    "mechanical/K-4011": {
        "group": "crane-booms",
        "slug": "k-4011-boom-raising",
        "featured_case": "K-4011-V1",
        "guidance": (
            "Use this for the first moment when a long boom leaves its supports on the ground. The ropes then "
            "pull at a flat angle, so their force and the compression in the boom are at their largest. A "
            "higher mast head lowers both. If the ropes hold the boom far from its head, look at the moment "
            "at the fixing point too."
        ),
        "formulas_latex": [
            r"q = \frac{m_b g}{L}, \quad G = m_h g, \quad \tan \beta = \frac{y_A}{a + x_A}",
            r"S = \frac{q L^2 / 2 + G L}{a \sin \beta}, \quad N = S \cos \beta",
            r"V = q L + G - S \sin \beta",
            r"\begin{aligned} M_1 &= \frac{V^2}{2 q} \quad (V > 0) \\ M_2 &= \frac{q (L - a)^2}{2} + G (L - a) \end{aligned}",
            r"M_{max} = \max(M_1, M_2), \quad \sigma = \frac{M_{max}}{W} + \frac{N}{A}",
        ],
    },
    "mechanical/K-4012": {
        "group": "crane-booms",
        "slug": "k-4012-boom-sag",
        "featured_case": "K-4012-V1",
        "guidance": (
            "Use this to see how far a long boom hangs through between foot and head. The axial force of load "
            "and ropes makes the sag grow, slowly at first and then fast near the buckling load. Check a long "
            "boom at a low angle, where its weight bends it the most. Compare the slope at the ends with a "
            "survey of the real boom. A larger value points to damage or to loose joints."
        ),
        "formulas_latex": [
            r"w = q g \cos \theta, \quad N = N_0 + \frac{q g L \sin \theta}{2}",
            r"N_E = \frac{\pi^2 E I}{L^2}, \quad k = \sqrt{\frac{N}{E I}}",
            r"\delta_x = \frac{w}{N} \left[ \frac{\tan(k L / 2) \sin(k x) + \cos(k x) - 1}{k^2} - \frac{x (L - x)}{2} \right]",
            r"\delta = \delta_x(L / 2), \quad \delta_0 = \frac{5 w L^4}{384 E I}, \quad \kappa = \frac{\delta}{\delta_0}, \quad \lambda = \frac{L}{\delta}",
            r"\varphi = \frac{w}{N} \left[ \frac{\tan(k L / 2)}{k} - \frac{L}{2} \right]",
            r"M = \frac{w L^2}{8} + N \delta",
        ],
    },
    "mechanical/K-4015": {
        "group": "crane-booms",
        "slug": "k-4015-boom-geometry",
        "featured_case": "K-4015-V1",
        "guidance": (
            "Use this to choose a boom length before you open the load chart. Enter the radius to get the "
            "angle, or the angle to get the radius. When the load goes onto a roof, enter the edge of the "
            "building as well: the boom often touches the edge long before it is too short. A jib helps most "
            "in this case."
        ),
        "formulas_latex": [
            r"\begin{aligned} A &= \sqrt{L^2 + l^2 + 2 L l \cos \delta}, \quad \psi = \arctan \frac{l \sin \delta}{L + l \cos \delta} \\ \theta_b &= \psi + \arccos \frac{R - a}{A} \end{aligned}",
            r"R_h = a + L \cos \theta_b + l \cos(\theta_b - \delta)",
            r"H_b = h_0 + L \sin \theta_b, \quad H_t = H_b + l \sin(\theta_b - \delta)",
            r"H_h = H_t - c, \quad \Delta H = H_h - H_L",
            r"s_e = (x_e - a) \sin \theta_b - (z_e - h_0) \cos \theta_b - \frac{d}{2}",
        ],
    },
    "mechanical/K-4016": {
        "group": "crane-booms",
        "slug": "k-4016-load-boom-clearance",
        "featured_case": "K-4016-V1",
        "guidance": (
            "Use this when you plan a lift with a wide or tall load. A steep boom comes close to the load "
            "long before the hook reaches the head, so the load chart alone does not tell you how high the "
            "load can go. Longer slings cost lift height but keep the load away from the boom. A longer boom "
            "at the same angle helps most, or a jib that moves the rope outward."
        ),
        "formulas_latex": [
            r"s = (h_1 + h_2) \cos \varphi - \left( \frac{w}{2} - c \right) \sin \varphi - \frac{D}{2}",
            r"d_{min} = \max \left\{ \frac{s_0 + D/2 + (w/2 - c) \sin \varphi}{\cos \varphi}, h_2 \right\}",
            r"H_h = h_0 + L \sin \varphi, \quad H_u = H_h - h_1 - h_2 - h_3",
            r"H_{max} = H_h - d_{min} - h_3, \quad \Delta H = H_{max} - H_o",
            r"w_{max} = 2 \left[ c + \frac{(h_1 + h_2) \cos \varphi - D/2 - s_0}{\sin \varphi} \right]",
        ],
    },
    "mechanical/K-4101": {
        "group": "crane-booms",
        "slug": "k-4101-telescopic-boom-stresses",
        "featured_case": "K-4101-V3",
        "guidance": (
            "Use this for any section of a telescopic boom beyond the luffing cylinder. Start at the foot of "
            "each section, where the moment is largest. The hoist rope on top of the boom lowers the moment a "
            "little but adds compression. Side load from wind and slewing often decides, since booms are "
            "narrow. Take the section moduli from the page for boom sections."
        ),
        "formulas_latex": [
            r"N = (P + m_o g) \sin \theta + S, \quad V = (P + m_o g) \cos \theta",
            r"M = (P s + m_o g s_o) \cos \theta - S e_r",
            r"\begin{aligned} V_y &= F_y + w_y s, \quad T = F_y e_h \\ M_z &= F_y s + \tfrac{1}{2} w_y s^2 \end{aligned}",
            r"\begin{aligned} \sigma_o &= -\frac{N}{A} + \frac{M}{W_o} \pm \frac{M_z}{W_z} \\ \sigma_u &= -\frac{N}{A} - \frac{M}{W_u} \pm \frac{M_z}{W_z} \end{aligned}",
            r"\tau = \frac{V}{2 h_s t_s} + \frac{T}{2 A_0 t_s}",
            r"\sigma_v = \sqrt{\sigma^2 + 3 \tau^2}",
        ],
    },
    "mechanical/K-4102": {
        "group": "crane-booms",
        "slug": "k-4102-telescopic-boom-pads",
        "featured_case": "K-4102-V1",
        "guidance": (
            "Use this for each joint of a telescopic boom, from the outer end to the foot. The two lines of "
            "pads work like a pair of hands on a stick. The shorter the overlap, the harder they press. The "
            "force at the front pads is larger than the load itself, so the plates there need stiffeners."
        ),
        "formulas_latex": [
            r"M_1 = F b + M_0 + G x_g",
            r"R_2 = \frac{M_1}{e}, \quad R_1 = F + G + R_2",
            r"M_{1s} = F_s b + M_s, \quad R_{2s} = \frac{M_{1s}}{e}, \quad R_{1s} = F_s + R_{2s}",
            r"R_p = \frac{R_1}{2} + \frac{T}{s}",
            r"R_r = \sqrt{R_1^2 + R_{1s}^2}, \quad p = \frac{R_p}{A_p}",
        ],
    },
    "mechanical/K-4104": {
        "group": "crane-booms",
        "slug": "k-4104-boom-section-properties",
        "featured_case": "K-4104-V2",
        "guidance": (
            "Use this to compare boom shapes of the same mass. Bends or a round bottom make the lower plates "
            "narrow, so they buckle later, but they take a little height from the section. Enter plate sizes "
            "along the mid-lines, not the outer edges. Then use the results on the page for the overlap of "
            "the sections."
        ),
        "formulas_latex": [
            r"A = \sum s_i t_i, \quad z_c = \frac{\sum s_i t_i z_i}{A}",
            r"I_y = \sum t_i \int (z - z_c)^2 \, ds, \quad I_z = \sum t_i \int y^2 \, ds",
            r"W_o = \frac{I_y}{z_c + t_o / 2}, \quad W_u = \frac{I_y}{h_t - z_c + t_u / 2}, \quad W_z = \frac{2 I_z}{b + t_s}",
            r"I_t = \frac{4 A_0^2}{\sum s_i / t_i}",
            r"m = \rho A",
        ],
    },
    "mechanical/K-4106": {
        "group": "crane-booms",
        "slug": "k-4106-stepped-boom-buckling",
        "featured_case": "K-4106-V3",
        "guidance": (
            "Use this for a boom that is fully or partly extended. The thin outer sections bend most and "
            "lower the critical force far below that of the foot section alone. Run it for sideways bending "
            "first, where nothing holds the head. A hoist rope along the boom helps, so enter its share of "
            "the axial force. Use the last factor on the side moments."
        ),
        "formulas_latex": [
            r"E I_i w'' + N w = 0, \quad w(L) = 0",
            r"\kappa \frac{w(0)}{L} - (1 - \kappa) \, w'(0) = 0",
            r"\mu = \frac{\pi}{L} \sqrt{\frac{E I_1}{N_{cr}}}, \quad l_0 = \mu L",
            r"\mu_2 = \frac{\mu}{\mu(I_i = I_1)}, \quad I_e = \frac{I_1}{\mu_2^2}",
            r"\nu = \frac{N_{cr}}{N}, \quad k_a = \frac{1}{1 - N / N_{cr}}",
        ],
    },
    "mechanical/K-4109": {
        "group": "crane-booms",
        "slug": "k-4109-luffing-cylinder",
        "featured_case": "K-4109-V1",
        "guidance": (
            "Use this for truck cranes, loader cranes and small harbour cranes. The cylinder pushes with a "
            "short lever arm, so its force is many times the load. The force is often largest with the boom "
            "low. Check several angles, because the lever arm changes with each one. The pin at the pivot "
            "gets almost as much force as the cylinder."
        ),
        "formulas_latex": [
            r"x_2 = d \cos \theta + f \sin \theta, \quad y_2 = d \sin \theta - f \cos \theta, \quad x_1 = a, \quad y_1 = -c",
            r"l_c = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}, \quad p = \frac{a (y_2 - y_1) + c (x_2 - x_1)}{l_c}",
            r"M = (\varphi m_Q L + m_b r_b) \, g \cos \theta, \quad F = \frac{M}{p}, \quad F_1 = \frac{F}{z}",
            r"\begin{aligned} S &= \frac{\varphi m_Q g}{n}, \quad R = \sqrt{R_x^2 + R_y^2} \\ R_x &= S \cos \theta - F \, \frac{x_2 - x_1}{l_c} \\ R_y &= (\varphi m_Q + m_b) g + S \sin \theta - F \, \frac{y_2 - y_1}{l_c} \end{aligned}",
            r"M_d = \varphi m_Q g (L - d) \cos \theta, \quad N = \varphi m_Q g \sin \theta + S",
            r"r = L \cos \theta - u",
        ],
    },
    "mechanical/K-4113": {
        "group": "crane-booms",
        "slug": "k-4113-knuckle-boom-cylinders",
        "featured_case": "K-4113-V2",
        "guidance": (
            "Use this for a folding boom on a truck or a ship. The lever of each cylinder changes with the "
            "angle of its joint, so a load that is easy in one position can stall in another. Run the page "
            "for several positions at the same reach. The moment at the foot joint also goes into the column "
            "and the truck frame."
        ),
        "formulas_latex": [
            r"R = L_1 \cos \theta_1 + L_2 \cos \theta_2, \quad H = L_1 \sin \theta_1 + L_2 \sin \theta_2",
            r"M_2 = g \cos \theta_2 \, (\varphi m_Q L_2 + m_2 s_2)",
            r"\begin{aligned} M_1 &= M_2 + g \cos \theta_1 \left[ (\varphi m_Q + m_2) L_1 + m_1 s_1 \right] \\ M_Q &= \varphi m_Q g R \end{aligned}",
            r"r = \frac{a b \sin \psi}{\sqrt{a^2 + b^2 - 2 a b \cos \psi}}, \quad F = \frac{M}{r}",
            r"p = \frac{4 F}{\pi D^2}",
        ],
    },
    "mechanical/K-4202": {
        "group": "crane-booms",
        "slug": "k-4202-a-frame",
        "featured_case": "K-4202-V1",
        "guidance": (
            "Use this after the page on the boom, which gives the pull of the luffing ropes. The strut pushes "
            "the turntable down in front, the back stay pulls it up behind. A wide foot and a high frame keep "
            "both forces small. The pull at the rear foot is what the pins, the welds and the counterweight "
            "must hold."
        ),
        "formulas_latex": [
            r"S_w = \frac{T}{n \eta}, \quad l_w = \sqrt{(x_w - x_t)^2 + h^2}",
            r"H = T \cos \delta + S_w \frac{x_w - x_t}{l_w}, \quad V = T \sin \delta + S_w \frac{h}{l_w}",
            r"l_f = \sqrt{(x_t - x_f)^2 + h^2}, \quad l_r = \sqrt{(x_t - x_r)^2 + h^2}",
            r"D = \frac{l_f \left( V (x_t - x_r) + H h \right)}{h (x_f - x_r)}",
            r"Z = \frac{l_r \left( V (x_t - x_f) + H h \right)}{h (x_f - x_r)}",
            r"V_f = \frac{D h}{l_f}, \quad V_r = \frac{Z h}{l_r}",
        ],
    },
    "mechanical/K-4205": {
        "group": "crane-booms",
        "slug": "k-4205-boom-stops-recoil",
        "featured_case": "K-4205-V1",
        "guidance": (
            "Use this for the struts or cylinders that stop a boom from falling over backward. When a sling "
            "breaks, the stretched luffing ropes throw the boom back. The steepest boom position is the "
            "worst, because there the weight of the boom slows it down the least. Repeat the calculation with "
            "the largest load at that position. A softer stop needs more travel but gives a smaller force."
        ),
        "formulas_latex": [
            r"K = c r_s^2, \quad M_h = M_b - M_w, \quad \varphi_s = \frac{M_Q + M_h}{K}",
            r"\varphi \le \varphi_s: \quad E = M_Q \varphi - \frac{K \varphi^2}{2}",
            r"\varphi > \varphi_s: \quad E = M_Q \varphi_s - \frac{K \varphi_s^2}{2} - M_h (\varphi - \varphi_s)",
            r"E(\varphi_f) = 0, \quad \omega = \sqrt{\frac{2 E_g}{J}}, \quad E_g = E(\varphi_g)",
            r"E(\varphi) = F_0 y + \frac{k y^2}{2}, \quad y = r (\varphi - \varphi_g)",
            r"F = F_0 + k y, \quad \eta = \frac{F}{F_a}",
        ],
    },
    "mechanical/K-4206": {
        "group": "crane-booms",
        "slug": "k-4206-boom-counterweight-balance",
        "featured_case": "K-4206-V1",
        "guidance": (
            "Use this to choose a counterweight that takes work off the luffing drive. A weight in line with "
            "the boom can balance it at every angle, but a weight at an angle to the boom fits only part of "
            "the range. Start with the mass that evens out both ends, then look at the largest moment in "
            "between. Many cranes keep a little weight in the boom so that it sinks by itself and never "
            "rises."
        ),
        "formulas_latex": [
            r"B = (m_b r_b + m_h L) g, \quad C = m_c r_c g",
            r"M(\varphi) = B \cos \varphi - C \cos(\varphi + \delta)",
            r"M_1 = M(\varphi_1), \quad M_2 = M(\varphi_2), \quad M_m = \max_{\varphi_1 \le \varphi \le \varphi_2} |M(\varphi)|",
            r"m_e = \frac{B (\cos \varphi_1 + \cos \varphi_2)}{r_c g \left[ \cos(\varphi_1 + \delta) + \cos(\varphi_2 + \delta) \right]}",
            r"\eta = \frac{M_m}{B \cos \varphi_1}, \quad F = \frac{M_m}{a}",
        ],
    },
    "mechanical/K-4207": {
        "group": "crane-booms",
        "slug": "k-4207-double-lever-jib",
        "featured_case": "K-4207-V1",
        "guidance": (
            "Use this to lay out a level-luffing jib. The drive only has to overcome friction and wind if the "
            "head moves on a level line, so change the lengths until the change of height is small. Watch the "
            "largest lever as well, because a short steep part of the path needs a strong drive even if the "
            "total change is small."
        ),
        "formulas_latex": [
            r"A = L (\cos \theta, \sin \theta), \quad C = (-x_C, y_C)",
            r"|B - A| = r, \quad |B - C| = l",
            r"P = A + f (\cos \delta, \sin \delta), \quad \delta = \angle(B - A) - \gamma",
            r"R = P_x, \quad H = P_y, \quad \Delta H = H_{max} - H_{min}, \quad p = \frac{\Delta H}{R_{max} - R_{min}}",
            r"a = \left| \frac{dH}{d\theta} \right|, \quad M_L = m_Q g \, a_{max}",
        ],
    },
    "mechanical/K-4208": {
        "group": "crane-booms",
        "slug": "k-4208-double-lever-forces",
        "featured_case": "K-4208-V2",
        "guidance": (
            "Use this after the page for the path of the head, with the same lengths. It gives the forces for "
            "the sections of boom, jib and tie bar, and the force the luffing drive has to hold. Hoist ropes "
            "that run back over the jib take over part of the pull of the tie bar. Run the smallest and the "
            "largest radius and some angles between them."
        ),
        "formulas_latex": [
            r"A = L (\cos \theta, \sin \theta), \quad |B - A| = r, \quad |B - C| = l, \quad C = (-x_C, y_C)",
            r"M_A = g (\varphi m_Q f + m_j s_j) \cos \delta + F_s f \sin \delta",
            r"Z = \frac{M_A}{a_B}, \quad F_l = Z - S",
            r"F_A = \left| F_s \vec{e}_x - (\varphi m_Q + m_j) g \, \vec{e}_y + Z \vec{u} \right|, \quad \vec{u} = \frac{C - B}{l}",
            r"M_O = -A \times \vec{F}_A + m_b g s_b \cos \theta, \quad F_z = \frac{M_O}{a_z}",
        ],
    },
    "mechanical/K-4209": {
        "group": "crane-booms",
        "slug": "k-4209-level-luffing-rope",
        "featured_case": "K-4209-V1",
        "guidance": (
            "Use this to place the guide pulley of a level-luffing crane. When the boom rises, rope between "
            "its head and the pulley gets free and lowers the hook by the same amount. Start with the ratio "
            "that gives equal heights at both ends. Then move the pulley up, down or sideways until the "
            "difference over the range is small. The moment that is left shows how hard the luffing drive "
            "must work for the load."
        ),
        "formulas_latex": [
            r"d(\theta) = \sqrt{(L \cos \theta + a)^2 + (L \sin \theta - H)^2}",
            r"y = L (\sin \theta - \sin \theta_1), \quad z = y - \frac{i_c}{i_h} [d(\theta_1) - d(\theta)]",
            r"\Delta z = \max z - \min z, \quad \Delta R = L (\cos \theta_1 - \cos \theta_2), \quad \kappa = \frac{\Delta z}{\Delta R}",
            r"r_0 = \frac{L (\sin \theta_2 - \sin \theta_1)}{d(\theta_1) - d(\theta_2)}",
            r"\begin{aligned} M &= m g \frac{dz}{d\theta}, \quad R = L \cos \theta \\ \frac{dz}{d\theta} &= L \cos \theta - \frac{i_c}{i_h} \frac{L (a \sin \theta + H \cos \theta)}{d(\theta)} \end{aligned}",
        ],
    },
    "mechanical/K-4301": {
        "group": "crane-booms",
        "slug": "k-4301-pillar-jib-crane",
        "featured_case": "K-4301-V1",
        "guidance": (
            "Use this for a jib crane on its own column. The moment is the same over the whole height, so a "
            "taller column does not get more stress, but the hook sinks more. If the hook sinks too far, the "
            "trolley rolls outward by itself and the jib turns to its low side. Choose the column by its "
            "stiffness first."
        ),
        "formulas_latex": [
            r"M = P a + \frac{q a^2}{2}, \quad N = P + q a + G_c",
            r"\sigma = \frac{M}{W_c} + \frac{N}{A_c}",
            r"\theta = \frac{M H}{E I_c}, \quad u = \frac{M H^2}{2 E I_c}",
            r"\delta_j = \frac{P a^3}{3 E I_j} + \frac{q a^4}{8 E I_j}, \quad \delta = \theta a + \delta_j",
            r"\delta_P = \frac{P a^2 H}{E I_c} + \frac{P a^3}{3 E I_j}, \quad \lambda = \frac{a + H}{\delta_P}",
        ],
    },
    "mechanical/K-4302": {
        "group": "crane-booms",
        "slug": "k-4302-jib-crane-column-base",
        "featured_case": "K-4302-V2",
        "guidance": (
            "Use this for the foot of a pillar jib crane that can turn all the way round. Every bolt gets the "
            "full pull once in each turn, so the bolts see many load changes. Take the moment from the page "
            "for jib cranes, with the dynamic factor. A larger bolt circle lowers the pull but bends the "
            "plate more, unless ribs stiffen it."
        ),
        "formulas_latex": [
            r"F_t = \frac{4 M}{n D} - \frac{N}{n}, \quad F_c = \frac{4 M}{n D} + \frac{N}{n}",
            r"V = \frac{H}{n} + \frac{2 T}{n D}",
            r"U = \sqrt{\left( \frac{F_t}{F_a} \right)^2 + \left( \frac{V}{V_a} \right)^2}",
            r"c = \frac{D - d_c}{2}, \quad w = \frac{\pi d_c}{n}",
            r"\sigma = \frac{6 F c}{w t^2}, \quad t_{req} = \sqrt{\frac{6 F c}{w \sigma_a}}, \quad F = \max(F_t, F_c)",
        ],
    },
    "mechanical/K-4305": {
        "group": "crane-booms",
        "slug": "k-4305-wall-jib-crane",
        "featured_case": "K-4305-V1",
        "guidance": (
            "Use this before you hang a jib crane on a building column. The brackets get a pair of forces "
            "that is several times the load, because they sit close together. Give the forces and the moment "
            "to the engineer of the building. More height between the brackets lowers the forces, but not the "
            "moment."
        ),
        "formulas_latex": [
            r"V = (\varphi m_Q + m_h + m_j) \, g",
            r"M = (\varphi m_Q + m_h) \, g R + m_j g r_j",
            r"H = \frac{M}{h}, \quad H_t = \frac{F_h h_F}{h}, \quad R_b = \sqrt{H^2 + V^2}",
            r"H_e = \frac{M + V e}{H_c}",
            r"M_c = \max \left( H_e z, \; |H_e z - V e|, \; H_e (H_c - z - h) \right)",
        ],
    },
    "mechanical/K-4306": {
        "group": "crane-booms",
        "slug": "k-4306-floor-ceiling-jib",
        "featured_case": "K-4306-V2",
        "guidance": (
            "Use this for a jib crane whose column turns in a bearing on the floor and one below the ceiling. "
            "It needs no heavy foundation, but the building has to take the side force at the top. A tall "
            "column makes this force smaller. Ask the designer of the building before you fix the upper "
            "bearing to a roof beam."
        ),
        "formulas_latex": [
            r"M = g (\varphi m_Q R + m_a x_a), \quad H = \frac{M}{h}",
            r"V = g (\varphi m_Q + m_a + m_c)",
            r"M_u = H a, \quad M_o = H (h - a)",
            r"\sigma = \frac{\max(M_u, M_o)}{W} + \frac{V}{A}",
            r"\theta = \frac{M \left[ a^3 + (h - a)^3 \right]}{3 E I h^2}, \quad \delta = \theta R",
        ],
    },
    "mechanical/K-4307": {
        "group": "crane-booms",
        "slug": "k-4307-jib-roller-load",
        "featured_case": "K-4307-V1",
        "guidance": (
            "Use this for jib cranes whose arm hangs on a top pivot and leans on two rollers lower down the "
            "pillar. A larger height between pivot and rollers lowers the forces. Rollers that stand far "
            "apart around the pillar hold the jib steady, but each of them gets more load. The push at the "
            "hook shows if one person can still turn the loaded jib by hand."
        ),
        "formulas_latex": [
            r"V = (\varphi m_Q + m_j) g, \quad H = \frac{(\varphi m_Q r + m_j r_j) g}{h}",
            r"N = \frac{H}{2 \cos \beta}, \quad N_s = N \sin \beta",
            r"M_t = \mu_1 N D + \mu_2 (H r_1 + V r_2), \quad F = \frac{M_t}{r}",
            r"p = \frac{N}{b}, \quad \eta = \frac{N}{N_a}",
        ],
    },
    "mechanical/K-4308": {
        "group": "crane-booms",
        "slug": "k-4308-jib-push-force",
        "featured_case": "K-4308-V1",
        "guidance": (
            "Use this to decide if people can turn a jib crane by hand or if it needs a motor. Friction in "
            "the side bearings usually asks for the most force, and a larger distance between them helps. "
            "Roller bearings make turning easy, but then a small lean of the column is enough to let the jib "
            "drift. A brake or an upright column stops that."
        ),
        "formulas_latex": [
            r"M = g (m_Q R + m_a x_a), \quad H = \frac{M}{h}, \quad V = g (m_Q + m_a + m_c)",
            r"M_f = \mu \left( \frac{V d_a}{2} + H d_r \right)",
            r"M_t = M \sin \gamma, \quad \sin \gamma_1 = \frac{M_f}{M}",
            r"M_a = \left( m_Q R^2 + \tfrac{4}{3} m_a x_a^2 \right) \frac{v}{R t_a}",
            r"F_1 = \frac{M_f + M_t}{R_p}, \quad F_2 = \frac{M_f + M_t + M_a}{R_p}",
        ],
    },
    "mechanical/K-4309": {
        "group": "crane-booms",
        "slug": "k-4309-articulated-jib",
        "featured_case": "K-4309-V1",
        "guidance": (
            "Use this for jib cranes with a joint in the middle, which reach around posts and machines. Run "
            "the straight jib for the largest moment on the column and a right angle for the largest torque "
            "in the inner arm. A closed section such as a box or a tube takes this torque far better than an "
            "I-beam does."
        ),
        "formulas_latex": [
            r"F = \varphi m_Q g, \quad R = \sqrt{l_1^2 + l_2^2 + 2 l_1 l_2 \cos \varphi_k}, \quad V = F + (m_1 + m_2) g",
            r"M_2 = F l_2 + \frac{m_2 g l_2}{2}, \quad H_2 = \frac{M_2}{h_2}",
            r"M_1 = (F + m_2 g) l_1 + \frac{m_1 g l_1}{2} + M_2 \cos \varphi_k, \quad T_1 = M_2 \sin \varphi_k",
            r"M_c = \sqrt{M_1^2 + T_1^2}, \quad H_1 = \frac{M_c}{h_1}",
            r"f = F \left[ \frac{l_1^3 / 3 + l_1^2 c + l_1 c^2}{E I_1} + \frac{l_1 s^2}{G I_t} + \frac{l_2^3}{3 E I_2} \right]",
            r"c = l_2 \cos \varphi_k, \quad s = l_2 \sin \varphi_k, \quad G = \frac{E}{2.6}",
        ],
    },
    "mechanical/K-4310": {
        "group": "crane-booms",
        "slug": "k-4310-wall-travelling-jib",
        "featured_case": "K-4310-V2",
        "guidance": (
            "Use this for a jib crane that runs on rails along a wall below a bridge crane. With the jib "
            "square to the wall the side rollers get their largest load, and with the jib along the wall one "
            "wheel does. Give the largest values to the designer of the building, who needs them as moving "
            "loads on the wall columns."
        ),
        "formulas_latex": [
            r"\begin{aligned} G &= g (\varphi m_Q + m_a + m_f) \\ M &= g (\varphi m_Q R + m_a x_a) \end{aligned}",
            r"M_x = M \cos \alpha + g (\varphi m_Q + m_a) e + g m_f e_f",
            r"H = \frac{M_x}{h}, \quad P_H = \frac{H}{2}",
            r"V_1 = \frac{G}{2} + \frac{M \sin \alpha}{b}, \quad V_2 = \frac{G}{2} - \frac{M \sin \alpha}{b}",
            r"V_{max} = \frac{G}{2} + \frac{M}{b}, \quad V_{min} = \frac{G}{2} - \frac{M}{b}, \quad P_{max}: \alpha = 0",
        ],
    },
    "mechanical/K-5001": {
        "group": "crane-towers",
        "slug": "k-5001-tower-crane-foot-loads",
        "featured_case": "K-5001-V1",
        "guidance": (
            "Use this to give the foundation engineer the loads of a crane, or to check the values in its "
            "manual. Run it three times: at work with load, at work with the empty hook, and in a storm "
            "without load. The storm often gives the largest moment, and the smallest weight then gives the "
            "largest pull in the anchors."
        ),
        "formulas_latex": [
            r"V = \left( \sum m_i + \varphi m_Q \right) g, \quad H = \sum W_i",
            r"\begin{aligned} M_G &= g \sum m_i x_i, \quad M_V = M_G + \varphi m_Q R g \\ M_W &= \sum W_i h_i \end{aligned}",
            r"M = |M_V| + M_W, \quad e = \frac{M}{V}",
            r"N_{max} = \frac{V}{4} + \frac{M}{\sqrt{2} \, a}, \quad N_t = \frac{M}{\sqrt{2} \, a} - \frac{V}{4}",
            r"N_s = \frac{V}{4} + \frac{M}{2 a}",
            r"H_l = \frac{H}{4} + \frac{T}{2 \sqrt{2} \, a}",
        ],
    },
    "mechanical/K-5003": {
        "group": "crane-towers",
        "slug": "k-5003-mast-bar-forces",
        "featured_case": "K-5003-V1",
        "guidance": (
            "Use this for a section of a tower crane mast. The chords carry the moment, and the jib over a "
            "corner is the worst case for them. The diagonals carry shear and torsion. The jib over a face is "
            "worst for these. Check the tension too, because the bolts between the mast sections must hold "
            "it."
        ),
        "formulas_latex": [
            r"C = \frac{N}{4} + \frac{M}{\sqrt{2} \, a}, \quad Z = \frac{M}{\sqrt{2} \, a} - \frac{N}{4}",
            r"C_s = \frac{N}{4} + \frac{M}{2 a}",
            r"Q_T = \frac{T}{2 a}, \quad Q = \frac{V}{2} + Q_T, \quad Q_d = \frac{V}{2 \sqrt{2}} + Q_T",
            r"d = \sqrt{a^2 + p^2}, \quad \alpha = \arctan \frac{p}{a}, \quad D = \frac{Q d}{n a}",
            r"\sigma_c = \frac{C}{A_c}, \quad \sigma_d = \frac{D}{A_d}",
        ],
    },
    "mechanical/K-5004": {
        "group": "crane-towers",
        "slug": "k-5004-mast-chord-buckling",
        "featured_case": "K-5004-V1",
        "guidance": (
            "Use this after the check of the whole mast or jib, to see if one chord holds between two nodes. "
            "Take the largest chord force from the other pages. A chord below a trolley also bends between "
            "the nodes, so enter that moment too. Two angles welded to a box are far stiffer than one angle "
            "of the same weight. If the chord is too slender, shorter panels often cost less than a heavier "
            "chord."
        ),
        "formulas_latex": [
            r"\text{tube: } A = b^2 - (b - 2t)^2, \quad I = \frac{b^4 - (b - 2t)^4}{12}, \quad W = \frac{2 I}{b}",
            r"\begin{aligned} \text{two angles: } A &= 2t (2b - t), \quad I_s = \frac{(b + t)^4 - (b - t)^4}{12} - \frac{t^4}{6} - \frac{t^2 b^2}{2} \\ I &= I_s - \frac{t^2 b^2}{2}, \quad W = \frac{2 I_s}{b + t} \end{aligned}",
            r"\text{round: } A = \frac{\pi [b^2 - (b - 2t)^2]}{4}, \quad I = \frac{\pi [b^4 - (b - 2t)^4]}{64}",
            r"\text{angle: } A = t (2b - t), \quad I = I_{min}",
            r"i_1 = \sqrt{\frac{I}{A}}, \quad \lambda_1 = \frac{\mu l_1}{i_1}, \quad N_E = \frac{\pi^2 E I}{(\mu l_1)^2}",
            r"e_0 = \frac{\mu l_1}{k_e}, \quad \varphi = \frac{1}{1 - N / N_E}",
            r"\sigma = \frac{N}{A} + \varphi \frac{N e_0 + M_1}{W}, \quad \eta = \frac{\sigma}{\sigma_a}, \quad \sigma(N_a) = \sigma_a",
        ],
    },
    "mechanical/K-5005": {
        "group": "crane-booms",
        "slug": "k-5005-lattice-mast-buckling",
        "featured_case": "K-5005-V1",
        "guidance": (
            "Use this for tower crane masts, lattice jibs and derrick poles. A lattice member is softer than "
            "a solid one, because its diagonals stretch, and the deflection makes the moment larger. The page "
            "includes both effects and gives the force in the worst chord. A wider mast helps most. If one "
            "chord between two nodes is more slender than the whole member, use shorter panels before you add "
            "steel."
        ),
        "formulas_latex": [
            r"I = A_c b^2, \quad N_E = \frac{\pi^2 E I}{(\mu L)^2}",
            r"S_V = \frac{2 E A_d b^2 p}{(b^2 + p^2)^{3/2}}, \quad N_{cr} = \frac{1}{1 / N_E + 1 / S_V}",
            r"N_k = N + k_G G, \quad \nu = \frac{N_{cr}}{N_k}, \quad \varphi = \frac{1}{1 - N_k / N_{cr}}",
            r"M = \varphi (M_1 + N_k e_0)",
            r"\begin{aligned} F_c, F_t &= \frac{N + G}{4} \pm \frac{M}{\sqrt{2} b} \ \text{(diagonal)} \\ F_c, F_t &= \frac{N + G}{4} \pm \frac{M}{2 b} \ \text{(side)} \end{aligned}",
            r"\sigma_c = \frac{F_c}{A_c}, \quad \eta = \frac{F_c}{F_a}",
            r"\lambda = \frac{2 \mu L}{b}, \quad \lambda_e = \pi \sqrt{\frac{4 E A_c}{N_{cr}}}, \quad \lambda_1 = \frac{p}{i_1}",
            r"V = \varphi V_1, \quad V = \frac{\pi M}{\mu L} \ \text{(without} \ V_1 \text{)}",
        ],
    },
    "mechanical/K-5009": {
        "group": "crane-towers",
        "slug": "k-5009-mast-sway",
        "featured_case": "K-5009-V1",
        "guidance": (
            "Use this for a free standing mast below its first tie. The moment from the load bends the mast "
            "most, and the sway grows with the square or the cube of the height. The weight above then stands "
            "off the axis and adds more. If the factor for the weight goes above about 1.25, the mast is too "
            "soft for this simple method."
        ),
        "formulas_latex": [
            r"I = A_c a^2",
            r"S_V = \frac{2 E A_d a^2 p}{(a^2 + p^2)^{3/2}}, \quad \Delta_V = \frac{F H + q H^2 / 2}{S_V}",
            r"\Delta_0 = \frac{1}{E I} \left( \frac{F H^3}{3} + \frac{M H^2}{2} + \frac{q H^4}{8} \right) + \Delta_V",
            r"\frac{1}{N_{cr}} = \frac{4 H^2}{\pi^2 E I} + \frac{1}{S_V}",
            r"\kappa = \frac{1}{1 - (N + 0.315 \, g_m H) / N_{cr}}, \quad \Delta = \kappa \Delta_0, \quad s = \frac{\Delta}{H}, \quad U = \frac{s}{s_{lim}}",
            r"M_0 = F H + M + \frac{q H^2}{2}, \quad M_{II} = M_0 + \left( N + \frac{g_m H}{2} \right) \Delta",
        ],
    },
    "mechanical/K-5011": {
        "group": "crane-towers",
        "slug": "k-5011-tower-crane-cross-base",
        "featured_case": "K-5011-V1",
        "guidance": (
            "Use this for a tower crane that stands on a cross base with ballast instead of anchors in the "
            "concrete. Run it once for work and once for the storm, with the moment turned the other way. The "
            "largest corner load comes with the jib over a corner, but tipping is most likely over an edge. "
            "Use the corner loads for the ground below."
        ),
        "formulas_latex": [
            r"G = V + (m_B + m_0) g, \quad M_0 = M + H h, \quad \nu_K = \frac{G s}{2 M_0}",
            r"R_1 = \frac{G}{4} + \frac{M_0}{\sqrt{2} s}, \quad R_3 = \frac{G}{4} - \frac{M_0}{\sqrt{2} s}, \quad R_2 = \frac{G}{4}",
            r"R_3 < 0: \quad R_1 = \frac{\sqrt{2} M_0}{s}, \quad R_2 = \frac{G - R_1}{2}, \quad R_3 = 0",
            r"R_e = \frac{G}{4} + \frac{M_0}{2 s}",
            r"m_{min} = \frac{1}{g} \left( \frac{2 \nu M_0}{s} - V \right) - m_0",
            r"M_b = \frac{R_1 (s - b)}{\sqrt{2}} - \frac{m_B g e}{4}, \quad \sigma = \frac{M_b}{W}",
        ],
    },
    "mechanical/K-5012": {
        "group": "crane-towers",
        "slug": "k-5012-travelling-tower-base",
        "featured_case": "K-5012-V1",
        "guidance": (
            "Use this for tower cranes on rails. Turn the jib to the worst direction that the page gives, "
            "which points to a corner when the base is square. Add ballast until every corner stays on its "
            "rail at work. Use the moment out of service as well, because then the wind can pull the other "
            "way. The wheel load goes on to the rail and to its foundation."
        ),
        "formulas_latex": [
            r"Q = V + m_b g",
            r"R_1 = \frac{Q}{4} + \frac{M \cos \theta}{2 a} + \frac{M \sin \theta}{2 b}",
            r"\begin{aligned} R_2 &= \frac{Q}{4} + \frac{M \cos \theta}{2 a} - \frac{M \sin \theta}{2 b} \\ R_3 &= \frac{Q}{4} - \frac{M \cos \theta}{2 a} + \frac{M \sin \theta}{2 b} \end{aligned}",
            r"R_4 = \frac{Q}{4} - \frac{M \cos \theta}{2 a} - \frac{M \sin \theta}{2 b}",
            r"\begin{aligned} R_4 < 0: \quad R_4 &= 0, \quad R_2 = \frac{Q}{2} - \frac{M \sin \theta}{b} \\ R_3 &= \frac{Q}{2} - \frac{M \cos \theta}{a}, \quad R_1 = Q - R_2 - R_3 \end{aligned}",
            r"R_{max} = \max\left( \frac{Q}{4} + \frac{r}{2},\, r \right), \quad r = M \sqrt{\frac{1}{a^2} + \frac{1}{b^2}}, \quad \tan \theta_w = \frac{a}{b}",
            r"F = \frac{\max R_i}{n}, \quad \nu = \frac{Q \min(a, b)}{2 M}",
            r"M_c = c \max R_i, \quad \sigma = \frac{M_c}{W}",
        ],
    },
    "mechanical/K-5101": {
        "group": "crane-towers",
        "slug": "k-5101-jib-single-tie",
        "featured_case": "K-5101-V2",
        "guidance": (
            "Use this for the layout of a horizontal jib. A tie far out makes the moment beyond it small but "
            "the span long. A good place makes the span moment and the moment at the tie about equal. A low "
            "upper end of the tie gives a flat tie with a large pull and a large compression in the jib."
        ),
        "formulas_latex": [
            r"\alpha = \arctan \frac{h}{l_t + e}",
            r"T = \frac{q L^2 / 2 + P x_{max}}{l_t \sin \alpha}, \quad T_0 = \frac{q L^2}{2 l_t \sin \alpha}, \quad N = T \cos \alpha",
            r"\begin{aligned} M(x) &= x \left( q L - \frac{q L^2}{2 l_t} + P \right) - x^2 \left( \frac{P}{l_t} + \frac{q}{2} \right) \\ M_f &= \max_{x \le l_t} M(x) = M(x_f) \end{aligned}",
            r"M_t = \frac{q (L - l_t)^2}{2} + P (x_{max} - l_t)",
            r"V_1 = q L + P - \frac{q L^2}{2 l_t}, \quad V_2 = V_1 - \frac{P x_{max}}{l_t}",
        ],
    },
    "mechanical/K-5102": {
        "group": "crane-towers",
        "slug": "k-5102-jib-two-ties",
        "featured_case": "K-5102-V1",
        "guidance": (
            "Use this for a long jib that hangs on two ties. Statics alone cannot share the load, because the "
            "stretch of the ties and the bending of the jib decide. A thicker tie draws more force to itself. "
            "Shift the two ties until the moments between them and at them are about equal. For a short jib, "
            "one tie is enough."
        ),
        "formulas_latex": [
            r"\begin{aligned} l_{ti} &= \sqrt{(l_i + e)^2 + h^2}, \quad \sin \alpha_i = \frac{h}{l_{ti}} \\ f_i &= \frac{l_{ti}}{E A_i \sin^2 \alpha_i} \end{aligned}",
            r"\delta_{11} = \frac{l_1^2 (l_2 - l_1)^2}{3 E I \, l_2} + f_1 + f_2 \left( \frac{l_1}{l_2} \right)^2",
            r"\delta_P(x) = P \, w(x) + f_2 \frac{l_1}{l_2} \cdot \frac{P x}{l_2}",
            r"\begin{aligned} V_1 &= \frac{\delta_P + \delta_q}{\delta_{11}}, \quad V_2 = \frac{P x + q L^2 / 2 - V_1 l_1}{l_2} \\ T_i &= \frac{V_i}{\sin \alpha_i} \end{aligned}",
            r"\begin{aligned} M(s) &= V_1 \langle l_1 - s \rangle + V_2 \langle l_2 - s \rangle \\ &- \frac{q (L - s)^2}{2} - P \langle x - s \rangle \end{aligned}",
            r"N = \sum T_i \cos \alpha_i",
        ],
    },
    "mechanical/K-5103": {
        "group": "crane-towers",
        "slug": "k-5103-jib-chord-forces",
        "featured_case": "K-5103-V4",
        "guidance": (
            "Use this after the page for the jib as a whole. It turns the forces of one section into bar "
            "forces. Vertical bending goes to all three chords, but side bending goes only to the two at the "
            "bottom. Torsion comes from a load that swings sideways or from wind, and it loads the diagonals "
            "of all three faces."
        ),
        "formulas_latex": [
            r"F_t = \frac{M_v}{h} - \frac{N A_t}{A_t + 2 A_b}",
            r"F_b = -\frac{M_v}{2 h} - \frac{N A_b}{A_t + 2 A_b} \mp \frac{M_h}{b}",
            r"\sigma_t = \frac{F_t}{A_t}, \quad \sigma_b = \frac{\max |F_b|}{A_b}",
            r"l_s = \sqrt{h^2 + \frac{b^2}{4}}, \quad Q_s = \frac{V l_s}{2 h} + \frac{T l_s}{b h}, \quad Q_b = S_h + \frac{T}{h}",
            r"D_s = \frac{Q_s \sqrt{l_s^2 + p_s^2}}{l_s}, \quad D_b = \frac{Q_b \sqrt{b^2 + p_b^2}}{b}",
        ],
    },
    "mechanical/K-5104": {
        "group": "crane-towers",
        "slug": "k-5104-jib-chord-bending",
        "featured_case": "K-5104-V2",
        "guidance": (
            "Use this after the page for the chords of the jib. The trolley runs on the lower chords, so its "
            "wheels bend them between the joints on top of the chord force. Shorter panels help directly, "
            "since the moment grows with the panel length. Two wheels close together act almost like one "
            "wheel with twice the load."
        ),
        "formulas_latex": [
            r"\beta = \sqrt{3} - 2, \quad r = 4 + \beta",
            r"\begin{aligned} m_l &= -\frac{r \xi (1 - \xi)(2 - \xi) - \xi (1 - \xi^2)}{r^2 - 1} \\ m_r &= -\frac{r \xi (1 - \xi^2) - \xi (1 - \xi)(2 - \xi)}{r^2 - 1} \end{aligned}",
            r"M(s) = P p \left( m_0(s) + m_l (1 - s) + m_r s \right)",
            r"M_f = \max M = k_f P p, \quad M_s = \min M_{joint}",
            r"\sigma_b = \frac{\max(M_f, |M_s|)}{W}, \quad \sigma_N = \frac{N}{A}, \quad \sigma = \sigma_b + \sigma_N",
        ],
    },
    "mechanical/K-5106": {
        "group": "crane-towers",
        "slug": "k-5106-flat-top-jib",
        "featured_case": "K-5106-V1",
        "guidance": (
            "Use this for tower cranes without a tower head, whose jib sticks out from the mast like a beam. "
            "Run the largest load at its reach and the end load at the jib end. The section with the largest "
            "stress is often not the first one, because the chords become thinner toward the end. The jib is "
            "usually built with an upward slope that makes up for its own sag."
        ),
        "formulas_latex": [
            r"M(x) = M_w(x) + \varphi m_Q g (x_Q - x), \quad M_w(x) = g \int_x^L w (s - x) \, ds",
            r"N_i = \frac{M(x_i)}{h_i}, \quad \sigma_o = \frac{N_i}{A_o}, \quad \sigma_u = \frac{N_i}{A_u}",
            r"I_i = \frac{A_o A_u}{A_o + A_u} h_i^2",
            r"f(z) = \int_0^z \frac{M(x) (z - x)}{E I} \, dx",
            r"V_0 = g \left( \sum w_i l_i + \varphi m_Q \right)",
        ],
    },
    "mechanical/K-5107": {
        "group": "crane-towers",
        "slug": "k-5107-luffing-tower-jib",
        "featured_case": "K-5107-V2",
        "guidance": (
            "Use this for tower cranes whose jib goes up and down. The rope pull is largest with the jib low, "
            "because the ropes then have a short lever. Run the lowest, a middle and the steepest angle with "
            "the load that belongs to each. Choose the counterweight so that the moments with and without "
            "load are about equal in size."
        ),
        "formulas_latex": [
            r"F = \varphi m_Q g, \quad G = m_b g",
            r"S = \frac{(F L + G L / 2) \cos \theta}{a \sin \beta}, \quad Q = (F + G) \cos \theta - S \sin \beta",
            r"N = (F + G) \sin \theta + S_h + S \cos \beta",
            r"\begin{aligned} M_1 &= \frac{Q^2 L}{2 G \cos \theta} \quad (Q > 0) \\ M_2 &= \left[ F c + \frac{G c^2}{2 L} \right] \cos \theta, \quad c = L - a \end{aligned}",
            r"\begin{aligned} R &= L \cos \theta + e, \quad M_L = F R + M_0 \\ M_0 &= G \left( \frac{L \cos \theta}{2} + e \right) - m_c g x_c \end{aligned}",
            r"\sigma = \frac{\max(M_1, M_2)}{W} + \frac{N}{A}",
        ],
    },
    "mechanical/K-5108": {
        "group": "crane-towers",
        "slug": "k-5108-tower-crane-counterweight",
        "featured_case": "K-5108-V1",
        "guidance": (
            "Use this to see why a tower crane leans back when it is empty. The best counterweight carries "
            "the weights of the jib and half of the load moment. Then the mast sees the same moment with and "
            "without load. Check the wind out of service too, because it can add to the backward moment."
        ),
        "formulas_latex": [
            r"S_0 = m_j x_j + m_t x_t, \quad S_1 = m_j x_j + (m_t + m_Q) R, \quad S_g = m_g x_g",
            r"m_{opt} = \frac{(S_0 + S_1)/2 - S_g}{x_c}, \quad M_{opt} = \frac{g (S_1 - S_0)}{2}",
            r"M_1 = g (S_1 - S_g - m_u x_c), \quad M_2 = g (S_g + m_u x_c - S_0)",
            r"M_{max} = \max(|M_1|, |M_2|), \quad M_Q = g m_Q R",
        ],
    },
    "mechanical/K-5109": {
        "group": "crane-towers",
        "slug": "k-5109-tower-head-legs",
        "featured_case": "K-5109-V1",
        "guidance": (
            "Use this for the pointed head that holds the ties of a hammerhead crane. Get the pull of the jib "
            "ties from the page for a jib on ties. Run the crane with its largest load, without load, and "
            "with only the counter-jib in place, because the pull then comes from the other side and the leg "
            "forces change sign."
        ),
        "formulas_latex": [
            r"\begin{aligned} H &= T_1 \cos \alpha_1 - T_2 \cos \alpha_2, \quad M = H h \\ V &= T_1 \sin \alpha_1 + T_2 \sin \alpha_2 + m_h g \end{aligned}",
            r"P_1 = \frac{H h + V x_2}{2 (x_1 + x_2)}, \quad P_2 = \frac{V x_1 - H h}{2 (x_1 + x_2)}",
            r"l_1 = \sqrt{h^2 + x_1^2 + \frac{b^2}{4}}, \quad l_2 = \sqrt{h^2 + x_2^2 + \frac{b^2}{4}}",
            r"N_1 = \frac{P_1 l_1}{h}, \quad N_2 = \frac{P_2 l_2}{h}, \quad T_0 = \frac{T_1 \cos \alpha_1}{\cos \alpha_2}",
            r"\sigma_1 = \frac{N_1}{A}, \quad \sigma_2 = \frac{N_2}{A}, \quad \lambda_1 = \frac{l_1}{i}, \quad \lambda_2 = \frac{l_2}{i}",
        ],
    },
    "mechanical/K-5111": {
        "group": "crane-towers",
        "slug": "k-5111-tower-crane-load-curve",
        "featured_case": "K-5111-V2",
        "guidance": (
            "Use this to read a load chart between its points, or to see how far out a certain load can go. "
            "Take a point from the falling part of the curve, not from the flat part near the mast. Then try "
            "a second point. If it does not fit, change the mass of the trolley until it does. On site, only "
            "the chart of the maker counts."
        ),
        "formulas_latex": [
            r"M_0 = (m_0 + m_t) \, g \, (R_0 - c)",
            r"m_R = \frac{(m_0 + m_t)(R_0 - c)}{R - c} - m_t \le m_{max}",
            r"R_1 = c + \frac{(m_0 + m_t)(R_0 - c)}{m_{max} + m_t} \le R_e",
            r"R_p = c + \frac{(m_0 + m_t)(R_0 - c)}{m_p + m_t} \le R_e",
            r"M_R = m_R \, g \, R",
        ],
    },
    "mechanical/K-5201": {
        "group": "crane-towers",
        "slug": "k-5201-mast-tie-reactions",
        "featured_case": "K-5201-V1",
        "guidance": (
            "Use this when a tower crane grows higher than it can stand alone. The highest tie gets by far "
            "the largest force, and the tie below it often pulls the other way. A larger distance between the "
            "two highest ties lowers both forces. Give the forces to the engineer of the building."
        ),
        "formulas_latex": [
            r"c = H - h_n, \quad M_n = M_t + F_t c + \frac{w c^2}{2}, \quad l_i = h_i - h_{i-1}",
            r"l_i M_{i-1} + 2 (l_i + l_{i+1}) M_i + l_{i+1} M_{i+1} = \frac{w (l_i^3 + l_{i+1}^3)}{4}",
            r"\text{fixed foot: } 2 M_0 + M_1 = \frac{w l_1^2}{4}, \quad \text{hinged foot: } M_0 = 0",
            r"R_i = \frac{w (l_i + l_{i+1})}{2} + \frac{M_i - M_{i-1}}{l_i} - \frac{M_{i+1} - M_i}{l_{i+1}}",
            r"R_n = \frac{w l_n}{2} + \frac{M_n - M_{n-1}}{l_n} + F_t + w c",
            r"V_0 = \frac{w l_1}{2} - \frac{M_1 - M_0}{l_1}",
        ],
    },
    "mechanical/K-5203": {
        "group": "crane-towers",
        "slug": "k-5203-tie-rods",
        "featured_case": "K-5203-V4",
        "guidance": (
            "Use this after the page on the mast ties. The wind and the jib can point anywhere, so leave the "
            "direction empty to get the worst case for each rod. Rods that spread wide along the wall hold "
            "the mast best. If the three lines nearly meet in one point, the forces grow without limit."
        ),
        "formulas_latex": [
            r"\begin{aligned} l_i &= \sqrt{(x_w - x_m)^2 + (y_w - y_m)^2} \\ a_i &= \frac{x_w - x_m}{l_i}, \quad b_i = \frac{y_w - y_m}{l_i} \\ c_i &= x_m b_i - y_m a_i \end{aligned}",
            r"\sum N_i a_i = -F \cos \varphi, \quad \sum N_i b_i = -F \sin \varphi, \quad \sum N_i c_i = -T",
            r"N_i = F (u_i \cos \varphi + v_i \sin \varphi) + T t_i",
            r"N_{i,max} = F \sqrt{u_i^2 + v_i^2} + T |t_i|, \quad \varphi_w = \arctan \frac{v_i}{u_i}",
        ],
    },
    "mechanical/K-5204": {
        "group": "crane-towers",
        "slug": "k-5204-four-tie-rods",
        "featured_case": "K-5204-V3",
        "guidance": (
            "Use this when a tie has four rods. Statics alone cannot share the force, so stiff and short rods "
            "get more. A thicker rod also draws more force to itself. Measure the real rods and set them "
            "without play, or the shares on this page are not reached. Leave the direction empty for the "
            "worst case."
        ),
        "formulas_latex": [
            r"\begin{aligned} l_i &= \sqrt{(x_w - x_m)^2 + (y_w - y_m)^2} \\ a_i &= \frac{x_w - x_m}{l_i}, \quad b_i = \frac{y_w - y_m}{l_i} \\ c_i &= x_m b_i - y_m a_i \end{aligned}",
            r"g_i = (a_i, b_i, c_i), \quad k_i = \frac{A_i}{l_i}, \quad K = \sum k_i \, g_i g_i^T",
            r"\begin{aligned} N_i &= -k_i \, g_i K^{-1} (F \cos \varphi, \; F \sin \varphi, \; T)^T \\ &= F (u_i \cos \varphi + v_i \sin \varphi) + T t_i \end{aligned}",
            r"N_i = F \sqrt{u_i^2 + v_i^2} + T |t_i|, \quad \varphi_w = \arctan \frac{v_i}{u_i}",
            r"\sigma = \max \frac{|N_i|}{A_i}",
        ],
    },
    "mechanical/K-5205": {
        "group": "crane-towers",
        "slug": "k-5205-tie-rod-strut",
        "featured_case": "K-5205-V1",
        "guidance": (
            "Use this for the rods that tie a tower crane to a building, above all when the crane stands far "
            "away. A long rod sags under its own weight, and compression makes the sag grow. The makers give "
            "rods for a normal distance only, so longer ones need their own check. Keep the pins on the axis "
            "of the rod, because a small offset costs a lot. The pin check works for one plate between two "
            "others."
        ),
        "formulas_latex": [
            r"q = \sqrt{(k_w \rho A g)^2 + q_w^2}, \quad \rho = 7850 \ \text{kg/m}^3, \quad M_0 = \frac{q l^2}{8}",
            r"N_E = \frac{\pi^2 E I}{l^2}, \quad \nu = \frac{N_E}{N}, \quad \lambda = \frac{l}{\sqrt{I / A}}",
            r"M = \frac{M_0 + N (e_0 + e_1)}{1 - N / N_E}",
            r"\sigma_c = \frac{N}{A} + \frac{M}{W}, \quad \sigma_t = \frac{N}{A} + \frac{M_0 + N e_1}{W}, \quad \eta = \frac{\max(\sigma_c, \sigma_t)}{\sigma_a}",
            r"f = \frac{5 k_w \rho A g l^4}{384 E I}, \quad G = k_w \rho A g l",
            r"\tau_p = \frac{2 N}{\pi d^2}, \quad p = \frac{N}{d \min(t_m, 2 t_s)}",
            r"\sigma_p = \frac{32 M_p}{\pi d^3}, \quad M_p = \frac{N (t_m + 2 t_s + 4 c)}{8}",
        ],
    },
    "mechanical/K-5207": {
        "group": "crane-towers",
        "slug": "k-5207-tie-wall-anchor",
        "featured_case": "K-5207-V1",
        "guidance": (
            "Use this for the place where a tie rod meets the building. Take the largest rod force from the "
            "page for the rods, since it can pull and push. A rod at a flat angle to the wall gives a large "
            "shear and bends the bracket, so the pin should sit close to the wall. Give the two forces on the "
            "building to its engineer. The slab edge and the concrete around the bolts often decide."
        ),
        "formulas_latex": [
            r"Z = N \cos \beta, \quad Q = N \sin \beta, \quad M = Q e",
            r"F_t = \frac{Z}{2 n_1} + \frac{M}{n_1 s}, \quad F_{t2} = \max \left( \frac{M}{n_1 s} - \frac{Z}{2 n_1}, 0 \right)",
            r"F_v = \frac{\sqrt{Q^2 + V^2}}{2 n_1}",
            r"p = \frac{Z}{L h} + \frac{6 M}{h L^2}",
            r"\eta = \sqrt{\left( \frac{F_t}{F_{ta}} \right)^2 + \left( \frac{F_v}{F_{va}} \right)^2}",
        ],
    },
    "mechanical/K-5208": {
        "group": "crane-towers",
        "slug": "k-5208-internal-climbing-crane",
        "featured_case": "K-5208-V1",
        "guidance": (
            "Use this for a tower crane that stands in a lift shaft or a core and climbs with the building. "
            "Give the side forces to the engineer of the building, because young walls must hold them in "
            "every direction. A larger distance between the two climbing frames makes the side forces "
            "smaller. The support beams only carry the weight."
        ),
        "formulas_latex": [
            r"F_u = \frac{M}{a}, \quad F_o = \frac{M}{a} + H",
            r"P_o = \frac{F_o}{2} + \frac{T}{2 b}, \quad P_u = \frac{F_u}{2} + \frac{T}{2 b}",
            r"R = \frac{V}{4}, \quad R_b = Q_b = \frac{V}{4}",
            r"M_b = \frac{V}{4} \cdot \frac{l - b}{2}, \quad \sigma = \frac{M_b}{W}",
        ],
    },
    "mechanical/K-5209": {
        "group": "crane-towers",
        "slug": "k-5209-climbing-support-beams",
        "featured_case": "K-5209-V1",
        "guidance": (
            "Use this for the steel beams that carry a climbing crane inside a building. If two frames in "
            "different floors hold the moment, enter only the vertical load. If a single level holds "
            "everything, turn the moment through all directions, because the worst leg changes. The support "
            "force goes on to the wall or the floor slab, so give it to the engineer of the building."
        ),
        "formulas_latex": [
            r"\begin{aligned} P_1 &= \frac{V}{4} + \frac{M \sin \theta}{2 s} - \frac{M \cos \theta}{2 s} \\ P_2 &= \frac{V}{4} + \frac{M \sin \theta}{2 s} + \frac{M \cos \theta}{2 s} \end{aligned}",
            r"P_m = \frac{V}{4} - \frac{M \sin \theta}{2 s} - \frac{M \cos \theta}{2 s}",
            r"B = \frac{P_1 a + P_2 (a + s)}{l} + \frac{q g l}{2}, \quad A = P_1 + P_2 + q g l - B",
            r"\begin{aligned} M(x) &= A x - \frac{q g x^2}{2} - \sum P_i (x - x_i) \\ M_b &= \max |M(x)|, \quad \sigma = \frac{M_b}{W} \end{aligned}",
            r"\begin{aligned} \delta &= \sum \frac{P_i b_i (3 l^2 - 4 b_i^2)}{48 E I} + \frac{5 q g l^4}{384 E I} \\ b_i &= \min(x_i, l - x_i) \end{aligned}",
            r"R = \max(A, B), \quad M_c = R c, \quad Z = \frac{M_c}{z}",
            r"p = \frac{R}{l_b b_b}",
        ],
    },
    "mechanical/K-5210": {
        "group": "crane-towers",
        "slug": "k-5210-climbing-balance",
        "featured_case": "K-5210-V1",
        "guidance": (
            "Use this to understand the climbing plan in the manual of the crane, not to replace it. During "
            "climbing the upper part stands only on the cylinder, and the rollers cannot hold a large moment. "
            "The trolley must stand at the place of balance before the last bolts come out. Do not move or "
            "slew it after that."
        ),
        "formulas_latex": [
            r"S = m_j (x_j - e) - m_g (x_g + e) - m_c (x_c + e) + m_h (x_h - e)",
            r"x_0 = e - \frac{S}{m_t + m_b}",
            r"m_u = m_j + m_g + m_c + m_h + m_t + m_b, \quad F_c = m_u g",
            r"M = g \left( S + (m_t + m_b)(x - e) \right), \quad M_0 = g S",
            r"F_r = \frac{|M|}{h_r}, \quad M_x = (m_t + m_b) g",
        ],
    },
    "mechanical/K-5213": {
        "group": "crane-towers",
        "slug": "k-5213-tower-crane-embedded-leg",
        "featured_case": "K-5213-V1",
        "guidance": (
            "Use this for a first look at the cast-in legs of a tower crane. Take pull and push from the page "
            "for loads at the mast foot, with the jib over a corner. A deeper plate helps against pull-out, "
            "but it leaves less concrete below for the push, so the slab must grow too. Legs without a plate "
            "or cross bars rely on the grip of the concrete alone, which this page does not count."
        ),
        "formulas_latex": [
            r"\sigma = \frac{\max(T, C)}{A}, \quad p_T = \frac{T}{c^2 - b^2}, \quad p_C = \frac{C}{c^2}",
            r"\sigma_b = \frac{3 \max(p_T, p_C)}{t^2} \left( \frac{c - b}{2} \right)^2",
            r"\tau_T = \frac{T}{4 (c + d) d}, \quad \tau_C = \frac{C}{4 (c + d_u) d_u}, \quad d_u = H - d",
            r"p_V = \frac{V}{b d} + \frac{6 V (e + d/2)}{b d^2}",
            r"c_1 = c + 2 d, \quad G_c = \frac{\gamma d (c^2 + c_1^2 + c c_1)}{3}",
            r"\eta_\tau = \frac{\max(\tau_T, \tau_C)}{\tau_a}, \quad d_{min} = \frac{1}{2} \left( \sqrt{c^2 + \frac{T}{\tau_a}} - c \right)",
            r"\eta_p = \frac{\max(p_T, p_C, p_V)}{p_a}",
        ],
    },
    "mechanical/K-6001": {
        "group": "crane-stability",
        "slug": "k-6001-outrigger-loads",
        "featured_case": "K-6001-V1",
        "guidance": (
            "Use this to plan a lift with a truck crane or all-terrain crane and to size the pads under its "
            "feet. The foot below the boom carries the most, often more than half of the total weight. Leave "
            "the slew angle empty to get the worst direction of the whole turn. The numbers of the maker "
            "always go first."
        ),
        "formulas_latex": [
            r"W = (m_c + m_u + m_Q) g, \quad M = (m_Q r - m_u r_u) g",
            r"M_x = \left[ m_c x_c + (m_u + m_Q) x_s \right] g + M \cos \varphi, \quad M_y = M \sin \varphi",
            r"R = \frac{W}{4} \pm \frac{M_x}{2 L} \pm \frac{M_y}{2 B}",
            r"R_i < 0: \quad R_i \to 0, \quad R_{\text{beside}} \to R_{\text{beside}} - |R_i|, \quad R_{\text{opposite}} \to R_{\text{opposite}} + |R_i|",
            r"\kappa = \frac{R_{max}}{W}",
        ],
    },
    "mechanical/K-6003": {
        "group": "crane-stability",
        "slug": "k-6003-outrigger-beam",
        "featured_case": "K-6003-V1",
        "guidance": (
            "Use this for the sliding beams of a truck crane or a loader crane. Take the largest foot load "
            "from the page for outrigger loads. A short overlap makes both pad loads grow fast, so check the "
            "last few holes or marks of the beam. The play in the box can move the foot more than bending "
            "does, and the crane leans by that much."
        ),
        "formulas_latex": [
            r"R_2 = \frac{R c}{e}, \quad R_1 = R + R_2, \quad Q = \max(R, R_2)",
            r"M_1 = R c, \quad \sigma_1 = \frac{M_1}{W_1}, \quad \tau = \frac{Q}{A_w}, \quad \sigma_v = \sqrt{\sigma_1^2 + 3 \tau^2}",
            r"M_2 = R (c + b), \quad \sigma_2 = \frac{M_2}{W_2}, \quad p = \frac{R_1}{A_p}",
            r"f_1 = \frac{R c^2 (c + e)}{3 E I_1}, \quad f_2 = \frac{s c}{e}, \quad f = f_1 + f_2",
        ],
    },
    "mechanical/K-6004": {
        "group": "crane-stability",
        "slug": "k-6004-outrigger-pad",
        "featured_case": "K-6004-V1",
        "guidance": (
            "Use this to choose the plate or timber mat under an outrigger. The pad has to be large enough "
            "for the ground and thick enough not to bend. Take the foot load from the page on outrigger "
            "loads. If you do not know the ground, ask: a cellar or a filled trench near the foot has tipped "
            "many cranes."
        ),
        "formulas_latex": [
            r"A_{req} = \frac{R}{q_{all} - \rho g t}, \quad B_{req} = \sqrt{A_{req}}",
            r"q = \frac{R}{B_u^2} + \rho g t, \quad \eta_q = \frac{q}{q_{all}}",
            r"e = \frac{B_u - a}{2}, \quad M = \frac{R}{B_u} \cdot \frac{e^2}{2}",
            r"\sigma = \frac{6 M}{B_u t^2}, \quad t_{min} = \sqrt{\frac{6 M}{B_u \sigma_{all}}}",
            r"\eta_{\sigma} = \frac{\sigma}{\sigma_{all}}, \quad m_p = \rho B_u^2 t",
        ],
    },
    "mechanical/K-6007": {
        "group": "crane-stability",
        "slug": "k-6007-crawler-ground-pressure",
        "featured_case": "K-6007-V1",
        "guidance": (
            "Use this before a crawler crane drives onto soft ground, a slab or a dock. The mean pressure in "
            "the brochure says little. With the load over the front or the side, the pressure at one end can "
            "be twice as high or more. Steel or timber mats spread it. Compare the result with the value from "
            "your soil expert."
        ),
        "formulas_latex": [
            r"W = m g, \quad e = x_0 + r \cos \varphi, \quad s = r \sin \varphi",
            r"N_1 = W \left( \frac{1}{2} + \frac{|s|}{B} \right), \quad N_2 = W - N_1",
            r"|e| \le \frac{L}{6}: \quad p_{max}, \; p_{min} = \frac{N_1}{L b} \left( 1 \pm \frac{6 |e|}{L} \right), \quad L_c = L",
            r"|e| > \frac{L}{6}: \quad L_c = 3 \left( \frac{L}{2} - |e| \right), \quad p_{max} = \frac{2 N_1}{L_c b}, \quad p_{min} = 0",
            r"p_m = \frac{W}{2 L b}, \quad \kappa = \frac{p_{max}}{p_m}, \quad \eta = \frac{p_{max}}{p_a}",
        ],
    },
    "mechanical/K-6008": {
        "group": "crane-stability",
        "slug": "k-6008-crawler-crane-mats",
        "featured_case": "K-6008-V2",
        "guidance": (
            "Use this when the ground is too soft for the tracks of a crane. A longer mat helps only as far "
            "as its own strength lets it spread the load. Beyond that length the ends just lie there. If the "
            "useful length is too short, take a thicker mat or a second layer across the first. Take the "
            "pressure from the page for crawler cranes."
        ),
        "formulas_latex": [
            r"q = p b",
            r"c_b = \frac{2 m_b + \sqrt{4 m_b^2 + 2 q m_b b}}{q}, \quad m_b = \frac{f_b t^2}{6}",
            r"c_v = \frac{v b}{q - 2 v}, \quad v = \frac{f_v t}{1.5}",
            r"\begin{aligned} L_e &= \min(L_m, \ b + 2 c_b, \ b + 2 c_v) \\ c &= \tfrac{1}{2} (L_e - b) \end{aligned}",
            r"p_g = \frac{q}{L_e} + \rho g t",
            r"M = \frac{q c^2}{2 L_e}, \quad \sigma = \frac{6 M}{t^2}, \quad \tau = \frac{1.5 \, q c}{L_e t}",
            r"L_{req} = \frac{q}{p_s - \rho g t}",
        ],
    },
    "mechanical/K-6009": {
        "group": "crane-stability",
        "slug": "k-6009-crawler-track-frame",
        "featured_case": "K-6009-V1",
        "guidance": (
            "Use this for a first size of the lower works of a crawler crane. Take load and moments at the "
            "slewing ring from the page for the ring, and split the moment into a part along and a part "
            "across the tracks. With the boom to the front, the front cross beam gets most of the load, and "
            "the frame bends most right below it. With the boom to the side, one track carries nearly "
            "everything."
        ),
        "formulas_latex": [
            r"V_1 = \frac{V}{2} + \frac{M_q}{b}, \quad V_2 = \frac{V}{2} - \frac{M_q}{b}",
            r"e = \frac{M_l}{2 V_1}",
            r"e \le \frac{l}{6}: \quad p = \frac{V_1}{l} \left( 1 + \frac{6 e}{l} \right), \quad l_c = l",
            r"e > \frac{l}{6}: \quad l_c = 3 \left( \frac{l}{2} - e \right), \quad p = \frac{2 V_1}{l_c}",
            r"R_1 = \frac{V_1}{2} + \frac{M_l}{2 a}, \quad R_2 = \frac{V_1}{2} - \frac{M_l}{2 a}",
            r"M(x) = \int p(\xi) (x - \xi) \, d\xi - \sum R_i (x - x_i)",
            r"M_f = \max |M(x)|, \quad M_b = \max(R_1, R_2) \frac{b - D}{2}",
            r"p_s = \frac{p}{s}, \quad \sigma_f = \frac{M_f}{W_f}, \quad \sigma_b = \frac{M_b}{W_b}",
        ],
    },
    "mechanical/K-6010": {
        "group": "crane-stability",
        "slug": "k-6010-pick-and-carry",
        "featured_case": "K-6010-V2",
        "guidance": (
            "Use this before a crane drives with a load on its hook. The front tires get almost all of the "
            "weight, so tire rating often decides before tipping does. Keep the boom low and the load close "
            "to the crane and to the ground. Even a small slope or a hard stop counts, because the load pulls "
            "at the high boom head."
        ),
        "formulas_latex": [
            r"g_n = g \cos \gamma, \quad g_t = g \sin \gamma + a, \quad m = \varphi m_Q",
            r"M_t = g_t (m_c h_c + m h_Q)",
            r"\begin{aligned} R_v &= \frac{m_c g_n x_c + m g_n (L + a_Q) + M_t}{L} \\ R_h &= (m_c + m) g_n - R_v \end{aligned}",
            r"P_{1,2} = \frac{R_v}{2} \pm \frac{m g_n y_Q}{B}, \quad P = \frac{P_1}{n}, \quad U = \frac{P}{P_a}",
            r"\nu = \frac{m_c g_n (L - x_c)}{m g_n a_Q + M_t}",
            r"R_{v0} = \frac{m_c g x_c}{L}, \quad R_{h0} = m_c g - R_{v0}",
        ],
    },
    "mechanical/K-6012": {
        "group": "crane-stability",
        "slug": "k-6012-tandem-lift",
        "featured_case": "K-6012-V1",
        "guidance": (
            "Use this for a first check of a lift with two cranes. The crane closer to the centre of the load "
            "carries more. If one hook runs ahead, the load tilts and the shares change, most of all for tall "
            "loads. Keep a good reserve on both cranes, because the shares are never exact on site."
        ),
        "formulas_latex": [
            r"W = m g, \quad s_1 = \frac{b}{a + b}, \quad s_2 = \frac{a}{a + b}",
            r"F_{10} = W s_1 + m_1 g, \quad F_{20} = W s_2 + m_2 g",
            r"\Delta = |e| \tan \delta, \quad h_s = (a + b) \sin \delta",
            r"F_1 = \frac{W (b + \Delta)}{a + b} + m_1 g, \quad F_2 = \frac{W (a + \Delta)}{a + b} + m_2 g",
            r"\eta_1 = \frac{F_1}{C_1 g}, \quad \eta_2 = \frac{F_2}{C_2 g}, \quad \eta = \max(\eta_1, \eta_2)",
        ],
    },
    "mechanical/K-6102": {
        "group": "crane-stability",
        "slug": "k-6102-portal-crane-corner-loads",
        "featured_case": "K-6102-V2",
        "guidance": (
            "Use this for quays and rails below a slewing crane. Each corner sees its largest and its "
            "smallest load once in every turn, when the boom points over it or away from it. Run it with full "
            "load at the largest radius, and with the empty hook at the smallest one, when the counterweight "
            "pulls back. Add the storm case without load."
        ),
        "formulas_latex": [
            r"V = (m_p + m_u + m_Q) \, g, \quad M_s = (m_u x_u + m_Q R) \, g",
            r"M = |M_s| + W h_W, \quad R_0 = \frac{V}{4}",
            r"R_{max}, R_{min} = R_0 \pm \left( \frac{M}{2} \sqrt{\frac{1}{S^2} + \frac{1}{B^2}} + \frac{F h_F}{2 B} \right)",
            r"\varphi_w = \arctan \frac{B}{S}",
            r"R = R_0 \pm \frac{M \cos \varphi}{2 B} \pm \frac{M \sin \varphi}{2 S} \pm \frac{F h_F}{2 B}",
            r"P_{max} = \frac{R_{max}}{n}, \quad P_{min} = \frac{R_{min}}{n}",
        ],
    },
    "mechanical/K-6103": {
        "group": "crane-booms",
        "slug": "k-6103-slewing-column",
        "featured_case": "K-6103-V2",
        "guidance": (
            "Use this for harbor cranes and jib cranes with a tall column that turns in a portal. The weight "
            "of the slewing part usually hangs behind the axis and balances about half of the load, so check "
            "the crane without load as well. A wide roller angle takes side forces better, and a narrow one "
            "gives smaller loads from the jib plane."
        ),
        "formulas_latex": [
            r"M = g (\varphi m_Q R + m_u x_u), \quad V = g (\varphi m_Q + m_u)",
            r"\begin{aligned} H_x &= \frac{M + W h_W}{h}, \quad H_y = \frac{F_s h_s}{h} \\ H_o &= \sqrt{H_x^2 + H_y^2}, \quad \tan \psi = \frac{H_y}{|H_x|} \end{aligned}",
            r"P_{1,2} = H_o \frac{\sin(\alpha \pm \psi)}{\sin 2 \alpha}, \quad P = \frac{P_1}{n}",
            r"H_u = \sqrt{(H_x - W)^2 + (H_y - F_s)^2}, \quad M_c = H_u h",
            r"\sigma = \frac{M_c}{W_c} + \frac{V}{A_c}",
        ],
    },
    "mechanical/K-6104": {
        "group": "crane-booms",
        "slug": "k-6104-portal-crane-jib",
        "featured_case": "K-6104-V1",
        "guidance": (
            "Use this for a first look at the straight jib of a harbour crane that is held by a luffing rope "
            "at its head. The middle of the jib gets bending from its own weight, and the foot gets bending "
            "from slewing and wind. Run it at the largest and at the smallest radius. If the foot governs, a "
            "wider foot helps more than thicker chords. Buckling of the jib needs its own check."
        ),
        "formulas_latex": [
            r"T = \frac{(m_Q + m_J / 2) g \cos \theta}{\sin(\theta - \delta)}",
            r"\begin{aligned} N_0 &= m_Q g \sin \theta + T \cos(\theta - \delta) + \frac{m_Q g}{n} \\ N_m &= N_0 + \frac{m_J g \sin \theta}{2}, \quad N_f = N_0 + m_J g \sin \theta \end{aligned}",
            r"M_v = \frac{m_J g L \cos \theta}{8}",
            r"F_s = k a \left( m_Q + \frac{m_J}{2} \right) + q A_w, \quad V = F_s + 0.025 N_f",
            r"\begin{aligned} M_f &= k a L \left( m_Q + \frac{m_J}{3} \right) + \frac{q A_w L}{2} \\ M_m &= k a L \left( \frac{m_Q}{2} + \frac{5 m_J}{48} \right) + \frac{q A_w L}{8} \end{aligned}",
            r"\sigma_m = \frac{N_m}{A} + \frac{M_v}{W_v} + \frac{M_m}{W_m}, \quad \sigma_f = \frac{N_f}{A} + \frac{M_f}{W_f}, \quad \eta = \frac{\max(\sigma_m, \sigma_f)}{\sigma_a}",
        ],
    },
    "mechanical/K-6106": {
        "group": "crane-booms",
        "slug": "k-6106-quay-crane-stays",
        "featured_case": "K-6106-V2",
        "guidance": (
            "Use this for the lowered boom of a ship-to-shore crane. The stay pulls hardest with the trolley "
            "at the end of the boom, and the moment in the boom is largest with the trolley about halfway to "
            "the stay. Run both places. A trolley far beyond the stay can even lift the boom off its hinge, "
            "so the hinge pin needs a hold in both directions."
        ),
        "formulas_latex": [
            r"F = \varphi m_Q g, \quad G = w g L, \quad \tan \beta = \frac{h}{x_s + x_a}",
            r"S = \frac{F x_Q + G L / 2}{x_s \sin \beta}, \quad N = S \cos \beta, \quad T = \frac{N}{\cos \alpha}",
            r"V_0 = F + G - S \sin \beta, \quad V_a = S \sin \beta + T \sin \alpha + m_a g",
            r"M(x) = V_0 x - \frac{w g x^2}{2} - F \max(x - x_Q, 0), \quad M_1 = \max_{0 \le x \le x_s} M(x)",
            r"M_2 = - \frac{w g (L - x_s)^2}{2} - F \max(x_Q - x_s, 0)",
            r"\begin{aligned} \sigma_s &= \frac{S}{A_s}, \quad \Delta L = \frac{\sigma_s (x_s + x_a)}{E \cos \beta} \\ \sigma_b &= \frac{\max(M_1, -M_2)}{W} + \frac{N}{A_b} \end{aligned}",
        ],
    },
    "mechanical/K-6109": {
        "group": "crane-stability",
        "slug": "k-6109-quay-crane-legs",
        "featured_case": "K-6109-V2",
        "guidance": (
            "Use this for a ship-to-shore crane, or any rail crane with four legs and many parts. Run it for "
            "work with the trolley at both ends, and for the storm with the boom up. The water side legs get "
            "the most in work, and the land side legs often do in a storm. Uplift shows how strong the tie-"
            "downs must be."
        ),
        "formulas_latex": [
            r"G = g \sum m_i, \quad x_S = \frac{\sum m_i x_i}{\sum m_i}",
            r"\begin{aligned} M_x &= g \sum m_i x_i + W_x h_x \\ M_y &= g \sum m_i y_i + W_y h_y \end{aligned}",
            r"R_{1,2} = \frac{G}{4} + \frac{M_x}{2 S} \pm \frac{M_y}{2 B}",
            r"R_{3,4} = \frac{G}{4} - \frac{M_x}{2 S} \pm \frac{M_y}{2 B}",
            r"P_{max} = \frac{R_{max}}{n}, \quad U = \max(0, -R_{min})",
        ],
    },
    "mechanical/K-6110": {
        "group": "crane-stability",
        "slug": "k-6110-storm-ties-corner",
        "featured_case": "K-6110-V1",
        "guidance": (
            "Use this for cranes at the quay that are tied down before a storm. Ties are short and stiff, so "
            "a few millimetres of slack in one of them put much more pull on the others. Compare the result "
            "with the even share to see how much that costs. Tighten all ties by the same amount, or join two "
            "ties with a link plate that can turn."
        ),
        "formulas_latex": [
            r"U = \frac{\gamma_w M s}{B} - \gamma_g R_g, \quad T_m = \frac{U}{n}",
            r"c = \frac{E A}{L}, \quad g_i = g \frac{i - 1}{n - 1}",
            r"u = \frac{1}{m} \left( \frac{U}{c} + \sum_{g_i < u} g_i \right)",
            r"T_i = c (u - g_i), \quad T = c u, \quad T_n = c (u - g) \ge 0",
            r"\kappa = \frac{T}{T_m}, \quad \eta = \frac{T}{T_a}",
        ],
    },
    "mechanical/K-6201": {
        "group": "crane-loads",
        "slug": "k-6201-ship-crane-factors",
        "featured_case": "K-6201-V1",
        "guidance": (
            "Use this as the first step for a deck crane, a stores crane or a gantry on a ship. The two "
            "coefficients go into the page for loads from heel and trim. A slow crane still has to count with "
            "the smallest speed of the rules, so its factor never drops to 1. For work at sea, get the factor "
            "for ship motion from a motion study, because it can be larger than all the others."
        ),
        "formulas_latex": [
            r"\begin{aligned} \psi_0 &= 1.00, \ 1.03, \ 1.06, \ 1.20 \ \text{(harbour, I to IV)} \\ \psi_0 &= 1.00, \ 1.06, \ 1.12, \ 1.20 \ \text{(offshore, I to IV)} \end{aligned}",
            r"\begin{aligned} V_{min} &= 0.50 \ (SWL \le 50) \\ V_{min} &= \frac{SWL + 100}{6 \, SWL} \ (50 < SWL < 100) \\ V_{min} &= 0.333 \ (SWL \ge 100), \quad V_{min} = 0.25 \ \text{(rigid)} \end{aligned}",
            r"V = \min [\max(V_h, V_{min}), 1.0]",
            r"\psi_{CZ} = 1 + 0.3 s V, \quad s = 1 \ \text{(rope)}, \quad s = 2 \ \text{(rigid)}",
            r"k = \psi_0 \alpha_{CZ} \psi_{CZ}, \quad S_Z = k \, SWL \, g",
        ],
    },
    "mechanical/K-6202": {
        "group": "crane-loads",
        "slug": "k-6202-ship-crane-heel",
        "featured_case": "K-6202-V1",
        "guidance": (
            "Use this for the pedestal, the slewing ring and the jib of a deck crane. Heel moves the load "
            "outward, so a small angle already adds a large moment when the jib head is high. Case Ia governs "
            "the pedestal in most cases, and case II governs the slewing drive and the sideways bending of "
            "the jib. Run it again for the shortest radius, where the jib head is highest, and for the crane "
            "without load."
        ),
        "formulas_latex": [
            r"\lambda = \sqrt{\varphi^2 + \theta^2}, \quad \alpha_{GZ} = 0.55 + 0.45 \alpha_{CZ}",
            r"\begin{aligned} \alpha_{CX} &= \max [\sin \lambda (0.75 + 0.25 \alpha_{CZ}), \\ & \qquad \sin \lambda + 0.30 (\alpha_{CZ} - 1)] \\ \alpha_{GX} &= \sin \lambda + 0.15 (\alpha_{CZ} - 1) \end{aligned}",
            r"\psi_X(x) = \left( \frac{\pi N}{30} \right)^2 \frac{x}{g}, \quad \psi_Y(x) = \frac{\gamma_0 x}{x_0 g}",
            r"\begin{aligned} F &= (SWL + m_0) g, \quad S_{Z0} = \alpha_{CZ} \psi_{CZ} F \\ S_{X0} &= [\alpha_{CX} + \psi_X(x_0) + (\psi_{CZ} - 1) \sin \lambda] F \end{aligned}",
            r"\begin{aligned} S_{Zi} &= \alpha_{GZ} m_i g, \quad S_{Xi} = [\alpha_{GX} + \psi_X(x_i)] m_i g \\ S_{Yi} &= [\alpha_{GX} + \psi_Y(x_i)] m_i g \end{aligned}",
            r"Q = \psi_0 \sum S_Z, \quad H_X = \psi_0 \sum S_X, \quad H_Y = \psi_0 \sum S_Y",
            r"\begin{aligned} M_{Ia} &= \psi_0 \sum (S_Z x + S_X z) \\ M_{Ib} &= \psi_0 \sum (S_Z x - S_X z) \end{aligned}",
            r"\begin{aligned} M_{II} &= \psi_0 \sum S_Z x, \quad M_s = \psi_0 \sum S_Y z \\ M_R &= \sqrt{M_{II}^2 + M_s^2}, \quad M_t = \psi_0 \sum S_Y |x| \end{aligned}",
        ],
    },
    "mechanical/K-6205": {
        "group": "crane-members",
        "slug": "k-6205-ship-crane-pedestal",
        "featured_case": "K-6205-V1",
        "guidance": (
            "Use this for the round tube between a deck crane and the hull. Take the moment and the vertical "
            "force from the page for heel and trim, at the section you check. The section at deck level gets "
            "the largest moment, but look at the top flange and at doors too. If the ratio of diameter to "
            "thickness is too large, a thicker wall is usually cheaper than stiffeners inside the tube."
        ),
        "formulas_latex": [
            r"d = D - 2 t, \quad S = \frac{\pi (D^2 - d^2)}{4}, \quad W = \frac{\pi (D^4 - d^4)}{32 D}",
            r"R_e = \min \left( R_{eH}, \frac{R_m}{1.2} \right)",
            r"\sigma_b = \frac{M}{W}, \quad \sigma_c = \frac{Q}{S}, \quad \sigma = \sigma_b + \sigma_c",
            r"\begin{aligned} \sigma_a &= 0.63 R_e \ \text{(no wind)}, \quad \sigma_a = 0.71 R_e \ \text{(with wind)} \\ \eta &= \frac{\sigma}{\sigma_a}, \quad \eta_s = \frac{\sigma}{0.60 R_e} \end{aligned}",
            r"\begin{aligned} t_{min} &= 6.0 \ (SWL \le 1), \quad t_{min} = 7.5 \ (SWL \ge 5) \\ t_{min} &= 0.375 (SWL + 15) \ \text{(between)} \end{aligned}",
            r"\begin{aligned} r &= \frac{D}{t}, \quad r_{max} = \min \left( 150, \frac{k_D}{R_e} \right) \\ k_D &= 23500 \ (SWL \le 5), \quad k_D = 45600 \ (SWL \ge 160) \\ k_D &= \frac{47000 \, SWL}{SWL + 5} \ \text{(between)} \end{aligned}",
        ],
    },
    "mechanical/K-6207": {
        "group": "crane-booms",
        "slug": "k-6207-union-purchase-ropes",
        "featured_case": "K-6207-V1",
        "guidance": (
            "Use this for two derricks that stay fixed while one hook moves from the hold to the quay. The "
            "pull rises quickly as the hook goes up, because the ropes become flat. Check the highest point "
            "of the path, which is where the load crosses the rail or the hatch edge. Up to an angle of 120° "
            "in the middle, no rope pulls more than the load weighs."
        ),
        "formulas_latex": [
            r"h_2 = h_1 + \Delta, \quad F = \varphi m_Q g",
            r"H = \frac{F}{\frac{h_1}{x} + \frac{h_2}{l - x}}",
            r"S_1 = H \frac{\sqrt{x^2 + h_1^2}}{x}, \quad S_2 = H \frac{\sqrt{(l - x)^2 + h_2^2}}{l - x}",
            r"V_1 = \frac{H h_1}{x}, \quad V_2 = \frac{H h_2}{l - x}, \quad k = \frac{\max(S_1, S_2)}{F}",
            r"\beta = \arctan \frac{x}{h_1} + \arctan \frac{l - x}{h_2}",
            r"m_{max} = m_Q \frac{S_a}{\max(S_1, S_2)}",
        ],
    },
    "mechanical/K-6301": {
        "group": "crane-booms",
        "slug": "k-6301-guyed-derrick",
        "featured_case": "K-6301-V2",
        "guidance": (
            "Use this for a mast crane that ropes hold upright. The guy opposite the load does most of the "
            "work, and flat guys need less pull than steep ones. Pretension keeps the guys on the load side "
            "tight, but it also presses the mast down. Turn the boom in your mind: every guy must carry the "
            "largest pull."
        ),
        "formulas_latex": [
            r"P = \varphi m_Q g + \frac{m_b g}{2}, \quad R = L \cos \theta",
            r"H_f = \frac{P R}{H}, \quad H_t = H_f + W",
            r"N_b = \frac{P L}{H}, \quad Z = \frac{P}{H} \sqrt{R^2 + (H - L \sin \theta)^2}",
            r"\begin{aligned} S_i &= \max \left( 0, \; S_0 + u \cos \frac{2 \pi i}{n} \right) \\ H_t &= \sum S_i \cos \beta \cos \frac{2 \pi i}{n} \end{aligned}",
            r"N_m = \sum S_i \sin \beta + \frac{P (H - L \sin \theta)}{H} + m_m g",
        ],
    },
    "mechanical/K-6303": {
        "group": "crane-booms",
        "slug": "k-6303-stiff-leg-derrick",
        "featured_case": "K-6303-V2",
        "guidance": (
            "Use this for a derrick on a roof or in a yard that has two stiff legs in place of guy ropes. "
            "Each leg changes from pull to push as the boom turns, so its foot needs ballast or anchors as "
            "well as a firm base. The largest values over all angles are given, so one run is enough to size "
            "legs, sills and ballast."
        ),
        "formulas_latex": [
            r"M = g (\varphi m_Q R + m_b x_b), \quad H = \frac{M}{h}",
            r"H_1 = \frac{H \sin(\psi/2 - \alpha)}{\sin \psi}, \quad H_2 = \frac{H \sin(\psi/2 + \alpha)}{\sin \psi}",
            r"N_i = \frac{H_i \sqrt{h^2 + b^2}}{b}, \quad U_i = \frac{H_i h}{b}",
            r"P = g (\varphi m_Q + m_b + m_m) + U_1 + U_2",
            r"N_{max} = \frac{H \sqrt{h^2 + b^2}}{b \sin \psi}, \quad U_{max} = \frac{H h}{b \sin \psi}",
            r"\begin{aligned} P_{max} &= g (\varphi m_Q + m_b + m_m) + \frac{H h}{b \cos(\psi/2)} \\ N_s &= \max(|H_1|, |H_2|) \end{aligned}",
            r"m_B = \frac{\nu U_{max}}{g} - m_l \ge 0",
        ],
    },
    "mechanical/K-6304": {
        "group": "crane-booms",
        "slug": "k-6304-gin-pole-shear-legs",
        "featured_case": "K-6304-V1",
        "guidance": (
            "Use this for a simple lift with a pole or two legs and a winch. More lean gives more reach, but "
            "the forces in guy and pole grow fast. Set the anchor far back so that the guy is flat. The feet "
            "slide away from the load when nothing holds them, and the winch rope along the pole adds to its "
            "compression."
        ),
        "formulas_latex": [
            r"L_p = \sqrt{L^2 - \frac{s^2}{4}}, \quad r = L_p \sin \theta, \quad H = L_p \cos \theta",
            r"P_h = P + \frac{G}{2}, \quad T = \frac{P_h \sin \theta}{\cos(\theta + \beta)}",
            r"C = \frac{P_h \cos \beta}{\cos(\theta + \beta)} + S, \quad N = \frac{C L}{n L_p}",
            r"K = C \sin \theta, \quad V = \frac{C \cos \theta + G / 2}{n}, \quad H_s = \frac{C s}{4 L_p}",
            r"T_v = T \sin \beta, \quad T_h = T \cos \beta, \quad d = \frac{H}{\tan \beta} - r, \quad l_g = \frac{H}{\sin \beta}",
        ],
    },
    "mechanical/K-6306": {
        "group": "crane-booms",
        "slug": "k-6306-cable-crane-rope",
        "featured_case": "K-6306-V1",
        "guidance": (
            "Use this for a cable crane over a valley or a building site. A tight rope sags less, but its "
            "tension is higher. With the load the rope gets tighter, and this page finds how much. Try the "
            "load in the middle for the largest tension, and near a tower for the steepest rope."
        ),
        "formulas_latex": [
            r"\lambda = \sqrt{1 + \left( \frac{h}{l} \right)^2}, \quad w = m_r g \lambda",
            r"D(P) = \frac{w^2 l^3}{12} + \frac{P^2 x (l - x)}{l} + P w x (l - x)",
            r"\frac{D(P)}{2 H^2 \lambda^3} - \frac{H l \lambda^2}{E A} = \frac{D(0)}{2 H_0^2 \lambda^3} - \frac{H_0 l \lambda^2}{E A} + \alpha \Delta t \, l \lambda",
            r"f = \frac{1}{H} \left( \frac{P x (l - x)}{l} + \frac{w x (l - x)}{2} \right), \quad f_r = \frac{f}{l}, \quad f_0 = \frac{w l^2}{8 H_0}",
            r"V_1 = \frac{w l}{2} + \frac{P (l - x)}{l} - \frac{H h}{l}, \quad V_2 = \frac{w l}{2} + \frac{P x}{l} + \frac{H h}{l}",
            r"S_{max} = \sqrt{H^2 + \max(V_1^2, V_2^2)}, \quad \varphi_1 = \arctan \frac{V_1}{H}, \quad \varphi_2 = \arctan \frac{V_2}{H}",
            r"\kappa = \frac{H}{H_0}, \quad \nu = \frac{F_b}{S_{max}}",
        ],
    },
    "mechanical/K-6307": {
        "group": "crane-booms",
        "slug": "k-6307-cable-crane-tower",
        "featured_case": "K-6307-V2",
        "guidance": (
            "Use this for the end towers of a cable crane. Take the largest rope pull from the page for track "
            "ropes. A flat back stay pulls less on the anchor and the tower, but needs more room. Sliding "
            "usually asks for a much heavier block than uplift does, unless the ground in front of the block "
            "can hold it."
        ),
        "formulas_latex": [
            r"H = T \cos \beta + \frac{W h_W}{h}, \quad S = \frac{H}{\cos \gamma}, \quad V_A = S \sin \gamma",
            r"N = T \sin \beta + V_A + m_t g",
            r"m_{min} = \frac{1}{g} \max \left( \nu V_A, \; V_A + \frac{\nu H}{\mu} \right)",
            r"\nu_V = \frac{m_A g}{V_A}, \quad \nu_H = \frac{\mu (m_A g - V_A)}{H}",
            r"N_{cr} = \frac{\pi^2 E I}{h^2}, \quad \nu_K = \frac{N_{cr}}{N}",
        ],
    },
    "mechanical/K-6309": {
        "group": "crane-girders",
        "slug": "k-6309-bridge-launching-girder",
        "featured_case": "K-6309-V1",
        "guidance": (
            "Use this for a launching girder just before its nose lands on the next pier. This is the moment "
            "with the smallest safety against tipping and the largest moment at the front support. Move the "
            "trolleys and other heavy parts back, or add ballast at the rear end. The drop of the nose shows "
            "how high it must be lifted to land."
        ),
        "formulas_latex": [
            r"c = L - x_2, \quad l = x_2 - x_1, \quad q = w g, \quad P_i = m_i g",
            r"M_K = M_2 = \frac{q c^2}{2} + \sum_{x_i > x_2} P_i (x_i - x_2)",
            r"M_S = \frac{q x_2^2}{2} + \sum_{x_i < x_2} P_i (x_2 - x_i), \quad \nu_K = \frac{M_S}{M_K}",
            r"R_1 = \frac{M_S - M_K}{l}, \quad R_2 = G - R_1, \quad m_B = \frac{\nu M_K - M_S}{x_2 g}",
            r"\begin{aligned} E I f = {} & \left[ \frac{l (2 M_2 + M_1)}{6} - \frac{q l^3}{24} - \sum \frac{P_i a b (l + a)}{6 l} \right] c \\ & + \frac{q c^4}{8} + \sum \frac{P_i z^2 (3 c - z)}{6} \end{aligned}",
        ],
    },
    "mechanical/K-6310": {
        "group": "crane-booms",
        "slug": "k-6310-girder-erector-loads",
        "featured_case": "K-6310-V2",
        "guidance": (
            "Use this while a bridge erecting machine or a girder lifter stands on two supports and moves a "
            "girder. Run several places of the trolleys: close to the front support, close to the rear one, "
            "and with the girder set to the side for the edge of the bridge. The edge girder with wind from "
            "the inside gives the largest foot load and the least safety against tipping."
        ),
        "formulas_latex": [
            r"P_i = \varphi m_i g, \quad G = m_m g",
            r"R_f = \frac{\sum P_i x_i + G x_m}{L}, \quad R_r = \sum P_i + G - R_f",
            r"T_f = \frac{e \sum P_i x_i / L + F_w h / 2}{B}, \quad T_r = \frac{e \sum P_i (L - x_i) / L + F_w h / 2}{B}",
            r"R_{1,2} = \frac{R_f}{2} \pm T_f, \quad R_{3,4} = \frac{R_r}{2} \pm T_r",
            r"\nu = \frac{(G + \sum P_i) B}{2 (e \sum P_i + F_w h)}",
        ],
    },
    "mechanical/K-6311": {
        "group": "crane-towers",
        "slug": "k-6311-construction-hoist-mast",
        "featured_case": "K-6311-V1",
        "guidance": (
            "Use this for hoists that carry people or goods along a building under construction. The cage "
            "hangs beside the mast and bends it. The top tie takes most of that moment, and the tie below "
            "often pushes instead of pulls. Compare the tie forces with the anchors in the wall. A shorter "
            "free end above the top tie helps little against the weight of the cage, but much against wind."
        ),
        "formulas_latex": [
            r"\begin{aligned} G &= \psi (m_c + m_Q) g \\ M &= G e + W z + \frac{w h^2}{2}, \quad M_s = G s \end{aligned}",
            r"X_{i-1} + 4 X_i + X_{i+1} = -\frac{w L^2}{2}, \quad X_0 = 0, \quad X_n = -M",
            r"\begin{aligned} A &= W + w h + \frac{w L}{2} + \frac{X_{n-1} + M}{L} \\ A_2 &= w L + \frac{X_{n-2} - 2 X_{n-1} - M}{L} \end{aligned}",
            r"A_s = A(w = 0, \; W = 0, \; M = M_s)",
            r"F, F_m = \frac{G + q g h}{4} \pm \frac{M + M_s}{2 b}",
            r"V = G + q g (n L + h), \quad F_b = \frac{V}{4}",
            r"R = \frac{G |e - e_r|}{a}",
        ],
    },
    "mechanical/K-6312": {
        "group": "crane-girders",
        "slug": "k-6312-four-girder-trolley",
        "featured_case": "K-6312-V1",
        "guidance": (
            "Use this for ladle cranes with four girders, where the main trolley rests on all of them. With a "
            "stiff trolley, the stiffer girders take more load. With a hinged trolley, only the place of the "
            "pins counts, so the shares are certain. Compare the deflections of a stiff trolley with the "
            "height tolerance of the rails. If they are close, plan with a larger share for each girder."
        ),
        "formulas_latex": [
            r"F = (\psi m_Q + m_t) g, \quad T = \psi m_Q g e, \quad c_i = \frac{48 E I_i}{l^3}",
            r"\text{stiff: } \delta = \frac{F}{2 (c_1 + c_2)}, \quad \varphi = \frac{2 T}{c_1 b_1^2 + c_2 b_2^2}",
            r"\begin{aligned} R_1 &= c_1 \left( \delta + \frac{\varphi b_1}{2} \right), \quad R_2 = c_2 \left( \delta + \frac{\varphi b_2}{2} \right) \\ R_3 &= c_1 \left( \delta - \frac{\varphi b_1}{2} \right), \quad R_4 = c_2 \left( \delta - \frac{\varphi b_2}{2} \right) \end{aligned}",
            r"\begin{aligned} \text{hinged: } N &= \frac{F}{2} \pm \frac{T}{b_p}, \quad \alpha = \frac{b_p - b_2}{b_1 - b_2} \\ R_1 &= \alpha N, \quad R_2 = (1 - \alpha) N \end{aligned}",
            r"\kappa = \frac{R_1 + R_3}{F}, \quad G_2 = \frac{m_2 g}{2}",
            r"M_1 = \frac{R_1 l}{4}, \quad M_2 = \frac{(R_2 + G_2) l}{4}, \quad \sigma_i = \frac{M_i}{W_i}",
            r"\delta_1 = \frac{R_1}{c_1}, \quad \delta_2 = \frac{R_2 + G_2}{c_2}",
        ],
    },
    "mechanical/K-6313": {
        "group": "crane-members",
        "slug": "k-6313-stacker-crane-mast",
        "featured_case": "K-6313-V2",
        "guidance": (
            "Use this for the mast of a stacker crane in a high rack. The top must not swing further than the "
            "forks and the rack allow, so stiffness usually decides and not stress. A soft joint at the "
            "bottom beam can add more movement than the mast itself. A gentler start costs little time and "
            "helps in proportion."
        ),
        "formulas_latex": [
            r"F_t = m_t \varphi a, \quad q = \frac{m_m \varphi a}{h}, \quad F_Q = m_Q \varphi a, \quad M_e = m_Q g e",
            r"M = F_t h + \frac{q h^2}{2} + F_Q z + M_e",
            r"\begin{aligned} u_m = \frac{1}{E I} \biggl[ & \frac{F_t h^3}{3} + \frac{q h^4}{8} \\ & + \frac{F_Q z^2 (3 h - z)}{6} + \frac{M_e z (2 h - z)}{2} \biggr] \end{aligned}",
            r"u_b = \frac{M h}{k_\theta}, \quad u = u_m + u_b",
            r"x \tan x = \frac{k_\theta h}{E I}, \quad \text{rigid foot: } x = \frac{\pi}{2}, \quad N_{cr} = \frac{x^2 E I}{h^2}",
            r"k = \frac{1}{1 - N / N_{cr}}, \quad N = (m_t + m_m + m_Q) g, \quad u_2 = k u, \quad M_2 = k M",
            r"\sigma = \frac{M_2}{W} + \frac{N}{A}",
        ],
    },
    "mechanical/K-6315": {
        "group": "crane-girders",
        "slug": "k-6315-light-crane-rail",
        "featured_case": "K-6315-V1",
        "guidance": (
            "Use this for workshop cranes and hoists that run in light rails below the ceiling. Take the data "
            "of the rail from its maker. The shorter of the two distances counts: long rails with small loads "
            "are limited by deflection, short ones with large loads by stress. If the ceiling beams are "
            "farther apart, take a larger rail or add a beam. Then check the ceiling with the hanger load."
        ),
        "formulas_latex": [
            r"M = \frac{P}{a} \left( \frac{a}{2} - \frac{e}{4} \right)^2 + \frac{q g a^2}{8}, \quad e \le 0.586 a",
            r"M = \frac{P a}{8} + \frac{q g a^2}{8}, \quad e > 0.586 a",
            r"\begin{aligned} f &= \max \left[ \frac{P b (3 a^2 - 4 b^2)}{48 E I}, \frac{P a^3}{96 E I} \right] + \frac{5 q g a^4}{384 E I} \\ b &= \frac{a - e}{2} \end{aligned}",
            r"\sigma = \frac{M}{W}, \quad a_1: \; M(a_1) = \sigma_a W, \quad a_2: \; f(a_2) = \frac{a_2}{\lambda}",
            r"a_m = \min(a_1, a_2), \quad P_m: \; M = \sigma_a W \text{ or } f = \frac{a}{\lambda}",
            r"R = \frac{P}{2} \left( 2 - \frac{e}{a} \right) + q g a, \quad e < a",
            r"M_c = \frac{P (2 c - e)}{2} + \frac{q g c^2}{2}, \quad e < c",
        ],
    },
    "mechanical/K-6316": {
        "group": "crane-stability",
        "slug": "k-6316-hydraulic-gantry-leg",
        "featured_case": "K-6316-V1",
        "guidance": (
            "Use this for lifts with a hydraulic gantry, where each leg stands free on its own base. A small "
            "lean of the track matters, because the load then stands beside the middle of the base. Measure "
            "the track with a level and test how far it sinks. Look at the growth of the moment: if it is far "
            "above one, the leg is too high or the ground too soft for this load."
        ),
        "formulas_latex": [
            r"u \tan u = \frac{c h}{E I}, \quad u < \frac{\pi}{2}, \quad P_k = \frac{E I u^2}{h^2}, \quad \nu = \frac{P_k}{P}",
            r"t = \sqrt{\frac{E I}{P}} \tan \left( h \sqrt{\frac{P}{E I}} \right)",
            r"e = \frac{(\psi + H / P) t}{1 - P t / c}",
            r"M = P e, \quad M_0 = (P \psi + H) h, \quad \kappa = \frac{M}{M_0}",
            r"\delta = e - \frac{H h}{P}",
            r"\eta = \frac{2 e}{b}, \quad \sigma = \frac{P}{A} + \frac{M}{W}",
        ],
    },
    "mechanical/K-6317": {
        "group": "crane-booms",
        "slug": "k-6317-guyed-lifting-tower",
        "featured_case": "K-6317-V1",
        "guidance": (
            "Use this for a tower that carries jacks for a heavy lift and stands on a hinged foot. Only the "
            "guys hold it upright, so their stiffness matters as much as their strength. Raise the pretension "
            "until the guys on the lee side stay tight in the worst wind. Remember that the guys also press "
            "the tower down. Give the pull and the uplift of the anchors to the engineer of the foundation."
        ),
        "formulas_latex": [
            r"s = \frac{h}{\sin \alpha}, \quad c = \frac{n E_s A_s \cos^2 \alpha}{s}, \quad Z_0 = n T_0 \cos \alpha",
            r"F_h = \frac{1}{h} \left[ H \left( \mu P + \frac{P + G / 2}{k_l} \right) + \frac{w H^2}{2} \right], \quad c_2 = \frac{(P + G / 2) H}{h^2}",
            r"\begin{aligned} v &= \frac{F_h}{2 c - c_2} \ (c v \le Z_0), \quad v = \frac{F_h - Z_0}{c - c_2} \ (c v > Z_0) \\ u &= \frac{v H}{h} \end{aligned}",
            r"T_1 = \frac{Z_0 + c v}{n \cos \alpha}, \quad T_2 = \frac{\max(Z_0 - c v, 0)}{n \cos \alpha}",
            r"N_s = n [T_1 + T_2 + 2 T_0 (k - 1)] \sin \alpha, \quad N = P + G + N_s",
            r"A_h = n T_1 \cos \alpha, \quad A_v = n T_1 \sin \alpha, \quad \eta = \frac{T_1}{T_a}",
            r"N_E = \frac{\pi^2 E I}{h^2}, \quad N_1 = N - \frac{G}{2}, \quad \nu = \frac{N_E}{N_1}",
            r"M = \frac{w h^2 / 8 + N_1 h / k_e}{1 - N_1 / N_E}",
            r"S = \frac{N}{4} + \frac{M}{2 b}, \quad \sigma = \frac{S}{A_c}",
        ],
    },
    "mechanical/K-7001": {
        "group": "crane-stability",
        "slug": "k-7001-tipping-edges",
        "featured_case": "K-7001-V2",
        "guidance": (
            "Use this for any machine that stands on points, such as a truck crane on outriggers that are not "
            "all fully out. The worst edge is often not the one below the load. Enter every heavy part with "
            "its own center, since a single common center hides which weights hold and which tip. Turn the "
            "boom to several angles and run it again."
        ),
        "formulas_latex": [
            r"V = \sum \gamma_k m_k g, \quad x_S = \frac{\sum \gamma_k m_k x_k}{\sum \gamma_k m_k}",
            r"a_k > 0 \text{ inside the edge}",
            r"\begin{aligned} M_S &= \sum_{a_k > 0} \gamma_k m_k g a_k \\ M_K &= W h_W - \sum_{a_k < 0} \gamma_k m_k g a_k \end{aligned}",
            r"\nu = \min \frac{M_S}{M_K}",
            r"M_W = V a",
        ],
    },
    "mechanical/K-7002": {
        "group": "crane-stability",
        "slug": "k-7002-crane-stability",
        "featured_case": "K-7002-V1",
        "guidance": (
            "Use this for a tower crane that stands free, a gantry crane or a jib crane on a base with "
            "ballast. Five situations are checked, and any of them can decide: also the empty crane in a "
            "storm, or the jerk backward when a sling breaks. Run it for each reach of the load, and for both "
            "sides of the crane."
        ),
        "formulas_latex": [
            r"M_G = m_G \, g \, a_f",
            r"\eta_1 = \frac{1.5 \, m_P \, g \, a_P}{M_G}",
            r"\eta_2 = \frac{1.3 \, m_P \, g \, a_P + M_{w1} + M_D}{M_G}",
            r"\eta_3 = \frac{1.2 \, M_{w2}}{m_G \, g \, a_w}",
            r"\eta_4 = \frac{0.2 \, m_n \, g \, (a_f + a_r + a_P) + M_{w1}}{m_G \, g \, a_r}",
            r"\eta_5 = \frac{M_{w1} + M_D}{0.9 \, m_G \, g \, a_r}",
            r"m_{max} = \frac{1}{g a_P} \min \left( \frac{M_G}{1.5}, \; \frac{M_G - M_{w1} - M_D}{1.3} \right), \quad m_{tip} = \frac{M_G}{g a_P}",
        ],
    },
    "mechanical/K-7003": {
        "group": "crane-stability",
        "slug": "k-7003-mobile-crane-stability",
        "featured_case": "K-7003-V1",
        "guidance": (
            "Use this to see how a load chart comes about, or to check a crane that was changed, for example "
            "with another counterweight. A mobile crane on outriggers may use about 80 % of the load that "
            "tips it, less on wheels. At short reach the strength of the boom limits the load first, so never "
            "lift more than the chart allows."
        ),
        "formulas_latex": [
            r"M_G = m_G \, g \, a_G, \quad m_{tip} = \frac{M_G}{g a_P}",
            r"m_1 = \frac{m_{tip} - 0.1 \, m_F}{k_1}, \quad k_1 = \begin{cases} 1.25 & \text{outriggers, crawlers} \\ 1.33 & \text{wheels, travel to } 0.4 \text{ m/s} \\ 1.5 & \text{faster} \end{cases}",
            r"m_2 = \frac{1}{k_2} \left( m_{tip} - \frac{M_w + M_D}{g a_P} \right), \quad k_2 = 1.1, \; 1.17, \; 1.33",
            r"m_R = \min(m_1, m_2), \quad \kappa = \frac{m_R}{m_{tip}}",
            r"\eta = \frac{1}{m_{tip}} \max \left( k_1 m_P + 0.1 \, m_F, \; k_2 m_P + \frac{M_w + M_D}{g a_P} \right)",
            r"s_b = \frac{a_b}{b} \ge 15 \, \%",
        ],
    },
    "mechanical/K-7005": {
        "group": "crane-stability",
        "slug": "k-7005-mobile-crane-rated-load",
        "featured_case": "K-7005-V1",
        "guidance": (
            "Use this to see where the numbers in a load chart come from. At a short radius the strength of "
            "the boom sets the limit, and at a long radius tipping does. An operator feels a crane get light "
            "before it tips, but gets no such warning when strength governs. Take off the hook block and "
            "slings, since charts count them as load."
        ),
        "formulas_latex": [
            r"M_G = m_G (a + x_G), \quad M_b = m_b (x_b - a)",
            r"m_K = \frac{M_G - M_b}{R - a}",
            r"m_{st} = k \, m_K",
            r"m_R = \min(m_{st}, m_S), \quad m_n = m_R - m_h",
        ],
    },
    "mechanical/K-7007": {
        "group": "crane-stability",
        "slug": "k-7007-tower-crane-erection",
        "featured_case": "K-7007-V1",
        "guidance": (
            "Use this for each step while a tower crane goes up or comes down, because the crane is often "
            "least stable before all ballast is in place. List the parts that are already mounted, with a "
            "plus sign for levers on the holding side. Then enter the part on the hook. Repeat the page for "
            "every step in the manual and for both tipping lines. Stop the work when the wind is stronger "
            "than the maker allows."
        ),
        "formulas_latex": [
            r"M_h = g \sum_{x_i > 0} m_i x_i, \quad M_1 = -g \sum_{x_i < 0} m_i x_i",
            r"M_2 = 1.16 m_P g R, \quad M_3 = 0.1 m_P g h",
            r"M_k = M_1 + M_2 + M_3 + M_W + M_D, \quad \nu = \frac{M_h}{M_k}",
            r"m_{max} = \frac{M_h - M_1 - M_W - M_D}{g (1.16 R + 0.1 h)}",
            r"m_B = \frac{\max(M_k - M_h, 0)}{g x_B}",
        ],
    },
    "mechanical/K-7008": {
        "group": "crane-stability",
        "slug": "k-7008-is807-crane-stability",
        "featured_case": "K-7008-V1",
        "guidance": (
            "Use this when a contract asks for the stability rules of the Indian crane code. Take the moments "
            "of wind and inertia about the tipping line, not about the middle of the base. With load the "
            "front line counts, while the empty crane, a broken sling and often the storm tip it backward. "
            "More ballast at the rear helps the first two checks and harms the others."
        ),
        "formulas_latex": [
            r"M_f = m_G g a_f, \quad M_r = m_G g a_r",
            r"\eta_1 = \frac{1.5 m_P g a_P}{M_f}",
            r"\eta_2 = \frac{1.35 m_P g a_P + M_{D1} + M_{w1}}{M_f}",
            r"\eta_3 = \frac{0.1 m_P g (a_P + a_f + a_r) + M_{D2} + M_{w1}}{M_r}",
            r"\eta_4 = \frac{1.1 M_{w2}}{\min(M_f, M_r)}",
            r"\eta_5 = \frac{0.3 m_P g (a_P + a_f + a_r) + M_{D2} + M_{w1}}{M_r}",
            r"m_{max} = \frac{1}{g a_P} \min \left[ \frac{M_f}{1.5}, \frac{M_f - M_{D1} - M_{w1}}{1.35} \right]",
        ],
    },
    "mechanical/K-7009": {
        "group": "crane-stability",
        "slug": "k-7009-japan-crane-stability",
        "featured_case": "K-7009-V1",
        "guidance": (
            "Use this for fixed and travelling cranes with a jib under Japanese rules. The first case covers "
            "a load that breaks loose or is set down fast, when the jib springs back and the crane can tip to "
            "the rear. Too much ballast makes this case worse, so check it when you add weight. If the storm "
            "case governs, turn the jib with the wind or tie the crane down."
        ),
        "formulas_latex": [
            r"M_f = m_G g a, \quad M_r = m_G g b",
            r"M_1 = 0.3 m_Q g (R + a + b)",
            r"M_2 = 1.6 m_Q g R \quad (1.4 \ \text{for construction cranes})",
            r"M_3 = 1.35 m_Q g R + M_H + M_W \quad (1.1 \ \text{for construction cranes})",
            r"\begin{aligned} \nu_1 &= \frac{M_r}{M_1}, \quad \nu_2 = \frac{M_f}{M_2}, \quad \nu_3 = \frac{M_f}{M_3} \\ \nu_4 &= \frac{\min(M_f, M_r)}{M_S}, \quad \nu = \min \nu_i \end{aligned}",
            r"g m_{max} = \min \left[ \frac{M_r}{0.3 (R + a + b)}, \frac{M_f}{1.6 R}, \frac{M_f - M_H - M_W}{1.35 R} \right]",
        ],
    },
    "mechanical/K-7011": {
        "group": "crane-stability",
        "slug": "k-7011-mobile-crane-tipping-angle",
        "featured_case": "K-7011-V1",
        "guidance": (
            "Use this to see how much reserve a mobile crane has against jerks, such as a sudden stop or a "
            "load that swings. A long jib raises the common centre of mass and makes the angle small, even if "
            "the static check still passes. The energy shows how hard a jerk must be to tip the crane. Check "
            "the rear angle with the steepest jib and full counterweight, because then the crane stands "
            "closest to tipping backward."
        ),
        "formulas_latex": [
            r"x_S = \frac{m_G a - m_Q R}{m_G + m_Q}, \quad h_S = \frac{m_G h_G + m_Q H}{m_G + m_Q}",
            r"\tan \theta_A = \frac{x_S}{h_S}, \quad \tan \theta_B = \frac{b}{h_G}",
            r"\theta_A \ge \theta_{min}, \quad \theta_B \ge \theta_{min}, \quad \theta_{min} = 4.0^\circ, \ 4.5^\circ, \ 5.0^\circ",
            r"m_{max} = m_G \frac{a - h_G \tan \theta_{min}}{R + H \tan \theta_{min}}",
            r"\Delta h = \sqrt{x_S^2 + h_S^2} - h_S, \quad E = (m_G + m_Q) g \Delta h",
        ],
    },
    "mechanical/K-7012": {
        "group": "crane-stability",
        "slug": "k-7012-mobile-crane-slope",
        "featured_case": "K-7012-V1",
        "guidance": (
            "Use this before you set up a mobile crane on ground that is not level. The load chart holds for "
            "level ground only, and a long jib makes even a slope of one percent cost a good part of the "
            "rated load. The jib head moves outward by its height times the slope. Level the crane with its "
            "outriggers if you can. If the load can drop, check the rear side too."
        ),
        "formulas_latex": [
            r"\tan \beta = \frac{i}{100}, \quad R_1 = R + \Delta R",
            r"m_0 = \frac{m_G a}{R}, \quad m_i = \frac{m_G (a \cos \beta - h_G \sin \beta)}{R_1 \cos \beta + H \sin \beta}",
            r"\kappa = 1 - \frac{m_i}{m_0}, \quad \nu_0 = \frac{m_0}{m_Q}, \quad \nu_i = \frac{m_i}{m_Q}, \quad \Delta x = R_1 \cos \beta + H \sin \beta - R",
            r"i_k = 100 \, \frac{m_G a - m_Q R_1}{m_G h_G + m_Q H}",
            r"m_r = k m_Q, \quad M_r = m_G (b \cos \beta - h_G \sin \beta)",
            r"\nu_r = \frac{M_r}{m_r [(R_1 + a + b) \cos \beta - H \sin \beta]}",
        ],
    },
    "mechanical/K-7013": {
        "group": "crane-stability",
        "slug": "k-7013-crane-ballast-range",
        "featured_case": "K-7013-V2",
        "guidance": (
            "Use this to choose the ballast of a crane. Too little lets it tip toward the load. Too much lets "
            "it fall backward when the hook is empty and the boom is steep, above all with wind from the "
            "front. A good value lies between both limits with room on each side. Use the safety factors of "
            "your crane code."
        ),
        "formulas_latex": [
            r"M_t = P (R - a) + M_f",
            r"B_{min} = \frac{\nu_f M_t - G (a - x_1)}{a + x_B} \ge 0",
            r"B_{max} = \frac{G (b + x_2) / \nu_b - M_b}{x_B - b} \quad (x_B > b)",
            r"\Delta B = B_{max} - B_{min}",
            r"S_f = \frac{G (a - x_1) + B (a + x_B)}{M_t}",
            r"S_b = \frac{G (b + x_2)}{B (x_B - b) + M_b}",
        ],
    },
    "mechanical/K-7015": {
        "group": "crane-stability",
        "slug": "k-7015-floating-crane-heel",
        "featured_case": "K-7015-V1",
        "guidance": (
            "Use this for a first check of a crane on a pontoon or barge. A load at a high boom head raises "
            "the center of mass a lot, so the pontoon gets softer and heels more. Ballast on the other side "
            "levels it, but then the pontoon leans the other way without load. If the load drops, it swings "
            "past that position, so check this angle too."
        ),
        "formulas_latex": [
            r"z_{GM} = z_M - \frac{D z_G + m_Q z_Q + m_f}{D + m_Q}",
            r"\begin{aligned} M_K &= g (m_Q y_Q - m_B y_B) + M_w \\ \tan \theta &= \frac{M_K}{(D + m_Q) g z_{GM}} \end{aligned}",
            r"M_1 = (D + m_Q) g z_{GM} \sin 1^\circ, \quad \Delta y = z_Q \sin \theta, \quad m_0 = \frac{m_Q y_Q}{y_B}",
            r"\tan \theta_0 = - \frac{m_B y_B}{D (z_M - z_G) - m_f}, \quad \theta_1 = 2 \theta_0 - \theta",
            r"s = \frac{B}{2} \tan |\theta|, \quad F_1 = F_b - s",
        ],
    },
    "mechanical/K-7101": {
        "group": "crane-stability",
        "slug": "k-7101-wind-drift-rail-clamps",
        "featured_case": "K-7101-V2",
        "guidance": (
            "Use this for a gantry or harbour crane that stands outside. The wind can push a parked crane "
            "along its rails until it hits the end stop and falls. Brakes hold only on the braked wheels, so "
            "check if clamps are needed as well. For storms, most owners also pin or tie the crane down."
        ),
        "formulas_latex": [
            r"F_d = 1.1 \, F_w",
            r"H_b = \mu R_b, \quad H_f = \begin{cases} 0.010 \, R_f & \text{rolling bearings} \\ 0.015 \, R_f & \text{bushes} \end{cases}",
            r"H_c = \max(F_d - H_b - H_f, \; 0), \quad N_{req} = \frac{H_c}{2 \mu_c n}",
            r"H_n = 2 \mu_c n N, \quad \eta = \frac{F_d}{H_b + H_f + H_n}",
            r"F_0 = \frac{H_b + H_f}{1.1}",
        ],
    },
    "mechanical/K-7103": {
        "group": "crane-stability",
        "slug": "k-7103-lever-rail-clamp",
        "featured_case": "K-7103-V2",
        "guidance": (
            "Use this to size the spring of a rail clamp or to see how much an old clamp still holds. A long "
            "upper arm multiplies the spring force, but it also multiplies the way that worn jaws take from "
            "the spring. Put in the largest wear that you allow before the jaws are changed. Get the storm "
            "force from the page for wind drift of rail cranes."
        ),
        "formulas_latex": [
            r"S = S_0 - c e \frac{a}{b}, \quad N = S \eta \frac{a}{b}",
            r"H_1 = 2 \mu N, \quad H = n H_1, \quad \nu_H = \frac{H}{F_s}",
            r"N_{req} = \frac{\nu F_s}{2 \mu n}, \quad S_{req} = \frac{N_{req} b}{\eta a} + c e \frac{a}{b}",
            r"R = S + N, \quad M = S a, \quad \sigma = \frac{M}{W}, \quad p = \frac{N}{A_j}",
        ],
    },
    "mechanical/K-7104": {
        "group": "crane-stability",
        "slug": "k-7104-crane-rail-skate",
        "featured_case": "K-7104-V1",
        "guidance": (
            "Use this for skates or wedges below the wheels of a parked crane. The wheel must stand on the "
            "tongue, because the weight of the crane is what holds the skate in place. An empty wheel gives "
            "almost no holding force. Take the smallest wheel load in the storm, and a careful friction value "
            "for a wet or icy rail. If you need too many skates, use rail clamps or storm anchors."
        ),
        "formulas_latex": [
            r"F_m = P \frac{\sqrt{2 r t - t^2}}{r - t}",
            r"F_{\mu} = \mu P, \quad u = h_s - t, \quad F_h = P \frac{\sqrt{2 r u - u^2}}{r - u}",
            r"F_1 = \min(F_{\mu}, F_h), \quad F_t = n F_1 + F_o, \quad \nu = \frac{F_t}{W}",
            r"n_0 = \frac{\nu_0 W - F_o}{F_1}, \quad \mu_0 = \frac{\nu_0 W - F_o}{n P}",
            r"h_0 = r \left( 1 - \frac{1}{\sqrt{1 + \mu^2}} \right) + t",
        ],
    },
    "mechanical/K-7105": {
        "group": "crane-stability",
        "slug": "k-7105-storm-anchor-pin",
        "featured_case": "K-7105-V1",
        "guidance": (
            "Use this for the pins that hold a gantry or quay crane in its parking place during a storm. Get "
            "the force from the page for wind drift. The gap between the crane and the plate decides the "
            "bending, so keep it small. Guides that sit close together get large loads and can shear the pin "
            "between them."
        ),
        "formulas_latex": [
            r"F = \frac{k F_s}{n}, \quad c = s + \frac{t}{2}, \quad M = F c",
            r"R_2 = \frac{F c}{a}, \quad R_1 = F + R_2",
            r"\sigma_b = \frac{32 M}{\pi d^3}, \quad \tau = \frac{4 \max(F, R_2)}{\pi d^2}, \quad \tau_{max} = \frac{4}{3} \tau",
            r"\sigma_v = \sqrt{\sigma_b^2 + 3 \tau^2}, \quad \nu_p = \frac{R_e}{\sigma_v}",
            r"p = \frac{F}{d t}, \quad \tau_p = \frac{F}{2 (e - d / 2) t}",
        ],
    },
    "mechanical/K-7106": {
        "group": "crane-stability",
        "slug": "k-7106-crane-storm-lashing",
        "featured_case": "K-7106-V1",
        "guidance": (
            "Use this for a port or yard crane that has to sit out a typhoon or hurricane. Flat ropes hold "
            "well against sliding, and steep ones hold well against tipping. Work out both wind directions, "
            "since the center is seldom in the middle. Size the anchors for the uplift, and tighten the ropes "
            "before the storm so that no jerk can build up."
        ),
        "formulas_latex": [
            r"M_W = W h_W, \quad M_G = m g x_S",
            r"F_K = \frac{\nu M_W - M_G}{B \sin \beta + h_a \cos \beta} \ge 0",
            r"F_S = \frac{\nu W - \mu m g}{\cos \beta + \mu \sin \beta} \ge 0",
            r"F = \frac{\max(F_K, F_S)}{n}, \quad F_V = F \sin \beta, \quad F_H = F \cos \beta",
            r"\begin{aligned} R &= m g + n F_V - \frac{M_G + n F (B \sin \beta + h_a \cos \beta) - \nu M_W}{B} \\ \nu_K &= \frac{M_G}{M_W}, \quad \nu_S = \frac{\mu m g}{W} \end{aligned}",
        ],
    },
    "mechanical/K-7107": {
        "group": "crane-towers",
        "slug": "k-7107-tower-crane-weathervaning",
        "featured_case": "K-7107-V2",
        "guidance": (
            "Use this to see if a parked tower crane turns with the wind when its slewing brake is off. It "
            "must be free to do so, because the storm loads of the mast rest on it. A sign on the counter jib "
            "or a short jib can take away the surplus that turns it. The page also shows the pressure at "
            "which a stuck jib starts to move."
        ),
        "formulas_latex": [
            r"S_j = \sum_{x_i > 0} A_i x_i, \quad S_c = -\sum_{x_i < 0} A_i x_i",
            r"\Delta S = S_j - S_c, \quad k = \frac{S_j}{S_c}",
            r"M_q = q \, \Delta S, \quad M(\theta) = M_q \sin^2 \theta",
            r"\sin \theta_0 = \sqrt{\frac{T_r}{M_q}}",
            r"q_0 = \frac{T_r}{\Delta S}, \quad q_c = \frac{T_r}{\Delta S \sin^2 \theta_c}",
        ],
    },
    "mechanical/K-7108": {
        "group": "crane-loads",
        "slug": "k-7108-drive-wheel-slip",
        "featured_case": "K-7108-V2",
        "guidance": (
            "Use this if crane wheels spin when the crane starts or slide when it brakes. The least loaded "
            "wheel decides, so check the crane without load and with the trolley at the far end. If the "
            "result is poor, drive more wheels, use a longer starting time, or limit the torque. Sliding "
            "wheels get flat spots and wear the rail."
        ),
        "formulas_latex": [
            r"F = m a + F_r + F_w, \quad a_{max} = \frac{F_{max} - F_r - F_w}{m} \quad \text{(starting)}",
            r"F = m a - F_r - F_w, \quad a_{max} = \frac{F_{max} + F_r + F_w}{m} \quad \text{(braking)}",
            r"F_{max} = \mu z \min P_i \quad \text{(separate)}, \quad F_{max} = \mu \sum P_i \quad \text{(shared)}",
            r"\nu_S = \frac{F_{max}}{F}, \quad \mu_{req} = \frac{F}{z \min P_i} \ \text{or} \ \frac{F}{\sum P_i}, \quad \nu_A = \frac{\mu \sum P_i}{F}",
            r"t = \frac{v}{a_{max}}",
        ],
    },
    "mechanical/K-7202": {
        "group": "crane-stability",
        "slug": "k-7202-support-load-table",
        "featured_case": "K-7202-V1",
        "guidance": (
            "Use this to hand over crane loads to the engineer of the foundation or the building. Put every "
            "load case in its own row: crane at work, crane in a storm, and crane during erection. The page "
            "picks the largest and the least corner load and tells you which case gives them. The case with "
            "the least weight and the most wind usually decides about lifting and sliding."
        ),
        "formulas_latex": [
            r"\Delta R_i = \gamma_i \left( \frac{|M_a|}{2 a} + \frac{|M_b|}{2 b} \right)",
            r"R_1 = \max_i \left( \frac{\gamma_i V_i}{4} + \Delta R_i \right), \quad R_2 = \min_i \left( \frac{\gamma_i V_i}{4} - \Delta R_i \right)",
            r"H = \max_i \gamma_i \sqrt{H_a^2 + H_b^2}, \quad \mu = \max_i \frac{\sqrt{H_a^2 + H_b^2}}{V_i}",
            r"G_b = 4 \max(0, -R_2)",
        ],
    },
    "mechanical/K-7204": {
        "group": "crane-stability",
        "slug": "k-7204-rail-elastic-bed",
        "featured_case": "K-7204-V2",
        "guidance": (
            "Use this for a crane rail on the ground, on sleepers, on ballast or on a concrete beam with a "
            "soft pad. Two wheels close together press the same place, so enter all wheels of one leg. A "
            "stiffer rail spreads the load over a longer piece and lowers the pressure below it. Check both a "
            "soft and a hard bed, because the ground changes with the weather."
        ),
        "formulas_latex": [
            r"L_e = \left( \frac{4 E I}{k} \right)^{1/4}, \quad s_i = \frac{|x - x_i|}{L_e}",
            r"w(x) = \sum \frac{P_i}{2 k L_e} e^{-s_i} (\cos s_i + \sin s_i)",
            r"M(x) = \sum \frac{P_i L_e}{4} e^{-s_i} (\cos s_i - \sin s_i)",
            r"p_l = k w, \quad p = \frac{k w}{b}, \quad S = k w t",
            r"\sigma = \frac{\max(M_1, |M_2|)}{W}",
        ],
    },
    "mechanical/K-7208": {
        "group": "crane-stability",
        "slug": "k-7208-rail-line-load",
        "featured_case": "K-7208-V1",
        "guidance": (
            "Use this if a quay or a rail beam is rated in load per metre and you have the wheel loads of a "
            "crane. Take the depth down to the level that the rating is for, for example the bottom of the "
            "rail beam. More wheels or a wider spacing lower the load per metre. The peak value shows how "
            "uneven the load still is at that depth."
        ),
        "formulas_latex": [
            r"b = c + 2 h \tan \alpha, \quad L = (n - 1) s + b, \quad q = \frac{n P}{L}",
            r"k = 1 \ (b \le s), \quad k = \min \left( n, \left\lceil \frac{b}{s} \right\rceil \right) \ (b > s), \quad q_{max} = \frac{k P}{b}",
            r"q_m = \frac{n P}{\max(a, L)}",
            r"\eta = \frac{q}{q_a}, \quad P_a = \frac{q_a L}{n}",
        ],
    },
    "mechanical/K-8001": {
        "group": "crane-stability",
        "slug": "k-8001-slewing-ring-loads",
        "featured_case": "K-8001-V2",
        "guidance": (
            "Use this before you choose a slewing ring. The makers give a curve of tilting moment over axial "
            "load, and every load case must lie below it. A counterweight that makes the moment without load "
            "about as large as with load, but in the other direction, gives the smallest ring. Check the "
            "bolts on their own page."
        ),
        "formulas_latex": [
            r"S = m_u x_u + m_b x_b - m_c x_c",
            r"V_0 = (m_u + m_b + m_c) g, \quad M_0 = S g",
            r"\begin{aligned} V &= V_0 + \varphi m_Q g, \quad M_s = g (S + \varphi m_Q R) \\ |M| &= |M_s| + W h_W + F_h h_t \end{aligned}",
            r"H = W + F_h, \quad e = \frac{|M|}{V}",
            r"V_t = V_0 + k_t m_Q g, \quad M_{te} = g (S + k_t m_Q R)",
            r"M_{max} = \max(|M|, |M_0|, |M_{te}|)",
        ],
    },
    "mechanical/K-8006": {
        "group": "crane-stability",
        "slug": "k-8006-center-pivot-turntable",
        "featured_case": "K-8006-V1",
        "guidance": (
            "Use this for older cranes and excavators whose upper part turns on rollers instead of a slewing "
            "ring. In normal work the rollers should carry everything, and the pivot only keeps the upper "
            "part in the middle. If hook rollers or the pivot have to pull often, watch them for wear and "
            "cracks. Ballast at the rear lowers the forward moment."
        ),
        "formulas_latex": [
            r"M_1 = V a, \quad \nu_K = \frac{M_1}{M}, \quad G_m = \frac{\nu M}{a} - V",
            r"M \le M_1: \quad R_v = \frac{V b + M}{a + b}, \quad R_h = V - R_v, \quad Z = 0",
            r"M > M_1: \quad Z = \frac{M - V a}{a + c}, \quad R_v = V + Z, \quad R_h = 0",
            r"P = \frac{R_v}{n}",
            r"\sigma_z = \frac{4 Z}{\pi d^2}, \quad \tau = \frac{4 H}{\pi d^2}, \quad \sigma_v = \sqrt{\sigma_z^2 + 3 \tau^2}",
        ],
    },
    "mechanical/K-8101": {
        "group": "crane-girders",
        "slug": "k-8101-crane-walkway",
        "featured_case": "K-8101-V2",
        "guidance": (
            "Use this for platforms, walkways and hand rails on a crane. The load stands for one person with "
            "tools or parts, and it can stand anywhere, so check the weakest beam. Many countries ask for "
            "larger loads in their work safety rules. Look there first and enter those values, since the "
            "crane standard gives only the least load."
        ),
        "formulas_latex": [
            r"P = 300 \text{ or } 150 \text{ kg} \cdot g, \quad F_H = 30 \text{ kg} \cdot g",
            r"M = \frac{P l}{4} + \frac{q l^2}{8}, \quad \sigma = \frac{M}{W}, \quad V = P + \frac{q l}{2}",
            r"f = \frac{P l^3}{48 E I} + \frac{5 q l^4}{384 E I}",
            r"M_p = F_H h_p, \quad \sigma_p = \frac{M_p}{W_p}",
            r"M_r = \frac{F_H s_p}{4}, \quad \sigma_r = \frac{M_r}{W_r}",
        ],
    },
    "mechanical/K-8104": {
        "group": "crane-girders",
        "slug": "k-8104-festoon-cable-rail",
        "featured_case": "K-8104-V1",
        "guidance": (
            "Use this to order the cables and to choose the rail of a festoon system. More loops hang less "
            "deep but need more room to park. More spare length lowers the pull on the stretched cable but "
            "makes the loops deeper. The rail bends the most where all cable trolleys stand close together, "
            "which is at the parking end. Put the hangers closer there."
        ),
        "formulas_latex": [
            r"d = w + \frac{s}{n}, \quad L_1 = d (1 + k), \quad L = n L_1, \quad L_p = n w",
            r"L_1 = 2 c \sinh \frac{d}{2 c}, \quad f = c \left( \cosh \frac{d}{2 c} - 1 \right)",
            r"H = m_c g c, \quad S = m_c g (c + f)",
            r"L_1 = 2 c_p \sinh \frac{w}{2 c_p}, \quad h = c_p \left( \cosh \frac{w}{2 c_p} - 1 \right)",
            r"F = (m_c L_1 + m_t) g",
            r"M = \max M_x(F, F, \dots) + \frac{m_r g a^2}{8}, \quad \sigma = \frac{M}{W}",
            r"R = \sum F \left( 1 - \frac{x_i}{a} \right) + m_r g a, \quad x_i < a",
        ],
    },
    "mechanical/K-8105": {
        "group": "crane-members",
        "slug": "k-8105-drum-support-loads",
        "featured_case": "K-8105-V1",
        "guidance": (
            "Use this for the bearing blocks and brackets of a hoist drum. With one rope the load wanders "
            "from one support to the other, so each support must carry almost the full pull. With two ropes "
            "both supports always carry one full pull each. A rope that leaves the drum at an angle pushes "
            "the support sideways, and a tall support then bends at its foot."
        ),
        "formulas_latex": [
            r"S_l = S \left( 1 - \frac{x}{l} \right), \quad S_r = \frac{S x}{l} \quad \text{(one rope)}",
            r"S_l = S_r = S \quad \text{(two ropes)}",
            r"\begin{aligned} S_m &= \max(S_l, S_r), \quad R = \sqrt{V^2 + H^2} \\ V &= S_m \cos \delta + \frac{m_d g}{2}, \quad H = S_m \sin \delta \end{aligned}",
            r"M_d = \max \frac{S x (l - x)}{l} \ \text{(one)}, \quad M_d = \max S \min(x, l - x) \ \text{(two)}",
            r"T = \frac{z S D}{2}",
            r"M_f = H h, \quad \sigma = \frac{V}{A} + \frac{M_f}{W}, \quad e = \frac{M_f}{V}",
        ],
    },
    "mechanical/K-8106": {
        "group": "crane-members",
        "slug": "k-8106-hook-block-crosshead",
        "featured_case": "K-8106-V1",
        "guidance": (
            "Use this for the lower part of a hook block, where the hook turns on a bearing and its crosshead "
            "tilts in two side plates. The crosshead is weakest beside the hole for the hook shank. Put the "
            "side plates close to the crosshead, because a short lever keeps the pins small. The plates "
            "usually need a doubler around the pin."
        ),
        "formulas_latex": [
            r"F = \varphi m_Q g, \quad M = \frac{F}{2} \left( \frac{l}{2} - \frac{d_m}{\pi} \right)",
            r"\sigma_1 = \frac{6 M}{(b - d_o) h^2}",
            r"\sigma_2 = \frac{16 F c}{\pi d^3}, \quad \tau_2 = \frac{2 F}{\pi d^2}, \quad \sigma_v = \sqrt{\sigma_2^2 + 3 \tau_2^2}",
            r"p = \frac{F}{2 d t}, \quad \sigma_3 = \frac{F}{2 (B - d) t}, \quad \tau_3 = \frac{F}{4 (e - d / 2) t}",
        ],
    },
    "mechanical/K-8107": {
        "group": "crane-members",
        "slug": "k-8107-container-spreader",
        "featured_case": "K-8107-V1",
        "guidance": (
            "Use this for spreaders that lift containers by their corner castings. Cargo in a container is "
            "seldom in the middle, so give an offset along and across. Compare the largest lock force with "
            "the force on one diagonal, because a stiff container on an uneven stack can hang on two locks "
            "for a moment. The arms bend most where they leave the middle frame."
        ),
        "formulas_latex": [
            r"F = \varphi m_C g",
            r"\begin{aligned} P_1 &= \frac{k F}{4} \left( 1 + \frac{2 e_x}{L} + \frac{2 e_y}{B} \right) \\ P_4 &= \frac{F}{4} \left( 1 - \frac{2 e_x}{L} - \frac{2 e_y}{B} \right), \quad P_2 = \frac{F}{2} \end{aligned}",
            r"R = \frac{F}{2} \left( 1 + \frac{2 e_x}{L} \right), \quad j = \frac{L - c}{2}, \quad M = R j + \frac{m_a g j}{2}",
            r"\sigma_1 = \frac{4 P_1}{\pi d^2}, \quad p = \frac{P_1}{A_k}, \quad \sigma_2 = \frac{M}{W}, \quad \eta = \frac{P_1}{P_a}",
        ],
    },
    "mechanical/K-8108": {
        "group": "crane-members",
        "slug": "k-8108-magnet-lifting-beam",
        "featured_case": "K-8108-V1",
        "guidance": (
            "Use this for beams that carry steel plates, pipes or bundles with two or more magnets, and also "
            "for beams with clamps or vacuum pads. Place the slings so that the moments between them and at "
            "the ends are about equal, which keeps the beam light. If the centre of mass is not below the "
            "hook, the beam tilts until it is. Low slings push the beam together and tilt it more, so a high "
            "hook point helps."
        ),
        "formulas_latex": [
            r"P_i = (m_i + q_i) g, \quad G = m_b g + \sum P_i, \quad x_G = \frac{\sum P_i x_i}{G}",
            r"V_r = \frac{G (x_G + s/2)}{s}, \quad V_l = G - V_r",
            r"N = \frac{s \max(V_l, V_r)}{2 h}, \quad S = \sqrt{\max(V_l, V_r)^2 + N^2}, \quad \tan \varepsilon = \frac{x_G}{h}",
            r"\begin{aligned} M(x) = {} & V_l \left\langle x + \frac{s}{2} \right\rangle + V_r \left\langle x - \frac{s}{2} \right\rangle \\ & - \sum P_i \langle x - x_i \rangle - \frac{m_b g (x + L/2)^2}{2 L} \end{aligned}",
            r"M_1 = \max M(x), \quad M_2 = \max [-M(x)]",
            r"\sigma = \frac{\max(M_1, M_2)}{W} + \frac{N}{A}",
            r"\nu = \min \frac{F_i}{q_i g}, \quad \nu_1 = \frac{\sum F_i - \max F_i}{g \sum q_i}",
        ],
    },
    "mechanical/K-8109": {
        "group": "crane-girders",
        "slug": "k-8109-box-pressure-water",
        "featured_case": "K-8109-V1",
        "guidance": (
            "Use this to decide if a closed box girder needs a vent or a drain hole. Sun and night change the "
            "air pressure in an airtight box, and thin plates bend with it. A small hole is enough to let the "
            "air pass. Water often gets in through bolt holes and bad welds. A little of it over the whole "
            "length already weighs a lot, so look into the box if an old crane sags more than before."
        ),
        "formulas_latex": [
            r"p_2 = p_1 \frac{t_2 + 273.15}{t_1 + 273.15}, \quad \Delta p = p_2 - p_o",
            r"\sigma = \frac{|\Delta p| b^2}{2 t^2}, \quad f = \frac{|\Delta p| b^4 (1 - 0.3^2)}{32 E t^3}",
            r"q_w = \rho_w g h B, \quad p_w = \rho_w g h",
            r"m_w = \frac{q_w l_w}{g}, \quad M = \frac{q_w l_w (2 l - l_w)}{8}",
            r"Q = \frac{V r}{t_2 + 273.15}",
            r"A = \frac{Q}{C_d \sqrt{2 \Delta p_v / \rho}}, \quad d = \sqrt{\frac{4 A}{\pi}}",
        ],
    },
    "mechanical/K-8201": {
        "group": "crane-stability",
        "slug": "k-8201-crane-test-loads",
        "featured_case": "K-8201-V1",
        "guidance": (
            "Use this to order the weights for the acceptance test of a crane. For a mobile crane the rated "
            "load already includes hook block and slings, so the weights on the hook are lighter than the "
            "test load. The stability test adds a tenth of the jib weight at the head, because the jib also "
            "pulls the crane over. Do the static test first, close to the ground, and look for cracks and "
            "dents afterward."
        ),
        "formulas_latex": [
            r"T_1 = k_1 P, \quad T_2 = k_2 P",
            r"F = \frac{m G + G_f (j + n)}{j + k}",
            r"T_3 = 1.25 P + 0.1 F",
            r"A_i = T_i - m_h, \quad \kappa = \frac{T_3}{P}",
        ],
    },
    "mechanical/K-8203": {
        "group": "crane-members",
        "slug": "k-8203-boom-strain-test",
        "featured_case": "K-8203-V1",
        "guidance": (
            "Use this to turn the strain readings of a load test into a pass or fail for each place on the "
            "boom. Take a reading with no load on the structure, one with dead load and one with the test "
            "load. Choose the class with care, since a small peak at a hole may carry far more than a wide "
            "plate. For a chord, put all gauges around one section into one run, so that the mean and the "
            "bending separate."
        ),
        "formulas_latex": [
            r"S_1 = E \varepsilon_1, \quad S_2 = E \varepsilon_2, \quad S_r = S_1 \ \text{or} \ S_1 + S_2 \ \text{(the larger)}",
            r"n = \frac{S_y}{|S_r|}, \quad n_0 = 1.5 \ \text{(class I)}, \ 1.1 \ \text{(class II)}",
            r"n = \frac{1}{\frac{S_{ra}}{S_{cr}} + \frac{S_{rm} - S_{ra}}{S_y}}, \quad n_0 = 1.6 \ \text{(class III)}",
            r"S_p = S_y - S_{RC}, \quad S_e = \frac{\pi^2 E}{\lambda^2}",
            r"\begin{aligned} S_{cr} &= S_e \ (S_e \le S_p) \\ S_{cr} &= S_y - \frac{S_p (S_y - S_p)}{S_e} \ (S_e > S_p) \end{aligned}",
            r"\Delta \varepsilon_{max} = \frac{0.03 S_y}{E}, \quad \eta = \frac{n_0}{n}",
        ],
    },
    "mechanical/K-8204": {
        "group": "crane-members",
        "slug": "k-8204-strain-gauge-stress",
        "featured_case": "K-8204-V1",
        "guidance": (
            "Use this to turn the readings of a load test into stresses. One gauge is enough on a slender bar "
            "or a chord, if it lies along the bar. Use a rosette where the direction of the stress is not "
            "known, for example on webs and near corners. Gauges that were set to zero on the finished crane "
            "do not see the stress from its own weight, so add that part."
        ),
        "formulas_latex": [
            r"\sigma_1 = E \varepsilon_a, \quad \sigma_t = |\sigma_1 + \sigma_0| \quad \text{(single gauge)}",
            r"m = \frac{\varepsilon_a + \varepsilon_c}{2}, \quad p = \frac{\varepsilon_a - \varepsilon_c}{2}, \quad q = \varepsilon_b - m \quad (0^\circ, 45^\circ, 90^\circ)",
            r"m = \frac{\varepsilon_a + \varepsilon_b + \varepsilon_c}{3}, \quad p = \varepsilon_a - m, \quad q = \frac{\varepsilon_b - \varepsilon_c}{\sqrt{3}} \quad (0^\circ, 60^\circ, 120^\circ)",
            r"\varepsilon_{1,2} = m \pm \sqrt{p^2 + q^2}, \quad \tan 2 \theta = \frac{q}{p}",
            r"\sigma_1 = \frac{E (\varepsilon_1 + \nu \varepsilon_2)}{1 - \nu^2}, \quad \sigma_2 = \frac{E (\varepsilon_2 + \nu \varepsilon_1)}{1 - \nu^2}, \quad \tau = \frac{\sigma_1 - \sigma_2}{2}",
            r"\sigma_v = \sqrt{\sigma_1^2 - \sigma_1 \sigma_2 + \sigma_2^2}, \quad n_1 = \frac{R_e}{\sigma_v} \ \text{or} \ \frac{R_e}{\sigma_t}",
        ],
    },
    "mechanical/K-8205": {
        "group": "crane-stability",
        "slug": "k-8205-mobile-crane-tipping-curve",
        "featured_case": "K-8205-V1",
        "guidance": (
            "Use this to turn a few tipping tests into a curve for all radii. Each test gives one load and "
            "the radius at which the crane is just in balance. Spread the tests over the whole range of "
            "radii, because the curve is not reliable outside them. One point far from the curve often means "
            "a wrong radius or a crane that was not level, so repeat that test before you use the result."
        ),
        "formulas_latex": [
            r"r = a + \frac{M}{Q + m_J}",
            r"u_i = \frac{1}{Q_i + m_J}, \quad M = \frac{\sum (u_i - \bar{u})(r_i - \bar{r})}{\sum (u_i - \bar{u})^2}, \quad a = \bar{r} - M \bar{u}",
            r"Q_t = \frac{M}{r - a} - m_J, \quad Q_r = k Q_t",
            r"\delta = \max \left| \frac{a + M u_i}{r_i} - 1 \right|",
        ],
    },
    "mechanical/K-8206": {
        "group": "crane-stability",
        "slug": "k-8206-hoist-used-life",
        "featured_case": "K-8206-V3",
        "guidance": (
            "Use this for electric hoists that have been in service for years. Add one row for each period "
            "with its running hours and load spectrum. The poorer the record, the higher the factor, so a "
            "simple counter on the hoist pays off. When the hours are used up the hoist is not scrap, but it "
            "needs an assessment and usually a general overhaul before more use."
        ),
        "formulas_latex": [
            r"D = 100, 200, 400, 800, 1600, 3200, 6300, 12500 \ \text{h (M1 to M8)}",
            r"F_i = 1, \ 1.2, \ 1.4, \ 1.5",
            r"S_0 = \sum K_i t_i, \quad S = \sum F_i K_i t_i, \quad \kappa = \frac{S}{D}",
            r"D_r = \max(D - S, 0), \quad Y = \frac{D_r}{F_a K_a t_a}",
        ],
    },
    "mechanical/K-8208": {
        "group": "crane-girders",
        "slug": "k-8208-heat-straightening-girder",
        "featured_case": "K-8208-V1",
        "guidance": (
            "Use this to plan the repair of an old bridge crane whose girder hangs through. Measure the sag "
            "without load and without the trolley. Heat one strip near midspan first and measure how much the "
            "girder lifts. This gives the real shortening, and the page then tells you how many strips you "
            "need. Strips near midspan lift more than strips near the ends."
        ),
        "formulas_latex": [
            r"\Delta = s + c_w, \quad \zeta = \frac{s}{l}",
            r"\varphi = \frac{w}{h}, \quad x_i = \frac{l}{2} + \left( i - \frac{n + 1}{2} \right) p",
            r"u_x = \varphi \sum \frac{\min(x_i, x) [l - \max(x_i, x)]}{l}",
            r"u = u_x(l / 2), \quad c = u - s",
            r"w_n = \frac{2 \Delta h}{\sum \min(x_i, l - x_i)}",
            r"n_n: \; \text{smallest } n \text{ with } u(n) \ge \Delta",
        ],
    },
    "mechanical/K-8209": {
        "group": "crane-girders",
        "slug": "k-8209-crane-girder-strengthening",
        "featured_case": "K-8209-V2",
        "guidance": (
            "Use this when a crane girder gets extra plates for a larger load. The old steel keeps the stress "
            "it had while the plates were welded on, and the plates only share what comes later. So lift or "
            "prop the girder first to gain more. Check the ends of the plates for fatigue, since they are "
            "often the new weak point."
        ),
        "formulas_latex": [
            r"A_1 = A + \sum A_p, \quad e_1 = \frac{A e_u + \sum A_p y_p}{A_1}",
            r"I_1 = I + A (e_u - e_1)^2 + \sum \left[ I_p + A_p (y_p - e_1)^2 \right]",
            r"\sigma(y) = \frac{M_0 (e_u - y)}{I} + \frac{M_1 (e_1 - y)}{I_1}",
            r"\sigma_p(y) = \frac{M_1 (e_1 - y)}{I_1}",
            r"q = \frac{V_1 A_p |y_p - e_1|}{I_1}",
            r"r = 1 - \frac{\sigma}{\sigma_0}, \quad \sigma_0 = \frac{(M_0 + M_1)(e_u - y)}{I}",
        ],
    },
    "mechanical/K-8210": {
        "group": "crane-girders",
        "slug": "k-8210-corroded-crane-girder",
        "featured_case": "K-8210-V1",
        "guidance": (
            "Use this after you have measured the plates of an old crane girder with an ultrasonic gauge. "
            "Clean the rust off first and measure at several places. The limit of 10 % looks at the plate, "
            "and the stress check looks at the whole girder, so do both. If only one flange is thin, a welded "
            "cover plate can bring the girder back."
        ),
        "formulas_latex": [
            r"\kappa_1 = \frac{c_1}{t_1}, \quad \kappa_2 = \frac{c_2}{t_2}, \quad \kappa_w = \frac{c_w}{t_w}, \quad \kappa = \max(\kappa_1, \kappa_2, \kappa_w)",
            r"t_i' = t_i - c_i, \quad A = b (t_1' + t_2') + n t_w' h_w",
            r"y_c = \frac{b t_1' (h_w + t_1'/2) - b t_2'^2/2 + n t_w' h_w^2/2}{A}",
            r"\begin{aligned} I = {} & \frac{b (t_1'^3 + t_2'^3)}{12} + \frac{n t_w' h_w^3}{12} + b t_1' \left( h_w + \frac{t_1'}{2} - y_c \right)^2 \\ & + b t_2' \left( y_c + \frac{t_2'}{2} \right)^2 + n t_w' h_w \left( \frac{h_w}{2} - y_c \right)^2 \end{aligned}",
            r"\sigma_1 = \frac{M (h_w + t_1' - y_c)}{I}, \quad \sigma_2 = \frac{M (y_c + t_2')}{I}, \quad \tau = \frac{Q}{n t_w' h_w}",
            r"\eta = \frac{\max(\sigma_1, \sigma_2)}{\sigma_a}, \quad M_r = \frac{M}{\eta}, \quad \Delta\sigma = \frac{\max(\sigma_1, \sigma_2)}{\sigma_0} - 1",
            r"Y = Y_0 \max \left( \frac{\kappa_0}{\kappa} - 1, 0 \right)",
        ],
    },
}

# Symbols that the automatic conversion does not set well.
CRANE_SYMBOLS = {
    "A_1i": r"A_{1i}",
    "A_2i": r"A_{2i}",
    "A_df": r"A_{df}",
    "A_pf": r"A_{pf}",
    "A_req": r"A_{req}",
    "B_max": r"B_{max}",
    "B_min": r"B_{min}",
    "B_req": r"B_{req}",
    "C_1i": r"C_{1i}",
    "C_2i": r"C_{2i}",
    "C_max": r"C_{max}",
    "D·v_s": r"D v_s",
    "F_10": r"F_{10}",
    "F_1max": r"F_{1max}",
    "F_20": r"F_{20}",
    "F_2max": r"F_{2max}",
    "F_Bd": r"F_{Bd}",
    "F_b1": r"F_{b1}",
    "F_b2": r"F_{b2}",
    "F_max": r"F_{max}",
    "F_min": r"F_{min}",
    "F_t2": r"F_{t2}",
    "F_ta": r"F_{ta}",
    "F_va": r"F_{va}",
    "F_μ": r"F_{\mu}",
    "H_max": r"H_{max}",
    "H_min": r"H_{min}",
    "H_μ": r"H_{\mu}",
    "I_max": r"I_{max}",
    "I_req": r"I_{req}",
    "I_xy": r"I_{xy}",
    "K_pn": r"K_{pn}",
    "K_σ": r"K_{\sigma}",
    "K_τ": r"K_{\tau}",
    "L_req": r"L_{req}",
    "M_1s": r"M_{1s}",
    "M_Ch": r"M_{Ch}",
    "M_D1": r"M_{D1}",
    "M_D2": r"M_{D2}",
    "M_II": r"M_{II}",
    "M_Ia": r"M_{Ia}",
    "M_Ib": r"M_{Ib}",
    "M_Ph": r"M_{Ph}",
    "M_max": r"M_{max}",
    "M_opt": r"M_{opt}",
    "M_te": r"M_{te}",
    "M_w1": r"M_{w1}",
    "M_w2": r"M_{w2}",
    "N_cr": r"N_{cr}",
    "N_max": r"N_{max}",
    "N_req": r"N_{req}",
    "P_FL": r"P_{FL}",
    "P_FR": r"P_{FR}",
    "P_RL": r"P_{RL}",
    "P_RR": r"P_{RR}",
    "P_max": r"P_{max}",
    "P_min": r"P_{min}",
    "R_1s": r"R_{1s}",
    "R_2s": r"R_{2s}",
    "R_FL": r"R_{FL}",
    "R_FR": r"R_{FR}",
    "R_LF": r"R_{LF}",
    "R_LR": r"R_{LR}",
    "R_Lf": r"R_{Lf}",
    "R_RF": r"R_{RF}",
    "R_RL": r"R_{RL}",
    "R_RR": r"R_{RR}",
    "R_Rf": r"R_{Rf}",
    "R_eH": r"R_{eH}",
    "R_h0": r"R_{h0}",
    "R_max": r"R_{max}",
    "R_min": r"R_{min}",
    "R_n1": r"R_{n1}",
    "R_v0": r"R_{v0}",
    "S_RC": r"S_{RC}",
    "S_X0": r"S_{X0}",
    "S_Y0": r"S_{Y0}",
    "S_Z0": r"S_{Z0}",
    "S_cr": r"S_{cr}",
    "S_max": r"S_{max}",
    "S_min": r"S_{min}",
    "S_ra": r"S_{ra}",
    "S_req": r"S_{req}",
    "S_rm": r"S_{rm}",
    "T_10": r"T_{10}",
    "T_1e": r"T_{1e}",
    "T_20": r"T_{20}",
    "T_2e": r"T_{2e}",
    "U_max": r"U_{max}",
    "V_Ah": r"V_{Ah}",
    "V_Bh": r"V_{Bh}",
    "V_max": r"V_{max}",
    "V_min": r"V_{min}",
    "a/b": r"a / b",
    "a_all": r"a_{all}",
    "a_eq": r"a_{eq}",
    "a_max": r"a_{max}",
    "b/c": r"b / c",
    "c_x1": r"c_{x1}",
    "c_x3": r"c_{x3}",
    "d_min": r"d_{min}",
    "f_all": r"f_{all}",
    "f_min": r"f_{min}",
    "h_w/t": r"h_w / t",
    "k_θ": r"k_{\theta}",
    "l/a": r"l / a",
    "l/b": r"l / b",
    "l/h": r"l / h",
    "l/δ": r"l / \delta",
    "m_max": r"m_{max}",
    "m_min": r"m_{min}",
    "m_opt": r"m_{opt}",
    "m_st": r"m_{st}",
    "m_tip": r"m_{tip}",
    "n_req": r"n_{req}",
    "p_max": r"p_{max}",
    "p_min": r"p_{min}",
    "q_10": r"q_{10}",
    "q_all": r"q_{all}",
    "q_max": r"q_{max}",
    "r_max": r"r_{max}",
    "s_lim": r"s_{lim}",
    "s_min": r"s_{min}",
    "s_req": r"s_{req}",
    "t_min": r"t_{min}",
    "t_req": r"t_{req}",
    "v_10": r"v_{10}",
    "v_max": r"v_{max}",
    "v_mp": r"v_{mp}",
    "v_p10": r"v_{p10}",
    "w_max": r"w_{max}",
    "w_min": r"w_{min}",
    "x_max": r"x_{max}",
    "x_min": r"x_{min}",
    "z_GM": r"z_{GM}",
    "Δ": r"\Delta",
    "ΔB": r"\Delta B",
    "ΔF": r"\Delta F",
    "ΔH": r"\Delta H",
    "ΔL": r"\Delta L",
    "ΔM": r"\Delta M",
    "ΔR": r"\Delta R",
    "ΔS": r"\Delta S",
    "ΔT": r"\Delta T",
    "ΔV": r"\Delta V",
    "ΔV_1": r"\Delta V_1",
    "ΔV_2": r"\Delta V_2",
    "Δ_0": r"\Delta_0",
    "Δ_V": r"\Delta_V",
    "Δh": r"\Delta h",
    "Δm": r"\Delta m",
    "Δp": r"\Delta p",
    "Δp_v": r"\Delta p_v",
    "Δt": r"\Delta t",
    "Δv": r"\Delta v",
    "Δw": r"\Delta w",
    "Δx": r"\Delta x",
    "Δy": r"\Delta y",
    "Δz": r"\Delta z",
    "Δε": r"\Delta \varepsilon",
    "Δε_max": r"\Delta \varepsilon_{max}",
    "Δσ": r"\Delta \sigma",
    "Δσ_C": r"\Delta \sigma_C",
    "Δσ_E2": r"\Delta \sigma_{E2}",
    "Δσ_a": r"\Delta \sigma_a",
    "Δσ_e": r"\Delta \sigma_e",
    "Δσ_i": r"\Delta \sigma_i",
    "Δσ_max": r"\Delta \sigma_{max}",
    "Δτ": r"\Delta \tau",
    "Δτ_a": r"\Delta \tau_a",
    "α": r"\alpha",
    "α_1": r"\alpha_1",
    "α_2": r"\alpha_2",
    "α_CX": r"\alpha_{CX}",
    "α_CZ": r"\alpha_{CZ}",
    "α_GX": r"\alpha_{GX}",
    "α_GZ": r"\alpha_{GZ}",
    "α_T": r"\alpha_T",
    "α_f": r"\alpha_f",
    "β": r"\beta",
    "β_l": r"\beta_l",
    "β_m": r"\beta_m",
    "β_max": r"\beta_{max}",
    "β_r": r"\beta_r",
    "γ": r"\gamma",
    "γ_0": r"\gamma_0",
    "γ_1": r"\gamma_1",
    "γ_g": r"\gamma_g",
    "γ_i": r"\gamma_i",
    "γ_k": r"\gamma_k",
    "γ_w": r"\gamma_w",
    "δ": r"\delta",
    "δ_0": r"\delta_0",
    "δ_1": r"\delta_1",
    "δ_2": r"\delta_2",
    "δ_G": r"\delta_G",
    "δ_P": r"\delta_P",
    "δ_Q": r"\delta_Q",
    "δ_all": r"\delta_{all}",
    "δ_g": r"\delta_g",
    "δ_j": r"\delta_j",
    "δ_t": r"\delta_t",
    "δ_w": r"\delta_w",
    "δ_x": r"\delta_x",
    "ε": r"\varepsilon",
    "ε_1": r"\varepsilon_1",
    "ε_2": r"\varepsilon_2",
    "ε_a": r"\varepsilon_a",
    "ε_b": r"\varepsilon_b",
    "ε_c": r"\varepsilon_c",
    "ζ": r"\zeta",
    "ζ_1": r"\zeta_1",
    "η": r"\eta",
    "η_1": r"\eta_1",
    "η_2": r"\eta_2",
    "η_3": r"\eta_3",
    "η_4": r"\eta_4",
    "η_5": r"\eta_5",
    "η_a": r"\eta_a",
    "η_c": r"\eta_c",
    "η_p": r"\eta_p",
    "η_q": r"\eta_q",
    "η_s": r"\eta_s",
    "η_u": r"\eta_u",
    "η_w": r"\eta_w",
    "η_σ": r"\eta_{\sigma}",
    "η_τ": r"\eta_{\tau}",
    "θ": r"\theta",
    "θ'": r"\theta '",
    "θ_0": r"\theta_0",
    "θ_1": r"\theta_1",
    "θ_2": r"\theta_2",
    "θ_A": r"\theta_A",
    "θ_B": r"\theta_B",
    "θ_b": r"\theta_b",
    "θ_c": r"\theta_c",
    "θ_l": r"\theta_l",
    "θ_min": r"\theta_{min}",
    "θ_w": r"\theta_w",
    "κ": r"\kappa",
    "κ_0": r"\kappa_0",
    "κ_1": r"\kappa_1",
    "κ_2": r"\kappa_2",
    "κ_w": r"\kappa_w",
    "λ": r"\lambda",
    "λ_1": r"\lambda_1",
    "λ_2": r"\lambda_2",
    "λ_a": r"\lambda_a",
    "λ_c": r"\lambda_c",
    "λ_e": r"\lambda_e",
    "λ_i": r"\lambda_i",
    "λ_max": r"\lambda_{max}",
    "λ_min": r"\lambda_{min}",
    "λ_r": r"\lambda_r",
    "λ_w": r"\lambda_w",
    "λ_y": r"\lambda_y",
    "λ_ye": r"\lambda_{ye}",
    "λ_z": r"\lambda_z",
    "λ_ze": r"\lambda_{ze}",
    "μ": r"\mu",
    "μ_0": r"\mu_0",
    "μ_1": r"\mu_1",
    "μ_2": r"\mu_2",
    "μ_c": r"\mu_c",
    "μ_req": r"\mu_{req}",
    "ν": r"\nu",
    "ν_0": r"\nu_0",
    "ν_1": r"\nu_1",
    "ν_2": r"\nu_2",
    "ν_3": r"\nu_3",
    "ν_4": r"\nu_4",
    "ν_A": r"\nu_A",
    "ν_B": r"\nu_B",
    "ν_H": r"\nu_H",
    "ν_K": r"\nu_K",
    "ν_S": r"\nu_S",
    "ν_V": r"\nu_V",
    "ν_b": r"\nu_b",
    "ν_f": r"\nu_f",
    "ν_g": r"\nu_g",
    "ν_i": r"\nu_i",
    "ν_p": r"\nu_p",
    "ν_r": r"\nu_r",
    "ν_s": r"\nu_s",
    "ν_v": r"\nu_v",
    "ξ": r"\xi",
    "ξ_1": r"\xi_1",
    "ρ": r"\rho",
    "ρ_1": r"\rho_1",
    "ρ_2": r"\rho_2",
    "ρ_w": r"\rho_w",
    "σ": r"\sigma",
    "σ_0": r"\sigma_0",
    "σ_1": r"\sigma_1",
    "σ_1ki": r"\sigma_{1ki}",
    "σ_2": r"\sigma_2",
    "σ_3": r"\sigma_3",
    "σ_4": r"\sigma_4",
    "σ_5": r"\sigma_5",
    "σ_B": r"\sigma_B",
    "σ_C": r"\sigma_C",
    "σ_D": r"\sigma_D",
    "σ_E": r"\sigma_E",
    "σ_G": r"\sigma_G",
    "σ_H": r"\sigma_H",
    "σ_L": r"\sigma_L",
    "σ_N": r"\sigma_N",
    "σ_Q": r"\sigma_Q",
    "σ_R": r"\sigma_R",
    "σ_Rmin": r"\sigma_{Rmin}",
    "σ_S": r"\sigma_S",
    "σ_T": r"\sigma_T",
    "σ_W": r"\sigma_W",
    "σ_a": r"\sigma_a",
    "σ_all": r"\sigma_{all}",
    "σ_b": r"\sigma_b",
    "σ_ba": r"\sigma_{ba}",
    "σ_c": r"\sigma_c",
    "σ_c1": r"\sigma_{c1}",
    "σ_c2": r"\sigma_{c2}",
    "σ_c3": r"\sigma_{c3}",
    "σ_ca": r"\sigma_{ca}",
    "σ_d": r"\sigma_d",
    "σ_f": r"\sigma_f",
    "σ_g": r"\sigma_g",
    "σ_k": r"\sigma_k",
    "σ_l": r"\sigma_l",
    "σ_lim": r"\sigma_{lim}",
    "σ_m": r"\sigma_m",
    "σ_max": r"\sigma_{max}",
    "σ_min": r"\sigma_{min}",
    "σ_n": r"\sigma_n",
    "σ_na": r"\sigma_{na}",
    "σ_o": r"\sigma_o",
    "σ_o0": r"\sigma_{o0}",
    "σ_p": r"\sigma_p",
    "σ_po": r"\sigma_{po}",
    "σ_pu": r"\sigma_{pu}",
    "σ_r": r"\sigma_r",
    "σ_s": r"\sigma_s",
    "σ_sa": r"\sigma_{sa}",
    "σ_t": r"\sigma_t",
    "σ_t1": r"\sigma_{t1}",
    "σ_t2": r"\sigma_{t2}",
    "σ_t3": r"\sigma_{t3}",
    "σ_u": r"\sigma_u",
    "σ_u0": r"\sigma_{u0}",
    "σ_v": r"\sigma_v",
    "σ_vki": r"\sigma_{vki}",
    "σ_wc": r"\sigma_{wc}",
    "σ_wt": r"\sigma_{wt}",
    "σ_x": r"\sigma_x",
    "σ_y": r"\sigma_y",
    "σ_z": r"\sigma_z",
    "σ_ω": r"\sigma_{\omega}",
    "τ": r"\tau",
    "τ_1": r"\tau_1",
    "τ_2": r"\tau_2",
    "τ_3": r"\tau_3",
    "τ_C": r"\tau_C",
    "τ_T": r"\tau_T",
    "τ_a": r"\tau_a",
    "τ_f": r"\tau_f",
    "τ_fa": r"\tau_{fa}",
    "τ_h": r"\tau_h",
    "τ_ki": r"\tau_{ki}",
    "τ_max": r"\tau_{max}",
    "τ_min": r"\tau_{min}",
    "τ_na": r"\tau_{na}",
    "τ_p": r"\tau_p",
    "τ_t": r"\tau_t",
    "τ_v": r"\tau_v",
    "τ_w": r"\tau_w",
    "τ_wa": r"\tau_{wa}",
    "φ": r"\varphi",
    "φ_0": r"\varphi_0",
    "φ_1": r"\varphi_1",
    "φ_1+": r"\varphi_{1+}",
    "φ_1-": r"\varphi_{1-}",
    "φ_2": r"\varphi_2",
    "φ_3": r"\varphi_3",
    "φ_4": r"\varphi_4",
    "φ_4min": r"\varphi_{4min}",
    "φ_5": r"\varphi_5",
    "φ_6": r"\varphi_6",
    "φ_7": r"\varphi_7",
    "φ_f": r"\varphi_f",
    "φ_g": r"\varphi_g",
    "φ_i": r"\varphi_i",
    "φ_k": r"\varphi_k",
    "φ_m": r"\varphi_m",
    "φ_s": r"\varphi_s",
    "φ_w": r"\varphi_w",
    "ψ": r"\psi",
    "ψ_0": r"\psi_0",
    "ψ_1": r"\psi_1",
    "ψ_2": r"\psi_2",
    "ψ_CZ": r"\psi_{CZ}",
    "ω": r"\omega",
}
