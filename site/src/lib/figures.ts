/**
 * Which base drawing each calculation shows, and which symbol goes in each of its label slots.
 * Every label must be a symbol of that calculation's inputs or outputs: the build fails
 * otherwise (see symbolsOf in CalcPage.astro). Calculations without an entry have no figure:
 * a figure is added wherever it helps to see what a symbol measures, not for the sake of having one.
 */
export type FigureName = 'bolted-joint' | 'thread-profile' | 'fillet-section' | 'weld-group' | 'lap-shear' | 'hole-pattern'
  | 'fillet-stress' | 'butt-weld' | 'intermittent-weld' | 'built-up-beam' | 'circular-weld' | 'skewed-fillet' | 'pjp-groove' | 'flare-groove' | 'plug-weld' | 'weld-arc' | 'groove-prep' | 'sn-curve' | 'toe-crack' | 'arc-travel'
  | 'hex-fastener' | 'head-marking' | 'thread-engagement' | 'interaction' | 'block-shear' | 'bolt-group' | 't-stub' | 'bolt-circle' | 'end-plate' | 'power-screw' | 'pipe-section' | 'pipe-run' | 'pipe-transition'
  | 'eccentric-joint' | 'gasket-flange' | 'pipe-bend' | 'pipe-blank' | 'moody-chart'
  | 'pipe-anchors' | 'surge-line' | 'guided-cantilever' | 'expansion-loop' | 'flex-layout'
  | 'pipe-span' | 'insulated-pipe' | 'pump-suction' | 'nozzle' | 'relief-valve'
  | 'i-section' | 'box-section' | 'column-buckling' | 'beam-ltb' | 'alu-haz' | 'alu-plates' | 'alu-plate-stress' | 'alu-channel' | 'alu-load-height' | 'alu-weld-section' | 'alu-ribs' | 'alu-truss-lengths' | 'alu-panel' | 'alu-clip' | 'alu-curve' | 'alu-web-load' | 'alu-sn' | 'alu-hot-strength' | 'alu-fire-heating' | 'alu-fire-section' | 'alu-sheet-screw' | 'alu-stagger' | 'alu-built-up' | 'alu-shear-lag' | 'alu-girder' | 'alu-rib-plate' | 'alu-pin' | 'alu-close-parts' | 'alu-walkway' | 'alu-rib-shear' | 'alu-hollow-deck' | 'alu-corrugated' | 'alu-hybrid-joint' | 'alu-joint-curves' | 'alu-wheel-patch' | 'alu-ladder' | 'alu-grating' | 'alu-hollow-rivet' | 'alu-fire-void' | 'alu-contact' | 'alu-embedded' | 'alu-seam-roof' | 'alu-diaphragm' | 'alu-stepped-shell' | 'alu-cone' | 'alu-vessel-end' | 'alu-bimetal' | 'alu-extrusion' | 'alu-cells' | 'alu-plate-pressure' | 'alu-dome' | 'alu-truss-types' | 'alu-sleeve' | 'alu-thermal-break' | 'alu-form-panel' | 'alu-form-corner' | 'alu-waler' | 'alu-form-stability' | 'alu-shell' | 'alu-mullion' | 'alu-transom' | 'alu-spans' | 'alu-railing' | 'alu-roof-move' | 'alu-folded-flange'
  | 'con-storey-shortening' | 'con-span-bars' | 'con-equivalent-column' | 'con-chord-floor' | 'con-boundary-wall' | 'con-joint-pull' | 'con-standard-hooks' | 'con-tension-area' | 'con-weak-floor' | 'con-fibre-crack' | 'con-fibre-cube' | 'con-load-test' | 'con-old-storey' | 'con-shear-keys' | 'con-sleeve-row' | 'con-tendon-column' | 'con-tendon-joint' | 'con-rocking-joint' | 'con-tower-section' | 'con-warm-wall' | 'con-pipe-rack' | 'con-dome-load' | 'con-external-tee' | 'con-mesh-lap' | 'con-flat-moments' | 'con-flat-frame' | 'con-load-width' | 'con-stud-rings' | 'con-twist-strip' | 'con-long-building' | 'con-prestress-end' | 'con-cut-bars' | 'con-headed-bar' | 'con-age-steps' | 'con-facade-panel' | 'con-box-frame' | 'con-core-batch' | 'con-void-slab' | 'con-tube-panel' | 'con-tube-bending' | 'con-void-panel' | 'con-shaped-column' | 'con-shaped-shear' | 'con-shaped-kinds' | 'con-shaped-joint' | 'con-silo-wall' | 'con-cone-hopper' | 'con-silo' | 'con-dome' | 'con-ribbed-shell' | 'con-ring-columns' | 'con-lost-column' | 'con-removed-column' | 'con-wall-brace' | 'con-jacketed-beam' | 'con-angle-column' | 'con-glued-bar' | 'con-external-tendon' | 'con-wrapped-column' | 'con-top-sway' | 'con-performance' | 'con-tower-tips' | 'con-shored-floors' | 'con-storey-frame' | 'con-frame-drift' | 'con-yield-fan' | 'con-hillerborg-strips' | 'con-stepped-bent' | 'con-hollow-core' | 'con-ribbed-slab' | 'con-fire-zones' | 'con-fire-moments' | 'con-near-load' | 'con-beam-cross' | 'con-crack-points' | 'con-bar-ends' | 'con-fatigue-curve' | 'con-head-punching' | 'con-braced-building' | 'con-half-joint' | 'con-strut-tie-beam' | 'con-staggered-laps' | 'con-bar-bend' | 'con-bearing-length' | 'con-tee-fatigue' | 'con-stair-beams' | 'con-folded-stair' | 'con-slab-opening' | 'con-floor-shares' | 'con-i-column' | 'con-lap-bundle' | 'con-bent-anchors' | 'con-batch-tension' | 'con-curved-tendon' | 'con-least-steel' | 'con-web-stress' | 'con-transfer-floor' | 'con-floor-beam' | 'con-transfer-column' | 'con-short-legs' | 'con-coupled-walls' | 'con-flat-slab-walls' | 'con-core-frame' | 'con-transfer-beam' | 'con-transfer-ratio' | 'con-flat-beam-joint' | 'con-hidden-beam' | 'con-cantilever-bars' | 'con-bar-cut-off' | 'con-deep-mesh' | 'con-deep-hangers' | 'con-flat-beam' | 'con-canopy-beam' | 'con-edge-top-bars' | 'con-web-bars' | 'con-two-way-shear' | 'con-wall-bending' | 'con-lowered-moments' | 'con-diagonal-bars' | 'con-wall-hole' | 'con-falling-curve' | 'con-confined-core' | 'con-strain-parts' | 'con-held-shrinkage' | 'con-outer-cover' | 'con-chloride-depth' | 'con-floor-shortens' | 'con-ring-section' | 'con-bent-up-bars' | 'con-kinked-beam' | 'con-box-torsion' | 'con-workshop-bent' | 'con-prestress-tee' | 'con-prestress-tee-height' | 'con-fire-column' | 'con-hot-factors' | 'con-hot-heat' | 'con-isotherm' | 'con-tank-crack' | 'con-restrained-wall' | 'con-mix-parts' | 'con-mix-aggregate' | 'con-cube-results' | 'con-enlarged-beam' | 'con-jacketed-column' | 'con-glued-plate' | 'con-fibre-beam' | 'con-fibre-strips' | 'con-round-tank' | 'con-flat-tank-wall' | 'con-formwork-ties' | 'con-shoring-post' | 'con-drift-limit' | 'con-tall-weight' | 'con-soft-storey' | 'con-weak-storey' | 'con-tower-twist' | 'con-tower-base' | 'con-topped-beam' | 'con-topping-joint' | 'con-mould-lift' | 'con-lift-points' | 'con-handling-stress' | 'con-slab-bar-spacing' | 'con-two-way-slab' | 'con-flat-slab-strips' | 'con-punching-perimeter-en' | 'con-punching-links' | 'con-integrity-bars' | 'con-grid-beams' | 'con-stair-slab' | 'con-cantilever-slab' | 'con-prestress-bending' | 'con-unbonded-beam' | 'con-prestress-shear' | 'con-anchor-spiral' | 'con-end-splitting' | 'con-net-stress' | 'con-prestress-crack' | 'con-camber' | 'con-tendon-count' | 'con-tendon-jack' | 'con-slip-line' | 'con-duct-friction' | 'con-loss-time' | 'con-shortening' | 'con-loss-stack' | 'con-tendon-stretch' | 'con-tendon-profile' | 'con-transfer' | 'con-secondary-moment' | 'con-prestress-section' | 'con-lifting' | 'con-span-moments' | 'con-flat-strips' | 'con-mean-curve' | 'con-design-curves' | 'con-strength-age' | 'con-creep' | 'con-shrinkage' | 'con-floor-ties' | 'con-lean-column' | 'con-biaxial' | 'con-flange-shear' | 'con-tension-shift' | 'con-cracked-section' | 'con-span-depth' | 'con-corbel-strut' | 'con-node-kinds' | 'con-bottle-strut' | 'con-bond-length' | 'con-interface' | 'con-joint' | 'con-joint-plan' | 'con-joint-ties' | 'con-joint-bars' | 'con-corbel' | 'con-lap-zone' | 'con-bar-row' | 'con-bar-swap' | 'con-wall-section' | 'con-wall-shear' | 'con-wall-joint' | 'con-wall-buckle' | 'con-wall-zone' | 'con-wall-ends' | 'con-wall-bars' | 'con-coupling-beam' | 'con-wall-openings' | 'con-dual-system' | 'con-wall-plan' | 'con-tied-column' | 'con-spiral-column' | 'con-column-length' | 'con-column-area' | 'con-column-bow' | 'con-storey-sway' | 'con-eccentric' | 'con-force-moment' | 'con-tension-member' | 'con-column-shear' | 'con-frame-joint' | 'con-quake-column' | 'con-dense-ties' | 'con-stress-curve' | 'con-redistribution' | 'con-deep-beam' | 'con-floor-swing' | 'con-quake-beam' | 'con-dense-stirrups' | 'con-slab-ways' | 'con-slab-bars' | 'con-yield-lines' | 'con-slab-share' | 'con-column-head' | 'con-punching' | 'con-punch-moment'
  | 'con-tee-slab' | 'con-tee-stress' | 'con-strains' | 'con-bar-gaps' | 'con-side-bars' | 'con-web-crush' | 'con-stirrups' | 'con-hanger' | 'con-torsion-parts' | 'con-torsion-cage' | 'con-torsion-bars' | 'con-crack-width' | 'con-stiffness' | 'con-deflection'
  | 'alu-screw-chase' | 'alu-angle-beam' | 'alu-beam-brace'
  | 'vessel-head' | 'vessel-cone' | 'vessel-level' | 'con-cross-strips' | 'con-framed-wall' | 'con-encased-tube' | 'con-retard-tendon' | 'con-deviator' | 'con-steel-encased-beam' | 'con-ring-tendons' | 'con-pool-waves' | 'con-tower-gusts' | 'con-lift-slab' | 'con-pole' | 'con-parapet' | 'con-crane-girder' | 'con-workshop-column' | 'con-core-corner' | 'con-transfer-slab' | 'con-split-level' | 'con-link-bridge' | 'con-overhang' | 'con-old-column' | 'con-jackets' | 'con-tower-lean' | 'con-hinge-column' | 'con-moment-rotation' | 'con-bowed-beam' | 'con-floor-diaphragm' | 'con-low-roof-corbel' | 'con-large-wall' | 'con-plate-wall' | 'con-bar-bundle' | 'con-prestress-swing' | 'con-precast-seat' | 'con-precast-connection' | 'con-wall-floor-joint' | 'con-fire-shear' | 'con-spalling' | 'tank-level' | 'tank-shapes' | 'tank-courses' | 'tank-stress' | 'tank-bottom-edge' | 'tank-shell-load' | 'tank-roof' | 'tank-girder' | 'tank-wind' | 'tank-bottom-plates' | 'tank-rolling-ladder' | 'tank-strap' | 'tank-dike' | 'tank-gap' | 'tank-horizontal' | 'tank-buried' | 'tank-small-vertical' | 'tank-sphere' | 'tank-proportions' | 'tank-hot-corner' | 'tank-bleeder' | 'tank-cold' | 'tank-breathing' | 'tank-floating-losses' | 'vapour-pressure-curve' | 'tank-sun' | 'silo-hopper' | 'tank-plates' | 'tank-volume' | 'tank-roof-loads' | 'tank-ringwall' | 'tank-level-survey' | 'tank-footing' | 'tank-walkway' | 'silo-pressure' | 'tank-alarms' | 'tank-holding-time' | 'tank-nozzle-move' | 'tank-water-test' | 'tank-rafter-load' | 'tank-girder-ring' | 'tank-roof-column' | 'tank-wall-panel' | 'tank-lift' | 'tank-opening' | 'tank-opening-gaps' | 'tank-rafters' | 'tank-floating-roof' | 'tank-roof-drain' | 'tank-roof-legs' | 'tank-internal-roof' | 'tank-vents' | 'tank-corroded-area' | 'tank-thickness-time' | 'tank-bottom-corrosion' | 'tank-fracture-curve' | 'tank-repair' | 'tank-hot-tap' | 'tank-shape-errors' | 'tank-pressure' | 'tank-roof-joint' | 'tank-flood' | 'tank-ring-section' | 'tank-spectrum' | 'tank-seismic' | 'tank-slosh' | 'tank-dynamic-hoop' | 'tank-uplift' | 'tank-buckle' | 'tank-anchor' | 'tank-slide' | 'flat-cover' | 'exchanger-temps'
  | 'con-curved-beam' | 'con-spiral-stair' | 'con-wide-columns' | 'con-outrigger' | 'con-swinging-tendon' | 'con-sandwich-ties' | 'con-pyramid-hopper' | 'con-side-channel' | 'con-hot-silo-wall' | 'con-star-cell' | 'con-shallow-shell' | 'con-barrel' | 'con-shell-edge' | 'con-hypar' | 'con-wall-transfer' | 'con-truss-plank' | 'con-rib-plank' | 'con-key-joint' | 'con-panel-beam' | 'con-replaced-zone' | 'con-prop-beam' | 'con-rope-mesh' | 'con-strut-column' | 'con-plate-column' | 'con-tensioned-plate' | 'con-wire-wrap' | 'con-steel-cage' | 'con-bar-curve' | 'con-bond-slip' | 'con-stress-envelope' | 'con-haunched-beam' | 'con-column-torsion' | 'con-two-way-pull'
  | 'tower-ring' | 'antenna-tower-legs' | 'tower-pier' | 'solar-support' | 'water-behind-wall' | 'u-trench' | 'anchor-pockets' | 'cave-below-footing' | 'sump-in-raft' | 'layered-soil-stress' | 'liquefaction-settlement' | 'settlement-forecast' | 'hot-chimney-base' | 'shell-footing' | 'box-wall-opening' | 'floor-joints' | 'movement-joints' | 'turbine-forces' | 'turbine-frame-sizes' | 'hillside-wall' | 'growing-building-piles' | 'cone-wave-test' | 'cracked-rock-footing' | 'composite-pile' | 'small-piles' | 'uplift-h-pile' | 'frozen-pile' | 'scour-pile' | 'spreading-ground' | 'press-block' | 'wave-trench' | 'pile-vibration' | 'tower-surface-base' | 'motor-frames' | 'two-machine-slab' | 'crusher-walls' | 'mill-foundation' | 'shaking-table' | 'load-cell-test' | 'displacement-pile' | 'pile-on-rock' | 'thaw-footing' | 'vented-footing'
  | 'crane-spectrum' | 'crane-skew' | 'crane-buffer' | 'crane-hook-wind' | 'crane-wind-girders' | 'crane-tower' | 'crane-box' | 'crane-deflection' | 'crane-wheel-loads' | 'crane-outriggers' | 'crane-pad' | 'crane-tipping' | 'crane-mobile' | 'crane-drift'
  | 'crane-equalizer' | 'crane-gantry-frame' | 'crane-overhang-girder' | 'crane-lattice-boom' | 'crane-boom-overlap' | 'crane-luffing-cylinder' | 'crane-a-frame' | 'crane-wall-jib' | 'crane-mast-panel' | 'crane-mast-ties' | 'crane-tie-rods' | 'crane-crawler-pressure' | 'crane-tandem-lift' | 'crane-cableway' | 'crane-friction-bolts' | 'crane-girder-moments' | 'crane-offset-rail' | 'crane-boom-sideways' | 'crane-boom-forces' | 'crane-stepped-boom' | 'crane-mast-foot' | 'crane-load-curve' | 'crane-crawler-mats' | 'crane-portal-corners' | 'crane-load-history' | 'crane-box-section' | 'crane-lattice-section' | 'crane-boom-luffing-plane' | 'crane-column-base' | 'crane-tipping-edges' | 'crane-tipping-load' | 'crane-walkway' | 'crane-load-swing' | 'crane-collision' | 'crane-uneven-rail' | 'crane-knuckle-boom' | 'crane-stiff-leg-derrick' | 'crane-storm-lashing' | 'crane-weathervaning' | 'crane-girder-strengthening' | 'crane-hoist-shock' | 'crane-frame-temperature' | 'crane-combined-stress' | 'crane-side-trolley' | 'crane-level-luffing' | 'crane-floor-ceiling-jib' | 'crane-wall-travelling-jib' | 'crane-quay-legs' | 'crane-cable-tower' | 'crane-gantry-deflection' | 'crane-boom-raising' | 'crane-double-lever-forces' | 'crane-cross-base' | 'crane-internal-climbing' | 'crane-bridge-launcher' | 'crane-stacker-mast' | 'crane-rail-on-ground' | 'crane-slew-inertia' | 'crane-vibration-decay' | 'crane-jib-push' | 'crane-luffing-tower' | 'crane-outrigger-beam' | 'crane-pick-carry' | 'crane-slewing-column' | 'crane-center-pivot' | 'crane-gantry-sway' | 'crane-articulated-jib' | 'crane-flat-top-jib' | 'crane-tower-head' | 'crane-union-purchase' | 'crane-floating-heel' | 'crane-anchor-pin' | 'crane-hook-crosshead' | 'crane-sill-beam' | 'crane-quay-stays' | 'crane-rail-clamp' | 'crane-wheel-slip' | 'crane-rail-line-load' | 'crane-drum-support' | 'crane-container-spreader' | 'crane-strain-rosette' | 'crane-skew-frame' | 'crane-girder-diaphragm' | 'crane-underslung-hanger' | 'crane-boom-foot' | 'crane-boom-balance' | 'crane-jib-rollers' | 'crane-girder-erector' | 'crane-support-loads' | 'crane-luffing-inertia' | 'crane-load-cases' | 'crane-stepped-girder-end' | 'crane-load-boom-gap' | 'crane-stability-checks' | 'crane-test-load' | 'crane-hoist-life' | 'crane-corroded-girder' | 'crane-earthquake' | 'crane-total-wind' | 'crane-web-splice' | 'crane-gantry-braking' | 'crane-leg-flange' | 'crane-embedded-leg' | 'crane-magnet-beam' | 'crane-girder-frequency' | 'crane-gantry-corners' | 'crane-boom-section' | 'crane-pillar-jib' | 'crane-jib-two-ties' | 'crane-chord-bending' | 'crane-climbing-balance' | 'crane-gin-pole' | 'crane-ballast-range' | 'crane-slewing-ring' | 'crane-trolley-wheels' | 'crane-boom-geometry' | 'crane-mast-sway' | 'crane-jib-single-tie' | 'crane-jib-chords' | 'crane-counterweight' | 'crane-four-ties' | 'crane-guyed-derrick' | 'crane-travel-inertia' | 'crane-slewing' | 'crane-stress' | 'crane-weld-joint' | 'crane-fatigue' | 'crane-panel' | 'crane-strut' | 'crane-built-up' | 'crane-taper' | 'crane-box-stress' | 'crane-wheel-spread' | 'crane-rail-diaphragms' | 'crane-wheel-base' | 'crane-end-carriage'
  | 'crane-japan-combinations' | 'crane-japan-wind' | 'crane-japan-stress' | 'ship-crane-hoist' | 'ship-crane-heel' | 'ship-crane-pedestal' | 'crane-japan-stability' | 'crane-tipping-angle' | 'crane-iso-hoist-factor' | 'crane-rail-step' | 'crane-rigid-mast' | 'crane-block-turning' | 'crane-portal-jib' | 'tower-erection-stability' | 'mobile-crane-slope' | 'crane-tipping-curve' | 'crane-slip-centre' | 'crane-gust-height' | 'crane-buckling-coefficient' | 'crane-semi-gantry' | 'crane-lattice-mast' | 'crane-rail-skate' | 'crane-strain-test' | 'crane-drive-factor' | 'crane-girder-joint' | 'crane-chord-panel' | 'crane-tie-rod-pin' | 'crane-wall-anchor' | 'crane-rope-drop' | 'crane-camber-stages' | 'crane-guide-pulley' | 'crane-crawler-frame' | 'crane-four-girders' | 'crane-lift-tower' | 'crane-side-loads' | 'crane-tyre-gantry' | 'crane-boom-sag' | 'crane-rail-base' | 'crane-climb-beams' | 'crane-festoon' | 'crane-box-pressure' | 'crane-mobile-gantry' | 'crane-hoist-mast' | 'crane-boom-stops' | 'crane-storm-ties' | 'crane-light-rail' | 'crane-gantry-leg' | 'crane-heat-strips'
  | 'footing-pressure' | 'footing-depth' | 'rock-footing' | 'weak-layer' | 'plain-footing' | 'wall-footing' | 'footing-punch' | 'footing-shear' | 'footing-moment' | 'footing-bars' | 'footing-details'
  | 'building-on-layers' | 'frame-settlement' | 'combined-footing' | 'strip-beam' | 'strip-section' | 'tie-beam' | 'socket-footing' | 'starter-bars' | 'embedded-plate' | 'slab-bars' | 'pad-shear' | 'column-dowels' | 'footing-bar-end' | 'punching-moment' | 'inclined-footing' | 'pressure-settlement' | 'tilted-footing' | 'base-depth' | 'frost-depth' | 'rebar-section' | 'slab-shear' | 'local-pressure' | 'rebar-anchorage' | 'phase-block' | 'plasticity-scale' | 'blow-count' | 'oedometer-curve' | 'soil-modulus' | 'bearing-failure' | 'seismic-footing' | 'liquefaction-layers' | 'soil-column' | 'point-load' | 'stress-below' | 'load-spread' | 'settlement-layers' | 'neighbour-footings' | 'settlement-dish' | 'strain-influence' | 'clay-layer' | 'footing-weight' | 'column-loads' | 'round-base' | 'ring-base' | 'octagon-base' | 'effective-area' | 'lift-off' | 'footing-forces' | 'slope-edge' | 'uplift-cone' | 'floating-basement' | 'top-bars'
  | 'wind-profile'
  | 'fit-zones' | 'dimension-chain' | 'shaft-loads' | 'keyed-joint' | 'rolling-bearing' | 'rotor-shaft' | 'torsional-chain' | 'press-fit' | 'involute-string' | 'gear-tooth' | 'gear-mesh' | 'contact-path' | 'shifted-teeth' | 'rack-pinion' | 'gear-gauge' | 'gear-forces' | 'gear-blank' | 'bevel-pair' | 'bevel-forces' | 'worm-gear' | 'worm-shaft' | 'gearbox-heat' | 'planetary-set' | 'coil-spring' | 'spring-group' | 'spring-buckling' | 'spring-side-load' | 'rect-wire-spring' | 'nested-springs' | 'extension-spring' | 'torsion-spring' | 'torsion-bar' | 'disc-clutch' | 'cone-clutch' | 'speed-lines' | 'centrifugal-clutch' | 'jaw-clutch' | 'roller-freewheel' | 'block-brake' | 'drum-shoes' | 'band-brake' | 'caliper-disc' | 'heat-steps' | 'hot-drum' | 'offset-body' | 'screw-drive' | 'start-torque' | 'motion-profile' | 'duty-cycle' | 'drive-train' | 'inclined-load' | 'rolling-wheel' | 'torque-diagram' | 'rim-flywheel' | 'spinning-disc' | 'cam-motion' | 'disc-cam' | 'rocker-cam' | 'cam-curvature' | 'cam-contact' | 'cam-spring' | 'barrel-cam' | 'eccentric-cam' | 'bell-limits' | 'bell-overlap' | 'curved-beam' | 'strain-life' | 'drop-mass' | 'keyway-section' | 'bar-torsion' | 'cross-pin' | 'load-zone' | 'shoulder-fillet' | 'groove-shaft' | 'starved-inlet' | 'fit-window' | 'hot-hardness-curve' | 'ceramic-contact' | 'grease-clock' | 'rail-carriage' | 'spline-nut-balls' | 'worm-mesh' | 'hook-weak-spots' | 'torsion-swing' | 'shore-needle' | 'round-belt-pair' | 'belt-press' | 'timing-belt-width' | 'jaw-coupling' | 'hole-stress' | 'notch-layer' | 'langer-line' | 'bearing-inside' | 'raceway-dent' | 'taper-pair' | 'life-factor-map' | 'nu-one-chart' | 'dirt-particle' | 'load-on-balls' | 'bearing-cooling' | 'stribeck-point' | 'tip-clearance' | 'linear-carriages' | 'load-steps' | 'life-curve' | 'woodruff-key' | 'spline-section' | 'taper-hub' | 'rope-reeving' | 'capstan' | 'hanging-rope' | 'rope-drum' | 'braking-vehicle' | 'friction-wheels' | 'bonded-lap' | 'bond-stress' | 'elastic-cube' | 'wear-slider' | 'oil-cooling' | 'ball-groove' | 'ball-race' | 'preload-curves' | 'tooth-root' | 'stepped-planets' | 'spiral-spring' | 'ring-spring' | 'oring-groove' | 'face-seal' | 'stuffing-box' | 'hole-position' | 'cone-taper' | 'flash-contact' | 'flat-shaft' | 'face-teeth' | 'swing-bearing' | 'ring-fit' | 'crossed-gears' | 'power-split' | 'wire-yield' | 'double-torsion' | 'rubber-block' | 'rubber-bush' | 'cone-discs' | 'rope-sheave' | 'fluid-coupling' | 'labyrinth' | 'material-condition' | 'notch-hyperbola' | 'two-plane-rotor' | 'shaft-alignment' | 'taper-rings' | 'bearing-clearance' | 'taper-seat' | 'sliding-guide' | 'two-stage-train' | 'gas-spring-flap' | 'belt-axis' | 'chain-climb' | 'spider-coupling' | 'bonded-shaft' | 'snap-hook' | 'annular-snap' | 'film-hinge' | 'thrust-ball-slip' | 'track-roller-stud' | 'bearing-heat-out' | 'bearing-heat-balance' | 'speed-over-load' | 'bevel-tolerance-diameter' | 'case-depth' | 'open-mill-gear' | 'circular-arc-teeth' | 'spline-teeth-inch' | 'flank-bands' | 'double-flank-test' | 'gear-blank-datum' | 'plastic-bush' | 'silent-chain' | 'plastic-growth' | 'track-roller' | 'sliding-spline' | 'interference-friction' | 'gearbox-housing' | 'friction-lining' | 'bond-strength-steps' | 'grease-grade' | 'gear-oil-viscosity' | 'spring-temperature' | 'spherical-plain-bearing' | 'planetary-roller-screw' | 'ribbed-belt-drive' | 'oring-extrusion-gap' | 'oring-sliding-contact' | 'corrosion-fatigue-chart' | 'shaft-code-loads' | 'shaft-slope-limits' | 'spline-shaft-torsion' | 'gear-in-oil' | 'tooth-single-contact' | 'scuffing-bell' | 'chain-two-wheels' | 'chain-rating-tent' | 'chain-oil-supply' | 'hardened-depth' | 'shaft-cross-hole' | 'gradient-at-notch' | 'rough-profile' | 'two-notches' | 'key-flanks' | 'helical-pair-forces' | 'tooth-root-bending' | 'rotor-two-planes' | 'journal-tolerance' | 'tooth-crowning' | 'gearbox-overhung' | 'strip-clip' | 'pulley-heavy-side' | 'gauge-zones' | 'rail-wheel' | 'shaft-end-cone' | 'vibration-zones' | 'tangential-key-pairs' | 'spline-teeth-30' | 'oil-pore-bush' | 'backlash-gap' | 'worm-error-marks' | 'disc-stack-mandrel' | 'crowned-rim' | 'belt-slide-range' | 'chain-sling-legs' | 'feed-marks' | 'hardness-dent' | 'viscosity-lines' | 'bearing-drag-parts' | 'grease-housing' | 'pitch-point-circles' | 'gear-quality-curves' | 'tilted-mesh-load' | 'thin-rim-gear' | 'gear-life-curves' | 'gear-two-failures' | 'oil-jet-mesh' | 'wire-grade-lines' | 'wire-in-coil' | 'hoist-rope-pull' | 'drum-and-sheaves' | 'spring-preload' | 'disc-stack-loop' | 'disc-flats' | 'finger-spring' | 'wavy-ring' | 'leaf-pack' | 'wire-hook' | 'belt-stress-tour' | 'chain-conveyor' | 'gear-coupling' | 'coupling-offset' | 'cross-forces' | 'magnet-clutch' | 'clutch-pedal' | 'duty-cycle-heat' | 'lip-seal' | 'seal-film' | 'plastic-boss' | 'rainflow-history' | 'stribeck-curve' | 'sliding-key' | 'spline-pins' | 'trilobe-shaft' | 'square-profile' | 'oil-taper' | 'ring-groove' | 'ring-lift' | 'ring-pliers' | 'root-fillet' | 'gear-size' | 'tooth-film' | 'back-cones' | 'planet-share' | 'wave-gear' | 'rack-axis' | 'taper-key' | 'yield-ring' | 'layered-fit' | 'shrink-disc' | 'shaft-shoulder' | 'internal-gears' | 'tip-fouling' | 'sliding-path' | 'cycloid-disc' | 'pitch-spring' | 'strip-spring' | 'disc-spring' | 'lining-wear' | 'synchro-ring' | 'wet-discs' | 'hoist-drum' | 'dwell-vibration' | 'plastic-insert' | 'journal-bearing' | 'inclined-pad' | 'squeeze-film' | 'hydrostatic-pad' | 'restrictor' | 'plain-bush' | 'pressed-bush' | 'conical-spring' | 'leaf-spring' | 'mounted-machine' | 'mount-plan' | 'buffer-stop' | 'coupling-drive' | 'sleeve-coupling' | 'pin-bush' | 'cardan-shaft' | 'safety-coupling' | 'mechanism-joints' | 'four-bar' | 'slider-crank' | 'slotted-arm' | 'geneva-drive' | 'ratchet-pawl' | 'toggle-links' | 'eccentric-clamp' | 'belt-drive' | 'belt-loop' | 'belt-power-curve' | 'span-vibration' | 'sprocket' | 'hanging-chain' | 'hertz-contact' | 'contact-depth' | 'oil-film' | 'haigh-diagram' | 'stress-element' | 'shaft-beam' | 'shaft-growth' | 'geared-shafts' | 'cylinder-section'
  | 'settling-droplet' | 'gas-drum' | 'vertical-separator' | 'decanter' | 'stirred-tank' | 'similar-tanks' | 'cyclone' | 'particle-bed' | 'surge-drum' | 'expansion-tank'
  | 'humidity-chart' | 'air-mixing' | 'air-coil' | 'evaporator-body' | 'evaporator-train' | 'mixed-crystallizer' | 'drying-curve' | 'wet-surface' | 'slab-diffusion' | 'dryer-balance' | 'crosscurrent-stages' | 'ternary-diagram' | 'leaching-tank'
  | 'chip-shear-plane' | 'merchant-circle' | 'edge-angle-cut' | 'turned-shaft' | 'tool-overhang' | 'boring-bar-cut' | 'milling-arc' | 'ball-nose-cut' | 'scallop-ridges' | 'speed-cost-curves' | 'spindle-torque'
  | 'taper-work' | 'end-mill-beam' | 'drill-point' | 'countersink-cut' | 'tap-hole-thread' | 'thread-infeed' | 'three-wires' | 'broach-teeth' | 'hob-travel' | 'wheel-contact' | 'spark-pulses' | 'ecm-gap' | 'abrasive-jet'
  | 'tool-in-holder' | 'shaft-v-block' | 'two-pins-plate' | 'bore-on-mandrel' | 'chuck-jaws' | 'fixture-forces' | 'strap-clamp' | 'ring-in-jaws' | 'punch-and-die' | 'inclined-blade' | 'strip-of-parts' | 'staggered-discs' | 'air-bend-v-die' | 'bend-neutral-line' | 'springback-bend'
  | 'drawn-cup-section' | 'deep-draw-tool' | 'cup-redraws' | 'cup-ears' | 'hole-flange' | 'grid-circles' | 'three-roll-bender' | 'tube-bend-section' | 'tube-corner-lengths' | 'upset-cylinder' | 'friction-hill' | 'headed-bar' | 'closed-die-forging' | 'forging-hammer' | 'roll-bite' | 'extrusion-container' | 'wire-draw-die' | 'powder-press' | 'compact-wall-friction' | 'sintered-part-shrinkage'
  | 'riser-on-plate' | 'sprue-gating' | 'cope-lift' | 'core-in-mould' | 'pattern-allowance' | 'centrifugal-mould' | 'mold-clamp' | 'shot-sleeve' | 'mould-cooling' | 'injection-unit' | 'melt-channel' | 'runner-branches' | 'sleeve-on-core' | 'support-plate' | 'sheet-heater' | 'thermoformed-part' | 'extruder-screw' | 'parison-blow' | 'squeeze-disc' | 'laminate-section' | 'resin-front' | 'laser-hatch' | 'printed-bead' | 'powder-bed'
  | 'jominy-bar' | 'quenched-bar' | 'quench-tank' | 'transformation-curve' | 'carbon-profile' | 'boost-diffuse' | 'furnace-cycle' | 'scan-hardening' | 'electrolyte-bath' | 'oxide-layer' | 'coated-sheet' | 'wet-dry-film' | 'spray-tracks' | 'piece-time-bar' | 'line-balance' | 'equipment-time-bars' | 'learning-curve' | 'break-even-lines' | 'stock-sawtooth' | 'stations-in-line' | 'machine-queue' | 'control-chart' | 'ewma-chart' | 'sampling-curve' | 'gauge-spread' | 'warm-part-length' | 'sine-bar' | 'taper-over-pins' | 'arc-chord-height'
  | 'arc-tool-path' | 'move-speed-profile' | 'nose-in-cut' | 'eccentric-work' | 'ramp-moves' | 'plunge-steps' | 'thread-mill-orbit' | 'peck-cycle' | 'centre-hole' | 'rolled-profile' | 'saw-teeth' | 'long-drill' | 'wheel-life' | 'centreless-wheels' | 'dresser-lead' | 'honing-cross' | 'lap-plate' | 'wire-offset' | 'electrode-wear' | 'common-cut-grid' | 'runout-teeth' | 'stability-pockets' | 'bushing-tilt' | 'allowance-layers' | 'vise-jaws' | 'vacuum-plate' | 'pressed-sleeve' | 'lever-clamp' | 'coolant-jet'
  | 'facing-disc' | 'rake-planes' | 'flank-wear-curve' | 'parting-blade' | 'shaper-stroke' | 'grit-chip-room' | 'grinding-heat' | 'peen-dents' | 'almen-curve' | 'spark-circuit' | 'grain-dent' | 'ultrasonic-slurry' | 'water-intensifier' | 'plasma-bevel' | 'lathe-centres-forces' | 'die-stations-plan' | 'bottoming-die' | 'brake-bending' | 'ironing-pass' | 'stroke-work-area' | 'shear-spin-cone' | 'tube-in-square-die' | 'tube-seal-plunger' | 'stretch-over-block' | 'shell-flat-ends' | 'section-three-rolls' | 'press-force-curve' | 'roll-crown-sag' | 'tube-plug-die' | 'oil-in-pores'
  | 'oblique-edge' | 'broach-tooth' | 'centreless-contacts' | 'three-pads' | 'magnetic-chuck' | 'box-blank' | 'sheet-dome' | 'hill-locus' | 'tube-springback' | 'roll-forming-flower' | 'sheet-leveller' | 'can-extrusion' | 'heckel-line' | 'thin-wall-fill' | 'temper-softening' | 'layer-growth' | 'regular-marks'
  | 'deep-hole-drill' | 'thread-roll-dies' | 'hob-chip-comma' | 'beam-focus' | 'hollow-shank-seat' | 'fine-blanking' | 'sheared-edge' | 'hot-stress-curves' | 'sticking-roll-hill' | 'rod-extrusion-die' | 'probe-carbon-curve'
  | 'speed-curves' | 'velocity-triangle' | 'wet-well' | 'fan-duct' | 'aeration-tank' | 'indicator-diagram' | 'compressor-rod' | 'lobe-blower'
  | 'grade-line' | 'fan-system' | 'screw-volume-ratio' | 'tank-transfer' | 'wet-well-levels'
  | 'unequal-pumps' | 'tunnel-jet-fans' | 'surge-map' | 'heating-loop' | 'coupling-loss' | 'triplex-flow'
  | 'suction-acceleration' | 'static-regain' | 'converter-motor'
  | 'curve-hump' | 'volute-sections' | 'wear-ring' | 'crank-torque' | 'rod-reversal'
  | 'impeller-thrust' | 'canopy-hood' | 'stack-draft' | 'outgassing-decay'
  | 'balance-drum' | 'decoupler-loop' | 'building-zones' | 'priming-line' | 'machine-base'
  | 'jet-pump' | 'plant-room' | 'duct-bend-thrust' | 'choke-filter' | 'hand-pump'
  | 'stage-thrust' | 'vertical-pump' | 'sealless-pump' | 'pipe-filling' | 'vaneless-diffuser' | 'valve-events'
  | 'hydraulic-ram' | 'recycle-loop' | 'axial-stage' | 'vane-compressor' | 'fan-blade'
  | 'impeller-side-load' | 'storm-storage' | 'air-ejector'
  | 'trash-rack-intake' | 'roots-with-backing' | 'compressor-plenum' | 'disc-in-housing'
  | 'air-lift-pump' | 'axial-blade-triangles' | 'impeller-eye-triangle' | 'volute-torus'
  | 'supersonic-ejector' | 'vaned-diffuser' | 'duct-sound-path' | 'rotating-stall'
  | 'impeller-disc-stress' | 'reference-fan'
  | 'mason-grout' | 'mason-plan' | 'mason-wind' | 'mason-beam-end' | 'mason-pilaster' | 'mason-slender' | 'mason-stiffened' | 'mason-stepped' | 'mason-eccentric' | 'mason-patch' | 'mason-beam-bearing' | 'mason-pad' | 'mason-spreader' | 'mason-bending' | 'mason-shear'
  | 'mason-unit-mortar' | 'mason-grout-wall' | 'mason-cavity-wall' | 'mason-biaxial' | 'mason-round-tank' | 'mason-wall-beam' | 'mason-wall-arch' | 'mason-wall-beam-shear' | 'mason-wall-beam-flange' | 'mason-mesh' | 'mason-composite-brick' | 'mason-tie-eccentric'
  | 'mason-shear-simple' | 'mason-wall-size' | 'mason-unit-press' | 'mason-movement' | 'mason-floor-joint' | 'mason-thrust-arch' | 'mason-load-wind' | 'mason-house-plan' | 'mason-tie-wind' | 'mason-deep-lintel' | 'mason-rc-bending' | 'mason-rc-links' | 'mason-confined'
  | 'mason-overlay-section' | 'mason-overlay-wall' | 'mason-steel-cage' | 'mason-struts' | 'mason-fibre-wall' | 'mason-rope-wall' | 'mason-added-pilaster' | 'mason-storey-layers' | 'mason-outer-columns'
  | 'mason-storeys' | 'mason-pier' | 'mason-pier-share' | 'mason-step-crack' | 'mason-seismic-wall' | 'mason-block-cores' | 'mason-bricks'
  | 'mason-is-height' | 'mason-is-load' | 'mason-free-wall'
  | 'timber-bearing' | 'timber-section' | 'timber-column' | 'timber-tipping' | 'timber-notch' | 'timber-sag'
  | 'timber-purlin' | 'timber-angle' | 'timber-end-notch' | 'timber-span' | 'timber-tie'
  | 'timber-step' | 'timber-two-steps' | 'timber-dowel' | 'timber-spacing' | 'timber-lag' | 'timber-tie-rod' | 'timber-splice-plate' | 'timber-web-plate'
  | 'timber-slot-plate' | 'timber-steel-side' | 'timber-nail-pull' | 'timber-staple' | 'timber-screw' | 'timber-hanger' | 'timber-block-shear'
  | 'timber-layers' | 'timber-bracing' | 'timber-diaphragm' | 'timber-wall-panels' | 'timber-wall-length' | 'timber-char' | 'timber-floor-point'
  | 'timber-nail-node' | 'timber-disc' | 'timber-plank-beam' | 'timber-roof-truss' | 'timber-floor-joists'
  | 'timber-laminated' | 'timber-taper-column' | 'timber-built-up' | 'timber-mono-slope' | 'timber-stagger' | 'timber-many-members' | 'timber-bolt-group' | 'timber-shear-plate' | 'timber-net-holes'
  | 'timber-tapered' | 'timber-apex' | 'timber-thin-web' | 'timber-skin-panel' | 'timber-many-plates' | 'timber-moment-joint' | 'timber-truss-plate' | 'timber-connector' | 'timber-lean' | 'timber-concrete-slab' | 'timber-flitch' | 'timber-sheathing-nail'
  | 'timber-curved-beam' | 'timber-i-joist' | 'timber-ring' | 'timber-clt-wall' | 'timber-creep'
  | 'timber-shear-wall'
  | 'timber-sloped-load' | 'timber-bolt-row' | 'timber-tear-out'
  | 'timber-grain-slope' | 'timber-grain-angle' | 'timber-beam-shapes' | 'timber-top-notch' | 'timber-box-column' | 'timber-spaced-column'
  | 'timber-rolling' | 'timber-clt-floor' | 'timber-floor-shear' | 'timber-floor-opening' | 'timber-wall-piers' | 'timber-wall-hold-down' | 'timber-wall-drift' | 'timber-wall-share' | 'timber-stud' | 'timber-truss-member' | 'timber-roof-batten' | 'timber-clt' | 'timber-deck' | 'timber-char-left' | 'timber-fire-member' | 'timber-storeys' | 'timber-joist-floor'
  | 'mason-flexure' | 'mason-ec-height' | 'mason-ec-wall' | 'mason-ec-point' | 'mason-ec-shear' | 'mason-panel' | 'mason-basement' | 'mason-ec-house'
  | 'mason-lintel' | 'mason-brick-lintel' | 'mason-cantilever' | 'mason-cant-bearing' | 'mason-canopy' | 'mason-tie-columns' | 'mason-block-wall' | 'mason-block-shear' | 'mason-block-column'
  | 'intake-model' | 'fan-part-load'
  | 'conveyor-section' | 'conveyor-line' | 'belt-loading' | 'conveyor-pulley' | 'drive-tensions' | 'conveyor-discharge'
  | 'screw-conveyor' | 'screw-blank' | 'apron-section' | 'bucket-elevator' | 'bucket-pole'
  | 'roller-pitch' | 'bend-guard' | 'taper-roller' | 'load-incline' | 'gap-pull' | 'roller-section'
  | 'pile-section' | 'windrow' | 'chute-flow' | 'shaker-trough' | 'rotary-feeder' | 'belt-feeder'
  | 'conveying-line' | 'stepped-pipe' | 'blow-tank' | 'hopper-feeder'
  | 'curve-idler-forces' | 'impact-plate-rebound' | 'pulley-disc-bending'
  | 'curved-chute-stream' | 'pallet-chain-loops' | 'overhead-chain-route' | 'track-moving-loads' | 'flight-wedge' | 'scraper-chain-runs' | 'super-elevator-buckets' | 'swing-buckets' | 'spiral-lift-hops' | 'table-feeder-cone' | 'venturi-feeder-jet' | 'conveyor-stand-wind'
  | 'spiral-chute-load' | 'knife-edge-belt' | 'carrier-spacing' | 'screw-coupling' | 'feeder-screw-pitch' | 'pan-impact' | 'elevator-throw' | 'crank-trough' | 'magnet-feeder-gap' | 'shaken-trough-beam'
  | 'pulley-shaft-hubs' | 'winch-take-up' | 'tramp-metal-detector' | 'weigh-span-alignment' | 'belt-run-back' | 'stopping-pair' | 'coasting-with-flywheel'
  | 'slider-bed-belt' | 'fitted-belt-loop' | 'drum-shaft-load' | 'belt-sag-rollers' | 'belt-layers' | 'vertical-screw' | 'chevron-pile' | 'bucket-wheel' | 'yard-machine-tipping'
  | 'stringer-beam' | 'pulley-foot-frame' | 'tandem-drive' | 'tube-belt' | 'cleat-pockets' | 'pull-cord' | 'ramp-shapes' | 'belt-wind'
  | 'sprocket-shaft' | 'belt-sag' | 'curved-belt' | 'belt-flap' | 'lump-impact' | 'pulley-face' | 'wrap-pressure' | 'belt-splice' | 'belt-roll' | 'conveyor-loop'
  | 'belt-concave' | 'belt-convex' | 'belt-transition' | 'belt-take-up' | 'idler-load' | 'belt-grip'
  | 'rotary-dryer' | 'rotary-flights' | 'drum-pair' | 'calandria' | 'sorption-curve' | 'cost-curves'
  | 'mixer-settler' | 'rotating-disc-column' | 'film-tubes' | 'submerged-burner' | 'desiccant-wheel' | 'solubility-cross' | 'log-line' | 'nucleus-barrier' | 'pool-surface' | 'board-shrink' | 'moisture-decay'
  | 'vapor-recompressor' | 'flash-stages' | 'through-bed' | 'tunnel-dryer' | 'fluid-bed-dryer' | 'flash-dryer' | 'gas-loop' | 'stage-steps' | 'solar-dryer'
  | 'flash-chain' | 'submerged-heater' | 'growth-film' | 'cake-wash' | 'reheat-stages' | 'heat-pump-dryer' | 'grain-bin' | 'extractor-vessels'
  | 'barometric-leg' | 'forced-circulation' | 'recirculating-dryer' | 'belt-dryer' | 'tray-stack' | 'thickener-train' | 'shrinking-core' | 'extraction-column'
  | 'layered-wall' | 'layered-ring' | 'parallel-paths' | 'tapered-strut' | 'insulation-pins' | 'heated-slab' | 'heated-round' | 'straight-fin' | 'finned-wall' | 'vapor-profile' | 'thermal-bridges' | 'sunlit-roof' | 'ground-floor' | 'bent-profile'
  | 'froth-tray' | 'surface-shapes' | 'controlled-column'
  | 'enthalpy-diagram' | 'residue-triangle' | 'falling-film-tubes' | 'cooled-absorber'
  | 'runaway-vent' | 'gassy-vent' | 'heated-vessel-vent' | 'package-cooling' | 'trickle-bed' | 'wetted-particles' | 'three-phase-steps' | 'axial-mixing' | 'airlift-loop' | 'foaming-column' | 'solids-over-height' | 'hot-spot-limit' | 'regenerative-oxidizer'
  | 'oxidation-tank' | 'exergy-stairs'
  | 'two-pass-tray' | 'draining-tray' | 'extractive-column' | 'consistency-areas' | 'profile-shift'
  | 'valve-rows' | 'holed-inlet-pipe' | 'vacuum-tower' | 'gravity-reflux' | 'paired-columns' | 'side-reboiler'
  | 'decanter-columns' | 'chimney-tray' | 'packed-beds' | 'parallel-flow' | 'two-towers' | 'uneven-liquid'
  | 'ammonia-share' | 'stepped-column' | 'glycol-contactor' | 'tray-stripper'
  | 'element-grid' | 'mixed-feed' | 'hess-triangle' | 'heater-reactor-cooler' | 'falling-equilibrium' | 'carbon-deposit' | 'saturation-curve' | 'rate-hump' | 'peak-shift' | 'rising-temperature' | 'run-length' | 'temperature-history' | 'parallel-tanks' | 'slurry-overflow' | 'tracer-dose-peak' | 'segregated-portions' | 'feed-plume' | 'diluted-bed' | 'reversible-pellet' | 'honeycomb-channels' | 'moving-bed' | 'riser-pipe' | 'bubble-phases' | 'three-limits' | 'lime-pressure' | 'aerated-column' | 'two-regimes' | 'bubble-swarm' | 'bubble-film-profile' | 'three-phase-bed' | 'reacting-drop' | 'layer-renewal' | 'disinfection-steps' | 'credited-dose' | 'lamp-pipe' | 'light-through-layer'
  | 'refrigeration-cycle' | 'heat-levels' | 'refrigerant-piston' | 'condenser-heat' | 'refrigerant-line' | 'air-source-heat-pump' | 'balance-point' | 'source-water-pump' | 'part-load-bars' | 'chiller-plant' | 'efficiency-scale' | 'ice-storage-day' | 'storage-tank-layers' | 'cold-room-heat' | 'freezing-curve' | 'cold-room-door' | 'clean-room-particles' | 'room-pressure' | 'open-cooling-system'
  | 'zone-fresh-air' | 'air-unit-pressure' | 'condensate-drain' | 'vav-box' | 'water-pipe' | 'water-loop' | 'gravity-heating' | 'parallel-loops' | 'valve-circuit' | 'make-up-water' | 'buffer-tank'
  | 'murphree-steps' | 'tangent-pinch' | 'packing-loads' | 'scrubber-loop'
  | 'column-streams' | 'condenser-reflux' | 'column-orders' | 'batch-cycle' | 'pressure-profile' | 'absorber-lines' | 'bubble-shift' | 'loss-over-load' | 'stefan-tube' | 'cubic-isotherm' | 'equilibrium-curve' | 'towards-critical'
  | 'bubble-bed' | 'runaway-grades' | 'hazard-ladders' | 'shrinking-sphere' | 'mixed-sizes' | 'coke-burning-bed' | 'batch-tangent' | 'unequal-tanks' | 'start-up-curve' | 'laminar-tube' | 'tube-with-recycle' | 'bypass-tank' | 'swinging-reactor' | 'outer-cooler' | 'cold-shot-beds' | 'best-temperature' | 'bent-arrhenius' | 'dump-tank' | 'branched-net' | 'cell-with-tank' | 'voltage-stack'
  | 'core-in-ash' | 'gas-to-catalyst' | 'hydrogen-autoclave' | 'dosing-peak' | 'adiabatic-bomb' | 'heat-balance-tangent' | 'hot-centre' | 'step-growth' | 'radical-chain' | 'copolymer-curve' | 'polymer-kettle' | 'electrolysis-cell' | 'plate-channel' | 'cell-stack'
  | 'gas-heat-curve' | 'enthalpy-levels' | 'kirchhoff-square' | 'insulated-reactor' | 'rise-bar' | 'vant-hoff-line' | 'gibbs-valley' | 'adiabatic-equilibrium' | 'shift-bed' | 'rate-units' | 'rate-order-line' | 'integral-line' | 'surface-sites' | 'activity-decay' | 'competing-paths' | 'jacketed-tank' | 'insulated-tank' | 'heat-curves' | 'hot-batch' | 'dosed-cooling' | 'reflux-condenser' | 'scale-up-vessels' | 'hot-tube' | 'bed-staircase'
  | 'free-air-jet' | 'bent-air-jet' | 'ceiling-air-jet' | 'diffuser-pair' | 'vertical-air-jet' | 'draft-chart' | 'return-opening' | 'displacement-room' | 'raised-floor' | 'cold-glass-flow' | 'warm-object-plume' | 'duct-shapes'
  | 'flame-plume' | 'smoke-vent-test' | 'smoke-inlet-pair' | 'hot-layer-plume' | 'smoke-backflow' | 'leaky-room' | 'gaps-in-series' | 'stack-effect-shaft' | 'fire-room-pressure' | 'smoke-zone-vent' | 'smoke-purge-curve' | 'elevator-piston'
  | 'smoke-layer-room' | 'atrium-spill-plume' | 'fire-growth-curve' | 'smoke-inlet-depth' | 'smoke-zones-system' | 'pressurised-stair' | 'door-against-pressure'
  | 'summer-day' | 'degree-day-year' | 'room-loads' | 'tall-house-gaps' | 'loads-by-hour'
  | 'ventilated-room' | 'workshop-balance' | 'stack-hall' | 'cross-ventilation' | 'refrigerant-room' | 'garage-ventilation' | 'kitchen-hood' | 'clean-room' | 'leakage-curve'
  | 'heat-recovery-unit' | 'evaporative-stages' | 'filter-stages' | 'condensate-trap' | 'sectional-radiator' | 'radiant-room' | 'floor-loop'
  | 'equilibrium-drum' | 'feed-lines' | 'column-flows' | 'batch-still' | 'short-path' | 'downcomer-gap' | 'tray-samples' | 'recycle-absorber' | 'vent-cooler' | 'lean-rich-profile' | 'quench-tower' | 'heat-pump-column'
  | 'vapor-curve' | 'azeotrope-lens' | 'boiling-lens' | 'gas-over-water' | 'live-steam-column' | 'pressure-swing' | 'solvent-swap' | 'steam-still' | 'sieve-pattern' | 'tray-plan' | 'nozzle-cones' | 'absorber-stripper' | 'two-films' | 'separation-work'
  | 'reactor-balance' | 'limiting-bars' | 'mole-change' | 'reactor-loop' | 'yield-chain' | 'arrhenius-hill' | 'arrhenius-plot' | 'decay-halves' | 'two-way-rates' | 'catalyst-hours' | 'batch-reactor' | 'semi-batch-dosing' | 'series-reaction' | 'stirred-flow' | 'stirred-row' | 'plug-flow-tube' | 'swelling-flow' | 'inverse-rate' | 'rate-table' | 'tube-bundle-reactor' | 'pressure-bed' | 'tracer-pulse' | 'tracer-step' | 'ideal-ages' | 'tank-model' | 'axial-spread' | 'taylor-tube'
  | 'seated-person' | 'globe-thermometer' | 'draught-desk' | 'comfort-band' | 'supply-line' | 'coil-bypass' | 'air-handling-unit' | 'cooling-tower' | 'enthalpy-lines'
  | 'pipes-in-box' | 'thaw-zone' | 'board-above-pipe' | 'loop-against-frost'
  | 'tilted-gap' | 'wall-in-wind' | 'pool-fire' | 'sun-path' | 'frost-layer' | 'borehole-tubes' | 'soil-grains' | 'glazing-panes' | 'powder-vacuum'
  | 'sphere-in-flow' | 'recovery-skin' | 'annulus-gap' | 'bed-gas-solid' | 'bed-grains' | 'gas-blend' | 'louvre-rays' | 'wall-damping' | 'index-scale'
  | 'two-arcs' | 'radiating-fin' | 'gas-heated-wall' | 'uneven-slab' | 'melting-curve' | 'free-bodies' | 'mirror-surfaces' | 'band-emissivity' | 'plate-collector' | 'shallow-trench' | 'patch-heater'
  | 'buried-body' | 'two-cylinders' | 'rectangle-field' | 'flux-steps' | 'stratified-tank' | 'annulus-heated' | 'round-jet' | 'jet-array' | 'heat-network' | 'ground-loop-pipes' | 'hall-heat-load' | 'quench-cooling' | 'induction-bar' | 'soft-vacuum'
  | 'heat-pipe-run' | 'heat-pipe-tilt' | 'wick-kinds' | 'well-in-pipe' | 'probe-in-duct' | 'probe-fast-gas' | 'sensor-step-ramp' | 'surface-sensor' | 'wall-waves' | 'walls-by-sun' | 'window-front' | 'window-section' | 'overhang-fins'
  | 'mli-blanket' | 'vacuum-gap' | 'property-integral' | 'cold-neck' | 'cryo-vessel' | 'cryo-line' | 'plate-fin-sink' | 'junction-chain' | 'cold-plate-channels' | 'cabinet-air' | 'peltier-module'
  | 'furnace-lining' | 'kiln-shell' | 'lining-anchor' | 'furnace-opening' | 'furnace-leak' | 'furnace-balance' | 'cooled-pipe' | 'billet-heating' | 'heating-element' | 'pressed-faces' | 'filled-joint' | 'spreading-plate'
  | 'insulated-vessel' | 'insulated-wall' | 'support-ring' | 'bare-and-covered' | 'cold-insulation-wet' | 'hot-cold-service' | 'cold-support' | 'finger-contact' | 'touch-limits' | 'wet-cold-surface' | 'heated-water-tank' | 'open-basin' | 'borehole-test'
  | 'layered-stack' | 'heated-conductor' | 'moving-source' | 'ice-cover' | 'ground-frost' | 'freezing-index' | 'phase-change-store' | 'phase-change-plate' | 'water-properties' | 'annulus-factors' | 'small-surface' | 'tube-row-radiation' | 'cavity-hole' | 'gas-space' | 'tilted-sun'
  | 'heat-flow-meter' | 'tapered-fin' | 'plate-flow' | 'cross-flow-cylinder' | 'tube-entry' | 'duct-section' | 'rough-tube-wall' | 'duct-run' | 'insulated-air-duct' | 'inclined-plate' | 'cabinet-cooling' | 'air-properties'
  | 'lumped-body' | 'sensor-lag' | 'plate-cooling' | 'round-cooling' | 'short-bodies' | 'thick-body' | 'contact-pair' | 'ground-wave' | 'freezing-layer' | 'round-freezing' | 'freezing-food' | 'heat-store' | 'radiation-spectrum' | 'radiation-shields' | 'radiant-enclosure' | 'reradiating-walls' | 'surface-exchange' | 'view-factor-rectangles' | 'view-factor-discs' | 'crossed-strings' | 'night-sky'
  | 'double-barrel'
  | 'gas-coalescer' | 'steam-drum' | 'fibre-bed' | 'bed-support' | 'float-valve' | 'pulsation-bottle' | 'reflux-drum' | 'structured-packing'
  | 'separator-heights' | 'level-settings' | 'agitator-shaft'
  | 'water-boot' | 'plate-pack' | 'oil-basin' | 'upright-decanter' | 'liquid-distributor' | 'bag-filter' | 'deaerator' | 'batch-vessels'
  | 'flash-tank' | 'three-phase-drum' | 'aerated-tank' | 'jet-tank' | 'cyclone-dimensions' | 'thickener' | 'open-expansion-tank' | 'suction-vessel' | 'seal-drum'
  | 'tray-column' | 'sieve-tray' | 'packed-tower' | 'stage-diagram' | 'countercurrent-stages' | 'ribbon-mixer' | 'static-mixer' | 'settling-basin' | 'centrifuge-bowl' | 'filter-cake' | 'settling-suspension'
  | 'rock-envelope' | 'split-footing' | 'micropile-void' | 'under-reamed-pile' | 'frost-pile' | 'low-strain' | 'machine-tool-block' | 'two-columns' | 'grout-hole' | 'pit-wells'
  | 'needle-beam' | 'tilted-building' | 'blow-record' | 'lifting-loops' | 'drop-pit' | 'shock-pulse' | 'pressed-pile' | 'shear-uplift' | 'thrust-block' | 'quake-wall'
  | 'encased-base' | 'thickened-footing' | 'enlarged-footing' | 'sloped-pour' | 'benched-pit' | 'ring-cap-piles' | 'ground-anchor' | 'stressed-anchor' | 'anchor-plate' | 'leg-piers'
  | 'chimney-footing' | 'turbine-base' | 'crane-piles' | 'block-anchors' | 'ground-wetting' | 'treated-depth' | 'slope-footing-depth' | 'fill-layers' | 'preload-fill' | 'drop-hammer'
  | 'stone-column-bulge' | 'wall-point-load' | 'excavation-base' | 'embedded-footing' | 'turbine-frame' | 'force-by-speed' | 'frame-two-mass' | 'hammer-block' | 'two-mass-hammer' | 'ground-decay'
  | 'corner-punch' | 'slab-wheels' | 'group-raft' | 'pile-types' | 'test-curve-limit' | 'pile-tests' | 'wall-on-piles' | 'cap-forces' | 'cap-spread' | 'trapezoid-footing'
  | 'strap-footing' | 'crossing-strips' | 'high-socket' | 'pocket-forces' | 'shear-friction' | 'round-plate' | 'raft-band' | 'raft-bend' | 'box-foundation' | 'capacity-design'
  | 'chemical-attack' | 'fatigue-cycles' | 'two-layers' | 'footing-on-slope' | 'liquefaction-treatment' | 'cyclic-stress' | 'soft-clay-below' | 'resistance-bars' | 'spt-pile' | 'pile-hammer'
  | 'driving-stress' | 'auger-pile' | 'micropile-parts' | 'micropile-group' | 'belled-pile' | 'neutral-plane' | 'p-y-curve' | 'pile-rows' | 'cap-passive' | 'load-test-curve'
  | 'cap-soil' | 'raked-piles' | 'grouted-pile' | 'cone-pile' | 'liquefied-pile' | 'basement-piles' | 'weak-layer-piles' | 'lateral-group' | 'steel-piles' | 'raft-punching'
  | 'circle-load' | 'pile-stress' | 'plain-section' | 'cone-footing' | 'jointed-rock-base' | 'pad-uplift' | 'base-key' | 'long-slope' | 'guy-plate' | 'frost-lift'
  | 'pit-rebound' | 'sloping-rock' | 'floor-load' | 'creep-curve' | 'staged-load' | 'drain-field' | 'bridge-settlement' | 'leaning-tower' | 'sand-water' | 'rock-waves'
  | 'plasticity-chart' | 'energy-curve' | 'test-scatter' | 'cone-test' | 'vane-test' | 'shear-wave-test' | 'plate-load-test' | 'strip-embankment' | 'cracked-slab' | 'inertia-block'
  | 'exchanger-piers' | 'leg-on-slab' | 'bolt-pockets' | 'anchor-cone' | 'anchor-edge' | 'glued-bar' | 'crane-base' | 'gravity-wall' | 'cantilever-wall' | 'soil-cushion'
  | 'treated-ground' | 'column-pattern' | 'growth-curve' | 'mass-block' | 'pump-trucks' | 'footing-pit' | 'machine-block' | 'block-layers' | 'pile-springs' | 'block-twist'
  | 'block-parts' | 'block-size' | 'run-up-curve' | 'frequency-bands' | 'two-orders' | 'cap-moment' | 'tri-cap' | 'cap-cone' | 'cap-corner' | 'cap-truss'
  | 'cap-edge' | 'rock-anchors' | 'float-anchors' | 'cap-sections' | 'free-pile' | 'round-section' | 'tension-pile' | 'pipe-pile-section' | 'pipe-head' | 'pile-lift'
  | 'pile-cage' | 'lateral-pile' | 'broms-pile' | 'fixity-pile' | 'head-springs' | 'group-settlement' | 'pile-block' | 'drilled-shaft' | 'negative-friction' | 'uplift-pile'
  | 'anti-float-piles' | 'pile-group' | 'pile-spacing' | 'pile-cap-plan' | 'layered-pile' | 'open-pile' | 'rock-socket' | 'raft-punch' | 'raft-shear' | 'beam-raft-slab'
  | 'raft-bars' | 'raft-strips' | 'basement-wall' | 'wall-panel' | 'cracked-wall' | 'uplift-slab' | 'tank-in-ground' | 'round-slab' | 'plate-and-footing' | 'footing-on-springs'
  | 'beam-on-springs' | 'raft-stiffness' | 'raft-plan' | 'footing-actions' | 'cover-detail' | 'raft-pit' | 'round-footing-tilt' | 'pedestal-section' | 'anchor-lap';
export interface FigureSpec { figure: FigureName; title: string; labels: Record<string, string>; caption: string; cone?: boolean }

const SN = 'The resistance curve of a welded detail on logarithmic axes. ';
const joint = 'Section through the joint. Symbols match the input and output tables.';
export const FIGURES: Record<string, FigureSpec> = {
  'mechanical/A-1003': {
    figure: 'column-buckling', title: 'Buckling length of a member',
    labels: { Le: 'l_0' },
    caption: 'The slenderness is the buckling length over the radius of gyration of the section.',
  },
  'mechanical/A-1202': {
    figure: 'alu-haz', title: 'Soft zone next to a fillet weld',
    labels: { b: 'b_haz', t1: 't_1', t2: 't_2', e: 'e' },
    caption: 'The hatched metal has lost strength. The width counts from the face of the upright plate, not from the edge of the weld.',
  },
  'mechanical/A-1204': {
    figure: 'alu-haz', title: 'Reach of the soft zone',
    labels: { b: 'b_haz' },
    caption: 'The hatched metal is softened by the heat of the weld. It reaches the same distance in every direction.',
  },
  'mechanical/A-1207': {
    figure: 'alu-haz', title: 'Soft zone beside a weld',
    labels: { b: 'b_haz' },
    caption: 'The metal beside the weld has lost part of its strength. Count this width in each plate that the heat enters.',
  },
  'mechanical/A-1208': {
    figure: 'alu-weld-section', title: 'Soft zones in the section',
    labels: { h: 'h', yc: 'y_c', yi: 'y_i', hi: 'h_i', bi: 'b_i' },
    caption: 'The hatched zones beside the welds count with a smaller thickness. The dashed line is the centroid of the gross section.',
  },
  'mechanical/A-1302': {
    figure: 'alu-curve', title: 'Stress-strain curve',
    labels: { s: 'σ', fo: 'f_o', eo: 'ε_o', E: 'E', Et: 'E_t' },
    caption: 'The curve starts with the slope E and bends smoothly. At the proof strength the lasting strain is 0.2 %.',
  },
  'mechanical/A-1303': {
    figure: 'alu-curve', title: 'Stress over strain',
    labels: { s: 'σ', fo: 'f_o', E: 'E', Et: 'E_1' },
    caption: 'The models follow this curve with two lines, three lines or a smooth formula. E_1 is the slope after the bend.',
  },
  'mechanical/A-1304': {
    figure: 'alu-curve', title: 'Slope of the curve',
    labels: { s: 'σ', fo: 'f_o', E: 'E', Et: 'E_t' },
    caption: 'Above the straight part the slope falls quickly. This slope holds a stocky column.',
  },
  'mechanical/A-1308': {
    figure: 'alu-bimetal', title: 'Two metals fixed together',
    labels: { L: 'L', d: 'δ', h1: 'h_1', h2: 'h_2' },
    caption: 'When it gets warm, the aluminium grows more than the steel and the pair bows to its side.',
  },
  'mechanical/A-1402': {
    figure: 'alu-channel', title: 'Shear centre of a channel',
    labels: { e: 'e' },
    caption: 'The shear centre S lies behind the web, away from the centroid O. A load through S bends the beam without twisting it.',
  },
  'mechanical/A-1404': {
    figure: 'alu-extrusion', title: 'Section in its circle',
    labels: { D: 'D' },
    caption: 'The smallest circle around the section decides the size of the press.',
  },
  'mechanical/A-1405': {
    figure: 'alu-ribs', title: 'Lip on a flange',
    labels: { b: 'b', c: 'c', t: 't' },
    caption: 'The lip on the left holds the free edge of the flange if it is large enough. A rib as on the right is not covered here.',
  },
  'mechanical/A-1501': {
    figure: 'alu-plates', title: 'Width and thickness of a plate',
    labels: { b: 'b', t: 't' },
    caption: 'On the left an outstand held along one edge, on the right a wall held along both edges. The corners do not count in the width.',
  },
  'mechanical/A-1502': {
    figure: 'pipe-section', title: 'Section of the tube',
    labels: { D: 'D', t: 't' },
    caption: 'The outside diameter counts.',
  },
  'mechanical/A-1504': {
    figure: 'alu-ribs', title: 'Lip and rib of a part',
    labels: { b: 'b', t: 't', c: 'c' },
    caption: 'On the left a lip at the free edge, on the right a rib between two held edges. The height counts from the inner face.',
  },
  'mechanical/A-1505': {
    figure: 'pipe-section', title: 'Section of the tube',
    labels: { D: 'D_o', t: 't' },
    caption: 'The slenderness uses the diameter at the middle of the wall.',
  },
  'mechanical/A-1601': {
    figure: 'alu-plates', title: 'Plates that can buckle locally',
    labels: { b: 'b', t: 't' },
    caption: 'On the left an outstand held along one edge, on the right a wall held along both edges. The effective thickness replaces t in the part under compression.',
  },
  'mechanical/A-1602': {
    figure: 'alu-plate-stress', title: 'Stress over the width of a web in bending',
    labels: { b: 'b', hi: 'σ_max', lo: 'σ_min', t: 't' },
    caption: 'Compression counts as positive. Here the lower edge is in tension, so the stress ratio is negative.',
  },
  'mechanical/A-1603': {
    figure: 'alu-ribs', title: 'Lip and rib of a plate',
    labels: { b: 'b', t: 't', c: 'c' },
    caption: 'On the left a lip at the free edge, on the right a rib between two held edges. The height counts from the face of the plate.',
  },
  'mechanical/A-1607': {
    figure: 'alu-plates', title: 'Outstand and part held along both edges',
    labels: { b: 'b', t: 't' },
    caption: 'The outstand is held along one edge and buckles much earlier than a part held along both.',
  },
  'mechanical/A-1611': {
    figure: 'alu-plates', title: 'Flat parts of a section',
    labels: { b: 'b', t: 't' },
    caption: 'A part with a free edge buckles much earlier than a part held along both edges.',
  },
  'mechanical/A-1614': {
    figure: 'alu-shell', title: 'Tube pressed along its axis',
    labels: { r: 'R', t: 't', sx: 'f' },
    caption: 'A thin wall folds into small dents before the metal yields.',
  },
  'mechanical/A-2004': {
    figure: 'alu-stagger', title: 'Zigzag line through staggered holes',
    labels: { d: 'd', p: 'g', s: 's' },
    caption: 'The plate tears along the line with the largest deduction.',
  },
  'mechanical/A-2006': {
    figure: 'alu-stagger', title: 'Zigzag line through staggered holes',
    labels: { s: 's_k', p: 'p_k', d: 'd' },
    caption: 'The plate can tear along the dashed line. Each slanting step wins back some area.',
  },
  'mechanical/A-2102': {
    figure: 'column-buckling', title: 'Column in axial compression',
    labels: { Le: 'l_0x', N: 'N' },
    caption: 'The buckling length is the distance between the points where the buckled shape has no curvature. It can differ for the two axes of the section.',
  },
  'mechanical/A-2103': {
    figure: 'alu-channel', title: 'Centroid and shear centre of a channel',
    labels: { y0: 'y_0', far: 'y_max', near: 'y_min' },
    caption: 'The force acts at the centroid O. The section twists about the shear centre S, which lies outside the web. The y-axis is the axis of symmetry.',
  },
  'mechanical/A-2104': {
    figure: 'column-buckling', title: 'Buckling length of the strut',
    labels: { Le: 'l_0' },
    caption: 'With both ends pinned the buckling length is the full length. A welded end counts as pinned.',
  },
  'mechanical/A-2106': {
    figure: 'alu-truss-lengths', title: 'Side supports of the chord',
    labels: { l: 'l', l1: 'l_1', N1: 'N_1', N2: 'N_2' },
    caption: 'The chord is held sideways at the marked joints, two panels apart. In the plane of the truss it buckles between the joints.',
  },
  'mechanical/A-2203': {
    figure: 'column-buckling', title: 'Strut in compression',
    labels: { Le: 'L_cr', N: 'N_Ed' },
    caption: 'The buckling length is the distance between the points where the buckled shape has no bending.',
  },
  'mechanical/A-2206': {
    figure: 'column-buckling', title: 'Buckling length of a column',
    labels: { L: 'L', Le: 'L_cr', i: 'i' },
    caption: 'The buckling length is one half wave of the bent shape. Soft ends make it longer.',
  },
  'mechanical/A-2301': {
    figure: 'column-buckling', title: 'Column between its supports',
    labels: { Le: 'L', N: 'P' },
    caption: 'The length runs between the points that hold the column sideways.',
  },
  'mechanical/A-2304': {
    figure: 'alu-plates', title: 'Flat parts of the column',
    labels: { b: 'b', t: 't' },
    caption: 'When the thin flange has buckled, the whole column loses stiffness.',
  },
  'mechanical/A-2401': {
    figure: 'column-buckling', title: 'Strut between its supports',
    labels: { Le: 'l', N: 'P' },
    caption: 'The strut bends out sideways between the points that hold it.',
  },
  'mechanical/A-2501': {
    figure: 'alu-built-up', title: 'Built-up columns',
    labels: { N: 'N_Ed', h0: 'h_0', a: 'a' },
    caption: 'This calculation is for the laced column on the left. The panel of a zigzag lacing runs over two diagonals.',
  },
  'mechanical/A-2502': {
    figure: 'alu-built-up', title: 'Built-up columns',
    labels: { N: 'N_Ed', h0: 'h_0', a: 'a' },
    caption: 'This calculation is for the battened column on the right. Its chords bend between the plates.',
  },
  'mechanical/A-2503': {
    figure: 'alu-close-parts', title: 'Two angles that act as one',
    labels: { s: 's', L: 'L' },
    caption: 'Between two connections each angle could buckle alone. Close connections prevent this.',
  },
  'mechanical/A-2504': {
    figure: 'alu-built-up', title: 'Struts made of two parts',
    labels: { N: 'P', h0: 'a', a: 'd' },
    caption: 'Bars or plates join the two parts, so that they work as one strut.',
  },
  'mechanical/A-3003': {
    figure: 'alu-load-height', title: 'Height of the load',
    labels: { e: 'e_a' },
    caption: 'S is the shear centre. The load on the top flange points at it, so the distance counts as negative. The load hung below points away from it and counts as positive.',
  },
  'mechanical/A-3004': {
    figure: 'beam-ltb', title: 'Free length of the flange in compression',
    labels: { Lb: 'l' },
    caption: 'Seen from above. The supports of the beam and all side supports count as points that hold the flange.',
  },
  'mechanical/A-3102': {
    figure: 'beam-ltb', title: 'Beam that buckles sideways',
    labels: {},
    caption: 'The flange in compression moves sideways and the section twists.',
  },
  'mechanical/A-3103': {
    figure: 'alu-load-height', title: 'Height of the load',
    labels: { zg: 'z_g' },
    caption: 'A load above the shear centre helps the beam to twist. Below it, the load holds the beam back.',
  },
  'mechanical/A-3104': {
    figure: 'beam-ltb', title: 'Beam that buckles sideways',
    labels: { Lb: 'l_c' },
    caption: 'The sideways bow is largest in the middle between the braces. A weld across the beam does most harm there.',
  },
  'mechanical/A-3106': {
    figure: 'alu-shear-lag', title: 'Stress across a wide flange',
    labels: { b0: 'b_0', beff: 'b_eff' },
    caption: 'The stress falls away from the web. The dashed box with the full stress carries the same force as the curve.',
  },
  'mechanical/A-3202': {
    figure: 'beam-ltb', title: 'Beam that moves sideways',
    labels: { Lb: 'L_b' },
    caption: 'The compression flange moves sideways between its supports and the beam twists.',
  },
  'mechanical/A-3204': {
    figure: 'alu-plates', title: 'Flat parts of the beam',
    labels: { b: 'b', t: 't' },
    caption: 'Choose for each part how it is held along its edges.',
  },
  'mechanical/A-3208': {
    figure: 'alu-ribs', title: 'Lip on a flange',
    labels: { b: 'b', c: 'b_L', t: 't' },
    caption: 'The lip on the left holds the free edge of the flange if it is large enough. A rib as on the right is not covered here.',
  },
  'mechanical/A-3302': {
    figure: 'alu-load-height', title: 'Height of the load',
    labels: { zg: 'y_l' },
    caption: 'A load above the shear centre pushes the beam over when it starts to move sideways.',
  },
  'mechanical/A-3401': {
    figure: 'built-up-beam', title: 'Shear in the web',
    labels: { V: 'V', Q: 'S' },
    caption: 'S is the first moment of the area above the neutral axis. The shear stress is largest there.',
  },
  'mechanical/A-3402': {
    figure: 'built-up-beam', title: 'Shear in the web',
    labels: { V: 'V_Ed' },
    caption: 'The web carries nearly all of the shear force.',
  },
  'mechanical/A-3404': {
    figure: 'alu-girder', title: 'Web with upright stiffeners',
    labels: { a: 's', hw: 'h', tw: 't' },
    caption: 'The stiffeners split the thin web into shorter panels.',
  },
  'mechanical/A-3406': {
    figure: 'alu-shell', title: 'Round tube',
    labels: { r: 'R', t: 't', l: 'L_t' },
    caption: 'The length runs between rings or end plates that keep the tube round.',
  },
  'mechanical/A-3407': {
    figure: 'alu-girder', title: 'Plate in shear',
    labels: { a: 'b', hw: 'd', tw: 't' },
    caption: 'Each panel can buckle in slanted waves. The shorter side counts.',
  },
  'mechanical/A-3501': {
    figure: 'alu-web-load', title: 'Web under a point load',
    labels: { F: 'F_Ed', ss: 's_s', hw: 'h_w', tw: 't_w', tf: 't_f', bf: 'b_f' },
    caption: 'The flange spreads the force into the web. A thin web folds sideways below it.',
  },
  'mechanical/A-3504': {
    figure: 'alu-web-load', title: 'Web under a point load',
    labels: { F: 'R', ss: 'b_s', hw: 'd', tw: 't', tf: 't_o' },
    caption: 'The load spreads into the web over the stiff bearing and half the depth of the beam.',
  },
  'mechanical/A-3603': {
    figure: 'alu-shell', title: 'Round tube in torsion',
    labels: { r: 'R', t: 't', l: 'L_t', tau: 'f_s' },
    caption: 'The shear stress makes a thin wall buckle in slanted waves.',
  },
  'mechanical/A-3605': {
    figure: 'alu-cells', title: 'Shear flow in three cells',
    labels: { T: 'T', to: 'τ_o', tw: 'τ_w' },
    caption: 'In an inner wall the flows of the two cells act against each other.',
  },
  'mechanical/A-3702': {
    figure: 'alu-plates', title: 'Flat parts in compression',
    labels: { b: 'b', t: 't' },
    caption: 'Only the strips near the held edges still carry the full stress.',
  },
  'mechanical/A-3705': {
    figure: 'alu-walkway', title: 'Walkway that swings',
    labels: { L: 'L', f: 'f' },
    caption: 'The beam swings up and down in one half wave. Steps in the same rhythm make it grow.',
  },
  'mechanical/A-4002': {
    figure: 'column-buckling', title: 'Member in compression and bending',
    labels: { Le: 'l_0x', N: 'N' },
    caption: 'The force acts on the bent member and raises the moment. The buckling length is the one in the plane of bending.',
  },
  'mechanical/A-4102': {
    figure: 'i-section', title: 'Section with two equal flanges',
    labels: { h: 'h', b: 'b_f', tf: 't_f', tw: 't_w' },
    caption: 'The shear force acts in the web. Above half of the shear resistance the web counts with less strength.',
  },
  'mechanical/A-4103': {
    figure: 'column-buckling', title: 'Member in compression and bending',
    labels: { N: 'N_Ed' },
    caption: 'The axial force acts on the bent member and raises the moment.',
  },
  'mechanical/A-4303': {
    figure: 'alu-plate-stress', title: 'Stress across the plate',
    labels: { b: 'd', hi: 'f_1', t: 't' },
    caption: 'Enter the largest compressive stress and its ratio to the stress at the other edge.',
  },
  'mechanical/A-5001': {
    figure: 'alu-plates', title: 'Plates held along one or two edges',
    labels: { b: 'b', t: 't' },
    caption: 'On the left an outstand held along one edge, on the right a wall held along both edges.',
  },
  'mechanical/A-5005': {
    figure: 'alu-plate-pressure', title: 'Plate held along its edges',
    labels: { a: 'a', b: 'b', p: 'p', w: 'w' },
    caption: 'The plate spans mainly over its short side.',
  },
  'mechanical/A-5101': {
    figure: 'alu-rib-plate', title: 'Plate with ribs along the force',
    labels: { N: 'N_Ed', L: 'L', b: 'b', t: 't' },
    caption: 'The ribs act as columns. The plate between them holds them back when they start to bow.',
  },
  'mechanical/A-5103': {
    figure: 'alu-rib-shear', title: 'Ribbed plate in shear',
    labels: { V: 'V_Ed', L: 'L', b: 'b', p: 'p' },
    caption: 'The shear acts along all four edges. The plate can buckle between the ribs or together with them.',
  },
  'mechanical/A-5104': {
    figure: 'alu-rib-plate', title: 'Plate with ribs along the force',
    labels: { L: 'L', b: 'b', t: 't' },
    caption: 'The panel is stiff along the ribs and soft across them. A hollow or corrugated panel is stiff in the same direction.',
  },
  'mechanical/A-5105': {
    figure: 'alu-hollow-deck', title: 'Decks with upright and sloping webs',
    labels: { t1: 't_1', t2: 't_2', tw: 't_w', h: 'h', p: 'p' },
    caption: 'Upright webs bend like the posts of a frame. Sloping webs work like the bars of a truss.',
  },
  'mechanical/A-5201': {
    figure: 'alu-girder', title: 'Plate girder',
    labels: { hw: 'h_w', tw: 't_w', bf: 'b_f1', tf: 't_f1' },
    caption: 'The upper flange is the pressed one. Stiffeners divide the web into bays.',
  },
  'mechanical/A-5203': {
    figure: 'alu-girder', title: 'Plate girder with stiffeners',
    labels: { a: 'a', hw: 'h_w', tw: 't_w', bf: 'b_f', tf: 't_f' },
    caption: 'Shear folds the web along the dashed lines. The bands between the folds then work in tension.',
  },
  'mechanical/A-5204': {
    figure: 'alu-web-load', title: 'Web under a point load',
    labels: { F: 'F_Ed', ss: 's_s', hw: 'h_w', tw: 't_w', tf: 't_f', bf: 'b_f' },
    caption: 'The flange spreads the force into the web. A rib along the web, not drawn here, keeps the web below the load from folding.',
  },
  'mechanical/A-5206': {
    figure: 'alu-girder', title: 'Plate girder',
    labels: { a: 'a', hw: 'b_w', tw: 't_w' },
    caption: 'The pressed flange pushes on the web as the girder bends. Stiffeners hold the web straight.',
  },
  'mechanical/A-5207': {
    figure: 'alu-corrugated', title: 'Girder with a folded web',
    labels: { hw: 'h_w', b1: 'b_1', t1: 't_1', a0: 'a_0', a1: 'a_1', a2: 'a_2', d: 'd' },
    caption: 'The folds keep the thin web from buckling. Along the girder the web gives way like an accordion.',
  },
  'mechanical/A-5208': {
    figure: 'alu-girder', title: 'Girder web with upright stiffeners',
    labels: { a: 'b', hw: 'd', tw: 't' },
    caption: 'The stiffeners split the thin web into shorter panels.',
  },
  'mechanical/A-5301': {
    figure: 'alu-girder', title: 'Stiffeners across the web',
    labels: { a: 'a', hw: 'h_w', tw: 't_w' },
    caption: 'The stiffeners stop the folds of the web and carry the upright part of the tension bands.',
  },
  'mechanical/A-5302': {
    figure: 'alu-girder', title: 'Upright stiffeners',
    labels: { a: 's', hw: 'h' },
    caption: 'The stiffener must be stiff enough to keep the web straight along its line.',
  },
  'mechanical/A-5304': {
    figure: 'alu-girder', title: 'Upright stiffeners',
    labels: { a: 'b', hw: 'd', tw: 't' },
    caption: 'The stiffener must be stiff enough to keep the web straight along its line.',
  },
  'mechanical/A-6001': {
    figure: 'lap-shear', title: 'Bolt or rivet in shear',
    labels: { F: 'N_v', d: 'd', t: 't_s' },
    caption: 'With one shear plane the thinner of the two parts counts for bearing.',
  },
  'mechanical/A-6005': {
    figure: 'lap-shear', title: 'Bolt in shear and bearing',
    labels: { F: 'N_v', d: 'd', t: 't_s' },
    caption: 'With one shear plane the thinner of the two parts counts for bearing.',
  },
  'mechanical/A-6007': {
    figure: 'hole-pattern', title: 'Distances of the holes',
    labels: { e1: 'e_1', e2: 'e_2', p1: 's_1', p2: 's_2', d0: 'd_0' },
    caption: 'Distances with index 1 run along the force, those with index 2 across it.',
  },
  'mechanical/A-6008': {
    figure: 'fillet-section', title: 'Leg of the fillet weld',
    labels: { leg: 'h_f' },
    caption: 'The leg must not be small against the thinner plate, or the weld does not fuse well.',
  },
  'mechanical/A-6101': {
    figure: 'lap-shear', title: 'Bolt in shear and bearing',
    labels: { F: 'F_v', d: 'd', t: 't' },
    caption: 'With one shear plane the thinner part counts for bearing.',
  },
  'mechanical/A-6103': {
    figure: 'hole-pattern', title: 'Distances of the holes',
    labels: { e1: 'e_1', e2: 'e_2', p1: 'p_1', p2: 'p_2', d0: 'd_0' },
    caption: 'Distances with index 1 run along the force, those with index 2 across it.',
  },
  'mechanical/A-6104': {
    figure: 'lap-shear', title: 'Fastener in shear',
    labels: { F: 'F_Ed', d: 'd', t: 't' },
    caption: 'The rivet can shear off between the plates, or the hole can stretch.',
  },
  'mechanical/A-6105': {
    figure: 'lap-shear', title: 'Bolt that clamps two plates',
    labels: { F: 'F_v' },
    caption: 'Friction between the plates carries the force, so the bolt itself is not sheared as long as nothing slips.',
  },
  'mechanical/A-6106': {
    figure: 'block-shear', title: 'Block that tears out',
    labels: { Ant: 'A_nt', Anv: 'A_nv', N: 'V_Ed' },
    caption: 'The metal tears across the last holes and shears along the lines of bolts.',
  },
  'mechanical/A-6107': {
    figure: 'lap-shear', title: 'Lap joint with one bolt',
    labels: { F: 'F_Ed', d: 'd', t: 't' },
    caption: 'In a single lap the two forces do not lie on one line, so the joint tilts and the bolt is pulled as well.',
  },
  'mechanical/A-6108': {
    figure: 'alu-pin', title: 'Pin with three plates',
    labels: { F: 'F_Ed', d: 'd', t1: 't_1', t2: 't_2', e: 'e' },
    caption: 'The pin bends between the plates. Wide gaps and thick plates make the moment larger.',
  },
  'mechanical/A-6109': {
    figure: 't-stub', title: 'Plate pulled by its web',
    labels: { T: 'F_Ed', B: 'F_t', q: 'Q', a: 'e', b: 'm', t: 't_f' },
    caption: 'The plate bends and its edges press on the support. Q is the sum of the forces at both edges.',
  },
  'mechanical/A-6110': {
    figure: 't-stub', title: 'T-stub in tension',
    labels: { T: 'F_Ed', B: 'B_u', q: 'Q', a: 'e', b: 'm', t: 't_f' },
    caption: 'The plate bends and its edges press on the support. Q is the sum of the forces at both edges.',
  },
  'mechanical/A-6202': {
    figure: 'alu-stagger', title: 'Zigzag line through staggered holes',
    labels: { d: 'D_h', p: 'g', s: 's' },
    caption: 'The plate tears along the line with the smallest net width.',
  },
  'mechanical/A-6206': {
    figure: 'alu-screw-chase', title: 'Screw in its groove',
    labels: { w: 'w_i', Le: 'L_e', tw: 't_w', d: 'd_c', T: 'T' },
    caption: 'The threads cut into the ribs of both walls. The pull bends the walls apart, and then the thread in the walls strips.',
  },
  'mechanical/A-7104': {
    figure: 'sn-curve', title: 'What the class means',
    labels: { fat: 'FAT', m: 'm_1' },
    caption: SN + 'The class is the stress range that the weld stands for two million cycles.',
  },
  'mechanical/A-7105': {
    figure: 'sn-curve', title: 'Curve of the weld',
    labels: { fat: 'FAT_d' },
    caption: SN + 'Each stress range uses up a part of the life. The parts are added up and compared with the limit.',
  },
  'mechanical/A-1206': {
    figure: 'alu-haz', title: 'Metal softened by the weld',
    labels: { b: 'b_wz' },
    caption: 'The hatched metal is softer. Enter its width in the plate that you check.',
  },
  'mechanical/A-1609': {
    figure: 'alu-plates', title: 'Width and thickness of a plate',
    labels: { b: 'b', t: 't' },
    caption: 'On the left a flange held along one edge, on the right a wall held along both edges. The corners do not count in the width.',
  },
  'mechanical/A-2302': {
    figure: 'column-buckling', title: 'Column that bows out',
    labels: { N: 'P_r' },
    caption: 'The slenderness is the length between the supports over the radius of gyration for the same axis.',
  },
  'mechanical/A-2303': {
    figure: 'alu-channel', title: 'Section that twists',
    labels: { y0: 'y_o' },
    caption: 'The load acts at the centroid O. The section twists about the shear centre S. The y-axis is the axis of symmetry.',
  },
  'mechanical/A-3205': {
    figure: 'i-section', title: 'Section of the beam',
    labels: {},
    caption: 'The flanges and the web each have a strength of their own. Their shares add up to the moment for local buckling.',
  },
  'mechanical/A-3206': {
    figure: 'beam-ltb', title: 'Beam that moves sideways',
    labels: { Lb: 'L_b' },
    caption: 'Seen from above. The compression flange bows sideways between its braces and the beam twists.',
  },
  'mechanical/A-3207': {
    figure: 'alu-angle-beam', title: 'Angle that bends',
    labels: { b: 'b', t: 't', M: 'M_r' },
    caption: 'Bent about an axis along a leg. Here the tip of the upright leg is in compression.',
  },
  'mechanical/A-3405': {
    figure: 'alu-girder', title: 'Web in shear',
    labels: { hw: 'b', tw: 't' },
    caption: 'A thin web buckles in slanted folds. This calculation takes a web without stiffeners.',
  },
  'mechanical/A-3604': {
    figure: 'alu-shell', title: 'Round tube in torsion',
    labels: { t: 't', l: 'L_s', tau: 'F_a' },
    caption: 'The shear stress makes a thin wall buckle in slanted waves.',
  },
  'mechanical/A-4407': {
    figure: 'alu-beam-brace', title: 'Braces of a beam',
    labels: { Lbr: 'L_br', P: 'P_br' },
    caption: 'Seen from above. Each brace holds the compression flange where it wants to bow out.',
  },
  'mechanical/A-6205': {
    figure: 'alu-sheet-screw', title: 'Screw through two parts',
    labels: { Fv: 'V_r', t: 't_1', ts: 't_2', d: 'D' },
    caption: 'The parts slide against each other. The screw presses on the holes and tilts.',
  },
  'mechanical/A-6409': {
    figure: 'fillet-section', title: 'Section of a fillet weld',
    labels: { leg: 'S_w', throat: 'S_we' },
    caption: 'The base metal fails along the leg, the weld metal across its throat.',
  },
  'mechanical/A-1008': {
    figure: 'column-buckling', title: 'Length of a member',
    labels: { Le: 'l_ef' },
    caption: 'The slenderness is the effective length over the radius of gyration.',
  },
  'mechanical/A-2408': {
    figure: 'column-buckling', title: 'Column that bows out',
    labels: { Le: 'L_e', N: 'N_c' },
    caption: 'Take the direction with the larger length over radius of gyration.',
  },
  'mechanical/A-2409': {
    figure: 'alu-shell', title: 'Tube pressed along its axis',
    labels: { t: 't' },
    caption: 'A thin wall folds into small dents before the metal yields.',
  },
  'mechanical/A-2505': {
    figure: 'alu-built-up', title: 'Built-up columns',
    labels: { N: 'N', h0: 'b', a: 'l_b' },
    caption: 'On the left a laced column, on the right one with battens.',
  },
  'mechanical/A-3303': {
    figure: 'beam-ltb', title: 'Compression flange held at points',
    labels: { Lb: 'l_ef' },
    caption: 'Seen from above. Between two supports the flange can bow sideways.',
  },
  'mechanical/A-5305': {
    figure: 'alu-girder', title: 'Web with stiffeners',
    labels: { a: 'a', hw: 'h', tw: 't' },
    caption: 'The stiffeners split the thin web into shorter panels. Each panel is checked on its own.',
  },
  'mechanical/A-8306': {
    figure: 'alu-contact', title: 'Aluminium kept apart from another metal',
    labels: {},
    caption: 'With full insulation no current flows, and the area ratio no longer matters.',
  },
  'mechanical/A-9409': {
    figure: 'alu-mullion', title: 'Mullion between two floors',
    labels: { l: 'L', q: 'w' },
    caption: 'The wind bends the mullion. The glass and its seals can only follow a small movement.',
  },
  'mechanical/A-3502': {
    figure: 'alu-web-load', title: 'Web under a point load',
    labels: { F: 'F', ss: 'N', hw: 'h', tw: 't' },
    caption: 'The load presses on a short length of the web. A thin web folds there.',
  },
  'mechanical/A-6203': {
    figure: 'alu-hollow-rivet', title: 'Rivet with a hollow end',
    labels: { d: 'd', c: 'c', F: 'P' },
    caption: 'The solid part of the shank must reach past the plane between the sheets.',
  },
  'mechanical/A-6301': {
    figure: 'lap-shear', title: 'Bolt or rivet in single shear',
    labels: { F: 'V', d: 'd', t: 't' },
    caption: 'The fastener can shear off, or its shank can crush the plate.',
  },
  'mechanical/A-6302': {
    figure: 'hole-pattern', title: 'Distances of the holes',
    labels: { e1: 'e', p1: 's', d0: 'd_h' },
    caption: 'The force acts along the row. The edge distance runs from the centre of the hole.',
  },
  'mechanical/A-6401': {
    figure: 'butt-weld', title: 'Forces on the butt weld',
    labels: { t: 't', L: 'L', N: 'N', V: 'V', M: 'M' },
    caption: 'The soft zones lie on both sides of the weld and need a check of their own.',
  },
  'mechanical/A-6402': {
    figure: 'fillet-section', title: 'Section of the fillet weld',
    labels: { leg: 'h_f' },
    caption: 'The code takes the throat as 0.7 times the leg.',
  },
  'mechanical/A-6403': {
    figure: 'alu-haz', title: 'Where the soft metal can break',
    labels: { leg: 'h_f', t1: 't', N: 'N' },
    caption: 'The dashed line 1 is the section through the plate at the weld toe. Line 2 is the leg face where the weld joins the plate.',
  },
  'mechanical/A-6405': {
    figure: 'butt-weld', title: 'Forces on the butt weld',
    labels: { t: 't', L: 'L_w', N: 'N_Ed', V: 'V_Ed' },
    caption: 'One force acts across the weld, the other along it.',
  },
  'mechanical/A-6406': {
    figure: 'fillet-stress', title: 'Stresses on the throat',
    labels: { sigma_perp: 'σ_⊥', tau_perp: 'τ_⊥', tau_par: 'τ_∥' },
    caption: 'The forces are resolved on the throat, the smallest section of the weld.',
  },
  'mechanical/A-6407': {
    figure: 'alu-haz', title: 'Where the soft metal can break',
    labels: { leg: 'g', N: 'N_Ed' },
    caption: 'The soft metal can break through the plate at the weld toe or along the leg of the weld.',
  },
  'mechanical/A-6410': {
    figure: 'fillet-section', title: 'Leg of the fillet weld',
    labels: { leg: 'z' },
    caption: 'The leg sets the throat of the weld and the length of soft metal beside it.',
  },
  'mechanical/A-6412': {
    figure: 'fillet-section', title: 'Leg of the fillet weld',
    labels: { leg: 'g' },
    caption: 'The weld can break through its throat or along its leg in the softened plate.',
  },
  'mechanical/A-6413': {
    figure: 'weld-group', title: 'Welds and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M' },
    caption: 'Loads act in the plane of the welds. The end farthest from the centroid is stressed most.',
  },
  'mechanical/A-6501': {
    figure: 'bonded-lap', title: 'Glued lap joint',
    labels: { F: 'F_Ed', l: 'L', t: 't' },
    caption: 'The sketch shows a single lap and a scarf joint. This check is for laps in shear.',
  },
  'mechanical/A-6502': {
    figure: 'alu-hybrid-joint', title: 'Welds and bolts in one joint',
    labels: { F: 'F_Ed' },
    caption: 'Welds are stiff. Bolts help only if friction makes them just as stiff.',
  },
  'mechanical/A-6503': {
    figure: 'alu-joint-curves', title: 'Joint and member compared',
    labels: { Me: 'M_e', Mu: 'M_u', te: 'θ_e', tu: 'θ_u', Mj: 'M_j', tj: 'θ_j' },
    caption: 'This joint is softer, weaker and breaks earlier than the member, but it is stronger than M_e.',
  },
  'mechanical/A-7001': {
    figure: 'alu-sn', title: 'Fatigue strength curve',
    labels: { C: 'Δσ_C', D: 'Δσ_D', L: 'Δσ_L', m1: 'm_1', m2: 'm_2' },
    caption: 'On logarithmic axes the curve is a straight line. Plain members have the same slope on both sides of the limit, so there the bend disappears.',
  },
  'mechanical/A-7002': {
    figure: 'alu-sn', title: 'Fatigue strength curve',
    labels: { C: 'Δσ_C', D: 'Δσ_D', L: 'Δσ_L', m1: 'm_1', m2: 'm_2' },
    caption: 'The category is the stress range that the detail stands for two million cycles. Beyond the limit the curve is flatter.',
  },
  'mechanical/A-7003': {
    figure: 'alu-sn', title: 'Fatigue strength curve',
    labels: { C: 'Δσ_C', D: 'Δσ_D', L: 'Δσ_L', m1: 'm_1', m2: 'm_2' },
    caption: 'The category is the stress range that the joint stands for two million cycles. Beyond the limit the curve is flatter.',
  },
  'mechanical/A-7004': {
    figure: 'alu-sn', title: 'Fatigue strength curve',
    labels: { C: 'Δσ_C', D: 'Δσ_D', L: 'Δσ_L', m1: 'm_1', m2: 'm_2' },
    caption: 'The category is the stress range that the flange stands for two million cycles. Beyond the limit the curve is flatter.',
  },
  'mechanical/A-7005': {
    figure: 'lap-shear', title: 'Plates at the bolt',
    labels: { F: 'Δ N' },
    caption: 'The force in the plates goes up and down. With preload it passes by friction, without preload through the bolt. The sketch shows one lap.',
  },
  'mechanical/A-7006': {
    figure: 'alu-sn', title: 'Fatigue strength curve',
    labels: { C: 'Δσ_C', D: 'Δσ_D', L: 'Δσ_L', m1: 'm_1' },
    caption: 'Read from the stress range to the number of cycles, or back. Below the cut-off limit a cycle does no damage.',
  },
  'mechanical/A-7014': {
    figure: 'alu-sn', title: 'Curve after the treatment',
    labels: { C: 'Δ σ_C,i', D: 'Δ σ_D,i', L: 'Δ σ_L,i', m1: 'm_i' },
    caption: 'The curve keeps its strength at 100 000 cycles and falls more slowly from there.',
  },
  'mechanical/A-7013': {
    figure: 'bonded-lap', title: 'Glued lap joint',
    labels: { F: 'Δ q', l: 'L', t: 't' },
    caption: 'The glue at the ends of the lap carries most of the force. The sketch shows one lap and a scarf joint. This check is for plates glued on both sides, taken one bond line at a time.',
  },
  'mechanical/A-8001': {
    figure: 'alu-hot-strength', title: 'Strength over the temperature',
    labels: { f: 'f_o', h: 'f_o,θ', T: 'θ_al' },
    caption: 'Up to about 100 °C little changes. Then the strength falls quickly, and at 550 °C nothing is left.',
  },
  'mechanical/A-8101': {
    figure: 'alu-fire-heating', title: 'Fire and metal',
    labels: { g: 'θ_g', a: 'θ_al', cr: 'θ_cr', tcr: 't_cr', t: 't' },
    caption: 'The metal follows the hot gas. The time to the critical temperature is the fire resistance.',
  },
  'mechanical/A-8102': {
    figure: 'alu-fire-heating', title: 'Fire and insulated metal',
    labels: { g: 'θ_g', a: 'θ_al', cr: 'θ_cr', tcr: 't_cr', t: 't' },
    caption: 'The protection slows the heat down. The time to the critical temperature is the fire resistance.',
  },
  'mechanical/A-8103': {
    figure: 'alu-fire-section', title: 'Outline and box',
    labels: { b: 'b', h: 'h' },
    caption: 'The fire heats the whole outline of a bare section. The dashed box is the surface of a casing, and also the part of the outline that the fire can see.',
  },
  'mechanical/A-8104': {
    figure: 'alu-fire-void', title: 'Beam above a heat screen',
    labels: { gv: 'θ_v', al: 'θ_al' },
    caption: 'The ceiling keeps the flames away. The gas above it still warms the beam slowly.',
  },
  'mechanical/A-8204': {
    figure: 'column-buckling', title: 'Column in a fire',
    labels: { N: 'N_fi,Ed' },
    caption: 'The hot column bows sideways under a lower force than the cold one.',
  },
  'mechanical/A-8301': {
    figure: 'alu-contact', title: 'Aluminium kept apart from another metal',
    labels: {},
    caption: 'The full insulation of level 3: a layer between the plates, and a sleeve and washers around the bolt.',
  },
  'mechanical/A-8302': {
    figure: 'alu-embedded', title: 'Post in concrete',
    labels: { hc: 'h_c' },
    caption: 'The coat protects the metal in the concrete and a short piece above it, where water collects.',
  },
  'mechanical/A-8304': {
    figure: 'alu-contact', title: 'Joint of two metals',
    labels: {},
    caption: 'Procedure 5 keeps the metals fully apart. Lower procedures only prime or seal the faces.',
  },
  'mechanical/A-9001': {
    figure: 'alu-ribs', title: 'Lip and rib of a flange',
    labels: { b: 'b', t: 't', c: 'c' },
    caption: 'On the left a flange at one web with a lip, on the right a flange between two webs with a rib.',
  },
  'mechanical/A-9002': {
    figure: 'alu-panel', title: 'Pitch of the panel',
    labels: { B: 'B' },
    caption: 'All moments and section moduli belong to one pitch.',
  },
  'mechanical/A-9003': {
    figure: 'alu-panel', title: 'Web of the panel',
    labels: { h: 'h', theta: 'θ', t: 't' },
    caption: 'The height of the web runs along its slope, between the bends.',
  },
  'mechanical/A-9004': {
    figure: 'alu-panel', title: 'Web of the panel over a support',
    labels: { theta: 'θ', t: 't' },
    caption: 'The support force passes through the webs. Steep webs carry more.',
  },
  'mechanical/A-9005': {
    figure: 'alu-clip', title: 'Clip of a standing seam roof',
    labels: { t1: 't_1', t2: 't_2', H: 'H', Ls: 'L_s' },
    caption: 'On the left the clip seen along the seam, on the right from the side.',
  },
  'mechanical/A-9008': {
    figure: 'alu-panel', title: 'Trapezoidal sheet',
    labels: { h: 'h', t: 't' },
    caption: 'Enter the flat width of the flange and the height of the web along its slope.',
  },
  'mechanical/A-9009': {
    figure: 'alu-seam-roof', title: 'Folded roof and its seam',
    labels: { a: 'a', ap: 'a_p', t: 't' },
    caption: 'The cleat is folded into the seam and nailed to the deck, so no nail goes through the roof sheet.',
  },
  'mechanical/A-9010': {
    figure: 'alu-roof-move', title: 'Roof sheet with one fixed point',
    labels: { L: 'L', xf: 'x_f', de: 'Δ_e1', dr: 'Δ_r1' },
    caption: 'The black support holds the sheet. All other clips let it slide, so both ends move away from the fixed point when it gets warm.',
  },
  'mechanical/A-9101': {
    figure: 'alu-folded-flange', title: 'Flange with a folded stiffener',
    labels: { bp: 'b_p', bs: 'b_s', t: 't' },
    caption: 'The flat strips beside the fold buckle first. The fold holds them until it bows itself.',
  },
  'mechanical/A-9103': {
    figure: 'alu-panel', title: 'Web of the sheeting',
    labels: { theta: 'φ', t: 't' },
    caption: 'Each sloping web carries its share of the shear force.',
  },
  'mechanical/A-9104': {
    figure: 'alu-panel', title: 'Webs over a support',
    labels: { theta: 'φ', t: 't' },
    caption: 'The support presses on the corners of the sheet. Every web takes its share.',
  },
  'mechanical/A-9106': {
    figure: 'alu-diaphragm', title: 'Roof as a deep beam',
    labels: { q: 'q_Ed', L: 'L', b: 'b', Fe: 'F_e', V: 'V_Ed' },
    caption: 'The sheeting carries the shear to the gables. The edge members carry tension and compression.',
  },
  'mechanical/A-9107': {
    figure: 'alu-sheet-screw', title: 'Screw through the sheet',
    labels: { Ft: 'F_t,Ed', Fv: 'F_v,Ed', t: 't', ts: 't_s', dw: 'd_w', d: 'd' },
    caption: 'Wind suction lifts the sheet. It can tear over the washer, or the screw can come out of the support.',
  },
  'mechanical/A-9201': {
    figure: 'alu-shell', title: 'Cylinder pressed along its axis',
    labels: { r: 'r', t: 't', l: 'l', sx: 'σ_x,Ed' },
    caption: 'The wall folds into small diamonds. Dents from fabrication make this happen earlier.',
  },
  'mechanical/A-9202': {
    figure: 'alu-shell', title: 'Cylinder under pressure from outside',
    labels: { r: 'r', t: 't', l: 'l', q: 'q_s' },
    caption: 'The wall buckles into long upright waves between the rings.',
  },
  'mechanical/A-9203': {
    figure: 'alu-shell', title: 'Cylinder with three stresses',
    labels: { r: 'r', t: 't', l: 'l', sx: 'σ_x,Ed', q: 'σ_θ,Ed', tau: 'τ_Ed' },
    caption: 'Compression, pressure from outside and shear can act at the same place.',
  },
  'mechanical/A-9204': {
    figure: 'alu-stepped-shell', title: 'Wall in steps and its plain cylinder',
    labels: { q: 'q_Ed', la: 'l_a', lb: 'l_b', lc: 'l_c', ta: 't_a', le: 'l_eff', r: 'r' },
    caption: 'The wall is divided into three parts. A plain cylinder with the thickness of the top part buckles at the same pressure.',
  },
  'mechanical/A-9206': {
    figure: 'alu-cone', title: 'Cone with its loads',
    labels: { r1: 'r_1', r2: 'r_2', be: 'β', L: 'L', t: 't', N: 'N_Ed', q: 'q_Ed' },
    caption: 'For each load the cone is replaced by a cylinder that buckles at the same stress.',
  },
  'mechanical/A-9208': {
    figure: 'alu-vessel-end', title: 'Dished and conical end',
    labels: { r: 'r', rS: 'r_S', rT: 'r_T', tT: 't_T', tC: 't_C', al: 'α' },
    caption: 'The knuckle joins the end to the cylinder. This is where the end buckles under pressure from inside.',
  },
  'mechanical/A-9304': {
    figure: 'alu-dome', title: 'Dome of triangles',
    labels: { q: 'q_k', R: 'R', s: 's' },
    caption: 'The bars form one layer. A buckle spreads over several of them.',
  },
  'mechanical/A-9306': {
    figure: 'alu-truss-types', title: 'Truss with two, three or four chords',
    labels: { h: 'h', b: 'b', t: 'θ' },
    caption: 'The chords carry the bending. The sloping braces carry the shear.',
  },
  'mechanical/A-9401': {
    figure: 'alu-mullion', title: 'Mullion between two floors',
    labels: { l: 'l', q: 'q_k', N: 'N' },
    caption: 'The wind bends the mullion. Its weight pulls when it hangs from the upper bracket.',
  },
  'mechanical/A-9402': {
    figure: 'alu-transom', title: 'Transom below a pane of glass',
    labels: { l: 'l', g: 'g_k', w: 'w_k' },
    caption: 'The glass weighs on the transom while the wind pushes it sideways.',
  },
  'mechanical/A-9403': {
    figure: 'alu-plates', title: 'Width and thickness of a wall',
    labels: { b: 'b_0', t: 't' },
    caption: 'A wall with a free edge must be much thicker than one held along both edges.',
  },
  'mechanical/A-9405': {
    figure: 'alu-sleeve', title: 'Gap between two mullions',
    labels: { d: 'd', ls: 'l_s' },
    caption: 'The sleeve guides both profiles. One of them can slide on it.',
  },
  'mechanical/A-9406': {
    figure: 'alu-spans', title: 'Mullion over two spans, drawn lying down',
    labels: { q: 'q', l: 'l_i', Ms: 'M_s', Mf: 'M_f' },
    caption: 'The moment is largest over the inner bracket.',
  },
  'mechanical/A-9407': {
    figure: 'alu-thermal-break', title: 'Two shells joined by plastic strips',
    labels: { a: 'a', e1: 'e_1', e2: 'e_2', T: 'T' },
    caption: 'The strips carry the shear flow between the shells and slip a little.',
  },
  'mechanical/A-9412': {
    figure: 'bolt-group', title: 'Fasteners and loads',
    labels: { Fx: 'V_x', Fy: 'V_y', Mz: 'T' },
    caption: 'A load beside the group also turns it. V_y counts upwards, so a load that acts down, as here, has a minus sign.',
  },
  'mechanical/A-9501': {
    figure: 'alu-form-panel', title: 'Panel from behind and in section',
    labels: { L: 'L', b: 'b', l: 'l', t: 't' },
    caption: 'The panel spans between its supports, the face plate between the ribs.',
  },
  'mechanical/A-9502': {
    figure: 'alu-form-corner', title: 'Corner form between wall and slab',
    labels: { P: 'P', a: 'a', t: 't' },
    caption: 'The end of the slab panel hangs on the tip of the corner form.',
  },
  'mechanical/A-9507': {
    figure: 'alu-waler', title: 'Walers and ties of a wall',
    labels: { a: 'a', b: 'b', N: 'N' },
    caption: 'Each tie takes the pressure on the area around it.',
  },
  'mechanical/A-9508': {
    figure: 'alu-form-stability', title: 'Formwork in the wind',
    labels: { Qw: 'Q_w', h: 'h', GR: 'G_R', QR: 'Q_R' },
    caption: 'Weight and friction keep the form in place. The wind acts at half the height.',
  },
  'mechanical/A-9601': {
    figure: 'alu-walkway', title: 'Bridge girder with people',
    labels: { L: 'L', f: 'f' },
    caption: 'A light bridge must be stiff enough not to swing with the steps of people.',
  },
  'mechanical/A-9602': {
    figure: 'alu-wheel-patch', title: 'Wheel on a deck plate',
    labels: { a: 'a', b: 'b', cx: 'c_x', cy: 'c_y', x: 'x_i', y: 'y_i', P: 'P_i' },
    caption: 'The wheel presses on a small patch. The plate bends between its supports.',
  },
  'mechanical/A-9603': {
    figure: 'alu-railing', title: 'Posts and handrail',
    labels: { a: 'a', h: 'h', q: 'q_h', M: 'M_p' },
    caption: 'Each post takes the push on one bay and bends most at its base.',
  },
  'mechanical/A-9604': {
    figure: 'alu-ladder', title: 'Ladder on a wall',
    labels: { L: 'L', al: 'α', P: 'P', x: 'x', Hw: 'H_w' },
    caption: 'The wall pushes the ladder back, and friction must hold its foot against this push.',
  },
  'mechanical/A-9605': {
    figure: 'alu-grating', title: 'Grating across and along its bars',
    labels: { s: 's', bP: 'b_P', L: 'L', P: 'P', q: 'q' },
    caption: 'Only the bars that lie fully under the single load are counted for it.',
  },
  'mechanical/D-1001': {
    figure: 'humidity-chart', title: 'State of humid air',
    labels: { t: 't', tw: 't_w', td: 't_d', W: 'W' },
    caption: 'Cooled without losing water, the air reaches the saturation line at its dew point. Cooled by evaporating water, it gets there at its wet bulb temperature.',
  },
  'mechanical/D-1004': {
    figure: 'air-coil', title: 'Water that evaporates into air',
    labels: { t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', ms: 'm_w' },
    caption: 'The air gives the heat that evaporates the water, so it gets colder and more humid at the same time.',
  },
  'mechanical/D-1007': {
    figure: 'air-mixing', title: 'Two air streams join',
    labels: { t1: 't_1', t2: 't_2', t3: 't_3', G1: 'G_1', G2: 'G_2', G3: 'G_3' },
    caption: 'The mixture lies on the straight line between the two states, nearer to the larger stream. If that line crosses saturation, fog appears.',
  },
  'mechanical/D-1008': {
    figure: 'air-coil', title: 'Air heater',
    labels: { t1: 't_1', t2: 't_2', q: 'q' },
    caption: 'The heater adds no water. The relative humidity falls because warm air can hold more.',
  },
  'mechanical/D-1009': {
    figure: 'air-coil', title: 'Cooling coil',
    labels: { t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', qc: 'q', mw: 'm_w' },
    caption: 'Below its dew point the air loses water on the cold surface. The condensation adds to the duty of the coil.',
  },
  'mechanical/D-1010': {
    figure: 'air-coil', title: 'Humidifier in a duct',
    labels: { t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', ms: 'm_w' },
    caption: 'Steam brings its own heat and hardly changes the temperature. Water takes its heat from the air and cools it.',
  },
  'mechanical/D-1103': {
    figure: 'sorption-curve', title: 'Grain in balance with air',
    labels: { X: 'X_e', h: 'φ_e', t: 't' },
    caption: 'The grain dries only down to the curve. In warmer air of the same humidity it holds less water.',
  },
  'mechanical/D-1105': {
    figure: 'board-shrink', title: 'Board before and after drying',
    labels: { b1: 'b_1', b2: 'b_2', db: 'Δ b', X1: 'X_1', X2: 'X_2' },
    caption: 'Below the fibre saturation the board gets narrower with every percent of moisture it loses.',
  },
  'mechanical/D-1205': {
    figure: 'evaporator-body', title: 'Pressure below the surface',
    labels: { H: 'H', p0: 'p_0', pb: 'p_b', tS: 't_h' },
    caption: 'Each layer of liquid boils at the pressure on it, so the lower tubes work with a smaller temperature difference.',
  },
  'mechanical/D-2001': {
    figure: 'evaporator-body', title: 'Single effect evaporator',
    labels: { F: 'F', V: 'V', S: 'S', L: 'L', t1: 't_1', tS: 't_S', A: 'A' },
    caption: 'Steam condenses outside the tubes and boils the solution inside. About one kilogram of steam drives off one of water, less if the feed is cold.',
  },
  'mechanical/D-2004': {
    figure: 'evaporator-body', title: 'Batch in an evaporator',
    labels: { F: 'F', V: 'R_1', L: 'P', t1: 't_1', tS: 't_S', A: 'A' },
    caption: 'The vapour takes the water away and the solids stay behind. As the liquor thickens it boils hotter and the evaporation slows down.',
  },
  'mechanical/D-2007': {
    figure: 'pool-surface', title: 'Air over calm water',
    labels: { ts: 't_s', ta: 't_a', Wa: 'W_a', va: 'v_a', mA: 'm_A', A: 'A', hd: 'h_d' },
    caption: 'The air at the surface is saturated. The drier and faster the air above it, the more water it takes.',
  },
  'mechanical/D-2008': {
    figure: 'evaporation-pond', title: 'Pond in the sun',
    labels: { Q1: 'Q_1', c1: 'c_1', Q2: 'Q_2', c2: 'c_2', Ew: 'E_w', Pr: 'P_r', sg: 's_g', hb: 'h_b', A: 'A' },
    caption: 'The sun and the wind take the water. Rain and seepage work against it, and strong brine evaporates more slowly.',
  },
  'mechanical/D-2009': {
    figure: 'evaporator-body', title: 'Readings of a running evaporator',
    labels: { F: 'F', V: 'W', S: 'S', t1: 't_1', tS: 't_S', A: 'A' },
    caption: 'The feed, the vapour and two temperatures give the heat that passes the surface, and so its coefficient.',
  },
  'mechanical/D-2101': {
    figure: 'evaporator-train', title: 'Vapour heats the next effect',
    labels: { tS: 't_S', t1: 't_1', t2: 't_2', t3: 't_3', tC: 't_C' },
    caption: 'The temperature falls from effect to effect. The one with the poorest heat transfer takes the largest step.',
  },
  'mechanical/D-2105': {
    figure: 'cost-curves', title: 'Cost over the number of effects',
    labels: { Cf: 'C_f', Cs: 'C_s', Cy: 'C_y', ne: 'n_e' },
    caption: 'Each further effect saves less steam than the one before, while the plant gets dearer.',
  },
  'mechanical/D-2106': {
    figure: 'evaporator-train', title: 'Several effects',
    labels: { tS: 't_S', tC: 't_C', F: 'F', S: 'S', L: 'L' },
    caption: 'The live steam heats only the first effect; its vapour does the work again in the next one.',
  },
  'mechanical/D-2107': {
    figure: 'evaporator-train', title: 'Vapour taken from the first effect',
    labels: { S: 'S', B1: 'B_1', tC: 'V_c' },
    caption: 'Bled vapour no longer boils water in the later effects, so the steam rises a little, but less than the live steam it replaces elsewhere.',
  },
  'mechanical/D-2108': {
    figure: 'flash-chain', title: 'Condensate from tank to tank',
    labels: { m0: 'm_0', t0: 't_0', t1: 't_1', t2: 't_2', t3: 't_3', V1: 'V_1', V2: 'V_2', V3: 'V_3', ma: 'm_a', me: 'm_e' },
    caption: 'Each tank has a lower pressure than the one before. The condensate cools to its boiling point there and part of it turns to vapour. Drawn with three stages.',
  },
  'mechanical/D-2202': {
    figure: 'flash-stages', title: 'Stages with falling pressure',
    labels: { t0: 't_0', tn: 't_n', S: 'S', tS: 't_S', D: 'D', R: 'R', B: 'B', F: 'F', dts: 'Δ t_s' },
    caption: 'In each chamber a little of the brine flashes. Its vapour condenses on the tubes above and preheats the brine on the way to the heater.',
  },
  'mechanical/D-2301': {
    figure: 'vapor-recompressor', title: 'Vapour heats its own evaporator',
    labels: { t1: 't_1', G: 'G', t2: 't_2', p1: 'p_1', p2: 'p_2', Pe: 'P_e' },
    caption: 'The compressor lifts the vapour to a pressure where it condenses hotter than the liquor boils.',
  },
  'mechanical/D-2303': {
    figure: 'vapor-recompressor', title: 'Steam jet draws in vapour',
    labels: { Gv: 'G_v', t1: 't_v', t2: 't_d', p1: 'p_v', pd: 'p_d', pm: 'p_m', Gm: 'G_m', Gd: 'G_d' },
    caption: 'The motive steam sucks part of the vapour and both go into the heater together.',
  },
  'mechanical/D-2307': {
    figure: 'barometric-leg', title: 'Condenser with its leg',
    labels: { V: 'V', mc: 'm_c', tc: 't_c', to: 't_o', p: 'p', Q: 'm_l' },
    caption: 'Cold water rains through the vapour and condenses it. Water and condensate leave together, a little colder than the vapour.',
  },
  'mechanical/D-2308': {
    figure: 'barometric-leg', title: 'Barometric leg',
    labels: { p: 'p', H: 'H', d: 'd_i', Q: 'Q' },
    caption: 'The atmosphere pushes the water up into the pipe until its weight balances the vacuum. The condenser must stand higher than that.',
  },
  'mechanical/D-2309': {
    figure: 'barometric-leg', title: 'What the pump draws',
    labels: { mg: 'm_g', p: 'p', tv: 't_v', Qv: 'Q_v' },
    caption: 'Air that leaks in with the vapour cannot condense. It leaves at the top, saturated with water vapour.',
  },
  'mechanical/D-2402': {
    figure: 'film-tubes', title: 'Liquid film inside the tubes',
    labels: { F: 'F', V: 'V', G1: 'Γ_1', G2: 'Γ_2', di: 'd_i', nt: 'n_t', Fr: 'F_r' },
    caption: 'The film gets thinner on the way down, so the lower end decides whether the tubes stay wet.',
  },
  'mechanical/D-2403': {
    figure: 'forced-circulation', title: 'Circulation through a heater',
    labels: { Qc: 'Q_c', t1: 't_1', t2: 't_2', tS: 't_S', u: 'u', q: 'q' },
    caption: 'The pump sends far more liquor through the heater than evaporates. It boils only in the vessel, not in the tubes.',
  },
  'mechanical/D-2404': {
    figure: 'submerged-heater', title: 'Heater below the level',
    labels: { H: 'H', p: 'p', t1: 't_1', t2: 't_2', p2: 'p_2', L: 'L_t', u: 'u', Qc: 'Q_c', hp: 'h_p' },
    caption: 'The liquid column raises the pressure at the top of the heater, so the hot liquor boils only after it has reached the vessel.',
  },
  'mechanical/D-2405': {
    figure: 'calandria', title: 'Side view and tube sheet',
    labels: { l: 'l', Ds: 'D_s', Dd: 'D_d', n: 'n_t' },
    caption: 'The liquid boils up through the tubes and flows back through the wide downtake in the middle.',
  },
  'mechanical/D-2408': {
    figure: 'calandria', title: 'Vapour space over the tubes',
    labels: { V: 'V', D: 'D', ua: 'u_a', h: 'h_v', Ds: 'D_s' },
    caption: 'The slower the vapour rises, the more of its drops fall back into the liquid.',
  },
  'mechanical/D-2409': {
    figure: 'evaporator-body', title: 'Droplets in the vapour',
    labels: { V: 'V', L: 'x_L' },
    caption: 'The vapour tears droplets from the boiling surface. Whatever solids they hold end up in the condensate.',
  },
  'mechanical/D-2410': {
    figure: 'submerged-burner', title: 'Hot gas in the liquid',
    labels: { Qf: 'Q_f', G: 'G', W1: 'W_1', t: 't', V: 'V', W2: 'W_2', F: 'F', tf: 't_f', L: 'L' },
    caption: 'The bubbles carry the vapour away, so the liquid evaporates well below its boiling point.',
  },
  'mechanical/D-3001': {
    figure: 'mixed-crystallizer', title: 'Crystallizer',
    labels: { F: 'F', W: 'W', C: 'C', L: 'L' },
    caption: 'The solution keeps as much salt as it can hold at the end; the rest leaves as crystals, a hydrate with its bound water.',
  },
  'mechanical/D-3003': {
    figure: 'mixed-crystallizer', title: 'Crystallizer under vacuum',
    labels: { F: 'F', W: 'W', C: 'C', L: 'L', tP: 't_P' },
    caption: 'The hot feed boils under vacuum. The vapour takes its heat away, and the cold, more concentrated solution drops its salt.',
  },
  'mechanical/D-3007': {
    figure: 'mixed-crystallizer', title: 'Second liquid added to the solution',
    labels: { F: 'A_s', C: 'C', L: 'm_l', V: 's_u' },
    caption: 'The antisolvent lowers the solubility and also dilutes the solution. Up to a certain amount the first effect is stronger.',
  },
  'mechanical/D-3009': {
    figure: 'eutectic-diagram', title: 'Cooling a melt',
    labels: { xE: 'x_E', xL: 'x_L', xF: 'x_F' },
    caption: 'Crystals of the pure product form while the liquor moves down the melting line. At the eutectic the rest freezes as a whole.',
  },
  'mechanical/D-3011': {
    figure: 'solubility-cross', title: 'Two forms, two solubility curves',
    labels: { tx: 't_x', sx: 's_x', t: 't', sa: 's_a', sb: 's_b' },
    caption: 'The form with the lower solubility is the stable one. At the crossing the two change places.',
  },
  'mechanical/D-3101': {
    figure: 'nucleus-barrier', title: 'Work to form a nucleus',
    labels: { rc: 'r_c', Ec: 'E_c', g: 'γ', dg: 'Δ g' },
    caption: 'The surface costs work, the volume gives it back. Only nuclei beyond the peak grow by themselves.',
  },
  'mechanical/D-3104': {
    figure: 'growth-film', title: 'Concentration in front of a crystal',
    labels: { cb: 'c_b', ci: 'c_i', cs: 'c_s', kd: 'k_d', k1: 'k_1' },
    caption: 'The solute passes the film and then enters the lattice. The larger drop belongs to the slower step.',
  },
  'mechanical/D-3201': {
    figure: 'mixed-crystallizer', title: 'Mixed crystallizer',
    labels: { V: 'V', Q: 'Q' },
    caption: 'Crystals of all ages float in the vessel and leave with the slurry. Few stay long enough to grow large, which makes the size distribution.',
  },
  'mechanical/D-3202': {
    figure: 'log-line', title: 'Population density over the size',
    labels: { top: 'n_0', LD: 'L_D' },
    caption: 'The slope gives the growth rate and the value at size zero the number of nuclei.',
  },
  'mechanical/D-3301': {
    figure: 'mixed-crystallizer', title: 'Heat balance of a crystallizer',
    labels: { F: 'F', W: 'W', q: 'q', C: 'C', tP: 't_P' },
    caption: 'Cooling and crystallizing set heat free. It leaves through a cooler or with the vapour.',
  },
  'mechanical/D-3302': {
    figure: 'mixed-crystallizer', title: 'Batch that is cooled',
    labels: { q: 'q_1', C: 'C', V: 'm' },
    caption: 'The heat leaves through the wall. It comes from the cooling solution and from the crystals that form.',
  },
  'mechanical/D-3304': {
    figure: 'forced-circulation', title: 'Crystallizer with circulation',
    labels: { Qc: 'Q_c', q: 'q', u: 'u' },
    caption: 'Each pass through the heater or cooler makes only a small supersaturation. A greater flow keeps it below the point where nuclei form.',
  },
  'mechanical/D-3308': {
    figure: 'cake-wash', title: 'Washing on the filter',
    labels: { Rw: 'R_w', xw: 'x_w', ms: 'm_s', kr: 'k_r', xn: 'x_n' },
    caption: 'The cake keeps some liquor between the crystals. Each wash dilutes it, and what is left dries on the crystals.',
  },
  'mechanical/D-3309': {
    figure: 'scraped-pipe', title: 'Double pipe with scrapers',
    labels: { F: 'F', t1: 't_1', t2: 't_2', t3: 't_3', t4: 't_4', di: 'd_i', Lt: 'L_t', Ps: 'P_s' },
    caption: 'The blades keep the cold wall free of crystals. Coolant runs against the slurry.',
  },
  'mechanical/D-4001': {
    figure: 'wet-surface', title: 'Wet surface in hot air',
    labels: { ta: 't_a', u: 'u', ts: 't_s', Rc: 'R_c', A: 'A', qA: 'q_A' },
    caption: 'The heat of the air goes into evaporation, so the surface stays at the wet bulb temperature while it is wet.',
  },
  'mechanical/D-4004': {
    figure: 'drying-curve', title: 'Drying curve',
    labels: { Rc: 'R_c', X1: 'X_1', Xc: 'X_c', X2: 'X_2', Xe: 'X_e' },
    caption: 'Read from right to left: the rate stays constant down to the critical moisture, then falls and ends at the equilibrium moisture.',
  },
  'mechanical/D-4005': {
    figure: 'drying-curve', title: 'Drying rate from weighings',
    labels: { Rc: 'N_c', X1: 'X_1', Xc: 'X_c', X2: 'X_2', Xe: 'X_0' },
    caption: 'The critical moisture lies where the line of the falling rate meets the constant rate.',
  },
  'mechanical/D-4006': {
    figure: 'slab-diffusion', title: 'Moisture inside a slab',
    labels: { L: 'L', Xe: 'X_e', X1: 'X_1', D: 'D' },
    caption: 'The faces dry at once while the middle stays moist. With drying on both faces the way is half the thickness.',
  },
  'mechanical/D-4007': {
    figure: 'moisture-decay', title: 'Moisture over the time',
    labels: { X0: 'X_0', Xe: 'X_e', X2: 'X_2', t2: 't_2' },
    caption: 'The moisture ratio is the distance to the equilibrium over the distance at the start.',
  },
  'mechanical/D-4008': {
    figure: 'log-line', title: 'Line through the logarithms',
    labels: { top: 'a_H', slope: 'k_H' },
    caption: 'On a logarithmic axis the Henderson-Pabis model is a straight line over the time.',
  },
  'mechanical/D-4009': {
    figure: 'slab-diffusion', title: 'Way of the moisture',
    labels: { L: 'L', D: 'D_1' },
    caption: 'The moisture in the middle has the longest way to the surface. In a slab that dries on both sides it is half the thickness.',
  },
  'mechanical/D-4011': {
    figure: 'wet-surface', title: 'Air along a wet surface',
    labels: { ta: 't_a', u: 'v_a', ts: 't_w', Rc: 'N_c', qA: 'j_q' },
    caption: 'The wet surface takes the wet bulb temperature; the difference to the air drives the heat.',
  },
  'mechanical/D-4012': {
    figure: 'through-bed', title: 'Air through the layer',
    labels: { GA: 'G_A', t1: 't_1', W1: 'W_1', t2: 't_2', z: 'z', dp: 'd_p' },
    caption: 'All of the surface of the particles meets the air, so a layer dries much faster than under air along its top.',
  },
  'mechanical/D-4101': {
    figure: 'dryer-balance', title: 'Dryer with air heater',
    labels: { F: 'F', x1: 'x_1', P: 'P', x2: 'x_2', t0: 't_0', t1: 't_1', t2: 't_2', W2: 'W_2', qh: 'q_h', mv: 'm_v' },
    caption: 'The air brings the heat and carries the water away. Drawn for counterflow; the balance is the same for parallel flow.',
  },
  'mechanical/D-4102': {
    figure: 'dryer-balance', title: 'Temperatures of the air',
    labels: { t0: 't_0', t1: 't_1', t2: 't_2', mv: 'm_v' },
    caption: 'Of the heat that raised the air from ambient to inlet temperature, the dryer uses only the drop to the outlet.',
  },
  'mechanical/D-4103': {
    figure: 'recirculating-dryer', title: 'Part of the exhaust goes back',
    labels: { t0: 't_0', W0: 'W_0', G0: 'G_0', t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', r: 'r', q: 'q', mv: 'm_v' },
    caption: 'Only the air that leaves the stack must be replaced and heated from cold. The rest returns warm, but moist.',
  },
  'mechanical/D-4104': {
    figure: 'reheat-stages', title: 'Heater before each stage',
    labels: { t0: 't_0', W0: 'W_0', G0: 'G_0', t1: 't_1', t2: 't_2', Wn: 'W_n', mv: 'm_v', q: 'q' },
    caption: 'The same air is heated again and again to the highest temperature the product stands, and takes up more water each time. Drawn with three stages.',
  },
  'mechanical/D-4105': {
    figure: 'recirculating-dryer', title: 'Exhaust warms the fresh air',
    labels: { t0: 't_0', tp: 't_p', t1: 't_1', t2: 't_2', t3: 't_3', qr: 'q_r', q: 'q_h' },
    caption: 'The exchanger moves heat from the exhaust to the fresh air, so the heater has less to do. The two streams do not mix.',
  },
  'mechanical/D-4106': {
    figure: 'heat-pump-dryer', title: 'Closed circuit with a heat pump',
    labels: { t2: 't_2', W2: 'W_2', tc: 't_c', t1: 't_1', W1: 'W_1', G: 'G', qe: 'q_e', mv: 'm_v', Pk: 'P_k' },
    caption: 'The cold coil dries the air, and the condenser of the same heat pump warms it again. Water leaves as liquid.',
  },
  'mechanical/D-4108': {
    figure: 'gas-loop', title: 'Loop filled with steam',
    labels: { mv: 'm_v', t1: 't_1', t2: 't_2', q: 'q', Gx: 'G_x', G: 'G_1' },
    caption: 'The steam cools down in the dryer without condensing. What evaporates from the product leaves the loop as surplus steam.',
  },
  'mechanical/D-4110': {
    figure: 'leaky-dryer', title: 'Where the air comes in',
    labels: { G1: 'G_1', t1: 't_1', t0: 't_0', Gl: 'G_l', G2: 'G_2', t2: 't_2', q1: 'q_1', ql: 'q_l', mv: 'm_v' },
    caption: 'The exhaust holds the water of the product. Its humidity tells how much air there is, and the rest leaked in.',
  },
  'mechanical/D-4201': {
    figure: 'rotary-dryer', title: 'Gas against material in the shell',
    labels: { G2: 'G', t2: 't_G', D: 'D' },
    caption: 'The shell must be wide enough that the gas does not carry fine material out.',
  },
  'mechanical/D-4202': {
    figure: 'rotary-dryer', title: 'Heat passes in the whole volume',
    labels: { G2: 'G_c', D: 'D', L: 'L', Ua: 'U_a' },
    caption: 'The raining material takes up the heat, so the coefficient counts per volume of the shell.',
  },
  'mechanical/D-4203': {
    figure: 'rotary-dryer', title: 'Three zones of the shell',
    labels: { F: 'L_s', G2: 'G', t2: 't_G2', t1: 't_G1', tS1: 't_S1', tS2: 't_S2', n1: 'n_1', n2: 'n_2', n3: 'n_3', tA: 't_A', tB: 't_B', L: 'L' },
    caption: 'From the left: the feed warms up, the water evaporates, the dry product heats up.',
  },
  'mechanical/D-4204': {
    figure: 'rotary-dryer', title: 'Way of the material',
    labels: { F: 'L_s', G2: 'G_c', L: 'L', D: 'D', N: 'N', S: 'S' },
    caption: 'Each turn lifts the material and drops it a little further down the slope. Gas against it holds it back.',
  },
  'mechanical/D-4205': {
    figure: 'rotary-dryer', title: 'Material in the shell',
    labels: { F: 'L_s', L: 'L', D: 'D', y: 'y_f' },
    caption: 'The longer the material stays, the more of the shell it fills.',
  },
  'mechanical/D-4206': {
    figure: 'rotary-flights', title: 'Lifting flights',
    labels: { D: 'D', h: 'h_f', s: 's_f', n: 'n_f', N: 'N', u: 'u_r' },
    caption: 'The flights take material from the bottom and let it rain through the gas on the way over the top.',
  },
  'mechanical/D-4207': {
    figure: 'rotary-flights', title: 'Loads of the drive',
    labels: { N: 'N', D: 'D', ml: 'm_l', Dr: 'D_g', P: 'P' },
    caption: 'Most of the power lifts the material, the rest overcomes the friction of the rings on their rollers.',
  },
  'mechanical/D-4210': {
    figure: 'steam-tube-dryer', title: 'Drum with steam tubes',
    labels: { F: 'F_1', mv: 'm_v', tv: 't_v', S: 'S', tS: 't_S', Lt: 'L_t', da: 'd_a' },
    caption: 'The heat comes from the tubes, not from the air, so only a little gas has to carry the vapour away.',
  },
  'mechanical/D-4301': {
    figure: 'tray-stack', title: 'Trays in a cabinet',
    labels: { l: 'l', z: 'z', n: 'n_t' },
    caption: 'Each tray holds a thin layer. A thicker layer means more per batch but a longer drying time.',
  },
  'mechanical/D-4302': {
    figure: 'tunnel-dryer', title: 'Trucks against the air',
    labels: { G: 'G', t1: 't_1', t2: 't_2', W2: 'W_2', X1: 'X_1', X2: 'X_2', L: 'L', us: 'u_s' },
    caption: 'The driest goods meet the hottest air. In parallel flow the air would enter on the left with the wet goods.',
  },
  'mechanical/D-4303': {
    figure: 'belt-dryer', title: 'Material on the belt',
    labels: { F: 'F_1', P: 'P_1', z: 'z', lb: 'l_b', ub: 'u_b', mv: 'm_v' },
    caption: 'The material must stay on the belt as long as it takes to dry. Depth, width and speed share the throughput.',
  },
  'mechanical/D-4306': {
    figure: 'grain-bin', title: 'Air through a deep layer',
    labels: { Q: 'Q', t1: 't_1', W1: 'W_1', t2: 't_2', phie: 'φ_e', mg: 'm_g', Pf: 'P_f', dp: 'Δ p' },
    caption: 'Dry air enters below and leaves the layer in balance with the wet grain. The bottom dries first and the top last.',
  },
  'mechanical/D-4308': {
    figure: 'solar-dryer', title: 'Collector and drying chamber',
    labels: { Hd: 'H_d', A: 'A', t0: 't_0', t1: 't_1', m1: 'm_1', mw: 'm_w' },
    caption: 'The sun warms the air under the collector, and the warm air rises through the trays.',
  },
  'mechanical/D-4401': {
    figure: 'fluid-bed-dryer', title: 'Bubbling bed on its distributor',
    labels: { F: 'F_1', x1: 'x_1', x2: 'x_2', G: 'G', t1: 't_1', tb: 't_b', u: 'u', Q2: 'Q_2', W2: 'W_2', D: 'D', dpb: 'Δ p_b' },
    caption: 'The bed is so well mixed that the product and the air leave with the temperature of the bed.',
  },
  'mechanical/D-4405': {
    figure: 'flash-dryer', title: 'Solid carried by hot gas',
    labels: { G: 'G', t1: 't_1', W1: 'W_1', Gs: 'G_s', L: 'L', di: 'd_i', t2: 't_2', W2: 'W_2', u1: 'u_1', up: 'u_p' },
    caption: 'The gas lifts the powder and dries it on the way up. It must stay faster than the largest particles settle.',
  },
  'mechanical/D-4503': {
    figure: 'paddle-dryer', title: 'Bed in a heated vessel',
    labels: { yf: 'y_f', hb: 'h_b', di: 'd_i', L: 'L', p: 'p', tW: 't_W', tv: 't_v' },
    caption: 'Only the wall below the bed passes heat to the product. The vacuum lets the water boil at a low temperature.',
  },
  'mechanical/D-4505': {
    figure: 'drum-pair', title: 'Film on two hot drums',
    labels: { F: 'F', tF: 't_F', mv: 'm_v', tS: 't_s', tv: 't_v', D: 'D', N: 'N', d: 'δ_f' },
    caption: 'The feed dries within less than one turn and a knife scrapes the dry film off.',
  },
  'mechanical/D-4601': {
    figure: 'desiccant-wheel', title: 'Wheel between two air streams',
    labels: { G: 'G', t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', Gr: 'G_r', t0: 't_0', tr: 't_r', Qr: 'Q_r', t3: 't_3', W3: 'W_3' },
    caption: 'The upper air leaves drier and warmer. The hot lower air drives the water out of the wheel again.',
  },
  'mechanical/D-4603': {
    figure: 'gas-loop', title: 'Solvent condensed out of the loop',
    labels: { mv: 'm_v', t1: 't_1', Y1: 'Y_1', t2: 't_2', Y2: 'Y_2', qk: 'q', mr: 'm_r', G: 'G', Gp: 'G_p' },
    caption: 'The gas gives up the solvent in the condenser and is heated again. What the condenser leaves in the gas goes round with it.',
  },
  'mechanical/D-5002': {
    figure: 'ternary-diagram', title: 'Mixture between two layers',
    labels: { F: 'F', S: 'S', M: 'M', R: 'R', E: 'E' },
    caption: 'The mixture lies on the line between the streams and on the tie line between the layers. The nearer it lies to one end, the more of that layer there is.',
  },
  'mechanical/D-5102': {
    figure: 'crosscurrent-stages', title: 'Fresh solvent in every stage',
    labels: { XF: 'X_F', XR: 'X_R', S1: 'S_1', Y1: 'Y_1' },
    caption: 'Each stage takes the same share of what is left. The later extracts are therefore thinner and thinner.',
  },
  'mechanical/D-5103': {
    figure: 'countercurrent-stages', title: 'Stages in counterflow',
    labels: { Z1: 'X_F', Z2: 'X_R', Zo: 'Y_E', Zo2: 'Y_S', N: 'N' },
    caption: 'The poorest raffinate meets the cleanest solvent, and the solvent leaves in contact with the rich feed.',
  },
  'mechanical/D-5106': {
    figure: 'stage-steps', title: 'Stages between two lines',
    labels: { XR: 'X_R', XF: 'X_F', YS: 'Y_S', YE: 'Y_E' },
    caption: 'Each step is one stage. With less solvent the operating line gets steeper until it touches the curve at the feed.',
  },
  'mechanical/D-5108': {
    figure: 'scrubbed-cascade', title: 'Feed in the middle',
    labels: { S: 'S', W: 'W', mA: 'm_A', mB: 'm_B', yA: 'y_A', yB: 'y_B', f: 'f', N: 'N' },
    caption: 'Substance A leaves with the solvent on the left. The scrub liquid takes back what the solvent has of B.',
  },
  'mechanical/D-5201': {
    figure: 'mixer-settler', title: 'Mixer in front of its settler',
    labels: { QC: 'Q_C', QD: 'Q_D', n: 'n_r', V: 'V', DT: 'D_T', Di: 'D_i', dvs: 'd_vs' },
    caption: 'The impeller must be fast enough to break up the whole second liquid, but not so fast that the drops no longer settle.',
  },
  'mechanical/D-5205': {
    figure: 'mixer-settler', title: 'Solute passes between drops and liquid',
    labels: { QD: 'Q_D', n: 'n', V: 'V', DT: 'D_T', Di: 'D_i', dvs: 'd_vs', KOD: 'K_OD' },
    caption: 'Smaller drops have more surface and a thinner way inside, so the stage comes closer to equilibrium.',
  },
  'mechanical/D-5206': {
    figure: 'mixer-settler', title: 'Two layers in the settler',
    labels: { QL: 'Q_L', QH: 'Q_H', L: 'L', hL: 'h_L', hH: 'h_H', A: 'A', Q: 'Q' },
    caption: 'The band of drops gets thinner along the settler and must end before the weirs.',
  },
  'mechanical/D-5305': {
    figure: 'rotating-disc-column', title: 'Rotating disc contactor',
    labels: { QC: 'Q_C', QD: 'Q_D', DT: 'D_T', H: 'H', UC: 'U_C', UD: 'U_D' },
    caption: 'The discs break the rising liquid into drops. Too much flow of either liquid holds the drops back, and the column floods.',
  },
  'mechanical/D-5310': {
    figure: 'extraction-column', title: 'Extraction column',
    labels: { xF: 'x_F', yE: 'y_E', xR: 'x_R', yS: 'y_S', H: 'H' },
    caption: 'The solvent rises in drops through the feed. The height counts only where both liquids meet.',
  },
  'mechanical/D-6001': {
    figure: 'leaching-tank', title: 'Leaching and draining',
    labels: { mF: 'm_F', S: 'S', V: 'V', B: 'B', L: 'L' },
    caption: 'After draining, some solution clings to the solids, and its solute is lost or needs another wash.',
  },
  'mechanical/D-6002': {
    figure: 'thickener-train', title: 'Solids and wash in counterflow',
    labels: { mA: 'm_A', B: 'B', V: 'V_1', S: 'S', L: 'L', y1: 'y_1', yN: 'y_N' },
    caption: 'The cleanest liquid meets the poorest solids last. Drawn with three stages.',
  },
  'mechanical/D-6006': {
    figure: 'shrinking-core', title: 'A particle during leaching',
    labels: { d: 'd', dc: 'd_c', CA: 'C_A', kl: 'k_l', De: 'D_e', ks: 'k_s' },
    caption: 'The reagent must pass the liquid film and the leached layer before it reacts at the core. The slowest step sets the pace.',
  },
  'mechanical/D-6007': {
    figure: 'particle-bed', title: 'Liquid running through the bed',
    labels: { L: 'H', u: 'u', d: 'd_p' },
    caption: 'The weight of the liquid drives it through the narrow ways between the particles.',
  },
  'mechanical/D-6103': {
    figure: 'extractor-vessels', title: 'Two vessels in turn',
    labels: { G: 'G_c', mc: 'm_c', u: 'u', V: 'V', d: 'd_i', H: 'H', Mx: 'M_x' },
    caption: 'Carbon dioxide flows through one vessel while the other is emptied and filled. The extract drops out in the separator at a lower pressure.',
  },
  'mechanical/F-3001': {
    figure: 'cylinder-section', title: 'Section through a single-rod cylinder',
    labels: { D: 'D', d: 'd', cap: 'A_1', rod: 'A_2' },
    caption: 'Pressure on the left acts on the whole piston area A_1. On the right the rod takes up part of the piston, and only the ring A_2 is left.',
  },
  'mechanical/F-3002': {
    figure: 'cylinder-section', title: 'Pressures and force on a hydraulic cylinder',
    labels: { D: 'D', d: 'd', cap: 'p', rod: 'p_b', F: 'F_1' },
    caption: 'Drawn while pushing: the working pressure acts on the piston side, the back pressure on the ring around the rod works against it. When pulling, the two pressures change sides.',
  },
  'mechanical/F-3003': {
    figure: 'cylinder-section', title: 'Flow and speed of a hydraulic cylinder',
    labels: { D: 'D', d: 'd', qin: 'Q', v: 'v_1' },
    caption: 'The flow fills the space the piston leaves behind. The same flow on the rod side fills a smaller area, so the cylinder retracts faster than it extends.',
  },
  'mechanical/F-3004': {
    figure: 'cylinder-section', title: 'Flow into and out of a cylinder that extends',
    labels: { D: 'D', d: 'd', qin: 'Q', qout: 'Q_r1' },
    caption: 'While the cylinder extends, less oil leaves the rod side than enters the piston side. When it retracts it is the other way round, and the return line carries more than the pump delivers.',
  },
  'mechanical/F-3005': {
    figure: 'cylinder-section', title: 'Rod side connected back to the piston side',
    labels: { D: 'D', d: 'd', cap: 'p', rod: 'p_a', qin: 'Q', loop: 'Q_a', F: 'F_d' },
    caption: 'The oil leaving the rod side joins the pump flow and enters the piston side. Only the volume of the rod has to be filled by the pump, so the rod area sets the speed and the force.',
  },
  'mechanical/F-3006': {
    figure: 'cylinder-section', title: 'Bore and rod for a load',
    labels: { D: 'D', d: 'd', cap: 'p', rod: 'p_b', F: 'F' },
    caption: 'Drawn while pushing: the pressure on the piston side carries the load and the back pressure on the ring around the rod. When pulling, the two pressures change sides and the ring has to be large enough.',
  },
  'mechanical/F-3009': {
    figure: 'cylinder-section', title: 'Pressure and force while accelerating',
    labels: { D: 'D', d: 'd', cap: 'p', rod: 'p_b', F: 'F', v: 'v' },
    caption: 'Drawn while extending: the pressure on the piston has to carry the steady load, the back pressure on the ring around the rod, and the force that brings the mass up to speed. When retracting, the two sides change places.',
  },
  'mechanical/F-4203': {
    figure: 'cylinder-section', title: 'Cylinder with a throttle in its lines',
    labels: { D: 'D', d: 'd', rod: 'p_2', F: 'F', v: 'v', qin: 'Q_v' },
    caption: 'Drawn while extending with the throttle in the inlet. In the outlet the throttle sits in the line of the rod side and builds up the pressure there; as a bypass it takes part of the pump flow away before the cylinder.',
  },
  'mechanical/F-8301': {
    figure: 'cylinder-section', title: 'Cylinder as a spring of oil',
    labels: { cap: 'A_1', rod: 'A_2' },
    caption: 'With the valve closed, the oil on both sides of the piston acts as two springs that hold the mass. Each spring is as stiff as its piston area squared over its oil volume. The volumes include the lines up to the valve. The drive is softest near the middle of the stroke.',
  },
  'mechanical/F-3202': {
    figure: 'column-buckling', title: 'Extended cylinder with pivots at both ends',
    labels: { L: 'L', N: 'F' },
    caption: 'Drawn for pivots at both ends (k = 1), where the whole length between the pivots bows out. A rod end without a guide doubles the buckling length; clamping shortens it.',
  },
  'mechanical/F-4110': {
    figure: 'cylinder-section', title: 'Pressure on both sides of the piston',
    labels: { D: 'D', d: 'd', cap: 'p_1', rod: 'p_2' },
    caption: 'When the oil cannot leave the rod side freely, the smaller ring area has to balance the full piston, so the pressure there rises above the pressure on the piston side. A load that pulls the rod out adds to it.',
  },
  'mechanical/F-9101': {
    figure: 'cylinder-section', title: 'Pressure and force on a pneumatic cylinder',
    labels: { D: 'D', d: 'd', cap: 'p', F: 'F_1' },
    caption: 'Drawn while pushing: the air acts on the whole piston. When pulling, it acts on the ring around the rod only, so the force is smaller.',
  },
  'mechanical/F-9103': {
    figure: 'cylinder-section', title: 'Volumes a pneumatic cylinder fills',
    labels: { D: 'D', d: 'd', cap: 'p' },
    caption: 'On each stroke one side of the cylinder is filled with air at the supply pressure and the other side is vented. The rod side holds less, because the rod takes up room.',
  },
  'mechanical/G-1201': {
    figure: 'i-section', title: 'Welded I section',
    labels: { h: 'h', b: 'b', tf: 't_f', tw: 't_w' },
    caption: 'Two equal flanges and a centred web. The depth is measured over both flanges. Bending about the x axis is strong-axis bending; the y axis is the weak axis.',
  },
  'mechanical/G-1202': {
    figure: 'box-section', title: 'Rectangular hollow section',
    labels: { h: 'h', b: 'b', t: 't', tw: 't_w', ro: 'r_o' },
    caption: 'Depth and width are outside dimensions. A hollow section has one wall thickness and rounded corners; a box welded from plates has sharp corners and may have webs of a different thickness from the flanges.',
  },
  'mechanical/G-1203': {
    figure: 'pipe-section', title: 'Circular hollow section',
    labels: { D: 'D', t: 't' },
    caption: 'Cross section of the tube. The outside diameter and the wall thickness fix every property; the section is the same about every axis through the centre.',
  },
  'mechanical/G-3001': {
    figure: 'beam-ltb', title: 'Beam between lateral braces, seen from above',
    labels: { Lb: 'L_b' },
    caption: 'Between brace points the compression flange can bow sideways and the section twists. The unbraced length is the distance between points that stop the compression flange moving sideways or the section twisting.',
  },
  'mechanical/G-3104': {
    figure: 'beam-ltb', title: 'Beam between lateral restraints, seen from above',
    labels: {},
    caption: 'Between points of lateral restraint the compression flange can bow sideways while the section twists. The elastic critical moment M_cr measures how easily that happens for the beam\'s span, loading and restraints.',
  },
  'mechanical/G-3105': {
    figure: 'beam-ltb', title: 'Beam between lateral restraints, seen from above',
    labels: {},
    caption: 'Between points of lateral restraint the compression flange can bow sideways while the section twists. A moment that falls away from its peak between the restraints is less severe than a uniform one; the factor k_c allows for that.',
  },
  'mechanical/G-3205': {
    figure: 'beam-ltb', title: 'Beam between lateral restraints, seen from above',
    labels: {},
    caption: 'Between lateral supports the compression flange can bow sideways while the section twists. The slenderness λ_y is the distance between those supports over the weak-axis radius of gyration.',
  },
  'mechanical/G-3405': {
    figure: 'i-section', title: 'I-shape loaded across its weak axis',
    labels: { b: 'b_f', tf: 't_f' },
    caption: 'When the load acts sideways, parallel to the flanges, the two flanges carry the shear and the web does almost nothing. Each flange counts with its full width times its thickness.',
  },
  'mechanical/G-3409': {
    figure: 'i-section', title: 'Built-up I-section',
    labels: {},
    caption: 'As the bending moment changes along the beam, the force in each flange changes with it. The joint between flange and web passes that change on as a shear force per unit length, which the welds or fasteners must carry.',
  },
  'mechanical/G-3501': {
    figure: 'box-section', title: 'Rectangular hollow section in torsion',
    labels: {},
    caption: 'Torque is carried by shear flowing round the closed wall. The longer wall, being the more slender, decides whether the wall yields or buckles first.',
  },
  'mechanical/G-3509': {
    figure: 'box-section', title: 'Closed thin-walled section in torsion',
    labels: {},
    caption: 'The shear flow is the same all round a single cell and depends only on the torque and on the area enclosed by the mid-line of the wall.',
  },
  'mechanical/G-3606': {
    figure: 'i-section', title: 'I-section bent about both axes',
    labels: {},
    caption: 'The stresses from bending about the two axes add at one pair of opposite flange tips. Because the weak axis is so much more flexible, the section deflects mostly sideways even under a nearly vertical load.',
  },
  'mechanical/G-3012': {
    figure: 'i-section', title: 'I-section with holes in the tension flange',
    labels: {},
    caption: 'Bolt holes remove part of the tension flange. If the remaining net area can still develop the yield force of the whole flange, the holes do not weaken the beam in bending.',
  },
  'mechanical/G-3109': {
    figure: 'i-section', title: 'I-section bent about both axes',
    labels: {},
    caption: 'In the plastic state the section shares itself between the two moments, so the two utilizations combine through exponents instead of adding directly.',
  },
  'mechanical/G-3502': {
    figure: 'box-section', title: 'Hollow section under combined forces',
    labels: {},
    caption: 'Axial force and bending cause normal stress in the wall; shear force and torsion both cause shear stress. The check adds each pair and then combines the two kinds.',
  },
  'mechanical/G-3107': {
    figure: 'beam-ltb', title: 'Beam between lateral restraints, seen from above',
    labels: {},
    caption: 'A short enough segment between restraints cannot buckle sideways before the cross-section reaches its full bending resistance. The slenderness compares the two.',
  },
  'mechanical/G-3210': {
    figure: 'box-section', title: 'Box beam',
    labels: { h: 'h' },
    caption: 'A closed box is very stiff in torsion, so it resists lateral-torsional buckling far better than an I-beam. The limits compare the depth and the unbraced length with the width between the two webs.',
  },
  'mechanical/G-3507': {
    figure: 'i-section', title: 'I-beam under torsion',
    labels: { h: 'h', b: 'b_f', tf: 't_f' },
    caption: 'The torque is replaced by two equal and opposite sideways forces, one in each flange. Each flange then bends sideways like a flat bar on edge, which puts the largest stress at the flange tips.',
  },
  'mechanical/G-4103': {
    figure: 'i-section', title: 'I-section under bending, shear and axial force',
    labels: { tw: 't_w' },
    caption: 'High shear uses up part of the strength of the web, so less of it is left for the normal stresses from bending and axial force.',
  },
  'mechanical/G-4401': {
    figure: 'column-buckling', title: 'Column held by a brace',
    labels: {},
    caption: 'A brace stops the column bowing sideways at the brace point. To do that it has to be stiff enough to keep the point nearly still, and strong enough for the force that builds up as the column tries to move.',
  },
  'mechanical/G-4402': {
    figure: 'beam-ltb', title: 'Beam between lateral braces, seen from above',
    labels: {},
    caption: 'The compression flange behaves like a column that wants to bow sideways. Lateral braces hold it at intervals; each needs enough stiffness and strength to do so.',
  },
  'mechanical/G-2502': {
    figure: 'column-buckling', title: 'Column restrained by the frame at its ends',
    labels: { L: 'L' },
    caption: 'The girders at each end resist the rotation of the column end. The stiffer they are compared with the columns, the smaller G is and the shorter the effective length.',
  },
  'mechanical/G-2504': {
    figure: 'column-buckling', title: 'Column restrained by the frame at its ends',
    labels: { L: 'L' },
    caption: 'Each end of the column shares the stiffness of its joint with the beams. A distribution factor of 0 means the end cannot rotate, and 1 means it is free to rotate.',
  },
  'mechanical/G-3401': {
    figure: 'i-section', title: 'I shape with the web in shear',
    labels: { h: 'd', tw: 't_w' },
    caption: 'The web carries the shear. Its area is taken as the overall depth times the web thickness, and h is the clear web depth between the flanges, less the fillets of a rolled shape.',
  },
  'mechanical/G-4202': {
    figure: 'column-buckling', title: 'Beam-column bowing in the plane of bending',
    labels: { N: 'N' },
    caption: 'The axial force acts on the deflection caused by the moment and amplifies it; the term 1 − 0.8·N/N\'_Ex in the check allows for that.',
  },
  'mechanical/G-4203': {
    figure: 'column-buckling', title: 'Beam-column buckling out of the plane of bending',
    labels: { N: 'N' },
    caption: 'Bent about its strong axis and compressed, the member can bow sideways and twist between the points that hold it out of plane. The check adds the column term about the weak axis to the beam term with the overall stability factor.',
  },
  'mechanical/G-4105': {
    figure: 'column-buckling', title: 'Member in compression and bending',
    labels: { N: 'N_Ed' },
    caption: 'The axial force amplifies the bending deflection, and the bending brings buckling forward. The two interaction formulae check buckling about the y-y and z-z axes with the interaction factors k.',
  },
  'mechanical/G-3204': {
    figure: 'beam-ltb', title: 'Beam between lateral supports, seen from above',
    labels: {},
    caption: 'Between lateral supports the compression flange can bow sideways while the section twists. The overall stability factor reduces the bending resistance for that.',
  },
  'mechanical/G-3301': {
    figure: 'beam-ltb', title: 'Beam between lateral restraints, seen from above',
    labels: { Lb: 'L' },
    caption: 'At the critical moment a perfectly straight elastic beam starts to bow sideways and twist between its lateral restraints. L is the distance between those restraints.',
  },
  'mechanical/G-4101': {
    figure: 'i-section', title: 'I section under axial force and bending',
    labels: { h: 'h', b: 'b', tf: 't_f', tw: 't_w' },
    caption: 'The axial force uses up part of the section, starting with the web for bending about the strong axis, so less is left to carry moment. The ratio a is the share of the area that is not in the two flanges.',
  },
  'mechanical/G-3007': {
    figure: 'pipe-section', title: 'Round hollow section',
    labels: { D: 'D', t: 't' },
    caption: 'The ratio of outside diameter to design wall thickness decides whether the tube reaches its plastic moment or buckles locally first.',
  },
  'mechanical/G-2102': {
    figure: 'column-buckling', title: 'Column in axial compression',
    labels: {},
    caption: 'Besides bowing sideways, a column can buckle by twisting about its length, or by bending and twisting together when the shear centre is not at the centroid. This check covers those two modes; flexural buckling is checked separately.',
  },
  'mechanical/G-3006': {
    figure: 'box-section', title: 'Rectangular hollow section in bending',
    labels: {},
    caption: 'The compression flange and the webs are checked for local buckling by their width-to-thickness ratios, measured on the flat width between the corner radii.',
  },
  'mechanical/G-3402': {
    figure: 'i-section', title: 'I-shaped girder with a slender web',
    labels: { h: 'd', tw: 't_w' },
    caption: 'After a slender web buckles in shear, a diagonal band of tension forms between the transverse stiffeners and carries more load. The flanges and stiffeners anchor that band.',
  },
  'mechanical/G-2101': {
    figure: 'column-buckling', title: 'Column in axial compression',
    labels: { Le: 'L_c', N: 'P_c' },
    caption: 'The column bows sideways when it buckles. The effective length is the length of an equivalent pin-ended column: the distance between the points where the buckled shape has no curvature.',
  },
  'mechanical/G-2202': {
    figure: 'column-buckling', title: 'Column in axial compression',
    labels: { Le: 'L_cr', N: 'N_b,Rd' },
    caption: 'The column bows sideways when it buckles. The buckling length is the length of an equivalent pin-ended column: the distance between the points where the buckled shape has no curvature.',
  },
  'mechanical/G-2302': {
    figure: 'column-buckling', title: 'Column in axial compression',
    labels: { Le: 'l_0', N: 'N' },
    caption: 'The column bows sideways when it buckles. The effective length is the length of an equivalent pin-ended column: the distance between the points where the buckled shape has no curvature.',
  },
  'mechanical/G-2501': {
    figure: 'column-buckling', title: 'Pin-ended column, K = 1',
    labels: { L: 'L', Le: 'L_e', N: 'P_e' },
    caption: 'For a column pinned at both ends the buckled shape is one half wave over the whole length, so the effective length equals the length. Other end conditions shorten or lengthen the half wave, and K is the ratio of the two.',
  },
  'mechanical/B-01': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'd', pitch_dia: 'd_2', minor: 'd_1', P: 'P' },
    caption: 'Half section of the external thread with the basic profile. Diameters are measured across the thread axis. The stress area uses the mean of the pitch diameter and the root diameter, which lies slightly inside the basic minor diameter shown.',
  },
  'mechanical/B-15': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'D', pitch_dia: 'D_2', minor: 'D_1', P: 'P' },
    caption: 'Half section of the thread with the basic profile. Diameters are measured across the thread axis. The pitch is one inch divided by the number of threads per inch.',
  },
  'mechanical/B-02-long': {
    figure: 'bolted-joint', title: 'Geometry, friction surfaces and loads',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', mu_th: 'μ_th', mu_b: 'μ_b', T: 'T', F: 'F' },
    caption: 'Geometry, the two friction surfaces, tightening torque and preload. Symbols match the input table.',
  },
  'mechanical/B-02-short': {
    figure: 'bolted-joint', title: 'Tightening torque and preload',
    labels: { d: 'd', T: 'T', F: 'F' },
    caption: 'The short form lumps thread geometry and both friction surfaces into the nut factor K, so only the nominal diameter, the torque and the preload appear.',
  },
  'mechanical/B-03': {
    figure: 'bolted-joint', title: 'Geometry and tightening torque',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', T: 'T' },
    caption: 'Same geometry as the long-form torque calculation. Friction in the thread and under the head each vary between a minimum and a maximum, which is what spreads the preload.',
  },
  'mechanical/B-16': {
    figure: 'bolted-joint', title: 'Bolt during tightening',
    labels: { d: 'd', P: 'P', mu_th: 'μ_G', F: 'F_M' },
    caption: 'While the nut is turned the bolt carries the preload and, through thread friction, part of the tightening torque. ' + joint,
  },
  'mechanical/B-17': {
    figure: 'bolted-joint', title: 'Bearing surface under the head',
    labels: { d_w: 'd_w', d_h: 'd_h', F: 'F' },
    caption: 'The bolt force is carried by the ring between the hole and the outside of the head or nut bearing face.',
  },
  'mechanical/B-04': {
    figure: 'bolted-joint', title: 'Pressure cones in the clamped parts', cone: true,
    labels: { d: 'd', d_w: 'd_w', d_h: 'd_h' },
    caption: 'The clamped parts are compressed inside two cones that start at the bearing faces and meet at mid-grip (shaded). The bolt and these cones act as two springs side by side, which is what splits an external load between them.',
  },
  'mechanical/B-12': {
    figure: 'lap-shear', title: 'Bolt in a lap joint',
    labels: { F: 'F', d: 'd', t: 't' },
    caption: 'One shear plane is shown. The bolt is sheared at the plane between the plates and bears on the hole wall over the plate thickness.',
  },
  'mechanical/B-21': {
    figure: 'hole-pattern', title: 'Plate end, seen from above',
    labels: { e1: 'e_1', e2: 'e_2', p1: 'p_1', p2: 'p_2', d0: 'd_0', F: 'F_v,Ed' },
    caption: 'Distances with index 1 run along the load, those with index 2 across it. The plate continues to the left.',
  },
  'mechanical/W-01': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'z', leg2: 'z_2', throat: 'a' },
    caption: 'The throat is the height of the largest triangle that fits inside the weld, measured from the root to the weld face. Equal legs are drawn; with unequal legs the throat is still the perpendicular from the root to the face.',
  },
  'mechanical/W-10': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { throat: 'a' },
    caption: 'The resistance is based on the throat thickness, measured from the root to the weld face.',
  },
  'mechanical/W-12': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { throat: 'a' },
    caption: 'The length rules are multiples of the throat thickness, measured from the root to the weld face. Weld length runs into the page.',
  },
  'mechanical/W-11': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'w' },
    caption: 'AISC and AWS size a fillet weld by its leg. The effective throat of an equal-leg fillet is 0.707 times the leg.',
  },
  'mechanical/W-02': {
    figure: 'weld-group', title: 'Weld group as lines',
    labels: { xbar: 'x̄', ybar: 'ȳ', rmax: 'r_max' },
    caption: 'Example of a C-shaped group. Each weld is a line between two points in the x–y plane; the properties are taken about the centroid of all lines.',
  },
  'mechanical/W-03': {
    figure: 'weld-group', title: 'Weld group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'Example of a C-shaped group. Forces act at the load point and are moved to the centroid of the group, which adds moments. Forces along z and moments about x and y act out of the page and are not drawn.',
  },
  'mechanical/W-06': {
    figure: 'weld-group', title: 'Weld group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'Example of a C-shaped group. Forces act at the load point and are moved to the centroid of the group, which adds moments. Forces along z and moments about x and y act out of the page and are not drawn.',
  },
  'mechanical/W-04': {
    figure: 'fillet-stress', title: 'Stress components on the throat plane',
    labels: { sigma_perp: 'σ_⊥', tau_perp: 'τ_⊥', tau_par: 'τ_∥' },
    caption: 'The throat plane runs from the root to the weld face (dashed in the section) and is drawn out on the right. The directional method checks the normal stress across this plane and the two shear stresses in it: one across the weld axis, one along it.',
  },
  'mechanical/W-27': {
    figure: 'fillet-stress', title: 'Stress components on the throat plane',
    labels: { sigma_perp: 'σ_⊥', tau_perp: 'τ_⊥', tau_par: 'τ_∥' },
    caption: 'The throat plane runs from the root to the weld face (dashed in the section) and is drawn out on the right. The check uses the normal stress across this plane and the two shear stresses in it.',
  },
  'mechanical/W-05': {
    figure: 'butt-weld', title: 'Butt weld and loads',
    labels: { t: 't', L: 'L', N: 'N', V: 'V', M: 'M' },
    caption: 'Front view of the joint with the weld length running up the page, and a section strip showing the thickness. The normal force acts across the weld, the shear force along it, and the moment bends the joint in the plane of the plates.',
  },
  'mechanical/W-24': {
    figure: 'butt-weld', title: 'Butt weld and loads',
    labels: { t: 't', L: 'l', N: 'N', V: 'V', M: 'M' },
    caption: 'Front view of the joint with the weld length running up the page, and a section strip showing the thickness. Without run-off tabs the calculation shortens the weld length at both ends.',
  },
  'mechanical/W-13': {
    figure: 'pjp-groove', title: 'Partial-penetration groove weld',
    labels: { S: 'S', E: 'E', t: 't' },
    caption: 'A single-bevel or V groove of depth S is filled, and the root below it stays unwelded. The effective throat is the groove depth, less a deduction for some processes and groove angles.',
  },
  'mechanical/W-14': {
    figure: 'arc-travel', title: 'Arc moving along the plate',
    labels: { v: 'v', d: 'd', Q: 'Q' },
    caption: 'The heat input is the arc power that reaches the plate divided by the travel speed. A slower travel or a higher current puts more heat into each millimetre of weld, and a thick plate carries it away faster.',
  },
  'mechanical/W-15': {
    figure: 'groove-prep', title: 'Single-V butt joint preparation',
    labels: { t: 't', g: 'g', alpha: 'α', c: 'c' },
    caption: 'The single-V butt joint is shown as an example; the weld metal fills the dashed outline. Other joint types use the same symbols for thickness, gap, included angle and root face. A fillet weld is sized by its leg instead.',
  },
  'mechanical/W-16': {
    figure: 'fillet-section', title: 'Fillet weld cross-section',
    labels: { leg: 'h_f' },
    caption: 'GB 50017 sizes a fillet weld by its leg. The effective throat is 0.7 times the leg; the weld length runs into the page.',
  },
  'mechanical/W-17': {
    figure: 'circular-weld', title: 'Round bar welded all round',
    labels: { d: 'd', a: 'a', F: 'F', V: 'V', M: 'M', T: 'T' },
    caption: 'The weld is a circle of diameter d treated as a line. Axial force and shear spread evenly round it, bending is carried by the section modulus of the circle and torsion by its polar modulus.',
  },
  'mechanical/W-18': {
    figure: 'built-up-beam', title: 'Welded I-section in shear',
    labels: { V: 'V', Q: 'Q', a: 'a', q: 'q' },
    caption: 'The welds between flange and web carry the shear flow at that level. Q is the first moment of the part outside the welds (the shaded flange) about the neutral axis.',
  },
  'mechanical/W-19': {
    figure: 'skewed-fillet', title: 'Fillet weld in a skewed T-joint',
    labels: { Psi: 'Ψ', w: 'w', a: 'a' },
    caption: 'The obtuse side is shown. As the dihedral angle opens beyond 90°, the same leg gives a smaller throat; on the acute side the root cannot be fully reached, which is what the Z loss allows for.',
  },
  'mechanical/W-20': {
    figure: 'plug-weld', title: 'Plug and slot welds in a lap joint',
    labels: { d: 'd', b: 'b', L: 'L', V: 'V' },
    caption: 'Seen from above. The hole or slot in the upper plate is filled with weld metal; the shear area is the area of the hole or slot on the faying surface.',
  },
  'mechanical/W-21': {
    figure: 'intermittent-weld', title: 'Intermittent fillet weld',
    labels: { l: 'l', p: 'p', q: 'q' },
    caption: 'Segments of length l repeat at pitch p, measured from the start of one segment to the start of the next. The segments together must carry the force per unit length that acts along the joint.',
  },
  'mechanical/W-25': {
    figure: 'flare-groove', title: 'Flare-bevel groove weld',
    labels: { R: 'R', E: 'E' },
    caption: 'The flare-bevel case is shown: one rounded part against a flat one. The effective throat of a weld filled flush is a fraction of the radius that depends on the welding process. A flare-V groove has a rounded part on both sides.',
  },
  'mechanical/W-26': {
    figure: 'weld-arc', title: 'Weld along a circular arc',
    labels: { r: 'r', th1: 'θ_1', th2: 'θ_2', L: 'L' },
    caption: 'Angles are measured from the x axis, anticlockwise. The properties are those of the arc as a line, for use in a weld group.',
  },
  'mechanical/W-08': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'The FAT class is the stress range the detail survives for two million cycles; the applied stress range is read across to the curve and down to the number of cycles allowed.',
  },
  'mechanical/W-09': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { fat: 'FAT' },
    caption: SN + 'Each block of the load spectrum is compared with the cycles the curve allows at its stress range, and the fractions are added up to the damage sum.',
  },
  'mechanical/W-23': {
    figure: 'sn-curve', title: 'What the FAT class means',
    labels: { fat: 'FAT', m: 'm' },
    caption: SN + 'The FAT class is the stress range the detail survives for two million cycles, and m is the slope of the falling part of the curve.',
  },
  'mechanical/W-31': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ_hs', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'The structural hot-spot stress range at the weld toe is read across to the curve of the hot-spot FAT class and down to the number of cycles allowed.',
  },
  'mechanical/W-32': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { fat: 'Δ σ_C', n: 'N_R' },
    caption: SN + 'The detail category is the stress range the detail survives for two million cycles. Below the constant-amplitude limit the curve flattens, and below the cut-off limit cycles do no damage.',
  },
  'mechanical/W-33': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'Misalignment raises the stress range that is read into the curve; a favourable stress ratio raises the curve itself.',
  },
  'mechanical/W-34': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ_k', n: 'N_allow' },
    caption: SN + 'The effective notch stress range, computed with a reference radius at the weld toe or root, is read into a single curve for the material.',
  },
  'mechanical/W-35': {
    figure: 'sn-curve', title: 'Fatigue resistance curve',
    labels: { stress: 'Δ σ', n: 'N_allow', fat: 'FAT' },
    caption: SN + 'Post-weld improvement of the weld toe raises the curve; the check then reads the applied stress range into the improved curve.',
  },
  'mechanical/W-36': {
    figure: 'sn-curve', title: 'Allowable stress range against cycles',
    labels: { stress: 'f_SR', n: 'N', threshold: 'F_TH' },
    caption: SN + 'Each stress category has its own curve. Below the threshold stress range the detail has unlimited life.',
  },
  'mechanical/W-38': {
    figure: 'toe-crack', title: 'Crack growing through the thickness',
    labels: { a_i: 'a_i', a_f: 'a_f', stress: 'Δ σ' },
    caption: 'The crack grows from its initial depth to its final depth under the varying stress. The life is the number of cycles this takes, found by integrating the Paris law over the crack depth.',
  },
  'mechanical/W-39': {
    figure: 'toe-crack', title: 'Crack growing from a weld toe',
    labels: { a_i: 'a_i', a_f: 'a_f', B: 'B', L: 'L', stress: 'Δ σ_m' },
    caption: 'The crack starts at the weld toe, where the attachment concentrates the stress. The factor M_k raises the stress intensity while the crack is shallow and fades as it grows deeper.',
  },
  'mechanical/B-05': {
    figure: 'bolted-joint', title: 'Preload and working load',
    labels: { F: 'F_i', F_A: 'F_ext' },
    caption: 'The bolt already carries the preload when the working load pulls the joint apart. Only a share of the working load, set by the load factor, is added to the bolt; the rest unloads the clamped parts.',
  },
  'mechanical/B-06': {
    figure: 'bolted-joint', title: 'Loads that try to open or slide the joint',
    labels: { F: 'F_i,min', F_A: 'F_A', F_Q: 'F_Q' },
    caption: 'The axial load lowers the clamp force at the interface and the transverse load has to be carried there by friction. Both checks start from the smallest preload.',
  },
  'mechanical/B-08': {
    figure: 'bolted-joint', title: 'Bolt under a varying axial load',
    labels: { d: 'd', F: 'F_i', F_A: 'F_A,max' },
    caption: 'The axial load swings between its minimum and maximum. The bolt sees only its share of that swing, on top of the constant preload.',
  },
  'mechanical/B-13': {
    figure: 'bolted-joint', title: 'Preload after assembly',
    labels: { F: 'F_M' },
    caption: 'The assembly preload falls when the surfaces under the head, under the nut and between the parts settle, and changes again when bolt and parts expand by different amounts.',
  },
  'mechanical/B-14': {
    figure: 'bolted-joint', title: 'Geometry, friction surfaces and loads',
    labels: { d: 'd', P: 'P', d_w: 'd_w', d_h: 'd_h', mu_th: 'μ_G', mu_b: 'μ_K', T: 'M_A', F: 'F_M,max', F_A: 'F_A,max', F_Q: 'F_Q' },
    caption: 'Everything the complete check uses in one view: geometry, the two friction surfaces, tightening torque, assembly preload and the axial and transverse working loads.',
  },
  'mechanical/B-20': {
    figure: 'bolted-joint', title: 'Thread pitch and preload',
    labels: { P: 'P', F: 'F' },
    caption: 'Each turn of the nut advances it by one pitch. That advance is taken up by the bolt stretching and the clamped parts shortening, which sets the preload.',
  },
  'mechanical/B-50': {
    figure: 'bolted-joint', title: 'Bolt stretched by the preload',
    labels: { d: 'd', F: 'F' },
    caption: 'The preload stretches the bolt between the head and the nut. Measuring that elongation gives the preload without any friction estimate.',
  },
  'mechanical/B-51': {
    figure: 'bolted-joint', title: 'Geometry, friction surfaces and measured quantities',
    labels: { d: 'd', P: 'P', d_w: 'D_o', d_h: 'd_h', mu_th: 'μ_th', mu_b: 'μ_b', T: 'T', F: 'F' },
    caption: 'The test measures torque and clamp force together. With the thread torque measured separately, the friction in the thread and under the head can be told apart.',
  },
  'mechanical/B-52': {
    figure: 'bolted-joint', title: 'Torque and resulting preload',
    labels: { d: 'D', T: 'T', F: 'P_p,max' },
    caption: 'The specified torque, its tolerance and the scatter of the nut factor give a largest and a smallest preload.',
  },
  'mechanical/B-53': {
    figure: 'bolted-joint', title: 'Preload and applied loads',
    labels: { F: 'P_p,max', F_A: 'P_tL', F_Q: 'P_sL' },
    caption: "The margins compare the bolt allowables with the preload plus the bolt's share of the tensile load, and with the shear load.",
  },
  'mechanical/B-11': {
    figure: 'hex-fastener', title: 'Hexagon head bolt and nut',
    labels: { d: 'd', s: 's', k: 'k', m: 'm', d_w: 'd_w', P: 'P' },
    caption: 'Side view of the bolt with its nut, and the head seen from above. The width across flats is the wrench size.',
  },
  'mechanical/B-10': {
    figure: 'head-marking', title: 'Property class marking on the head',
    labels: {  },
    caption: 'The first number is one hundredth of the nominal tensile strength in MPa. The second is ten times the ratio of yield to tensile strength. A 10.9 bolt has 1000 MPa tensile and 900 MPa yield strength, nominally.',
  },
  'mechanical/B-56': {
    figure: 'head-marking', title: 'Property class marking on the head',
    labels: {  },
    caption: 'The property class is marked on the bolt head. The table values are the minimum strengths the standard requires for that class, which for some classes differ from the nominal values the marking implies.',
  },
  'mechanical/B-07': {
    figure: 'thread-engagement', title: 'Thread engagement',
    labels: { d: 'd', L_e: 'L_e', F: 'F' },
    caption: 'The load passes from the bolt thread to the internal thread over the engaged length. Stripping shears the threads off along a cylinder; the weaker of the two threads governs.',
  },
  'mechanical/B-27': {
    figure: 'thread-engagement', title: 'Bolt thread in a nut',
    labels: { d: 'd', F: 'F' },
    caption: 'Under load the nut widens and the threads bend, which lowers the stripping strength below the plain shear-area value.',
  },
  'mechanical/B-18': {
    figure: 'interaction', title: 'Tension and shear interaction',
    labels: { x: 'F_v', y: 'F_t' },
    caption: 'Each axis is a force divided by its capacity. A bolt is adequate when its point lies inside the curve of the chosen method.',
  },
  'mechanical/B-19': {
    figure: 'lap-shear', title: 'Bolt in a lap joint',
    labels: { F: 'F_v,Ed', d: 'd' },
    caption: 'One shear plane is shown. Tension in the bolt, where present, acts along the bolt axis.',
  },
  'mechanical/B-22': {
    figure: 'lap-shear', title: 'Bolt in a lap joint',
    labels: { F: 'V', d: 'd' },
    caption: 'One shear plane is shown. Tension in the bolt, where present, acts along the bolt axis and reduces the shear the bolt can carry.',
  },
  'mechanical/B-23': {
    figure: 'lap-shear', title: 'Bolt bearing on the hole wall',
    labels: { d: 'd', t: 't' },
    caption: 'The bolt bears on the hole wall over the plate thickness. Tearout depends on the clear distance from the hole edge to the next hole or to the plate edge, in the direction of the force.',
  },
  'mechanical/B-24': {
    figure: 'lap-shear', title: 'Slip-critical lap joint',
    labels: { F: 'V' },
    caption: 'The pretensioned bolt clamps the plates together and the load is carried by friction between them. The bolt shank does not bear on the hole until the joint slips.',
  },
  'mechanical/B-28': {
    figure: 'lap-shear', title: 'Bolt in a lap joint',
    labels: { F: 'N_v', d: 'd' },
    caption: 'One shear plane is shown. The bolt is checked in shear at the plane between the plates and in bearing on the hole wall.',
  },
  'mechanical/B-29': {
    figure: 'lap-shear', title: 'Friction-type lap joint',
    labels: { F: 'N_v' },
    caption: 'The pretensioned bolt clamps the plates and the shear is carried by friction on the faying surface.',
  },
  'mechanical/B-25': {
    figure: 'block-shear', title: 'Block tearing at a bolt group',
    labels: { Ant: 'A_nt', Anv: 'A_nv', N: 'N_Ed' },
    caption: 'A block of plate tears out along the bolt holes: one face in tension across the force and one or two faces in shear along it. Both areas are net of the holes.',
  },
  'mechanical/B-26': {
    figure: 'block-shear', title: 'Block shear at a bolt group',
    labels: { Ant: 'A_nt', Anv: 'A_nv', N: 'P' },
    caption: 'A block of plate tears out along the bolt holes: one face in tension across the force and one or two faces in shear along it.',
  },
  'mechanical/B-09': {
    figure: 'bolt-group', title: 'Bolt group and loads',
    labels: { Fx: 'F_x', Fy: 'F_y', Mz: 'M_z' },
    caption: 'In-plane forces are shared equally. The moment about the centroid adds a force on each bolt that is perpendicular to its radius and proportional to it. Out-of-plane loads are not shown.',
  },
  'mechanical/B-31': {
    figure: 'bolt-group', title: 'Bolt group with an eccentric load',
    labels: { P: 'P', theta: 'θ' },
    caption: 'The eccentric load makes the group rotate about an instantaneous centre. Each bolt force is perpendicular to its radius from that centre and depends on its deformation.',
  },
  'mechanical/B-30': {
    figure: 't-stub', title: 'T-stub flange in tension',
    labels: { T: 'T', B: 'B', q: 'q', a: 'a', b: 'b', t: 't' },
    caption: 'As the flange bends, its tips press against the support. That prying force is added to the bolt tension.',
  },
  'mechanical/B-35': {
    figure: 'bolt-circle', title: 'Bolt circle and loads',
    labels: { D: 'D', M: 'M', T: 'T', V: 'V' },
    caption: 'The moment puts the bolts on one side in tension, most at the bolt farthest from the bending axis. Torque and shear are carried as transverse force on the bolts.',
  },
  'mechanical/B-34': {
    figure: 'end-plate', title: 'Bolt rows and compression zone',
    labels: { M: 'M', c: 'c', Ft: 'F_t,max', b: 'b' },
    caption: 'The plate bears on the support over a compression zone at one edge. Bolt tension grows in proportion to the distance from the neutral axis.',
  },
  'mechanical/B-54': {
    figure: 'power-screw', title: 'Power screw with nut and collar',
    labels: { dm: 'd_m', l: 'l', F: 'F', T: 'T_R', dc: 'd_c' },
    caption: 'The torque has to overcome thread friction at the mean diameter and collar friction, and to raise the load by one lead per turn.',
  },
  'mechanical/B-57': {
    figure: 'thread-profile', title: 'Basic thread profile, half section',
    labels: { major: 'd', P: 'P' },
    caption: 'The limits of size are measured from this basic profile. The fundamental deviation moves the tolerance zone away from it and the tolerance grade sets its width.',
  },
  'mechanical/M-3110': {
    figure: 'swing-bearing', title: 'Bearing with a swinging lever',
    labels: { th: 'θ', Dw: 'D_w' },
    caption: 'The lever swings by θ to each side. Each ball rolls to and fro on a short piece of the races, which should reach to the next ball.',
  },
  'mechanical/M-3111': {
    figure: 'hot-hardness-curve', title: 'Hardness over the temperature',
    labels: { t: 't', h: 'HRC_t', h0: 'HRC_0' },
    caption: 'Red: AISI 52100. Dark: AISI M-50, which keeps its hardness much longer. The dashed line marks 58 HRC.',
  },
  'mechanical/M-3113': {
    figure: 'load-zone', title: 'Load on the balls of a bearing',
    labels: { F: 'F_r', Q: 'Q_max', Q2: 'Q_2', psi: 'ψ_L' },
    caption: 'Only the balls inside the load zone carry load. With clearance the zone is narrower than half of the ring.',
  },
  'mechanical/M-3116': {
    figure: 'thrust-ball-slip', title: 'Thrust ball bearing with a light axial load',
    labels: { F: 'F_min', n: 'n' },
    caption: 'At high speed the balls want to turn about a tilted axis and slide in the grooves. A large enough axial load F_min makes them roll.',
  },
  'mechanical/M-3117': {
    figure: 'ball-race', title: 'Ball between the raceways',
    labels: { Q: 'Q', Dw: 'D_w', Dpw: 'D_pw', ri: 'r_i', re: 'r_e', ai: 'a_i', bi: 'b_i', ae: 'a_e', be: 'b_e' },
    caption: 'The contact areas are long, narrow ellipses across the running direction, drawn much too large.',
  },
  'mechanical/M-3118': {
    figure: 'ceramic-contact', title: 'Steel ball and ceramic ball under the same load',
    labels: { p1: 'p_s', p2: 'p_h', E: 'E_c', Es: 'E_s' },
    caption: 'Left: a steel ball. Right: a ceramic ball. It is stiffer, so the contact is smaller and the pressure higher.',
  },
  'mechanical/M-3119': {
    figure: 'spherical-plain-bearing', title: 'Spherical plain bearing with its loads',
    labels: { Fr: 'F_r', Fa: 'F_a', D: 'D_a', B: 'B', be: 'β' },
    caption: 'The shaft swings by the angle β to each side. The radial load F_r presses the ball with the diameter D_a into the outer ring of the width B.',
  },
  'mechanical/M-3121': {
    figure: 'track-roller-stud', title: 'Track roller on its stud, in section',
    labels: { P: 'P', D: 'D', L: 'L_w', p: 'p_0', h: 'HRC' },
    caption: 'The stud in the plate presses the roller onto the track. The thick outer ring turns on needle rollers and touches the track over the length L_w.',
  },
  'mechanical/M-3201': {
    figure: 'rolling-bearing', title: 'Rolling bearing under load',
    labels: { P: 'P', n: 'n' },
    caption: 'The load P and the rolling elements make a friction torque that brakes the shaft. All of its power turns into heat.',
  },
  'mechanical/M-3203': {
    figure: 'bearing-drag-parts', title: 'Deep groove ball bearing and its friction moment',
    labels: { Fr: 'F_r', Fa: 'F_a', d: 'd', D: 'D', rr: 'M_rr', sl: 'M_sl', M: 'M', n: 'n' },
    caption: 'Left: loads on the bearing. Right: rolling and sliding friction over the speed; the red line is their sum.',
  },
  'mechanical/M-3205': {
    figure: 'bearing-heat-out', title: 'Bearing between shaft and housing, upper half',
    labels: { D: 'D', d: 'd', B: 'B', q: 'q_r', n: 'n_θ r' },
    caption: 'The friction in the bearing makes heat. It leaves through the two seats: into the housing and into the shaft.',
  },
  'mechanical/M-3206': {
    figure: 'bearing-heat-balance', title: 'Heat into and out of a bearing',
    labels: { v: 'V_L', t: 'Δ θ_L', s: 'Φ_S', e: 'Φ_E', n: 'n_θ' },
    caption: 'The bearing stays at one temperature when the friction makes as much heat as the seats and the oil carry away. Heat from a hot shaft counts against it.',
  },
  'mechanical/M-3207': {
    figure: 'speed-over-load', title: 'Correction of the limiting speed over the load ratio',
    labels: { f: 'f_P', b: 'f_P' },
    caption: 'With a light load (large C/P) the full limiting speed holds. The heavier the load, the more the limit drops.',
  },
  'mechanical/M-3208': {
    figure: 'grease-clock', title: 'Greased bearing and the life of its grease',
    labels: { L: 'L_G', t: 't', d: 'd', D: 'D' },
    caption: 'Left: the grease lies beside the balls. Right: its life falls steeply with the temperature.',
  },
  'mechanical/M-3209': {
    figure: 'grease-housing', title: 'Bearing in its housing with grease',
    labels: { d: 'd', D: 'D', B: 'B', V: 'V_H' },
    caption: 'The bearing is packed with grease (red). Part of the free space beside it stays empty, so that surplus grease can move there.',
  },
  'mechanical/M-3212': {
    figure: 'ring-fit', title: 'Inner ring on a shaft and its hoop stress',
    labels: { d: 'd', Dr: 'D_r', st: 'σ_t', sr: 'σ_r', p: 'p' },
    caption: 'The shaft stretches the ring. The red dashed circle shows the race after fitting, drawn much too large: the bearing loses this clearance.',
  },
  'mechanical/M-3214': {
    figure: 'preload-curves', title: 'Preload diagram of two bearings',
    labels: { F0: 'F_0', FA: 'F_A', FB: 'F_B', Fa: 'F_a', s: 's_a', FL: 'F_L' },
    caption: 'Without outside force both bearings carry the preload F_0. The force F_a loads one and unloads the other; at F_L the second one is free.',
  },
  'mechanical/M-3215': {
    figure: 'spring-preload', title: 'Shaft whose bearings are pushed together by springs',
    labels: { F0: 'F_0', Fax: 'F_ax', ra: 'F_rA', rb: 'F_rB', l: 'l', s: 's' },
    caption: 'The springs push the outer ring of bearing B along its seat. The force goes through the shaft to the fixed bearing A.',
  },
  'mechanical/M-3216': {
    figure: 'taper-seat', title: 'Ring with a taper bore on its seat, upper half',
    labels: { s: 's', Fa: 'F_a', d: 'd', F: 'F' },
    caption: 'Pushed on by the travel s, the ring moves up the slope and grows (red, much too large). Its race comes closer to the rollers. d and F are diameters; half of each is drawn.',
  },
  'mechanical/M-3301': {
    figure: 'journal-bearing', title: 'Shaft in a plain bearing',
    labels: { D: 'D', h: 'h_min', phi: 'φ', F: 'F', n: 'n' },
    caption: 'The turning shaft drags oil into the narrow gap and climbs to one side. The gap is drawn much too large.',
  },
  'mechanical/M-3302': {
    figure: 'journal-bearing', title: 'Centred shaft in a plain bearing',
    labels: { D: 'D', c: 'c', n: 'n' },
    caption: 'Without much load the shaft runs in the middle and the gap is the same all around. It is drawn much too large.',
  },
  'mechanical/M-3303': {
    figure: 'journal-bearing', title: 'Shaft in a narrow plain bearing',
    labels: { D: 'D', h: 'h_min', phi: 'φ', F: 'F', n: 'n' },
    caption: 'The oil leaves mostly along the shaft to both open sides. The gap is drawn much too large.',
  },
  'mechanical/M-3306': {
    figure: 'bearing-cooling', title: 'Heat of a journal bearing',
    labels: { Pf: 'P_f', ta: 't_a', tin: 't_in', out: 't_out', n: 'n', F: 'F' },
    caption: 'Left: the housing gives the heat to the air. Right: cool oil comes in at the top and carries the heat away at the side.',
  },
  'mechanical/M-3307': {
    figure: 'stribeck-point', title: 'Friction over speed',
    labels: { n: 'n', nt: 'n_tr', h: 'h_lim' },
    caption: 'Left of the transition speed the rough surfaces touch and the friction rises steeply. Right of it the oil film parts them.',
  },
  'mechanical/M-3308': {
    figure: 'journal-tolerance', title: 'Tolerance zones of bore and shaft',
    labels: { D: 'D', tb: 'T_B', ts: 'T_S', es: 'e_s', ei: 'e_i', mn: 'S_min', mx: 'S_max' },
    caption: 'The bore starts at the nominal size. The zone of the shaft (red) lies below it by the smallest clearance.',
  },
  'mechanical/M-3313': {
    figure: 'inclined-pad', title: 'Inclined pad over a runner',
    labels: { L: 'L', h: 'h_min', s: 's_h', v: 'v', F: 'F_1', x: 'x_c' },
    caption: 'The runner drags the oil into a gap that gets thinner. The slope is drawn much too steep.',
  },
  'mechanical/M-3314': {
    figure: 'squeeze-film', title: 'Plate that sinks onto another one',
    labels: { F: 'F', D: 'D', h: 'h_1', V: 'V_1' },
    caption: 'The oil can leave only at the edges. The thinner the film, the slower the plate sinks.',
  },
  'mechanical/M-3401': {
    figure: 'hydrostatic-pad', title: 'Hydrostatic pad with its pressure',
    labels: { F: 'F', D: 'D', d: 'd', h: 'h_0', p: 'p_r', Q: 'Q_0' },
    caption: 'The pump keeps the load floating, also at standstill. The pressure falls to zero over the land.',
  },
  'mechanical/M-3403': {
    figure: 'restrictor', title: 'Capillary and orifice',
    labels: { ps: 'p_s', pr: 'p_r', d: 'd_0', l: 'l', Q: 'Q_0' },
    caption: 'Above: friction in the long tube takes the pressure. Below: the sharp edge turns it into speed.',
  },
  'mechanical/M-3404': {
    figure: 'plain-bush', title: 'Shaft in a plain bush',
    labels: { d: 'd', B: 'B', F: 'F', n: 'n' },
    caption: 'The mean pressure is the load over the projected area d times B.',
  },
  'mechanical/M-3406': {
    figure: 'plastic-bush', title: 'Plastic bush on a steel shaft',
    labels: { F: 'F', d: 'd', s: 's', l: 'l', D: 'D', h: 'h' },
    caption: 'The shaft of the diameter d turns in a plastic bush with the wall s and the length l. The housing has the bore D. The clearance h, drawn much too large, shrinks when the plastic gets damp and warm.',
  },
  'mechanical/M-3407': {
    figure: 'oil-pore-bush', title: 'Sintered bearing with a shaft',
    labels: { F: 'F', d: 'd', L: 'L', n: 'n' },
    caption: 'Left: the pores of the bearing (dots) are full of oil. Right: section along the shaft.',
  },
  'mechanical/M-3409': {
    figure: 'pressed-bush', title: 'Bush pressed into a housing',
    labels: { d: 'd', D: 'D', Dh: 'D_h', p: 'p' },
    caption: 'The dashed circle shows the smaller bore after pressing in, drawn much too small.',
  },
  'mechanical/M-3410': {
    figure: 'sliding-guide', title: 'Slide with the drive beside the guide',
    labels: { e: 'e', L: 'L', Q: 'Q', Fp: 'F_p', p: 'p_max', W: 'W' },
    caption: 'The drive force Q and the process force F_p do not lie on one line. The slide tilts and presses with opposite edges on both faces of the guide.',
  },
  'mechanical/M-3501': {
    figure: 'rail-carriage', title: 'Carriage on a rail',
    labels: { P: 'P', s: 's', l: 'l_c' },
    caption: 'The balls run in a loop inside the carriage. One cycle is a stroke there and back.',
  },
  'mechanical/M-3503': {
    figure: 'linear-carriages', title: 'Table on four carriages',
    labels: { F: 'F_zj', V: 'V', H: 'H', xi: 'x_i', yi: 'y_i' },
    caption: 'A force outside the middle loads the carriages unevenly. The red dot marks its place seen from above.',
  },
  'mechanical/M-3506': {
    figure: 'planetary-roller-screw', title: 'Planetary roller screw',
    labels: { T: 'T', F: 'F', Ph: 'P_h', d: 'd_0', v: 'v' },
    caption: 'The torque T turns the shaft. The threaded rollers push the nut along against the load F, by the lead P_h in each turn.',
  },
  'mechanical/M-3507': {
    figure: 'spline-nut-balls', title: 'Ball spline from the end',
    labels: { T: 'T', P: 'P_r', d: 'd_p', a: 'α' },
    caption: 'Rows of balls between shaft and nut pass the torque on. A radial load presses on the rows below.',
  },
  'mechanical/M-4002': {
    figure: 'involute-string', title: 'String that unwinds from the base circle',
    labels: { db: 'd_b', dy: 'd_y', alpha: 'α', xi: 'ξ', rho: 'ρ', inv: 'inv α' },
    caption: 'The end of a taut string draws the involute. Its free length is the radius of curvature ρ, and inv α is the angle the point lags behind the string.',
  },
  'mechanical/M-4003': {
    figure: 'gear-tooth', title: 'Gear tooth and its circles',
    labels: { da: 'd_a', d: 'd', db: 'd_b', df: 'd_f', s: 's_n', sa: 's_an' },
    caption: 'The involute flank starts at the base circle d_b. Half a pitch of tooth and half a pitch of space meet on the reference circle d when there is no profile shift.',
  },
  'mechanical/M-4004': {
    figure: 'internal-gears', title: 'Pinion inside a ring gear',
    labels: { aw: 'a_w', da1: 'D_a1', da2: 'D_a2' },
    caption: 'Both gears turn the same way. The tip circle of the ring gear is its smallest diameter.',
  },
  'mechanical/M-4005': {
    figure: 'gear-mesh', title: 'Gears at their working centre distance',
    labels: { a: 'a', d1: 'd_w1', d2: 'd_w2', alpha: 'α_wt' },
    caption: 'The working pitch circles touch on the line of centres. If the gears move apart, the line of action gets steeper and α_wt grows.',
  },
  'mechanical/M-4006': {
    figure: 'gear-mesh', title: 'Pinion and gear',
    labels: { z1: 'z_1', z2: 'z_2', x1: 'x_1', x2: 'x_2' },
    caption: 'The pinion usually gets the larger share, because its teeth have the weaker foot and come into mesh more often.',
  },
  'mechanical/M-4007': {
    figure: 'contact-path', title: 'Path of contact',
    labels: { gf: 'g_f', ga: 'g_a', da1: 'd_a1', da2: 'd_a2' },
    caption: 'The pinion below drives. Contact runs along the red line, from the tip circle of the gear to the tip circle of the pinion, past the pitch point in the middle.',
  },
  'mechanical/M-4008': {
    figure: 'shifted-teeth', title: 'One tooth, three profile shifts',
    labels: { min: 'x_min', max: 'x_max', sharp: 'x_sp' },
    caption: 'More profile shift gives a stronger foot and a thinner tip. Below x_min the cutter undercuts the foot, at x_sp the tooth ends in a point.',
  },
  'mechanical/M-4010': {
    figure: 'tip-fouling', title: 'Tips that cut into each other',
    labels: { aw: 'a_w', da1: 'd_a1', da2: 'd_a2' },
    caption: 'A pinion with 20 teeth in a ring gear with 23. In the mesh on the right the teeth fit, but at the red circles the tips run into the tips of the ring gear.',
  },
  'mechanical/M-4011': {
    figure: 'contact-path', title: 'Start and end of contact',
    labels: { start: 'ζ_A1', end: 'ζ_E1', n: 'n_1' },
    caption: 'The pinion below drives. Its foot meets the tip of the gear at the lower left, where the sliding is worst. At the pitch point the flanks roll without sliding.',
  },
  'mechanical/M-4012': {
    figure: 'gear-tooth', title: 'Tooth and space on any circle',
    labels: { dy: 'd_y', sy: 's_yt', ey: 'e_yt' },
    caption: 'The tooth gets thinner towards the tip. Tooth and space together always fill one pitch of the circle d_y.',
  },
  'mechanical/M-4013': {
    figure: 'root-fillet', title: 'Foot of a tooth with 30° tangents',
    labels: { s: 's_Fn', rF: 'ρ_F', df: 'd_f', dF: 'd_Ff' },
    caption: 'A tooth of a gear with 18 teeth as the hob leaves it. The fillet (red) begins at the root circle and meets the involute at the diameter d_Ff. d_f and d_Ff are diameters.',
  },
  'mechanical/M-4014': {
    figure: 'backlash-gap', title: 'Two gears with play between their teeth',
    labels: { j: 'j_min', a: 'A_ae' },
    caption: 'One flank touches, and the other one leaves a gap (red). If the axes lie further apart than planned, the pitch circles move apart by the same amount and the gap gets wider.',
  },
  'mechanical/M-4016': {
    figure: 'tip-clearance', title: 'Tooth tip in the gap of the mating gear',
    labels: { c: 'c_1', c0: 'c_1,0', k: 'k_1', a1: 'd_a1' },
    caption: 'The red strip is turned off the tip, so that the clearance to the root of the mating gear is kept.',
  },
  'mechanical/M-4017': {
    figure: 'tooth-crowning', title: 'Tooth seen from above, with crowning and with end relief',
    labels: { c: 'C_β', b: 'b', e: 'C_I', w: 'b_I', r: 'b_red' },
    caption: 'Top: crowned tooth. Bottom: tooth with relieved ends. The material taken off is red and drawn much too thick.',
  },
  'mechanical/M-4018': {
    figure: 'rack-pinion', title: 'Pinion on a rack',
    labels: { a: 'a', a0: 'a_0', h0: 'h_0', d: 'd', n: 'n', T: 'T', F: 'F_t' },
    caption: 'The reference circle rolls on the rack. With profile shift the shaft moves away from the datum line, but the travel per turn stays π·d.',
  },
  'mechanical/M-4019': {
    figure: 'gear-mesh', title: 'Gear pair',
    labels: { z1: 'z_1', z2: 'z_2' },
    caption: 'The driving gear with z_1 teeth turns z_2/z_1 times as fast as the driven gear.',
  },
  'mechanical/M-4020': {
    figure: 'gear-blank', title: 'Gear with rim, web and hub',
    labels: { D: 'D', Di: 'D_i', dh: 'd_h', d: 'd', b: 'b', s: 's', bh: 'b_h', Do: 'D_o', do: 'd_o' },
    caption: 'The dashed line D stands for the teeth: a smooth cylinder on the reference circle. The rim counts most, because J grows with the square of the distance from the axis.',
  },
  'mechanical/M-4024': {
    figure: 'circular-arc-teeth', title: 'Contact of circular-arc teeth',
    labels: { r1: 'ρ_1', r2: 'ρ_2', al: 'α', b: 'b', px: 'p_x' },
    caption: 'Left: the convex tooth with the radius ρ_1 touches the hollow flank with the radius ρ_2 at one point, at the pressure angle α. Right: contact points on the face width b. They lie one axial pitch p_x apart and move along the teeth.',
  },
  'mechanical/M-4101': {
    figure: 'gear-gauge', title: 'Span over three teeth',
    labels: { W: 'W_k', k: 'k', dM: 'd_M' },
    caption: 'Two flat jaws touch the flanks on a line that is tangent to the base circle, so a small tilt of the micrometer does not change the reading.',
  },
  'mechanical/M-4102': {
    figure: 'gear-gauge', title: 'Dimension over two pins',
    labels: { M: 'M_R', D: 'D_M', dK: 'd_K' },
    caption: 'The pins lie in opposite spaces and stand out over the tip circle. The thinner the teeth, the deeper the pins sink in.',
  },
  'mechanical/M-4103': {
    figure: 'gear-tooth', title: 'Chord and constant chord',
    labels: { sc: 's_c', hc: 'h_c', scc: 's_cc', hcc: 'h_cc' },
    caption: 'The caliper rests on the tip and measures a straight chord. The upper chord lies where a rack tooth would touch, the lower one on the reference circle.',
  },
  'mechanical/M-4104': {
    figure: 'flank-bands', title: 'Limits of the measured tooth flank',
    labels: { d: 'd', FaT: 'F_α T', FbT: 'F_β T', b: 'b' },
    caption: 'The measured line of the profile must stay in a band of the width F_α T, the line along the face width b in a band of the width F_β T. The reference diameter is d.',
  },
  'mechanical/M-4105': {
    figure: 'double-flank-test', title: 'Double flank test of a gear',
    labels: { z: 'z', FidT: 'F_idT', fidT: 'f_idT' },
    caption: 'A spring presses the gear with z teeth against a master gear. The centre distance may change by F_idT over one turn and by f_idT within one tooth.',
  },
  'mechanical/M-4108': {
    figure: 'gear-blank-datum', title: 'Gear blank on its shaft',
    labels: { b: 'b', L: 'L', Dd: 'D_d', tr: 't_r', ta: 't_a' },
    caption: 'A gear with the face width b on a shaft with the bearing span L. The arrows show where the radial runout t_r and the axial runout t_a of the mounting surfaces are measured. The datum face has the diameter D_d.',
  },
  'mechanical/M-4201': {
    figure: 'gear-forces', title: 'Forces on the driven gear',
    labels: { Ft: 'F_t', Fr: 'F_r', Fa: 'F_a', beta: 'β', T: 'T' },
    caption: 'Left along the axis, right from above. The force stands at right angles to the flank, so slanted teeth add an axial part F_a.',
  },
  'mechanical/M-4202': {
    figure: 'tooth-root', title: 'Tooth as a cantilever',
    labels: { F: 'F_0', s: 's_F', h: 'h_F', phi: 'φ_L' },
    caption: 'The dashed parabola has the same bending stress everywhere. It touches the tooth at the weakest section, drawn in red.',
  },
  'mechanical/M-4203': {
    figure: 'gear-mesh', title: 'Pinion and gear in contact',
    labels: { a: 'a', alpha: 'α_wt', z1: 'z_1', z2: 'z_2' },
    caption: 'The flanks press on each other along the red line of action. The pressure is taken where it crosses the line of centres.',
  },
  'mechanical/M-4204': {
    figure: 'gear-size', title: 'Main sizes of a spur gear pair',
    labels: { a: 'a', d1: 'd_1', d2: 'd_2', b: 'b' },
    caption: 'The reference circles touch at the pitch point. Torque, ratio and allowable stresses give the centre distance and the width.',
  },
  'mechanical/M-4207': {
    figure: 'case-depth', title: 'Hardened layer of a gear tooth',
    labels: { t: 't', san: 's_an', rF: 'ρ_F', tH: 't_H', HV: 'HV_req' },
    caption: 'Left: a tooth with a hard layer of the depth t around a softer core. Right: the lower curve is the hardness that the material needs at each depth below the flank. The upper curve, the hardness that it has, must stay above it.',
  },
  'mechanical/M-4301': {
    figure: 'helical-pair-forces', title: 'Two helical gears and their lines of contact',
    labels: { f: 'F', d: 'd_P', s: 'σ_c' },
    caption: 'The teeth touch along short slanted lines (red). Several pairs of teeth share the load at the same time.',
  },
  'mechanical/M-4302': {
    figure: 'tooth-root-bending', title: 'Gear tooth as a short beam',
    labels: { w: 'W_t', s: 'σ_P' },
    caption: 'The force bends the tooth like a short beam. The root on the loaded side is pulled (red), and a crack would start there.',
  },
  'mechanical/M-4303': {
    figure: 'pitch-point-circles', title: 'Two teeth touching at the pitch point',
    labels: { s: 'σ_c', f: 'φ_t' },
    caption: 'Near the pitch point the flanks curve like the two dashed circles. The larger these are, the lower the contact stress.',
  },
  'mechanical/M-4304': {
    figure: 'tooth-single-contact', title: 'Gear tooth loaded where one pair carries alone',
    labels: { j: 'J_P', r: 'r_fP', k: 'K_fP' },
    caption: 'A parabola from the line of the force touches the root at the weakest section. The rounding there raises the stress (red).',
  },
  'mechanical/M-4305': {
    figure: 'gear-quality-curves', title: 'Dynamic factor over the pitch line speed',
    labels: { K: 'K_v', V: 'V', Q: 'Q_v', m: 'V_max' },
    caption: 'One curve for each quality, from coarse (top) to precise (bottom). Each ends at its highest speed.',
  },
  'mechanical/M-4306': {
    figure: 'tilted-mesh-load', title: 'Load across the face of a gear',
    labels: { F: 'F', d: 'd_P', w: 'w_max', S: 'S', S1: 'S_1' },
    caption: 'Left: pinion between its bearings. Right: bending and misalignment press the teeth harder at one end.',
  },
  'mechanical/M-4307': {
    figure: 'thin-rim-gear', title: 'Gear with a thin rim',
    labels: { t: 't_R', h: 'h_t', F: 'F' },
    caption: 'Left: a load on the tooth bends the thin rim below it. Right: section with the face width.',
  },
  'mechanical/M-4308': {
    figure: 'gear-life-curves', title: 'Life factors over the number of load cycles',
    labels: { N: 'N', Y: 'Y_N', Z: 'Z_N' },
    caption: 'Red: contact. Dark: bending of steel with 250 HB. Both scales are logarithmic.',
  },
  'mechanical/M-4309': {
    figure: 'gear-two-failures', title: 'Two ways in which a gear tooth fails',
    labels: { W: 'W_t', s: 'σ_P', c: 'σ_c' },
    caption: 'The load pulls at the root, where the tooth can break, and presses on the flank, which can become pitted.',
  },
  'mechanical/M-4313': {
    figure: 'open-mill-gear', title: 'Girth gear and pinion of a mill',
    labels: { nP: 'n_P', nG: 'n_G', dP: 'd_P', F: 'F' },
    caption: 'Left: the pinion turns the large toothed ring around the drum at the speed n_G. Right: the same from the side, with the face width F and the pinion with its pitch diameter d_P.',
  },
  'mechanical/M-4404': {
    figure: 'tooth-film', title: 'Two flanks as rollers with oil between them',
    labels: { h: 'h_min', u: 'u', w: 'w' },
    caption: 'At the pitch point the flanks roll on each other like two cylinders and draw oil into the gap. The film is drawn far too thick; it is thinnest near the exit.',
  },
  'mechanical/M-4405': {
    figure: 'scuffing-bell', title: 'Scatter of the scuffing temperature',
    labels: { s: 'θ_S', b: 'θ_B', q: 'Q', f: 'θ_fl' },
    caption: 'The temperature at which the flanks scuff varies around its mean. The red area is the chance that it lies below the contact temperature.',
  },
  'mechanical/M-4407': {
    figure: 'sliding-path', title: 'Sliding speed along the path of contact',
    labels: { vg: 'v_gmax', vm: 'v_g', e2: 'ε_2', e1: 'ε_1' },
    caption: 'At the pitch point (black) the teeth only roll. The further away they touch, the faster they slide. The lengths are given in base pitches.',
  },
  'mechanical/M-4408': {
    figure: 'gear-in-oil', title: 'Gear that dips into the oil of its housing',
    labels: { n: 'n', h: 'h', d: 'D_p', v: 'V_0', c: 'C_ch' },
    caption: 'The gear throws the oil up on one side. The drag torque (red) grows with the depth h and with the square of the speed.',
  },
  'mechanical/M-4410': {
    figure: 'gear-oil-viscosity', title: 'Gear pair in an oil bath and the viscosity it needs',
    labels: { d: 'd', n: 'n', v: 'v', nu: 'ν_40' },
    caption: 'The pinion with the pitch diameter d turns at the speed n. The slower the teeth move past each other, the thicker the oil has to be.',
  },
  'mechanical/M-4411': {
    figure: 'oil-jet-mesh', title: 'Oil jet into the parting side of a gear pair',
    labels: { v: 'v_j', V: 'V' },
    caption: 'The jet runs towards the pitch point. The teeth come out of the mesh to meet it and stop it near their tips.',
  },
  'mechanical/M-4412': {
    figure: 'gear-mesh', title: 'Two gears, one mesh frequency',
    labels: { z1: 'z_1', z2: 'z_2' },
    caption: 'Each tooth that passes the pitch point gives one beat. Both gears have the same mesh frequency f_z, but turn at different speeds.',
  },
  'mechanical/M-4501': {
    figure: 'bevel-pair', title: 'Pitch cones of a bevel gear pair',
    labels: { d1: 'δ_1', d2: 'δ_2', Re: 'R_e', b: 'b', de1: 'd_e1', de2: 'd_e2', dae1: 'd_ae1' },
    caption: 'Both pitch cones have their apex where the shaft axes cross. All tooth sizes shrink towards that point, so the module is given at the large end.',
  },
  'mechanical/M-4504': {
    figure: 'bevel-forces', title: 'Forces on the pinion',
    labels: { Fa1: 'F_a1', Fr1: 'F_r1', Ft: 'F_t', dm1: 'd_m1', lA: 'l_A', lB: 'l_B', RA: 'R_A', RB: 'R_B' },
    caption: 'The force acts in the middle of the face width. F_t points into the page here. An overhung pinion has both bearings behind the teeth, so bearing A carries more than the tooth force itself.',
  },
  'mechanical/M-4505': {
    figure: 'back-cones', title: 'Bevel gear pair and the spur gears that replace it',
    labels: { b: 'b', Re: 'R_e', d1: 'd_m1' },
    caption: 'Seen along the teeth in the middle of the width, each gear looks like a spur gear whose radius is the length of its back cone (red).',
  },
  'mechanical/M-4511': {
    figure: 'bevel-tolerance-diameter', title: 'Where the tolerances of a bevel gear are measured',
    labels: { dT: 'd_T', dm: 'd_m', a: 'δ' },
    caption: 'Bevel gear in section. The pitch cone meets the middle of the face at the mean pitch diameter. The tolerance diameter goes through the middle of the working depth there; it differs only if the two gears have different addenda.',
  },
  'mechanical/M-4601': {
    figure: 'worm-gear', title: 'Worm and wheel',
    labels: { a: 'a', d1: 'd_1', d2: 'd_2', px: 'p_x', gamma: 'γ' },
    caption: 'The worm is a screw. One turn moves the wheel on by z_1 teeth, one lead of the thread.',
  },
  'mechanical/M-4602': {
    figure: 'worm-gear', title: 'Forces on the worm',
    labels: { Ft: 'F_t1', Fx: 'F_x1', Fr: 'F_r', n: 'n_1' },
    caption: 'The large force lies along the worm: F_x1 turns the wheel. F_t1 brakes the worm and points across the page. F_r pushes the two apart.',
  },
  'mechanical/M-4603': {
    figure: 'worm-mesh', title: 'Worm and wheel',
    labels: { n: 'n_1', T: 'T_2', l: 'l_r', b: 'b' },
    caption: 'Left: the worm drives the wheel. Right: section through the worm; the wheel of width b wraps around it. The teeth can break off along the red arc.',
  },
  'mechanical/M-4604': {
    figure: 'worm-shaft', title: 'Worm shaft between its bearings',
    labels: { l: 'l', la: 'l_a', Fr: 'F_r', Fx: 'F_x1', f: 'f', df: 'd_f1' },
    caption: 'The red line shows the bent axis, drawn much too large. Seen from the side; the tangential force bends the shaft at right angles to the page as well.',
  },
  'mechanical/M-4605': {
    figure: 'gearbox-heat', title: 'Heat balance of a gearbox',
    labels: { P1: 'P_1', P2: 'P_2', Pv: 'P_v', A: 'A', T: 'θ', T0: 'θ_0', Pc: 'P_c' },
    caption: 'What goes in and does not come out turns into heat. The oil gets warmer until the housing gives off as much as the gears lose.',
  },
  'mechanical/M-4608': {
    figure: 'worm-error-marks', title: 'Worm and wheel with the errors that are limited',
    labels: { p: 'p_x', T: 'T_s', c: 'p_c', F: 'F_r' },
    caption: 'Top: worm with its pitch and the thickness of the thread. Bottom: wheel with the measured arc and its run-out.',
  },
  'mechanical/M-4610': {
    figure: 'crossed-gears', title: 'Crossed helical gears seen from above',
    labels: { z1: 'z_1', z2: 'z_2', S: 'Σ', d1: 'd_1', d2: 'd_2', n1: 'n_1', n2: 'n_2' },
    caption: 'Gear 2 lies on top of gear 1. The teeth touch in one point between them and slide along each other.',
  },
  'mechanical/M-4701': {
    figure: 'planetary-set', title: 'Planetary gear set',
    labels: { zs: 'z_s', zr: 'z_r', zp: 'z_p', ns: 'n_s', nr: 'n_r', nc: 'n_c' },
    caption: 'The planets roll between sun and ring gear and take the carrier along. With the ring gear held, the carrier turns the same way as the sun, but more slowly.',
  },
  'mechanical/M-4702': {
    figure: 'planetary-set', title: 'Room between the planets',
    labels: { zs: 'z_s', zr: 'z_r', zp: 'z_p', a: 'a_sp', sp: 's_p' },
    caption: 'Every planet has to find a tooth space in the sun and in the ring gear at the same time, and the tip circles of neighbours must not touch.',
  },
  'mechanical/M-4703': {
    figure: 'planetary-set', title: 'Forces on a planet',
    labels: { Ts: 'T_s', Tc: 'T_c', Ft: 'F_t', Fp: 'F_p', a: 'a' },
    caption: 'Sun and ring gear push the planet with the same force F_t on both sides. The pin holds both, so it carries twice that force.',
  },
  'mechanical/M-4704': {
    figure: 'planetary-set', title: 'Members of the set',
    labels: { ns: 'n_s', nr: 'n_r', nc: 'n_c', zs: 'z_s', zr: 'z_r' },
    caption: 'Power is only lost where teeth roll on each other, which is the motion seen from the carrier. If the whole set turns as a block, there is no loss.',
  },
  'mechanical/M-4705': {
    figure: 'planet-share', title: 'Planets that share the torque unevenly',
    labels: { F1: 'F_1', F2: 'F_2', F3: 'F_3', T: 'T' },
    caption: 'Planet 1 sits a little too early and takes the most load (long arrow). The others follow only after it has given way.',
  },
  'mechanical/M-4706': {
    figure: 'stepped-planets', title: 'Wolfrom gear, upper half',
    labels: { z1: 'z_1', zp1: 'z_p1', zp2: 'z_p2', z2: 'z_2', zs: 'z_s', n1: 'n_1', n2: 'n_2', nc: 'n_c' },
    caption: 'Ring gear 1 is held. The planets roll in it and turn ring gear 2 slowly, because their second step has other numbers of teeth.',
  },
  'mechanical/M-4707': {
    figure: 'power-split', title: 'Input shaft with two paths into a planetary set',
    labels: { P1: 'P_1', Pd: 'P_d', Pb: 'P_b', ib: 'i_b', zs: 'z_s', zr: 'z_r', T2: 'T_2' },
    caption: 'Example with the sun as the direct member and the carrier as the output. The second path drives the ring gear with the ratio i_b.',
  },
  'mechanical/M-4709': {
    figure: 'cycloid-disc', title: 'Cycloidal disc between the pins',
    labels: { Dp: 'D_p', dp: 'd_p', e: 'e' },
    caption: 'A disc with 11 waves among 12 pins. Its centre lies off the middle by the eccentricity e. In the ideal drive the disc touches every pin, but only one half of them (red) can push back.',
  },
  'mechanical/M-4710': {
    figure: 'wave-gear', title: 'Flexible cup pressed to an ellipse',
    labels: { w0: 'w_0', s: 's', dm: 'd_max', n1: 'n_1' },
    caption: 'The elliptical generator presses the thin cup into the ring at two places. The deflection is drawn much larger than it is.',
  },
  'mechanical/M-4711': {
    figure: 'two-stage-train', title: 'Two gear stages, pitch circles',
    labels: { u1: 'u_1', u2: 'u_2' },
    caption: 'Example with the least volume. The teeth mesh at the red points. The second stage carries the torque of the first one times u_1, so its gears are larger and its ratio is smaller.',
  },
  'mechanical/M-4712': {
    figure: 'gearbox-overhung', title: 'Motor, gearbox and a wheel on the output shaft',
    labels: { p: 'P', n1: 'n_1', n2: 'n_2', f: 'F_q', r: 'r', t: 'T_2' },
    caption: 'Motor at the left, gearbox in the middle. The chain or belt pulls sideways on the output shaft (red).',
  },
  'mechanical/M-4713': {
    figure: 'gearbox-housing', title: 'Split gearbox housing in section',
    labels: { s: 's', sc: 's_c', sf: 's_f', d: 'd', df: 'd_f', sff: 's_ff' },
    caption: 'The lower half has the wall s, the cover the thinner wall s_c. Cover bolts d join the flanges, and foundation bolts d_f hold the box on its base.',
  },
  'mechanical/M-4804': {
    figure: 'rack-axis', title: 'Slide driven by a pinion on a rack',
    labels: { m: 'm', v: 'v', Fa: 'F_a', d: 'd', i: 'i' },
    caption: 'Motor, gearbox and pinion travel with the slide. The rack holds back with the feed force F_a.',
  },
  'mechanical/M-5001': {
    figure: 'wire-grade-lines', title: 'Lowest strength of spring wire over its diameter',
    labels: { d: 'd', R: 'R_m,min' },
    caption: 'Top: grades SH and DH. Middle: SM and DM. Bottom: SL. The scale of the diameter is logarithmic.',
  },
  'mechanical/M-5004': {
    figure: 'wire-in-coil', title: 'Coil spring and the strength of its wire',
    labels: { d: 'd', t: 'τ', S: 'S_ut', y: 'S_sy' },
    caption: 'Left: the wire of a coil spring is twisted. Right: tensile strength (red) and torsional yield strength (dark) fall with the diameter.',
  },
  'mechanical/M-5007': {
    figure: 'spring-temperature', title: 'Modulus over temperature and a spring cold and hot',
    labels: { G0: 'G_0', GT: 'G_T', T0: 'T_0', T: 'T', R0: 'R_0', RT: 'R_T', m: 'm' },
    caption: 'The modulus falls in a straight line with the slope m. Under the same load the warm spring with the rate R_T sits a little lower than the cold one with R_0.',
  },
  'mechanical/M-5009': {
    figure: 'spring-group', title: 'Springs side by side and in a row',
    labels: { F: 'F', s: 's', Fi: 'F_i' },
    caption: 'Side by side every spring gives way by the same distance s and the forces add. In a row every spring carries the whole force F and the distances add.',
  },
  'mechanical/M-5101': {
    figure: 'coil-spring', title: 'Compression spring',
    labels: { d: 'd', D: 'D', F: 'F', s: 's', L0: 'L_0', L: 'L' },
    caption: 'Left without load, right under the force F. D is measured from wire centre to wire centre. The wire is twisted, and the inside of the coil carries the most stress.',
  },
  'mechanical/M-5102': {
    figure: 'coil-spring', title: 'Spring to be designed',
    labels: { D: 'D', d: 'd', F: 'F', s: 's' },
    caption: 'Force and stress fix the wire diameter d, the deflection s then fixes the number of coils. A larger coil makes the spring softer and raises the stress.',
  },
  'mechanical/M-5103': {
    figure: 'coil-spring', title: 'Lengths of a compression spring',
    labels: { d: 'd', D: 'D', p: 'm', L0: 'L_0', s: 's_n', L: 'L_n' },
    caption: 'Left the free spring, right the shortest length allowed in use. A small gap S_a has to stay between the coils; without it the spring has its solid length L_c.',
  },
  'mechanical/M-5104': {
    figure: 'spring-buckling', title: 'A slender spring bends out',
    labels: { D: 'D', L0: 'L_0', sK: 's_K', LK: 'L_K' },
    caption: 'After the deflection s_K the slender spring slips sideways. Below a certain ratio of length to diameter it never does.',
  },
  'mechanical/M-5105': {
    figure: 'haigh-diagram', title: 'Goodman line of the spring wire',
    labels: { sa: 'τ_a', sm: 'τ_m', limit: 'τ_W', rm: 'τ_B' },
    caption: 'The point is the stress in the spring. When only the stroke grows, the point moves up steeper than the arrow shows, at 45°.',
  },
  'mechanical/M-5107': {
    figure: 'coil-spring', title: 'Spring that swings by itself',
    labels: { d: 'd', D: 'D' },
    caption: 'The coils between two seats can swing up and down like the air in a pipe, even when the seats stand still. More coils and a larger diameter lower the frequency.',
  },
  'mechanical/M-5108': {
    figure: 'spring-side-load', title: 'Pressed and pushed sideways',
    labels: { F: 'F', FQ: 'F_Q', sQ: 's_Q', L: 'L', D: 'D' },
    caption: 'The seats stay parallel while the upper one moves by s_Q. The dashed line is the spring axis. The harder the spring is pressed, the less it resists sideways.',
  },
  'mechanical/M-5109': {
    figure: 'coil-spring', title: 'A blow on the spring',
    labels: { v: 'v' },
    caption: 'The upper end suddenly moves with the speed v. The lower coils do not know yet: the stress runs down the wire as a wave.',
  },
  'mechanical/M-5110': {
    figure: 'wire-yield', title: 'Shear stress over the wire radius',
    labels: { tS: 'τ_S', te: 'τ_e', tr: 'τ_r', d: 'd' },
    caption: 'Red: while the spring is pressed, the outer part of the wire yields. Black: after release a stress against the load stays at the surface.',
  },
  'mechanical/M-5112': {
    figure: 'rect-wire-spring', title: 'Section through the spring',
    labels: { b: 'b', h: 'h', D: 'D', F: 'F' },
    caption: 'The side b lies across the axis and h along it. Flat wire fills the room better than round wire, so the spring gives more force.',
  },
  'mechanical/M-5113': {
    figure: 'conical-spring', title: 'Conical spring',
    labels: { D1: 'D_1', D2: 'D_2', p: 'p', d: 'd', F: 'F' },
    caption: 'D_1 and D_2 are measured from wire centre to wire centre. The wide coils are the softest and lie down first.',
  },
  'mechanical/M-5114': {
    figure: 'nested-springs', title: 'Two springs, one inside the other',
    labels: { Da: 'D_a', Di: 'D_i', da: 'd_a', di: 'd_i', g: 'g', F: 'F' },
    caption: 'The inner spring is shorter by g and starts to work later. After that both push together and the set is stiffer.',
  },
  'mechanical/M-5115': {
    figure: 'pitch-spring', title: 'Unequal gaps and the force over the travel',
    labels: { F: 'F', F1: 'F_1', Fc: 'F_c', s1: 's_1', sc: 's_c' },
    caption: 'The narrow gaps close first, at the force F_1. From then on fewer coils give way and the line gets steeper, until all coils lie on each other.',
  },
  'mechanical/M-5116': {
    figure: 'coil-spring', title: 'Wire of a spring',
    labels: { d: 'd', D: 'D', p: 'p' },
    caption: 'Unrolled, one coil is a little longer than the circle π·D, because it also climbs by the pitch p.',
  },
  'mechanical/M-5201': {
    figure: 'extension-spring', title: 'Extension spring',
    labels: { F: 'F', d: 'd', D: 'D', LK: 'L_K' },
    caption: 'The coils touch and are pressed together by the initial tension F_0. The spring only opens when the force is larger.',
  },
  'mechanical/M-5202': {
    figure: 'extension-spring', title: 'Two weak points of the hook',
    labels: { F: 'F', rh: 'r_h', rt: 'r_t', A: 'σ_A', B: 'τ_B' },
    caption: 'At the back of the loop the wire is bent, with the most tension on the inside. Where the loop leaves the coils it is twisted around the small bend.',
  },
  'mechanical/M-5203': {
    figure: 'extension-spring', title: 'Lengths of an extension spring',
    labels: { F: 'F_1', d: 'd', D: 'D', LK: 'L_K', LH: 'L_H', L0: 'L_0' },
    caption: 'L_0 is measured between the inner edges of the loops. The touching coils take L_K, one wire diameter each.',
  },
  'mechanical/M-5204': {
    figure: 'hook-weak-spots', title: 'Extension spring with its weak spots',
    labels: { F: 'F_2', D: 'D', d: 'd', rh: 'r_h', rt: 'r_t' },
    caption: 'Red points: the back of the hook, which is bent, and the bend at its foot, which is twisted.',
  },
  'mechanical/M-5301': {
    figure: 'torsion-spring', title: 'Torsion spring seen along its axis',
    labels: { phi: 'φ', M: 'M', l1: 'l_1', l2: 'l_2', d: 'd', D: 'D' },
    caption: 'One arm is held, the other one turns by φ. The wire is bent all along the coils, and the inside of the coil carries the most stress.',
  },
  'mechanical/M-5302': {
    figure: 'torsion-spring', title: 'The coils close around the pin',
    labels: { phi: 'φ', D: 'D', Dd: 'D_d', Dn: 'D_iφ' },
    caption: 'Wound up by φ the spring has more and narrower coils. The dashed circle shows the new inner diameter; the hatched pin must stay smaller.',
  },
  'mechanical/M-5303': {
    figure: 'torsion-swing', title: 'Torsion spring between two moments',
    labels: { M1: 'M_1', M2: 'M_2', D: 'D', d: 'd' },
    caption: 'The leg swings between the two positions. The wire is stressed most at the inner side of the coil.',
  },
  'mechanical/M-5305': {
    figure: 'double-torsion', title: 'Double torsion spring on its rod',
    labels: { F: 'F', D: 'D', R: 'R', d: 'd' },
    caption: 'The force acts on the loop between the two coils. Each coil takes half of the moment.',
  },
  'mechanical/M-5306': {
    figure: 'torsion-bar', title: 'Torsion bar with a lever',
    labels: { l: 'l', a: 'a', d: 'd', F: 'F', phi: 'φ' },
    caption: 'The bar is held at the left. The force on the lever twists it over its whole length l, with the same stress everywhere on the surface.',
  },
  'mechanical/M-5307': {
    figure: 'spiral-spring', title: 'Spiral spring in a drum',
    labels: { M: 'M_0', d: 'd_K', D: 'D_H' },
    caption: 'The arbor winds the strip up. In a clock spring the coils lie against the drum at the start and around the arbor at the end.',
  },
  'mechanical/M-5308': {
    figure: 'strip-spring', title: 'Strip pulled off its drum',
    labels: { F: 'F', Ds: 'D_s', Dc: 'D_c', s: 's', t: 't', b: 'b' },
    caption: 'Only the short piece at the drum (red) is being bent straight. It is the same at every length, so the force F does not change. Right: the section of the strip.',
  },
  'mechanical/M-5401': {
    figure: 'disc-spring', title: 'Section of one disc',
    labels: { De: 'D_e', Di: 'D_i', h0: 'h_0', F: 'F', s1: 'σ_I', s2: 'σ_II', s3: 'σ_III', s4: 'σ_IV' },
    caption: 'The force presses the cone flat. The upper inner corner is pressed together hardest; the tension at the lower corners decides the fatigue life.',
  },
  'mechanical/M-5404': {
    figure: 'disc-stack-loop', title: 'Stack of discs and its force over the travel',
    labels: { F1: 'F_1', F2: 'F_2', D: 'D_e', L0: 'L_0', W: 'W_v' },
    caption: 'Two discs lie in each other in every packet. Pressing takes more force than the stack gives back; the area between both lines is heat.',
  },
  'mechanical/M-5405': {
    figure: 'disc-flats', title: 'Disc spring with ground faces, right half',
    labels: { F: 'F', t: 't_r', l0: 'l_0', w: 'w_r', De: 'D_e', b: 'b_k' },
    caption: 'The ground faces (red) move the forces towards each other, so the lever is shorter than the ring is wide. D_e is a diameter; half is drawn.',
  },
  'mechanical/M-5407': {
    figure: 'disc-stack-mandrel', title: 'Stack of disc springs on a mandrel',
    labels: { g: 'D_g', i: 'D_i', e: 'D_e', L: 'L_0', s: 's_1' },
    caption: 'Section of a stack. The gap between discs and mandrel lets the discs move when they are pressed.',
  },
  'mechanical/M-5408': {
    figure: 'finger-spring', title: 'Slotted disc from the front and in section',
    labels: { F: 'F', De: 'D_e', Di: 'D_i', Df: 'D_f', h: 'h_0', bs: 'b_s' },
    caption: 'The closed ring outside the slots is the spring. The fingers carry the force F to it like levers. The diameters are shown on the section.',
  },
  'mechanical/M-5409': {
    figure: 'wavy-ring', title: 'Ring with three waves',
    labels: { F: 'F', h: 'h', Dm: 'D_m', t: 't' },
    caption: 'The crests press on one part, the troughs on the other. Between them the strip bends and twists.',
  },
  'mechanical/M-5501': {
    figure: 'leaf-spring', title: 'Flat spring clamped at one end',
    labels: { L: 'L', t: 't', b: 'b', b1: 'b_1', F: 'F', s: 's' },
    caption: 'Side view above, plan below. A narrower free end makes the spring softer without more stress at the clamp.',
  },
  'mechanical/M-5502': {
    figure: 'leaf-pack', title: 'Leaf spring with full and graduated leaves',
    labels: { F: 'F', L: 'L', e: 'e', cu: 'c_u' },
    caption: 'The full leaves (red) reach to the eyes. Before clamping there is a gap c_u between them and the leaves below.',
  },
  'mechanical/M-5503': {
    figure: 'ring-spring', title: 'Ring spring, section along the axis',
    labels: { F: 'F', Da: 'D_a', Di: 'D_i', Aa: 'A_a', Ai: 'A_i' },
    caption: 'The force pushes the cones into each other. The outer rings are stretched, the inner rings pressed together.',
  },
  'mechanical/M-5504': {
    figure: 'wire-hook', title: 'Bent wire held at one end',
    labels: { l1: 'l_j', r: 'r_j', a: 'α_j', Fx: 'F_x', Fy: 'F_y', d: 'd' },
    caption: 'The wire is described from the clamp to the free end as straight pieces and bends. The forces act at the free end.',
  },
  'mechanical/M-5505': {
    figure: 'strip-clip', title: 'Strip with a bend, clamped at one end',
    labels: { f: 'F', d: 'f', l: 'l', s: 's', r: 'R' },
    caption: 'The dashed line shows the strip under load. The bend at the clamp carries the highest stress.',
  },
  'mechanical/M-5601': {
    figure: 'rubber-block', title: 'Rubber pad pressed and sheared',
    labels: { F: 'F', Fs: 'F_s', d: 'd', t: 't', fs: 'f_s' },
    caption: 'Pressed, the rubber has to flow out sideways between the plates, which makes it stiff. Sheared, it only slants.',
  },
  'mechanical/M-5602': {
    figure: 'rubber-bush', title: 'Rubber bush between two sleeves',
    labels: { di: 'd_i', de: 'd_e', L: 'L', T: 'T', Fr: 'F_r', Fa: 'F_a' },
    caption: 'Torque and axial force shear the rubber in rings. The radial force presses it on one side and pulls it on the other.',
  },
  'mechanical/M-5603': {
    figure: 'shore-needle', title: 'Needle of a hardness tester in rubber',
    labels: { S: 'S', E: 'E_BS' },
    caption: 'Left: a blunt needle presses into the rubber. Right: the modulus rises steeply with the hardness; the dark line is the relation by Gent.',
  },
  'mechanical/M-5604': {
    figure: 'mounted-machine', title: 'Machine on mounts',
    labels: { m: 'm', k: 'k', F0: 'F_0', FT: 'F_T' },
    caption: 'The force from the machine reaches the floor through the mounts. Soft mounts pass on only a small part of it.',
  },
  'mechanical/M-5605': {
    figure: 'mount-plan', title: 'Plan of a machine on four mounts',
    labels: { x: 'x_i', y: 'y_i', k: 'k_i', xS: 'x_S', yS: 'y_S', e: 'e' },
    caption: 'The round mark is the centre of gravity, the cross is the centre of stiffness. Without a distance between them all mounts sink alike.',
  },
  'mechanical/M-5606': {
    figure: 'buffer-stop', title: 'Load running against a buffer',
    labels: { m: 'm', v: 'v', F: 'F_D', s: 's' },
    caption: 'The buffer takes the kinetic energy of the load and the work of the drive over the stroke.',
  },
  'mechanical/M-5607': {
    figure: 'gas-spring-flap', title: 'Flap with a gas spring',
    labels: { phi: 'φ', H: 'H', G: 'm', F: 'F_1' },
    caption: 'The weight of the flap turns it down and the spring pushes it up. The hand force H at the edge makes up the difference; it is positive when you have to lift.',
  },
  'mechanical/M-6001': {
    figure: 'belt-drive', title: 'Open belt drive',
    labels: { d: 'd', D: 'D', C: 'C', beta: 'β_1', span: 'l_f' },
    caption: 'The belt lies on the small pulley over the arc β_1, which shrinks as the pulleys get more different or closer together.',
  },
  'mechanical/M-6002': {
    figure: 'belt-loop', title: 'Belt around several pulleys',
    labels: { d: 'd_i', beta: 'β_1', span: 'l_max' },
    caption: 'Pulleys inside the loop turn the same way. An idler on the back bends the belt the other way and raises the arcs of contact beside it.',
  },
  'mechanical/M-6003': {
    figure: 'belt-drive', title: 'Tensions of a belt drive',
    labels: { tight: 'T_1', slack: 'T_2', beta: 'β', v: 'v' },
    caption: 'The belt pulls harder on the tight side. How far the two tensions can differ depends on friction and on the arc of contact β.',
  },
  'mechanical/M-6004': {
    figure: 'belt-power-curve', title: 'Power over belt speed',
    labels: { best: 'v_opt', power: 'P_opt', end: 'v_0' },
    caption: 'Up to v_opt more speed brings more power. Beyond it the centrifugal force takes away more tension than the speed brings, until nothing is left at v_0.',
  },
  'mechanical/M-6005': {
    figure: 'belt-drive', title: 'Shaft load of a belt drive',
    labels: { tight: 'T_1', shaft: 'F_s', beta: 'β' },
    caption: 'Both spans pull the shafts together. The load on the shaft is the vector sum of the span forces.',
  },
  'mechanical/M-6006': {
    figure: 'belt-drive', title: 'Creep between tight and slack side',
    labels: { d: 'd_1', D: 'd_2', n1: 'n_1', n2: 'n_2', tight: 'T_1', slack: 'T_2' },
    caption: 'The belt is stretched more on the tight side and moves a little faster there. The driven pulley follows the slower slack side.',
  },
  'mechanical/M-6007': {
    figure: 'span-vibration', title: 'Free span after a tap',
    labels: { l: 'l', F: 'F', f: 'f' },
    caption: 'The span between the points where the belt leaves the pulleys swings like a string. The tighter it is, the higher the frequency.',
  },
  'mechanical/M-6009': {
    figure: 'crowned-rim', title: 'Crowned pulley with a flat belt',
    labels: { D: 'D', B: 'B', h: 'h', b: 'b', R: 'R' },
    caption: 'The crown is drawn much too high. The belt (red) runs to the largest diameter and stays there.',
  },
  'mechanical/M-6010': {
    figure: 'belt-stress-tour', title: 'Stress in the belt on its way round',
    labels: { s1: 'σ_1', sm: 'σ_max', D: 'D_j', v: 'v' },
    caption: 'The width of the band outside the belt shows its stress. It jumps up where the belt bends over a pulley, most at the small one.',
  },
  'mechanical/M-6011': {
    figure: 'round-belt-pair', title: 'Round belt around two pulleys',
    labels: { C: 'C', D1: 'D_1', D2: 'D_2', d: 'd', b: 'β' },
    caption: 'The belt is cut shorter than its path and stretched over the pulleys. Right: its section in a round groove.',
  },
  'mechanical/M-6103': {
    figure: 'belt-drive', title: 'V-belt drive',
    labels: { d: 'd', D: 'D', C: 'C', beta: 'β', v: 'v' },
    caption: 'Pitch diameters, centre distance and arc of contact on the small pulley. These values lead to the rating and the factors in the tables.',
  },
  'mechanical/M-6104': {
    figure: 'belt-press', title: 'Pressing on the free span of a V-belt',
    labels: { F: 'F_p', f: 'f', l: 'l', F0: 'F_0' },
    caption: 'A force in the middle of the span bends the belt by f. The needed force tells the tension.',
  },
  'mechanical/M-6105': {
    figure: 'belt-slide-range', title: 'Belt drive with a motor on a slide',
    labels: { E: 'E', i: 'i', s: 's' },
    caption: 'The motor moves in to put the belt on, and out to tighten it.',
  },
  'mechanical/M-6107': {
    figure: 'ribbed-belt-drive', title: 'Ribbed belt drive and the belt in its grooves',
    labels: { dk: 'd_k', dg: 'd_g', a: 'a', be: 'β', b: 'b' },
    caption: 'The arc of contact β on the small pulley limits the power. The width b is the number of ribs times their pitch.',
  },
  'mechanical/M-6108': {
    figure: 'cone-discs', title: 'Driver pulley at both ends of the range',
    labels: { Da: 'D_1a', Db: 'D_1b', phi: 'φ', x: 'x_1' },
    caption: 'Above the axis the discs are together and the belt runs outside. Below, the hatched disc has moved by x_1 and the belt runs near the shaft. D_1a and D_1b are diameters; half of each is drawn.',
  },
  'mechanical/M-6109': {
    figure: 'pulley-heavy-side', title: 'Belt pulley with a heavy side',
    labels: { d: 'd', l: 'l', n: 'n', m: 'm_zul' },
    caption: 'Left: section. Right: view along the shaft. The small mass (red) stands for the unbalance at the outside diameter.',
  },
  'mechanical/M-6202': {
    figure: 'belt-drive', title: 'Synchronous belt drive',
    labels: { d: 'd_1', D: 'd_2', C: 'C', beta: 'β', toothed: 'z_b' },
    caption: 'The pitch line of the belt runs on the pitch circles. The teeth on the arc β of the small pulley carry the load.',
  },
  'mechanical/M-6203': {
    figure: 'timing-belt-width', title: 'Timing belt on the small pulley',
    labels: { p: 'p', b: 'b_s', z: 'z_m', v: 'v' },
    caption: 'The teeth in mesh on the small pulley and the width of the belt set the power.',
  },
  'mechanical/M-6206': {
    figure: 'belt-axis', title: 'Carriage on a toothed belt',
    labels: { L1: 'L_1', m: 'm', d: 'd', F: 'F' },
    caption: 'The belt stretch from the driving pulley to the carriage (red) and the long way round over the idler hold the carriage like two springs. Both ends of the belt are clamped in the carriage.',
  },
  'mechanical/M-6302': {
    figure: 'sprocket', title: 'Chain wheel with three rollers',
    labels: { p: 'p', d: 'd', df: 'd_f', da: 'd_a,max', roller: 'd_r' },
    caption: 'The rollers sit on the pitch circle d, one pitch p apart. The root diameter d_f is measured at the bottom of the gaps, the tip diameter d_a over the teeth.',
  },
  'mechanical/M-6303': {
    figure: 'belt-drive', title: 'Chain drive',
    labels: { C: 'C', n1: 'z_1', n2: 'z_2', beta: 'β', toothed: 'X' },
    caption: 'The chain has to have a whole, best an even, number of links X, so the centre distance C follows from the chain.',
  },
  'mechanical/M-6304': {
    figure: 'chain-two-wheels', title: 'Chain drive with two wheels',
    labels: { n: 'n_1', z: 'z_1', y: 'z_2', a: 'a', v: 'v' },
    caption: 'The small wheel drives here. Its teeth and its speed decide how large the chain has to be.',
  },
  'mechanical/M-6305': {
    figure: 'chain-rating-tent', title: 'Rated power of a chain over its speed',
    labels: { a: 'P_R1', b: 'P_R2', o: 'n_opt', n: 'n_s' },
    caption: 'Below the peak the link plates limit the power. Above it the blows of the rollers do (red). Both axes are logarithmic.',
  },
  'mechanical/M-6306': {
    figure: 'sprocket', title: 'Chain leaving its wheel',
    labels: { p: 'p', h: 'h' },
    caption: 'A roller leaves the wheel at the top of its path, and half a tooth later the chain lies lower by h (dashed). Its speed along the span changes in the same rhythm.',
  },
  'mechanical/M-6307': {
    figure: 'belt-drive', title: 'Forces in a chain drive',
    labels: { tight: 'F_1', shaft: 'F_s', v: 'v', sag: 'f/l', toothed: 'q' },
    caption: 'The lower span pulls, the upper one hangs through under its own weight. The sag keeps a small tension in the slack side.',
  },
  'mechanical/M-6309': {
    figure: 'chain-oil-supply', title: 'Oil supply by speed and pitch of the chain',
    labels: { a: 'v_1', b: 'v_2', d: 'v_3', p: 'p' },
    caption: 'Each line is the highest speed for one kind of oiling. A chain with a larger pitch reaches it earlier. Both axes are logarithmic.',
  },
  'mechanical/M-6310': {
    figure: 'chain-climb', title: 'Worn chain on the chain wheel',
    labels: { h: 'h_g', p: 'p' },
    caption: 'Black: a new chain in the gaps. Red: a worn chain has longer links and rides higher, drawn much too large. When it gets near the tips of the teeth it jumps.',
  },
  'mechanical/M-6311': {
    figure: 'hanging-chain', title: 'Chain between two points',
    labels: { l: 'l', f: 'f', H: 'H', T: 'T', angle: 'θ', s: 's' },
    caption: 'The tension is smallest in the middle, where it is horizontal, and largest at the supports. The flatter the chain hangs, the larger both get.',
  },
  'mechanical/M-6312': {
    figure: 'silent-chain', title: 'Silent chain drive',
    labels: { z1: 'z_1', z2: 'z_2', a: 'a', b: 'b_min', v: 'v', beta: 'β_1' },
    caption: 'The links have teeth that sit in the gaps of the sprockets. The chain runs with the speed v over z_1 and z_2 teeth. The end view shows how plates side by side make up the width b_min.',
  },
  'mechanical/M-6313': {
    figure: 'chain-conveyor', title: 'Loaded chain on its track',
    labels: { qm: 'q_m', v: 'v', L: 'L', b: 'β', F1: 'F_1', Fv: 'F_v' },
    caption: 'The upper strand carries the load to the driving wheel. The lower strand comes back empty on its own track.',
  },
  'mechanical/M-6314': {
    figure: 'chain-sling-legs', title: 'Chain sling with two legs, and one link',
    labels: { m: 'm', b: 'β', d: 'd', w: 's_w' },
    caption: 'Left: the angle counts from the vertical. Right: links wear where they touch.',
  },
  'mechanical/M-6401': {
    figure: 'hoist-rope-pull', title: 'Hoist with its rope',
    labels: { S: 'S', d: 'd' },
    caption: 'The rope runs from the drum over the sheave of the hook. Right: section of a rope with six strands around a core.',
  },
  'mechanical/M-6402': {
    figure: 'drum-and-sheaves', title: 'Drum, sheaves and equalizer sheave of a hoist',
    labels: { D1: 'D_1', D2: 'D_2', D3: 'D_3' },
    caption: 'The diameters are measured to the middle of the rope. The equalizer sheave hardly turns and may be smaller.',
  },
  'mechanical/M-6403': {
    figure: 'rope-reeving', title: 'Tackle with four falls',
    labels: { G: 'G', F1: 'F_1', Fe: 'F_e', v: 'v', vr: 'v_r' },
    caption: 'Every fall between the two blocks carries a part of the weight. The rope pull at the drum is largest when the load goes up.',
  },
  'mechanical/M-6404': {
    figure: 'capstan', title: 'Rope around a drum',
    labels: { S1: 'S_1', S2: 'S_2', D: 'D', n: 'n', T: 'T' },
    caption: 'The rope force falls from the load side to the hand side with every turn n.',
  },
  'mechanical/M-6405': {
    figure: 'rope-sheave', title: 'Rope in the groove and around the sheave',
    labels: { d: 'd', D: 'D', F: 'F', w: 'ω', p: 'p' },
    caption: 'The groove holds the rope over the angle ω. The pressure is highest at the bottom and falls to both sides.',
  },
  'mechanical/M-6406': {
    figure: 'hanging-rope', title: 'Rope that stretches under a load',
    labels: { L: 'L', F: 'F', dL: 'Δ L', d: 'd', q: 'q' },
    caption: 'The dashed place is where the load would hang on a stiff rope. The stretch is drawn much too large.',
  },
  'mechanical/M-6407': {
    figure: 'rope-drum', title: 'Drum with rope in layers',
    labels: { D: 'D', Dm: 'D_m', d: 'd', p: 'p', l: 'l', S: 'S', t: 't' },
    caption: 'The upper half shows the section with two layers in the gaps of each other. The torque grows with the diameter of the last layer.',
  },
  'mechanical/M-7001': {
    figure: 'coupling-drive', title: 'Motor, coupling and machine',
    labels: { J1: 'J_1', J2: 'J_2', T1: 'T_A', T2: 'T_L', n: 'n' },
    caption: 'At the start the motor torque speeds up both sides. The coupling carries only the part for the load side.',
  },
  'mechanical/M-7002': {
    figure: 'jaw-coupling', title: 'Coupling with an elastic insert between motor and machine',
    labels: { JA: 'J_A', JL: 'J_L', T: 'T_AS', n: 'n' },
    caption: 'The shock from the motor side passes the red insert only as far as it has to speed up the other side.',
  },
  'mechanical/M-7003': {
    figure: 'sleeve-coupling', title: 'Sleeve coupling with cross pins',
    labels: { d: 'd', D: 'D', dp: 'd_p', T: 'T' },
    caption: 'Each pin goes through sleeve and shaft and is sheared at two places.',
  },
  'mechanical/M-7004': {
    figure: 'pin-bush', title: 'Pin with rubber bush',
    labels: { d: 'd', s: 's', c: 'c', F: 'F' },
    caption: 'The left flange holds the pin, the right one pushes on the bush. The pin bends like a short cantilever.',
  },
  'mechanical/M-7005': {
    figure: 'spider-coupling', title: 'Jaws with the rubber star between them',
    labels: { D: 'D', di: 'd_i', b: 'b', T: 'T' },
    caption: 'The dark jaws belong to one hub, the light ones to the other. For this direction of torque only the red arms are squeezed.',
  },
  'mechanical/M-7006': {
    figure: 'gear-coupling', title: 'Crowned hub tilted in its sleeve',
    labels: { th: 'θ', d: 'd', s: 's', Rc: 'R_c' },
    caption: 'In a tilted hub each tooth slides along the sleeve once per turn by the way s. The crowning lets it roll instead of pressing on its end.',
  },
  'mechanical/M-7008': {
    figure: 'coupling-offset', title: 'Shaft end pushed aside by the coupling',
    labels: { Fr: 'F_r', F1: 'F_1', F2: 'F_2', a: 'a', l: 'l', dr: 'Δ r' },
    caption: 'The two shafts are offset by Δr. The coupling pushes with the force F_r on the free end, and the bearings hold against it.',
  },
  'mechanical/M-7009': {
    figure: 'coupling-drive', title: 'Two inertias with an elastic coupling',
    labels: { J1: 'J_1', J2: 'J_2', C: 'C', T1: 'T_i', n: 'n' },
    caption: 'The two sides swing against each other with the coupling as a torsion spring.',
  },
  'mechanical/M-7010': {
    figure: 'cardan-shaft', title: 'Single universal joint',
    labels: { b: 'β', T: 'T', n: 'n' },
    caption: 'The driven shaft turns unevenly although the driving shaft on the left turns with constant speed.',
  },
  'mechanical/M-7011': {
    figure: 'cardan-shaft', title: 'Shaft with two universal joints',
    labels: { b1: 'β_1', b2: 'β_2', L: 'L', e: 'e', n: 'n' },
    caption: 'With equal angles and forks in line the second joint takes back the uneven motion of the first one.',
  },
  'mechanical/M-7012': {
    figure: 'cross-forces', title: 'Cross of a universal joint',
    labels: { F: 'F_max', Dk: 'D_k', d: 'd', s: 's' },
    caption: 'One yoke pushes on two opposite pins, the other yoke holds the other two. The needles sit in the caps on the pins.',
  },
  'mechanical/M-7013': {
    figure: 'safety-coupling', title: 'Shear pin and ball detent',
    labels: { d: 'd', F: 'F', a: 'α' },
    caption: 'Left: the pin shears where the two flanges meet. Right: the torque pushes the ball up the flank against the spring.',
  },
  'mechanical/M-7014': {
    figure: 'fluid-coupling', title: 'Fluid coupling, upper half',
    labels: { nP: 'n_P', nT: 'n_T', D: 'D', M: 'M' },
    caption: 'The pump on the left throws the oil outwards and the turbine on the right takes up its swing. The oil only circles while the turbine is slower. D is the outside diameter of the oil space; half of it is drawn.',
  },
  'mechanical/M-7101': {
    figure: 'disc-clutch', title: 'Clutch with one disc',
    labels: { F: 'F', Do: 'D_o', Di: 'D_i' },
    caption: 'The disc with its two linings is gripped between two plates, so there are two friction faces. A worn-in lining is pressed hardest at its inner edge.',
  },
  'mechanical/M-7102': {
    figure: 'disc-clutch', title: 'Pack of clutch discs',
    labels: { F: 'F', Do: 'D_o', Di: 'D_i', Fz: 'F_z' },
    caption: 'Outer discs (white) turn with the housing, inner discs with the shaft. Every disc has to slide in its splines, so less force arrives at the last one.',
  },
  'mechanical/M-7103': {
    figure: 'cone-clutch', title: 'Cone clutch',
    labels: { F: 'F', Do: 'D_o', Di: 'D_i', al: 'α' },
    caption: 'A small axial force F wedges the inner cone into the outer one. The angle α is measured between the cone and the axis.',
  },
  'mechanical/M-7104': {
    figure: 'speed-lines', title: 'Speeds while the clutch slips',
    labels: { n1: 'n_1', n2: 'n_2', ns: 'n_s', ts: 't_s' },
    caption: 'The driving side slows down, the driven side speeds up. The shaded area is the slip; multiplied by the clutch torque it is the heat.',
  },
  'mechanical/M-7106': {
    figure: 'friction-lining', title: 'Lining on a sliding face and the usual friction values',
    labels: { p: 'p', tf: 'τ_f', v: 'v', m1: 'μ_min', m2: 'μ_max' },
    caption: 'The pressure p presses the lining on the face that slides with the speed v. The bars show how wide the friction range of a material is.',
  },
  'mechanical/M-7107': {
    figure: 'lining-wear', title: 'Lining on its plate',
    labels: { h: 'h', A: 'A' },
    caption: 'The lining (red) may wear by the depth h, down to the dashed line. Then rivets or grooves come to the surface.',
  },
  'mechanical/M-7108': {
    figure: 'centrifugal-clutch', title: 'Shoes thrown outwards',
    labels: { D: 'D', rg: 'r_g', Fn: 'F_n', n: 'n' },
    caption: 'The shoes slide outwards on their guides and press on the drum. The dot marks the centre of mass of one shoe. Springs pull the shoes back.',
  },
  'mechanical/M-7109': {
    figure: 'jaw-clutch', title: 'Jaws, unrolled',
    labels: { h: 'h', s: 's', al: 'α', Ft: 'F_t' },
    caption: 'One flank of every jaw carries. The height h counts only where the flanks touch. A sloping flank pushes the halves apart.',
  },
  'mechanical/M-7110': {
    figure: 'roller-freewheel', title: 'Rollers between flats and ring',
    labels: { D: 'D', d: 'd', c: 'c', al: 'α', T: 'T' },
    caption: 'When the ring turns with the arrow, it drags the rollers into the narrow side of the gap and locks. The other way it runs free. The angle α is drawn larger than usual.',
  },
  'mechanical/M-7111': {
    figure: 'magnet-clutch', title: 'Magnetic clutch, upper half',
    labels: { d1: 'd_1', d2: 'd_2', d3: 'd_3', d4: 'd_4', g: 'g_0', F: 'F_o' },
    caption: 'The coil (red) drives the flux through both poles and the armature. The armature is pulled across the gap g_0. d_1 to d_4 are diameters; half of each is drawn.',
  },
  'mechanical/M-7112': {
    figure: 'clutch-pedal', title: 'From the pedal to the pressure plate',
    labels: { Fp: 'F_p', sp: 's_p', d1: 'd_1', d2: 'd_2', Fb: 'F_b', s: 's', Fo: 'F_o' },
    caption: 'The foot presses oil from the small to the larger piston. This moves the release bearing, and the levers lift the plate off the linings.',
  },
  'mechanical/M-7113': {
    figure: 'synchro-ring', title: 'Ring on its cone, and the pointed teeth',
    labels: { Fs: 'F_s', al: 'α', dm: 'd_m', b: 'b', th: 'θ' },
    caption: 'Left: the ring grips the cone and drags the gear to the new speed. Right: until then the points of the teeth lie on each other and the sleeve cannot pass.',
  },
  'mechanical/M-7114': {
    figure: 'wet-discs', title: 'Open clutch with oil, upper half',
    labels: { do: 'd_o', di: 'd_i', h: 'h', Q: 'Q', n1: 'n_1', n2: 'n_2' },
    caption: 'The oil flows outwards through the gaps and is sheared between discs that turn at different speeds. The gaps are drawn much too wide. d_o and d_i are diameters; half of each is drawn.',
  },
  'mechanical/M-7201': {
    figure: 'block-brake', title: 'Block on a lever',
    labels: { F: 'F', a: 'a', b: 'b', c: 'c', N: 'N', D: 'D' },
    caption: 'The friction force acts along the top of the drum, at the distance c from the pivot. Depending on the direction of rotation it presses the block on or lifts it off.',
  },
  'mechanical/M-7202': {
    figure: 'drum-shoes', title: 'Two shoes inside a drum',
    labels: { D: 'D', a: 'a', F: 'F', t1: 'θ_1', t2: 'θ_2', c: 'c' },
    caption: 'Both shoes turn about the pivot at the bottom and are pushed apart at the top. The angles start at the line from the drum centre to the pivot.',
  },
  'mechanical/M-7203': {
    figure: 'band-brake', title: 'Band around a drum',
    labels: { F: 'F', l: 'l', a1: 'a_1', a2: 'a_2', F1: 'F_1', F2: 'F_2', beta: 'β', D: 'D' },
    caption: 'With the arrow the left end is the tight one. Here it lies on the other side of the pivot and helps to pull the lever down. In a simple brake it is fixed at the pivot, so a_1 is zero.',
  },
  'mechanical/M-7204': {
    figure: 'caliper-disc', title: 'Pad on a disc',
    labels: { Do: 'D_o', Di: 'D_i', th: 'θ', rF: 'r_F', F: 'F' },
    caption: 'The pad is a piece of a ring with the angle θ. The dot shows where the piston should press. On the right the two pads that squeeze the disc.',
  },
  'mechanical/M-7206': {
    figure: 'speed-lines', title: 'Speed during a stop',
    labels: { n: 'n', nb: 'n_1', td: 't_d', tb: 't_b', t: 't' },
    caption: 'During the delay a load that drives makes the shaft even faster. Then the brake closes and the speed falls to zero. The shaded area gives the turns in which the brake rubs.',
  },
  'mechanical/M-7207': {
    figure: 'heat-steps', title: 'Temperature over many stops',
    labels: { Ta: 'T_a', Tmax: 'T_max', Tmin: 'T_min', dT: 'Δ T', tc: 't_c' },
    caption: 'Every stop lifts the temperature by the same step. The hotter the brake, the faster it cools, so after a while the peaks stay level.',
  },
  'mechanical/M-7208': {
    figure: 'hot-drum', title: 'Heat leaves the brake',
    labels: { P: 'P', Pc: 'P_c', Pr: 'P_r', Ts: 'T_s', Ta: 'T_a' },
    caption: 'The friction heat P leaves the surface in two ways: with the moving air and by radiation. In steady work both together equal P.',
  },
  'mechanical/M-7209': {
    figure: 'hoist-drum', title: 'Brake, gearbox, drum and load',
    labels: { TB: 'T_B', i: 'i', D: 'D', m: 'm', v: 'v', F: 'F' },
    caption: 'The brake (red) sits on the fast shaft, where the torque is small. Here the load hangs on two falls of rope, so each carries half of it.',
  },
  'mechanical/M-7211': {
    figure: 'braking-vehicle', title: 'Forces on a braking vehicle',
    labels: { G: 'a', NV: 'N_V', NH: 'N_H', BV: 'B_V', BH: 'B_H', L: 'L', a: 'a_v', h: 'h' },
    caption: 'The deceleration a causes an inertia force at the height of the centre of gravity, which presses the front axle down.',
  },
  'mechanical/M-7301': {
    figure: 'offset-body', title: 'Hollow cylinder beside its axis of rotation',
    labels: { D: 'D', d: 'd', L: 'L', e: 'e' },
    caption: 'About its own axis the cylinder has the inertia J_x. Turning about the lower axis adds its mass times the square of the distance e.',
  },
  'mechanical/M-7302': {
    figure: 'screw-drive', title: 'Motor, gearbox and slide on a screw',
    labels: { JM: 'J_M', J1: 'J_1', i: 'i', J2: 'J_2', m: 'm', u: 'u', F: 'F' },
    caption: 'In one turn of the screw the slide moves by u. For a rack or belt u is the circumference of the pinion or pulley.',
  },
  'mechanical/M-7303': {
    figure: 'start-torque', title: 'Torque while starting',
    labels: { TM: 'T_M', TL: 'T_L', n: 'n_j' },
    caption: 'Only the torque between the two curves speeds the machine up. The start ends where they cross.',
  },
  'mechanical/M-7304': {
    figure: 'motion-profile', title: 'Speed of one move',
    labels: { v: 'v', t1: 't_1', t2: 't_2', t3: 't_3', t: 't', s1: 's_1', s2: 's_2', s3: 's_3' },
    caption: 'The area below the line is the distance. The dashed line is a move with limited jerk and the same times: its corners are soft, but its acceleration is higher in the middle of a ramp.',
  },
  'mechanical/M-7305': {
    figure: 'duty-cycle', title: 'Speed and torque in one cycle',
    labels: { n: 'n_p', Tp: 'T_p', Tr: 'T_rms', t: 't' },
    caption: 'Above the speed, below the torque of the motor: speeding up, running, braking, rest. The dashed line is the effective torque, which heats the motor as much as the real one.',
  },
  'mechanical/M-7306': {
    figure: 'drive-train', title: 'Power on its way to the load',
    labels: { PM: 'P_M', PL: 'P_L', PV: 'P_V', nM: 'n_M', nL: 'n_L', i: 'i' },
    caption: 'Every stage takes a share of the power. The motor on the left has to cover the load and all losses.',
  },
  'mechanical/M-7307': {
    figure: 'inclined-load', title: 'Load on a slope',
    labels: { m: 'm', al: 'α', F: 'F', D: 'D', v: 'v' },
    caption: 'The drum pulls the load up at the speed v. With an angle of 90° the load hangs freely, as on a hoist.',
  },
  'mechanical/M-7308': {
    figure: 'rolling-wheel', title: 'Wheel on a track',
    labels: { D: 'D', d: 'd', f: 'f', F: 'F' },
    caption: 'Wheel and track flatten a little, so the support force acts by the arm f in front of the centre. Friction in the bearing of diameter d adds to it. The arm is drawn much too large.',
  },
  'mechanical/M-7309': {
    figure: 'torque-diagram', title: 'Torque over one cycle',
    labels: { T: 'T_j', Tm: 'T_m', dE: 'Δ E', phi: 'φ_j' },
    caption: 'Above the mean torque the flywheel takes up energy, below it gives it back. Here the largest swing is one of the shaded areas.',
  },
  'mechanical/M-7310': {
    figure: 'rim-flywheel', title: 'Flywheel with arms',
    labels: { Do: 'D_o', Di: 'D_i', b: 'b', n: 'n' },
    caption: 'The rim carries its own centrifugal force like a hoop. Between the arms it also bends outwards.',
  },
  'mechanical/M-7311': {
    figure: 'spinning-disc', title: 'Stresses in a spinning disc',
    labels: { D: 'D', d: 'd', n: 'n', st: 'σ_t', sr: 'σ_r' },
    caption: 'Right: stresses from the centre to the edge. The hoop stress is highest at the bore. The radial stress is zero at both edges.',
  },
  'mechanical/M-7312': {
    figure: 'duty-cycle-heat', title: 'Load and temperature over several cycles',
    labels: { x: 'x_j', h: 'h_max', t: 't_j' },
    caption: 'Below, the load of each step; above, the temperature. After some time each cycle begins and ends at the same temperature.',
  },
  'mechanical/M-7313': {
    figure: 'friction-wheels', title: 'Two wheels pressed together',
    labels: { FN: 'F_N', d1: 'd_1', d2: 'd_2', T1: 'T_1', T2: 'T_2', a: 'a' },
    caption: 'The contact force F_N gives the friction that turns the second wheel. It loads the bearings of both shafts.',
  },
  'mechanical/M-8001': {
    figure: 'cam-motion', title: 'Lift, speed and acceleration',
    labels: { s: 's', v: 'v', a: 'a', h: 'h', beta: 'β' },
    caption: 'A cycloidal rise. Lift, speed and acceleration have no steps, so the follower runs quietly.',
  },
  'mechanical/M-8003': {
    figure: 'disc-cam', title: 'Disc cam with roller',
    labels: { Db: 'D_b', Dr: 'D_r', e: 'e', al: 'α' },
    caption: 'The dashed circle is the base circle. The force acts along the normal through the contact point, which leans against the follower by the pressure angle α.',
  },
  'mechanical/M-8004': {
    figure: 'rocker-cam', title: 'Roller on a swinging arm',
    labels: { l: 'l', a: 'a', psi: 'ψ', Dr: 'D_r' },
    caption: 'The arm turns about the pivot on the right. With the arrow the cam surface runs away from the pivot, so the arm is pulled.',
  },
  'mechanical/M-8005': {
    figure: 'disc-cam', title: 'Pressure angle and offset',
    labels: { Db: 'D_b', e: 'e', al: 'α_1' },
    caption: 'A larger base circle or an offset to the side where the cam surface comes up makes the pressure angle α_1 of the rise smaller.',
  },
  'mechanical/M-8006': {
    figure: 'cam-curvature', title: 'Sharpest place of a cam',
    labels: { rp: 'ρ_p', rc: 'ρ_min', Dr: 'D_r' },
    caption: 'The roller centre runs on the dashed path. The radius of the cam is smaller by the radius of the roller; if nothing is left, the cam is undercut.',
  },
  'mechanical/M-8007': {
    figure: 'cam-contact', title: 'Force on the roller',
    labels: { N: 'N', F: 'F', Fq: 'F_q', al: 'α', Dr: 'D_r', rc: 'ρ_c' },
    caption: 'The cam pushes square to its surface. One part lifts the follower, the other one presses it against its guide.',
  },
  'mechanical/M-8008': {
    figure: 'cam-spring', title: 'Follower with return spring',
    labels: { m: 'm', c: 'c', F0: 'F_0' },
    caption: 'The spring keeps the roller on the cam. Everything between spring and roller counts as moving mass.',
  },
  'mechanical/M-8009': {
    figure: 'cam-spring', title: 'Torque on the camshaft',
    labels: { m: 'm', c: 'c', F0: 'F_0', T: 'T' },
    caption: 'During the rise the shaft works against spring and inertia. During the return the spring drives the shaft.',
  },
  'mechanical/M-8010': {
    figure: 'barrel-cam', title: 'Drum cam with a groove',
    labels: { D: 'D', Dr: 'D_r', h: 'h', F: 'F', n: 'n' },
    caption: 'The groove winds around the drum and carries the roller along the axis by the lift h.',
  },
  'mechanical/M-8011': {
    figure: 'eccentric-cam', title: 'Eccentric disc',
    labels: { e: 'e', D: 'D', Dr: 'D_r', phi: 'φ' },
    caption: 'The disc turns about the small circle, not about its own centre. The angle φ starts where the follower is lowest.',
  },
  'mechanical/M-8013': {
    figure: 'dwell-vibration', title: 'Lift of the cam and motion of the follower',
    labels: { h: 'h', th: 't_h', xr: 'x_r' },
    caption: 'Dashed: the lift that the cam gives. Red: the end of a soft follower, with the error drawn larger than it is. After the stroke it swings on with the amplitude x_r.',
  },
  'mechanical/M-8101': {
    figure: 'mechanism-joints', title: 'Joints of a mechanism',
    labels: { one: 'j_1', two: 'j_2' },
    caption: 'Four links with the frame: cam, roller and arm. Each pin leaves one freedom, the contact between cam and roller leaves two. The roller can also turn idle.',
  },
  'mechanical/M-8102': {
    figure: 'four-bar', title: 'Four-bar linkage',
    labels: { a: 'a', b: 'b', c: 'c', d: 'd', phi: 'φ', theta: 'θ', psi: 'ψ', mu: 'μ' },
    caption: 'All angles start from the line of the two fixed pivots. The transmission angle μ shows how well the coupler pushes the output arm.',
  },
  'mechanical/M-8103': {
    figure: 'four-bar', title: 'Four-bar linkage in motion',
    labels: { a: 'a', b: 'b', c: 'c', d: 'd', phi: 'φ', T: 'T_3' },
    caption: 'The output arm delivers the torque against the load. The torque at the crank follows from the ratio of the speeds.',
  },
  'mechanical/M-8104': {
    figure: 'slider-crank', title: 'Slider crank with offset',
    labels: { r: 'r', l: 'l', e: 'e', phi: 'φ', beta: 'β', F: 'F', H: 'H' },
    caption: 'The slider line can pass beside the crank centre by the offset. The rod pushes the slider also against its guide.',
  },
  'mechanical/M-8105': {
    figure: 'slider-crank', title: 'Slider crank with counterweight',
    labels: { r: 'r', l: 'l', phi: 'φ', mK: 'm_K', mG: 'm_G', rG: 'r_G' },
    caption: 'The counterweight sits opposite the crank pin. It balances the rotating mass and a share of the oscillating mass.',
  },
  'mechanical/M-8106': {
    figure: 'slotted-arm', title: 'Crank with slotted arm',
    labels: { a: 'a', c: 'c', d: 'd', psi: 'ψ', H: 'H' },
    caption: 'The arm turns back where the crank is square to it. The upper arc of the crank circle is longer, so that stroke takes more time.',
  },
  'mechanical/M-8107': {
    figure: 'geneva-drive', title: 'Geneva drive with four slots',
    labels: { C: 'C', r: 'r', R: 'R', phi: 'φ' },
    caption: 'The pin enters a slot, turns the wheel by one step and leaves it again. During the rest of the turn the wheel stands still.',
  },
  'mechanical/M-8108': {
    figure: 'ratchet-pawl', title: 'Ratchet and pawl',
    labels: { D: 'D', gamma: 'γ', F: 'F_t', T: 'T' },
    caption: 'The loaded flank leans back under the tip by the angle γ, so the load pulls the pawl into the tooth.',
  },
  'mechanical/M-8109': {
    figure: 'toggle-links', title: 'Toggle',
    labels: { l1: 'l_1', l2: 'l_2', h: 'h', F: 'F', Q: 'Q', a1: 'α_1', a2: 'α_2' },
    caption: 'The flatter the links lie, the larger is the force at the slider for the same force at the knee.',
  },
  'mechanical/M-8110': {
    figure: 'eccentric-clamp', title: 'Eccentric clamp',
    labels: { F: 'F', a: 'a', D: 'D', e: 'e', phi: 'φ', Q: 'Q' },
    caption: 'The disc turns about a pivot beside its centre. The angle φ is 0° where the centre is level with the pivot and 90° at the dead centre.',
  },
  'mechanical/M-8203': {
    figure: 'oring-extrusion-gap', title: 'O-ring with a back-up ring at the gap',
    labels: { p: 'p', S: 'S', b: 'b_1', s: 's' },
    caption: 'The pressure p pushes the O-ring towards the gap S. The back-up ring of the thickness s closes the gap, and the groove gets wider to b_1.',
  },
  'mechanical/M-8204': {
    figure: 'oring-groove', title: 'O-ring in its groove',
    labels: { t: 't', b: 'b', d2: 'd_2', d3: 'd_3' },
    caption: 'The round cord is squeezed to the depth t. The free room beside it takes up swelling and thermal expansion. The bottom of the groove has the diameter d_3.',
  },
  'mechanical/M-8205': {
    figure: 'oring-sliding-contact', title: 'Contact of a squeezed O-ring',
    labels: { pm: 'p_m', b: 'b_1', t: 't', F: 'F_f', p: 'p' },
    caption: 'The ring is squeezed into the depth t and touches the sliding part over the width b_1. The contact pressure is highest in the middle, with p_m from the squeeze alone.',
  },
  'mechanical/M-8207': {
    figure: 'lip-seal', title: 'Lip on the shaft, held by its spring',
    labels: { w: 'w', Fg: 'F_g', p: 'p', d: 'd', q: 'P' },
    caption: 'The garter spring pulls the lip on to the shaft. The heat of the narrow contact flows along the shaft to both sides. d is the diameter; half is drawn.',
  },
  'mechanical/M-8208': {
    figure: 'face-seal', title: 'Mechanical seal, upper half',
    labels: { da: 'd_a', di: 'd_i', dh: 'd_h', p: 'p', Fs: 'F_s', pf: 'p_f' },
    caption: 'The rotating ring slides on the resting ring at the red line. Above d_h the fluid presses the faces together.',
  },
  'mechanical/M-8209': {
    figure: 'seal-film', title: 'Film between the two seal rings',
    labels: { hi: 'h_i', dh: 'Δ h', p: 'p', Q: 'Q', L: 'L' },
    caption: 'The gap is drawn far too wide. The fluid is under pressure outside and creeps inwards between the rings; its pressure falls on the way (red).',
  },
  'mechanical/M-8210': {
    figure: 'stuffing-box', title: 'Packing around a shaft',
    labels: { F: 'F_0', d: 'd', D: 'D', L: 'L', p: 'p' },
    caption: 'The gland on the right presses the rings. Their pressure on the shaft falls towards the fluid on the left.',
  },
  'mechanical/M-8212': {
    figure: 'labyrinth', title: 'Labyrinth seal, upper half',
    labels: { Pu: 'P_u', Pd: 'P_d', W: 'W', c: 'δ', D: 'D' },
    caption: 'In every gap the gas speeds up, and in the chamber behind it whirls and loses this speed. So each tooth takes a part of the pressure. D is a diameter; half of it is drawn.',
  },
  'mechanical/M-8301': {
    figure: 'bonded-lap', title: 'Glued lap joint and scarf joint',
    labels: { F: 'F', l: 'l', t: 't', th: 'θ' },
    caption: 'The glue line is drawn in red and much too thick. The lap joint is loaded in shear, the scarf joint in shear and a little tension.',
  },
  'mechanical/M-8302': {
    figure: 'bond-stress', title: 'Shear stress along the overlap',
    labels: { F: 'F', l: 'l', t1: 't_1', t2: 't_2', tau1: 'τ_1', tau2: 'τ_2', tm: 'τ_m', tmin: 'τ_min' },
    caption: 'The curve belongs to the glue line above it. The ends carry the most, the middle almost nothing.',
  },
  'mechanical/M-8303': {
    figure: 'bonded-shaft', title: 'Shaft glued into a hub',
    labels: { T: 'T', Fa: 'F_a', d: 'd', L: 'L' },
    caption: 'The adhesive (red, drawn much too thick) fills the gap over the whole length and is loaded in shear.',
  },
  'mechanical/M-8304': {
    figure: 'bond-strength-steps', title: 'Strength of an adhesive from new to design',
    labels: { tc: 'τ_c', gT: 'γ_T', ga: 'γ_a', gL: 'γ_L', Sd: 'S_d', ta: 'τ_a' },
    caption: 'Heat, ageing and load cycles each take a share of the strength τ_c. The safety factor S_d gives the design strength τ_a.',
  },
  'mechanical/M-8305': {
    figure: 'snap-hook', title: 'Snap hook behind the edge that holds it',
    labels: { L: 'L', h: 'h', y: 'y', a1: 'α_1', W1: 'W_1' },
    caption: 'Dashed: on the way in, the slope of the head slides over the edge and the hook bends up by the undercut y. The largest strain is at the root, or further out in a hook with a strong taper.',
  },
  'mechanical/M-8306': {
    figure: 'annular-snap', title: 'Cap that snaps over a tube',
    labels: { d: 'd', t: 't', c: 'c', W1: 'W_1', q: 'q' },
    caption: 'The bead inside the cap has to stretch over the bead of the tube. The end of the wall is a distance c away, and the shorter it is, the easier the wall gives way.',
  },
  'mechanical/M-8307': {
    figure: 'press-fit', title: 'Metal pin pressed into a plastic boss',
    labels: { p: 'p_0', d: 'd', D: 'D', di: 'd_h', l: 'L', F: 'F_a', T: 'T' },
    caption: 'The pin is larger than the hole by the interference and stretches the boss. With time the plastic creeps and the pressure fades, while the size stays the same.',
  },
  'mechanical/M-8308': {
    figure: 'plastic-boss', title: 'Screw in a plastic boss',
    labels: { TA: 'T_u', FV: 'F_V', D: 'D', d: 'd', db: 'd_b', le: 'l_e', dh: 'd_h' },
    caption: 'The screw cuts its thread into the hole and stretches between head and thread. The boss is pressed apart by the flanks.',
  },
  'mechanical/M-8309': {
    figure: 'film-hinge', title: 'Living hinge, flat and folded',
    labels: { l: 'l', t: 't', g: 'g', r: 'r' },
    caption: 'Left as moulded, right folded by half a turn. The outer face of the web gets longer, the inner one shorter; r is the radius of the middle of the web.',
  },
  'mechanical/M-8310': {
    figure: 'plastic-insert', title: 'Metal insert in a plastic boss',
    labels: { D: 'D', Db: 'D_b', L: 'L', d: 'd', F: 'F' },
    caption: 'A pull on the screw shears the plastic along the red faces. If the boss is thin, it tears off below the insert instead.',
  },
  'mechanical/N-1101': {
    figure: 'seated-person', title: 'Heat balance of a person',
    labels: { ta: 't_a', tr: 't_r', va: 'v_a', RH: 'RH', M: 'M_t', Icl: 'I_c', C: 'C_c', R: 'R_c', E: 'E_s' },
    caption: 'When the losses match the heat produced, people feel neutral.',
  },
  'mechanical/N-1102': {
    figure: 'globe-thermometer', title: 'Globe between radiation and air',
    labels: { tg: 't_g', ta: 't_a', v: 'v_a', D: 'D_g', tr: 't_r' },
    caption: 'In wind the globe stays closer to the air and the correction grows.',
  },
  'mechanical/N-1104': {
    figure: 'seated-person', title: 'Air and surfaces around a person',
    labels: { ta: 't_a', tr: 't_r', va: 'v_a', C: 'h_c', R: 'h_r', to: 't_o' },
    caption: 'The faster the air, the more its own temperature counts.',
  },
  'mechanical/N-1106': {
    figure: 'comfort-band', title: 'Accepted room temperature',
    labels: { tm: 't_m', tn: 't_n', tL: 't_L2', tU: 't_U2', to: 't_o' },
    caption: 'People adapt to the weather of the last days, not to that of the hour.',
  },
  'mechanical/N-1108': {
    figure: 'draught-desk', title: 'Air outlet above a desk',
    labels: { ta: 't_a', va: 'v_a', Tu: 'T_u', DR: 'DR' },
    caption: 'Unsteady air is felt more than a smooth stream of the same mean velocity.',
  },
  'mechanical/N-1109': {
    figure: 'draught-desk', title: 'Warm above, cold below',
    labels: { dth: 'Δ t_h', tF: 't_F', dtp: 'Δ t_p', PD: 'PD' },
    caption: 'Each cause has its own share; the largest one decides.',
  },
  'mechanical/N-1110': {
    figure: 'globe-thermometer', title: 'The three thermometers',
    labels: { tg: 't_g', ta: 't_a', tnw: 't_nw', W: 'WBGT' },
    caption: 'The wet thermometer counts most, because sweat has to evaporate.',
  },
  'mechanical/N-1201': {
    figure: 'ventilated-room', title: 'Fresh air for a room',
    labels: { fresh: 'L_f', ex: 'L_e', lout: 'L_z', n: 'n_p', V: 'V_r' },
    caption: 'The fresh air has to serve the persons and to replace the exhaust air.',
  },
  'mechanical/N-1203': {
    figure: 'ventilated-room', title: 'Carbon dioxide in a room',
    labels: { fresh: 'L_f', out: 'c_o', C: 'c_t', V: 'V_r', src: 'g_c', n: 'n_p' },
    caption: 'The level rises until the fresh air carries off as much as the persons breathe out.',
  },
  'mechanical/N-1204': {
    figure: 'ventilated-room', title: 'Sources, filters and air cleaner',
    labels: { out: 'C_o', C: 'C_t', V: 'V_r', src: 'G', leak: 'a_l', clean: 'Q_c', fresh: 'a_o', eta: 'η_o' },
    caption: 'Fresh air and leaks bring some of the pollutant in; filters and the air cleaner take it out.',
  },
  'mechanical/N-1001': {
    figure: 'summer-day', title: 'Course of the design day',
    labels: { t: 't_sh', tm: 't_wp', r: 'Δ t_r', hi: 't_max', lo: 't_min', tx: 'τ_h' },
    caption: 'The hours are those of table 4.1.11 of the code.',
  },
  'mechanical/N-1007': {
    figure: 'degree-day-year', title: 'Temperature of the days over a year',
    labels: { th: 't_h', tc: 't_c', tb: 't_b', Dh: 'D_h', Dc: 'D_c', tm: 't_m' },
    caption: 'Below the balance point the building needs heat; between it and the base line its own gains are enough.',
  },
  'mechanical/N-2001': {
    figure: 'room-loads', title: 'Room in winter',
    labels: { loss: 'Q_b', tn: 't_n', tw: 't_wn', H: 'H_r', A: 'A_f' },
    caption: 'Every part that borders on a colder space loses heat.',
  },
  'mechanical/N-2003': {
    figure: 'tall-house-gaps', title: 'Tall building in winter',
    labels: { v: 'v_0', h: 'h', hz: 'H_b', ts: 't_s', tn: 't_n', tw: 't_wn', L: 'L' },
    caption: 'At half the height the warm air presses neither in nor out.',
  },
  'mechanical/N-2101': {
    figure: 'room-loads', title: 'Room in summer',
    labels: { sun: 'Q_s', tr: 'Q_t', roof: 't_wl', tn: 't_n', A: 'A_f' },
    caption: 'The sun through the window is often the largest part.',
  },
  'mechanical/N-2104': {
    figure: 'room-loads', title: 'Heat that arises in the room',
    labels: { person: 'Q_p', light: 'Q_z', mach: 'Q_m', wet: 'G_w', A: 'A_f' },
    caption: 'Persons give off heat and moisture, lamps and most machines only heat.',
  },
  'mechanical/N-2106': {
    figure: 'room-loads', title: 'Heavy outer wall and a room next door',
    labels: { jp: 'J_p', tr: 'Q_o', nb: 'Q_i', tls: 'Δ t_ls', tn: 't_n', tw: 't_wp' },
    caption: 'A heavy wall evens out the day, so the mean of the day counts.',
  },
  'mechanical/N-2109': {
    figure: 'loads-by-hour', title: 'Two rooms and their sum',
    labels: { q: 'Q_j', Qm: 'Q_m', tm: 'τ_m' },
    caption: 'Blue: room to the east, yellow: room to the west, red: both together.',
  },
  'mechanical/N-2110': {
    figure: 'air-coil', title: 'Fresh air brought to the state of the room',
    labels: { t1: 't_o', W1: 'W_o', t2: 't_i', W2: 'W_i', qc: 'Q_f', mw: 'G_w' },
    caption: 'In summer heat and water have to be taken out, in winter both have to be added.',
  },
  'mechanical/N-2206': {
    figure: 'room-loads', title: 'Outdoor air through leaks',
    labels: { leak: 'L_i', tn: 't_i', tw: 't_o', V: 'V_r' },
    caption: 'The air that enters has to be brought to the state of the room.',
  },
  'mechanical/N-2207': {
    figure: 'air-handling-unit', title: 'Room, fresh air and coil',
    labels: { to: 't_o', mo: 'L_f', Qc: 'Q_c', ti: 't_i' },
    caption: 'The coil has to take the heat of the room and of the fresh air.',
  },
  'mechanical/N-3001': {
    figure: 'workshop-balance', title: 'Heat, moisture and fumes in a workshop',
    labels: { Gp: 'G_n', tj: 't_j', tn: 't_p', Qf: 'Q', V: 'V_r' },
    caption: 'The largest need decides on the air flow.',
  },
  'mechanical/N-3003': {
    figure: 'workshop-balance', title: 'Air in and out of a workshop',
    labels: { Gp: 'G_p', Gj: 'G_j', tj: 't_j', Gz: 'G_zj', tn: 't_n', tw: 't_w', Qh: 'Q_h', Qf: 'Q_f', Gx: 'G_x', tx: 't_x' },
    caption: 'When the fans blow in less than the hood takes out, cold air enters through gaps.',
  },
  'mechanical/N-3004': {
    figure: 'stack-hall', title: 'Warm hall with openings low and high',
    labels: { A1: 'A_1', A2: 'A_2', H: 'H', hn: 'h_n', tn: 't_n', tw: 't_w', p1: 'p_1', p2: 'p_2', Q: 'Q', L: 'L_w' },
    caption: 'Below the neutral level air is drawn in, above it air is pressed out.',
  },
  'mechanical/N-3005': {
    figure: 'cross-ventilation', title: 'Wind through a room',
    labels: { V: 'V_w', A1: 'A_1', A2: 'A_2', v1: 'v_1', L: 'L_w', c1: 'C_p1', c2: 'C_p2', Vr: 'V_r' },
    caption: 'With unequal openings the air is faster in the smaller one.',
  },
  'mechanical/N-3006': {
    figure: 'stack-hall', title: 'Wind and warm air together',
    labels: { A1: 'A_1', A2: 'A_2', H: 'H', tn: 't_n', tw: 't_w', L: 'L_w', Vw: 'V_w', c1: 'C_p1', c2: 'C_p2' },
    caption: 'Wind on the low openings helps; wind on the high ones acts against the warm air.',
  },
  'mechanical/N-3113': {
    figure: 'refrigerant-room', title: 'Room with a possible leak',
    labels: { A: 'A_f', H: 'H_r', G: 'M', L: 'L_s', n: 'V_c' },
    caption: 'The exhaust starts when gas is detected, from inside or outside the room.',
  },
  'mechanical/N-3201': {
    figure: 'refrigerant-room', title: 'Machine room of a chiller',
    labels: { A: 'A_f', H: 'H_r', G: 'G', Q: 'Q', L: 'L_s', Lj: 'L_z', F: 'F_o' },
    caption: 'The same room needs a small flow every day and a large one after a leak.',
  },
  'mechanical/N-3202': {
    figure: 'refrigerant-room', title: 'Room with equipment that gives off heat',
    labels: { Q: 'Q', L: 'L_p', Lj: 'L_j', tj: 't_j', tp: 't_p', F: 'F_o', n: 'V_r' },
    caption: 'Cool air enters low, warm air leaves high.',
  },
  'mechanical/N-3203': {
    figure: 'garage-ventilation', title: 'Closed garage',
    labels: { Lp: 'L_p', Lj: 'L_j', H: 'H_r', A: 'A_f', n: 'n_k', m: 'm_g', y: 'y_a' },
    caption: 'Supply air is a little less than the exhaust, so that no gas gets into the building.',
  },
  'mechanical/N-3204': {
    figure: 'kitchen-hood', title: 'Hood over a stove at a wall',
    labels: { L1: 'L_1', l: 'l_h', H: 'H', vf: 'v_f', Lj: 'L_j', Lz: 'L_z', vo: 'v_o', Q: 'Q', tp: 't_p' },
    caption: 'The lower the hood hangs, the less air it needs.',
  },
  'mechanical/N-3302': {
    figure: 'clean-room', title: 'Clean room with mixed flow',
    labels: { Ls: 'L_s', Lf: 'L_f', eta: 'η_h', etav: 'η_v', Na: 'N_a', Ns: 'N_s', H: 'H_r', A: 'A_f', No: 'N_o' },
    caption: 'Most of the air goes round through the filters again.',
  },
  'mechanical/N-3401': {
    figure: 'leakage-curve', title: 'Points of the test and their curves',
    labels: { p: 'p_j', L: 'L_j', L50: 'L_50', px: 'p_x', Lx: 'L_x' },
    caption: 'Red: overpressure, blue: underpressure. The mean of both counts.',
  },
  'mechanical/N-4001': {
    figure: 'fire-growth-curve', title: 'Heat release of the design fire over time',
    labels: { Q: 'Q', Qg: 'Q_g', t: 't_g', td: 't_d', a: 'α_g' },
    caption: 'From the design value on the fire burns steadily.',
  },
  'mechanical/N-4002': {
    figure: 'smoke-layer-room', title: 'Fire, plume and smoke layer',
    labels: { Q: 'Q', Z: 'Z', M: 'M', V: 'V', ts: 't_s', t0: 't_0' },
    caption: 'The higher the layer, the more air the plume takes in: more smoke, but cooler.',
  },
  'mechanical/N-4003': {
    figure: 'atrium-spill-plume', title: 'Smoke that turns around the edge of a balcony',
    labels: { Q: 'Q', b: 'b', H1: 'H_1', Zb: 'Z_b', M: 'M', ts: 't_s' },
    caption: 'The width of the plume is that of the opening and the depth of the balcony together.',
  },
  'mechanical/N-4004': {
    figure: 'atrium-spill-plume', title: 'Smoke and flames from a window',
    labels: { Q: 'Q', Aw: 'A_w', Hw: 'H_w', Zw: 'Z_w', M: 'M', ts: 't_s' },
    caption: 'The fire gets its air through the lower part of the same opening.',
  },
  'mechanical/N-4101': {
    figure: 'smoke-layer-room', title: 'Clear height and smoke layer',
    labels: { Z: 'Z', d: 'd_1', Hq: 'H_q', H: 'H_n', hf: 'h_f' },
    caption: 'The layer must be deep enough for the exhaust and leave the clear height below.',
  },
  'mechanical/N-4102': {
    figure: 'smoke-layer-room', title: 'Exhaust of a smoke zone',
    labels: { Q: 'Q', Z: 'Z', M: 'M', V: 'V', H: 'H_n', Af: 'A_f' },
    caption: 'Up to 6 m the floor area decides, above it the plume of the fire.',
  },
  'mechanical/N-4104': {
    figure: 'smoke-inlet-depth', title: 'Inlet in the ceiling',
    labels: { d: 'd_b', a: 'a', V: 'V_1', lw: 'l_w', t0: 't_0' },
    caption: 'With too much flow the inlet draws clean air through the smoke: the broken blue line.',
  },
  'mechanical/N-4105': {
    figure: 'smoke-layer-room', title: 'Smoke vents in the roof and air inlets below',
    labels: { Q: 'Q', M: 'M', d: 'd_b', Av: 'A_v', A0: 'A_0', t0: 't_0' },
    caption: 'The warm smoke pushes itself out, as long as enough air can enter below.',
  },
  'mechanical/N-4107': {
    figure: 'smoke-layer-room', title: 'Smoke out, air in',
    labels: { V: 'V', A0: 'V_b' },
    caption: 'The air enters below the smoke layer.',
  },
  'mechanical/N-4108': {
    figure: 'smoke-zones-system', title: 'System for two storeys',
    labels: { V1: 'V_j', H: 'H_j', Vf: 'V_f', Vs: 'V_s', Ad: 'A_d', k: 'k_j' },
    caption: 'The smoke of the zone on fire can reach one neighbour.',
  },
  'mechanical/N-4201': {
    figure: 'pressurised-stair', title: 'Stair with supply air, one storey on fire',
    labels: { L: 'L', L1: 'L_1', L2: 'L_2', Hs: 'H_s' },
    caption: 'The open doors take most of the air.',
  },
  'mechanical/N-4203': {
    figure: 'door-against-pressure', title: 'Door seen from above',
    labels: { W: 'W_m', d: 'd_m', F: 'F_p', p: 'p_d', Mc: 'M_c' },
    caption: 'The push acts at the handle, the pressure in the middle of the leaf.',
  },
  'mechanical/N-4006': {
    figure: 'flame-plume', title: 'Flames of a fire and the virtual origin of its plume',
    labels: { Q: 'Q', D: 'D', zf: 'z_f', z0: 'z_0' },
    caption: 'The virtual origin lies below the fire for wide fires and above its base for small, intense ones.',
  },
  'mechanical/N-4007': {
    figure: 'flame-plume', title: 'State of the plume at one height',
    labels: { Q: 'Q', z: 'z', z0: 'z_0', Dp: 'D_p', tc: 't_c', M: 'M' },
    caption: 'The axis is warmer than the mean of the plume.',
  },
  'mechanical/N-4106': {
    figure: 'smoke-vent-test', title: 'Test of a smoke vent',
    labels: { M: 'M_i', Av: 'A_v', dp: 'Δ p_i', rho: 'ρ_0' },
    caption: 'The fan sets the pressure, and the flow through the open vent is measured.',
  },
  'mechanical/N-4109': {
    figure: 'smoke-inlet-pair', title: 'Two inlets of one smoke zone',
    labels: { S: 'S_m', Vi: 'V_i', V: 'V' },
    caption: 'The distance is measured from edge to edge.',
  },
  'mechanical/N-4110': {
    figure: 'smoke-layer-room', title: 'A high space that fills with smoke',
    labels: { Q: 'Q', Hq: 'z', H: 'H', Af: 'A' },
    caption: 'Without an exhaust the layer grows down towards the floor.',
  },
  'mechanical/N-4111': {
    figure: 'smoke-layer-room', title: 'Exhaust that holds the smoke layer at one height',
    labels: { Q: 'Q', Z: 'z', M: 'M', V: 'V', ts: 't_p', t0: 't_0' },
    caption: 'In steady state the fans remove as much smoke as the plume brings.',
  },
  'mechanical/N-4112': {
    figure: 'hot-layer-plume', title: 'A plume that stops below hot air',
    labels: { Q: 'Q', th: 't_h', zh: 'z_h', tp: 't_p', t0: 't_0', Hb: 'H_b' },
    caption: 'The broken red line is the beam of a smoke detector below the hot air.',
  },
  'mechanical/N-4113': {
    figure: 'smoke-backflow', title: 'Air against smoke in an opening',
    labels: { Q: 'Q', v: 'v', H: 'H', tf: 't_f', t0: 't_0' },
    caption: 'If the air is too slow, smoke creeps out along the ceiling.',
  },
  'mechanical/N-4114': {
    figure: 'smoke-layer-room', title: 'Smoke zone of a garage',
    labels: { V: 'V_z', H: 'H_n', Af: 'A_f' },
    caption: 'A zone may have at most 2000 m².',
  },
  'mechanical/N-4204': {
    figure: 'door-against-pressure', title: 'Door seen from above',
    labels: { W: 'W', d: 'd', F: 'F', p: 'Δ p', Mc: 'F_c' },
    caption: 'The push acts at the knob, the pressure in the middle of the leaf.',
  },
  'mechanical/N-4205': {
    figure: 'leaky-room', title: 'A room under pressure and its leaks',
    labels: { Ls: 'L_s', dp: 'Δ p', L: 'L', A: 'A_j', v: 'v', r: 'r_j' },
    caption: 'Doors leak along their edges, walls through many fine gaps.',
  },
  'mechanical/N-4206': {
    figure: 'gaps-in-series', title: 'Three barriers with their gaps',
    labels: { L: 'L', dp: 'Δ p', A1: 'A_j' },
    caption: 'The barrier with the smallest area takes the largest share of the pressure.',
  },
  'mechanical/N-4207': {
    figure: 'stack-effect-shaft', title: 'Pressure of a warm shaft in winter',
    labels: { H: 'H', Hn: 'H_n', dpa: 'Δ p_a', dpb: 'Δ p_b', to: 't_o', ts: 't_s', Aa: 'A_a', Ab: 'A_b' },
    caption: 'In summer, with a cool shaft, all flows turn around.',
  },
  'mechanical/N-4208': {
    figure: 'fire-room-pressure', title: 'A room on fire and its neutral plane',
    labels: { tf: 't_f', t0: 't_0', h: 'h', dpb: 'Δ p_b', Vs: 'V_s', Vi: 'V_i' },
    caption: 'The gas that leaves has a much larger volume than the air that enters.',
  },
  'mechanical/N-4209': {
    figure: 'pressurised-stair', title: 'A stair with supply air',
    labels: { L: 'L', Hs: 'H', A: 'A_sb' },
    caption: 'This calculation holds for closed doors. Open doors take far more air: see mechanical/N-4201.',
  },
  'mechanical/N-4210': {
    figure: 'smoke-zone-vent', title: 'The storey on fire is vented',
    labels: { dpo: 'Δ p_bo', dpf: 'Δ p_bf', Av: 'A_v', Ae: 'A_e', L: 'L_v' },
    caption: 'Air flows from the other storeys into the one on fire and keeps the smoke there.',
  },
  'mechanical/N-4211': {
    figure: 'smoke-purge-curve', title: 'Smoke that is left over time',
    labels: { c0: 'c_0', c: 'c', t: 't', n: 'n' },
    caption: 'The curve holds when the smoke is well mixed with the air of the room.',
  },
  'mechanical/N-4212': {
    figure: 'elevator-piston', title: 'A car that moves up, away from the floor on fire',
    labels: { v: 'v', As: 'A_s', Aa: 'A_a', Ars: 'A_rs', Air: 'A_ir', Aio: 'A_io', dpr: 'Δ p_ri', dps: 'Δ p_so' },
    caption: 'Without a lobby the shaft door is the only barrier between shaft and building.',
  },
  'mechanical/N-6001': {
    figure: 'free-air-jet', title: 'Free jet from a round outlet',
    labels: { V: 'V', v0: 'v_0', A: 'A_0', vx: 'v_x', vr: 'v_r', r: 'r', x: 'x', X: 'X', L: 'L', n: 'V_x' },
    caption: 'The throw is measured to the point where the axis has the end velocity.',
  },
  'mechanical/N-6002': {
    figure: 'free-air-jet', title: 'Free jet from a long slot, in section',
    labels: { V: 'q', v0: 'v_0', A: 'b', vx: 'v_x', vr: 'v_y', r: 'y', x: 'x', X: 'X', L: 'L', n: 'q_x' },
    caption: 'A flat jet slows down less than a round one.',
  },
  'mechanical/N-6003': {
    figure: 'bent-air-jet', title: 'Cold jet from a nozzle',
    labels: { v0: 'v_0', A: 'A_0', al: 'α_0', ts: 't_s', h0: 'h_0', hz: 'h_z', x: 'x', z: 'z', vx: 'v_x', tx: 't_x', tr: 't_r', xz: 'x_z' },
    caption: 'A warm jet bends upwards in the same way.',
  },
  'mechanical/N-6004': {
    figure: 'ceiling-air-jet', title: 'Cold jet along the ceiling',
    labels: { v0: 'v_0', A: 'A_0', ts: 't_s', tr: 't_r', xs: 'x_s', L: 'L' },
    caption: 'The attached length ends where the jet leaves the ceiling.',
  },
  'mechanical/N-6005': {
    figure: 'ceiling-air-jet', title: 'Side wall grille and the occupied zone',
    labels: { V: 'V', n: 'n', v0: 'v_0', A: 'A_0', X: 'X', L: 'L', vL: 'v_L', vz: 'v_z' },
    caption: 'The air returns along the floor, through the zone where people are.',
  },
  'mechanical/N-6006': {
    figure: 'diffuser-pair', title: 'Ceiling diffusers side by side',
    labels: { V: 'V', v0: 'v_0', l: 'l', H: 'H', hz: 'h_z', vz: 'v_z', xz: 'x_z', Af: 'A_f', n: 'n' },
    caption: 'The way of the jet runs along the ceiling and down to the occupied zone.',
  },
  'mechanical/N-6009': {
    figure: 'vertical-air-jet', title: 'Warm air blown down',
    labels: { v0: 'v_0', A: 'A_0', ts: 't_s', tr: 't_r', y: 'y', vy: 'v_y', ty: 't_y', ym: 'y_m', Kn: 'K_n' },
    caption: 'Cold air blown down is drawn on by its weight instead and does not turn back.',
  },
  'mechanical/N-6101': {
    figure: 'draft-chart', title: 'Comfortable field of the draft temperature',
    labels: { dt: 't_x', v: 'v_x', th: 'θ' },
    caption: 'To the left the air is cooler than the room, to the right warmer.',
  },
  'mechanical/N-6102': {
    figure: 'draft-chart', title: 'Measured points and the comfortable field',
    labels: { dt: 't_x', v: 'v_x', th: 'ADPI' },
    caption: 'The index is the share of all points that lie in the green field.',
  },
  'mechanical/N-6103': {
    figure: 'ventilated-room', title: 'Air that enters, reaches people and leaves',
    labels: { fresh: 'c_0', C: 'c_z', V: 'V', ex: 'c_R', n: 'N' },
    caption: 'If the exhaust is cleaner than the air around people, supply air is lost.',
  },
  'mechanical/N-6104': {
    figure: 'ventilated-room', title: 'Supply air that carries the heat away',
    labels: { fresh: 't_s', C: 't_n', V: 'V', n: 'N', src: 'Q_s' },
    caption: 'A larger temperature difference needs less air.',
  },
  'mechanical/N-6105': {
    figure: 'return-opening', title: 'Air in front of a return grille',
    labels: { V: 'V', A: 'A_g', vg: 'v_g', x: 'x', vx: 'v_x' },
    caption: 'The velocity falls with the square of the distance.',
  },
  'mechanical/N-6107': {
    figure: 'displacement-room', title: 'Room with displacement ventilation',
    labels: { V: 'V', ts: 't_s', te: 't_e', hs: 'h_s', H: 'H', F: 'Φ_j', Af: 'A_f', dtv: 'Δ t_v' },
    caption: 'The border of the two layers lies where the plumes carry as much air as is supplied.',
  },
  'mechanical/N-6108': {
    figure: 'raised-floor', title: 'Air supply through a raised floor',
    labels: { V: 'V', tp: 't_p', to: 't_o', tn: 't_n', th: 't_h', l: 'l_p', Qz: 'Q_z', Qf: 'Q_f' },
    caption: 'The green line is the top of the occupied zone.',
  },
  'mechanical/N-6110': {
    figure: 'cold-glass-flow', title: 'Cold air in front of a glass wall',
    labels: { H: 'H', tw: 't_w', tr: 't_r', x: 'x', vx: 'v_x', tx: 't_x' },
    caption: 'Beyond 2 m the velocity hardly falls any more.',
  },
  'mechanical/N-6111': {
    figure: 'warm-object-plume', title: 'Plume above a warm object',
    labels: { Q: 'Φ_k', y: 'y', y0: 'y_v', V: 'V_y', yt: 'y_t', ym: 'y_m', dt: 'Δ t_m', d: 'd' },
    caption: 'The plume grows as if it came from the virtual origin below the object.',
  },
  'mechanical/N-6201': {
    figure: 'duct-shapes', title: 'Free section of a duct',
    labels: { V: 'V', a: 'a', b: 'b', D: 'D', v: 'v' },
    caption: 'A flat duct needs more sheet metal and loses more pressure than a square one.',
  },
  'mechanical/N-6202': {
    figure: 'duct-shapes', title: 'Air that leaks from ducts',
    labels: { p: 'p_w', Q: 'Q_a', A: 'A_d', V: 'V' },
    caption: 'Ducts leak at their seams and joints.',
  },
  'mechanical/N-5008': {
    figure: 'zone-fresh-air', title: 'One system for zones with different needs',
    labels: { Vot: 'V_ot', Vst: 'V_st', X: 'X', Y: 'Y', Z: 'Z', Vs: 'V_si', Vo: 'V_oi' },
    caption: 'The red zone asks for the greatest share of fresh air.',
  },
  'mechanical/N-5114': {
    figure: 'air-unit-pressure', title: 'Pressures of an air handling unit',
    labels: { dpi: 'Δ p_i', dps: 'Δ p_s', dpr: 'Δ p_r', pt: 'p_t', pe: 'p_e', vf: 'v_f', dpin: 'Δ p_in' },
    caption: 'The external pressure is what the unit leaves for the ducts.',
  },
  'mechanical/N-5116': {
    figure: 'condensate-drain', title: 'Drain pipe of a cooling coil',
    labels: { V: 'V', w1: 'w_1', w2: 'w_2', Mw: 'M_w', i: 'i', d: 'd', h: 'h_d', v: 'v' },
    caption: 'The space above the water lets air pass.',
  },
  'mechanical/N-5208': {
    figure: 'vav-box', title: 'Terminal with damper and reheat coil',
    labels: { ts: 't_s', tn: 't_n', th: 't_h', Vmax: 'V_max', Vmin: 'V_min', Qs: 'Q_s', Qr: 'Q_r', Qh: 'Q_h' },
    caption: 'The smallest flow keeps the room supplied with fresh air.',
  },
  'mechanical/N-7009': {
    figure: 'water-pipe', title: 'Pipe of a heating loop',
    labels: { G: 'G', v: 'v', d: 'd_c', dw: 'd_w', s: 'δ', l: 'l', R: 'R', dP: 'Δ P' },
    caption: 'Small pipes lose much pressure: the loss grows with about the fifth power of the diameter.',
  },
  'mechanical/N-7101': {
    figure: 'water-loop', title: 'Units on a common pipe',
    labels: { G: 'G', Q: 'Q', dt: 'Δ t', Gj: 'G_s', Qj: 'Q_j' },
    caption: 'Each unit adds the flow that its load and temperature difference need.',
  },
  'mechanical/N-7102': {
    figure: 'water-pipe', title: 'Chilled water pipe',
    labels: { G: 'G', v: 'v', d: 'd_j', l: 'l', R: 'R', dP: 'Δ P', d1: 'd_1', d2: 'd_2' },
    caption: 'Diameters between the two limits give the usual friction per metre.',
  },
  'mechanical/N-7103': {
    figure: 'gravity-heating', title: 'Two storeys of a two-pipe heating system',
    labels: { tg: 't_g', th: 't_h', rg: 'ρ_g', rh: 'ρ_h', h: 'h', p: 'H_g' },
    caption: 'The higher radiator gets the additional pressure.',
  },
  'mechanical/N-7104': {
    figure: 'parallel-loops', title: 'Loops between the same two points',
    labels: { Pb: 'Δ P_i', Pmin: 'Δ P_min', Pmax: 'Δ P_max', Px: 'Δ P_x' },
    caption: 'A valve in the near loop takes the excess pressure.',
  },
  'mechanical/N-7106': {
    figure: 'parallel-loops', title: 'Branches of a two-pipe system',
    labels: { P0: 'Δ P_0', H: 'H', Ps: 'Δ P_si', Pb: 'Δ P_bi', Pr: 'Δ P_ri' },
    caption: 'With direct return, as drawn, the last branch has the longest way. With reverse return all ways are about as long.',
  },
  'mechanical/N-7107': {
    figure: 'valve-circuit', title: 'Balancing valve in a branch',
    labels: { G: 'G', Pv: 'Δ P_v', K: 'K_v', lv: 'l_v' },
    caption: 'The valve takes the pressure that the branch does not need.',
  },
  'mechanical/N-7109': {
    figure: 'valve-circuit', title: 'Control valve and coil',
    labels: { G: 'G', Pc: 'Δ P_c', Pv: 'Δ P_min', P: 'Δ P', K: 'K_vs', S: 'S', lv: 'l_v' },
    caption: 'The authority is the share of the valve in the pressure of the branch.',
  },
  'mechanical/N-7112': {
    figure: 'water-loop', title: 'Heating system with its pump',
    labels: { G: 'G_i', Q: 'Q', dt: 'Δ T', H: 'H_i', L: 'Σ L', eta: 'η_i' },
    caption: 'The pipe length counts supply and return.',
  },
  'mechanical/N-7113': {
    figure: 'water-loop', title: 'Air conditioning water system with its pump',
    labels: { G: 'G_i', Q: 'Q', dt: 'Δ T', H: 'H_i', L: 'Σ L', eta: 'η_i' },
    caption: 'The pipe length counts supply and return.',
  },
  'mechanical/N-7202': {
    figure: 'make-up-water', title: 'Make-up water of a closed system',
    labels: { Vs: 'V_s', Vt: 'V_t', Gp: 'G_p', Gm: 'G_m', pp: 'p_p', p0: 'p_0', hs: 'h_s', ht: 'h_t', pa: 'p_a' },
    caption: 'The pressure is kept where the pipe of the make-up pump joins.',
  },
  'mechanical/N-7204': {
    figure: 'buffer-tank', title: 'Machine, buffer tank and load',
    labels: { Q: 'Q_min', Ql: 'Q_l', V: 'V_b', Vs: 'V_s', dt: 'Δ t_b', tau: 'τ' },
    caption: 'While the machine runs, the tank changes its temperature by the control band.',
  },
  'mechanical/N-3301': {
    figure: 'clean-room-particles', title: 'Counting particles in a clean room',
    labels: { N: 'N', D: 'D', Cn: 'C_n', Cm: 'C_m' },
    caption: 'All particles of this size and larger are counted.',
  },
  'mechanical/N-3304': {
    figure: 'room-pressure', title: 'Clean room under pressure',
    labels: { dp: 'Δ p', Q: 'Q', V: 'V', Li: 'L_i', qi: 'q_i', Ve: 'V_e', Vf: 'V_f' },
    caption: 'The air that keeps the pressure leaves through the gaps.',
  },
  'mechanical/N-8001': {
    figure: 'refrigeration-cycle', title: 'Single-stage cycle',
    labels: { Qe: 'Q_e', Qc: 'Q_c', W: 'W', he: 'h_e', h1: 'h_1', h2: 'h_2', h3: 'h_3', m: 'm_r', eta: 'η_s' },
    caption: 'The condenser gives off the heat of the evaporator and the work of the compressor.',
  },
  'mechanical/N-8002': {
    figure: 'heat-levels', title: 'Machine between two temperatures',
    labels: { tL: 't_L', tH: 't_H', dt: 'Δ t_L', COP: 'COP', eta: 'η_II', w: 'w_min', tL2: 't_L2', tH2: 't_H2', COP2: 'COP_2' },
    caption: 'The smaller the lift, the less power is needed.',
  },
  'mechanical/N-8006': {
    figure: 'refrigerant-piston', title: 'Cylinder and its pressure over the volume',
    labels: { eps: 'ε', D: 'D', L: 'L', pe: 'p_e', pc: 'p_c', n: 'n', N: 'N', Ve: 'V_e', ts: 't_sc' },
    caption: 'The gas left in the clearance expands before new gas can enter.',
  },
  'mechanical/N-8101': {
    figure: 'condenser-heat', title: 'Heat flows and temperatures of a condenser',
    labels: { Qe: 'Q_e', W: 'W_c', Qc: 'Q_c', m: 'm_c', t1: 't_1', t2: 't_2', tc: 't_c', UA: 'UA', HRR: 'HRR' },
    caption: 'The coolant takes up the refrigeration load and the power.',
  },
  'mechanical/N-8109': {
    figure: 'refrigerant-line', title: 'Refrigerant line with a rise',
    labels: { m: 'm_r', d: 'd', l: 'l', H: 'H', v: 'v', dp: 'Δ p', dt: 'Δ t_s', rho: 'ρ' },
    caption: 'The pressure loss lowers the saturation temperature at the end of the line.',
  },
  'mechanical/N-8204': {
    figure: 'air-source-heat-pump', title: 'Heat pumps for a building',
    labels: { q: 'q', Q: 'Q', n: 'n', P: 'P', Qh: 'Q_h', k1: 'k_1', k2: 'k_2' },
    caption: 'Cold air and frost on the coil lower the output.',
  },
  'mechanical/N-8205': {
    figure: 'balance-point', title: 'Load line and capacity line',
    labels: { Qd: 'Q_d', Qhp: 'Q_hp', Qx: 'Q_x', tbp: 't_bp', td: 't_d', t0: 't_0', Qbp: 'Q_bp' },
    caption: 'Left of the crossing an auxiliary heater must help.',
  },
  'mechanical/N-8208': {
    figure: 'source-water-pump', title: 'Heat pump with well water in winter',
    labels: { G: 'G', t1: 't_1', t2: 't_2', dt: 'Δ t', Qw: 'Q_w', P: 'P', Q: 'Q' },
    caption: 'In summer the heat flows the other way and the water gets warmer.',
  },
  'mechanical/N-8301': {
    figure: 'part-load-bars', title: 'Load points and their weights',
    labels: { A: 'COP_A', B: 'COP_B', C: 'COP_C', D: 'COP_D', I: 'IPLV' },
    caption: 'The points at 75 and 50 % load count most.',
  },
  'mechanical/N-8309': {
    figure: 'chiller-plant', title: 'What counts in SCOP',
    labels: { Qc: 'Q_c', Pi: 'P_i', Gp: 'G_p', Hp: 'H_p', Ep: 'E_p', Pt: 'P_t', SCOP: 'SCOP' },
    caption: 'Chilled water pumps do not count.',
  },
  'mechanical/N-8310': {
    figure: 'efficiency-scale', title: 'One efficiency on three scales',
    labels: { COP: 'COP_1', EER: 'EER_1', kt: 'e_t1' },
    caption: 'A high COP is a high EER and a low power per ton.',
  },
  'mechanical/N-8401': {
    figure: 'ice-storage-day', title: 'A day with ice storage',
    labels: { qc: 'q_c', qi: 'q_i', qp: 'q_p', Qs: 'Q_s', n1: 'n_1', n2: 'n_2' },
    caption: 'The chiller makes ice at night. By day the store takes what is above its capacity.',
  },
  'mechanical/N-8402': {
    figure: 'storage-tank-layers', title: 'Tank with layers of warm and cold water',
    labels: { L: 'L', Q: 'Q', dt: 'Δ t', H: 'H', D: 'D', G: 'G_1', K: 'K' },
    caption: 'The thinner the mixed layer, the better the tank.',
  },
  'mechanical/N-8501': {
    figure: 'cold-room-heat', title: 'Heat flows into a cold room',
    labels: { Q1: 'Q_1', Q2: 'Q_2', Q3: 'Q_3', Q4: 'Q_4', Q5: 'Q_5', QS: 'Q_S', Qj: 'Q_j' },
    caption: 'Old edition of the code: for reference only.',
  },
  'mechanical/N-8504': {
    figure: 'freezing-curve', title: 'Temperature of the goods over the heat taken out',
    labels: { t1: 't_1', tf: 't_f', t2: 't_2', q1: 'q_1', qf: 'q_f', q2: 'q_2', m: 'm', tau: 'τ' },
    caption: 'Most heat goes when the water freezes.',
  },
  'mechanical/N-8505': {
    figure: 'cold-room-door', title: 'Open door of a cold room',
    labels: { tr: 't_r', to: 't_o', H: 'H', W: 'W', Vd: 'V_d', Vr: 'V_r', na: 'n_a', E: 'E', Q: 'Q' },
    caption: 'Cold air runs out below and warm air comes in above.',
  },
  'mechanical/N-9104': {
    figure: 'open-cooling-system', title: 'Water balance of an open system',
    labels: { Qr: 'Q_r', dt: 'Δ t', Qe: 'Q_e', Qw: 'Q_w', Qb: 'Q_b', Qm: 'Q_m', ta: 't_a', N: 'N' },
    caption: 'Only pure water evaporates. The salts leave with blowdown and drift.',
  },
  'mechanical/N-5001': {
    figure: 'supply-line', title: 'From supply air to room air',
    labels: { ti: 't_i', ts: 't_s', tadp: 't_ADP', Wi: 'W_i', Ws: 'W_s', eps: 'ε_h', phi: 'φ_i' },
    caption: 'A room with much moisture has a steep line, which may miss the curve.',
  },
  'mechanical/N-5003': {
    figure: 'coil-bypass', title: 'Air through a cooling coil',
    labels: { t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', tD: 't_D', X: 'X', b: 'β_c', dh: 'Δ h' },
    caption: 'More rows and closer fins leave less air untouched.',
  },
  'mechanical/N-5004': {
    figure: 'air-handling-unit', title: 'Air handling unit in summer',
    labels: { to: 't_o', mo: 'm_o', xo: 'x_o', tm: 't_m', Qc: 'Q_c', tc: 't_cg', Qh: 'Q_h', ts: 't_s', ms: 'm_s', ti: 't_i' },
    caption: 'Reheat adds its heat to the coil load a second time.',
  },
  'mechanical/N-5007': {
    figure: 'air-handling-unit', title: 'Air handling unit in winter',
    labels: { to: 't_o', xo: 'x_o', tm: 't_m', Qh: 'Q_h', ts: 't_s', ms: 'm_s', ti: 't_i' },
    caption: 'The cooling coil rests; the heating coil and the humidifier work.',
  },
  'mechanical/N-5108': {
    figure: 'evaporative-stages', title: 'Indirect and direct stage',
    labels: { t1: 't_1', W1: 'W_1', tw2: 't_w2', ei: 'ε_i', t2: 't_2', ed: 'ε_d', t3: 't_3', W3: 'W_3', md: 'm_d' },
    caption: 'Water evaporates in the second air, on the other side of the wall.',
  },
  'mechanical/N-5110': {
    figure: 'filter-stages', title: 'Two filters in the duct',
    labels: { Co: 'C_o', Cc: 'C_c', P: 'P', Q: 'Q_d', D: 'D_1' },
    caption: 'Behind the last filter only the product of all penetrations is left.',
  },
  'mechanical/N-5117': {
    figure: 'condensate-trap', title: 'Trap on the suction side',
    labels: { p: 'p_g', Ha: 'H_a', Hb: 'H_b', hp: 'h_p' },
    caption: 'The sketch shows running operation: the water stands higher in the leg towards the unit.',
  },
  'mechanical/N-5201': {
    figure: 'heat-recovery-unit', title: 'Three measured states',
    labels: { t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', t3: 't_3', W3: 'W_3', mf: 'm_f', Q: 'Q_f' },
    caption: 'The efficiency compares the change of the fresh air with the largest possible one.',
  },
  'mechanical/N-5202': {
    figure: 'heat-recovery-unit', title: 'Fresh air and exhaust air',
    labels: { t1: 't_1', W1: 'W_1', t2: 't_2', W2: 'W_2', t3: 't_3', W3: 'W_3', t4: 't_4', W4: 'W_4', mf: 'm_f', me: 'm_e', Q: 'Q_f' },
    caption: 'In summer the heat flows the other way, from the fresh air to the exhaust air.',
  },
  'mechanical/N-5207': {
    figure: 'coil-bypass', title: 'Drying the fresh air',
    labels: { t1: 't_o', W1: 'φ_o', t2: 't_c', W2: 'W_s', tD: 't_dp', dh: 'm_k' },
    caption: 'The coil has to cool the air to the dew point that the room needs.',
  },
  'mechanical/N-7001': {
    figure: 'sectional-radiator', title: 'Radiator with sections',
    labels: { tp: 't_p', tn: 't_n', Q: 'Q', n: 'n', f1: 'f_1' },
    caption: 'The last section is left out when less than the allowed share is missing.',
  },
  'mechanical/N-7002': {
    figure: 'sectional-radiator', title: 'Radiator at other temperatures',
    labels: { tf: 't_f', tr: 't_r', tn: 't_n', Q: 'Q' },
    caption: 'Half the excess temperature gives only about 40 % of the heat.',
  },
  'mechanical/N-7003': {
    figure: 'sectional-radiator', title: 'Water through a radiator',
    labels: { tf: 't_f', tr: 't_r', tn: 't_n', Q: 'Q', G: 'G_w' },
    caption: 'Less water leaves colder, so the heat falls more slowly than the flow.',
  },
  'mechanical/N-7004': {
    figure: 'radiant-room', title: 'Radiation and convection',
    labels: { tpj: 't_pj', tn: 't_n', tfj: 't_fj', qr: 'q_f', qc: 'q_d' },
    caption: 'A warm floor stirs the air; a warm ceiling hardly does.',
  },
  'mechanical/N-7006': {
    figure: 'radiant-room', title: 'Heat from the floor',
    labels: { tpj: 't_pj', tn: 't_n', q: 'q_1', Fr: 'F_r' },
    caption: 'The same heat from a smaller area needs a warmer floor.',
  },
  'mechanical/N-7008': {
    figure: 'floor-loop', title: 'Loop in the floor',
    labels: { sp: 's_p', la: 'l_a', l1: 'l_1', Fr: 'F_r', G: 'G', dt: 'Δ t', n: 'n_l' },
    caption: 'Every loop starts and ends at the manifold.',
  },
  'mechanical/N-7011': {
    figure: 'radiant-room', title: 'Cold water in floor or ceiling',
    labels: { tpj: 't_s', tn: 't_i', tdp: 't_dp', tw: 't_wg', R: 'R_w' },
    caption: 'The surface must stay warmer than the dew point of the air.',
  },
  'mechanical/N-9001': {
    figure: 'cooling-tower', title: 'Water and air in the tower',
    labels: { Th: 'T_h', Tc: 'T_c', L: 'L', twb: 't_wb' },
    caption: 'The wet bulb temperature of the air is the limit for the cold water.',
  },
  'mechanical/N-9002': {
    figure: 'enthalpy-lines', title: 'Driving difference in the tower',
    labels: { Tc: 'T_c', Th: 'T_h', h1: 'h_1', h2: 'h_2', dh: 'Δ h_a', lam: 'λ' },
    caption: 'Where the gap is small, the water needs much more surface.',
  },
  'mechanical/N-9003': {
    figure: 'enthalpy-lines', title: 'Line of the least air flow',
    labels: { Tc: 'T_c', Th: 'T_h', h2: 'h_2', lam: 'λ', lm: 'λ_m' },
    caption: 'The dashed line touches the curve: there the tower would need endless height.',
  },
  'mechanical/N-9004': {
    figure: 'cooling-tower', title: 'Height of the fill',
    labels: { Th: 'T_h', Tc: 'T_c', L: 'L_a', G: 'G_a', t1: 't_1', Z: 'Z_f' },
    caption: 'Only the wetted fill is counted, not the spray above and the rain below.',
  },
  'mechanical/N-9005': {
    figure: 'cooling-tower', title: 'An existing tower on another day',
    labels: { Th: 'T_h', Tc: 'T_c', L: 'λ', twb: 't_wb', t2: 't_2' },
    caption: 'With the same heat load the range stays and both water temperatures move.',
  },
  'mechanical/N-9101': {
    figure: 'cooling-tower', title: 'Where the water goes',
    labels: { Th: 'T_h', Tc: 'T_c', L: 'V_w', t1: 't_1', t2: 't_2', E: 'E', twb: 't_wb' },
    caption: 'The leaving air is saturated and warmer, so it carries more water.',
  },
  'mechanical/N-9102': {
    figure: 'cooling-tower', title: 'Water balance of the tower',
    labels: { E: 'E', D: 'D', B: 'B', M: 'M_w' },
    caption: 'Blowdown carries the salts away that the vapour leaves behind.',
  },
  'mechanical/P-101': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't', d: 'd' },
    caption: 'Cross section of the pipe. The outside diameter is fixed by the nominal size; the schedule sets the wall thickness and with it the bore.',
  },
  'mechanical/P-102': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't', d: 'd' },
    caption: 'Cross section of the pipe. The outside diameter is fixed by the nominal size; the schedule sets the wall thickness and with it the bore.',
  },
  'mechanical/P-105': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't', d: 'd' },
    caption: 'Cross section of the pipe. Section properties refer to the metal ring; the flow area is the bore.',
  },
  'mechanical/P-106': {
    figure: 'pipe-section', title: 'Wall roughness and bore',
    labels: { eps: 'ε', d: 'd' },
    caption: 'Roughness is the height of the surface texture of the pipe wall. Friction depends on its ratio to the inside diameter.',
  },
  'mechanical/P-301': {
    figure: 'pipe-run', title: 'Flow in a pipe',
    labels: { d: 'd', v: 'v' },
    caption: 'The Reynolds number is formed with the mean velocity and the inside diameter.',
  },
  'mechanical/P-302': {
    figure: 'pipe-run', title: 'Flow in a pipe',
    labels: { d: 'd', Q: 'Q', v: 'v' },
    caption: 'The flow rate is the mean velocity times the bore area.',
  },
  'mechanical/P-304': {
    figure: 'pipe-run', title: 'Straight pipe run',
    labels: { d: 'd', L: 'L', Q: 'Q', dp: 'Δ p' },
    caption: 'A straight run of pipe. The pressure drop is taken between the two ends.',
  },
  'mechanical/P-305': {
    figure: 'pipe-run', title: 'Straight pipe run',
    labels: { d: 'd', L: 'L', Q: 'Q', dp: 'Δ p' },
    caption: 'A straight run of pipe. The pressure drop is taken between the two ends.',
  },
  'mechanical/P-306': {
    figure: 'pipe-run', title: 'Straight pipe run',
    labels: { d: 'd', L: 'L', Q: 'Q', dp: 'Δ p_allow' },
    caption: 'A straight run of pipe. The pressure drop is taken between the two ends.',
  },
  'mechanical/P-307': {
    figure: 'pipe-run', title: 'Straight pipe run',
    labels: { d: 'd', L: 'L', Q: 'Q', dp: 'Δ p' },
    caption: 'A straight run of pipe. The pressure drop is taken between the two ends.',
  },
  'mechanical/P-320': {
    figure: 'pipe-run', title: 'Line with fittings and a change in elevation',
    labels: { d: 'd', L: 'L', Q: 'Q', dp: 'Δ p', dz: 'Δ z', K: 'Σ K' },
    caption: 'The total pressure drop is the sum of friction along the pipe length, losses in fittings and valves, and the change in elevation between the ends.',
  },
  'mechanical/P-311': {
    figure: 'pipe-transition', title: 'Change of diameter',
    labels: { d1: 'd_1', d2: 'd_2', theta: 'θ' },
    caption: 'A resistance coefficient belongs to a velocity: K_1 goes with the velocity in the smaller pipe and K_2 with that in the larger pipe.',
  },
  'mechanical/W-30': {
    figure: 'weld-group', title: 'Weld group with an eccentric load',
    labels: { Fy: 'P' },
    caption: 'The load does not pass through the centroid of the weld group, so the group rotates about an instantaneous centre. Each weld element resists in the direction of its own movement, with a strength that depends on the angle between that direction and the weld axis.',
  },
  'mechanical/P-309': {
    figure: 'pipe-run', title: 'A fitting in a line',
    labels: { d: 'd', K: 'K' },
    caption: 'A fitting or valve, drawn here with the valve symbol, adds a loss expressed as a resistance coefficient or as the length of straight pipe that would lose the same pressure.',
  },
  'mechanical/P-310': {
    figure: 'pipe-run', title: 'A fitting in a line',
    labels: { d: 'd', K: 'K' },
    caption: 'A fitting or valve, drawn here with the valve symbol, adds a loss expressed as a resistance coefficient. The 2-K and 3-K methods let the coefficient vary with Reynolds number and fitting size.',
  },
  'mechanical/P-314': {
    figure: 'pipe-run', title: 'Flow through a valve',
    labels: { d: 'd', Q: 'Q', K: 'K', dp: 'Δ p' },
    caption: 'The pressure drop is the loss the valve causes. The flow coefficients and the resistance coefficient describe the same loss in different units.',
  },
  'mechanical/P-201': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'The pressure design thickness is found from the outside diameter; allowances and the mill tolerance are then added to reach the thickness to order.',
  },
  'mechanical/P-202': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'The allowable pressure is found from the outside diameter and the wall that remains after allowances and mill tolerance are taken off.',
  },
  'mechanical/P-208': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Internal pressure stretches the wall around the circumference. The Barlow formula takes that hoop stress as uniform through the wall and uses the outside diameter.',
  },
  'mechanical/P-209': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'In a thick wall the hoop stress is not uniform: it is highest at the bore and falls towards the outside surface.',
  },
  'mechanical/P-227': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'The test pressure is checked against yield using the outside diameter and the wall thickness.',
  },
  'mechanical/B-32': {
    figure: 'eccentric-joint', title: 'Bolt and load off the axis of symmetry',
    labels: { s_sym: 's_sym', a: 'a', u: 'u', v: 'v', c_T: 'c_T', F_A: 'F_A,max' },
    caption: 'All offsets are measured from the axis of symmetry of the clamped body. With the load off that axis the joint is bent as well as pulled, the bolt takes a larger share of the load, and the interface opens first at the edge on the side of the load.',
  },
  'mechanical/B-33': {
    figure: 'gasket-flange', title: 'Flange pair with a ring gasket',
    labels: { Go: 'G_o', Gi: 'G_i', P: 'P', W: 'W' },
    caption: 'The bolts have to do two things: seat the gasket before there is any pressure, and in operation carry the pressure force on the area inside the gasket while keeping enough stress on the gasket to seal.',
  },
  'mechanical/P-211': {
    figure: 'pipe-bend', title: 'Pipe bend',
    labels: { R: 'R_1', D: 'D' },
    caption: 'Under internal pressure the hoop stress is higher at the intrados than in straight pipe and lower at the extrados, so the required thickness differs around the bend. The tighter the bend radius, the larger the difference.',
  },
  'mechanical/P-217': {
    figure: 'pipe-blank', title: 'Blank between two flanges',
    labels: { d_g: 'd_g', t: 't_m', P: 'P' },
    caption: 'The blank is a flat plate loaded by pressure over the circle inside the gasket. Its thickness grows in proportion to that diameter.',
  },
  'mechanical/P-303': {
    figure: 'moody-chart', title: 'Friction factor chart (Moody)',
    labels: { Re: 'Re', f: 'f', rr: 'ε/d' },
    caption: 'Drawn from the Colebrook equation, one curve for each relative roughness. In laminar flow roughness does not matter. At high Reynolds number each curve levels off and the friction factor depends on roughness alone. The marked point is an example.',
  },
  'mechanical/W-37': {
    figure: 'interaction', title: 'Normal and shear stress range interaction',
    labels: { x: 'Δ τ', y: 'Δ σ' },
    caption: 'Each axis is a stress range divided by the fatigue resistance for that component at the given number of cycles. The detail is adequate when the point lies inside the limit curve of the chosen criterion; its shape and size depend on the criterion and on whether the two stresses vary in phase.',
  },
  'mechanical/B-58': {
    figure: 'bolted-joint', title: 'Where a bolted joint embeds',
    labels: {},
    caption: 'Embedding is the flattening of surface roughness after tightening. It happens at every loaded contact: under the head, under the nut, in the thread and at each interface between the clamped parts. The guide value adds these up.',
  },
  'mechanical/P-203': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D_o', t: 't_m', d: 'd' },
    caption: 'The formula can be written with the outside or the inside diameter. The minimum thickness includes the additional thickness for corrosion, threads and mechanical strength.',
  },
  'mechanical/P-204': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't_n' },
    caption: 'Hoop stress from internal pressure, taken with the outside diameter and the nominal wall thickness, is limited to a fraction of the specified minimum yield strength.',
  },
  'mechanical/P-205': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Hoop stress from internal pressure, taken with the outside diameter and the nominal wall thickness, is limited to a fraction of the specified minimum yield strength that depends on the location class.',
  },
  'mechanical/P-405': {
    figure: 'pipe-run', title: 'Gas flowing in a straight pipe',
    labels: { d: 'd', L: 'L', dp: 'Δ p' },
    caption: 'As the pressure falls along the pipe the gas expands and speeds up, so the pressure drop is not proportional to length as it is for a liquid.',
  },
  'mechanical/P-430': {
    figure: 'pipe-run', title: 'Flow in a pipe',
    labels: { d: 'd', v: 'v' },
    caption: 'The mean velocity in the pipe is compared with the erosional velocity for the density of the flowing mixture.',
  },
  'mechanical/P-501': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { d: 'd', t: 'e' },
    caption: 'The pressure wave travels more slowly in a pipe than in open liquid because the wall stretches under the pressure. A thin wall or a soft pipe material lowers the wave speed.',
  },
  'mechanical/P-502': {
    figure: 'surge-line', title: 'Valve closure and the pressure wave',
    labels: { L: 'L', a: 'a', dv: 'Δ v', dp: 'Δ p' },
    caption: 'When the flow is stopped, the pressure rise travels up the pipe at the wave speed and returns after one pipe period. A valve that closes faster than that produces the full surge pressure.',
  },
  'mechanical/P-601': {
    figure: 'pipe-anchors', title: 'Free expansion of a pipe run',
    labels: { L: 'L', dL: 'Δ L' },
    caption: 'A run that is free at one end grows in proportion to its length and to the temperature rise.',
  },
  'mechanical/P-602': {
    figure: 'pipe-anchors', title: 'Pipe held between two anchors',
    labels: { F: 'F' },
    caption: 'A pipe that cannot grow is compressed instead. The stress does not depend on the length; the force on the anchors is the stress times the metal area.',
  },
  'mechanical/P-603': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Pressure stretches the wall around the circumference (hoop stress) and, where the end is closed, along the pipe (longitudinal stress). The end thrust is the pressure times the bore area.',
  },
  'mechanical/P-605': {
    figure: 'pipe-bend', title: 'Moments at a bend',
    labels: { D: 'D', Mi: 'M_i', Mo: 'M_o', Mt: 'M_t' },
    caption: 'The in-plane moment opens or closes the bend, the out-of-plane moment bends it out of its plane, and the torsional moment twists the pipe about its axis. Each is multiplied by its own stress intensification factor.',
  },
  'mechanical/P-606': {
    figure: 'pipe-bend', title: 'Moments at a bend',
    labels: { D: 'D', Mi: 'M_i', Mo: 'M_o', Mt: 'M_t' },
    caption: 'Moments from weight and other sustained loads are combined with the longitudinal pressure stress. The in-plane moment opens or closes the bend; the out-of-plane moment bends it out of its plane.',
  },
  'mechanical/P-607': {
    figure: 'pipe-bend', title: 'Pipe bend',
    labels: { R: 'R_1', D: 'D' },
    caption: 'A bend ovalizes when it is bent, which makes it more flexible than straight pipe and raises its stress. Both effects grow as the wall gets thinner and the bend radius tighter. Other components in the table have their own geometry.',
  },
  'mechanical/P-612': {
    figure: 'flex-layout', title: 'Two-anchor layout',
    labels: { U: 'U', L: 'L', y: 'y' },
    caption: 'The more pipe there is between the anchors compared with their straight distance, the more easily the layout absorbs the displacement.',
  },
  'mechanical/P-613': {
    figure: 'guided-cantilever', title: 'Guided cantilever',
    labels: { L: 'L', delta: 'δ', F: 'F', M: 'M' },
    caption: 'The leg absorbs the growth of the connected run by bending. Its ends stay parallel, so the largest moment occurs at both ends. A longer leg lowers the stress with the square of its length.',
  },
  'mechanical/P-614': {
    figure: 'expansion-loop', title: 'U-loop between two anchors',
    labels: { H: 'H', W: 'W', delta: 'Δ' },
    caption: 'The U-loop is shown. An L-bend and a Z-bend absorb the growth in the same way, by bending legs that run across the direction of movement.',
  },
  'mechanical/P-701': {
    figure: 'pipe-span', title: 'Pipe between two supports',
    labels: { L: 'L', w: 'w', delta: 'δ', R: 'R' },
    caption: 'The span is limited by the bending stress from the weight of the pipe and its contents, and by how much sag is acceptable. The smaller of the two spans governs.',
  },
  'mechanical/P-801': {
    figure: 'insulated-pipe', title: 'Heat loss from a bare pipe',
    labels: { D: 'D', Ts: 'T_s', Ta: 'T_a', q: 'q_l' },
    caption: 'The hot surface loses heat by convection to the air and by radiation to the surroundings. Wind raises the convection part.',
  },
  'mechanical/P-802': {
    figure: 'insulated-pipe', title: 'Insulated pipe',
    labels: { D: 'D', s: 's', Do: 'D_o', Tp: 'T_p', Ts: 'T_s', Ta: 'T_a', q: 'q_l' },
    caption: 'Heat is conducted through the insulation and leaves its surface by convection and radiation. The surface temperature settles where the two heat flows are equal.',
  },
  'mechanical/P-803': {
    figure: 'insulated-pipe', title: 'Insulated pipe',
    labels: { D: 'D', s: 's', Do: 'D_o', Tp: 'T_p', Ts: 'T_s', Ta: 'T_a' },
    caption: 'The insulation is made thick enough that its outside surface stays at or below the temperature that is safe to touch.',
  },
  'mechanical/P-337': {
    figure: 'pump-suction', title: 'Suction side of a pump',
    labels: { zs: 'z_s', ps: 'p_s', dp: 'Δ p_f' },
    caption: 'The pressure at the pump inlet is the pressure on the liquid surface plus the static height, less the friction loss in the suction line. What remains above the vapour pressure is the available NPSH. A liquid level below the pump makes the static height negative.',
  },
  'mechanical/P-408': {
    figure: 'nozzle', title: 'Nozzle or orifice',
    labels: { dt: 'd_t', p1: 'p_1', p2: 'p_2' },
    caption: 'The flow grows as the downstream pressure is lowered, until the gas reaches the speed of sound in the throat. Below that critical pressure ratio the flow is choked and no longer depends on the downstream pressure.',
  },
  'mechanical/P-901': {
    figure: 'relief-valve', title: 'Relief valve on a vessel',
    labels: { P1: 'P_1', P2: 'P_2', W: 'W', A: 'A' },
    caption: 'The required orifice area follows from the relieving flow and the relieving pressure at the inlet. Back pressure at the outlet matters only when the flow is not critical or the valve type is sensitive to it.',
  },
  'mechanical/P-902': {
    figure: 'relief-valve', title: 'Relief valve on a vessel',
    labels: { P1: 'P_1', W: 'W', A: 'A' },
    caption: 'The required orifice area follows from the steam flow to be relieved and the relieving pressure at the inlet.',
  },
  'mechanical/P-903': {
    figure: 'relief-valve', title: 'Relief valve on a vessel',
    labels: { P1: 'P_1', P2: 'P_2', A: 'A' },
    caption: 'For a liquid the flow depends on the difference between the relieving pressure at the inlet and the back pressure at the outlet.',
  },
  'mechanical/P-103': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 'T' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-206': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 'e' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-207': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-220': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D_o', t: 't' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-229': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-231': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-236': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-325': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L', Q: 'Q' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-326': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L', Q: 'Q' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-406': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L', dp: 'Δ p' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-409': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L', dp: 'Δ p' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-423': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L', dp: 'Δ p' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-505': {
    figure: 'pipe-run', title: 'Pipe run',
    labels: { d: 'd', L: 'L' },
    caption: 'A straight run of pipe, seen from the side, with the symbols the calculation uses for its size and for the flow through it.',
  },
  'mechanical/P-609': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 'T' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-610': {
    figure: 'pipe-section', title: 'Pipe cross section',
    labels: { D: 'D', t: 't' },
    caption: 'Cross section of the pipe with the diameter and wall thickness the calculation uses.',
  },
  'mechanical/P-628': {
    figure: 'pipe-span', title: 'Pipe between two supports',
    labels: { L: 'L', w: 'w' },
    caption: 'The pipe spans between supports and carries its own weight, its contents and any insulation as a load spread along its length.',
  },
  'mechanical/P-702': {
    figure: 'pipe-span', title: 'Pipe between two supports',
    labels: { L: 'L' },
    caption: 'The pipe spans between supports and carries its own weight, its contents and any insulation as a load spread along its length.',
  },
  'mechanical/P-703': {
    figure: 'pipe-span', title: 'Pipe between two supports',
    labels: { L: 'L', w: 'w', delta: 'δ', R: 'R' },
    caption: 'The pipe spans between supports and carries its own weight, its contents and any insulation as a load spread along its length.',
  },
  'mechanical/P-804': {
    figure: 'insulated-pipe', title: 'Insulated pipe',
    labels: { D: 'D', s: 's', Do: 'D_o', Tp: 'T_p', Ts: 'T_s', Ta: 'T_a', q: 'q_l' },
    caption: 'Cross section of the pipe and its insulation. Heat flows between the pipe and the surrounding air through the insulation and across its outside surface.',
  },
  'mechanical/P-805': {
    figure: 'insulated-pipe', title: 'Insulated pipe',
    labels: { D: 'D', s: 's', Do: 'D_o', Tp: 'T_p', Ts: 'T_s', Ta: 'T_a', q: 'q_l' },
    caption: 'Cross section of the pipe and its insulation. Heat flows between the pipe and the surrounding air through the insulation and across its outside surface.',
  },
  'mechanical/P-808': {
    figure: 'insulated-pipe', title: 'Insulated pipe',
    labels: { D: 'D', s: 's', Ta: 'T_a' },
    caption: 'Cross section of the pipe and its insulation. Heat flows between the pipe and the surrounding air through the insulation and across its outside surface.',
  },
  'mechanical/P-810': {
    figure: 'insulated-pipe', title: 'Insulated pipe',
    labels: { D: 'D', s: 's', Ta: 'T_a', q: 'q_l' },
    caption: 'Cross section of the pipe and its insulation. Heat flows between the pipe and the surrounding air through the insulation and across its outside surface.',
  },
  'mechanical/P-906': {
    figure: 'relief-valve', title: 'Relief valve on a vessel',
    labels: { P1: 'P_1', P2: 'p_b', W: 'W', A: 'A' },
    caption: 'The required flow area follows from the flow to be relieved and the relieving pressure at the valve inlet.',
  },
  'mechanical/P-907': {
    figure: 'relief-valve', title: 'Relief valve on a vessel',
    labels: { P1: 'P_1', W: 'W', A: 'A' },
    caption: 'The required flow area follows from the flow to be relieved and the relieving pressure at the valve inlet.',
  },
  'mechanical/C-1001': {
    figure: 'building-on-layers', title: 'Building on the main bearing layer',
    labels: { n: 'n_s', f: 'f_ak', i: 'i_s' },
    caption: 'The storeys, the capacity f_ak of the bearing layer and the slope i_s of the layers decide.',
  },
  'mechanical/C-1002': {
    figure: 'footing-actions', title: 'Loads that reach a footing',
    labels: { Ng: 'N_G', Ni: 'N_i', Mi: 'M_i', N2: 'N_k2', e: 'e_k' },
    caption: 'Left: the permanent load and the variable actions. Right: load and moment together act like one load off the centre.',
  },
  'mechanical/C-1003': {
    figure: 'footing-actions', title: 'Loads that reach a footing',
    labels: { Ng: 'N_D', Ni: 'N_L', Mi: 'M_W', N2: 'N_s2', e: 'e_s' },
    caption: 'Left: dead load, live load and the moment from wind. Right: load and moment together act like one load off the centre.',
  },
  'mechanical/C-1005': {
    figure: 'footing-weight', title: 'Footing, soil and water',
    labels: { d: 'd', hw: 'h_w', A: 'A', G: 'G_k', U: 'U' },
    caption: 'The soil straight above the base counts as weight. The water pushes from below as far as the base lies under the water table.',
  },
  'mechanical/C-1006': {
    figure: 'column-loads', title: 'Loads moved to the middle of the base',
    labels: { F: 'F', H: 'H_x', M: 'M_x', h: 'h', a: 'a_x', e: 'e_x', N: 'N', G: 'G' },
    caption: 'All loads together act like one force N at the distance e from the middle of the base.',
  },
  'mechanical/C-1007': {
    figure: 'base-depth', title: 'Tall building beside an old footing',
    labels: { H: 'H_g', d: 'd', dn: 'd_n', df: 'd_f' },
    caption: 'A tall building goes deep into the ground so that it cannot tip or slide. The old footing beside it lies higher.',
  },
  'mechanical/C-1008': {
    figure: 'frost-depth', title: 'Footing in ground that freezes',
    labels: { zd: 'z_d', dm: 'd_min', hm: 'h_max' },
    caption: 'The soil freezes from the top. Frozen soil below the base can lift the footing.',
  },
  'mechanical/C-1009': {
    figure: 'capacity-design', title: 'Column that yields above a strong footing',
    labels: { N: 'N_max', M: 'M_Fd', V: 'V_Fd', R: 'R_d' },
    caption: 'The red zone yields and takes up energy. The footing must stay stronger than this zone.',
  },
  'mechanical/C-1101': {
    figure: 'phase-block', title: 'Grains, water and air in a soil',
    labels: { g: 'γ', w: 'w', e: 'e', n: 'n' },
    caption: 'The grains fill only a part of the volume. Water and air share the voids between them.',
  },
  'mechanical/C-1102': {
    figure: 'plasticity-scale', title: 'States of a clay by its water content',
    labels: { w: 'w', wp: 'w_P', wl: 'w_L', ip: 'I_P' },
    caption: 'With more water a clay goes from hard to fluid. The two limits mark the plastic range.',
  },
  'mechanical/C-1103': {
    figure: 'blow-count', title: 'Penetration test in a borehole',
    labels: { N: 'N' },
    caption: 'A hammer falls on the rods and drives the sampler into the soil. The blows for the last 300 mm count.',
  },
  'mechanical/C-1104': {
    figure: 'rock-waves', title: 'Waves through cracked and whole rock',
    labels: { vm: 'v_pm', vr: 'v_pr', f: 'f_rk' },
    caption: 'Cracks slow the wave down. The core in the press shows how hard the rock itself is.',
  },
  'mechanical/C-1105': {
    figure: 'plasticity-chart', title: 'Plasticity chart',
    labels: { wl: 'w_L', ip: 'I_p', ia: 'I_A' },
    caption: 'Clay lies above the red line and silt below it. To the right of 50 % the soil takes up much water.',
  },
  'mechanical/C-1106': {
    figure: 'oedometer-curve', title: 'Curve of an oedometer test',
    labels: { e1: 'e_1', e2: 'e_2', p1: 'p_1', p2: 'p_2', a: 'a' },
    caption: 'The steeper the curve between the two pressures, the more the soil is compressed.',
  },
  'mechanical/C-1107': {
    figure: 'energy-curve', title: 'Energy of the test and its two lines',
    labels: { sp: 'σ_p', s0: 'σ_v0', W: 'W', p: 'p' },
    caption: 'The two dashed lines meet at the old pressure of the clay. From there on it gives way much more.',
  },
  'mechanical/C-1108': {
    figure: 'soil-modulus', title: 'Soil with and without support at the sides',
    labels: { E: 'E', Es: 'E_s', K0: 'K_0' },
    caption: 'Left: free sides, elastic modulus. Right: in a stiff ring, compression modulus. The ring presses back.',
  },
  'mechanical/C-1201': {
    figure: 'test-scatter', title: 'Tests, mean and characteristic line',
    labels: { cm: 'c_m', ck: 'c_k', pm: 'φ_m', pk: 'φ_k' },
    caption: 'Grey lines are the tests and blue is their mean. The red line for the design lies lower.',
  },
  'mechanical/C-1202': {
    figure: 'blow-count', title: 'Test with its corrections',
    labels: { N: 'N', ER: 'E_R', Lr: 'L_r', sv: "σ'_v" },
    caption: 'Hammer, rods, borehole and the weight of the soil above all change the number of blows.',
  },
  'mechanical/C-1203': {
    figure: 'blow-count', title: 'Blow count at a depth',
    labels: { N: 'N_60', sv: "σ'_v" },
    caption: 'Dense sand has a high friction angle and needs many blows. So does sand deep in the ground.',
  },
  'mechanical/C-1204': {
    figure: 'cone-test', title: 'Cone in the ground',
    labels: { qc: 'q_c', fs: 'f_s', u2: 'u_2', sv: 'σ_v0' },
    caption: 'The cone feels the resistance at its tip, the friction on its sleeve and the water pressure behind the tip.',
  },
  'mechanical/C-1205': {
    figure: 'vane-test', title: 'Vane in soft clay',
    labels: { T: 'T_max', D: 'D', H: 'H', su: 's_u' },
    caption: 'The blades cut out the dashed cylinder. The clay holds on to its side, top and bottom.',
  },
  'mechanical/C-1206': {
    figure: 'plasticity-chart', title: 'Index tests of a clay',
    labels: { wl: 'w_L', ip: 'I_p' },
    caption: 'The two water limits place a clay in this chart. The formulas start from the same numbers.',
  },
  'mechanical/C-1207': {
    figure: 'shear-wave-test', title: 'Wave test and loss of stiffness',
    labels: { vs: 'v_s', sv: 'σ_v', g: 'γ', G0: 'G_0', G: 'G' },
    caption: 'The wave hardly strains the soil, so it shows the highest stiffness. Under real loads the soil is softer.',
  },
  'mechanical/C-1208': {
    figure: 'plate-load-test', title: 'Plate test and its curve',
    labels: { bp: 'b_p', pt: 'f_t', st: 's_t', pu: 'p_u' },
    caption: 'The black dot marks the pressure that counts as safe. At the end the plate sinks quickly.',
  },
  'mechanical/C-1210': {
    figure: 'rock-envelope', title: 'Strength line of broken rock',
    labels: { sn: "σ '", tau: 'τ', ci: 'c_i', phi: 'φ_i' },
    caption: 'The curve is the strength. The dashed line touches it at your stress and gives the friction angle and the cohesion.',
  },
  'mechanical/C-1301': {
    figure: 'soil-column', title: 'Stress that grows with the depth',
    labels: { q: 'q', z: 'z', zw: 'z_w', sv: "σ'_z", u: 'u' },
    caption: 'Red: stress between the grains. Blue: water pressure. Below the water table the stress between the grains grows more slowly.',
  },
  'mechanical/C-1302': {
    figure: 'point-load', title: 'Load on the ground and a point below',
    labels: { P: 'P', z: 'z', r: 'r', psi: 'ψ', s: 'σ_z' },
    caption: 'A line load looks the same in this section. It goes on at right angles to the picture.',
  },
  'mechanical/C-1303': {
    figure: 'stress-below', title: 'Stress below the centre',
    labels: { p: 'p_0', b: 'b', z: 'z', s: 'σ_c' },
    caption: 'The width of the coloured area shows the stress. It starts with the full pressure and fades with the depth.',
  },
  'mechanical/C-1304': {
    figure: 'stress-below', title: 'Pressure that grows along the width',
    labels: { p2: 'p_2', p1: 'p_1', b: 'b', z: 'z', s1: 'σ_1', s2: 'σ_2' },
    caption: 'The two dots lie below the corners of the loaded area, on the lighter and on the heavier side.',
  },
  'mechanical/C-1305': {
    figure: 'circle-load', title: 'Round base with uneven pressure',
    labels: { p1: 'p_1', p2: 'p_2', d: 'd', x: 'x', z: 'z', s: 'σ_z' },
    caption: 'The point lies x beside the middle and z below the base. Drawn without a hole.',
  },
  'mechanical/C-1306': {
    figure: 'strip-embankment', title: 'Embankment and a point below',
    labels: { q: 'q', b: 'b', a: 'a', z: 'z', x: 'x', sz: 'σ_z' },
    caption: 'The load is full below the crest and falls to zero along the slopes.',
  },
  'mechanical/C-1307': {
    figure: 'stress-below', title: 'Mean of the stress over the depth',
    labels: { am: 'α_m', b: 'b', z: 'z' },
    caption: 'The dashed blue rectangle has the same area as the red curve. Its width is the mean factor.',
  },
  'mechanical/C-1308': {
    figure: 'load-spread', title: 'Simple spread and elastic stress',
    labels: { p: 'p_0', b: 'b', z: 'z', th: 'θ', s: 'σ_θ', sc: 'σ_c' },
    caption: 'The simple rule puts an even stress between the dashed lines. The blue curve shows the elastic stress, drawn downwards.',
  },
  'mechanical/C-1309': {
    figure: 'layered-soil-stress', title: 'Load on ground with thin stiff layers',
    labels: { q: 'q', z: 'z', s: 'σ_z', x: 'x' },
    caption: 'The red shape is the stress in the depth z. It is largest below the middle of the load.',
  },
  'mechanical/C-1310': {
    figure: 'pile-stress', title: 'Pile that loads the soil below',
    labels: { Q: 'Q', l: 'l', d: 'd', z: 'z', r: 'r', s: 'σ_z', a: 'α', b: 'β' },
    caption: 'The arrows on the shaft and at the tip show where the load enters the soil.',
  },
  'mechanical/C-1401': {
    figure: 'rebar-section', title: 'Where the strengths act in a section',
    labels: { fc: 'f_c', fy: 'f_y' },
    caption: 'Concrete carries the pressure at the top, and the bars carry the pull at the bottom.',
  },
  'mechanical/C-1402': {
    figure: 'rebar-section', title: 'Where the strengths act in a section',
    labels: { fc: 'f_c', fy: 'f_yd' },
    caption: 'Concrete carries the pressure at the top, and the bars carry the pull at the bottom.',
  },
  'mechanical/C-1403': {
    figure: 'rebar-section', title: 'Rectangular section in bending',
    labels: { M: 'M', b: 'b', h: 'h', h0: 'h_0', x: 'x', a: 'a_s', As: 'A_s', At: "A'_s" },
    caption: 'The concrete presses over the depth x at the top. The steel near the bottom edge pulls.',
  },
  'mechanical/C-1404': {
    figure: 'rebar-section', title: 'Rectangular section in bending',
    labels: { M: 'M_u', b: 'b', h: 'h', h0: 'd', x: 'a', a: 'a_s', As: 'A_s', At: "A'_s" },
    caption: 'The concrete presses over the depth a at the top. The steel near the bottom edge pulls.',
  },
  'mechanical/C-1405': {
    figure: 'rebar-section', title: 'Rectangular section in bending',
    labels: { M: 'M', b: 'b', h: 'h', h0: 'd', a: 'a_s', As: 'A_s', At: "A'_s" },
    caption: 'The concrete presses at the top. The steel near the bottom edge pulls.',
  },
  'mechanical/C-1406': {
    figure: 'slab-shear', title: 'Shear crack in a slab',
    labels: { V: 'V', h0: 'h_0' },
    caption: 'Without stirrups the slab breaks along a sloping crack beside the support.',
  },
  'mechanical/C-1407': {
    figure: 'slab-shear', title: 'Shear crack in a slab',
    labels: { V: 'V', h0: 'd' },
    caption: 'Without stirrups the slab breaks along a sloping crack beside the support.',
  },
  'mechanical/C-1408': {
    figure: 'local-pressure', title: 'Load on a small area',
    labels: { F: 'F_l', a: 'a', b: 'b', ca: 'c_a', cb: 'c_b', Ab: 'A_b' },
    caption: 'The load spreads into the concrete around it, but only as far as the nearest edge allows.',
  },
  'mechanical/C-1409': {
    figure: 'local-pressure', title: 'Load on a small area',
    labels: { F: 'F', a: 'a', b: 'b', ca: 'c_a', cb: 'c_b', Ab: 'A_2' },
    caption: 'The load spreads into the concrete around it, but only as far as the nearest edge allows.',
  },
  'mechanical/C-1410': {
    figure: 'plain-section', title: 'Plain concrete with a force beside the middle',
    labels: { N: 'N', M: 'M', V: 'V', e: 'e_0', h: 'h' },
    caption: 'Only the red part of the section carries the force. The rest counts for nothing.',
  },
  'mechanical/C-1411': {
    figure: 'rebar-anchorage', title: 'Straight bar, hook and lap',
    labels: { la: 'l_a', lh: 'l_h', ll: 'l_l', d: 'd' },
    caption: 'Top: straight bar. Middle: a hook makes the length shorter. Bottom: two bars that overlap.',
  },
  'mechanical/C-1412': {
    figure: 'rebar-anchorage', title: 'Straight bar, bend and lap',
    labels: { la: 'l_b', lh: 'l_h', ll: 'l_0', d: 'φ' },
    caption: 'Top: straight bar. Middle: a bend makes the length shorter. Bottom: two bars that overlap.',
  },
  'mechanical/C-1413': {
    figure: 'slab-bars', title: 'Bars at the bottom of a footing',
    labels: { h: 'h', d: 'd', s: 's_max', db: 'φ', A: 'A_min' },
    caption: 'The bars, drawn as red dots, need the steel A_min on each metre and lie no further apart than s_max.',
  },
  'mechanical/C-1414': {
    figure: 'cracked-slab', title: 'Cracks on the side in tension',
    labels: { M: 'M_q', w: 'w_max', c: 'c_s', h: 'h', h0: 'h_0', d: 'd' },
    caption: 'The steel crosses the cracks and keeps them narrow. The width counts at the surface.',
  },
  'mechanical/C-1415': {
    figure: 'cracked-slab', title: 'Cracks of a slab in bending',
    labels: { M: 'M', w: 'w_k', c: 'c', h: 'h', h0: 'd', d: 'φ', sr: 's_r', x: 'x' },
    caption: 'Many narrow cracks are better than a few wide ones. The dashed line parts pressure from tension.',
  },
  'mechanical/C-1416': {
    figure: 'cover-detail', title: 'Cover of the bars in a footing',
    labels: { c: 'c', cs: 'c', f: 'φ' },
    caption: 'The cover c runs from the surface of the concrete to the outermost bar. It does not include the blinding layer.',
  },
  'mechanical/C-1417': {
    figure: 'chemical-attack', title: 'Footing in salty ground water',
    labels: { s: 'c_S', cl: 'c_Cl', ph: 'pH' },
    caption: 'Sulfate and acid eat the concrete. Chloride goes through the cover and makes the steel rust.',
  },
  'mechanical/C-1418': {
    figure: 'fatigue-cycles', title: 'Changing moment and the cracked section',
    labels: { Mx: 'M_max', Mn: 'M_min', b: 'b', h0: 'h_0', x: 'x_0', As: 'A_s' },
    caption: 'The concrete in the red zone presses. The bars at the bottom pull, and their stress goes up and down.',
  },
  'mechanical/C-2001': {
    figure: 'footing-pressure', title: 'Soil pressure below an eccentric load',
    labels: { N: 'N_k', M: 'M_k', e: 'e', b: 'b', pmin: 'p_kmin', pmax: 'p_kmax' },
    caption: 'The resultant lies at the distance e from the middle. Within the middle third the whole base stays in contact with the soil.',
  },
  'mechanical/C-2003': {
    figure: 'round-base', title: 'Round base with one side lifted off',
    labels: { d: 'd', e: 'e', ac: 'a_c', pmax: 'p_kmax' },
    caption: 'Top: the coloured part presses on the soil. Below: the pressure grows from the contact edge to the far side.',
  },
  'mechanical/C-2004': {
    figure: 'ring-base', title: 'Ring with one side lifted off',
    labels: { d: 'd_1', d2: 'd_2', e: 'e', ac: 'a_c', pmax: 'p_kmax' },
    caption: 'Top: the coloured part presses on the soil. Below: the pressure grows from the contact edge to the far side.',
  },
  'mechanical/C-2005': {
    figure: 'octagon-base', title: 'Eight-sided base with one side lifted off',
    labels: { d: 'b', e: 'e', ac: 'a_c', pmax: 'p_kmax' },
    caption: 'Drawn for a moment towards a flat side. Towards a corner the pressed edge lies a little farther out.',
  },
  'mechanical/C-2007': {
    figure: 'effective-area', title: 'Reduced area around the load',
    labels: { B: 'B_f', L: 'L_f', B1: "B'", L1: "L'", eB: 'e_B', eL: 'e_L' },
    caption: 'The dot is the load. The coloured area has the load in its middle and carries an even pressure.',
  },
  'mechanical/C-2008': {
    figure: 'footing-pressure', title: 'Strip footing with a load off the middle',
    labels: { N: 'F_k', M: 'M_0', e: 'e_w', b: 'b', pmin: 'p_kmin', pmax: 'p_kmax' },
    caption: 'Everything counts for one metre of the wall. A wall off the middle acts like a moment.',
  },
  'mechanical/C-2009': {
    figure: 'lift-off', title: 'Lifted and pressed part of a base',
    labels: { lift: 'κ_0', contact: 'κ' },
    caption: 'The hatched part has no contact with the soil. The codes limit its share.',
  },
  'mechanical/C-2101': {
    figure: 'footing-depth', title: 'Footing below ground level',
    labels: { b: 'b', d: 'd', gm: 'γ_m', g: 'γ', fa: 'f_a' },
    caption: 'The soil beside the footing holds down the soil below it, so a deeper base carries more.',
  },
  'mechanical/C-2102': {
    figure: 'footing-depth', title: 'Footing and the soil below it',
    labels: { b: 'b', d: 'd', gm: 'γ_m', g: 'γ', phi: 'φ_k', c: 'c_k', fa: 'f_a' },
    caption: 'Friction angle and cohesion belong to the soil within one width below the base.',
  },
  'mechanical/C-2103': {
    figure: 'rock-footing', title: 'Footing on jointed rock',
    labels: { fa: 'f_a', frk: 'f_rk', psi: 'ψ_r' },
    caption: 'The sample has no joints. The factor takes the joints of the rock mass into account.',
  },
  'mechanical/C-2104': {
    figure: 'footing-pressure', title: 'Mean and edge pressure',
    labels: { p: 'p_k', pmax: 'p_kmax' },
    caption: 'The mean pressure may reach the bearing capacity, the pressure at the edge 1.2 times as much.',
  },
  'mechanical/C-2105': {
    figure: 'weak-layer', title: 'Pressure that spreads down to a weak layer',
    labels: { b: 'b', z: 'z', d: 'd', th: 'θ', pk: 'p_k', pz: 'p_z', pcz: 'p_cz' },
    caption: 'The weak layer gets the spread pressure of the footing and the weight of the soil above it.',
  },
  'mechanical/C-2108': {
    figure: 'footing-depth', title: 'Foundation and the soil around it',
    labels: { b: 'b', d: 'd', gm: 'γ_0', g: 'γ', phi: 'φ_k', c: 'c_k', fa: 'f_ak' },
    caption: 'The soil above the base holds the soil below in place. Both weights count.',
  },
  'mechanical/C-2201': {
    figure: 'bearing-failure', title: 'Footing that breaks into the ground',
    labels: { q: 'q_ult', b: 'B_f', d: 'D_f', dw: 'D_W', c: 'c', phi: 'φ', ga: 'γ_a', gb: 'γ' },
    caption: 'The wedge below the footing goes down and pushes the soil out to both sides. The soil above the base holds against it.',
  },
  'mechanical/C-2202': {
    figure: 'bearing-failure', title: 'Footing that breaks into the ground',
    labels: { q: 'q_ult', b: 'B', d: 'D_f', dw: 'D_w', c: 'c', phi: 'φ', gb: 'γ' },
    caption: 'The wedge below the footing goes down and pushes the soil out to both sides. The soil above the base holds against it.',
  },
  'mechanical/C-2203': {
    figure: 'inclined-footing', title: 'Force, base and ground that lean',
    labels: { V: 'V', H: 'H', b: 'B', d: 'D_f', eta: 'η', be: 'β', g: 'γ' },
    caption: 'A horizontal force, a tilted base and falling ground all make it easier for the soil to slip away to one side.',
  },
  'mechanical/C-2205': {
    figure: 'two-layers', title: 'Footing on two layers of soil',
    labels: { q: 'q_ult', B: 'B', D: 'D', H1: 'H_1', s1: 's_u1', s2: 's_u2' },
    caption: 'The dashed line is a slip surface. The soft layer weakens the footing as soon as the line reaches it.',
  },
  'mechanical/C-2206': {
    figure: 'footing-on-slope', title: 'Footing beside a slope',
    labels: { q: 'q_ult', B: 'B_f', D: 'D_f', b: 'b', H: 'H_s', a: 'β' },
    caption: 'The soil fails toward the slope, where less soil holds it back.',
  },
  'mechanical/C-2208': {
    figure: 'cone-footing', title: 'Footing and cone test',
    labels: { qc: 'q_c', B: 'B', Df: 'D_f', qd: 'q_d' },
    caption: 'The cone feels the soil just below the base. This is the soil that must carry the footing.',
  },
  'mechanical/C-2209': {
    figure: 'jointed-rock-base', title: 'Foundation on rock',
    labels: { p: 'p', B: 'B' },
    caption: 'The table value depends on the kind of rock and on how many joints cross it.',
  },
  'mechanical/C-2210': {
    figure: 'footing-forces', title: 'Factored loads on a footing',
    labels: { N: 'V', Q: 'H', F1: 'R_t', Ep: 'R_ep' },
    caption: 'The ground answers with friction below the base. The soil in front helps only if it stays there.',
  },
  'mechanical/C-2211': {
    figure: 'pad-uplift', title: 'Pad with the earth it lifts',
    labels: { T: 'T', B: 'B', D: 'D', Wf: 'W_f', Ws: 'W_s', th: 'θ', Bt: 'B_t' },
    caption: 'The earth between the dashed lines goes up with the pad. Its weight is the main resistance.',
  },
  'mechanical/C-2303': {
    figure: 'slope-edge', title: 'Footing beside a slope',
    labels: { a: 'x_b', b: 'B_f', d: 'D_f', be: 'ω' },
    caption: 'At four widths from the crest the slope has no more influence.',
  },
  'mechanical/C-2304': {
    figure: 'bearing-failure', title: 'Footing that breaks into the ground',
    labels: { q: 'q_d', b: 'B', d: 'D_f', dw: 'D_w', c: 'c', phi: 'φ', ga: 'γ_a', gb: 'γ' },
    caption: 'The wedge below the footing goes down and pushes the soil out to both sides. Water makes the soil lighter and weaker.',
  },
  'mechanical/C-2305': {
    figure: 'pressure-settlement', title: 'Pressure that the settlement allows',
    labels: { p1: 'p_1', p2: 'p_2', s1: 's_1', s2: 's_2', sa: 's_a', qs: 'q_s' },
    caption: 'The blue line runs from the permissible settlement to the curve and up to the pressure.',
  },
  'mechanical/C-2306': {
    figure: 'jointed-rock-base', title: 'Foundation on rock with joints',
    labels: { p: 'p', B: 'B_f', S: 'S', dl: 'δ', Df: 'D_f' },
    caption: 'Close and open joints make the rock weaker. The load should press straight on them.',
  },
  'mechanical/C-2307': {
    figure: 'bearing-failure', title: 'Footing that breaks into the ground',
    labels: { q: 'q_u1', b: 'B', d: 'D', c: 'c', phi: 'φ', gb: 'γ' },
    caption: 'All methods look at this wedge of soil. They differ in how they count the shape and the depth.',
  },
  'mechanical/C-2401': {
    figure: 'footing-forces', title: 'Forces along the ground',
    labels: { N: 'N', Q: 'Q', F1: 'F_1', Ep: 'E_p', Ea: 'E_a' },
    caption: 'Friction at the base and the soil in front, both in blue, work against the horizontal force.',
  },
  'mechanical/C-2402': {
    figure: 'footing-forces', title: 'Forces that hold and tip a footing',
    labels: { N: 'F', Q: 'H', M: 'M', G: 'G', b: 'b', h: 'h_H', x: 'x_F' },
    caption: 'The footing tips about the red dot. The loads hold it with their distance from this edge.',
  },
  'mechanical/C-2403': {
    figure: 'base-key', title: 'Wall with a key below its base',
    labels: { V: 'V', H: 'H', B: 'B', a: 'a_k', h: 'h_k', Pp: 'P_p' },
    caption: 'The dashed line is where the soil must break before the wall can slide.',
  },
  'mechanical/C-2405': {
    figure: 'slope-edge', title: 'Footing at the top of a slope',
    labels: { a: 'a', b: 'b', d: 'd', be: 'β', H: 'H_s' },
    caption: 'The distance counts from the outer edge of the base to the edge of the slope.',
  },
  'mechanical/C-2406': {
    figure: 'long-slope', title: 'Slice of a long slope',
    labels: { be: 'β', z: 'z', hw: 'h_w', T: 'τ' },
    caption: 'Every slice looks the same, so one slice is enough. The red dashed line is the slip plane.',
  },
  'mechanical/C-2407': {
    figure: 'uplift-cone', title: 'Soil body above a footing',
    labels: { F: 'F', ht: 'h_t', b: 'b', a0: 'α_u', Ge: 'G_e', Gf: 'G_f' },
    caption: 'Drawn for a footing above the critical depth. In deeper ground the sides stand upright below that depth.',
  },
  'mechanical/C-2408': {
    figure: 'uplift-cone', title: 'Slip surface above a footing',
    labels: { F: 'F', ht: 'h_t', b: 'd', Gf: 'G_f', Ve: 'V_e' },
    caption: 'The soil has to shear along the dashed surface before the footing comes up.',
  },
  'mechanical/C-2409': {
    figure: 'guy-plate', title: 'Buried plate of a guy rope',
    labels: { F: 'F', th: 'θ', b: 'b', ht: 'h_t', G: 'G_e', a0: 'α_0' },
    caption: 'The plate is square to the rope. The dashed body of earth must be lifted before the rope gives way.',
  },
  'mechanical/C-2412': {
    figure: 'floating-basement', title: 'Basement below the water level',
    labels: { hw: 'h_w', h1: 'h_1', h2: 'h_2', G: 'G', S: 'S', A: 'A', tb: 't_b' },
    caption: 'The water lifts the whole base slab. Its overhang also carries the soil beside the walls.',
  },
  'mechanical/C-2414': {
    figure: 'frost-lift', title: 'Pile and footing in frozen ground',
    labels: { Gk: 'G_k', zd: 'z_d', d: 'd', Ph: 'P_h', ph: 'p_h', Rt: 'R_ta' },
    caption: 'Left: the frost pulls the pile up along its sides. Right: the frost pushes from below.',
  },
  'mechanical/C-2501': {
    figure: 'seismic-footing', title: 'Footing in an earthquake',
    labels: { p: 'p', pm: 'p_max', f: 'f_aE' },
    caption: 'The earthquake tilts the building. The pressure grows at one edge and falls at the other.',
  },
  'mechanical/C-2502': {
    figure: 'liquefaction-layers', title: 'Layers above a sand that may liquefy',
    labels: { du: 'd_u', dw: 'd_w', db: 'd_b' },
    caption: 'A thick cover and a deep water table keep the building safe, even if the sand below liquefies.',
  },
  'mechanical/C-2503': {
    figure: 'liquefaction-treatment', title: 'Treated ground and a pile',
    labels: { b: 'b', db: 'd_b', dl: 'd_l', hf: 'h_f', wf: 'w_f', ls: 'l_s' },
    caption: 'The blue layer liquefies. Treat it below the footing, or take piles through it into firm soil.',
  },
  'mechanical/C-2504': {
    figure: 'cone-wave-test', title: 'Cone test and waves in wet sand',
    labels: { du: 'd_u', dw: 'd_w', ds: 'd_s', qc: 'q_c', vs: 'v_s' },
    caption: 'The dashed blue line is the water. The point lies at the depth d_s in the wet sand.',
  },
  'mechanical/C-2505': {
    figure: 'cyclic-stress', title: 'Sand in an earthquake',
    labels: { z: 'z', sv: 'σ_e', x: 'x_1', r: 'CRR', a: 'a_g' },
    caption: 'A point above the red curve liquefies. The curve moves with the size of the earthquake.',
  },
  'mechanical/C-2506': {
    figure: 'cyclic-stress', title: 'Sand in an earthquake',
    labels: { z: 'z', sv: 'σ_e', t: 'τ_e', x: 'N_1', r: 'r_c', a: 'α' },
    caption: 'The more blows the test needs, the more shaking the sand can take.',
  },
  'mechanical/C-2507': {
    figure: 'liquefaction-settlement', title: 'Building that sinks after an earthquake',
    labels: { B: 'B', d2: 'd_2', d1: 'd_1', S: 'S_E', p: 'p' },
    caption: 'The blue layer is loose wet sand. The dashed line shows the building before the earthquake.',
  },
  'mechanical/C-2508': {
    figure: 'soft-clay-below', title: 'Building above soft clay',
    labels: { b: 'b', hf: 'h_f', w: 'W_S', fak: 'f_ak' },
    caption: 'Shaking weakens the soft clay below the firm layer. A thick firm layer protects the building.',
  },
  'mechanical/C-2509': {
    figure: 'footing-forces', title: 'Forces in an earthquake',
    labels: { N: 'N_Ed', Q: 'V_Ed', F1: 'F_Rd', Ep: 'E_30' },
    caption: 'Friction at the base and a part of the soil pressure in front, both in blue, work against the horizontal force.',
  },
  'mechanical/C-2510': {
    figure: 'footing-forces', title: 'Forces on the strip in an earthquake',
    labels: { N: 'N_Ed', Q: 'V_Ed' },
    caption: 'The horizontal force also tilts the footing. The moment M_Ed counts at the middle of the base.',
  },
  'mechanical/C-2512': {
    figure: 'seismic-footing', title: 'Structure in an earthquake',
    labels: { p: 'p', pm: 'p_max', f: 'f_aE' },
    caption: 'A tall structure presses hard on one edge. The other edge may lift off only a little, or not at all.',
  },
  'mechanical/C-3001': {
    figure: 'settlement-layers', title: 'Footing on soil layers',
    labels: { p: 'p_0', b: 'b', zn: 'z_n', dz: 'Δ z' },
    caption: 'Each layer is pressed together by the stress in it. The hatched slice at the bottom may give at most 2.5 % of the settlement.',
  },
  'mechanical/C-3002': {
    figure: 'settlement-layers', title: 'Depth that counts for the settlement',
    labels: { b: 'b', zn: 'z_n', dz: 'Δ z' },
    caption: 'Below the depth z_n the stress is so small that the soil hardly settles.',
  },
  'mechanical/C-3003': {
    figure: 'neighbour-footings', title: 'Two footings side by side',
    labels: { s1: 's_1', sa: 's_a', zn: 'z_n', x2: 'x_j' },
    caption: 'Below the first footing the stress of the neighbour, in blue, comes on top of its own.',
  },
  'mechanical/C-3004': {
    figure: 'pit-rebound', title: 'Open pit',
    labels: { pc: 'p_c', sc: 's_c', b: 'b', z: 'z_n' },
    caption: 'The dashed line is the bottom as it was dug. Without the soil above, the ground bulges up.',
  },
  'mechanical/C-3005': {
    figure: 'pit-rebound', title: 'Building in the pit',
    labels: { sc: 's_c', p: 'p', sr: 's_r' },
    caption: 'The weight of the building presses the raised ground back down.',
  },
  'mechanical/C-3006': {
    figure: 'sloping-rock', title: 'Soil over sloping rock',
    labels: { b: 'b', h: 'h', i: 'i', sz: 's_z' },
    caption: 'Where the soil is thick it settles more. The rock below keeps the stress together.',
  },
  'mechanical/C-3007': {
    figure: 'raft-pit', title: 'Raft at the bottom of a pit',
    labels: { p: 'p', d: 'd', zr: 'z_r', b: 'b', E: 'E_si', E2: 'E_ri' },
    caption: 'The rebound of the pit reaches down to the dashed line. Every layer has one modulus for first loading and one for rebound.',
  },
  'mechanical/C-3008': {
    figure: 'settlement-layers', title: 'Raft on soil layers',
    labels: { p: 'p_k', b: 'b', zn: 'z_n' },
    caption: 'Each layer adds its part. Below the depth z_n the soil hardly settles.',
  },
  'mechanical/C-3009': {
    figure: 'floor-load', title: 'Goods beside a column',
    labels: { q: 'q_i', p: 'p_i', b: 'b', d: 'd', sg: 's_g', bq: 'b_q' },
    caption: 'The goods press the inner edge of the footing down, so the column leans into the hall.',
  },
  'mechanical/C-3010': {
    figure: 'round-footing-tilt', title: 'Round footing before and after it settles',
    labels: { p: 'p_0', M: 'M', d: 'd', di: 'd_i', s1: 's_1', s2: 's_2', s: 's', rm: 'r_m' },
    caption: 'The dashed line shows the footing before it settled. For a ring, s counts at the red point in the middle of its width.',
  },
  'mechanical/C-3101': {
    figure: 'settlement-dish', title: 'Ground surface after loading',
    labels: { p: 'p', b: 'B', sc: 'S_c', sk: 'S_k', sr: 'S_r' },
    caption: 'A flexible load leaves a dish. A rigid footing settles evenly, down to the dashed line.',
  },
  'mechanical/C-3102': {
    figure: 'strain-influence', title: 'Strain influence below a footing',
    labels: { b: 'B_f', p: 'p', po: 'p_o', dip: 'D_IP', di: 'D_I', izp: 'I_zp' },
    caption: 'The width of the coloured area shows how much a slice of sand at this depth adds to the settlement.',
  },
  'mechanical/C-3103': {
    figure: 'sand-water', title: 'Footing and blow test',
    labels: { N: 'N_i', p: 'Δ σ_i', s: 's' },
    caption: 'The rod on the right counts the blows in each layer. Many blows mean firm soil that settles little.',
  },
  'mechanical/C-3104': {
    figure: 'sand-water', title: 'Footing on sand with ground water',
    labels: { p: 'p', B: 'B', dw: 'd_w', s: 's', N: 'N' },
    caption: 'The rod on the right counts the blows. Water near the base makes the sand weaker.',
  },
  'mechanical/C-3105': {
    figure: 'clay-layer', title: 'Clay layer under a new load',
    labels: { H: 'H', dp: 'Δ p', p: 'p_i' },
    caption: 'The load presses the layer together. The stresses count at the middle of the layer.',
  },
  'mechanical/C-3106': {
    figure: 'clay-layer', title: 'Clay that settles under a load',
    labels: { H: 'H_t' },
    caption: 'Below a footing the clay can also move sideways. The water pressure in it is then lower than in the test.',
  },
  'mechanical/C-3107': {
    figure: 'creep-curve', title: 'Settlement over time',
    labels: { tp: 't_p', t: 't', ss: 's_s' },
    caption: 'On the red part water leaves the soil. On the blue part the grains slowly find a closer order.',
  },
  'mechanical/C-3109': {
    figure: 'footing-depth', title: 'Footing below the ground',
    labels: { b: 'B', d: 'D' },
    caption: 'The soil above the base helps to carry the load, so a deep footing settles less.',
  },
  'mechanical/C-3110': {
    figure: 'cracked-rock-footing', title: 'Footing on cracked rock',
    labels: { q: 'Δ σ_v', B: 'B_f', dv: 'δ_v', E: 'E_IR', core: 'RQD' },
    caption: 'Many cracks in the core mean softer rock. The footing then sinks more.',
  },
  'mechanical/C-3201': {
    figure: 'clay-layer', title: 'Water that leaves the clay',
    labels: { H: 'H', Hd: 'H_d' },
    caption: 'The clay settles as fast as the water gets out. With sand on both sides the longest way is half the thickness.',
  },
  'mechanical/C-3203': {
    figure: 'staged-load', title: 'Load in stages and the answer of the ground',
    labels: { dp: 'Δ p_i', ta: 't_ai', tb: 't_bi', t: 't', U: 'U_t' },
    caption: 'The red line is the load. The blue line lags behind, because the water needs time to leave.',
  },
  'mechanical/C-3204': {
    figure: 'drain-field', title: 'Drains in soft clay',
    labels: { l: 'l', de: 'd_e', dw: 'd_w', L: 'L' },
    caption: 'Water flows sideways to the nearest drain and then up to the sand. The dashed circle is the ground that one drain serves.',
  },
  'mechanical/C-3205': {
    figure: 'settlement-forecast', title: 'Settlement over time',
    labels: { t: 't_i', s: 's_i', sf: 's_f', sr: 's_r' },
    caption: 'The dots are the readings. The curve goes on to the dashed line, which is the final settlement.',
  },
  'mechanical/C-3301': {
    figure: 'frame-settlement', title: 'Two columns that sink by different amounts',
    labels: { s1: 's_1', s2: 's_2', l: 'l' },
    caption: 'The dashed lines show the frame before it settled. The difference s_2 − s_1 over the distance l is the tilt.',
  },
  'mechanical/C-3302': {
    figure: 'tilted-footing', title: 'Footing that settles more at one edge',
    labels: { b: 'b', s1: 's_1', s2: 's_2', th: 'tan θ' },
    caption: 'The tilt is the difference between the two edges over the size of the base.',
  },
  'mechanical/C-3303': {
    figure: 'bridge-settlement', title: 'Bridge with a pier that sinks',
    labels: { s: 's_i', dh: 'δ_h', th: 'θ' },
    caption: 'The dashed line is the deck as it was built. The bend depends on the settlement and the span.',
  },
  'mechanical/C-3304': {
    figure: 'frame-settlement', title: 'Two columns that sink by different amounts',
    labels: { s2: 's', l: 'L' },
    caption: 'The dashed lines show the frame before it settled. The largest settlement and the difference both have limits.',
  },
  'mechanical/C-3305': {
    figure: 'tilted-footing', title: 'Rigid footing under a load and a moment',
    labels: { N: 'N', M: 'M_B', b: 'B', s1: 's_max', s2: 's_min', th: 'θ_B' },
    caption: 'The load pushes the footing down, and the moment makes one edge sink deeper than the other.',
  },
  'mechanical/C-3306': {
    figure: 'leaning-tower', title: 'Tower on ground that gave way',
    labels: { H: 'H', hg: 'h_g', G: 'G', u: 'u_t', s: 'Δ s', b: 'b', dM: 'Δ M' },
    caption: 'The weight no longer acts above the middle of the base. This adds the moment shown in red.',
  },
  'mechanical/C-4001': {
    figure: 'plain-footing', title: 'Load that spreads inside the footing',
    labels: { b: 'b', b0: 'b_0', b2: 'b_2', H: 'H_0', al: 'α', pk: 'p_k' },
    caption: 'The dashed line at the angle α must leave the footing at its base, not at its side.',
  },
  'mechanical/C-4002': {
    figure: 'plain-footing', title: 'Overhang of a plain footing',
    labels: { b2: 'b_2', H: 'H_0', pk: 'p_j' },
    caption: 'The soil pressure below the overhang shears it off along the face of the wall.',
  },
  'mechanical/C-4003': {
    figure: 'plain-footing', title: 'Footing without bars',
    labels: { b: 'B', b0: 'c_1', b2: 'a', H: 't', pk: 'q_u' },
    caption: 'The part beside the column bends upward under the soil pressure.',
  },
  'mechanical/C-4004': {
    figure: 'plain-footing', title: 'Overhang of a plain footing',
    labels: { b2: 'a', H: 'h_F', pk: 'σ_gd' },
    caption: 'The ground pressure bends the overhang upwards. The concrete alone must hold the pull at its lower face.',
  },
  'mechanical/C-4005': {
    figure: 'wall-footing', title: 'Strip footing below a wall',
    labels: { b: 'b', bw: 'b_w', b1: 'b_1', h: 'h', h0: 'h_0', p: 'p_max', As: 'A_s', Asd: 'A_sd', V: 'V_s' },
    caption: 'The soil bends the part beside the wall upwards. The main bars lie across the wall, the distribution bars along it.',
  },
  'mechanical/C-4006': {
    figure: 'wall-footing', title: 'Strip footing below a wall',
    labels: { b: 'b', bw: 'b_w', b1: 'b_1', h: 'h', h0: 'd', p: 'q_u', As: 'A_s', V: 'V_u' },
    caption: 'The soil bends the part beside the wall upwards. The main bars lie across the wall, near the bottom.',
  },
  'mechanical/C-4101': {
    figure: 'footing-punch', title: 'Cone below the column',
    labels: { b: 'b', l: 'l', at: 'a_t', ab: 'a_b', h0: 'h_0', pj: 'p_j', Al: 'A_l' },
    caption: 'The soil pressure on the hatched area pushes against one side of the cone.',
  },
  'mechanical/C-4102': {
    figure: 'footing-shear', title: 'Shear section at the column face',
    labels: { b: 'b', l: 'l', at: 'a_t', h0: 'h_0', pj: 'p_j', Aj: 'A_j', V: 'V_s' },
    caption: 'The soil pressure on the hatched overhang shears it off at the column face, drawn in red.',
  },
  'mechanical/C-4103': {
    figure: 'footing-moment', title: 'Two sections and their loaded areas',
    labels: { b: 'b', l: 'l', at: 'a_t', a1: 'a_1', pmax: 'p_max', pmin: 'p_min', p: 'p', M1: 'M_1', M2: 'M_2' },
    caption: 'The hatched trapezoid bends the footing at the red section. The part above the column does the same at the blue one.',
  },
  'mechanical/C-4104': {
    figure: 'footing-bars', title: 'Short bars of a long footing',
    labels: { l: 'l', b: 'b', bb: 'b_b', s: 's', lam: 'A_sb' },
    caption: 'The steel A_sb of the short bars lies in a band as wide as the short side, below the column.',
  },
  'mechanical/C-4105': {
    figure: 'local-pressure', title: 'Load spreading below a column',
    labels: { F: 'N', a: 'a', b: 'b', Ab: 'A_b' },
    caption: 'The dashed line is the area A_b over which the load may spread. It has the same centre as the column.',
  },
  'mechanical/C-4106': {
    figure: 'footing-details', title: 'Sizes that the rules limit',
    labels: { he: 'h_e', i: 'i', tc: 't_c', c: 'c', ds: 'd_s', b: 'b', h: 'h', s: 's' },
    caption: 'The lean concrete below the footing keeps the bars clean and allows a smaller cover.',
  },
  'mechanical/C-4108': {
    figure: 'resistance-bars', title: 'Effect and resistance in both cases',
    labels: { s1: 'S_d', r1: 'R_d', s2: 'S_E', r2: 'R_E' },
    caption: 'Red is the effect of the loads, grey is the resistance. The case with the smaller gap governs.',
  },
  'mechanical/C-4109': {
    figure: 'top-bars', title: 'Slab that is pulled up',
    labels: { p: 'p', As: 'a_s1', a1: 'a_1', h: 'h', h0: 'h_0', b: 'b', bt: 'b_t' },
    caption: 'The weight on the slab bends both overhangs down, so the bars lie at the top.',
  },
  'mechanical/C-4201': {
    figure: 'pad-shear', title: 'Pad footing and its critical sections',
    labels: { N: 'P_u', q: 'q_u', B: 'B', L: 'L', c1: 'c_1', c2: 'c_2', d: 'd', b0: 'b_0' },
    caption: 'The red square around the column is the section for punching. The blue line is the section for shear across the whole width.',
  },
  'mechanical/C-4202': {
    figure: 'pad-shear', title: 'Two ways to fail in shear',
    labels: { N: 'N', M: 'M', B: 'B', L: 'L', c1: 'c_1', c2: 'c_2', d: 'd', b0: 'b_0' },
    caption: 'The column can push out the block inside the red square, or the overhang can shear off along the blue line.',
  },
  'mechanical/C-4203': {
    figure: 'footing-bars', title: 'Short bars of a long footing',
    labels: { l: 'L', b: 'B', bb: 'b_s', s: 's_max', lam: 'A_sb' },
    caption: 'The steel A_sb of the short bars lies in a band as wide as the short side, below the column.',
  },
  'mechanical/C-4204': {
    figure: 'column-dowels', title: 'Bars across the joint',
    labels: { N: 'N', c1: 'c_1', h: 'h', ld: 'l_dc', ll: 'l_0c', Ad: 'A_d', L: 'L' },
    caption: 'The load spreads into the wide footing along the red lines. The blue dowels carry the rest and lap with the column bars.',
  },
  'mechanical/C-4205': {
    figure: 'footing-bar-end', title: 'Length from the column face to the end of the bar',
    labels: { la: 'l_a', ce: 'c_e', c1: 'c_1', db: 'φ' },
    caption: 'The bar has its full force at the column face, drawn in red. Beyond it the concrete must hold the bar.',
  },
  'mechanical/C-4301': {
    figure: 'pad-shear', title: 'Perimeter with rounded corners',
    labels: { N: 'N', M: 'M', B: 'B', L: 'L', c1: 'c_1', c2: 'c_2', u: 'u', a: 'a', d: 'd' },
    caption: 'The calculation moves the red perimeter outwards to find the worst distance a. The blue line is the section for one-way shear.',
  },
  'mechanical/C-4302': {
    figure: 'punching-moment', title: 'More shear on one side',
    labels: { c1: 'c_1', c2: 'c_2', M: 'M_1', u1: 'u_1', v: 'v_Ed' },
    caption: 'The moment pushes to the right, so the stress is higher there. The perimeter lies at 2d from the column.',
  },
  'mechanical/C-4303': {
    figure: 'footing-bar-end', title: 'Pull in the bar near the edge',
    labels: { R: 'R', Fs: 'F_s', ze: 'z_e', h: 'h', c1: 'c_1', ce: 'c_e', db: 'φ' },
    caption: 'The soil force R near the edge pulls on the bar with F_s. Only the short end of the bar holds this pull.',
  },
  'mechanical/C-4304': {
    figure: 'split-footing', title: 'Footing on rock',
    labels: { N: 'N_Ed', c: 'c', b: 'b', H: 'H', Fs: 'F_s' },
    caption: 'The load spreads from the column to the rock. The bars across take the force that pulls the footing apart.',
  },
  'mechanical/C-4306': {
    figure: 'pad-shear', title: 'Pad footing and its sections',
    labels: { N: 'N', M: 'M', B: 'B', L: 'L', c1: 'c_1', c2: 'c_2', d: 'd', b0: 'u' },
    caption: 'The red perimeter lies at 1.5d from the column. The blue line is the section for shear across the whole width.',
  },
  'mechanical/C-4307': {
    figure: 'pad-shear', title: 'Pad footing and its sections',
    labels: { N: 'N', M: 'M', B: 'B', L: 'L', c1: 'c_1', c2: 'c_2', d: 'd', b0: 'b_0' },
    caption: 'The red perimeter lies at half the depth d from the column. The blue line is the section for one-way shear.',
  },
  'mechanical/C-4309': {
    figure: 'pad-shear', title: 'Pad footing and its sections',
    labels: { N: 'N_1', B: 'B', L: 'L', c1: 'c_1', c2: 'c_2' },
    caption: 'Each code checks the shear around the column at its own distance. The dashed blue line is a section across the whole width.',
  },
  'mechanical/C-4401': {
    figure: 'combined-footing', title: 'Two columns on one footing',
    labels: { N1: 'N_1', N2: 'N_2', s: 's', a: 'a', L: 'L', B: 'B', q: 'q_u', xr: 'x_r' },
    caption: 'The line in the middle is the place of the common load. The footing reaches equally far to both sides of it.',
  },
  'mechanical/C-4402': {
    figure: 'trapezoid-footing', title: 'Two columns on a footing that gets wider',
    labels: { Q1: 'Q_1', Q2: 'Q_2', s: 's', L: 'L', B1: 'B_1', B2: 'B_2', xr: 'x_r', q: 'q_s' },
    caption: 'The dashed line marks the resultant of both loads. The middle of the footing area lies on the same line.',
  },
  'mechanical/C-4403': {
    figure: 'strap-footing', title: 'Edge footing tied to the next footing',
    labels: { N1: 'N_1', N2: 'N_2', s: 's', e: 'e', b1: 'b_1', b2: 'b_2', R1: 'R_1', R2: 'R_2', V: 'V' },
    caption: 'The red line is the boundary. The beam lifts the inner footing a little, which holds the edge footing straight.',
  },
  'mechanical/C-4404': {
    figure: 'strip-beam', title: 'Beam below a row of columns',
    labels: { N: 'N_i', x: 'x_i', p1: 'p_1', p2: 'p_2', Mb: 'M_b', Mt: 'M_t' },
    caption: 'The soil presses up, the columns hold the beam down. At the columns the bottom is in tension, between them the top.',
  },
  'mechanical/C-4405': {
    figure: 'strip-beam', title: 'Beam below a row of columns',
    labels: { N: 'N_i', x: 'x_i', p1: 'p_1', p2: 'p_2', Mb: 'M_b', Mt: 'M_t' },
    caption: 'The soil reaction runs in a straight line from p_1 to p_2 and balances the column loads.',
  },
  'mechanical/C-4407': {
    figure: 'crossing-strips', title: 'Two strips that cross below a column',
    labels: { N: 'N', Nx: 'N_x', Ny: 'N_y', bx: 'b_x', by: 'b_y', ax: 'a_x', ay: 'a_y' },
    caption: 'The stiffer strip takes more of the load. The red square belongs to both strips.',
  },
  'mechanical/C-4408': {
    figure: 'strip-section', title: 'Section across the strip footing',
    labels: { bf: 'b_f', b: 'b', h: 'h', hf: 'h_f', p: 'p_j', As: 'A_s', av: 'a_v' },
    caption: 'The bars A_s run across the flange. The stirrups a_v stand in the beam.',
  },
  'mechanical/C-4409': {
    figure: 'tie-beam', title: 'Beam between two footings',
    labels: { N: 'N', N2: 'N', l: 'l', q: 'q', h: 'h', As: 'A_s' },
    caption: 'The force N can pull or press. The load q of a wall bends the beam. The same bars A_s lie at the top and at the bottom.',
  },
  'mechanical/C-4501': {
    figure: 'pedestal-section', title: 'Pedestal and its section',
    labels: { N: 'N', M: 'M', h: 'h', b: 'b', as: 'a_s', As: 'A_s1', s: 's' },
    caption: 'The bars A_s1 stand on each of the two sides across the moment. Bars at half depth only hold the ties.',
  },
  'mechanical/C-4502': {
    figure: 'pedestal-section', title: 'Pedestal and its section',
    labels: { N: 'P_u', M: 'M_u', h: 'h', b: 'b', as: 'a_s', As: 'd', s: 's' },
    caption: 'Half of the bars count on each of the two sides across the moment. The ties lie no further apart than s.',
  },
  'mechanical/C-4503': {
    figure: 'anchor-lap', title: 'Anchor beside the bars of a pedestal',
    labels: { T: 'T_u', ha: 'h_a', ct: 'c_t', ls: 'l_s', lg: 'l_g', g: 'g', th: 'θ' },
    caption: 'The dashed struts carry the force from the anchor head to the bars. Above that point the bars need the length l_s.',
  },
  'mechanical/C-4504': {
    figure: 'socket-footing', title: 'Column in its socket',
    labels: { h: 'h', h1: 'h_1', a1: 'a_1', t: 't', h2: 'h_2', H: 'H' },
    caption: 'The gap around the column and the 50 mm below it are filled with fine concrete.',
  },
  'mechanical/C-4505': {
    figure: 'high-socket', title: 'Socket on a high pedestal',
    labels: { h: 'h', t: 't', H: 'H', h3: 'h_3', b3: 'b_3', Al: 'A_l', As: 'A_s', st: 's_t' },
    caption: 'The pedestal is an upright concrete post with bars on all sides. The socket on its top holds the column.',
  },
  'mechanical/C-4506': {
    figure: 'pocket-forces', title: 'Column in a pocket',
    labels: { Fv: 'F_v', Fh: 'F_h', M: 'M', F1: 'F_1', F2: 'F_2', F3: 'F_3', h: 'h', l: 'l', As: 'A_s' },
    caption: 'The two side forces work against each other and stop the column from tipping. Bars around the top tie the walls together.',
  },
  'mechanical/C-4507': {
    figure: 'starter-bars', title: 'Starter bars in the footing',
    labels: { h: 'h', as: 'a_s', ls: 'l_s', lw: 'l_w', d: 'd', laE: 'l_aE' },
    caption: 'The outer bars stand on the bottom bars. In a high footing the inner bars may end after the length l_aE.',
  },
  'mechanical/C-4508': {
    figure: 'embedded-plate', title: 'Plate with anchor bars in concrete',
    labels: { V: 'V', N: 'N', M: 'M', z: 'z', t: 't', d: 'd' },
    caption: 'The bars hold the plate against shear, tension and moment. The distance z lies between the outer layers.',
  },
  'mechanical/C-4509': {
    figure: 'lifting-loops', title: 'Lifting loops',
    labels: { Gk: 'G_k', T: 'T', al: 'α', d: 'd', ln: 'l_n' },
    caption: 'Each loop pulls with two legs. Hooks at the ends hold them in the concrete.',
  },
  'mechanical/C-4510': {
    figure: 'encased-base', title: 'Column foot in concrete',
    labels: { M: 'M', V: 'V', hs: 'h_s', ce: 'c_e', He: 'H_e', Lr: 'L_r', As: 'A_s' },
    caption: 'The column hands its moment to the concrete at the top ties. The red bars bring it to the foundation.',
  },
  'mechanical/C-4511': {
    figure: 'shear-friction', title: 'Joint between two concrete parts',
    labels: { Vu: 'V_u', Nc: 'N_c', Avf: 'A_vf', af: 'α_f', Ac: 'A_c' },
    caption: 'When the upper part slides, it also climbs a little on the rough face. That stretches the bars, and they press the joint together.',
  },
  'mechanical/C-4601': {
    figure: 'round-slab', title: 'Round slab below a ring wall',
    labels: { N: 'N', M: 'M', p: 'p', r1: 'r_1', r2: 'r_2', r3: 'r_3' },
    caption: 'All radii run from the centre. The pressure p counts halfway along the outer overhang.',
  },
  'mechanical/C-4602': {
    figure: 'round-slab', title: 'Ring slab below a ring wall',
    labels: { N: 'N', M: 'M', p: 'p', r1: 'r_1', r2: 'r_2', r3: 'r_3', r4: 'r_4' },
    caption: 'All radii run from the centre. The pressure p counts halfway along the outer overhang.',
  },
  'mechanical/C-4603': {
    figure: 'round-slab', title: 'Slab of a footing with a ring wall',
    labels: { N: 'N', M: 'M', p: 'p', r1: 'r_1', r2: 'r_2', r3: 'r_3', r4: 'r_4', h: 'h', h1: 'h_1' },
    caption: 'The slab is h thick at the wall and h_1 at its outer edge. A round slab has no hole.',
  },
  'mechanical/C-4604': {
    figure: 'hot-chimney-base', title: 'Chimney foundation with hot gas inside',
    labels: { Tg: 'T_g', d0: 'd_0', ti: 't_i', H: 'H_w', Th: 'T_h', Tc: 'T_c' },
    caption: 'The gas side of the concrete has the temperature T_h and the soil side T_c. The lining and the insulation are the two thin layers.',
  },
  'mechanical/C-4606': {
    figure: 'shell-footing', title: 'Cone footing and hypar footing',
    labels: { P: 'P', r2: 'r_2', f: 'f', t: 't', Nr: 'N_r', Nt: 'N_θ', pn: 'p_v', a: 'r_2' },
    caption: 'Left is a cone, cut through the middle. Right is the other shape from above, with four curved parts.',
  },
  'mechanical/C-4608': {
    figure: 'round-plate', title: 'Round slab with a column',
    labels: { N: 'N_c', a: 'a', c: 'c', p: 'p', M0: 'M_0', Mr: 'M_r', r: 'r' },
    caption: 'The red curve is the bending moment along the slab. It is largest below the column.',
  },
  'mechanical/C-5001': {
    figure: 'plate-and-footing', title: 'Test plate and footing',
    labels: { p: 'p', s: 's', Bp: 'B_p', b: 'b' },
    caption: 'The shaded soil feels most of the load. Below a wide footing it reaches much deeper than below the plate.',
  },
  'mechanical/C-5002': {
    figure: 'footing-on-springs', title: 'Soil turned into springs',
    labels: { B: 'B', t: 't', E: 'E_s', k: 'k_s' },
    caption: 'The springs stand for the soil. Their stiffness for each square metre is k_s.',
  },
  'mechanical/C-5003': {
    figure: 'footing-on-springs', title: 'Soil turned into springs',
    labels: { q: 'q', s: 's_i', k: 'k_s' },
    caption: 'The springs sink by the same amount as the soil under the same pressure.',
  },
  'mechanical/C-5004': {
    figure: 'beam-on-springs', title: 'Beam on springs and its settlement',
    labels: { P: 'N_i', M: 'M_i', w: 'w_j', k: 'k_s', L: 'L', x: 'x_i', y: 'y' },
    caption: 'The blue line shows the settlement y of the beam. The soil pressure is highest where it sinks most.',
  },
  'mechanical/C-5006': {
    figure: 'round-plate', title: 'Slab on soft ground',
    labels: { N: 'N', a: 'a', c: 'c', h: 'h', p: 'p_0', M0: 'M_0', Mr: 'M_r', r: 'r', w: 'w_a' },
    caption: 'The ground pushes hardest below the column, where the slab sinks most.',
  },
  'mechanical/C-5007': {
    figure: 'raft-stiffness', title: 'Stiff and flexible raft',
    labels: { d: 'd', b: 'b', l: 'l' },
    caption: 'A stiff raft spreads the load evenly. Below a flexible raft the pressure gathers at the columns.',
  },
  'mechanical/C-5101': {
    figure: 'raft-plan', title: 'Plan of the raft',
    labels: { L: 'L', B: 'B', ex: 'e_x', ey: 'e_y', x: 'x_i', N: 'N_i' },
    caption: 'The thin lines cross at the centre of the raft. The red point is the resultant of all loads.',
  },
  'mechanical/C-5102': {
    figure: 'raft-punch', title: 'Column on a raft with its critical section',
    labels: { N: 'N', M: 'M_c', p: 'p_n', a: 'h_c', b: 'b_c', c1: 'c_1', c2: 'c_2', h: 'h_0' },
    caption: 'The dashed rectangle is the critical section, half of the effective depth away from the column. At an edge or a corner it is open on the outer side.',
  },
  'mechanical/C-5103': {
    figure: 'raft-punch', title: 'Core on a raft with its critical section',
    labels: { N: 'N', M: 'M', p: 'p_n', a: 'a_c', b: 'b_c', h: 'h_0' },
    caption: 'The block stands for the whole core. The dashed rectangle is the critical section around it.',
  },
  'mechanical/C-5104': {
    figure: 'raft-shear', title: 'Shear beside a support',
    labels: { l: 'l', c: 'c', h: 'h_0', V: 'V_s', p: 'p_n' },
    caption: 'The pressure on the shaded part, from the section at h_0 to the middle of the bay, makes the shear.',
  },
  'mechanical/C-5105': {
    figure: 'beam-raft-slab', title: 'Panel between four beams',
    labels: { l1: 'l_n1', l2: 'l_n2', h: 'h_0', V: 'V_s' },
    caption: 'The dashed line is the critical section for punching, at half of h_0 from the beams. The pressure on the shaded area makes the shear beside the long beam.',
  },
  'mechanical/C-5106': {
    figure: 'raft-bars', title: 'Raft with its bars',
    labels: { h: 'h', l: 'l', At: 'A_st', Ab: 'A_sbt', As: 'A_sb' },
    caption: 'A_sb counts all bottom bars at a column, those that run through and those that stop.',
  },
  'mechanical/C-5107': {
    figure: 'raft-strips', title: 'Column strip and middle strips',
    labels: { l1: 'l_1', l2: 'l_2', bs: 'b_cs', c1: 'c_1', c2: 'c_2' },
    caption: 'The shaded band is the column strip. The moments act along l_1.',
  },
  'mechanical/C-5108': {
    figure: 'raft-band', title: 'Bars of the raft beside a column',
    labels: { hc: 'h_c', bc: 'b_c', be: 'b_e', Ae: 'A_e', M: 'M_e' },
    caption: 'The red band has the width of the column and a bit more on both sides. Its bars lie closer together.',
  },
  'mechanical/C-5110': {
    figure: 'raft-bend', title: 'Tower and low hall on one raft',
    labels: { s1: 's_1', sm: 's_m', s2: 's_2', L: 'L', D: 'Δ', sp: 's_p', lp: 'l_p' },
    caption: 'The dashed line joins the ends of the raft. The deflection is the gap between this line and the middle of the raft.',
  },
  'mechanical/C-5111': {
    figure: 'sump-in-raft', title: 'Pit in a raft',
    labels: { l1: 'l_1', hp: 'h_p', h: 'h', hr: 'h_r', sc: 's_c', al: 'α', bs: 'b_s', p: 'p' },
    caption: 'The sides of the pit slope below, and the blue bars follow them. A column must not stand too close.',
  },
  'mechanical/C-5201': {
    figure: 'box-foundation', title: 'Box foundation below a tall building',
    labels: { L: 'L', B: 'B', H: 'H', h: 'h', ln: 'l_n1', to: 't_o', ti: 't_i', Aw: 'A_w' },
    caption: 'The walls and slabs make a stiff box. In plan you see how much wall the box has.',
  },
  'mechanical/C-5204': {
    figure: 'box-wall-opening', title: 'Door in the wall of a box foundation',
    labels: { V1: 'V_1', V2: 'V_2', h1: 'h_1', h2: 'h_2', l: 'l', q1: 'q_1', q2: 'q_2', hs: 'h_s' },
    caption: 'The dark parts above and below the door are the two short beams.',
  },
  'mechanical/C-5301': {
    figure: 'corner-punch', title: 'Corner column on a raft',
    labels: { c1: 'c_1', c2: 'c_2', ax: 'a_x', ay: 'a_y', v: 'v_u', Mx: 'M_x', My: 'M_y' },
    caption: 'The red line is the critical section. It lies d/2 from the column and runs out to both edges of the raft.',
  },
  'mechanical/C-5302': {
    figure: 'strip-beam', title: 'Strip of a raft below columns',
    labels: { N: 'P_i', p2: 'p_max', Mb: 'M_i', Mt: 'M_m' },
    caption: 'The strip bends down below the columns and up between them.',
  },
  'mechanical/C-5304': {
    figure: 'slab-wheels', title: 'Wheels on a slab',
    labels: { F: 'F_i', p: 'p_i', h: 'h', k: 'k', s: 'σ_b', w: 'w_max' },
    caption: 'The dashed blue line is the bent slab, drawn far too deep. The red lines mark where the lower face pulls apart most.',
  },
  'mechanical/C-5305': {
    figure: 'floor-joints', title: 'Saw cuts in a concrete floor',
    labels: { h: 'h', L: 'L', As: 'A_s', mu: 'μ', W: 'W' },
    caption: 'The floor pulls together when it shrinks and the ground holds it back. It cracks below the cuts. The dashed lines show the cuts from above.',
  },
  'mechanical/C-5401': {
    figure: 'basement-wall', title: 'Pressure on a basement wall',
    labels: { q: 'q', H: 'H', dt: 'd_t', dw: 'd_w', pt: 'p_T', pb: 'p_B', VT: 'V_T' },
    caption: 'The pressure grows faster below the ground water. The floor at the top holds the wall with the force V_T.',
  },
  'mechanical/C-5402': {
    figure: 'wall-panel', title: 'Wall between cross walls',
    labels: { L: 'L', H: 'H', pt: 'p_T', pb: 'p_B', h: 'h' },
    caption: 'Red bars lie on the inside in the middle of the panel. Blue bars lie on the side of the soil along the held edges.',
  },
  'mechanical/C-5403': {
    figure: 'cracked-wall', title: 'Cracks on the face in tension',
    labels: { M: 'M_q', h: 'h', h0: 'h_0', cs: 'c_s', w: 'w_max' },
    caption: 'The cracks open towards the face where the bars lie. They are drawn far too wide.',
  },
  'mechanical/C-5404': {
    figure: 'uplift-slab', title: 'Slab between two footings',
    labels: { hw: 'h_w', l: 'l_1', c: 'c_1', h: 'h', p: 'q_n' },
    caption: 'The water lifts the slab, and the footings with their columns hold it down.',
  },
  'mechanical/C-5406': {
    figure: 'cracked-wall', title: 'Cracks in a tank wall',
    labels: { M: 'M', h: 'D', cs: 'c', w: 'w' },
    caption: 'The cracks open towards the face where the bars lie. They are drawn far too wide.',
  },
  'mechanical/C-5407': {
    figure: 'tank-in-ground', title: 'Empty tank below ground water',
    labels: { L: 'L', H: 'H', tw: 't_w', tb: 't_b', a: 'a', hw: 'h_w', hr: 'h_r' },
    caption: 'Water presses on the whole underside of the base slab. The soil on the roof and on the overhang helps to hold the tank.',
  },
  'mechanical/C-5408': {
    figure: 'u-trench', title: 'Trench in the ground',
    labels: { b: 'b', h: 'h', tw: 't_w', tf: 't_f', hw: 'h_w', q: 'q', p: 'p', Mw: 'M_w' },
    caption: 'The soil pushes on both walls. The bending is largest where the wall meets the floor.',
  },
  'mechanical/C-5409': {
    figure: 'movement-joints', title: 'Long building with a gap',
    labels: { L: 'L', ls: 'l_s', w: 'w_j', dT: 'Δ T_u' },
    caption: 'The gap gives each part room to grow when it gets warm.',
  },
  'mechanical/C-6001': {
    figure: 'pile-group', title: 'Cap on three piles',
    labels: { F: 'F_k', G: 'G_k', M: 'M_x', H: 'H_x', h: 'h', Nmax: 'N_kmax', Nmin: 'N_kmin', N: 'N_k' },
    caption: 'The load on a pile changes in a straight line from one side of the cap to the other. The pile in the centre gets the mean load.',
  },
  'mechanical/C-6002': {
    figure: 'pile-group', title: 'Loads that are checked',
    labels: { Nmax: 'N_kmax', N: 'N_k', Hi: 'H_ik' },
    caption: 'The mean load N_k and the largest load N_kmax each have their own limit.',
  },
  'mechanical/C-6003': {
    figure: 'cap-soil', title: 'Cap on piles and soil',
    labels: { N: 'N_k', Ra: 'R_a', fc: 'f_ak', s: 's_a', d: 'd', B: 'B_c', l: 'l' },
    caption: 'The small arrows are the soil that helps the piles. Only a part of its strength counts.',
  },
  'mechanical/C-6004': {
    figure: 'pile-spacing', title: 'Distance between two piles',
    labels: { s: 's_min', d: 'd', D: 'D' },
    caption: 'The distance is measured between the centres. D is the diameter of the bell, if there is one.',
  },
  'mechanical/C-6005': {
    figure: 'raked-piles', title: 'Group with raked piles',
    labels: { V: 'V', H: 'H', M: 'M', x: 'x_i', be: 'β_i', N: 'N_max', Q: 'Q_max' },
    caption: 'The angle β_i is positive for the row on the right. All loads act at the level of the pile heads.',
  },
  'mechanical/C-6007': {
    figure: 'pile-cap-plan', title: 'Plan of the cap',
    labels: { L: 'L', B: 'B', s: 's', a: 'a_e', d: 'd' },
    caption: 'The grid of piles with the column in the centre. The picture shows n_x = 3 and n_y = 2.',
  },
  'mechanical/C-6101': {
    figure: 'layered-pile', title: 'Pile in soil layers',
    labels: { N: 'N_k', d: 'd', l: 'l_i', qs: 'q_si', qp: 'q_p' },
    caption: 'Friction acts along the shaft in each layer, and the soil below presses on the tip.',
  },
  'mechanical/C-6103': {
    figure: 'layered-pile', title: 'Bored pile with a bell',
    labels: { N: 'N_k', d: 'd', D: 'D', l: 'l_i', qs: 'q_si', qp: 'q_p', ls: 'l_s' },
    caption: 'Below the dashed line, over two diameters above the bell, the friction does not count.',
  },
  'mechanical/C-6104': {
    figure: 'open-pile', title: 'Open tip with its plug of soil',
    labels: { d: 'd', d1: 'd_1', hb: 'h_b', qs: 'q_si', qp: 'q_p' },
    caption: 'The plug inside the pile carries a part of the tip resistance. The part grows with the depth h_b in the firm layer.',
  },
  'mechanical/C-6105': {
    figure: 'rock-socket', title: 'Pile socketed into rock',
    labels: { N: 'N_k', d: 'd', hr: 'h_r', l: 'l_i', qs: 'q_si', f: 'f_rk' },
    caption: 'The rock carries on the side of the socket and below the tip. ζ_r covers both.',
  },
  'mechanical/C-6106': {
    figure: 'grouted-pile', title: 'Pile with grout around its tip',
    labels: { N: 'N_k', d: 'd', l: 'l', lg: 'l_g', qs: 'q_si', qp: 'q_pk', z: 'z_g' },
    caption: 'The red body is the grout. The soil is stronger over the whole length l_g, not only where the grout is.',
  },
  'mechanical/C-6107': {
    figure: 'cone-pile', title: 'Pile and cone test',
    labels: { N: 'N_k', d: 'd', l: 'l_i', qs: 'q_sm', p1: 'p_1', p2: 'p_2', p: 'p_i' },
    caption: 'The values p_1 and p_2 are means just above and just below the tip. They set the tip resistance.',
  },
  'mechanical/C-6108': {
    figure: 'liquefied-pile', title: 'Pile through wet sand',
    labels: { N: 'N_E1', hu: 'd_c', d: 'd', l: 'l_L', qs: 'q_si', psi: 'ψ_l', qp: 'q_pk' },
    caption: 'In the blue layer the friction falls by the factor ψ_l, down to zero in loose sand.',
  },
  'mechanical/C-6109': {
    figure: 'basement-piles', title: 'Building with a basement on piles',
    labels: { H: 'H', df: 'd_f', V0: 'V_0', V1: 'V_1' },
    caption: 'The soil beside the basement takes the part of V_0 that the piles do not take.',
  },
  'mechanical/C-6110': {
    figure: 'weak-layer-piles', title: 'Load that spreads to a weak layer',
    labels: { F: 'F_k', A: 'B_0', t: 't', z: 'z', th: 'θ', qs: 'q_si', sz: 'σ_z' },
    caption: 'The dashed line is the block of piles and soil. Below the tips the load spreads at the angle θ.',
  },
  'mechanical/C-6111': {
    figure: 'open-pile', title: 'Pipe pile with an open tip',
    labels: { d: 'd', t: 't', hb: 'h_b', qs: 'q_si', qp: 'q_p' },
    caption: 'The concrete ring gets the full tip resistance, the plug only a part of it.',
  },
  'mechanical/C-6112': {
    figure: 'composite-pile', title: 'Core in a column of cement soil',
    labels: { N: 'N_k', D: 'D', uc: 'u_c', lc: 'l_c', qs: 'q_si', qc: 'q_c', qp: 'q_pa' },
    caption: 'The core pushes on the cement soil by q_c. The column pushes on the soil by q_si and with its foot.',
  },
  'mechanical/C-6201': {
    figure: 'layered-pile', title: 'Driven pile in sand layers',
    labels: { N: 'N', d: 'b', l: 'Δ d_i', qs: 'φ_i', qp: 'p_t' },
    caption: 'Each layer holds the shaft by friction. The soil below the toe carries the rest.',
  },
  'mechanical/C-6202': {
    figure: 'layered-pile', title: 'Driven pile in clay layers',
    labels: { N: 'N', d: 'b', l: 'l_i', qs: 's_ui', qp: 'q_p' },
    caption: 'The strength of each clay layer, times its factor α_i, holds the shaft.',
  },
  'mechanical/C-6203': {
    figure: 'layered-pile', title: 'Driven pile in soil layers',
    labels: { N: 'N', d: 'b', l: 'l_i', qs: 'β_i', qp: 'q_p' },
    caption: 'The friction in each layer is β_i times the effective vertical stress in the middle of the layer.',
  },
  'mechanical/C-6204': {
    figure: 'cone-pile', title: 'Pile and cone test',
    labels: { d: 'd', l: 'l_i', qs: 'f_m', p1: 'q_c2', p2: 'q_c1', p: 'q_ci' },
    caption: 'The cone readings just above and just below the tip set the tip resistance.',
  },
  'mechanical/C-6205': {
    figure: 'spt-pile', title: 'Pile and blow counts',
    labels: { N: 'N', b: 'b', l: 'l_i', L: 'L', Rs: 'R_s', Rp: 'R_p', n: 'N_t' },
    caption: 'The method counts blows between 3 and 50. Higher counts add nothing.',
  },
  'mechanical/C-6206': {
    figure: 'pile-on-rock', title: 'Pile that stands on rock',
    labels: { N: 'R_n', b: 'b', D: 'D', qp: 'q_p', ga: 'γ', core: 'RQD' },
    caption: 'The rock below the tip carries the load. Few cracks in the core mean strong rock.',
  },
  'mechanical/C-6207': {
    figure: 'pile-block', title: 'Group of piles and its block',
    labels: { N: 'N', D: 'D', B: 'B', s: 's', b: 'b', q1: 's_u1', q2: 's_u2' },
    caption: 'The dashed line is the block of piles and soil. Its sides and its base hold it.',
  },
  'mechanical/C-6208': {
    figure: 'pile-block', title: 'Group of piles in sand that is pulled up',
    labels: { T: 'N_t', D: 'D', B: 'B', W: 'W_g' },
    caption: 'In sand the lifted block widens upward by 1 in 4. In clay its sides are upright and held by the strength s_u.',
  },
  'mechanical/C-6209': {
    figure: 'open-pile', title: 'Open pipe with soil inside',
    labels: { N: 'R_n', d: 'D', t: 't', hb: 'L_p', qs: 'f_so', qp: 'q_p' },
    caption: 'The soil inside can stick to the pipe and act as a closed foot.',
  },
  'mechanical/C-6210': {
    figure: 'driving-stress', title: 'Waves in a pile under a blow',
    labels: { sc: 'σ_dc', st: 'σ_dt', As: 'A_c', n: 'N_b' },
    caption: 'The pressure is largest near the head. The pull is worst in long concrete piles in soft soil.',
  },
  'mechanical/C-6211': {
    figure: 'pile-hammer', title: 'Hammer and pile',
    labels: { E: 'E_r', s: 's', P: 'P_a' },
    caption: 'The dashed line shows where the tip stands after one more blow.',
  },
  'mechanical/C-6301': {
    figure: 'drilled-shaft', title: 'Shaft in clay',
    labels: { N: 'N', D: 'D', L: 'L', l: 'l_i', t1: 't_1', t2: 't_2', fs: 's_ui', qt: 'q_t' },
    caption: 'The side of the shaft does not count over the lengths t_1 at the top and t_2 at the bottom.',
  },
  'mechanical/C-6302': {
    figure: 'drilled-shaft', title: 'Shaft in sand',
    labels: { N: 'N', D: 'D', L: 'L', l: 'l_i', fs: 'γ_i', qt: 'q_t' },
    caption: 'The friction in each layer follows from the weight γ_i of the soil above, and the tip pressure from the blow count.',
  },
  'mechanical/C-6303': {
    figure: 'rock-socket', title: 'Shaft that ends in rock',
    labels: { N: 'N', d: 'D_r', hr: 'L_r', qs: 'q_sr', f: 'q_u' },
    caption: 'Only the part in rock counts here. The soil above adds nothing in this method.',
  },
  'mechanical/C-6304': {
    figure: 'drilled-shaft', title: 'Shaft with side and base resistance',
    labels: { N: 'Q', D: 'D', fs: 'R_ss', qt: 'R_b' },
    caption: 'The side works first. The base needs more settlement before it carries its part.',
  },
  'mechanical/C-6305': {
    figure: 'auger-pile', title: 'Finished pile and the screw',
    labels: { N: 'N', D: 'D', zh: 'z_h', l: 'l_i', L: 'L', Rs: 'R_s', Rb: 'R_b' },
    caption: 'The concrete flows down through the hollow stem while the screw comes up.',
  },
  'mechanical/C-6306': {
    figure: 'displacement-pile', title: 'Screw tool and finished pile',
    labels: { N: 'N_k', D: 'D', dL: 'Δ L', fs: 'N', qp: 'q_p' },
    caption: 'The tool pushes the soil aside and makes it denser. The pile then gets friction in each layer and pressure at its tip.',
  },
  'mechanical/C-6308': {
    figure: 'micropile-parts', title: 'Micropile and its two cross sections',
    labels: { P: 'P', M: 'M', Do: 'D_o', tc: 't_c', Db: 'D_b', Ab: 'A_b' },
    caption: 'Top right: the part with the steel tube. Bottom right: the part without it.',
  },
  'mechanical/C-6309': {
    figure: 'micropile-group', title: 'Group of micropiles',
    labels: { P: 'P_G', s: 's', B: 'B_g', D: 'D', Lb: 'L_b', Db: 'D_b', Q: 'Q_b' },
    caption: 'The dashed line is the block of soil and piles. In soft clay the whole block can sink.',
  },
  'mechanical/C-6310': {
    figure: 'micropile-void', title: 'Micropile through a hole',
    labels: { P: 'P', do: 'd_o', t: 't', l: 'l', Es: 'E_s' },
    caption: 'No firm soil holds the pile on the length l, so it can bend out there.',
  },
  'mechanical/C-6311': {
    figure: 'small-piles', title: 'Thin piles through an old footing',
    labels: { N: 'N_k', d: 'd', l: 'l', qs: 'q_si', qp: 'q_p' },
    caption: 'The piles reach the better soil below. The soil holds them at the sides and a little at the tip.',
  },
  'mechanical/C-6401': {
    figure: 'belled-pile', title: 'Bored pile with a wide foot',
    labels: { N: 'N', D: 'D', Ds: 'D_s', Db: 'D_b', Ls: 'L_s', Ps: 'P_s', Pb: 'P_b' },
    caption: 'The red arrows in the rock are the bond on the shaft and the push on the foot.',
  },
  'mechanical/C-6402': {
    figure: 'pile-hammer', title: 'Hammer, helmet and pile',
    labels: { Wh: 'W_h', h: 'h', Wr: 'W_r', Wp: 'W_p', s: 'S', P: 'P_w', L: 'L' },
    caption: 'S is the depth for ten blows. The block on the pile head is the helmet.',
  },
  'mechanical/C-6403': {
    figure: 'uplift-h-pile', title: 'Piles that are pulled up',
    labels: { T: 'T', W: 'W_p', fs: 'f_a', n: 'N_i', Wg: 'W_g' },
    caption: 'The soil grips the piles. The pull can never be more than the weight of the soil block between the dashed lines.',
  },
  'mechanical/C-6404': {
    figure: 'layered-pile', title: 'Pile in clay and sand',
    labels: { N: 'Q', d: 'D', l: 'l_i', qs: 'c_i', qp: 'P_D' },
    caption: 'Clay holds the shaft by its strength c_i, sand by friction. P_D is the vertical stress at the tip.',
  },
  'mechanical/C-6405': {
    figure: 'under-reamed-pile', title: 'Pile with bulbs',
    labels: { P: 'P', D: 'D', Du: 'D_u', d1: 'd_1', sb: 's_b', df: 'd_f', Cp: 'C_p', Cb: 'C_b', Ca: 'C_a' },
    caption: 'The bulbs press on the soil. Between them pile and soil move as one cylinder.',
  },
  'mechanical/C-6406': {
    figure: 'rock-socket', title: 'Pile that ends in rock',
    labels: { N: 'P', d: 'D', hr: 'l_s', qs: 'f_s', f: 'q_c' },
    caption: 'The rock holds the pile at its tip and along the socket.',
  },
  'mechanical/C-6408': {
    figure: 'layered-pile', title: 'Pile in soil layers',
    labels: { N: 'Q_s', d: 'd', l: 'l_i', qs: 'q_sik', qp: 'q_pk' },
    caption: 'All methods add the friction on the sides and the push on the tip. They differ in both values.',
  },
  'mechanical/C-6501': {
    figure: 'negative-friction', title: 'Pile in settling soil',
    labels: { N: 'N_k', p: 'p', d: 'd', l0: 'l_0', ln: 'l_n', qn: 'q_n', qs: 'q_si', qp: 'q_p' },
    caption: 'The dashed line is the neutral point. Above it the soil pulls the pile down, below it the soil holds the pile.',
  },
  'mechanical/C-6502': {
    figure: 'neutral-plane', title: 'Pile in settling soil',
    labels: { G: 'G', z: 'z_n', Fn: 'F_n', Nm: 'N_m', Rt: 'R_t', qs: 'q_si', q0: 'q_0' },
    caption: 'Above the blue line the soil pulls the pile down. Below it the soil holds the pile up.',
  },
  'mechanical/C-6503': {
    figure: 'uplift-pile', title: 'Pile that is pulled up',
    labels: { N: 'N_k', d: 'd', D: 'D', l: 'l_i', qs: 'q_si', G: 'G_p' },
    caption: 'Within the dashed column the soil moves up with the bell, so the friction acts on the wider column.',
  },
  'mechanical/C-6504': {
    figure: 'frost-pile', title: 'Pile in frozen soil',
    labels: { NG: 'N_G', d: 'd', z0: 'z_0', qf: 'q_f', Tuk: 'T_uk', Gp: 'G_p' },
    caption: 'The frozen soil pulls the pile up. Load, weight and the soil below hold it.',
  },
  'mechanical/C-6505': {
    figure: 'negative-friction', title: 'Pile through wet loess',
    labels: { N: 'N_k', d: 'd', ln: 'z', qn: 'q_nu', qs: 'q_sa', qp: 'q_pa' },
    caption: 'Above the depth z the wet soil sinks and pulls the pile down.',
  },
  'mechanical/C-6506': {
    figure: 'frozen-pile', title: 'Pile in frozen ground',
    labels: { N: 'N_k', lj: 'l_j', li: 'l_i', qs: 'q_sja', fc: 'f_cia', qp: 'q_fpa' },
    caption: 'The blue ground stays frozen and holds the pile. The brown layer thaws in summer and can pull it down.',
  },
  'mechanical/C-6507': {
    figure: 'anti-float-piles', title: 'Piles below a basement',
    labels: { pf: 'p_f', N: 'N_k', sx: 's_x', l: 'l', d: 'd', qs: 'q_si' },
    caption: 'Each pile holds down the part of the slab around it, s_x by s_y wide.',
  },
  'mechanical/C-6508': {
    figure: 'scour-pile', title: 'Pile after a flood',
    labels: { Q: 'Q', h0: 'h_0', zg: 'z_g', zl: 'z_l', lu: 'l_u', le: 'l_e', fs: 'f_i', qt: 'q_t' },
    caption: 'The dashed line is the old river bed. Only the length l_e still holds the pile.',
  },
  'mechanical/C-6601': {
    figure: 'lateral-pile', title: 'Pile with a horizontal load',
    labels: { H: 'H_k', N: 'N_k', x: 'χ_0a', d: 'd', h: 'h', m: 'm' },
    caption: 'The dashed line is the bent pile. The soil acts like springs that get stiffer with depth.',
  },
  'mechanical/C-6602': {
    figure: 'lateral-pile', title: 'Pile and the soil layers near its head',
    labels: { d: 'd', h: 'h', hm: 'h_m', l: 'h_i', m: 'm_i' },
    caption: 'Only the soil within the main depth h_m counts. The springs show how the soil holds the pile.',
  },
  'mechanical/C-6603': {
    figure: 'lateral-group', title: 'Pile group with a push from the side',
    labels: { H: 'H_k', P: 'P_c', s: 's_a', d: 'd', h: 'h_c', Ec: 'η_l', mu: 'η_b' },
    caption: 'The cap holds the pile heads upright. The soil in front of the cap and the friction below it help.',
  },
  'mechanical/C-6606': {
    figure: 'broms-pile', title: 'Short piles in clay and in sand',
    labels: { P: 'P', e: 'e', L: 'L', B: 'B_b', z0: 'z_0' },
    caption: 'The red areas show how the soil pushes back. In clay the top of the pile gets no support.',
  },
  'mechanical/C-6607': {
    figure: 'fixity-pile', title: 'Pile and its equal cantilever',
    labels: { H: 'H', e: 'e', L: 'L', zf: 'z_f', Le: 'L_e' },
    caption: 'The cantilever on the right moves as far at its head as the real pile on the left.',
  },
  'mechanical/C-6608': {
    figure: 'p-y-curve', title: 'Soil resistance and movement',
    labels: { y: 'y', p: 'p', pu: 'p_u', yr: 'y_r', D: 'D', z: 'z' },
    caption: 'Every depth has its own curve. The shape here is that of soft clay under a steady load.',
  },
  'mechanical/C-6610': {
    figure: 'pile-rows', title: 'Rows of piles, seen from above',
    labels: { H: 'p_G', s: 's', st: 's_t', B: 'B', p1: 'P_1', p2: 'P_2', p3: 'P_3' },
    caption: 'The front row gets the factor P_1. All rows from the third on get P_3.',
  },
  'mechanical/C-6611': {
    figure: 'cap-passive', title: 'Cap that moves against the soil',
    labels: { H: 'H', h: 'h', zt: 'z_t', y: 'y', P: 'P', zP: 'z_P' },
    caption: 'The dashed red line is the wedge of soil that the cap would push up at failure.',
  },
  'mechanical/C-6612': {
    figure: 'head-springs', title: 'Pile and the springs that replace it',
    labels: { KV: 'K_V', d: 'd', L: 'L', KH: 'K_HH', KM: 'K_MM', Q: 'Q' },
    caption: 'The springs act at the head of the pile, at the level of the ground.',
  },
  'mechanical/C-6614': {
    figure: 'spreading-ground', title: 'Top soil slides on wet sand',
    labels: { dl: 'Δ', h: 'h', T: 'T', D: 'D', Pc: 'P_c', Pl: 'P_l', M: 'M_b' },
    caption: 'The firm top soil slides toward the river. It pushes on the piles by P_c and the wet sand adds P_l.',
  },
  'mechanical/C-6701': {
    figure: 'group-settlement', title: 'Pile group on soil layers',
    labels: { p: 'p_0', B: 'B_c', l: 'l', d: 'd', zn: 'z_n', E: 'E_si' },
    caption: 'The load acts at the pile tips over the area of the cap and spreads below them.',
  },
  'mechanical/C-6702': {
    figure: 'group-settlement', title: 'Pile group on soil layers',
    labels: { p: 'p_0', B: 'b_0', l: 'l', zn: 'z_n' },
    caption: 'The layers below the pile tips are pressed together. Their sum is the settlement.',
  },
  'mechanical/C-6704': {
    figure: 'cap-soil', title: 'Footing on soil with a few piles',
    labels: { N: 'F', Ra: 'R_a', fc: 'p_0', d: 'b_p', B: 'B' },
    caption: 'The piles carry what they can. The soil below the footing carries the rest.',
  },
  'mechanical/C-6705': {
    figure: 'drilled-shaft', title: 'Pile that gets shorter',
    labels: { N: 'Q', D: 'd', L: 'l' },
    caption: 'Friction along the pile takes load away, so the lower part is pressed less.',
  },
  'mechanical/C-6706': {
    figure: 'group-settlement', title: 'Pile group in sand',
    labels: { p: 'p_f', B: 'B', l: 'D', E: 'N' },
    caption: 'The pressure p_f acts at the pile tips. N is the blow count of the sand below them.',
  },
  'mechanical/C-6707': {
    figure: 'group-raft', title: 'Pile group and the raft that stands for it',
    labels: { P: 'P', B: 'B', D: 'D_p', z: 'z_r', p: 'p', H: 'H_i' },
    caption: 'The red line is the raft. Below it the load spreads by 1 to each side for every 2 of depth.',
  },
  'mechanical/C-6708': {
    figure: 'layered-pile', title: 'Pile with a wide foot',
    labels: { N: 'N_k', d: 'd', D: 'D', l: 'L', qs: 'q_sk', qp: 'p_b' },
    caption: 'Friction holds the shaft. The rest of the load goes through the wide foot into the soil.',
  },
  'mechanical/C-6709': {
    figure: 'frame-settlement', title: 'Two points that sink by different amounts',
    labels: { s1: 's_1', s2: 's_2', l: 'l_0' },
    caption: 'The difference over the distance l_0 is the tilt that the table limits.',
  },
  'mechanical/C-6801': {
    figure: 'free-pile', title: 'Pile under compression',
    labels: { N: 'N', l0: 'l_0', h: 'h', d: 'd', As: 'A_s', lc: 'l_c' },
    caption: 'The dashed line shows how a pile can buckle that stands out of the ground.',
  },
  'mechanical/C-6803': {
    figure: 'round-section', title: 'Round section in bending',
    labels: { D: 'D', Ds: 'D_s', As: 'A_s', a: 'α' },
    caption: 'The red part of the concrete is pressed. The bars on the other side are pulled.',
  },
  'mechanical/C-6804': {
    figure: 'round-section', title: 'Round section in shear',
    labels: { D: 'D', b: 'b', h0: 'h_0' },
    caption: 'The dashed rectangle has the width b and the effective depth h_0 that the code uses.',
  },
  'mechanical/C-6805': {
    figure: 'tension-pile', title: 'Pile in tension',
    labels: { N: 'N_k', d: 'd', w: 'w_max', bars: 'd_b', c: 'c_s' },
    caption: 'The concrete cracks across the pile. The bars carry the whole pull there.',
  },
  'mechanical/C-6806': {
    figure: 'pipe-pile-section', title: 'Section of a pipe pile',
    labels: { d: 'd', t: 't', Dp: 'D_p', Ap: 'A_py' },
    caption: 'The bars on the circle D_p press the ring of concrete together. The thin circle is the spiral.',
  },
  'mechanical/C-6807': {
    figure: 'pipe-head', title: 'Head of a pipe pile in the cap',
    labels: { N: 'N_t', La: 'L_a', d: 'd', d1: 'd_1', As: 'A_sd' },
    caption: 'The darker part is the concrete core. The bars tie it to the pile cap.',
  },
  'mechanical/C-6808': {
    figure: 'steel-piles', title: 'Steel pipe and H pile',
    labels: { d: 'd', t: 't', h: 'h', b: 'b', tw: 't_w', tf: 't_f' },
    caption: 'The red lines are the steel that rust takes away. A sealed pipe rusts only on the outside.',
  },
  'mechanical/C-6809': {
    figure: 'pile-lift', title: 'Pile lifted at two points',
    labels: { L: 'L', a: 'a_1', F: 'F_1', M1: 'M_1', M2: 'M_2', q: 'q' },
    caption: 'Below the pile stand its bending moments. In the best case M_1 and M_2 are equal.',
  },
  'mechanical/C-6810': {
    figure: 'driving-stress', title: 'Pile under the hammer',
    labels: { sc: 'σ_p', st: 'σ_t' },
    caption: 'The blow sends a push down the pile. A pull can come back.',
  },
  'mechanical/C-6811': {
    figure: 'pile-hammer', title: 'Hammer and pile',
    labels: { Wh: 'M_r', P: 'F_i', s: 'e_b', L: 'L' },
    caption: 'The falling part of the hammer has the mass M_r. At the end each blow moves the pile only by e_b.',
  },
  'mechanical/C-6812': {
    figure: 'pile-cage', title: 'Bored pile with its cage',
    labels: { d: 'd', L: 'L', Ls: 'L_s', Ld: 'L_d', db: 'd_b' },
    caption: 'The ties stand closer over the length L_d. The cage may end above the toe of a friction pile.',
  },
  'mechanical/C-6813': {
    figure: 'pile-types', title: 'Kinds of piles',
    labels: { N: 'N', A: 'A', s: 'σ_a', As: 'A_s', sp: 'σ_cp', fy: 'f_y' },
    caption: 'Each kind of pile has its own allowed stress. The load N is the same in this picture.',
  },
  'mechanical/C-6814': {
    figure: 'pile-cage', title: 'Bored pile with its cage',
    labels: { d: 'D', L: 'L', Ls: 'L_c', Ld: 'l_d', db: 'φ' },
    caption: 'The spiral is closer over the length l_d. The bars stick out at the top to tie into the cap.',
  },
  'mechanical/C-6901': {
    figure: 'test-curve-limit', title: 'Load and settlement of the tested pile',
    labels: { Q: 'Q_i', s: 's_i', sl: 's_lim', Qu: 'Q_u', Ra: 'R_a' },
    caption: 'When the curve bends down slowly, the load at the settlement s_lim counts as the ultimate load.',
  },
  'mechanical/C-6902': {
    figure: 'pile-tests', title: 'Pile pulled up and pile pushed sideways',
    labels: { U: 'U_u', H: 'H_i', Y: 'Y_i', b: 'D', h: 'h', m: 'm' },
    caption: 'On the left the shaft friction holds the pile down. On the right the soil in front of the pile holds it back.',
  },
  'mechanical/C-6903': {
    figure: 'load-test-curve', title: 'Load test and the line of Davisson',
    labels: { Q: 'Q_i', s: 's_i', xD: 'x_D', Qf: 'Q_f', sf: 's_f', Qa: 'Q_a' },
    caption: 'The blue line has the slope of the free pile. It starts at x_D, not at zero.',
  },
  'mechanical/C-6904': {
    figure: 'blow-record', title: 'Record of a hammer blow',
    labels: { F1: 'F_1', F2: 'F_2', V2: 'V_2', tL: 't_L', L: 'L' },
    caption: 'The full line is the force. The dashed line is the speed times the impedance. The wave comes back from the toe after t_L.',
  },
  'mechanical/C-6905': {
    figure: 'low-strain', title: 'Hammer test and its record',
    labels: { L: 'L', x: 'x', dt: 'Δ t_x', dT: 'Δ T' },
    caption: 'The weak place sends back a small early peak. The foot of the pile sends back the last one.',
  },
  'mechanical/C-6906': {
    figure: 'load-cell-test', title: 'Test with a jack inside the pile',
    labels: { W: 'W', Lu: 'L_u', Qu: 'Q_uu', Qd: 'Q_ud', sd: 's_d' },
    caption: 'The jack uses the upper part of the pile to push on the lower part. The curves show how far each part moves.',
  },
  'mechanical/C-7001': {
    figure: 'cap-moment', title: 'Plan of the cap',
    labels: { cx: 'c_x', cy: 'c_y', x: 'x_i', y: 'y_i', N: 'N_i', Mx: 'M_x', My: 'M_y' },
    caption: 'The dashed lines are the sections with the largest moments. Each cuts the cap at one face of the column.',
  },
  'mechanical/C-7002': {
    figure: 'tri-cap', title: 'Plan of the cap',
    labels: { sa: 's_a', sb: 's_b', c1: 'c_1', c2: 'c_2', M1: 'M_1', M2: 'M_2' },
    caption: 'The arrows show the strips from the middle of the cap to its edges, where M_1 and M_2 act.',
  },
  'mechanical/C-7003': {
    figure: 'cap-cone', title: 'Column that punches',
    labels: { F: 'F', Q: 'Q_i', a: 'a_0x', h0: 'h_0', h: 'h', hc: 'h_c' },
    caption: 'The dashed lines show the crack from the column to the piles. A pile inside the cone takes away its load.',
  },
  'mechanical/C-7004': {
    figure: 'cap-corner', title: 'Corner of the cap',
    labels: { c1: 'c_1', c2: 'c_2', a1: 'a_1x', a2: 'a_1y', N: 'N_l' },
    caption: 'The pile can push out the corner. The crack rises from the solid red line to the dashed line at the top.',
  },
  'mechanical/C-7005': {
    figure: 'raft-punching', title: 'Raft with piles between two walls',
    labels: { Nl: 'N_l', Ng: 'N_g', h: 'h', h0: 'h_0', a: 'a_0x', b: 'b_x' },
    caption: 'The dashed lines show the crack when the whole group pushes the slab up.',
  },
  'mechanical/C-7006': {
    figure: 'cap-cone', title: 'Shear in the cap',
    labels: { V: 'V', a: 'a_x', h0: 'h_0' },
    caption: 'The piles beyond the crack push up with the force V.',
  },
  'mechanical/C-7007': {
    figure: 'local-pressure', title: 'Column on the cap',
    labels: { F: 'N_c', a: 'h_c', b: 'b_c' },
    caption: 'The load spreads into the concrete around the column. The same holds above each pile.',
  },
  'mechanical/C-7008': {
    figure: 'cap-truss', title: 'Cap on two piles',
    labels: { P: 'N_1', s: 's_a', z: 'z', h: 'h', d: 'd', c: 'h_c', T: 'A_s' },
    caption: 'The load runs through the cap in sloping lines. The bars at the bottom take the pull.',
  },
  'mechanical/C-7009': {
    figure: 'wall-on-piles', title: 'Brick wall on a beam between piles',
    labels: { q: 'q', L: 'L', h: 'h', a0: 'a_01', p0: 'p_01' },
    caption: 'The red areas show the pressure of the wall on the beam. It is highest at the piles and falls to zero over the length a_01.',
  },
  'mechanical/C-7010': {
    figure: 'cap-edge', title: 'Edge of the cap',
    labels: { a: 'a_e', d: 'd', e: 'e_p', h: 'h', l1: 'l_1', l2: 'l_2', dg: 'd_g' },
    caption: 'The length l_1 starts at the inner edge of the pile. When it is too short the bars bend up.',
  },
  'mechanical/C-7013': {
    figure: 'ring-cap-piles', title: 'Round cap on piles',
    labels: { F: 'F_k', M: 'M_k', G: 'G_k', ri: 'r_i', ro: 'r_o', N: 'N_kmax' },
    caption: 'The piles on the side of the moment carry the most. The load N_kmax is the largest one.',
  },
  'mechanical/C-7101': {
    figure: 'cap-sections', title: 'Critical sections of the cap',
    labels: { c1: 'c_1', L: 'L', B: 'B', d: 'd', b0: 'b_0', bp: 'b_p', V: 'V_x' },
    caption: 'The dashed lines are the sections for punching of the column, punching of a corner pile and shear.',
  },
  'mechanical/C-7102': {
    figure: 'cap-truss', title: 'Struts and ties',
    labels: { N: 'N', P: 'P', s: 's_x', z: 'z_1', d: 'd_p', c: 'c_x', T: 'T_x', S: 'S', t: 'θ' },
    caption: 'The grey struts are concrete, the red tie is steel.',
  },
  'mechanical/C-7103': {
    figure: 'cap-forces', title: 'Pile cap in section',
    labels: { R: 'R_i', d: 'd', dp: 'd_p', L: 'L', c1: 'c_1', Ts: 'A_sx', V: 'V_x' },
    caption: 'The dashed line is the section for shear. The blue bands show how the load runs to the piles, the red line shows the bars.',
  },
  'mechanical/C-7104': {
    figure: 'cap-spread', title: 'How the loads spread in the cap',
    labels: { R: 'R_i', c1: 'c_1', h: 'h', dp: 'd_p', e: 'e_o' },
    caption: 'The loads spread at 45° down to the middle of the cap. This gives the moment M_ox below the column.',
  },
  'mechanical/C-7105': {
    figure: 'cap-truss', title: 'Struts and ties',
    labels: { N: 'N', P: 'P', s: 's_x', z: 'z', c: 'c_x', T: 'T_x', S: 'S', t: 'θ' },
    caption: 'The grey struts are pressed, the red tie is pulled.',
  },
  'mechanical/C-7201': {
    figure: 'rock-anchors', title: 'Footing with rock anchors',
    labels: { F: 'F_k', M: 'M_x', G: 'G_k', l: 'l', d1: 'd_1', x: 'x_i', N: 'N_t' },
    caption: 'The anchors on one side are pulled when the moment is large. A load that lifts the footing is negative.',
  },
  'mechanical/C-7202': {
    figure: 'rock-anchors', title: 'Foundation with rock anchors',
    labels: { F: 'F_k', M: 'M_x', G: 'G_k', l: 'l', d1: 'd_1', x: 'x_i', N: 'N_t' },
    caption: 'The anchors on one side are pulled. Grout holds the bars in the holes.',
  },
  'mechanical/C-7203': {
    figure: 'stressed-anchor', title: 'Prestressed anchor',
    labels: { P: 'P', N: 'N_t', Rl: 'R_tkl' },
    caption: 'The nuts press the foundation on the rock. The wide end holds the anchor in the rock.',
  },
  'mechanical/C-7204': {
    figure: 'float-anchors', title: 'Anchors below a basement',
    labels: { N: 'N_t', l: 'l_a', d: 'd', q: 'f_rb', a: 's_min' },
    caption: 'The bond between grout and ground holds the anchor.',
  },
  'mechanical/C-7205': {
    figure: 'float-anchors', title: 'Block of ground of one anchor',
    labels: { pw: 'p_w', N: 'N_t', a: 'a', Lf: 'L_f', d: 'd', hm: 'h_m', r: 'r', t: 'φ', W: 'W_w' },
    caption: 'The dashed line marks the block of ground that hangs on one anchor: a prism with a cone at the tip.',
  },
  'mechanical/C-7206': {
    figure: 'tension-pile', title: 'Anchor that is pulled',
    labels: { N: 'N_k', d: 'D', w: 'w_max', bars: 'd', c: 'c_s' },
    caption: 'The grout cracks across the anchor. The bars carry the whole pull there.',
  },
  'mechanical/C-7208': {
    figure: 'ground-anchor', title: 'Ground anchor behind a wall',
    labels: { T: 'T_d', Lu: 'L_u', Lb: 'L_b', zh: 'z_h', zb: 'z_b', H: 'H' },
    caption: 'The grey part is the bond length. It must lie behind the dashed line where the soil could slide.',
  },
  'mechanical/C-7209': {
    figure: 'ground-anchor', title: 'Anchor that is tested',
    labels: { T: 'P_t', Lu: 'L_u', Lb: 'L_b' },
    caption: 'Only the steel in the free length L_u should stretch. The bond length L_b holds in firm ground.',
  },
  'mechanical/C-7210': {
    figure: 'block-anchors', title: 'Machine block on rock',
    labels: { Tb: 'T_b', sx: 's_x', hr: 'h_r', D: 'D', c: 'c', hf: 'h_f' },
    caption: 'Each hole holds steel bars in fine concrete. The bars reach into the block.',
  },
  'mechanical/C-8001': {
    figure: 'block-layers', title: 'Block on layers of soil',
    labels: { A: 'A', hi: 'h_i', hd: 'h_d', C1: 'C_zi' },
    caption: 'The soil counts down to the depth h_d. Each layer has its own coefficient.',
  },
  'mechanical/C-8002': {
    figure: 'machine-block', title: 'Block on springs',
    labels: { Kz: 'K_z', Kx: 'K_x', Kr: 'K_φ', a: 'a', ht: 'h_t' },
    caption: 'The springs stand for the soil. The depth h_t counts from the ground to the base.',
  },
  'mechanical/C-8003': {
    figure: 'machine-block', title: 'Block in the ground',
    labels: { m: 'm', ht: 'h_t' },
    caption: 'The mass m is that of the block with its machine.',
  },
  'mechanical/C-8004': {
    figure: 'pile-springs', title: 'Block on piles',
    labels: { ks: 'C_si', kt: 'C_pz', d: 'd', x: 'x_i', li: 'l_i', K: 'K_pz' },
    caption: 'The soil holds the pile along its shaft and at its tip.',
  },
  'mechanical/C-8005': {
    figure: 'pile-springs', title: 'Machine foundation on piles',
    labels: { li: 'l_t' },
    caption: 'The length l_t is the part of the piles that moves with the block.',
  },
  'mechanical/C-8006': {
    figure: 'machine-block', title: 'Machine foundation',
    labels: { p: 'p', u: 'a' },
    caption: 'The pressure p comes from the block, the soil on it and the machine. The acceleration a counts for hammers.',
  },
  'mechanical/C-8007': {
    figure: 'block-parts', title: 'Boxes and point masses',
    labels: { a: 'a', h2: 'h_2', xi: 'x_i', zi: 'z_i', mi: 'm_i', ri: 'ρ_i' },
    caption: 'All heights start at the bottom of the base. The circle with the cross is the centre of gravity.',
  },
  'mechanical/C-8008': {
    figure: 'two-orders', title: 'Vibration over time',
    labels: { u: 'u_m' },
    caption: 'The displacement u_m is the largest distance from the line at rest.',
  },
  'mechanical/C-8101': {
    figure: 'machine-block', title: 'Block under a vertical force',
    labels: { Fz: 'F_vz', Kz: 'K_z', m: 'm' },
    caption: 'The force acts through the centre of gravity and moves the block up and down.',
  },
  'mechanical/C-8102': {
    figure: 'block-twist', title: 'Plan of the block',
    labels: { M: 'M_ψ', F: 'F_vx', e: 'e_y', lx: 'l_x', ly: 'l_y', ux: 'u_h' },
    caption: 'The dashed line shows the block when it has turned. The red point is the point on top.',
  },
  'mechanical/C-8103': {
    figure: 'machine-block', title: 'Block under a horizontal force',
    labels: { Fx: 'F_vx', M: 'M_θ', h0: 'h_0', h1: 'h_1', h2: 'h_2', Kx: 'K_x', Kr: 'K_φ', u: 'u_xφ' },
    caption: 'The dot is the centre of gravity. The force acts above it, so the block slides and rocks.',
  },
  'mechanical/C-8104': {
    figure: 'two-orders', title: 'First and second order',
    labels: { u1: 'u_1', u2: 'u_2', u: 'u' },
    caption: 'The second order swings twice as fast. The red line is the sum.',
  },
  'mechanical/C-8106': {
    figure: 'two-machine-slab', title: 'Two machines on one slab',
    labels: { hd: 'h_d', L1: 'L_1', H0: 'H_0', u: 'u' },
    caption: 'The slab between the blocks must be thick, or each block moves on its own.',
  },
  'mechanical/C-8107': {
    figure: 'machine-block', title: 'Machine on its block',
    labels: { Fz: 'F_v', p: 'p', m: 'm_f' },
    caption: 'A heavy block below a small machine hardly moves.',
  },
  'mechanical/C-8108': {
    figure: 'block-size', title: 'Block with frame and bolt',
    labels: { am: 'a_m', c: 'c', a: 'a', h: 'h', la: 'l_a', cb: 'c_b', mm: 'm_m' },
    caption: 'The block is larger than the frame on all sides. The bolts set the least height.',
  },
  'mechanical/C-8109': {
    figure: 'machine-block', title: 'Machine on a concrete block',
    labels: { Fz: 'P_z', Fx: 'P_x', M: 'M_i', h1: 'h', h2: 'L', m: 'm', Kz: 'C_u' },
    caption: 'The dot is the centre of gravity. The springs stand for the soil.',
  },
  'mechanical/C-8110': {
    figure: 'machine-block', title: 'Crusher or pump on its block',
    labels: { Fx: 'P_o', m: 'm_f', p: 'p' },
    caption: 'The force P_o changes its direction with every turn of the machine.',
  },
  'mechanical/C-8111': {
    figure: 'machine-block', title: 'Footing on an elastic half-space',
    labels: { Kz: 'K_v', Kx: 'K_h', Kr: 'K_r', a: 'B', m: 'm' },
    caption: 'The theory puts the base on the surface of the soil. Soil beside the block is left out.',
  },
  'mechanical/C-8112': {
    figure: 'embedded-footing', title: 'Footing and its springs',
    labels: { B: 'B', D: 'D', d: 'd', Kz: 'K_z', Ky: 'K_y', Kr: 'K_rx', H: 'H', G: 'G' },
    caption: 'The springs do the work of the soil. The height d is the part of the sides that touches good soil.',
  },
  'mechanical/C-8115': {
    figure: 'frequency-bands', title: 'Bands of frequencies',
    labels: { f1: 'f_1', f2: 'f_2', fb: 'f_b', fa: 'f_a', fw: 'f_w' },
    caption: 'The machine works between f_1 and f_2. Natural frequencies should lie outside the light band.',
  },
  'mechanical/C-8116': {
    figure: 'run-up-curve', title: 'Vibration against speed',
    labels: { up: 'u_p', uh: 'u_h', np: 'n_p', n: 'n', u: 'u' },
    caption: 'The vibration has a peak at the speed n_p. Far above it, it tends to u_h.',
  },
  'mechanical/C-8201': {
    figure: 'turbine-frame', title: 'Machine on a concrete frame',
    labels: { G: 'G_gi', Fz: 'F_zi', Fx: 'F_x', Hc: 'H_c', bc: 'b_c', hs: 'h_s', ht: 'h_t', lt: 'l_t', Ls: 'L_s' },
    caption: 'The rotor rests on bearings. Its weight G_gi sets how heavy the frame must be.',
  },
  'mechanical/C-8202': {
    figure: 'force-by-speed', title: 'Force over the speed',
    labels: { Fg: 'F_gi', F0: 'F_01', n0: 'n_0', n: 'n' },
    caption: 'At half the speed the force is only a quarter. The band shows 0.75 to 1.25 times the full speed.',
  },
  'mechanical/C-8203': {
    figure: 'frame-two-mass', title: 'Cross frame and its model',
    labels: { lf: 'l_f', hp: 'h_p', m1: 'm_1', m2: 'm_2', K1: 'K_1', K2: 'K_2', g1: 'm_g1', g2: 'm_g2' },
    caption: 'The upper mass stands for the middle of the beam, the lower one for the tops of the columns.',
  },
  'mechanical/C-8204': {
    figure: 'turbine-frame', title: 'Loads that stand for the vibration',
    labels: { G: 'G_gi', Fz: 'F_zi', Fx: 'F_xj' },
    caption: 'These loads act in both directions, one direction at a time.',
  },
  'mechanical/C-8206': {
    figure: 'turbine-frame', title: 'Machine on a concrete frame',
    labels: { G: 'M_m', Fz: 'M_v', Fx: 'M_E' },
    caption: 'Each load bends the frame. The labels name the moment that comes from the weight of the machine, from the vibration and from an earthquake.',
  },
  'mechanical/C-8207': {
    figure: 'motor-frames', title: 'Slab on cross frames, from above',
    labels: { Fv: 'F_v', l0: 'l_0', lp: 'l_ψ', ld: 'l_d', ux: 'u_x', up: 'u_ψ' },
    caption: 'The motor pushes the slab sideways. The slab moves by u_x and turns by u_ψ.',
  },
  'mechanical/C-8208': {
    figure: 'turbine-forces', title: 'Turbine and generator on a deck',
    labels: { n: 'n', Fu: 'F_u', M: 'M_max', mr: 'm_r', fm: 'f_i' },
    caption: 'The turning rotor pushes up and down by F_u. A short circuit twists the generator by M_max.',
  },
  'mechanical/C-8209': {
    figure: 'turbine-frame-sizes', title: 'Sizes of a turbine frame',
    labels: { lg: 'l_g', hg: 'h_g', Hc: 'H_c', hc: 'h_c', tm: 't_m', Lm: 'L_m' },
    caption: 'The deck, the columns and the mat are thick, so that the frame stays stiff.',
  },
  'mechanical/C-8301': {
    figure: 'hammer-block', title: 'Forging hammer on its block',
    labels: { G0: 'G_0', H: 'H', G: 'G', uz: 'u_z', Kz: 'K_z', bh: 'b_h' },
    caption: 'The weight G holds everything that moves: block, anvil, frame and the soil on the base.',
  },
  'mechanical/C-8302': {
    figure: 'hammer-block', title: 'Anvil on its pad',
    labels: { G0: 'G_0', H: 'H', Gh: 'G_h', d0: 'd_u', h1: 'h_1' },
    caption: 'The brown layer between anvil and concrete is the pad.',
  },
  'mechanical/C-8303': {
    figure: 'drop-pit', title: 'Pit for a drop weight',
    labels: { G0: 'G_0', H: 'H', hf: 'h_f', Kz: 'K_z', uz: 'u_z' },
    caption: 'The ball breaks the scrap. The layer of iron below spreads the blow.',
  },
  'mechanical/C-8304': {
    figure: 'shock-pulse', title: 'Force and movement over time',
    labels: { t0: 't_0', em: 'η_max', P: 'P' },
    caption: 'The full line is the force. The dashed line is the movement, compared with the same force at rest.',
  },
  'mechanical/C-8305': {
    figure: 'two-mass-hammer', title: 'Anvil and block on springs',
    labels: { V: 'V_1', ma: 'm_a', mb: 'm_b', k1: 'k_1', k2: 'k_2', aa: 'a_a', ab: 'a_b' },
    caption: 'The upper springs stand for the pad, the lower ones for the soil.',
  },
  'mechanical/C-8306': {
    figure: 'press-block', title: 'Press on its block and the force of a blow',
    labels: { Pd: 'P_d', k: 'k', m: 'm', t1: 't_1', F: 'F_d', A: 'A_z' },
    caption: 'The curve shows the force of one blow. The soil acts like springs below the block.',
  },
  'mechanical/C-8307': {
    figure: 'machine-block', title: 'Press on its foundation',
    labels: { Fz: 'F_vz', Fx: 'F_vx', M: 'M_φ', h0: 'h_0', h1: 'h_1', h2: 'h_2', m: 'm', Kz: 'K_z', Kx: 'K_x', Kr: 'K_φ' },
    caption: 'The press pushes at the start. The ground below acts like springs.',
  },
  'mechanical/C-8401': {
    figure: 'crusher-walls', title: 'Crusher on walls',
    labels: { G: 'G_k', Fv: 'F_v', hw: 'h_w', tw: 't_w', ts: 't_s', tr: 't_r', lc: 'l_c', ls: 'l_s' },
    caption: 'The slab carries the machine, the walls carry the slab, and the raft spreads the load on the soil.',
  },
  'mechanical/C-8402': {
    figure: 'mill-foundation', title: 'Mill on its foundation',
    labels: { G: 'G_k', Px: 'P_x', hr: 'h_r', b: 'b', pmax: 'p_max', pmin: 'p_min' },
    caption: 'The balls gather on one side and push the drum sideways. The soil below that edge gets more pressure.',
  },
  'mechanical/C-8403': {
    figure: 'shaking-table', title: 'Table that shakes, on its block',
    labels: { Fv: 'F_v', a: 'a', h: 'h', G: 'G' },
    caption: 'The heavy block takes the push of the pistons and hardly moves.',
  },
  'mechanical/C-8404': {
    figure: 'machine-tool-block', title: 'Lathe on its block',
    labels: { Gm: 'G_m', L: 'L', h: 'h', t: 't', lb: 'l_b', p: 'p' },
    caption: 'The block is at least as long as the machine. A joint keeps it apart from the floor.',
  },
  'mechanical/C-8405': {
    figure: 'machine-block', title: 'Block of a pump or fan',
    labels: { Fz: 'F_v', a: 'a', m: 'm_f', p: 'p' },
    caption: 'The block spreads the load of the machine and holds it still by its mass.',
  },
  'mechanical/C-8501': {
    figure: 'ground-decay', title: 'Vibration in the ground',
    labels: { u0: 'u_0', ur: 'u_r', r: 'r', r0: 'r_0' },
    caption: 'The waves are drawn far too large.',
  },
  'mechanical/C-8502': {
    figure: 'inertia-block', title: 'Machine, block and springs',
    labels: { F: 'F_0', m: 'm_m', mb: 'm_i', ks: 'k_s', ds: 'δ_s', A: 'A', FT: 'F_T' },
    caption: 'The springs shorten by δ_s under the weight. Only a small part of the force reaches the floor.',
  },
  'mechanical/C-8503': {
    figure: 'wave-trench', title: 'Trench between a machine and a house',
    labels: { H: 'H', L: 'L', f: 'f', vs: 'v_s' },
    caption: 'The waves run near the surface. A deep trench stops most of them.',
  },
  'mechanical/C-8504': {
    figure: 'pile-vibration', title: 'Hammer, pile and a house',
    labels: { We: 'W_e', x: 'x', y: 'y', r: 'r', v: 'v_res', Smax: 'S_max' },
    caption: 'The shaking at the house depends on the distance r to the tip of the pile. Sand close to the pile sinks.',
  },
  'mechanical/C-8603': {
    figure: 'exchanger-piers', title: 'Pulling the tube bundle',
    labels: { F: 'F_bk', G: 'G', L: 'L', hc: 'h_c', H: 'H', N1: 'N_f1', N2: 'N_s1' },
    caption: 'The pull acts at the axis of the exchanger, above the piers. So it presses one pier down and lifts the other.',
  },
  'mechanical/C-8604': {
    figure: 'footing-forces', title: 'Loads on the footing',
    labels: { N: 'G_k', Q: 'V_W', M: 'M_W', b: 'b_u', h: 'd' },
    caption: 'Wind pushes the rack from both sides. The weight changes between operation, shutdown and test.',
  },
  'mechanical/C-8606': {
    figure: 'leg-on-slab', title: 'Leg on a ground slab',
    labels: { P: 'P', a: 'd_p', h: 'h', ks: 'k_s', s: 's', m: 'm_d' },
    caption: 'The slab bends most below the leg, with tension at the bottom.',
  },
  'mechanical/C-8701': {
    figure: 'bolt-pockets', title: 'Bolt in a pocket and bolt cast in',
    labels: { d: 'd', l: 'l_min', cp: 'c_min', tp: 't_min', ap: 'a_p', h: 'h_min' },
    caption: 'Left: a bolt in a pocket that is filled later. Right: a bolt cast into the concrete.',
  },
  'mechanical/C-8703': {
    figure: 'anchor-plate', title: 'Plate with rows of anchors',
    labels: { N: 'N', M: 'M', Nh: 'N_h', C: 'C', y: 'y_i' },
    caption: 'The moment adds pull on one side. On the other side the plate can press on the concrete.',
  },
  'mechanical/C-8704': {
    figure: 'anchor-cone', title: 'Cone below the anchors',
    labels: { N: 'N_g', hef: 'h_ef', s: 's_1', c: 'c_1', h: 'h' },
    caption: 'The dashed lines are the cracks of the cone. Near an edge the cone is smaller.',
  },
  'mechanical/C-8705': {
    figure: 'anchor-edge', title: 'Wedge at the edge',
    labels: { V: 'V_g', c1: 'c_1', s2: 's_2', al: 'α_V' },
    caption: 'Seen from above. The wedge breaks towards the edge at the distance c_1.',
  },
  'mechanical/C-8706': {
    figure: 'glued-bar', title: 'Bar in its hole',
    labels: { N: 'N_Rd', ld: 'l_req', d: 'd', D: 'D', c: 'c', h: 'h_min' },
    caption: 'The adhesive fills the green room between bar and concrete.',
  },
  'mechanical/C-8707': {
    figure: 'anchor-cone', title: 'Cone of concrete below an anchor',
    labels: { N: 'N_h' },
    caption: 'The steel must stretch before a cone of concrete breaks out.',
  },
  'mechanical/C-8708': {
    figure: 'bolt-pockets', title: 'Grout below a base plate',
    labels: { d: 'd', ap: 'a_p', hp: 'h_p', tg: 't_g', B: 'L', F: 'F_l', c2: 'c' },
    caption: 'The grout is green. It fills the gap below the plate and the pockets.',
  },
  'mechanical/C-8709': {
    figure: 'anchor-pockets', title: 'Pockets for a bolt and for a steel key',
    labels: { N: 'N', a: 'a', h: 'h', Av: 'A_v', At: 'A_t', V: 'V', hk: 'h_k', tg: 't_g', dh: 'd_h', Th: 'T_h' },
    caption: 'The blue bars take the load after the grout has passed it to the concrete.',
  },
  'mechanical/C-9002': {
    figure: 'leg-piers', title: 'Piers below the legs of a tower',
    labels: { N1: 'N_1', H1: 'H_1', N2: 'N_2', H2: 'H_2', h: 'h', l: 'l', t: 't', M1: 'M_1', M2: 'M_2' },
    caption: 'The beam holds the tops of the piers together, so their feet bend less.',
  },
  'mechanical/C-9004': {
    figure: 'tower-surface-base', title: 'Mast on a base above the ground',
    labels: { Ph: 'P_h', N: 'N', M: 'M', G: 'G', h: 'h', b: 'b', pmax: 'p_max', open: 'r_o' },
    caption: 'The wind pushes the mast. The soil presses more on one side, and the other edge may lift.',
  },
  'mechanical/C-9005': {
    figure: 'chimney-footing', title: 'Foundation of a chimney',
    labels: { N: 'N_k', M: 'M_k', h: 'h_min', b1: 'b_1', b2: 'b_2', r1: 'r_1', pmax: 'p_kmax' },
    caption: 'The steps must be steep enough, since plain concrete cannot bend.',
  },
  'mechanical/C-9007': {
    figure: 'turbine-base', title: 'Foundation of a wind turbine',
    labels: { M: 'M', R: 'R', phi: 'φ', G: 'G', H: 'H' },
    caption: 'The dashed line shows the tilt of the base, drawn much too large.',
  },
  'mechanical/C-9008': {
    figure: 'tower-ring', title: 'Cooling tower on a ring',
    labels: { q0: 'q_0', H: 'H', t0: 't_0', rs: 'r_s', r1: 'r_1', r2: 'r_2', p: 'p_max', th: 'θ_0' },
    caption: 'The wind presses the right side of the ring down. Below is the ring from above. It may lift off only inside the angle θ_0.',
  },
  'mechanical/C-9009': {
    figure: 'crane-base', title: 'Crane on its foundation',
    labels: { F: 'F_k', V: 'F_vk', M: 'M_k', G: 'G_k', b: 'b', h: 'h', bm: 'b_m', pmax: 'p_kmax' },
    caption: 'The moment of the crane makes the soil press more on one side.',
  },
  'mechanical/C-9010': {
    figure: 'crane-piles', title: 'Tower crane on piles',
    labels: { F: 'F_k', V: 'F_vk', M: 'M_k', h: 'h', bm: 'b_m', G: 'G_k', N: 'N_kmax', Nt: 'N_kmin' },
    caption: 'With the arm along the diagonal, one corner pile is pressed most and the opposite one least.',
  },
  'mechanical/C-9011': {
    figure: 'antenna-tower-legs', title: 'Mast on separate footings',
    labels: { H: 'H', a: 'a', B: 'B', D: 'D', t: 't', Pc: 'P_c', Pt: 'P_t', H1: 'H_1' },
    caption: 'One leg is pulled up and the other is pressed down. The soil between the dashed lines helps to hold the pulled footing.',
  },
  'mechanical/C-9101': {
    figure: 'shear-uplift', title: 'Belled footing in firm soil',
    labels: { F: 'F', H: 'H', d: 'd', ht: 'h_t', Gf: 'G_f', Ve: 'V_e' },
    caption: 'The soil breaks along the dashed curves. Its strength there holds the footing down.',
  },
  'mechanical/C-9102': {
    figure: 'tower-pier', title: 'Pier below a tower leg',
    labels: { P: 'P_u', H: 'H_x', h: 'h', bx: 'b_x', by: 'b_y', db: 'd_b', dc: 'd_c', Ld: 'L_d' },
    caption: 'The leg can also pull up. The bars go down into the pad, and the blue lines around them are the stirrups.',
  },
  'mechanical/C-9104': {
    figure: 'solar-support', title: 'Solar panels on a pile and on a block',
    labels: { T: 'T_k', H: 'H_k', zH: 'z_H', d: 'd', l0: 'l_0', L: 'L', b: 'b', G: 'G_k', qs: 'q_sik' },
    caption: 'The soil near the ground is loose and does not hold the pile. The block holds by its weight.',
  },
  'mechanical/C-9106': {
    figure: 'thrust-block', title: 'Block at the end of a pipe',
    labels: { T: 'T', zT: 'z_T', U: 'U', L: 'L', h: 'h', d: 'd', W: 'W_c', Ea: 'E_a', Ep: 'E_p' },
    caption: 'The thrust T pushes the block to the right. Friction below and the soil in front hold it.',
  },
  'mechanical/C-9201': {
    figure: 'ground-wetting', title: 'Loess that gets wet below a footing',
    labels: { d: 'd_b', hi: 'h_i', zs: 'z_s', ds: 'Δ_s' },
    caption: 'Water seeps in, the grains lose their hold, and the ground sinks by Δ_s.',
  },
  'mechanical/C-9202': {
    figure: 'treated-depth', title: 'Treated ground below a house',
    labels: { tz: 't_z', af: 'a_f', zs: 'z_s', b: 'b' },
    caption: 'The dashed block is treated. It must reach the distance a_f beyond the outer foundations.',
  },
  'mechanical/C-9203': {
    figure: 'footing-depth', title: 'Footing on loess',
    labels: { b: 'b', d: 'd', gm: 'γ_m', g: 'γ', fa: 'f_a' },
    caption: 'Soil above the base helps to hold the soil below it.',
  },
  'mechanical/C-9204': {
    figure: 'ground-wetting', title: 'Clay that swells and shrinks',
    labels: { d: 'd', hi: 'h_i', ds: 's_c' },
    caption: 'The ground moves down by s_c when it dries. It moves up when it takes in water.',
  },
  'mechanical/C-9205': {
    figure: 'slope-footing-depth', title: 'Footing near a slope',
    labels: { d: 'd_min', lp: 'l_p', da: 'd_a', be: 'β' },
    caption: 'The weather changes the soil down to the dashed line at the depth d_a.',
  },
  'mechanical/C-9206': {
    figure: 'thaw-footing', title: 'Footing above frozen ground',
    labels: { p0: 'p_0', b: 'b', h: 'h', zd: 'z_d', dm: 'd_min', S: 'S' },
    caption: 'The blue ground is frozen. Below a warm building it thaws in layers and the footing sinks.',
  },
  'mechanical/C-9207': {
    figure: 'vented-footing', title: 'House above a cold space',
    labels: { F: 'F_k', M: 'M_k', v: 'v', hb: 'h_b', L: 'L', fca: 'f_ca', pmax: 'p_max', pmin: 'p_min' },
    caption: 'Wind through the openings keeps the ground cold. The frozen soil grips the sides of the footing and takes part of the moment.',
  },
  'mechanical/C-9208': {
    figure: 'fill-layers', title: 'Fill in layers',
    labels: { lc: 'λ_c', ld: 'ρ_dc' },
    caption: 'Every layer is rolled and tested before the next one is placed.',
  },
  'mechanical/C-9209': {
    figure: 'cave-below-footing', title: 'Footing above a cave',
    labels: { b: 'b', hs: 'h_s', hr: 'h_r', lc: 'l_c', qr: 'q_r', pk: 'p_k', ak: 'f_ak' },
    caption: 'The rock above the cave works like a beam. Loose soil often fills a part of the cave.',
  },
  'mechanical/C-9301': {
    figure: 'soil-cushion', title: 'Cushion below a footing',
    labels: { b: 'b', z: 'z', b1: 'b_1', th: 'θ', p: 'p_k', pz: 'p_z' },
    caption: 'The load spreads at the angle θ. The cushion must be at least b_1 wide at its bottom.',
  },
  'mechanical/C-9302': {
    figure: 'column-pattern', title: 'Columns in triangles',
    labels: { s: 's', d: 'd', de: 'd_e' },
    caption: 'The dashed circle has the same area as the soil that one column serves.',
  },
  'mechanical/C-9303': {
    figure: 'treated-ground', title: 'Columns in layers of soil',
    labels: { d: 'd', qs: 'q_si', qp: 'q_p', Lp: 'L_p' },
    caption: 'The soil holds the column along its shaft and at its tip.',
  },
  'mechanical/C-9304': {
    figure: 'treated-ground', title: 'Base on columns',
    labels: { p: 'p_0', Lp: 'h_c' },
    caption: 'Down to the depth h_c the soil counts as stiffer. Below it the soil is as before.',
  },
  'mechanical/C-9305': {
    figure: 'treated-ground', title: 'Raft on lean concrete columns',
    labels: { p: 'p_k', s: 's', d: 'd', qs: 'q_si', qp: 'q_p', Lp: 'L_p' },
    caption: 'The thin cushion between raft and columns shares the load between columns and soil.',
  },
  'mechanical/C-9306': {
    figure: 'treated-ground', title: 'Base on soil cement columns',
    labels: { p: 'p_k', s: 's', d: 'd', qs: 'q_si', qp: 'q_p', Lp: 'L_p' },
    caption: 'A thin cushion lies between the base and the columns, so the soil between them carries a share of the load.',
  },
  'mechanical/C-9307': {
    figure: 'column-pattern', title: 'Columns in triangles',
    labels: { s: 's_u', d: 'd' },
    caption: 'Each column pushes the sand around it together. The dashed circle shows the soil that belongs to one column.',
  },
  'mechanical/C-9308': {
    figure: 'column-pattern', title: 'Columns in triangles',
    labels: { s: 's_u', d: 'd', de: 'A_e' },
    caption: 'Each column makes the soil in its dashed circle denser.',
  },
  'mechanical/C-9309': {
    figure: 'two-columns', title: 'Two kinds of columns on a grid',
    labels: { d1: 'd_1', d2: 'd_2', s1: 's_1', s2: 's_2' },
    caption: 'The two kinds take turns. The soil between them carries a share too.',
  },
  'mechanical/C-9311': {
    figure: 'preload-fill', title: 'Bank of fill on soft clay',
    labels: { dp: 'Δ σ_z', sf: 's_f', H: 'h_i', tau: 'τ_ft' },
    caption: 'The thick brown lines are drains. They let the water out faster, so the bank can go sooner.',
  },
  'mechanical/C-9312': {
    figure: 'drop-hammer', title: 'Falling weight on the ground',
    labels: { M: 'M', h: 'h', D: 'D', s: 's_l', z: 'z_1' },
    caption: 'The points of the first pass are 2.5 to 3.5 diameters apart. The next pass fills the gaps.',
  },
  'mechanical/C-9313': {
    figure: 'grout-hole', title: 'Hole for lye',
    labels: { l: 'l', r: 'r', h: 'h', V: 'V' },
    caption: 'The liquid leaves the hole along the length l and spreads as far as r.',
  },
  'mechanical/C-9314': {
    figure: 'stone-column-bulge', title: 'Stone columns in soft clay',
    labels: { D: 'D', S: 'S', sv: 'σ_v', qs: 'q_g' },
    caption: 'The loaded column bulges near its top. The clay around it holds it back.',
  },
  'mechanical/C-9401': {
    figure: 'gravity-wall', title: 'Wall and earth pressure',
    labels: { G: 'G_w', Ea: 'E_a', z: 'z', h: 'h', b: 'b', bt: 'b_t', x0: 'x_G', al: 'α_b', a0: 'α_0' },
    caption: 'The wall would tip about the red dot. The base may fall towards the soil.',
  },
  'mechanical/C-9404': {
    figure: 'cantilever-wall', title: 'Cantilever wall with sloping ground',
    labels: { Hs: 'H_s', t1: 't_1', Db: 'D_b', Lt: 'L_t', Lh: 'L_h', be: 'β', Pa: 'P_a', W: 'W', H: 'H', qmax: 'q_max', qmin: 'q_min' },
    caption: 'The soil between stem and dashed line counts as part of the wall.',
  },
  'mechanical/C-9405': {
    figure: 'quake-wall', title: 'Wall in an earthquake',
    labels: { W: 'W', Fh: 'F_h', Ed: 'E_d', zE: 'z_E', H: 'H', B: 'B', yW: 'y_W' },
    caption: 'The force F_h comes from the mass of the wall. The force E_d comes from the soil.',
  },
  'mechanical/C-9406': {
    figure: 'hillside-wall', title: 'Stone wall on a hillside',
    labels: { H: 'H', B: 'B', bt: 'b_t', Pa: 'P_a', W: 'W', U: 'U', Pw: 'P_w', q: 'q' },
    caption: 'The soil pushes by P_a and the water by P_w. The dip of the base makes it harder to slide.',
  },
  'mechanical/C-9407': {
    figure: 'wall-point-load', title: 'Load behind a wall',
    labels: { Q: 'Q_l', x: 'x_l', z: 'z', H: 'H', p: 'p_h', zh: 'z_h' },
    caption: 'The red shape is the pressure on the wall. Its middle lies at the height z_h.',
  },
  'mechanical/C-9408': {
    figure: 'water-behind-wall', title: 'Water behind a wall',
    labels: { H: 'H', hw: 'h_w', hf: 'h_f', B: 'B', q: 'q', p2: 'p_2', u1: 'u_1', u2: 'u_2', Ea: 'E_a', Ew: 'E_w', U: 'U' },
    caption: 'The red shape is the push of the soil and the blue shape is the push of the water. Water also lifts the base.',
  },
  'mechanical/C-9501': {
    figure: 'growth-curve', title: 'Temperature rise over time',
    labels: { y: 'T_t', ym: 'T_max', t: 't' },
    caption: 'Most of the heat comes in the first days. The rise then gets close to T_max.',
  },
  'mechanical/C-9502': {
    figure: 'growth-curve', title: 'Modulus over time',
    labels: { y: 'E_t', ym: 'E_0', t: 't' },
    caption: 'Young concrete is soft. After four weeks the modulus is close to its end value.',
  },
  'mechanical/C-9504': {
    figure: 'mass-block', title: 'Temperatures in a thick block',
    labels: { Tm: 'T_mi', Tb: 'T_bi', Td: 'T_di', L: 'L', h: 'H', Cx: 'C_x' },
    caption: 'The red line shows the temperature over the height. The ground holds the block when it shortens.',
  },
  'mechanical/C-9505': {
    figure: 'growth-curve', title: 'Strength over time',
    labels: { y: 'f_t', ym: 'f_tk', t: 't', s: 'σ_z' },
    caption: 'The green line is a stress. It must stay below the red curve with a margin.',
  },
  'mechanical/C-9506': {
    figure: 'mass-block', title: 'Concrete below insulation',
    labels: { h: 'h', de: 'δ' },
    caption: 'Heat leaves through the cover on top. A thicker cover keeps the surface warm.',
  },
  'mechanical/C-9507': {
    figure: 'pump-trucks', title: 'Trucks, pump and foundation',
    labels: { V: 'V', Q: 'Q_1', L: 'L', N: 'N', Vc: 'V_c' },
    caption: 'L is the way to the site and back. N trucks keep one pump busy.',
  },
  'mechanical/C-9508': {
    figure: 'sloped-pour', title: 'Layers on a slope',
    labels: { Q: 'Q', t: 't', H: 'H', L: 'L' },
    caption: 'The new layer in blue must cover the old one before the old one sets.',
  },
  'mechanical/C-9509': {
    figure: 'footing-pit', title: 'Foundation in its pit',
    labels: { a: 'a_i', h: 'h_i', d: 'd', c: 'c', k: 'k', tb: 't_b', at: 'a_t', Vf: 'V_f' },
    caption: 'The slope k is horizontal over vertical. The room V_f is filled again.',
  },
  'mechanical/C-9510': {
    figure: 'benched-pit', title: 'Pit with slopes and a bench',
    labels: { at: 'a_t', a0: 'a_0', c: 'c', H: 'H', z: 'z_i', e: 'e_i', k: 'k_i', Vf: 'V_f' },
    caption: 'Each stage has its own depth and slope. A bench lies between two stages.',
  },
  'mechanical/C-9511': {
    figure: 'pit-wells', title: 'Wells beside a pit',
    labels: { Ha: 'H_a', sd: 's_d', l: 'l', r0: 'r_0', Q: 'Q' },
    caption: 'The wells pull the water level down below the bottom of the pit.',
  },
  'mechanical/C-9512': {
    figure: 'excavation-base', title: 'Base of an excavation',
    labels: { h: 'h', ld: 'l_d', D: 'D', hw: 'h_w', q0: 'q_0', c: 'c' },
    caption: 'The red line shows how the base would rise. The blue ground holds water under pressure.',
  },
  'mechanical/C-9601': {
    figure: 'enlarged-footing', title: 'Footing with new strips',
    labels: { F: 'F_k', M: 'M_k', l0: 'l_0', a1: 'a_1', a2: 'a_2', l: 'l', hc: 'h_c', pmax: 'p_kmax' },
    caption: 'The blue strips are new. A wider strip on the pressed side makes the pressure even.',
  },
  'mechanical/C-9602': {
    figure: 'settlement-layers', title: 'Layers below the footing',
    labels: { p: 'Δ p', b: 'b', dz: 'h_i' },
    caption: 'The added pressure gets smaller with the depth. Each layer gives its part of the settlement.',
  },
  'mechanical/C-9603': {
    figure: 'pressed-pile', title: 'Pile pressed through an old footing',
    labels: { P: 'P_p', W: 'W', Ta: 'T_a', d: 'd', ls: 'l_s', h: 'h' },
    caption: 'The anchors hold the press down. The weight W of the building must be larger than the force P_p.',
  },
  'mechanical/C-9604': {
    figure: 'needle-beam', title: 'Beam through a wall',
    labels: { q: 'q', t: 't', a: 'a', b: 'b', R1: 'R_1', R2: 'R_2' },
    caption: 'The beam takes the load of the wall and hands it to the two supports.',
  },
  'mechanical/C-9605': {
    figure: 'tilted-building', title: 'Building that leans',
    labels: { Hg: 'H_g', B: 'B', u0: 'u_0', sm: 's_m' },
    caption: 'The high side goes down by s_m, or the low side goes up by the same amount.',
  },
  'mechanical/C-9606': {
    figure: 'thickened-footing', title: 'New concrete on an old footing',
    labels: { V: 'V', h0: 'h_0', d: 'd', s: 's' },
    caption: 'The joint must carry shear, or the two parts slide on each other. Dowels hold them together.',
  },
  'mechanical/C-9607': {
    figure: 'growing-building-piles', title: 'Piles pressed in while the building grows',
    labels: { F: 'F_1', G: 'G', Ps: 'P_s', Pp: 'P_p', lp: 'l_p' },
    caption: 'The dashed floors come later. The soil carries the load first, and then the piles take a part.',
  },
  'mechanical/T-1001': {
    figure: 'tank-level', title: 'Levels in a storage tank',
    labels: { D: 'D', H: 'H', hn: 'h_n', ho: 'h_o', hmin: 'h_min' },
    caption: 'The working volume lies between the lowest level and the normal fill level. The height above it is kept free as a guard against overfilling.',
  },
  'mechanical/T-1002': {
    figure: 'tank-alarms', title: 'Levels above each other',
    labels: { D: 'D', Ho: 'H_o', Hhh: 'H_hh', Hh: 'H_h', Hn: 'H_n', Hl: 'H_l', Q: 'Q' },
    caption: 'Each step gives the time for one action before the tank runs over.',
  },
  'mechanical/T-1003': {
    figure: 'tank-volume', title: 'What counts for the volume',
    labels: { D: 'D', h: 'h', v1: 'v_1', Vb: 'V_b', mr: 'm_r' },
    caption: 'The sloped bottom and the floating roof take volume away. The full shell bulges a little, drawn much too large.',
  },
  'mechanical/T-1004': {
    figure: 'tank-shapes', title: 'Cone, dome and single slope',
    labels: { D: 'D', h: 'h', th: 'θ', R: 'R', V: 'V' },
    caption: 'The rise h and the edge angle give the same shape; either one is enough. The same shapes count for roofs and for bottoms.',
  },
  'mechanical/T-1005': {
    figure: 'tank-plates', title: 'Shell rolled out flat',
    labels: { U: 'U', Hs: 'H_s', wp: 'w_p', lp: 'l_p', lc: 'l_c', hn: 'h_n' },
    caption: 'The red plates close each course. The vertical welds are shifted from course to course.',
  },
  'mechanical/T-1006': {
    figure: 'tank-courses', title: 'Parts that make up the mass',
    labels: { D: 'D', HL: 'H', W: 'W_i', t: 't_i', tb: 't_b', tr: 't_r', th: 'θ' },
    caption: 'Plate thickness is drawn much too large. Each course has its own height and thickness.',
  },
  'mechanical/T-1007': {
    figure: 'tank-proportions', title: 'A wide and a high tank of the same volume',
    labels: { D: 'D', H: 'H', t1: 't_1', mb: 'm_b', mr: 'm_r' },
    caption: 'Wide tanks need much bottom and roof, high tanks a thick shell. The dashed tank holds the same volume.',
  },
  'mechanical/T-1101': {
    figure: 'tank-stress', title: 'Allowable stresses on the curve of the steel',
    labels: { Fy: 'F_y', Fu: 'F_u', Sd: 'S_d', St: 'S_t' },
    caption: 'The water test may use a little more of the strength than the product.',
  },
  'mechanical/T-1202': {
    figure: 'tank-roof-loads', title: 'Loads on the roof',
    labels: { X: 'S_b', W: 'W_u', Pi: 'P_i', Pe: 'P_e', DL: 'D_L', V: 'V' },
    caption: 'Snow, weight and vacuum press the roof down. Wind and gas pressure lift it.',
  },
  'mechanical/T-2001': {
    figure: 'tank-courses', title: 'One course of the shell',
    labels: { D: 'D', HL: 'H_L', z: 'z', H: 'H', t: 't_n' },
    caption: 'Plate thickness is drawn much too large. The liquid above the lower edge of the red course decides its thickness.',
  },
  'mechanical/T-2003': {
    figure: 'tank-courses', title: 'Plates with a smallest thickness',
    labels: { D: 'D', t1: 't_1', t: 't_s', tb: 't_b', tr: 't_r' },
    caption: 'Plate thickness is drawn much too large. The upper courses, the bottom course, the bottom and the roof each have a smallest thickness.',
  },
  'mechanical/T-2004': {
    figure: 'tank-courses', title: 'One course of a small tank',
    labels: { D: 'D', HL: 'H_L', z: 'z', H: 'H', t: 't_n' },
    caption: 'Plate thickness is drawn much too large. The liquid above the lower edge of the red course decides its thickness.',
  },
  'mechanical/T-2005': {
    figure: 'tank-lift', title: 'Tank on the crane',
    labels: { D: 'D', H: 'H', P: 'P_L', tn: 't_n' },
    caption: 'The lifting lugs sit in pairs at the top of the tank. The slings pull straight up with a spreader beam.',
  },
  'mechanical/T-2006': {
    figure: 'tank-pressure', title: 'Gas above the liquid',
    labels: { P: 'P', D: 'D', H: 'H_L', dH: 'Δ H', t: 't_n' },
    caption: 'The gas pressure counts like a liquid that stands higher by ΔH.',
  },
  'mechanical/T-2007': {
    figure: 'tank-courses', title: 'Bottom course of a hot tank',
    labels: { D: 'D', HL: 'H', t1: 't_req' },
    caption: 'Plate thickness is drawn much too large. The bottom course carries the whole height of liquid at the design temperature.',
  },
  'mechanical/T-2008': {
    figure: 'tank-courses', title: 'One course of a stainless shell',
    labels: { D: 'D', HL: 'H_L', z: 'h_c', t: 't_n' },
    caption: 'Plate thickness is drawn much too large. The liquid above the lower edge of the red course decides its thickness.',
  },
  'mechanical/T-2009': {
    figure: 'tank-courses', title: 'Shell filled with test water',
    labels: { D: 'D', HL: 'H_t', W: 'W_i', t: 't_i' },
    caption: 'Plate thickness is drawn much too large. Every course is checked 0.3 m above its lower edge.',
  },
  'mechanical/T-2010': {
    figure: 'tank-courses', title: 'Shell that limits the liquid level',
    labels: { D: 'D', HL: 'H_max', W: 'W_i', t: 't_i' },
    caption: 'Plate thickness is drawn much too large. Every course allows a certain level; the lowest of these levels counts.',
  },
  'mechanical/T-2107': {
    figure: 'tank-shell-load', title: 'Pressure and movement of the wall',
    labels: { D: 'D', H: 'H', z: 'z', p: 'p', w: 'w' },
    caption: 'The movement of the wall, drawn dashed, is much too large here. Near the bottom the plate holds the wall back.',
  },
  'mechanical/T-2201': {
    figure: 'tank-opening', title: 'Nozzle in a tank shell',
    labels: { Dh: 'D_h', Wp: 'W_p', t: 't', Tp: 'T_p', tn: 't_n', lo: 'l_o', li: 'l_i' },
    caption: 'Section on the vertical line through the nozzle. The red metal replaces what was cut out. Thicknesses are drawn much too large.',
  },
  'mechanical/T-2203': {
    figure: 'tank-opening-gaps', title: 'Openings between the welds',
    labels: { A: 'A', B: 'B', C: 'C', E: 'E' },
    caption: 'View of a course with a reinforced opening and a second one. Heavy lines are the welds of the shell.',
  },
  'mechanical/T-2204': {
    figure: 'tank-holding-time', title: 'Furnace temperature and time',
    labels: { T: 'θ', tau: 'τ_25' },
    caption: 'Hours for each 25 mm of plate. A cooler furnace needs much more time.',
  },
  'mechanical/T-2207': {
    figure: 'tank-nozzle-move', title: 'Nozzle on a full tank',
    labels: { L: 'L', H: 'H', W: 'W', th: 'θ', F: 'F_R', M: 'M_L' },
    caption: 'The dashed line is the wall of the full tank, with the bulge drawn much too large. The bottom holds the wall back.',
  },
  'mechanical/T-3001': {
    figure: 'tank-bottom-edge', title: 'Edge of the tank bottom',
    labels: { L: 'L', Li: 'L_i', a: 'a', ts: 't_s', tb: 't_b', H: 'H' },
    caption: 'The ring of thicker plate reaches from the outside edge to under the thin bottom plates. Plate thickness is drawn much too large.',
  },
  'mechanical/T-3006': {
    figure: 'tank-bottom-plates', title: 'Plates of the bottom from above',
    labels: { D: 'D', wp: 'w_p', lp: 'l_p', c: 'c' },
    caption: 'Strips lie side by side, symmetric to the middle. The plates at the edge are cut to the circle. The laps are drawn much too wide.',
  },
  'mechanical/T-3008': {
    figure: 'tank-hot-corner', title: 'Corner between shell and bottom',
    labels: { t: 't', tb: 't_b', H: 'H', T: 'T' },
    caption: 'The hot shell moves outwards and the bottom holds it back. The movement is drawn much too large.',
  },
  'mechanical/T-3101': {
    figure: 'tank-ringwall', title: 'Section through the ringwall',
    labels: { w: 'w', b: 'b', hw: 'h_w', H: 'H', Fs: 'F_s', pw: 'p_w', pf: 'p_f' },
    caption: 'The fill inside the ring pushes the wall outwards. The hoop bars are drawn as dots.',
  },
  'mechanical/T-3102': {
    figure: 'tank-ringwall', title: 'Pressure on the ground',
    labels: { w: 'w', b: 'b', hw: 'h_w', H: 'H', pw: 'p_max', pf: 'p_f' },
    caption: 'The ground carries the wall and the fill side by side. The moment of the wind adds pressure on one side of the tank.',
  },
  'mechanical/T-3103': {
    figure: 'tank-level-survey', title: 'Heights around the tank',
    labels: { d1: 'Δ_1', d2: 'Δ_2', zm: 'z_m', sp: 's_p' },
    caption: 'The heights are drawn much too large. The band is the limit around the average height.',
  },
  'mechanical/T-3104': {
    figure: 'tank-water-test', title: 'Filling the tank with water',
    labels: { D: 'D', Ht: 'H_t', Hs: 'H_s', hn: 'h_n', Q: 'Q', sn: 's_n', ds: 'Δ s' },
    caption: 'Left the tank with the test water, right the points around the shell where the settlement is measured.',
  },
  'mechanical/T-3107': {
    figure: 'tank-footing', title: 'Ringwall with a footing',
    labels: { b: 'b', hw: 'h_w', bf: 'b_f', hf: 'h_f', hs: 'h_s', u: 'u', Wf: 'W_f' },
    caption: 'The anchor pulls the wall up. Concrete and the soil on the footing hold it down.',
  },
  'mechanical/T-4001': {
    figure: 'tank-roof', title: 'Cone roof under load',
    labels: { D: 'D', th: 'θ', h: 'h', t: 't_n', T: 'T', U: 'U' },
    caption: 'T acts on the whole roof. U is the load with snow on one part of the roof only.',
  },
  'mechanical/T-4002': {
    figure: 'tank-roof', title: 'Dome roof under load',
    labels: { D: 'D', h: 'h', t: 't_n', T: 'T', U: 'U', r: 'r_r' },
    caption: 'T acts on the whole roof. U is the load with snow on one part of the roof only.',
  },
  'mechanical/T-4003': {
    figure: 'tank-roof-joint', title: 'Parts that carry the ring force',
    labels: { th: 'θ', wh: 'w_h', wc: 'w_c', tc: 't_c', thk: 't_h', Le: 'L_e', Lv: 'L_v', ta: 't_a', P: 'P_i' },
    caption: 'The hatched strips of roof plate and shell and the angle work together as one ring. Plates are drawn too thick.',
  },
  'mechanical/T-4005': {
    figure: 'tank-roof-joint', title: 'Joint that has to tear first',
    labels: { th: 'θ', z: 'z_w', A: 'A', P: 'P_L' },
    caption: 'The small weld on the top side is the weak link. The hatched area may not be too large. Plates are drawn too thick.',
  },
  'mechanical/T-4006': {
    figure: 'tank-pressure', title: 'Pressure against roof and weight',
    labels: { P: 'P_i', D: 'D', Ws: 'D_LS', Wr: 'D_LR' },
    caption: 'The gas pushes the roof up. The edge ring and the weight of shell and roof limit the pressure.',
  },
  'mechanical/T-4007': {
    figure: 'tank-pressure', title: 'Uplift and counterweight',
    labels: { P: 'P', D: 'D', Ws: 'W_s', Wr: 'W_r', WC: 'W_C' },
    caption: 'If the pressure is stronger than the weight of shell and roof, anchors have to hold the tank to its foundation.',
  },
  'mechanical/T-4101': {
    figure: 'tank-rafters', title: 'Roof plate on its rafters',
    labels: { b: 'b', D: 'D', th: 't_h', p: 'p' },
    caption: 'Rafters run from the shell to a ring of girders. The plate spans between them.',
  },
  'mechanical/T-4102': {
    figure: 'tank-rafter-load', title: 'One rafter and its load',
    labels: { r1: 'r_1', r2: 'r_2', b: 'b', R1: 'R_1', R2: 'R_2', M: 'M' },
    caption: 'Left the strip of roof that one rafter carries. Right the load on it, which grows towards the shell, and the bending moment.',
  },
  'mechanical/T-4103': {
    figure: 'tank-girder-ring', title: 'Ring of girders on columns',
    labels: { Rg: 'R_g', l: 'l', Ro: 'R_o', P: 'P', M: 'M' },
    caption: 'Left the girders from above, right one girder with the rafters that rest on it.',
  },
  'mechanical/T-4104': {
    figure: 'tank-roof-column', title: 'Column under the roof',
    labels: { L: 'L', Pr: 'P_r', P: 'P', Ab: 'A_b' },
    caption: 'The dashed line shows how the column buckles. The base spreads the load on the ground.',
  },
  'mechanical/T-4201': {
    figure: 'tank-floating-roof', title: 'Pontoon roof',
    labels: { D: 'D', Dr: 'D_r', w: 'w', hr: 'h_r', hd: 'h_d', d: 'd_n' },
    caption: 'The ring of pontoons carries the thin deck in the middle. Heights are drawn much too large.',
  },
  'mechanical/T-4202': {
    figure: 'tank-floating-roof', title: 'Double-deck roof',
    labels: { D: 'D', Dr: 'D_r', w: 'w', hr: 'h_r', d: 'd_n', two: 'm_r' },
    caption: 'Two decks with compartments between them over the full area. Heights are drawn much too large.',
  },
  'mechanical/T-4206': {
    figure: 'tank-roof-drain', title: 'Drain of a floating roof',
    labels: { D: 'D', i: 'i_r', h: 'h', d: 'd_i', v: 'v' },
    caption: 'Rain runs to the sump and through a jointed pipe inside the liquid to a valve at the shell.',
  },
  'mechanical/T-4207': {
    figure: 'tank-roof-legs', title: 'Roof on its legs',
    labels: { Dr: 'D_r', q: 'q', L: 'L', P: 'P', do: 'd_o', t: 't' },
    caption: 'The tank is empty and the roof stands on pipe legs. On the right a section of a leg.',
  },
  'mechanical/T-4208': {
    figure: 'tank-bleeder', title: 'Roof on its legs while the tank empties',
    labels: { Q: 'Q_out', A1: 'A_1', dp: 'Δ p_2', D: 'D' },
    caption: 'Air flows in through the open vents. While the tank fills, the flow turns around.',
  },
  'mechanical/T-4209': {
    figure: 'tank-rolling-ladder', title: 'Ladder at the lowest and the highest roof',
    labels: { hl: 'h_l', hu: 'h_u', ht: 'h_t', L: 'L', t1: 'θ_1', dx: 'Δ x', P: 'P' },
    caption: 'The dashed ladder shows the highest roof. The wheels roll outwards while the roof rises.',
  },
  'mechanical/T-4210': {
    figure: 'tank-internal-roof', title: 'Internal floating roof',
    labels: { W: 'W_r', B: 'B', Fs: 'F_s', V: 'V' },
    caption: 'A light deck on tubes under a fixed roof. The seals drag it down while the tank is filled.',
  },
  'mechanical/T-4211': {
    figure: 'tank-vents', title: 'Vents above an internal floating roof',
    labels: { D: 'D', s: 's', Av: 'A_v', Ac: 'A_c' },
    caption: 'Left the tank from the side, right the roof from above with its vents.',
  },
  'mechanical/T-5001': {
    figure: 'tank-girder', title: 'Ring at the top of an open tank',
    labels: { D: 'D', H: 'H_2', t: 't', b: 'b', V: 'V' },
    caption: 'A width b of the shell below and above the ring works with it. The hatched area counts for the section modulus.',
  },
  'mechanical/T-5002': {
    figure: 'tank-courses', title: 'Shell with an intermediate wind girder',
    labels: { D: 'D', W: 'W_i', t: 't_i', zg: 'z_g', hg: 'h_g' },
    caption: 'Plate thickness is drawn much too large. The ring divides the shell so that both parts can stand the wind when the tank is empty.',
  },
  'mechanical/T-5004': {
    figure: 'tank-ring-section', title: 'One angle on the shell',
    labels: { t: 't', b: 'b', h: 'h', tr: 't_r', hs: 'h_s', xc: 'x_c' },
    caption: 'The hatched strip of shell bends together with the ring. The outer edge of the ring decides the section modulus.',
  },
  'mechanical/T-5007': {
    figure: 'tank-walkway', title: 'Wind girder below the edge of an open tank',
    labels: { bw: 'b_w', tw: 't_w', bf: 'b_f', hg: 'h_g', b0: 'b_0' },
    caption: 'The ring rests on brackets. People walk on it behind the railing.',
  },
  'mechanical/T-5101': {
    figure: 'tank-wind', title: 'Forces on a tank in the wind',
    labels: { D: 'D', Hs: 'H_s', H: 'H', Ws: 'W_s', Wr: 'W_r', wL: 'w_L', Fs: 'F_s', Fu: 'F_u' },
    caption: 'The forces in red tip the tank about its far edge. The weights and a band of liquid along the shell hold it down.',
  },
  'mechanical/T-5102': {
    figure: 'tank-slide', title: 'Tank pushed by the wind',
    labels: { F: 'F_s', R: 'F_f', W: 'W', Fu: 'F_u', H: 'H', Hs: 'H_s', D: 'D' },
    caption: 'The wind pushes the shell and lifts the roof. Only the weight that is left makes friction under the bottom.',
  },
  'mechanical/T-5103': {
    figure: 'tank-anchor', title: 'Loads on the anchors',
    labels: { M: 'M', P: 'P', Pw: 'P_WR', W: 'W', T: 'T_b', D: 'D', s: 's' },
    caption: 'Pressure, wind and earthquake lift the shell. The dead load holds it down, and the anchors take the rest.',
  },
  'mechanical/T-5105': {
    figure: 'tank-strap', title: 'Strap from the ringwall to the shell',
    labels: { tb: 't_b', b: 'b', t: 't', Lw: 'L_s' },
    caption: 'The strap is cast into the concrete and welded to a pad on the shell. The red lines are the welds.',
  },
  'mechanical/T-5201': {
    figure: 'tank-pressure', title: 'Pressure from outside',
    labels: { V: 'P_r', W: 'P_s' },
    caption: 'P_r acts on the roof and P_s on the shell. Both contain the vacuum and the loads that can act with it.',
  },
  'mechanical/T-5204': {
    figure: 'tank-roof-joint', title: 'Edge of a roof under load',
    labels: { th: 'θ', W: 'P_r', wc: 'X_s', tc: 't_s1', thk: 't_n' },
    caption: 'The roof plate can buckle inward. The hatched strips and the ring take the force at the edge. Plates are drawn too thick.',
  },
  'mechanical/T-5205': {
    figure: 'tank-flood', title: 'Tank in flood water',
    labels: { Hin: 'H_in', Hout: 'H_out', tb: 't_b', pf: 'p_f', WT: 'W_T', Pe: 'P_e' },
    caption: 'The flood presses on the bottom from below. The liquid inside and the plates hold it down.',
  },
  'mechanical/T-5206': {
    figure: 'tank-pressure', title: 'Shell under vacuum',
    labels: { V: 'P_e', W: 'P_s', D: 'D', t: 't_i' },
    caption: 'The shell is held round by the roof and the bottom. Between them the thin upper courses can buckle inward.',
  },
  'mechanical/T-6001': {
    figure: 'tank-spectrum', title: 'Design spectrum of the site',
    labels: { SDS: 'S_DS', TS: 'T_S', TC: 'T_C', TL: 'T_L', Ai: 'A_i', Ac: 'A_c' },
    caption: 'The accelerations of the tank follow from the spectrum at the two periods, divided by the reduction for ductility.',
  },
  'mechanical/T-6002': {
    figure: 'tank-slosh', title: 'First sloshing wave',
    labels: { D: 'D', H: 'H', TC: 'T_C' },
    caption: 'The surface swings from one side to the other and back in the time T_C.',
  },
  'mechanical/T-6003': {
    figure: 'tank-seismic', title: 'Model of the liquid',
    labels: { D: 'D', H: 'H', Wi: 'W_i', Wc: 'W_c', Xi: 'X_i', Xc: 'X_c' },
    caption: 'One part of the liquid moves as if fixed to the shell, the other as if held by springs.',
  },
  'mechanical/T-6004': {
    figure: 'tank-seismic', title: 'Weights, shear and moment',
    labels: { D: 'D', H: 'H', Wi: 'W_i', Wc: 'W_c', Ws: 'W_s', Wr: 'W_r', V: 'V', M: 'M_rw' },
    caption: 'Each weight pushes sideways at its own height. The sums are the base shear and the moment.',
  },
  'mechanical/T-6005': {
    figure: 'tank-dynamic-hoop', title: 'Hoop forces over the depth',
    labels: { H: 'H', Y: 'Y', t: 't', Nh: 'N_h', Ni: 'N_i', Nc: 'N_c' },
    caption: 'The three parts at the depth Y make the hoop stress there. The widths are not to one scale.',
  },
  'mechanical/T-6006': {
    figure: 'tank-uplift', title: 'Edge that lifts',
    labels: { wt: 'w_t', wa: 'w_a', L: 'L', ta: 't_a', H: 'H' },
    caption: 'The shell pulls up a strip of the bottom plate. The liquid on this strip helps to hold it down. The uplift is drawn much too large.',
  },
  'mechanical/T-6007': {
    figure: 'tank-buckle', title: 'Compressed side of the shell',
    labels: { s: 'σ_c', ts: 't_s', D: 'D', H: 'H', M: 'M_rw', p: 'P_f' },
    caption: 'The overturning moment presses on one side of the shell. The bulge is drawn much too large.',
  },
  'mechanical/T-6008': {
    figure: 'tank-anchor', title: 'Anchors in an earthquake',
    labels: { M: 'M_rw', P: 'P_i', W: 'w_t', T: 'P_AB', D: 'D', s: 's' },
    caption: 'The moment lifts one side of the shell. The weight of shell and roof holds it down, and the anchors take the rest.',
  },
  'mechanical/T-6009': {
    figure: 'tank-slosh', title: 'Wave height and freeboard',
    labels: { D: 'D', d: 'δ_s', hf: 'h_f', TC: 'T_C' },
    caption: 'The wave rises above the design level. The freeboard is the height from this level to the top of the shell.',
  },
  'mechanical/T-6010': {
    figure: 'tank-slide', title: 'Tank on its foundation',
    labels: { F: 'V', R: 'V_s', W: 'W_p', D: 'D', Wfd: 'W_fd', M: 'M_s' },
    caption: 'Friction under the bottom holds the tank. The foundation adds weight against tipping.',
  },
  'mechanical/T-6011': {
    figure: 'tank-uplift', title: 'Movement at the edge of the tank',
    labels: { L: 'L', ta: 't_b', y: 'u_1' },
    caption: 'A tank without anchors lifts on one side, and the pipes there have to follow. The uplift is drawn much too large.',
  },
  'mechanical/T-6104': {
    figure: 'tank-seismic', title: 'Two masses for the liquid',
    labels: { D: 'D', H: 'h', Wi: 'M_0', Wc: 'M_1', Xi: 'h_0', Xc: 'h_1', V: 'V', M: 'M_w' },
    caption: 'One part of the liquid moves as if fixed to the wall, the other as if held by springs.',
  },
  'mechanical/T-7001': {
    figure: 'tank-courses', title: 'Course of an old tank',
    labels: { D: 'D', H: 'H', t: 't_1' },
    caption: 'Plate thickness is drawn much too large. The liquid above the lower edge of the red course decides how thin it may get.',
  },
  'mechanical/T-7002': {
    figure: 'tank-corroded-area', title: 'Corroded area in a shell',
    labels: { L: 'L', t1: 't_1', t2: 't_2', ti: 't_i' },
    caption: 'Readings along the worst vertical line are averaged over the critical length. Plate thickness is drawn much too large.',
  },
  'mechanical/T-7003': {
    figure: 'tank-courses', title: 'Shell with measured courses',
    labels: { D: 'D', HL: 'H_max', W: 'W_i', t: 't_i' },
    caption: 'Plate thickness is drawn much too large. The weakest course sets the liquid level for the whole tank.',
  },
  'mechanical/T-7004': {
    figure: 'tank-thickness-time', title: 'Thickness over the years',
    labels: { tp: 't_p', tm: 't_m', tmin: 't_min', a: 'a', RCA: 'RCA', RL: 'RL', Tu: 'T_u', Tv: 'T_v' },
    caption: 'The measured loss is drawn on into the future. Inspections come long before the smallest thickness.',
  },
  'mechanical/T-7005': {
    figure: 'tank-bottom-corrosion', title: 'Bottom plate attacked from both sides',
    labels: { bc: 'RT_bc', ip: 'RT_ip', to: 't_o', st: 'StP_r', up: 'UP_r' },
    caption: 'Pits from the product side and from the soil side. Plate thickness is drawn much too large.',
  },
  'mechanical/T-7006': {
    figure: 'tank-bottom-corrosion', title: 'Annular plate under the shell',
    labels: { H: 'H', t: 't', ta: 't_a', c: 'c', te: 't_e' },
    caption: 'The annular plate bends at the shell when the tank is filled. Plate thickness is drawn much too large.',
  },
  'mechanical/T-7007': {
    figure: 'tank-fracture-curve', title: 'Safe temperature for unknown steel',
    labels: { t: 't_o', T: 'T_m', Tx: 'T_x' },
    caption: 'Above and to the left of the line old steel is safe. Below it one of the other steps has to clear the tank.',
  },
  'mechanical/T-7008': {
    figure: 'tank-repair', title: 'Repairs on a tank',
    labels: { D: 'D', H: 'H', t: 't', a: 'a' },
    caption: 'New plate, new opening and the weld of shell and bottom. Their size and place decide about the water test.',
  },
  'mechanical/T-7009': {
    figure: 'tank-hot-tap', title: 'Nozzle welded on a full tank',
    labels: { H: 'H', t: 't', s: 's' },
    caption: 'Liquid has to stand above the nozzle, and the welds keep a distance to the next one. Plate thickness is drawn much too large.',
  },
  'mechanical/T-7010': {
    figure: 'tank-shape-errors', title: 'Errors of shape',
    labels: { D: 'D', H: 'H_s', p: 'e_p', r: 'e_r', v: 'e_v', h: 'e_h' },
    caption: 'Lean of the shell, error of the radius, peaking at a vertical weld and banding at a horizontal weld. All drawn much too large.',
  },
  'mechanical/T-8101': {
    figure: 'tank-breathing', title: 'Where a fixed roof tank loses vapour',
    labels: { D: 'D', HS: 'H_S', HL: 'H_L', HV: 'H_VO', LS: 'L_S', LW: 'L_W', Q: 'Q' },
    caption: 'The vapour space breathes with the sun, and each filling pushes vapour out of the vent.',
  },
  'mechanical/T-8102': {
    figure: 'tank-floating-losses', title: 'Where a floating roof tank loses vapour',
    labels: { D: 'D', LR: 'L_R', LF: 'L_F', LW: 'L_W', v: 'v' },
    caption: 'Vapour escapes at the rim seal and the deck fittings. When the tank empties, liquid clings to the shell.',
  },
  'mechanical/T-8103': {
    figure: 'vapour-pressure-curve', title: 'Vapour pressure over temperature',
    labels: { P: 'P', T: 'T', Pl: 'P_lim', Tl: 'T_lim' },
    caption: 'The pressure rises ever faster with temperature. The limit gives the highest storage temperature.',
  },
  'mechanical/T-8104': {
    figure: 'tank-sun', title: 'Temperatures in a tank in the sun',
    labels: { I: 'I', aR: 'α_R', aS: 'α_S', TV: 'T_V', TL: 'T_LA', TB: 'T_Bu' },
    caption: 'Sun on roof and shell warms the vapour most, then the surface, and the bulk of the liquid least.',
  },
  'mechanical/T-8201': {
    figure: 'tank-dike', title: 'Section through the dike',
    labels: { H: 'H', hf: 'h_f', V: 'V_i', L: 'L', d: 'd_i' },
    caption: 'The liquid of the largest tank spreads out in the dike. The other tank takes some of the space.',
  },
  'mechanical/T-8202': {
    figure: 'tank-gap', title: 'Two tanks from above',
    labels: { D1: 'D_1', D2: 'D_2', s: 's_req', e: 'e' },
    caption: 'The distance counts from shell to shell.',
  },
  'mechanical/T-9001': {
    figure: 'tank-horizontal', title: 'Horizontal tank on two saddles',
    labels: { D: 'D', L: 'L', t: 't_n', p: 'p' },
    caption: 'The pressure of the liquid is largest at the bottom. The vent is at the top.',
  },
  'mechanical/T-9002': {
    figure: 'tank-buried', title: 'Empty tank in the ground water',
    labels: { D: 'D', he: 'h_e', hs: 'h_s', zw: 'z_w', Fb: 'F_b', We: 'W_e', T: 'T', Vc: 'V_c' },
    caption: 'The water lifts the empty tank. Earth, slab and the blocks on the straps hold it down.',
  },
  'mechanical/T-9003': {
    figure: 'tank-small-vertical', title: 'Thickness of the parts',
    labels: { D: 'D', H: 'H', h1: 'h_1', hr: 'h_r', t1: 't_1', t2: 't_2', tb: 't_b', tt: 't_t' },
    caption: 'The red part of the shell lies more than 25 ft below the top. Plate thickness is drawn much too large.',
  },
  'mechanical/T-9102': {
    figure: 'tank-wall-panel', title: 'Piece of a curved wall',
    labels: { T1: 'T_1', T2: 'T_2', R1: 'R_1', R2: 'R_2', t: 't' },
    caption: 'Forces per length along the meridian and around the tank, drawn as tension. Compression has the minus sign.',
  },
  'mechanical/T-9103': {
    figure: 'tank-cold', title: 'Heat that leaks into a cold tank',
    labels: { Qw: 'Q_w', Qr: 'Q_r', Qb: 'Q_b', sw: 's_w', sr: 's_r', sb: 's_b', D: 'D', HL: 'H_L', mv: 'm_v' },
    caption: 'The insulation is drawn much too thick. All heat that comes in boils liquid.',
  },
  'mechanical/T-9105': {
    figure: 'tank-sphere', title: 'Zones of a sphere',
    labels: { D: 'D', hL: 'h_L', P0: 'P_0', th: 'θ_i', t1: 't_1', t4: 't_4', Pb: 'P_b' },
    caption: 'The plates get thicker towards the bottom, drawn much too large. The angle counts from the top.',
  },
  'mechanical/T-9301': {
    figure: 'silo-pressure', title: 'Pressures in a silo',
    labels: { D: 'D', h: 'h', z: 'z', Ph: 'P_h', Pv: 'P_v', Pw: 'P_w' },
    caption: 'The curve on the right shows how the side pressure grows with depth and then levels off.',
  },
  'mechanical/T-9303': {
    figure: 'silo-hopper', title: 'Pressures on the wall of a hopper',
    labels: { b: 'β', hh: 'h_h', x: 'x', pv: 'p_vf', pn: 'p_n', pt: 'p_te' },
    caption: 'The solid presses on the wall and rubs along it on its way down.',
  },
  'mechanical/J-1003': {
    figure: 'mason-grout', title: 'Hollow block wall with grout, from above',
    labels: { d: 'δ', r: 'ρ', f: 'f', fc: 'f_c' },
    caption: 'δ times ρ is the area of the grout over the area of the wall.',
  },
  'mechanical/J-1301': {
    figure: 'mason-plan', title: 'Cross walls hold the floors',
    labels: { s: 's', L: 'L', h: 'h' },
    caption: 'The closer the cross walls, the stiffer the building.',
  },
  'mechanical/J-1303': {
    figure: 'mason-wind', title: 'Outer wall in the wind',
    labels: { w: 'w', Hi: 'H_i', M: 'M', H: 'H' },
    caption: 'The floors hold the wall. It bends between them like a beam over many supports.',
  },
  'mechanical/J-1304': {
    figure: 'mason-beam-end', title: 'Floor beam on a wall',
    labels: { Nl: 'N_l', Nu: 'N_u', a0: 'a_0', h: 'h' },
    caption: 'The reaction acts at 0.4·a_0 from the inner face.',
  },
  'mechanical/J-1305': {
    figure: 'mason-pilaster', title: 'Wall with a pilaster, from above',
    labels: { bf: 'b_f', hf: 'h_f', b: 'b', h: 'h', y1: 'y_1', y2: 'y_2' },
    caption: 'The dot marks the centroid of the T section.',
  },
  'mechanical/J-1401': {
    figure: 'mason-slender', title: 'Wall in section and from outside',
    labels: { H0: 'H_0', h: 'h', s: 's', bs: 'b_s' },
    caption: 'Windows weaken the wall and lower the limit.',
  },
  'mechanical/J-1402': {
    figure: 'mason-stiffened', title: 'Long wall with stiffeners',
    labels: { sw: 's_w', l: 'l', H: 'H', bc: 'b_c' },
    caption: 'The whole wall and each panel between two stiffeners are checked.',
  },
  'mechanical/J-1403': {
    figure: 'mason-stepped', title: 'Stepped column of a crane hall',
    labels: { H: 'H', Hu: 'H_u', Iu: 'I_u', Il: 'I_l' },
    caption: 'The two parts get effective heights of their own.',
  },
  'mechanical/J-2001': {
    figure: 'mason-eccentric', title: 'Load beside the axis',
    labels: { N: 'N', e: 'e', H0: 'H_0', h: 'h', b: 'b' },
    caption: 'The member bends sideways, which adds to the eccentricity.',
  },
  'mechanical/J-2003': {
    figure: 'mason-pilaster', title: 'Wall with a pilaster, from above',
    labels: { bf: 'b_f', hf: 'h_f', b: 'b', h: 'h', y1: 'y_1', y2: 'y_2' },
    caption: 'The dot marks the centroid. The eccentricity counts from there.',
  },
  'mechanical/J-2101': {
    figure: 'mason-patch', title: 'Load on a small area, from above',
    labels: { a: 'a', b: 'b', h: 'h', Al: 'A_l', A0: 'A_0' },
    caption: 'Shown for a load in the middle of a wall.',
  },
  'mechanical/J-2102': {
    figure: 'mason-beam-bearing', title: 'End of a beam on masonry',
    labels: { Nl: 'N_l', a0: 'a_0', a: 'a', hc: 'h_c', b: 'b', h: 'h', Al: 'A_l' },
    caption: 'The end of the beam turns, so only the length a_0 presses on the wall.',
  },
  'mechanical/J-2103': {
    figure: 'mason-pad', title: 'Concrete pad below a beam',
    labels: { N0: 'N_0', Nl: 'N_l', ab: 'a_b', tb: 't_b', bb: 'b_b', b: 'b' },
    caption: 'Left the section of the wall, right the view along the beam.',
  },
  'mechanical/J-2104': {
    figure: 'mason-spreader', title: 'Beam along the wall below a point load',
    labels: { Nl: 'N_l', L0: 'L_0', hb: 'h_b' },
    caption: 'The pressure below the beam reaches over the length L_0.',
  },
  'mechanical/J-2202': {
    figure: 'mason-bending', title: 'Strip of a wall in bending and shear',
    labels: { M: 'M', V: 'V', h: 'h' },
    caption: 'Seen in section.',
  },
  'mechanical/J-2203': {
    figure: 'mason-shear', title: 'Sliding along a bed joint',
    labels: { V: 'V', s: 'σ_0', A: 'A' },
    caption: 'Compression presses the joint together and adds friction.',
  },
  'mechanical/J-3001': {
    figure: 'mason-lintel', title: 'What a lintel carries',
    labels: { ln: 'l_n', hw: 'h_w', hc: 'h_c', qf: 'q_f' },
    caption: 'The dashed line shows the arch in the masonry.',
  },
  'mechanical/J-3002': {
    figure: 'mason-brick-lintel', title: 'Two kinds of brick lintels',
    labels: { ln: 'l_n', h: 'h', As: 'A_s' },
    caption: 'Only the masonry of the height h counts.',
  },
  'mechanical/J-3009': {
    figure: 'mason-cantilever', title: 'Balcony beam held by a wall',
    labels: { l: 'l', l1: 'l_1', l3: 'l_3', x0: 'x_0', F: 'F', q: 'q', Gr: 'G_r', H: 'H' },
    caption: 'The beam tips about a point at the distance x_0 inside the wall.',
  },
  'mechanical/J-3010': {
    figure: 'mason-cant-bearing', title: 'Pressure at the edge of the wall',
    labels: { Nl: 'N_l', F: 'F', q: 'q', hb: 'h_b', b: 'b', l: 'l' },
    caption: 'The masonry carries twice the load outside the wall.',
  },
  'mechanical/J-3011': {
    figure: 'mason-canopy', title: 'Masonry that holds a canopy',
    labels: { ln: 'l_n', l3: 'l_3', Lb: 'L_b', H: 'H', l1: 'l_1', l: 'l', Gr: 'G_r', p: 'p' },
    caption: 'Left the wall from the front, right its section.',
  },
  'mechanical/J-3204': {
    figure: 'mason-tie-columns', title: 'Tie columns in a brick wall, from above',
    labels: { l: 'l', bc: 'b_c', h: 'h', A: 'A', As: 'A_s' },
    caption: 'The coloured part of the wall belongs to one tie column.',
  },
  'mechanical/J-3301': {
    figure: 'mason-block-column', title: 'Grouted block wall with bars',
    labels: { N: 'N', H0: 'H_0', b: 'b', h: 'h' },
    caption: 'On the right the section from above.',
  },
  'mechanical/J-3302': {
    figure: 'mason-block-wall', title: 'Wall in bending, from above',
    labels: { h: 'h', b: 'b', x: 'x', as: 'a_s', As: 'A_s', ac: 'a_s\'' },
    caption: 'The end on the right is in compression.',
  },
  'mechanical/J-3304': {
    figure: 'mason-block-shear', title: 'Block wall under a horizontal force',
    labels: { V: 'V', N: 'N', h: 'h', s: 's', Ash: 'A_sh' },
    caption: 'The horizontal bars cross the crack.',
  },
  'mechanical/J-1104': {
    figure: 'mason-flexure', title: 'Two ways to bend a wall',
    labels: { f1: 'f_xk1', f2: 'f_xk2' },
    caption: 'The crack along a bed joint needs less force.',
  },
  'mechanical/J-1308': {
    figure: 'mason-ec-height', title: 'Wall between floors and cross walls',
    labels: { h: 'h', l: 'l', t: 't', t1: 't_1' },
    caption: 'On the right a cavity wall with its loaded leaf on the left.',
  },
  'mechanical/J-2401': {
    figure: 'mason-ec-wall', title: 'Wall with a load off centre',
    labels: { Ni: 'N_id', Mi: 'M_id', Nm: 'N_md', Mm: 'M_md', hef: 'h_ef', t: 't', ei: 'e_i', em: 'e_mk' },
    caption: 'The dashed line is the path of the load.',
  },
  'mechanical/J-2402': {
    figure: 'mason-ec-point', title: 'Beam on a wall',
    labels: { N: 'N_Edc', a1: 'a_1', lb: 'l_b', hc: 'h_c', lm: 'l_efm', t: 't', bb: 'b_b' },
    caption: 'The coloured part of the wall carries the load.',
  },
  'mechanical/J-2403': {
    figure: 'mason-ec-shear', title: 'Shear wall and the pressure at its foot',
    labels: { N: 'N_Ed', V: 'V_Ed', M: 'M_Ed', l: 'l', lc: 'l_c', sm: 'σ_max' },
    caption: 'Only the length in compression counts.',
  },
  'mechanical/J-2404': {
    figure: 'mason-panel', title: 'Panel under wind',
    labels: { W: 'W_Ed', l: 'l', h: 'h', t: 't', M2: 'M_Ed2', M1: 'M_Ed1' },
    caption: 'The thick lines are the cracks at failure.',
  },
  'mechanical/J-2405': {
    figure: 'mason-basement', title: 'Basement wall and earth',
    labels: { h: 'h', he: 'h_e', t: 't', N: 'N_min', re: 'ρ_e' },
    caption: 'The load from above keeps the wall from bending in.',
  },
  'mechanical/J-2407': {
    figure: 'mason-ec-house', title: 'Outer and inner wall',
    labels: { N: 'N_Ed', h: 'h', lf: 'l_f', t: 't', qw: 'q_w' },
    caption: 'The outer wall is an end support, the inner wall is intermediate.',
  },
  'mechanical/J-1309': {
    figure: 'mason-is-height', title: 'Wall between floors and cross walls, and a column',
    labels: { H: 'H', L: 'L', t: 't', b: 'b' },
    caption: 'The smaller of the two ratios counts for a wall, the larger for a column.',
  },
  'mechanical/J-2501': {
    figure: 'mason-is-load', title: 'Load off centre on a wall',
    labels: { W: 'W', e: 'e', tc: 't_c', t: 't', f1: 'f_1' },
    caption: 'Beyond t/6 a part of the foot carries nothing.',
  },
  'mechanical/J-2503': {
    figure: 'mason-free-wall', title: 'Free-standing wall in the wind',
    labels: { p: 'p', H: 'H', Hd: 'H_d', t: 't', w: 'w' },
    caption: 'The thick line is a damp-proof course that cannot take tension.',
  },
  'mechanical/J-1109': {
    figure: 'mason-flexure', title: 'Two ways to bend a wall',
    labels: { f1: 'f_t1', f2: 'f_t2' },
    caption: 'The crack along a bed joint needs less force.',
  },
  'mechanical/J-6401': {
    figure: 'timber-bearing', title: 'Support and load across the grain',
    labels: { F: 'F', l: 'l', a: 'a', l1: 'l_1', h: 'h' },
    caption: 'The pressure spreads up to 30 mm along the grain on each side.',
  },
  'mechanical/J-6403': {
    figure: 'timber-section', title: 'Section bent about both axes',
    labels: { b: 'b', h: 'h', My: 'M_y', Mz: 'M_z' },
    caption: 'The strong axis lies across the depth.',
  },
  'mechanical/J-6405': {
    figure: 'timber-section', title: 'Section under an axial force and moments',
    labels: { b: 'b', h: 'h', My: 'M_y', Mz: 'M_z' },
    caption: 'The axial force acts along the member, at right angles to the drawing.',
  },
  'mechanical/J-6406': {
    figure: 'timber-column', title: 'Column between two held points',
    labels: { N: 'N', l: 'l_z', b: 'b', h: 'h' },
    caption: 'It bows in the direction of the smaller side unless that way is held.',
  },
  'mechanical/J-6407': {
    figure: 'timber-tipping', title: 'Slender beam that tips sideways',
    labels: { M: 'M_y', l: 'l', b: 'b', h: 'h' },
    caption: 'The compressed edge moves out first and twists the section.',
  },
  'mechanical/J-6410': {
    figure: 'timber-notch', title: 'Notch at the support',
    labels: { V: 'V', h: 'h', hef: 'h_ef', x: 'x' },
    caption: 'A crack starts at the inner corner; a taper makes it less sharp.',
  },
  'mechanical/J-6411': {
    figure: 'timber-sag', title: 'Sag at once and after creep',
    labels: { g: 'g', q: 'q', l: 'l', w1: 'w_inst', w2: 'w_fin' },
    caption: 'The solid line is the sag at once, the dashed line the one after creep.',
  },
  'mechanical/J-6002': {
    figure: 'timber-column', title: 'Column between two held points',
    labels: { N: 'N', l: 'l_y', b: 'b', h: 'h' },
    caption: 'It bows in the direction of the smaller side unless that way is held.',
  },
  'mechanical/J-6007': {
    figure: 'timber-angle', title: 'Force at an angle to the grain',
    labels: { N: 'N_c', l: 'l_b', a: 'α' },
    caption: 'Timber is several times stronger along the grain than across it.',
  },
  'mechanical/J-6101': {
    figure: 'timber-tipping', title: 'Slender beam that tips sideways',
    labels: { M: 'M', l: 'l_u', b: 'b', h: 'h' },
    caption: 'The compressed edge moves out first and twists the section.',
  },
  'mechanical/J-6103': {
    figure: 'timber-end-notch', title: 'Notch above the support',
    labels: { V: 'V', h: 'h', hn: 'h_n', b: 'b' },
    caption: 'A crack starts at the inner corner and runs along the grain.',
  },
  'mechanical/J-6104': {
    figure: 'timber-span', title: 'Beam with a uniform load and a point load',
    labels: { q: 'q_k', P: 'P', l: 'l', w: 'w' },
    caption: 'The dashed line is the sagging beam.',
  },
  'mechanical/J-6105': {
    figure: 'timber-purlin', title: 'Purlin at right angles to the roof',
    labels: { q: 'q', b: 'b', h: 'h', a: 'α' },
    caption: 'The vertical load bends the purlin about both axes.',
  },
  'mechanical/J-6201': {
    figure: 'timber-tie', title: 'Tie with a notch',
    labels: { N: 'N', M: 'M', h: 'h', d: 'd', b: 'b' },
    caption: 'The notch takes from the section and moves its centre.',
  },
  'mechanical/J-6202': {
    figure: 'timber-column', title: 'Post with a force and a moment',
    labels: { N: 'N', l: 'l_y', b: 'b', h: 'h' },
    caption: 'Loads across the post bend it in the direction of the depth.',
  },
  'mechanical/J-7001': {
    figure: 'timber-step', title: 'Strut let into a chord with one step',
    labels: { N: 'N', a: 'α', hc: 'h_c', l: 'l_v', h: 'h', b: 'b_v' },
    caption: 'The dashed line is the plane that shears off.',
  },
  'mechanical/J-7002': {
    figure: 'timber-two-steps', title: 'Strut let into a chord with two steps',
    labels: { N: 'N', a: 'α', h1: 'h_c1', hc: 'h_c', l: 'l_v' },
    caption: 'The dashed line is the plane that carries all of the shear.',
  },
  'mechanical/J-7004': {
    figure: 'timber-dowel', title: 'Bolt in double shear',
    labels: { F: 'F', ts: 't_s', tm: 't_m', d: 'd' },
    caption: 'With two members there is one shear plane and the thinner member is the side member.',
  },
  'mechanical/J-7008': {
    figure: 'timber-lag', title: 'Lag screw under a sloping pull',
    labels: { F: 'F', a: 'α', hd: 'h_d', d: 'd' },
    caption: 'Only the thread inside the main member counts, without the tip.',
  },
  'mechanical/J-7009': {
    figure: 'timber-spacing', title: 'Two rows of fasteners, force along the grain',
    labels: { e1: 'e_1', s: 's', r: 'r', e2: 'e_2' },
    caption: 'The end on the left is not loaded here; the force pulls to the right.',
  },
  'mechanical/J-7013': {
    figure: 'timber-tie-rod', title: 'Rod with a square washer on timber',
    labels: { N: 'N', b: 'b', t: 't_w' },
    caption: 'The washer spreads the force, because timber is weak across its grain.',
  },
  'mechanical/J-7102': {
    figure: 'timber-splice-plate', title: 'Plate over a chord splice',
    labels: { T: 'T', w: 'w', h: 'h' },
    caption: 'The same plate sits on the other face.',
  },
  'mechanical/J-7103': {
    figure: 'timber-web-plate', title: 'Web in tension at a chord',
    labels: { T: 'T', a: 'θ', l1: 'l_1', l2: 'l_2' },
    caption: 'The red line is where the plate can tear and shear.',
  },
  'mechanical/J-7201': {
    figure: 'timber-dowel', title: 'Three members with a bolt in double shear',
    labels: { F: 'F_J', ts: 't_1', tm: 't_2', d: 'd' },
    caption: 'Two members have one shear plane; then t_2 is the penetration in the member at the point.',
  },
  'mechanical/J-7202': {
    figure: 'timber-steel-side', title: 'Steel plate on timber',
    labels: { F: 'F_J', tp: 't_p', t1: 't_1', d: 'd' },
    caption: 'The plate can also sit in a slot in the timber or on both sides.',
  },
  'mechanical/J-7204': {
    figure: 'timber-nail-pull', title: 'Nail that is pulled out',
    labels: { F: 'F_ax,E', t: 't', tpen: 't_pen', d: 'd', dh: 'd_h' },
    caption: 'Either the shank slips out of the lower member or the head pulls through the upper one.',
  },
  'mechanical/J-7205': {
    figure: 'timber-staple', title: 'Staple and the direction of its crown',
    labels: { b: 'b', t2: 't_2', th: 'θ' },
    caption: 'The grain runs from left to right.',
  },
  'mechanical/J-7207': {
    figure: 'timber-slot-plate', title: 'Dowels with a slotted-in plate',
    labels: { F: 'F_J', t1: 't_1', d: 'd' },
    caption: 'Every dowel is sheared on both faces of the plate.',
  },
  'mechanical/J-7208': {
    figure: 'timber-screw', title: 'Screw under pull',
    labels: { F: 'F_ax,E', lef: 'l_ef', a: 'α', d: 'd' },
    caption: 'Only the thread inside the member at the point counts.',
  },
  'mechanical/J-7210': {
    figure: 'timber-hanger', title: 'Load that hangs on a beam',
    labels: { he: 'h_e', h: 'h', V1: 'V_1', V2: 'V_2', b: 'b' },
    caption: 'The crack starts along the bolt that is farthest from the loaded edge.',
  },
  'mechanical/J-7211': {
    figure: 'timber-block-shear', title: 'Block that tears out of the end',
    labels: { F: 'F_J', lt: 'L_t', t1: 't_1' },
    caption: 'L_v is the sum of the clear distances along both dashed sides.',
  },
  'mechanical/J-7212': {
    figure: 'timber-spacing', title: 'Distances of fasteners, force along the grain',
    labels: { e1: 'a_3c', s: 'a_1', r: 'a_2', e2: 'a_4c' },
    caption: 'The force pulls to the right, so the end on the left is not loaded. A loaded end or edge needs a_3t or a_4t.',
  },
  'mechanical/J-6503': {
    figure: 'timber-layers', title: 'Beam of three parts with fasteners in the joints',
    labels: { b1: 'b_1', b2: 'b_2', b3: 'b_3', h1: 'h_1', h2: 'h_2', h3: 'h_3', s1: 's_1' },
    caption: 'The dashed line is the neutral axis. It lies a above the middle of the web. Leave out the bottom part for a T section.',
  },
  'mechanical/J-8111': {
    figure: 'timber-bracing', title: 'Compressed member between supports',
    labels: { N: 'N', a: 'a', C: 'C', F: 'F_d' },
    caption: 'Each support must be strong and stiff enough to hold the member straight.',
  },
  'mechanical/J-8201': {
    figure: 'timber-diaphragm', title: 'Floor or roof seen from above',
    labels: { q: 'q', l: 'l', b: 'b', F: 'F_d', v: 'v' },
    caption: 'The edge beams carry tension and compression, the panels carry the shear to the walls.',
  },
  'mechanical/J-8202': {
    figure: 'timber-wall-panels', title: 'Wall with sheathed panels',
    labels: { H: 'F_v,E', h: 'h', b: 'b', s: 's', T: 'F_t' },
    caption: 'The end of the wall on the side of the force is tied down.',
  },
  'mechanical/J-8203': {
    figure: 'timber-wall-length', title: 'Wall under vertical load',
    labels: { H: 'F_v,E', h: 'h', b: 'b', s: 's', q: 'q' },
    caption: 'The vertical load helps to hold the wall down.',
  },
  'mechanical/J-9006': {
    figure: 'timber-char', title: 'Beam before and after the fire',
    labels: { b: 'b', h: 'h', dc: 'd_ch', de: 'd_ef' },
    caption: 'The timber just below the char is hot and counts as if it had no strength.',
  },
  'mechanical/J-9202': {
    figure: 'timber-floor-point', title: 'Floor under a point load',
    labels: { w: 'w_1', l: 'l', m: 'm' },
    caption: '',
  },
  'mechanical/J-8002': {
    figure: 'timber-floor-shear', title: 'Floor between two shear walls',
    labels: { V: 'V_E', B: 'B_e', f: 'f_vd' },
    caption: 'The panels pass the force into the wall along the effective width.',
  },
  'mechanical/J-8003': {
    figure: 'timber-floor-opening', title: 'Floor with an opening',
    labels: { q: 'q', L: 'L', B: 'B', N: 'N', lo: 'l_o', bo: 'b_o', ao: 'a_o', co: 'c_o' },
    caption: 'The edge members carry tension on one side and compression on the other.',
  },
  'mechanical/J-8004': {
    figure: 'timber-wall-piers', title: 'Wall with a door and a window',
    labels: { V: 'V_E', h: 'h', l: 'l', f: 'f_vd' },
    caption: 'Only the full-height parts beside the openings count.',
  },
  'mechanical/J-8005': {
    figure: 'timber-wall-hold-down', title: 'Pier of a shear wall',
    labels: { V: 'V_E', h: 'h', B: 'B_0', T: 'N_t', C: 'N_c', G: 'G' },
    caption: 'The end on the side of the force lifts, the other end is pressed down.',
  },
  'mechanical/J-8006': {
    figure: 'timber-wall-drift', title: 'Shear wall that moves',
    labels: { V: 'V', M: 'M', H: 'H_w', L: 'L', D: 'Δ', a: 'd_a' },
    caption: 'Bending, slip of the nails, lift of the anchor and the storeys below add up.',
  },
  'mechanical/J-8007': {
    figure: 'timber-wall-share', title: 'Storey with three walls, seen from above',
    labels: { V: 'V', l: 'L_i', G: 'G_i', F: 'V_j' },
    caption: 'By area, the middle wall takes the load of the shaded part.',
  },
  'mechanical/J-8008': {
    figure: 'timber-stud', title: 'Stud of an outer wall',
    labels: { N: 'N', e: 'e', w: 'w', l: 'l', h: 'h' },
    caption: 'The panels on both sides hold the stud along the wall.',
  },
  'mechanical/J-8101': {
    figure: 'timber-truss-member', title: 'Piece of a chord between two nodes',
    labels: { a: 'N_1', b: 'N_2', l: 'l' },
    caption: 'The mean of the two axial forces and the largest moment count.',
  },
  'mechanical/J-8107': {
    figure: 'timber-roof-batten', title: 'Battens on a rafter',
    labels: { a: 'α', P: 'P_c', q: 'q_Q', b: 'b', h: 'h' },
    caption: 'A batten bends in both directions, since the load is vertical and the batten is tilted.',
  },
  'mechanical/J-8301': {
    figure: 'timber-clt', title: 'Cross-laminated panel',
    labels: { b: 'b', h: 'h', t: 't_i' },
    caption: 'Only the layers along the span count.',
  },
  'mechanical/J-8302': {
    figure: 'timber-rolling', title: 'Cross layers under shear',
    labels: { V: 'V', t: 't_i', s: 'τ_r' },
    caption: 'The grain of the cross layers lies across the shear and rolls.',
  },
  'mechanical/J-8303': {
    figure: 'timber-clt-floor', title: 'Floor panel on two walls',
    labels: { q: 'q', l: 'l', w: 'w', h: 'h' },
    caption: 'The layers across the span do not count for the stiffness.',
  },
  'mechanical/J-8501': {
    figure: 'timber-deck', title: 'Board over joists',
    labels: { q: 'q', t: 't', l: 'l' },
    caption: 'Drawn for two spans.',
  },
  'mechanical/J-9001': {
    figure: 'timber-char-left', title: 'Beam after a fire on three sides',
    labels: { b: 'b', h: 'h', d: 'd_ef', r: 'b_r', k: 'h_r' },
    caption: '',
  },
  'mechanical/J-9002': {
    figure: 'timber-fire-member', title: 'Section that is left after the fire',
    labels: { b: 'b_r', h: 'h_r', M: 'M', N: 'N' },
    caption: 'The char carries nothing.',
  },
  'mechanical/J-9101': {
    figure: 'timber-storeys', title: 'Building with its mass at the levels',
    labels: { G: 'G_i', H: 'H_i', F: 'F_i', E: 'F_Ek' },
    caption: 'The forces grow with weight and height.',
  },
  'mechanical/J-9201': {
    figure: 'timber-joist-floor', title: 'Joists, panel and topping',
    labels: { s: 'b', b: 'b_j', h: 'h_j', p: 'h_s', t: 'h_t' },
    caption: 'The braces between the joists are one of the ways to stiffen the floor sideways.',
  },
  'mechanical/J-5201': {
    figure: 'timber-grain-slope', title: 'Slope of the grain',
    labels: { s: 's' },
    caption: 'Grain of 1 in 15 or flatter does not lower the stresses.',
  },
  'mechanical/J-5303': {
    figure: 'timber-grain-angle', title: 'Force at an angle to the grain',
    labels: { s: 'σ', a: 'θ' },
    caption: 'At 0° the strength along the grain counts, at 90° the one across it.',
  },
  'mechanical/J-6601': {
    figure: 'timber-beam-shapes', title: 'Rectangle, box and I beam',
    labels: { b: 'b', D: 'D', tf: 't_f', tw: 't_w' },
    caption: 'For a box the web thickness is that of both webs together.',
  },
  'mechanical/J-6602': {
    figure: 'timber-top-notch', title: 'Notch in the upper face at a support',
    labels: { V: 'V', D: 'D', D2: 'D_2', e: 'e' },
    caption: 'A notch in the lower face at the support weakens the beam more.',
  },
  'mechanical/J-6603': {
    figure: 'timber-angle', title: 'Bearing on timber',
    labels: { N: 'N', l: 'l', a: 'θ' },
    caption: 'Across the grain the angle is 90°.',
  },
  'mechanical/J-6604': {
    figure: 'timber-column', title: 'Column between two hinges',
    labels: { N: 'N', l: 'S', b: 'd', h: 'b' },
    caption: 'It bows in the direction of the smaller side.',
  },
  'mechanical/J-6605': {
    figure: 'timber-box-column', title: 'Column nailed from four planks',
    labels: { N: 'N', S: 'S', d: 'd_1', b: 'b', t: 't' },
    caption: '',
  },
  'mechanical/J-6606': {
    figure: 'timber-spaced-column', title: 'Two members with blocks between them',
    labels: { N: 'N', S: 'S', d: 'd', b: 'b' },
    caption: 'The blocks at the ends clamp the members.',
  },
  'mechanical/J-6607': {
    figure: 'timber-section', title: 'Section with moments about both axes',
    labels: { b: 'b', h: 'D', My: 'M_x', Mz: 'M_y' },
    caption: 'The axial force adds an even stress.',
  },
  'mechanical/J-6701': {
    figure: 'timber-tipping', title: 'Slender beam that tips sideways',
    labels: { M: 'M', l: 'l_u', b: 'b', h: 'd' },
    caption: 'The compressed edge moves out first and twists the section.',
  },
  'mechanical/J-6702': {
    figure: 'timber-top-notch', title: 'Notch in the upper face at a support',
    labels: { V: 'V', D: 'd', D2: 'a', e: 'e' },
    caption: 'A notch of the same depth in the lower face weakens the beam much more.',
  },
  'mechanical/J-6703': {
    figure: 'timber-column', title: 'Column between two held points',
    labels: { N: 'P', l: 'l_2', b: 'd_2', h: 'd_1' },
    caption: 'It bows in the direction with the larger slenderness.',
  },
  'mechanical/J-6704': {
    figure: 'timber-section', title: 'Section with moments about both axes',
    labels: { b: 'd_2', h: 'd_1', My: 'M_1', Mz: 'M_2' },
    caption: 'The axial load acts at right angles to the drawing.',
  },
  'mechanical/J-6705': {
    figure: 'timber-angle', title: 'Bearing on timber',
    labels: { N: 'P', l: 'l_b', a: 'θ' },
    caption: 'Across the grain the angle is 90°.',
  },
  'mechanical/J-7501': {
    figure: 'timber-dowel', title: 'Bolt in double shear',
    labels: { F: 'Z', ts: 'l_s', tm: 'l_m', d: 'D' },
    caption: 'In single shear one side member is missing.',
  },
  'mechanical/J-7502': {
    figure: 'timber-nail-pull', title: 'Nail that is pulled out',
    labels: { F: 'P', t: 't_ns', tpen: 'p', d: 'D', dh: 'D_H' },
    caption: 'Either the shank comes out or the head pulls through.',
  },
  'mechanical/J-7503': {
    figure: 'timber-sloped-load', title: 'Screw under a sloping load',
    labels: { P: 'P', a: 'α', V: 'V', T: 'P_w' },
    caption: 'The angle is measured from the wood surface.',
  },
  'mechanical/J-7504': {
    figure: 'timber-bolt-row', title: 'Row of bolts with a pull toward the end',
    labels: { P: 'P', e: 'e_p', s: 's' },
    caption: 'The first and the last bolt of a row take the most load.',
  },
  'mechanical/J-7506': {
    figure: 'timber-tear-out', title: 'Block that tears out between two rows',
    labels: { T: 'T', e: 'e_p', s: 's', r: 's_r', w: 'w' },
    caption: 'The wood shears along the rows and tears across the last bolts.',
  },
  'mechanical/J-8204': {
    figure: 'timber-shear-wall', title: 'Wall with sheathed panels',
    labels: { V: 'V', v: 'ν_r', h: 'h', b: 'b' },
    caption: 'Nails at the edges of the panels carry the shear.',
  },
  'mechanical/J-8205': {
    figure: 'timber-diaphragm', title: 'Floor or roof seen from above',
    labels: { q: 'w', l: 'L', b: 'W', F: 'T', v: 'ν' },
    caption: 'The chords carry tension and compression, the panels carry the shear to the walls.',
  },
  'mechanical/J-8206': {
    figure: 'timber-wall-piers', title: 'Wall with a door and a window',
    labels: { V: 'V', h: 'h', l: 'b_1', f: 'ν_max' },
    caption: 'Only the full-height parts beside the openings count.',
  },
  'mechanical/J-8207': {
    figure: 'timber-wall-hold-down', title: 'Shear wall held down at its ends',
    labels: { V: 'V', h: 'h', B: 'b_eff', T: 'T_a', C: 'T', G: 'w_D' },
    caption: 'The end on the side of the force lifts, the other end is pressed down.',
  },
  'mechanical/J-9013': {
    figure: 'timber-fire-member', title: 'Section that is left after the fire',
    labels: { b: 'b_f', h: 'd_f', M: 'M', N: 'P' },
    caption: 'The char and the hot wood behind it carry nothing.',
  },
  'mechanical/J-6706': {
    figure: 'timber-curved-beam', title: 'Double-tapered curved beam',
    labels: { w: 'w', dc: 'd_c', de: 'd_e', R: 'R', T: 'φ_T', L: 'L' },
    caption: 'The load tries to straighten the curve and pulls the layers apart near midspan.',
  },
  'mechanical/J-6707': {
    figure: 'timber-spaced-column', title: 'Two members with blocks between them',
    labels: { N: 'P', S: 'l_t', d: 't', b: 'd' },
    caption: 'In a built-up column the layers touch and nails or bolts join them.',
  },
  'mechanical/J-6708': {
    figure: 'timber-i-joist', title: 'I-joist and its section',
    labels: { w: 'w', L: 'L', V: 'V', b: 'b_f', D: 'Δ' },
    caption: 'The flanges carry the moment and the thin web the shear.',
  },
  'mechanical/J-7505': {
    figure: 'timber-ring', title: 'Two ring connectors in side grain',
    labels: { N: 'N', a: 'θ', s: 's', e: 'a_e', u: 'a_u' },
    caption: 'The ring sits in a groove, half in each member, and the bolt holds the joint together.',
  },
  'mechanical/J-8208': {
    figure: 'timber-clt-wall', title: 'Wall of two panels',
    labels: { V: 'V', h: 'h', b: 'b_s', T: 'T', n: 'n' },
    caption: 'Nailed angles join the panels to the floors, plates join them to each other.',
  },
  'mechanical/J-9204': {
    figure: 'timber-creep', title: 'Sag at once and after years',
    labels: { L: 'L', i: 'Δ_i', t: 'Δ_T' },
    caption: 'The solid line is the sag at once, the dashed line the one with creep.',
  },
  'mechanical/J-7401': {
    figure: 'timber-nail-node', title: 'Web member on a chord',
    labels: { F: 'F', n: 'n' },
    caption: 'The nails pass through all members, driven in turn from both faces.',
  },
  'mechanical/J-7402': {
    figure: 'timber-spacing', title: 'Distances of the nails',
    labels: { e1: 'a_e', s: 's_1', r: 's_2', e2: 'a_b' },
    caption: 'Along the force the spacing is larger, because nails in one line split the wood.',
  },
  'mechanical/J-7403': {
    figure: 'timber-dowel', title: 'Bolt through three members',
    labels: { F: 'F', ts: 't_s', tm: 't', d: 'd' },
    caption: 'The middle member counts with its full thickness if each side member is at least half as thick.',
  },
  'mechanical/J-7404': {
    figure: 'timber-disc', title: 'Disc half in each member',
    labels: { F: 'F', d: 'd', t: 't' },
    caption: 'The disc shears through its middle while its rim presses on both members.',
  },
  'mechanical/J-6608': {
    figure: 'timber-plank-beam', title: 'Side view and section',
    labels: { L: 'L', x: 'x', s: 's_1', b: 'b', D: 'D' },
    caption: 'Only one plank ends at any place; the others carry the load past the joint.',
  },
  'mechanical/J-8113': {
    figure: 'timber-roof-truss', title: 'Truss with a ridge',
    labels: { L: 'L', h: 'h', P: 'P', a: 'a', C: 'C', T: 'T', R: 'R' },
    caption: 'The chord forces are largest beside the supports.',
  },
  'mechanical/J-8504': {
    figure: 'timber-floor-joists', title: 'Boards on joists',
    labels: { s: 's', b: 'b', D: 'D', t: 't' },
    caption: 'Crossed struts keep long joists upright and share the load among them.',
  },
  'mechanical/J-1205': {
    figure: 'mason-bricks', title: 'Bricks and joints in a wall',
    labels: { l: 'l', h: 'h', j: 'j', t: 't' },
    caption: 'Each brick takes the space of its length and height with one joint each.',
  },
  'mechanical/J-4001': {
    figure: 'mason-storeys', title: 'Size of a masonry building',
    labels: { H: 'H', B: 'B', s: 's' },
    caption: 'The cross walls carry the earthquake force across the building.',
  },
  'mechanical/J-4002': {
    figure: 'mason-pier', title: 'Wall of one storey under a sideways push',
    labels: { h: 'h', b: 'b' },
    caption: 'A small opening makes the wall a little softer.',
  },
  'mechanical/J-4003': {
    figure: 'mason-pier-share', title: 'Walls that share the force of a storey',
    labels: { V: 'V', Vj: 'V_j', h: 'h_i', b: 'b_i' },
    caption: 'Under a stiff floor all walls move alike, so long walls take more.',
  },
  'mechanical/J-4004': {
    figure: 'mason-step-crack', title: 'Stepped crack along the joints',
    labels: { s: 'σ_0', f: 'f_vE' },
    caption: 'Vertical load presses the joints together and raises the strength.',
  },
  'mechanical/J-4005': {
    figure: 'mason-seismic-wall', title: 'Brick wall with tie columns and bars in the joints',
    labels: { V: 'V', L: 'L', h: 'h', bc: 'b_c', As: 'A_sh' },
    caption: 'Only the columns in the middle part count in the resistance.',
  },
  'mechanical/J-4006': {
    figure: 'mason-block-cores', title: 'Block wall from above',
    labels: { L: 'L', t: 't', Ac1: 'A_c1', Ac2: 'A_c2' },
    caption: 'The dark cores are filled with grout and hold a bar.',
  },
  'mechanical/J-4401': {
    figure: 'mason-overlay-section', title: 'Old masonry with new concrete layers',
    labels: { N: 'N', b: 'b', hm: 'h_m', tc: 't_c', a: 'a' },
    caption: 'The new concrete with its bars takes load that is added later.',
  },
  'mechanical/J-4402': {
    figure: 'mason-overlay-wall', title: 'Wall with a concrete layer',
    labels: { V: 'V', h: 'h', b: 'b', As: 'A_s', s: 's' },
    caption: 'For layers on both faces, b is the sum of both thicknesses.',
  },
  'mechanical/J-4403': {
    figure: 'mason-overlay-section', title: 'Old masonry with new mortar layers',
    labels: { N: 'N', b: 'b', hm: 'h_m', tc: 't_c', a: 'a' },
    caption: 'The mortar layer is 35 to 50 mm thick and holds a steel mesh.',
  },
  'mechanical/J-4404': {
    figure: 'mason-overlay-wall', title: 'Wall with a layer of mortar and mesh',
    labels: { V: 'V', h: 'h', b: 'b', As: 'A_s', s: 's' },
    caption: 'For layers on both faces, b is the sum of both thicknesses.',
  },
  'mechanical/J-4405': {
    figure: 'mason-steel-cage', title: 'Brick column in a steel frame',
    labels: { Nm: 'N_m', Na: 'N_a', a: 'a', h: 'h', b: 'b' },
    caption: 'Masonry and steel share the load by their stiffness.',
  },
  'mechanical/J-4406': {
    figure: 'mason-struts', title: 'Prestressed struts beside a brick column',
    labels: { N: 'N', dH: 'w', L: 'L' },
    caption: 'Pulling the bent struts straight presses them against floor and ceiling.',
  },
  'mechanical/J-4407': {
    figure: 'mason-fibre-wall', title: 'Fibre strips across a stepped crack',
    labels: { V: 'V', Af: 'A_f', al: 'α' },
    caption: 'Only strips that cross the crack count.',
  },
  'mechanical/J-4408': {
    figure: 'mason-rope-wall', title: 'Wire ropes across a stepped crack',
    labels: { V: 'V', Ar: 'A_rw' },
    caption: 'Only level ropes that cross the crack count.',
  },
  'mechanical/J-4409': {
    figure: 'mason-added-pilaster', title: 'Plan of the wall with a new pilaster',
    labels: { bf: 'b_f', tw: 't_w', bp: 'b_p', dp: 'd_p' },
    caption: 'Ties join the new pilaster to the old wall.',
  },
  'mechanical/J-4411': {
    figure: 'mason-storey-layers', title: 'Storey with layers on some walls',
    labels: { As: 'A_s', tw: 't_w0' },
    caption: 'Only walls in the direction of the earthquake count.',
  },
  'mechanical/J-4412': {
    figure: 'mason-outer-columns', title: 'Storey with new outside columns',
    labels: { A1: 'A_1', A4: 'A_4' },
    caption: 'Rods or ring beams join the columns across the building.',
  },
  'mechanical/J-1007': {
    figure: 'mason-unit-mortar', title: 'Units and mortar make the masonry',
    labels: { f1: 'f_1', f2: 'f_2', fm: 'f_m' },
    caption: 'The masonry is weaker than its units and often stronger than its mortar.',
  },
  'mechanical/J-1206': {
    figure: 'mason-grout-wall', title: 'Hollow block wall from above',
    labels: { t: 't', d: 'δ', r: 'ρ' },
    caption: 'Here one hole in three is filled with grout.',
  },
  'mechanical/J-1404': {
    figure: 'mason-cavity-wall', title: 'Cavity wall in section',
    labels: { h1: 'h_1', h2: 'h_2', c: 'c', H0: 'H_0' },
    caption: 'Ties join the leaves; a shelf at the floor carries the outer one.',
  },
  'mechanical/J-2002': {
    figure: 'mason-biaxial', title: 'Force off both axes',
    labels: { b: 'b', h: 'h', eb: 'e_b', eh: 'e_h', N: 'N' },
    caption: 'Section from above.',
  },
  'mechanical/J-2004': {
    figure: 'mason-eccentric', title: 'Load on fresh masonry',
    labels: { N: 'N', e: 'e', H0: 'H_0', h: 'h', b: 'b' },
    caption: 'Slender masonry bends sideways most while the mortar is soft.',
  },
  'mechanical/J-2201': {
    figure: 'mason-round-tank', title: 'Round tank and half of its ring',
    labels: { H: 'H', D: 'D', h: 'h', Nt: 'N_t' },
    caption: 'The water pushes the ring outward; the wall holds it by tension.',
  },
  'mechanical/J-3004': {
    figure: 'mason-wall-beam', title: 'Wall on a supporting beam',
    labels: { Q1: 'Q_1', Q2: 'Q_2', hw: 'h_w', hb: 'h_b', l0: 'l_0', bh: 'b_h', hh: 'h_h', a: 'a' },
    caption: 'The wall of the first storey works together with the beam.',
  },
  'mechanical/J-3005': {
    figure: 'mason-wall-arch', title: 'Arch in the wall, tie in the beam',
    labels: { Q2: 'Q_2', Nb: 'N_bt', H0: 'H_0', l0: 'l_0', hw: 'h_w', hb: 'h_b' },
    caption: 'The beam ties the ends of the arch together.',
  },
  'mechanical/J-3006': {
    figure: 'mason-wall-beam-shear', title: 'Shear at the supports',
    labels: { Q1: 'Q_1', Q2: 'Q_2', Vb: 'V_b', ln: 'l_n' },
    caption: 'The shear is taken at the edges of the supports.',
  },
  'mechanical/J-3007': {
    figure: 'mason-wall-beam-flange', title: 'Wall with its ring beam and cross wall',
    labels: { Q2: 'Q_2', hw: 'h_w', ht: 'h_t', h: 'h', bf: 'b_f' },
    caption: 'On the right the end of the wall from above.',
  },
  'mechanical/J-3201': {
    figure: 'mason-mesh', title: 'Mesh in the bed joints',
    labels: { N: 'N', h: 'h', sn: 's_n', a: 'a', bn: 'b_n' },
    caption: 'On the right one mesh from above.',
  },
  'mechanical/J-3202': {
    figure: 'mason-composite-brick', title: 'Brick section with reinforced faces',
    labels: { b: 'b', h: 'h', bc: 'b_c', tc: 't_c', As: 'A_s\'' },
    caption: 'A_s\' is the area of all bars together.',
  },
  'mechanical/J-3203': {
    figure: 'mason-composite-brick', title: 'Brick section with reinforced faces',
    labels: { b: 'b', h: 'h', bc: 'b_c', tc: 't_c', As: 'A_s\'' },
    caption: 'A_s\' stands at the face near the force.',
  },
  'mechanical/J-3205': {
    figure: 'mason-tie-eccentric', title: 'Tie column and eccentric load',
    labels: { l: 'l', bc: 'b_c', h: 'h', e: 'e', N: 'N', As: 'A_s' },
    caption: 'On the right the wall in section.',
  },
  'mechanical/J-6402': {
    figure: 'timber-grain-angle', title: 'Force at an angle to the grain',
    labels: { s: 'F_d', a: 'α' },
    caption: 'The grain slopes away from the force; at 90° only the low strength across the grain is left.',
  },
  'mechanical/J-6408': {
    figure: 'timber-tapered', title: 'Beam with two slopes',
    labels: { q: 'q_d', hs: 'h_s', h1: 'h_1', l: 'l' },
    caption: 'The bending stress is largest between the support and midspan, not at the deepest section.',
  },
  'mechanical/J-6409': {
    figure: 'timber-apex', title: 'Apex of a pitched cambered beam',
    labels: { M: 'M_ap', h: 'h_ap', r: 'r_in', al: 'α_ap', ph: 'φ' },
    caption: 'The moment opens the curve and pulls the layers apart.',
  },
  'mechanical/J-6501': {
    figure: 'timber-thin-web', title: 'I beam and box beam',
    labels: { b: 'b', hf: 'h_f', bw: 'b_w', hw: 'h_w' },
    caption: 'In an I beam b is the sum of both flange halves.',
  },
  'mechanical/J-6502': {
    figure: 'timber-skin-panel', title: 'Ribs with glued sheets',
    labels: { bf: 'b_f', bw: 'b_w', hw: 'h_w', hc: 'h_f,c', ht: 'h_f,t' },
    caption: 'The sheets work as flanges only near the ribs.',
  },
  'mechanical/J-6504': {
    figure: 'timber-layers', title: 'Column of three parts, held by fasteners',
    labels: { b1: 'b_1', b2: 'b_2', b3: 'b_1', h1: 'h_1', h2: 'h_2', h3: 'h_1', s1: 's' },
    caption: 'The column buckles up or down in this drawing, so the joints slip.',
  },
  'mechanical/J-7209': {
    figure: 'timber-many-plates', title: 'Dowels through two steel plates',
    labels: { F: 'F_d', t1: 't_1', t2: 't_2', d: 'd' },
    caption: 'Each plate gives two shear planes: four here, of which two are outer planes.',
  },
  'mechanical/J-7216': {
    figure: 'timber-moment-joint', title: 'Frame corner with two rings',
    labels: { M: 'M_d', V: 'V_d', N: 'N_d', r1: 'r_1', r2: 'r_2', h: 'h' },
    caption: 'The moment turns the group; the outer ring carries most.',
  },
  'mechanical/J-7301': {
    figure: 'timber-truss-plate', title: 'Toothed plate over a joint',
    labels: { F: 'F_Ed', al: 'α', l: 'l' },
    caption: 'The red line is the joint. Here the plate lies along the lower member, so the joint line is parallel to it.',
  },
  'mechanical/J-7302': {
    figure: 'timber-connector', title: 'Ring between two members',
    labels: { F: 'F_d', d: 'd_c', he: 'h_e', t1: 't_1', a: 'a_3,t' },
    caption: 'The force pushes the ring toward the end of the upper member.',
  },
  'mechanical/J-8109': {
    figure: 'timber-truss-member', title: 'Bay of the top chord',
    labels: { a: 'N', b: 'N', l: 'l_b' },
    caption: 'The chord runs through over the node and carries its load by bending.',
  },
  'mechanical/J-8110': {
    figure: 'timber-lean', title: 'Leaning frame and bowed member',
    labels: { h: 'h', f: 'φ', P: 'P_d', l: 'l', e: 'e', N: 'N_d' },
    caption: 'Drawn much larger than real: the lean is at most 1 in 200, the bow 1 in 400.',
  },
  'mechanical/J-8401': {
    figure: 'timber-concrete-slab', title: 'Section and side view',
    labels: { e: 'e', b: 'b_2', h1: 'h_1', t: 't', h2: 'h_2', s: 's' },
    caption: 'The concrete is pressed, the timber is pulled and bent, and the screws carry the shear between them.',
  },
  'mechanical/J-8407': {
    figure: 'timber-flitch', title: 'Steel plate between two planks',
    labels: { q: 'q', l: 'l', b: 'b', h: 'h', hs: 'h_s', ts: 't_s', s: 's' },
    caption: 'b is the width of both planks without the plate.',
  },
  'mechanical/J-9007': {
    figure: 'timber-column', title: 'Column without its bracing',
    labels: { N: 'N_fi', l: 'L', b: 'b_fi', h: 'h_fi' },
    caption: 'The section is what the fire has left.',
  },
  'mechanical/J-9008': {
    figure: 'timber-slot-plate', title: 'Steel plate in a slot with dowels',
    labels: { F: 'F_d,fi', t1: 't_1', d: 'd' },
    caption: 'The outer timber shields the dowels and the plate from the heat.',
  },
  'mechanical/J-9105': {
    figure: 'timber-sheathing-nail', title: 'Nail between sheathing and stud',
    labels: { t: 't', d: 'd' },
    caption: 'A slender nail bends back and forth and absorbs energy. A thick one splits the wood.',
  },
  'mechanical/J-1102': {
    figure: 'mason-unit-press', title: 'Unit in the press',
    labels: { fc: 'f_c' },
    caption: 'A low, wide unit fails later than a tall one, so its test value is corrected.',
  },
  'mechanical/J-1106': {
    figure: 'mason-movement', title: 'Wall that changes its length',
    labels: { L: 'L', uL: 'u_L', s: 'σ' },
    caption: 'Moisture and warmth make a clay wall longer; load and creep make it shorter.',
  },
  'mechanical/J-1307': {
    figure: 'mason-floor-joint', title: 'Joint of a wall and a floor',
    labels: { N: 'N_Ed', w3: 'w_3', h2: 'h_2', h1: 'h_1', l3: 'l_3', t: 't', t3: 't_3', M: 'M_1' },
    caption: 'The end moment of the floor goes into the walls by their stiffness.',
  },
  'mechanical/J-2306': {
    figure: 'mason-thrust-arch', title: 'Arch inside the wall',
    labels: { W: 'W_Ed', Nad: 'N_ad', la: 'l_a', t: 't', r: 'r' },
    caption: 'Seen from above; the arch can also stand between two floors.',
  },
  'mechanical/J-2406': {
    figure: 'mason-load-wind', title: 'Load from above and wind',
    labels: { N: 'N_md', W: 'W_Ed', h: 'h', t: 't', e: 'e_mk' },
    caption: 'The wind moves the load off the axis at mid height.',
  },
  'mechanical/J-2408': {
    figure: 'mason-house-plan', title: 'House in section and shear walls in plan',
    labels: { htot: 'h_tot', lf: 'l_f', lby: 'l_by', lw: 'l_w', tw: 't_w', w: 'w_Ek' },
    caption: 'The webs along the wind stiffen the house.',
  },
  'mechanical/J-2409': {
    figure: 'mason-shear-simple', title: 'Shear wall with its load off centre',
    labels: { N: 'N_Ed', V: 'V_Ed', l: 'l', e: 'e_Ed' },
    caption: 'The farther the load stands off centre, the shorter the part in compression.',
  },
  'mechanical/J-2411': {
    figure: 'mason-wall-size', title: 'Wall held at its edges',
    labels: { h: 'h', l: 'l', t: 't' },
    caption: 'Here all four edges are held.',
  },
  'mechanical/J-2410': {
    figure: 'mason-tie-wind', title: 'Ties in a cavity wall',
    labels: { W: 'W_Ed', F: 'F_Ed', sv: 's_v' },
    caption: 'The ties pass the wind on to the inner leaf.',
  },
  'mechanical/J-3101': {
    figure: 'mason-deep-lintel', title: 'Lintel with the masonry above it',
    labels: { q: 'q_Ed', lcl: 'l_cl', h: 'h', z: 'z', ab: 'a_b', As: 'A_s' },
    caption: 'The masonry works as an arch and the bars as its tie.',
  },
  'mechanical/J-3401': {
    figure: 'mason-rc-bending', title: 'Reinforced section and its forces',
    labels: { b: 'b', d: 'd', z: 'z', As: 'A_s' },
    caption: 'The masonry presses at the top, and the bars pull at the bottom.',
  },
  'mechanical/J-3403': {
    figure: 'mason-rc-links', title: 'Beam with links',
    labels: { V: 'V_Ed', d: 'd', s: 's', ax: 'a_x', Asw: 'A_sw', As: 'A_s' },
    caption: 'Links cross the slanting crack near the support.',
  },
  'mechanical/J-3407': {
    figure: 'mason-confined', title: 'Wall between tie columns',
    labels: { N: 'N_Ed', V: 'V_Ed', L: 'L', lc: 'l_c', As: 'A_s', y: 'y' },
    caption: 'The bars at one end pull while the other end is pressed.',
  },
  'mechanical/J-5007': {
    figure: 'timber-laminated', title: 'Beam of glued layers',
    labels: { L: 'L', b: 'b', h: 'h' },
    caption: 'A longer, wider or deeper beam holds more weak spots, so its bending strength is lower.',
  },
  'mechanical/J-6004': {
    figure: 'timber-taper-column', title: 'Column that grows toward its foot',
    labels: { bmin: 'b_min', bmax: 'b_max', l: 'l' },
    caption: 'The check uses one width between the two; where the column is fixed decides how close it is to the large end.',
  },
  'mechanical/J-6005': {
    figure: 'timber-built-up', title: 'Planks nailed into one column',
    labels: { N: 'N', l: 'l_x', t: 't', h: 'h' },
    caption: 'The pieces slip a little on each other, so the column carries less than a solid one of the same size.',
  },
  'mechanical/J-6006': {
    figure: 'timber-column', title: 'Glulam column between two held points',
    labels: { N: 'N', l: 'l_y', b: 'b', h: 'h' },
    caption: 'The dashed line shows how it would buckle across its width.',
  },
  'mechanical/J-6203': {
    figure: 'timber-section', title: 'Moments about both axes',
    labels: { b: 'b', h: 'h', My: 'M_x', Mz: 'M_y' },
    caption: 'The force along the member makes both moments larger.',
  },
  'mechanical/J-6301': {
    figure: 'timber-tapered', title: 'Beam with two slopes',
    labels: { q: 'q', hs: 'h_a', h1: 'h_b', l: 'l' },
    caption: 'The bending stress is largest between the support and midspan, not at the deepest section.',
  },
  'mechanical/J-6302': {
    figure: 'timber-mono-slope', title: 'Beam with one slope',
    labels: { P: 'P_k', c: 'c', ha: 'h_a', hb: 'h_b', l: 'l' },
    caption: 'The rule replaces it with a beam of even depth that sags as much.',
  },
  'mechanical/J-6303': {
    figure: 'timber-curved-beam', title: 'Pitched beam with a curve below',
    labels: { w: 'q_k', dc: 'h_b', de: 'h_a', R: 'R', T: 'θ_T', L: 'l' },
    caption: 'The moment opens the curve and pulls the layers apart near midspan.',
  },
  'mechanical/J-6305': {
    figure: 'timber-top-notch', title: 'Notch on the pressed side at a support',
    labels: { V: 'V', D: 'h', D2: 'h_c', e: 'y_n' },
    caption: 'A notch on the stretched side, cut from below, is far worse because the wood can split at its corner.',
  },
  'mechanical/J-7006': {
    figure: 'timber-stagger', title: 'Two staggered rows',
    labels: { a: 'a', s: 's_b', d: 'd' },
    caption: 'When the stagger is less than four times the distance of the rows, both rows count as one.',
  },
  'mechanical/J-7007': {
    figure: 'timber-many-members', title: 'One bolt through four members',
    labels: { F: 'F', t: 't', d: 'd' },
    caption: 'Four members make three shear planes. Each plane is checked, and the weakest one counts for all.',
  },
  'mechanical/J-7011': {
    figure: 'timber-bolt-group', title: 'Bolts in a row',
    labels: { F: 'F', Am: 'A_m', As: 'A_s' },
    caption: 'The first and the last bolt of a row carry the most.',
  },
  'mechanical/J-7012': {
    figure: 'timber-shear-plate', title: 'Shear plate in the face of a member',
    labels: { a: 'θ', t: 't' },
    caption: 'The dashed line follows the grain. The plate is weakest when the force acts across it.',
  },
  'mechanical/J-7014': {
    figure: 'timber-net-holes', title: 'Staggered holes in a tension member',
    labels: { b: 'b', x: 'x', y: 'y', d: 'd_0' },
    caption: 'Holes that stand close together along the member count as if they lay in one section.',
  },
  'mechanical/J-9003': {
    figure: 'timber-fire-member', title: 'Section that is left after the fire',
    labels: { b: 'b_t', h: 'h_t', N: 'N', M: 'M' },
    caption: 'The char keeps the inside cool, so the wood in the middle keeps its strength.',
  },
  'mechanical/K-8006': {
    figure: 'crane-center-pivot', title: 'Upper part on rollers',
    labels: { V: 'V', M: 'M', a: 'a', b: 'b', c: 'c', Rv: 'R_v', Rh: 'R_h', Z: 'Z' },
    caption: 'As long as the rear rollers carry load, the hook rollers and the pivot do not pull.',
  },
  'mechanical/K-8101': {
    figure: 'crane-walkway', title: 'Walkway beam and hand rail',
    labels: { l: 'l', sp: 's_p', hp: 'h_p', P: 'P', q: 'q', FH: 'F_H' },
    caption: 'Left the moving load on the walkway, right the side force on the hand rail.',
  },
  'mechanical/K-8104': {
    figure: 'crane-festoon', title: 'Cable loops, parked and stretched',
    labels: { h: 'h', w: 'w', d: 'd', a: 'a', f: 'f' },
    caption: 'Parked loops hang deep and load a short piece of the rail. Stretched loops are flat and pull more.',
  },
  'mechanical/K-8105': {
    figure: 'crane-drum-support', title: 'Drum on two supports',
    labels: { l: 'l', x1: 'x_1', x2: 'x_2', S: 'S', D: 'D', de: 'δ', h: 'h' },
    caption: 'The rope moves from one place to the other as the drum turns, and the load moves with it.',
  },
  'mechanical/K-8106': {
    figure: 'crane-hook-crosshead', title: 'Crosshead between two side plates',
    labels: { l: 'l', dm: 'd_m', h: 'h', d: 'd', B: 'B', e: 'e', F: 'F' },
    caption: 'The hook turns on the bearing. The crosshead bends like a beam between the side plates.',
  },
  'mechanical/K-8107': {
    figure: 'crane-container-spreader', title: 'Spreader with a container',
    labels: { L: 'L', c: 'c', ex: 'e_x', P1: 'P_1', P4: 'P_4', F: 'F' },
    caption: 'The cargo is off center, so the locks at one end pull harder.',
  },
  'mechanical/K-8108': {
    figure: 'crane-magnet-beam', title: 'Lifting beam with four magnets',
    labels: { S: 'S', h: 'h', s: 's', x: 'x_i', q: 'q_i', L: 'L' },
    caption: 'The slings hold the beam at two points, and each magnet pulls it down with its own load.',
  },
  'mechanical/K-8109': {
    figure: 'crane-box-pressure', title: 'Box girder with air pressure and water',
    labels: { h: 'h', B: 'B', b: 'b', dp: 'Δ p' },
    caption: 'Warm air presses on all plates. Water adds weight at the bottom.',
  },
  'mechanical/K-8201': {
    figure: 'crane-test-load', title: 'Jib with fly jib and test load',
    labels: { G: 'G', Gf: 'G_f', m: 'm', j: 'j', n: 'n', k: 'k', T: 'T_3' },
    caption: 'For the stability test the jib weights count at the head that lifts.',
  },
  'mechanical/K-8203': {
    figure: 'crane-strain-test', title: 'Boom test and stresses',
    labels: { S1: 'S_1', S2: 'S_2', Sr: 'S_r' },
    caption: 'Dead load stress and live load stress add up. The distance to the yield strength is the margin.',
  },
  'mechanical/K-8204': {
    figure: 'crane-strain-rosette', title: 'Rosette and principal stresses',
    labels: { ea: 'ε_a', eb: 'ε_b', ec: 'ε_c', th: 'θ', s1: 'σ_1', s2: 'σ_2' },
    caption: 'Three gauges give the strain in every direction, and from it the two principal stresses.',
  },
  'mechanical/K-8205': {
    figure: 'crane-tipping-curve', title: 'Tests and fitted tipping curve',
    labels: { r: 'r', a: 'a', Qt: 'Q_t' },
    caption: 'The curve comes from the balance of moments, so a few tests are enough to place it.',
  },
  'mechanical/K-8206': {
    figure: 'crane-hoist-life', title: 'Hours used and hours left',
    labels: { S: 'S', D: 'D', Dr: 'D_r', Y: 'Y' },
    caption: 'The line grows with every hour under load. When it meets the limit, the hoist needs an assessment.',
  },
  'mechanical/K-8208': {
    figure: 'crane-heat-strips', title: 'Sagging girder with heated strips',
    labels: { l: 'l', p: 'p', h: 'h', s: 's' },
    caption: 'Each strip shrinks when it cools. The bottom gets shorter and the girder rises.',
  },
  'mechanical/K-8209': {
    figure: 'crane-girder-strengthening', title: 'Old girder with new plates',
    labels: { h: 'h', eu: 'e_u', bo: 'b_o', to: 't_o', bu: 'b_u', tu: 't_u' },
    caption: 'The old girder carries the first moment alone. The plates only help with what is added later.',
  },
  'mechanical/K-8210': {
    figure: 'crane-corroded-girder', title: 'Box girder with lost thickness',
    labels: { b: 'b', hw: 'h_w', t1: 't_1', t2: 't_2', tw: 't_w', c1: 'c_1', c2: 'c_2' },
    caption: 'The red strips show what rust has taken from the flanges.',
  },
  'mechanical/U-1001': {
    figure: 'reactor-balance', title: 'What the feed turns into',
    labels: { in: 'n_A0', X: 'X', S: 'S', p: 'n_f', u: 'n_U', r: 'n_A' },
    caption: 'The yield counts on the whole feed, the selectivity only on what reacted.',
  },
  'mechanical/U-1002': {
    figure: 'limiting-bars', title: 'Which reactant runs out',
    labels: { xm: 'ξ_m', e: 'e_2' },
    caption: 'Compare the amounts only after division by the coefficients.',
  },
  'mechanical/U-1003': {
    figure: 'mole-change', title: 'Feed and product gas',
    labels: { c0: 'C_A0', ca: 'C_A', cc: 'C_C', X: 'X', R: 'R_v', e: 'ε' },
    caption: 'In a liquid the volume stays the same and only the reaction counts.',
  },
  'mechanical/U-1004': {
    figure: 'reactor-balance', title: 'Several reactions in one reactor',
    labels: { in: 'n_t0', X: 'ξ_1', S: 'X_1', p: 'n_4', u: 'n_5', r: 'n_1' },
    caption: 'Each extent moves all species of its reaction at once.',
  },
  'mechanical/U-1006': {
    figure: 'reactor-loop', title: 'Loop with purge',
    labels: { F: 'F', y: 'y_F', Fr: 'F_r', yr: 'y_R', X: 'X_s', R: 'R_f', P: 'P_g', yp: 'y_P' },
    caption: 'A small purge gives a high conversion but much inert gas in the loop.',
  },
  'mechanical/U-1007': {
    figure: 'yield-chain', title: 'Back from the product to the feed',
    labels: { F: 'F_A0', mr: 'm_r', X: 'X', S: 'S', eta: 'η_r', m: 'm_h' },
    caption: 'Conversion, selectivity and recovery multiply.',
  },
  'mechanical/U-2001': {
    figure: 'arrhenius-hill', title: 'Barrier and rate constant',
    labels: { E: 'E_a', ka: 'k_a', kb: 'k_b', ta: 't_a', tb: 't_b' },
    caption: 'The higher the barrier, the more a few degrees matter.',
  },
  'mechanical/U-2002': {
    figure: 'arrhenius-plot', title: 'Line through the tests',
    labels: { E: 'E_a', A: 'A', r2: 'r_2', kx: 'k_x' },
    caption: 'A bend in the points shows a change of the mechanism or a limit by diffusion.',
  },
  'mechanical/U-2004': {
    figure: 'decay-halves', title: 'Half-lives of a first order reaction',
    labels: { c0: 'C_A0', t1: 't_1', t2: 't_2', tx: 't_g', c: 'C_A' },
    caption: 'At second order every half-life is twice as long as the one before.',
  },
  'mechanical/U-2005': {
    figure: 'two-way-rates', title: 'On the way to equilibrium',
    labels: { rf: 'r_f', rr: 'r_r', r: 'r' },
    caption: 'The net rate is the gap between the two curves.',
  },
  'mechanical/U-2205': {
    figure: 'catalyst-hours', title: 'Gas through a catalyst bed',
    labels: { q: 'q_n', V: 'V', S: 'S_v', tau: 'τ', e: 'ε_b', W: 'W_c', qr: 'q_r' },
    caption: 'The space velocity uses the flow at standard conditions, the space time the flow in the bed.',
  },
  'mechanical/U-3001': {
    figure: 'batch-reactor', title: 'Batch reactor',
    labels: { c0: 'C_A0', c: 'C_A', t: 't', X: 'X', Xm: 'X_m' },
    caption: 'The last percent of conversion takes the most time.',
  },
  'mechanical/U-3002': {
    figure: 'rate-table', title: 'Area below the measured points',
    labels: { t: 't', X: 'Δ X' },
    caption: 'Take more points where the rate changes fast.',
  },
  'mechanical/U-3005': {
    figure: 'semi-batch-dosing', title: 'Dosing into a stirred vessel',
    labels: { q: 'q_f', cf: 'C_Bf', V0: 'V_0', r: 'r', xm: 'x_m', td: 't_d' },
    caption: 'Slower dosing or a faster reaction lowers the accumulation.',
  },
  'mechanical/U-3007': {
    figure: 'series-reaction', title: 'A turns into B, B into C',
    labels: { to: 't_o', Y: 'Y_o', k1: 'k_1', k2: 'k_2' },
    caption: 'A low conversion with recycle protects a product that reacts on.',
  },
  'mechanical/U-3101': {
    figure: 'stirred-flow', title: 'Continuous stirred tank',
    labels: { q: 'q', c0: 'C_A0', V: 'V', tau: 'τ', r: 'r_e', c: 'C_A', X: 'X' },
    caption: 'The feed is diluted at once to the outlet concentration.',
  },
  'mechanical/U-3102': {
    figure: 'stirred-row', title: 'Stirred tanks in series',
    labels: { q: 'q', c0: 'C_A0', V1: 'V_i', X1: 'X_1', X2: 'X_2', X: 'X', N: 'N' },
    caption: 'With many tanks the row behaves like a plug flow reactor.',
  },
  'mechanical/U-3201': {
    figure: 'plug-flow-tube', title: 'Plug flow reactor',
    labels: { q: 'q', c0: 'C_A0', V: 'V', X: 'X', tau: 'τ', c: 'C_A' },
    caption: 'Each slice reacts like a small batch on its way.',
  },
  'mechanical/U-3202': {
    figure: 'swelling-flow', title: 'Gas that changes its volume',
    labels: { q: 'q', c0: 'C_A0', qe: 'q_e', c: 'C_A', V: 'V', e: 'ε', tau: 't_r', X: 'X' },
    caption: 'The true residence time differs from volume over feed flow.',
  },
  'mechanical/U-3203': {
    figure: 'inverse-rate', title: 'Volumes in the diagram of the reciprocal rate',
    labels: { Vt: 'V_ct', Vp: 'V_c', Xs: 'X_s' },
    caption: 'The best split puts a stirred tank before the highest rate and a tube behind it.',
  },
  'mechanical/U-3204': {
    figure: 'tube-bundle-reactor', title: 'Parallel reactor tubes',
    labels: { q: 'q', u: 'u', L: 'L', d: 'd', N: 'N_t', dp: 'Δ p' },
    caption: 'The volume is fixed by the reaction, the diameter by speed and pressure drop.',
  },
  'mechanical/U-3206': {
    figure: 'pressure-bed', title: 'Packed bed with pressure drop',
    labels: { F: 'F_A0', W: 'W', X: 'X', p: 'π_p', r: 'r_0' },
    caption: 'Larger particles lower the pressure drop.',
  },
  'mechanical/U-4001': {
    figure: 'tracer-pulse', title: 'Pulse of tracer',
    labels: { m: 'm_T', V: 'V', q: 'q', tm: 't_m', tp: 't_p', A: 'A_C', sg: 'σ' },
    caption: 'An early peak points to a short cut, a long tail to dead corners.',
  },
  'mechanical/U-4002': {
    figure: 'tracer-step', title: 'Step of tracer',
    labels: { c0: 'C_0', tm: 't_m', t10: 't_10', t50: 't_50', t90: 't_90' },
    caption: 'The ratio of the 90 % and 10 % times shows the spread.',
  },
  'mechanical/U-4003': {
    figure: 'ideal-ages', title: 'Residence times of ideal reactors',
    labels: { tau: 'τ', sg: 'σ' },
    caption: 'Compare a measured curve with these shapes.',
  },
  'mechanical/U-4101': {
    figure: 'tank-model', title: 'Tanks in series as a model',
    labels: { tm: 't_m', sg: 'σ_2', N: 'N', k: 'k_1', X: 'X' },
    caption: 'The number of tanks need not be whole.',
  },
  'mechanical/U-4102': {
    figure: 'axial-spread', title: 'Spreading of tracer along a tube',
    labels: { u: 'u', Da: 'D_a', L: 'L', Pe: 'Pe', tau: 'τ' },
    caption: 'A narrow curve means a large Peclet number.',
  },
  'mechanical/U-4103': {
    figure: 'axial-spread', title: 'Tube with mixing along the axis',
    labels: { Pe: 'Pe', tau: 'τ', X: 'X', u: 'k_1' },
    caption: 'Mixing along the axis costs conversion, most at high conversion.',
  },
  'mechanical/U-4104': {
    figure: 'taylor-tube', title: 'Laminar flow and diffusion',
    labels: { u: 'u', d: 'd', Dm: 'D_m', Da: 'D_a', L: 'L' },
    caption: 'Slow diffusion makes the spread larger, not smaller.',
  },
  'mechanical/U-1101': {
    figure: 'gas-heat-curve', title: 'Heat capacity and enthalpy of a gas',
    labels: { cp: 'C_p', H: 'H_s', t: 't' },
    caption: 'The enthalpy rise counts from 25 °C.',
  },
  'mechanical/U-1102': {
    figure: 'enthalpy-levels', title: 'Step between reactants and products',
    labels: { h: 'Δ H', q: 'Q' },
    caption: 'A negative value means that the reaction gives off heat.',
  },
  'mechanical/U-1103': {
    figure: 'kirchhoff-square', title: 'Two ways from reactants to products',
    labels: { h: 'Δ H', hr: 'Δ H_R', t: 't', tr: 't_R', cp: 'Δ C_p' },
    caption: 'The change of the heat capacity shifts the heat of reaction.',
  },
  'mechanical/U-1105': {
    figure: 'insulated-reactor', title: 'Insulated reactor for a gas',
    labels: { t0: 't_0', X: 'X', t1: 't_1', dt: 'Δ t', F: 'F_t', Q: 'Q_c' },
    caption: 'Inert gas in the feed lowers the outlet temperature.',
  },
  'mechanical/U-1106': {
    figure: 'rise-bar', title: 'Temperature if all the heat stays inside',
    labels: { t0: 't_0', dt: 'Δ t', t1: 't_1', tg: 't_g', m: 'Δ t_g', c0: 'C_A0' },
    caption: 'Dilution lowers the rise in proportion.',
  },
  'mechanical/U-1201': {
    figure: 'vant-hoff-line', title: 'Equilibrium constant and temperature',
    labels: { K1: 'K_p', t1: 't', h: 'Δ H' },
    caption: 'The slope of the line is the heat of reaction.',
  },
  'mechanical/U-1202': {
    figure: 'vant-hoff-line', title: 'From one temperature to another',
    labels: { K1: 'K_R', K2: 'K_T', t1: 't_R', t2: 't', h: 'Δ H' },
    caption: 'The slope of the line is the heat of reaction.',
  },
  'mechanical/U-1203': {
    figure: 'gibbs-valley', title: 'Where a gas reaction stops',
    labels: { X: 'X_e', K: 'K_p', Q: 'Q_0', p: 'p' },
    caption: 'Pressure and inert gas move the lowest point.',
  },
  'mechanical/U-1204': {
    figure: 'gibbs-valley', title: 'Where a reaction in a liquid stops',
    labels: { X: 'X_e', K: 'K_c', Q: 'Q_0' },
    caption: 'An excess of one reactant moves the lowest point to the right.',
  },
  'mechanical/U-1205': {
    figure: 'adiabatic-equilibrium', title: 'End point of an insulated reactor',
    labels: { t0: 't_0', te: 't_e', X: 'X_e', Xi: 'X_i', dt: 'Δ t' },
    caption: 'Drawn for a reaction that gives off heat.',
  },
  'mechanical/U-1207': {
    figure: 'shift-bed', title: 'Water-gas shift reactor',
    labels: { co: 'F_CO', w: 'F_w', t0: 't_0', X: 'X', t1: 't_1', h: 'F_H1', y: 'y_CO', Q: 'Q' },
    caption: 'A low outlet temperature leaves less carbon monoxide.',
  },
  'mechanical/U-2003': {
    figure: 'rate-units', title: 'One rate constant in two units',
    labels: { ka: 'k_a', f: 'f_k', kb: 'k_b', t: 't', rb: 'ρ_b', n: 'n' },
    caption: 'The factor depends on the order.',
  },
  'mechanical/U-2101': {
    figure: 'rate-order-line', title: 'Order from measured rates',
    labels: { n: 'n', k: 'k', r2: 'r_2' },
    caption: 'Rates that span a wide range of concentrations fix the slope best.',
  },
  'mechanical/U-2102': {
    figure: 'integral-line', title: 'Order from a concentration against time',
    labels: { k: 'C_f', n: 'k', r2: 'r_2' },
    caption: 'Drawn for second order. A bend shows that the order is wrong.',
  },
  'mechanical/U-2201': {
    figure: 'surface-sites', title: 'Reaction on a catalyst surface',
    labels: { pa: 'p_A', pb: 'p_B', ta: 'θ_A', tb: 'θ_B', tv: 'θ_v', r: 'r_A' },
    caption: 'The coverages and the free share add up to one.',
  },
  'mechanical/U-2202': {
    figure: 'activity-decay', title: 'Activity over the time on stream',
    labels: { a: 'a', t: 't', m: 'a_m', k: 'k_d' },
    caption: 'The dashed line is the mean activity up to that time.',
  },
  'mechanical/U-3304': {
    figure: 'competing-paths', title: 'Two reactions of the same reactant',
    labels: { ca: 'C_A0', cb: 'C_B0', kd: 'k_D', ku: 'k_U', s: 'S_0', y: 'Y_P' },
    caption: 'The reaction with the higher order gains from a high concentration.',
  },
  'mechanical/U-5001': {
    figure: 'jacketed-tank', title: 'Heat balance of a cooled reactor',
    labels: { Qr: 'Q_r', Q: 'Q', t: 't', tc: 't_c', A: 'A_h', t0: 't_0', Qf: 'Q_f', U: 'U' },
    caption: 'Cold feed takes up a part of the heat.',
  },
  'mechanical/U-5002': {
    figure: 'insulated-tank', title: 'Insulated stirred tank',
    labels: { t0: 't_0', c0: 'C_A0', q: 'q', V: 'V', X: 'X', t: 't', dt: 'Δ t_ad' },
    caption: 'The whole tank works at the outlet temperature.',
  },
  'mechanical/U-5003': {
    figure: 'jacketed-tank', title: 'Cooled stirred tank',
    labels: { Qr: 'Q_r', Q: 'Q', t: 't', tc: 't_c', A: 'A_h', t0: 't_0', c0: 'C_A0', U: 'U', V: 'V', X: 'X' },
    caption: 'The area must carry away what the feed does not take up.',
  },
  'mechanical/U-5004': {
    figure: 'heat-curves', title: 'Heat released and heat removed',
    labels: { t1: 't_1', t2: 't_2', t3: 't_3' },
    caption: 'A warmer feed moves the straight line to the right until the lower crossing disappears.',
  },
  'mechanical/U-5006': {
    figure: 'hot-batch', title: 'Insulated batch',
    labels: { t0: 't_0', dt: 'Δ t_ad', tm: 't_m', th: 'θ', w: 'w_m' },
    caption: 'The marked point is where the temperature rises fastest.',
  },
  'mechanical/U-5009': {
    figure: 'dosed-cooling', title: 'Dosing at the pace of the cooling',
    labels: { F: 'F_D', tf: 't_f', A1: 'A_1', A2: 'A_2', Q1: 'Q_1', Q2: 'Q_2', t: 't', tc: 't_c' },
    caption: 'Dosing that follows the growing area is faster than a constant rate.',
  },
  'mechanical/U-5011': {
    figure: 'reflux-condenser', title: 'Boiling under reflux',
    labels: { Qr: 'Q_r', mv: 'm_v', d: 'd_r', D: 'D_v', w: 'w_r', Qc: 'Q_c', t1: 't_w1', t2: 't_w2', tb: 't_b' },
    caption: 'The riser must be wide enough for vapour and returning liquid.',
  },
  'mechanical/U-5012': {
    figure: 'scale-up-vessels', title: 'Small and large vessel',
    labels: { V1: 'V_1', V2: 'V_2', a1: 'a_1', a2: 'a_2', q1: 'q_1', q2: 'q_2' },
    caption: 'A cooling coil makes up for the missing wall.',
  },
  'mechanical/U-5101': {
    figure: 'hot-tube', title: 'Insulated tube or fixed bed',
    labels: { t0: 't_0', c0: 'C_A0', q: 'q', V: 'V', X: 'X', t: 't', dt: 'Δ t_ad' },
    caption: 'Drawn for a reaction that gives off heat.',
  },
  'mechanical/U-5103': {
    figure: 'bed-staircase', title: 'Beds with cooling in between',
    labels: { t0: 't_0', tz: 't_z', X1: 'X_1', X2: 'X_2', X: 'X' },
    caption: 'Drawn for a reaction that gives off heat.',
  },
  'mechanical/U-6001': {
    figure: 'pore-path', title: 'Winding pore in a catalyst particle',
    labels: { De: 'D_e', r: 'r_p', tau: 'τ_p', eps: 'ε_p' },
    caption: 'In narrow pores the molecules hit the wall more often than each other.',
  },
  'mechanical/U-6002': {
    figure: 'diffusivity-curve', title: 'Diffusivity and temperature',
    labels: { D1: 'D_1', D2: 'D_2', t1: 't_1', t2: 't_2' },
    caption: 'Drawn for a gas at constant pressure.',
  },
  'mechanical/U-6003': {
    figure: 'pellet-profile', title: 'Concentration inside a particle',
    labels: { cs: 'C_s', yc: 'y_c', R: 'R', eta: 'η' },
    caption: 'A large modulus means a steep curve and an idle core.',
  },
  'mechanical/U-6007': {
    figure: 'film-and-pores', title: 'Film and pores in a row',
    labels: { cb: 'C_b', ys: 'y_s', kc: 'k_c', eta: 'η', rb: 'ρ_b' },
    caption: 'Both resistances together give the overall factor.',
  },
  'mechanical/U-6008': {
    figure: 'pellet-profile', title: 'Is the inside of the particle at work',
    labels: { cs: 'C_s', R: 'R', eta: 'η', r: 'r_m' },
    caption: 'The measured rate already contains the effect of the diffusion.',
  },
  'mechanical/U-6009': {
    figure: 'film-drops', title: 'Transfer through the film',
    labels: { k: 'k_c', c: 'C_b', h: 'h', t: 't', R: 'R', dH: 'Δ H' },
    caption: 'Drawn for a reaction that gives off heat.',
  },
  'mechanical/U-6011': {
    figure: 'flow-past-particles', title: 'Flow between the particles',
    labels: { u: 'u', d: 'd_p', k: 'k_c', e: 'ε', a: 'a_c' },
    caption: 'The transfer coefficient grows with the velocity.',
  },
  'mechanical/U-6012': {
    figure: 'transfer-bed-curve', title: 'Conversion along the bed',
    labels: { u: 'u', X: 'X', L: 'L_r', L1: 'L_1', k: 'k_c' },
    caption: 'After one transfer unit 63 % has reacted.',
  },
  'mechanical/U-6101': {
    figure: 'bed-proportions', title: 'Diameter and height of the bed',
    labels: { D: 'D', H: 'H', u: 'u', p: 'Δ p' },
    caption: 'Half the diameter means four times the height.',
  },
  'mechanical/U-8002': {
    figure: 'cooling-failure-curve', title: 'Temperature after loss of cooling',
    labels: { tp: 't_p', ts: 't_s', tf: 't_f', tm: 't_m', t24: 't_24', d: 'Δ t_s' },
    caption: 'The highest temperature has to stay below both limits.',
  },
  'mechanical/U-8101': {
    figure: 'runaway-time', title: 'Self-heating up to the maximum rate',
    labels: { t: 't', q: 'q', w: 'w_0', th: 'θ_m' },
    caption: 'Most of the time passes near the start temperature.',
  },
  'mechanical/U-8107': {
    figure: 'warming-to-limit', title: 'Time to the limit temperature',
    labels: { ts: 't_s', tl: 't_l', th: 'θ_l', w: 'w_0' },
    caption: 'The dashed line is the rise at the start.',
  },
  'mechanical/U-8108': {
    figure: 'quench-pour', title: 'Cold liquid into a hot vessel',
    labels: { m2: 'm_q', t2: 't_2', t1: 't_1', tx: 't_x', V: 'V_f' },
    caption: 'The vessel must have room for the cold liquid.',
  },
  'mechanical/U-9201': {
    figure: 'catalyst-layers', title: 'Catalyst in the flue gas',
    labels: { x: 'x_N', q: 'q', t: 't', V: 'V_c', eta: 'η_N', s: 'c_s' },
    caption: 'A small part of the ammonia slips through.',
  },
  'mechanical/U-9202': {
    figure: 'reactor-tower', title: 'Layers in the reactor',
    labels: { w: 'w', hl: 'h_l', H: 'H', b: 'b', ne: 'n_e', nl: 'n_l' },
    caption: 'The space between the layers is needed for cleaning and loading.',
  },
  'mechanical/U-9204': {
    figure: 'reagent-tank', title: 'Reagent from the tank to the duct',
    labels: { Vt: 'V_t', Vs: 'V_s', ms: 'm_s', x: 'x_N', eta: 'η_N' },
    caption: 'The pump doses after the nitrogen oxides in the gas.',
  },
  'mechanical/U-9206': {
    figure: 'furnace-injection', title: 'Injection into the furnace',
    labels: { ms: 'm_s', r: 'r_u', x: 'x_N', eta: 'η_N' },
    caption: 'Only a part of the reagent reacts with the nitrogen oxides.',
  },
  'mechanical/U-9207': {
    figure: 'incinerator-recuperator', title: 'Incinerator with heat recovery',
    labels: { tw: 't_w', tp: 't_p', to: 't_o', te: 't_e', qf: 'q_f', V: 'V' },
    caption: 'Left the heat exchanger, right the combustion chamber.',
  },
  'mechanical/U-9208': {
    figure: 'catalytic-incinerator', title: 'Catalytic incinerator with heat recovery',
    labels: { tw: 't_w', tp: 't_p', to: 't_o', te: 't_e', qf: 'q_f', V: 'V_c', tb: 't_b' },
    caption: 'The burner only warms the gas; the organics burn in the bed.',
  },
  'mechanical/U-9209': {
    figure: 'explosive-share', title: 'Distance to the explosive limit',
    labels: { fL: 'f_L', fp: 'f_p', Lm: 'L_m' },
    caption: 'Air added to the gas moves it to the left.',
  },
  'mechanical/U-9301': {
    figure: 'baffled-basin', title: 'Contact basin with baffles',
    labels: { q: 'q', V: 't_h', b: 'K_a', C: 'C', t10: 't_10' },
    caption: 'The baffling factor tells how much of the volume counts.',
  },
  'mechanical/U-6301': {
    figure: 'core-in-ash', title: 'Particle with a shrinking core',
    labels: { rc: 'r_c', R: 'R', De: 'D_e', kg: 'k_g', ks: 'k_s' },
    caption: 'Drawn for a sphere.',
  },
  'mechanical/U-7201': {
    figure: 'gas-to-catalyst', title: 'From the bubble to the catalyst',
    labels: { Ce: 'C_e', y: 'y_L', k1: 'k_La', k2: 'k_c', k3: 'k_m' },
    caption: 'The largest step in the curve shows what limits the rate.',
  },
  'mechanical/U-7202': {
    figure: 'hydrogen-autoclave', title: 'Hydrogenation in a stirred vessel',
    labels: { nH: 'n_H', V: 'V', kLa: 'k_La', Qc: 'Q_c', Vb: 'V_b' },
    caption: 'Transfer or cooling sets the shortest time.',
  },
  'mechanical/U-8003': {
    figure: 'dosing-peak', title: 'Unreacted share while dosing',
    labels: { ts: 't_s', tw: 'θ_w', x: 'x_a', td: 'θ_d' },
    caption: 'A loss of cooling at the peak gives the highest temperature.',
  },
  'mechanical/U-8103': {
    figure: 'adiabatic-bomb', title: 'Sample and container in an adiabatic test',
    labels: { ms: 'm_s', mb: 'm_b', phi: 'φ', dm: 'Δ t_m', tad: 'Δ t_ad' },
    caption: 'Solid curve: measured. Dashed curve: sample alone.',
  },
  'mechanical/U-8104': {
    figure: 'heat-balance-tangent', title: 'Heat released and heat given off',
    labels: { ta: 't_ac', tn: 't_nr', d: 'Δ t_c', U: 'U' },
    caption: 'With warmer surroundings the line moves to the right and no longer meets the curve.',
  },
  'mechanical/U-8105': {
    figure: 'hot-centre', title: 'Temperature inside a resting material',
    labels: { R: 'R', ta: 't_a', dt: 'Δ t_o', rho: 'ρ' },
    caption: 'Heat can only leave by conduction.',
  },
  'mechanical/U-9001': {
    figure: 'step-growth', title: 'Chains from two kinds of units',
    labels: { Xn: 'X_n', p: 'p', r: 'r' },
    caption: 'At 90 % conversion the mean chain has only 10 units.',
  },
  'mechanical/U-9004': {
    figure: 'radical-chain', title: 'Life of a radical chain',
    labels: { Ri: 'R_i', kp: 'k_p', M0: 'M_0', kt: 'k_t' },
    caption: 'Above a growing chain, below two chains that have joined.',
  },
  'mechanical/U-9005': {
    figure: 'radical-chain', title: 'Length of a radical chain',
    labels: { Ri: 'I_0', kp: 'k_p', M0: 'M_0', kt: 'k_t', nu: 'ν', Xn: 'X_n' },
    caption: 'Two chains that join make one molecule of twice the length.',
  },
  'mechanical/U-9007': {
    figure: 'copolymer-curve', title: 'Copolymer against feed',
    labels: { f: 'f_0', F: 'F_0', fa: 'f_a' },
    caption: 'Drawn for two ratios below 1, which give an azeotrope.',
  },
  'mechanical/U-9009': {
    figure: 'polymer-kettle', title: 'Kettle with a cooling jacket',
    labels: { mM: 'm_M', tp: 't_p', Qp: 'Q_p', tc: 't_c', U: 'U' },
    caption: 'A larger kettle has less jacket per volume.',
  },
  'mechanical/U-9101': {
    figure: 'electrolysis-cell', title: 'Electrolysis cell',
    labels: { I: 'I', U: 'U_c', m: 'm', eta: 'η' },
    caption: 'Drawn for a metal that grows on the cathode.',
  },
  'mechanical/U-9102': {
    figure: 'plate-channel', title: 'Flow between plate electrodes',
    labels: { C0: 'C_0', Ce: 'C_e', A: 'A_e', k: 'k_e', j0: 'j_0', je: 'j_e' },
    caption: 'Drawn for plug flow.',
  },
  'mechanical/U-9105': {
    figure: 'cell-stack', title: 'Cells in series with a rectifier',
    labels: { N: 'N_s', A: 'A_c', U: 'U_l', I: 'I_l', P: 'P_g' },
    caption: 'Drawn for one line.',
  },
  'mechanical/U-2103': {
    figure: 'rate-order-line', title: 'Rates against one concentration',
    labels: { n: 'a', k: 'k', r2: 'r_2' },
    caption: 'Drawn for one reactant; the others have lines of their own.',
  },
  'mechanical/U-2104': {
    figure: 'rate-order-line', title: 'Rates from the steady states',
    labels: { n: 'n', k: 'k', r2: 'r_2' },
    caption: 'Each point is one steady state of the reactor.',
  },
  'mechanical/U-3004': {
    figure: 'batch-tangent', title: 'When to stop a batch',
    labels: { ti: 't_i', t: 't_1', X: 'X_1' },
    caption: 'A longer idle time moves the point to the right.',
  },
  'mechanical/U-3103': {
    figure: 'unequal-tanks', title: 'Two tanks of different size',
    labels: { q: 'q', t1: 'τ_1', t2: 'τ_2', y1: 'y_1', X: 'X' },
    caption: 'Drawn for an order above 1.',
  },
  'mechanical/U-3105': {
    figure: 'start-up-curve', title: 'Concentration after the start',
    labels: { Cs: 'C_s', Ce: 'C_e', tf: 't_f', Ct: 'C_t' },
    caption: 'Drawn for a tank filled with solvent.',
  },
  'mechanical/U-3207': {
    figure: 'laminar-tube', title: 'Laminar flow in a reactor tube',
    labels: { q: 'q', Xc: 'X_c', X: 'X', tau: 'τ' },
    caption: 'The velocity in the middle is twice the mean.',
  },
  'mechanical/U-3303': {
    figure: 'tube-with-recycle', title: 'Tubular reactor with recycle',
    labels: { q: 'q', Xi: 'X_i', tau: 'τ', X: 'X', R: 'R' },
    caption: 'The recycle leaves the composition of the outlet as it is.',
  },
  'mechanical/U-4108': {
    figure: 'bypass-tank', title: 'Bypass and dead zone',
    labels: { b: 'β', a: 'α', Xm: 'X_m', X: 'X_r' },
    caption: 'Dashed: the part of the flow that passes by.',
  },
  'mechanical/U-5005': {
    figure: 'swinging-reactor', title: 'After a small disturbance',
    labels: { t: 't', tp: 't_p' },
    caption: 'Blue: stable. Red: unstable.',
  },
  'mechanical/U-5013': {
    figure: 'outer-cooler', title: 'Cooling by an external loop',
    labels: { tr: 't_r', qu: 'q_u', tb: 't_b', t1: 't_1', t2: 't_2', A: 'A_h', V: 'V' },
    caption: 'Drawn for counterflow.',
  },
  'mechanical/U-5105': {
    figure: 'cold-shot-beds', title: 'Cold gas between two beds',
    labels: { Fb: 'F_b', tb: 't_b', Fc: 'F_c', tn: 't_n', to: 't_o' },
    caption: 'The feed splits into the main flow and the cold gas.',
  },
  'mechanical/U-5106': {
    figure: 'best-temperature', title: 'Rate at one conversion',
    labels: { to: 't_o', te: 't_e', r: 'r_o' },
    caption: 'At the equilibrium temperature the rate is zero.',
  },
  'mechanical/U-6010': {
    figure: 'bent-arrhenius', title: 'Rate and temperature with pore diffusion',
    labels: { E: 'E', Ea: 'E_a' },
    caption: 'Dashed: the rate without the resistance of the pores.',
  },
  'mechanical/U-6110': {
    figure: 'coke-burning-bed', title: 'Burning the coke off a bed',
    labels: { tg: 't_g', y: 'y_O2', to: 't_o', mK: 'm_K' },
    caption: 'More oxygen makes the zone hotter.',
  },
  'mechanical/U-6201': {
    figure: 'bubble-bed', title: 'Bubbles in a fluidized bed',
    labels: { u0: 'u_0', db: 'd_b', ub: 'u_b', D: 'D_t', h: 'h', us: 'u_s' },
    caption: 'Between the bubbles the solids sink.',
  },
  'mechanical/U-6304': {
    figure: 'shrinking-sphere', title: 'A particle that dissolves',
    labels: { d0: 'd_0', d: 'd', D: 'D_f', k: 'k_s', t: 'θ' },
    caption: 'Small particles vanish ever faster.',
  },
  'mechanical/U-6306': {
    figure: 'mixed-sizes', title: 'Particles of several sizes after the same time',
    labels: { Xl: 'X_l', t: 'θ', X: 'X_m' },
    caption: 'Dark: the core that has not reacted yet.',
  },
  'mechanical/U-8001': {
    figure: 'runaway-grades', title: 'Temperature in a runaway',
    labels: { d: 'Δ t_ad', th: 'θ_m' },
    caption: 'Drawn without any heat loss.',
  },
  'mechanical/U-8005': {
    figure: 'hazard-ladders', title: 'Five classes by the order of four temperatures',
    labels: { tp: 't_p', ts: 't_s', tm: 't_m', td: 't_24' },
    caption: 'Arrow: from the process temperature to the highest temperature of the wanted reaction.',
  },
  'mechanical/U-8206': {
    figure: 'dump-tank', title: 'Emptying a reactor into cold liquid',
    labels: { me: 'm_e', te: 't_e', mq: 'm_q', tx: 't_x', VT: 'V_T' },
    caption: 'The pipe ends well below the surface.',
  },
  'mechanical/U-9003': {
    figure: 'branched-net', title: 'Net of monomers with three groups',
    labels: { fA: 'f_A', p: 'p_c' },
    caption: 'Dashed: the net goes on.',
  },
  'mechanical/U-9006': {
    figure: 'decay-halves', title: 'Initiator left over the time',
    labels: { c0: 'I_0', t1: 'θ_h', tx: 'θ_t', c: 'f_I' },
    caption: 'After each half-life half of the rest is gone.',
  },
  'mechanical/U-9104': {
    figure: 'cell-with-tank', title: 'Cell with a recirculated tank',
    labels: { C: 'C', V: 'V', q: 'q', Xp: 'X_p', I: 'I_0', A: 'A' },
    caption: 'The tank holds nearly all of the solution.',
  },
  'mechanical/U-9106': {
    figure: 'voltage-stack', title: 'Parts of the cell voltage',
    labels: { Ur: 'U_r', ea: 'η_a', ec: 'η_c', Uo: 'U_o', Uk: 'U_k', U: 'U_c', Uh: 'U_h' },
    caption: 'Drawn for a cell that must be cooled.',
  },
  'mechanical/U-1005': {
    figure: 'element-grid', title: 'Species and their atoms',
    labels: { N: 'N_s', r: 'r_a' },
    caption: 'Three of the four rows are independent, so one reaction remains.',
  },
  'mechanical/U-1008': {
    figure: 'mixed-feed', title: 'Two solutions form one feed',
    labels: { q: 'q', CA: 'C_A0', CB: 'C_B0', t: 't_0' },
    caption: 'Drawn for two streams; more can be entered.',
  },
  'mechanical/U-1104': {
    figure: 'hess-triangle', title: 'Heat of reaction by way of burning',
    labels: { H: 'Δ H' },
    caption: 'Drawn for a reaction that takes up heat or gives it off alike.',
  },
  'mechanical/U-1107': {
    figure: 'heater-reactor-cooler', title: 'Heat around a reactor',
    labels: { Qh: 'Q_h', Qr: 'Q_r', Qc: 'Q_c' },
    caption: 'The products can warm the feed instead of a heater.',
  },
  'mechanical/U-1210': {
    figure: 'falling-equilibrium', title: 'Equilibrium of the oxidation of sulfur dioxide',
    labels: { X: 'X_e', t: 't', Xt: 'X_t', th: 't_h' },
    caption: 'Below the highest temperature the wanted conversion can be reached.',
  },
  'mechanical/U-1212': {
    figure: 'carbon-deposit', title: 'Carbon on a catalyst',
    labels: { y1: 'y_1', y2: 'y_2', t: 't', p: 'p', a: 'a_h' },
    caption: 'Black: solid carbon.',
  },
  'mechanical/U-2006': {
    figure: 'saturation-curve', title: 'Rate of an enzyme reaction',
    labels: { Vm: 'V_m', KM: 'K_M', Va: 'V_a', Ka: 'K_a' },
    caption: 'Red: without an inhibitor. Blue: with one.',
  },
  'mechanical/U-2007': {
    figure: 'rate-hump', title: 'Rate over the conversion',
    labels: { r0: 'r_0', rm: 'r_m', Xm: 'X_m' },
    caption: 'A stirred tank at the top of the curve followed by a tube is best.',
  },
  'mechanical/U-2105': {
    figure: 'peak-shift', title: 'Peaks at several heating rates',
    labels: { ph: 'φ_2', tm: 't_m' },
    caption: 'Dashed: the peak at the other heating rate.',
  },
  'mechanical/U-2203': {
    figure: 'rising-temperature', title: 'Temperature over the run',
    labels: { t0: 't_0', tn: 't_n', tr: 't_r' },
    caption: 'The conversion stays the same all the time.',
  },
  'mechanical/U-2204': {
    figure: 'run-length', title: 'Conversion over the run',
    labels: { Xs: 'X_s', X: 'X', tr: 't_r', W: 'W' },
    caption: 'Red: the charge that lasts until the end of the run.',
  },
  'mechanical/U-3003': {
    figure: 'temperature-history', title: 'Temperature of a batch',
    labels: { tR: 't_R', tg: 't_g', te: 't_e' },
    caption: 'Shaded: the time at the reference temperature that does the same.',
  },
  'mechanical/U-3104': {
    figure: 'parallel-tanks', title: 'Two tanks side by side',
    labels: { q: 'q', Xh: 'X_h', Xl: 'X_l', X: 'X' },
    caption: 'The best split gives both tanks the same space time.',
  },
  'mechanical/U-3106': {
    figure: 'slurry-overflow', title: 'Slurry tank with a thin outlet',
    labels: { q: 'q', Cf: 'C_f', V: 'V', Ct: 'C_t', Co: 'C_o' },
    caption: 'Drawn for an outlet with fewer solids than the content.',
  },
  'mechanical/U-4005': {
    figure: 'tracer-dose-peak', title: 'Tracer and detection limit',
    labels: { Cp: 'C_p', Cd: 'C_d', tp: 't_p', tg: 't_g', dt: 'Δ t_s' },
    caption: 'Dots: the samples.',
  },
  'mechanical/U-4106': {
    figure: 'segregated-portions', title: 'Portions that do not mix',
    labels: { tm: 't_m', Xs: 'X_s' },
    caption: 'The outlet is the mean of all portions.',
  },
  'mechanical/U-4110': {
    figure: 'feed-plume', title: 'Feed entering a stirred tank',
    labels: { C: 'C_A0', th: 'θ_m', X: 'X_m' },
    caption: 'Red: feed that is not mixed yet.',
  },
  'mechanical/U-5112': {
    figure: 'diluted-bed', title: 'Inert packing in the hot part',
    labels: { x: 'x_i', d: 'd_t', q: 'q_w', dt: 'Δ t_a' },
    caption: 'White: inert pieces of the same size.',
  },
  'mechanical/U-6005': {
    figure: 'reversible-pellet', title: 'Concentrations inside a particle',
    labels: { Cs: 'C_s', Ce: 'C_e', R: 'R', Cp: 'C_p' },
    caption: 'Red: reactant. Blue: product.',
  },
  'mechanical/U-6105': {
    figure: 'honeycomb-channels', title: 'Honeycomb with square channels',
    labels: { d: 'd_h', w: 'δ_w', u: 'u_c', L: 'L' },
    caption: 'The gas must reach the wall to react.',
  },
  'mechanical/U-6107': {
    figure: 'moving-bed', title: 'Catalyst moving through the reactor',
    labels: { U: 'U_s', F: 'F_A0', W: 'W', a: 'a_e', X: 'X' },
    caption: 'Gas and catalyst flow in the same direction.',
  },
  'mechanical/U-6108': {
    figure: 'riser-pipe', title: 'Riser with a coking catalyst',
    labels: { ug: 'u_g', up: 'u_p', L: 'L', X: 'X', a: 'a_e' },
    caption: 'Dark: catalyst with coke.',
  },
  'mechanical/U-6205': {
    figure: 'bubble-phases', title: 'Bubble, cloud and solids',
    labels: { ub: 'u_b', Kbc: 'K_bc', Kce: 'K_ce', h: 'h' },
    caption: 'Gas that stays in the bubble passes the bed unused.',
  },
  'mechanical/U-6303': {
    figure: 'three-limits', title: 'Three limits of the shrinking core',
    labels: { X: 'X_2', tau: 't_2' },
    caption: 'Dots: a test in which the reaction controls.',
  },
  'mechanical/U-6308': {
    figure: 'lime-pressure', title: 'Limestone and lime',
    labels: { pe: 'p_e', t: 't', pC: 'p_C', td: 't_d' },
    caption: 'Below the curve the stone breaks down.',
  },
  'mechanical/U-7001': {
    figure: 'aerated-column', title: 'Bubble column',
    labels: { u: 'u_G', d: 'd_c', H0: 'H_0', Hg: 'H_g' },
    caption: 'Dashed: the level without gas.',
  },
  'mechanical/U-7002': {
    figure: 'two-regimes', title: 'Even and churning flow',
    labels: { ut: 'u_t', H: 'H_0' },
    caption: 'The transition is gradual in a real column.',
  },
  'mechanical/U-7003': {
    figure: 'bubble-swarm', title: 'Bubble size and area',
    labels: { db: 'd_b', e: 'ε_G', a: 'a_G' },
    caption: 'Both boxes hold about the same share of gas.',
  },
  'mechanical/U-7004': {
    figure: 'bubble-film-profile', title: 'From the bubble into the liquid',
    labels: { Cs: 'C_s', Cb: 'C_b', b: 'β_A' },
    caption: 'The coefficient counts per volume of the column.',
  },
  'mechanical/U-7203': {
    figure: 'three-phase-bed', title: 'Bed lifted by liquid and gas',
    labels: { uL: 'u_L', uG: 'u_G', H: 'H_b', D: 'D_t', eS: 'ε_S' },
    caption: 'The solids end at the top of the bed.',
  },
  'mechanical/U-7204': {
    figure: 'reacting-drop', title: 'A drop in the reacting liquid',
    labels: { d: 'd_s', Ci: 'C_i', kL: 'k_L', k: 'k_1' },
    caption: 'The reaction runs only outside the drop.',
  },
  'mechanical/U-9203': {
    figure: 'layer-renewal', title: 'Activity over the hours',
    labels: { K0: 'K_o', K: 'K', th: 'θ_h', tl: 'θ_l' },
    caption: 'Drawn for one layer renewed out of several.',
  },
  'mechanical/U-9302': {
    figure: 'disinfection-steps', title: 'Steps in a row',
    labels: { CT: 'CT', LG: 'L_G', LV: 'L_V' },
    caption: 'Each step has its own disinfectant, temperature and pH.',
  },
  'mechanical/U-9304': {
    figure: 'credited-dose', title: 'Dose of the test and dose credited',
    labels: { DR: 'D_R', DV: 'D_V', Dq: 'D_q', f: 'f_V' },
    caption: 'Dashed: what bias and uncertainty take away.',
  },
  'mechanical/U-9305': {
    figure: 'lamp-pipe', title: 'Ultraviolet lamp in a pipe',
    labels: { P: 'P', q: 'q', g1: 'γ_1', g2: 'γ_2' },
    caption: 'A batch tank with a lamp is counted by its time.',
  },
  'mechanical/U-9306': {
    figure: 'light-through-layer', title: 'Light in a layer of solution',
    labels: { P: 'P_e', l: 'l_p', C: 'C_0', f: 'f_a' },
    caption: 'Yellow: light still on its way.',
  },
  'mechanical/U-8201': {
    figure: 'runaway-vent', title: 'Reactor that boils up into its vent',
    labels: { m: 'm_0', p: 'p_m', q: 'q_m', A: 'A' },
    caption: 'The pressure may rise above the set pressure for a short time.',
  },
  'mechanical/U-8202': {
    figure: 'runaway-vent', title: 'Reactor that boils up into its vent',
    labels: { m: 'm_0', p: 'p_s', q: 'q_s', A: 'A' },
    caption: 'The heat release at the set pressure decides the area.',
  },
  'mechanical/U-8203': {
    figure: 'gassy-vent', title: 'Reaction that makes gas',
    labels: { m: 'm_0', p: 'p_m', Vg: 'V_g', A: 'A', a0: 'α_0' },
    caption: 'The gas takes liquid with it through the vent.',
  },
  'mechanical/U-8205': {
    figure: 'heated-vessel-vent', title: 'Vessel heated from outside',
    labels: { m: 'm_0', Q: 'Q', A: 'A', aD: 'α_D', w: 'w_v' },
    caption: 'Drawn after the separation, when only vapour leaves.',
  },
  'mechanical/U-8106': {
    figure: 'package-cooling', title: 'Test vessel and package',
    labels: { t1: 't_1', w1: 'ω_1', t2: 't_2', w2: 'ω_2', b1: 'b_1', b2: 'b_2' },
    caption: 'Drawn for a drum; box and sphere are possible too.',
  },
  'mechanical/U-7102': {
    figure: 'trickle-bed', title: 'Trickle bed',
    labels: { L: 'L', G: 'G', H: 'H', dp: 'd_p', dpz: 'Δ p_L' },
    caption: 'Gas and liquid flow down together.',
  },
  'mechanical/U-7103': {
    figure: 'wetted-particles', title: 'Liquid between the particles',
    labels: { L: 'L', G: 'G', d: 'd_p', e: 'ε_1' },
    caption: 'The liquid fills only a part of the gaps.',
  },
  'mechanical/U-7104': {
    figure: 'wetted-particles', title: 'Liquid on the particles',
    labels: { L: 'L', d: 'd_p', e: 'η_W' },
    caption: 'The dry side gets no liquid and reacts differently.',
  },
  'mechanical/U-7101': {
    figure: 'three-phase-steps', title: 'Way of the gas to the catalyst',
    labels: { CG: 'C_G', kG: 'k_G·a', kL: 'k_L·a', kc: 'k_c·a', Cs: 'C_s', k: 'k' },
    caption: 'The step with the largest drop limits the rate.',
  },
  'mechanical/U-6103': {
    figure: 'axial-mixing', title: 'Mixing along a packed bed',
    labels: { H: 'H_m', dp: 'd_p', X: 'X', Pe: 'Pe_p' },
    caption: 'The longer the bed, the less the mixing matters.',
  },
  'mechanical/U-7010': {
    figure: 'airlift-loop', title: 'Airlift with riser and downcomer',
    labels: { uG: 'u_G', H: 'H', eR: 'ε_R', eD: 'ε_d', uR: 'u_Lr', uD: 'u_Ld' },
    caption: 'Only the riser is aerated.',
  },
  'mechanical/U-7005': {
    figure: 'foaming-column', title: 'Bubble column with molten wax',
    labels: { u: 'u_G', d: 'd_c', H0: 'H_0', HG: 'H_G', e: 'ε_G' },
    caption: 'Drawn with foam; at high velocity it can break down.',
  },
  'mechanical/U-7006': {
    figure: 'solids-over-height', title: 'Solids in a slurry bubble column',
    labels: { u: 'u_G', HG: 'H_G', CB: 'C_B', CT: 'C_T', Cx: 'C_x' },
    caption: 'The heavier the grains, the steeper the curve.',
  },
  'mechanical/U-5109': {
    figure: 'hot-spot-limit', title: 'Hot spot in a wide and a narrow tube',
    labels: { tK: 't_K', th: 't_h', d2: 'd_2' },
    caption: 'The largest tube just keeps the hot spot below the limit.',
  },
  'mechanical/U-9211': {
    figure: 'regenerative-oxidizer', title: 'Regenerative thermal oxidizer',
    labels: { q: 'q_N', t1: 't_1', tP: 't_P', tK: 't_K', QF: 'Q_F', t2: 't_2', V: 'V_C' },
    caption: 'Drawn with two beds; three avoid the puff at the change.',
  },
  'mechanical/V-1002': {
    figure: 'vessel-level', title: 'Liquid column above a component',
    labels: { h: 'h', Ptop: 'P_top', Pc: 'P_c' },
    caption: 'The component, here the lowest point of the bottom head, sees the pressure at the top of the vessel plus the head of the liquid column h above it.',
  },
  'mechanical/V-1011': {
    figure: 'vessel-head', title: 'Head on a shell',
    labels: { D: 'D', h: 'h_i' },
    caption: 'Section along the vessel axis, drawn for an ellipsoidal head. The volume and the area are those inside the head beyond the tangent line; a straight flange is added when given.',
  },
  'mechanical/V-1012': {
    figure: 'vessel-level', title: 'Partly filled horizontal vessel',
    labels: { D: 'D', Lt: 'L_t', hz: 'h_l' },
    caption: 'The liquid level is measured from the lowest point inside the shell. The length is between the tangent lines; the heads beyond them are added by their shape.',
  },
  'mechanical/V-1013': {
    figure: 'vessel-level', title: 'Partly filled vertical vessel',
    labels: { D: 'D', Lt: 'L_t', hl: 'h_l' },
    caption: 'The liquid level is measured from the lowest point inside the bottom head. The shell length is between the tangent lines of the two heads.',
  },
  'mechanical/V-1305': {
    figure: 'pipe-section', title: 'Cylindrical shell checked at the test pressure',
    labels: { d: 'D_i', t: 'δ_e' },
    caption: 'Cross-section of the shell. The test stress is found with the inside diameter and the effective thickness: the nominal thickness less the corrosion allowance and the negative plate tolerance.',
  },
  'mechanical/V-2001': {
    figure: 'pipe-section', title: 'Cross section of a thin shell',
    labels: { t: 't' },
    caption: 'Section across a cylinder or through the centre of a sphere. In a thin shell the wall is small against the radius and the stress is taken as uniform through it.',
  },
  'mechanical/V-2002': {
    figure: 'pipe-section', title: 'Cross section of the shell',
    labels: { D: 'D_o', d: 'D', t: 't' },
    caption: 'Give either the inside or the outside diameter. With the inside diameter the radius in the formula is taken in the corroded condition.',
  },
  'mechanical/V-2003': {
    figure: 'pipe-section', title: 'Section through the centre of the sphere',
    labels: { D: 'D_o', d: 'D', t: 't' },
    caption: 'Give either the inside or the outside diameter. With the inside diameter the radius in the formula is taken in the corroded condition.',
  },
  'mechanical/V-2004': {
    figure: 'pipe-section', title: 'Cross section of a thick shell',
    labels: { D: 'D_o', d: 'D', t: 't' },
    caption: 'In a thick shell the stress is highest at the bore and falls towards the outside, so the wall is sized from the ratio of the outside to the inside radius.',
  },
  'mechanical/V-2016': {
    figure: 'pipe-section', title: 'Cross section of the wall',
    labels: { d: 'D_i', t: 't' },
    caption: 'Heat flows radially through the wall. The hotter surface is held back by the colder one and goes into compression; the colder surface goes into tension.',
  },
  'mechanical/V-2101': {
    figure: 'vessel-head', title: 'Ellipsoidal head on a shell',
    labels: { D: 'D', Do: 'D_o', h: 'h', t: 't', P: 'P' },
    caption: 'Section along the vessel axis. The depth h is measured from the tangent line to the crown, without the straight flange; the standard 2:1 head has h equal to a quarter of the diameter.',
  },
  'mechanical/V-2102': {
    figure: 'vessel-head', title: 'Torispherical head on a shell',
    labels: { L: 'L', r: 'r', Do: 'D_o', t: 't', P: 'P' },
    caption: 'Section along the vessel axis. The head is a spherical crown of radius L joined to the shell by a knuckle of radius r; both are inside radii. The sharper the knuckle, the higher the stress in it.',
  },
  'mechanical/V-2103': {
    figure: 'vessel-head', title: 'Hemispherical head on a shell',
    labels: { D: 'D', Do: 'D_o', t: 't', P: 'P' },
    caption: 'Section along the vessel axis. The head is half a sphere of the shell diameter and needs about half the shell thickness; the drawing shows equal thicknesses for simplicity.',
  },
  'mechanical/V-2201': {
    figure: 'vessel-cone', title: 'Conical section between two shells',
    labels: { D: 'D', Do: 'D_o', alpha: 'α', t: 't', P: 'P' },
    caption: 'Section along the vessel axis. The thickness is found at the large end, where the cone is widest; α is half the apex angle, measured from the axis.',
  },
  'mechanical/V-2301': {
    figure: 'flat-cover', title: 'Section through the flat head',
    labels: { d: 'd', t: 't', P: 'P' },
    caption: 'The head is a circular plate of diameter d bent by the pressure. How its edge is held by the shell sets the factor C; the diameter d is defined with each attachment sketch of the code.',
  },
  'mechanical/V-2302': {
    figure: 'flat-cover', title: 'Section through the bolted cover',
    labels: { d: 'd', t: 't', P: 'P', hG: 'h_G' },
    caption: 'The bolts pull the rim of the cover down outside the gasket, which adds an edge moment of the bolt load times the arm h_G to the bending by the pressure.',
  },
  'mechanical/V-2311': {
    figure: 'flat-cover', title: 'Section through the circular plate',
    labels: { a: 'a', t: 't', P: 'q', W: 'W' },
    caption: 'A plate of radius a under uniform pressure q or a central force W. The edge is either free to rotate (simply supported, as drawn) or fixed (clamped).',
  },
  'mechanical/V-2601': {
    figure: 'pipe-section', title: 'Cross section of a thick cylinder',
    labels: { D: 'D_o', d: 'D_i' },
    caption: 'Yielding starts at the bore and spreads outward as the pressure rises; when it reaches the outside the whole wall is plastic. Only the ratio of the two diameters matters.',
  },
  'mechanical/V-3013': {
    figure: 'pipe-section', title: 'Cross section of the shell',
    labels: { D: 'D_o', t: 't' },
    caption: 'Under external pressure the round section buckles into lobes: two for a long cylinder, more the closer the supports are.',
  },
  'mechanical/H-1001': {
    figure: 'layered-wall', title: 'Temperature through the wall',
    labels: { t1: 't_1', t2: 't_2', ts1: 't_s1', ts2: 't_s2', b1: 't_b1', b2: 't_b2', q: 'q_A', h1: 'h_1', h2: 'h_2', R: 'R_w' },
    caption: 'The same heat passes every layer, so the temperature falls most where the resistance is largest.',
  },
  'mechanical/H-1002': {
    figure: 'layered-ring', title: 'Layers around a tube',
    labels: { ti: 't_i', to: 't_o', Di: 'D_i', Do: 'D_o', si: 't_si', so: 't_so', b: 't_b1', Q: 'Q', hi: 'h_i', ho: 'h_o' },
    caption: 'The area grows with the radius, so the inner layers count more than the outer ones.',
  },
  'mechanical/H-1003': {
    figure: 'layered-ring', title: 'Section through a sphere',
    labels: { ti: 't_i', to: 't_o', Di: 'D_i', Do: 'D_o', si: 't_si', so: 't_so', b: 't_b1', Q: 'Q', hi: 'h_i', ho: 'h_o' },
    caption: 'The area grows with the square of the radius. Further insulation helps less and less.',
  },
  'mechanical/H-1004': {
    figure: 'bent-profile', title: 'A conductivity that rises with the temperature',
    labels: { t1: 't_1', t2: 't_2', tm: 't_m', tc: 't_mc', k1: 'k_1', k2: 'k_2', d: 'd', q1: 'q_1', q2: 'q_2' },
    caption: 'Where the material is hot it conducts better and the line is flatter. The dashed line has a constant conductivity.',
  },
  'mechanical/H-1005': {
    figure: 'parallel-paths', title: 'Two paths through the wall',
    labels: { q: 'q_A', Ra: 'R_a', Rb: 'R_b', fb: 'f_b', R1: 'R_1', R2: 'R_2' },
    caption: 'If the paths do not exchange heat the resistance is highest. If each plane has one temperature it is lowest.',
  },
  'mechanical/H-1006': {
    figure: 'tapered-strut', title: 'Heat along a leg',
    labels: { A1: 'A_1', A2: 'A_2', t1: 't_1', t2: 't_2', tm: 't_m', L: 'L', Q: 'Q_1' },
    caption: 'The thin end holds back the most heat, so the temperature falls fastest there.',
  },
  'mechanical/H-1007': {
    figure: 'insulation-pins', title: 'Pins through the insulation',
    labels: { d: 'd', df: 'd_f', ki: 'k_i', kf: 'k_f', q: 'q_A', R1: 'R_1' },
    caption: 'Steel conducts about a thousand times better than insulation. A share of 0.1 % already doubles the conductivity.',
  },
  'mechanical/H-1101': {
    figure: 'heated-slab', title: 'Temperature across the plate',
    labels: { L: 'L', qv: 'q_v', tm: 't_m', ts: 't_s', tf: 't_f', x: 'x', tx: 't_x', q: 'q_A' },
    caption: 'Cooled on both faces, the middle is the hottest. The rise grows with the square of the thickness.',
  },
  'mechanical/H-1102': {
    figure: 'heated-round', title: 'Temperature across a rod or tube',
    labels: { Do: 'D_o', Di: 'D_i', qv: 'q_v', tm: 't_m', ts: 't_s', tf: 't_f', Dx: 'D_x', tx: 't_x', q: 'q_A' },
    caption: 'The axis of a rod is the hottest place. In a tube it is the face that is not cooled.',
  },
  'mechanical/H-1103': {
    figure: 'heated-round', title: 'Temperature across a ball',
    labels: { Do: 'D_o', qv: 'q_v', tm: 't_m', ts: 't_s', tf: 't_f', Dx: 'D_x', tx: 't_x', q: 'q_A' },
    caption: 'The middle is the hottest. Twice the diameter means four times the rise inside.',
  },
  'mechanical/H-1105': {
    figure: 'heated-slab', title: 'The hottest plane moves to the weaker cooling',
    labels: { L: 'L', qv: 'q_v', tm: 't_m', ts1: 't_s1', ts2: 't_s2', t1: 't_1', t2: 't_2', xm: 'x_m', q1: 'q_1', q2: 'q_2' },
    caption: 'Heat leaves on both sides of the hottest plane. How much goes each way depends on fluids and coefficients.',
  },
  'mechanical/H-1301': {
    figure: 'straight-fin', title: 'Temperature along a fin',
    labels: { L: 'L', d: 'd', t0: 't_0', te: 't_e', tf: 't_f', x: 'x', tx: 't_x', h: 'h', Q: 'Q' },
    caption: 'The heat enters at the root and leaves through the sides. The farther from the root, the less a piece of the fin helps.',
  },
  'mechanical/H-1302': {
    figure: 'straight-fin', title: 'What a longer fin still adds',
    labels: { L: 'L', d: 'd', h: 'h' },
    caption: 'Once the end of the fin has almost the temperature of the fluid, more length brings nothing.',
  },
  'mechanical/H-1303': {
    figure: 'finned-wall', title: 'Fins on the outer side',
    labels: { ti: 't_i', to: 't_o', tr: 't_r', Ri: 'R_i', Af: 'A_f', Ab: 'A_b', hf: 'h_f', hb: 'h_b', L: 'L', d: 'd', Q: 'Q' },
    caption: 'The fins count with their efficiency, the wall between them counts in full.',
  },
  'mechanical/H-1306': {
    figure: 'straight-fin', title: 'A rod between two walls',
    labels: { L: 'L', t1: 't_1', t2: 't_2', te: 't_e', tf: 't_f', xe: 'x_e', h: 'h', Q: 'Q_1', Q2: 'Q_2' },
    caption: 'Both ends feed the heat that the sides give off, so the coldest place lies in between.',
  },
  'mechanical/H-2001': {
    figure: 'lumped-body', title: 'A heated body warms up',
    labels: { t: 't', P: 'P', G: 'Q_l', tf: 't_f', ti: 't_i', te: 't_e', tau: 'τ' },
    caption: 'The warmer the body gets, the more it loses, until the loss equals the power of the heater.',
  },
  'mechanical/H-2002': {
    figure: 'lumped-body', title: 'A hot body cools by radiation and convection',
    labels: { t: 't', Q: 'Q_0', tf: 't_f', tr: 't_r', ti: 't_i', te: 't_e', tau: 'τ' },
    caption: 'Radiation grows with the fourth power of the temperature, so the cooling is quick at first and slow later.',
  },
  'mechanical/H-2003': {
    figure: 'sensor-lag', title: 'The sensor follows late',
    labels: { ta: 't_a', t: 't', lag: 'τ_l', da: 'Δ t_f', db: 'Δ t_b' },
    caption: 'A slow sensor shows a smaller swing and shows it later than the surroundings.',
  },
  'mechanical/H-2004': {
    figure: 'plate-cooling', title: 'Temperature through the plate at three times',
    labels: { ti: 't_i', tm: 't_m', ts: 't_s', tf: 't_f', L: 'L', x: 'x', tx: 't_x', h: 'h', q: 'q_A' },
    caption: 'The surfaces cool first. Later the shape of the curve stays and only its height falls.',
  },
  'mechanical/H-2005': {
    figure: 'round-cooling', title: 'Temperature across the bar at three times',
    labels: { D: 'D', Dx: 'D_x', ti: 't_i', tm: 't_m', ts: 't_s', tf: 't_f', h: 'h' },
    caption: 'The core lags behind the surface. How far depends on the Biot number.',
  },
  'mechanical/H-2006': {
    figure: 'round-cooling', title: 'Temperature across the ball at three times',
    labels: { D: 'D', Dx: 'D_x', ti: 't_i', tm: 't_m', ts: 't_s', tf: 't_f', h: 'h' },
    caption: 'A ball has the most surface for its volume, so it cools faster than a bar or a plate of the same thickness.',
  },
  'mechanical/H-2007': {
    figure: 'short-bodies', title: 'Bodies cooled on all sides',
    labels: { D: 'D', tm: 't_m', a: 'a', b: 'b', L: 'L', tc: 't_c' },
    caption: 'Each pair of faces adds its own share. The corners change first, the middle last.',
  },
  'mechanical/H-2008': {
    figure: 'plate-cooling', title: 'Waiting for the middle',
    labels: { ti: 't_i', tm: 't_m', ts: 't_s', tf: 't_f', L: 'D', h: 'h' },
    caption: 'The middle is the last to reach the target, the surface the first.',
  },
  'mechanical/H-2009': {
    figure: 'plate-cooling', title: 'Heat that has left the body',
    labels: { ti: 't_i', tf: 't_f', L: 'D', h: 'h', q: 'q_A' },
    caption: 'The area between the first line and the present curve is the heat given off so far.',
  },
  'mechanical/H-2101': {
    figure: 'thick-body', title: 'The change moves inwards',
    labels: { tf: 't_f', ts: 't_s', ti: 't_i', x: 'x', tx: 't_x', d: 'δ', h: 'h', q: 'q_A' },
    caption: 'The depth that feels the change grows with the square root of the time.',
  },
  'mechanical/H-2102': {
    figure: 'contact-pair', title: 'Two bodies touch',
    labels: { t1: 't_1', t2: 't_2', tc: 't_c', e1: 'e_1', e2: 'e_2', x: 'x', tx: 't_x' },
    caption: 'The contact takes a temperature closer to the body with the higher effusivity and keeps it.',
  },
  'mechanical/H-2103': {
    figure: 'ground-wave', title: 'Swing at the surface and below',
    labels: { dt0: 'Δ t_0', tm: 't_m', x: 'x', th: 't_h', tn: 't_n' },
    caption: 'Deeper down the swing is smaller and comes later. The dashed lines show its limits.',
  },
  'mechanical/H-2104': {
    figure: 'ground-wave', title: 'Ground temperature in winter and summer',
    labels: { dt0: 'Δ t_0', tm: 't_m', x: 'x', th: 't_h', tn: 't_n', pipe: 't_x' },
    caption: 'Some metres down the ground keeps nearly the mean temperature of the year.',
  },
  'mechanical/H-2201': {
    figure: 'freezing-layer', title: 'A layer grows on a cold wall',
    labels: { tf: 't_f', tp: 't_p', x: 'x_t', k: 'k', Rs: 'R_s', q: 'q_A', v: 'v_f' },
    caption: 'The heat of freezing has to pass the layer that is already there, so the growth slows down.',
  },
  'mechanical/H-2202': {
    figure: 'freezing-layer', title: 'Frozen layer and warm liquid',
    labels: { t0: 't_0', tp: 't_p', ti: 't_i', x: 'x_t', k: 'k_1' },
    caption: 'The front has to carry off the heat of freezing and also the heat that the warmer liquid brings.',
  },
  'mechanical/H-2207': {
    figure: 'round-freezing', title: 'Growing outwards or inwards',
    labels: { D: 'D', x: 'x_t', tf: 't_f', tp: 't_p', D2: 'D', x2: 'x_t' },
    caption: 'Outwards each new layer is larger and takes longer. Inwards it gets smaller and goes faster.',
  },
  'mechanical/H-2208': {
    figure: 'freezing-food', title: 'Food that freezes from both sides',
    labels: { D: 'D', tf: 't_f', tp: 't_p', h: 'h', Rv: 'R_v', k: 'k' },
    caption: 'The heat has to pass the frozen layer, the packaging and the film of air.',
  },
  'mechanical/H-2305': {
    figure: 'heat-store', title: 'A store and its loss',
    labels: { th: 't_h', tn: 't_n', tf: 't_f', V: 'V', Q: 'Q', G: 'Q_l' },
    caption: 'Volume, heat capacity and difference of temperature give the heat. The insulation decides how long it lasts.',
  },
  'mechanical/H-4001': {
    figure: 'radiation-spectrum', title: 'Radiation over the wavelength',
    labels: { l1: 'λ_1', l2: 'λ_2', lm: 'λ_m', F: 'F_b', e: 'e_m' },
    caption: 'The hotter the body, the shorter the wavelength of its peak. The shaded area is the share of the band.',
  },
  'mechanical/H-4003': {
    figure: 'radiation-shields', title: 'Shields between two surfaces',
    labels: { t1: 't_1', t2: 't_2', e1: 'ε_1', e2: 'ε_2', s1: 't_s1', s2: 't_s2', Q: 'Q' },
    caption: 'Each shield adds two surfaces that hold the heat back. Shiny foils do so best.',
  },
  'mechanical/H-4004': {
    figure: 'radiant-enclosure', title: 'Surfaces that see each other',
    labels: { s1: 't_1', s2: 't_2', s3: 't_3', Q1: 'Q_1', Q2: 'Q_2', Q3: 'Q_3', F12: 'F_i2' },
    caption: 'What leaves one surface arrives at the others. The view factors say how it is shared.',
  },
  'mechanical/H-4005': {
    figure: 'reradiating-walls', title: 'Heater, load and insulated walls',
    labels: { t1: 't_1', A1: 'A_1', t2: 't_2', A2: 'A_2', tw: 't_w', F: 'F_12' },
    caption: 'The insulated walls keep no heat: what they receive goes on to the load.',
  },
  'mechanical/H-4008': {
    figure: 'surface-exchange', title: 'Two ways to lose heat',
    labels: { ts: 't_s', tf: 't_f', tr: 't_r', e: 'ε', hc: 'h_c', hr: 'h_r', qc: 'q_c', qr: 'q_r' },
    caption: 'Air and radiation work side by side, so their coefficients add up.',
  },
  'mechanical/H-4101': {
    figure: 'view-factor-rectangles', title: 'Two positions of the rectangles',
    labels: { a: 'a', b: 'b', s: 's', a2: 'a', b2: 'b', c2: 'c', F: 'F_12' },
    caption: 'The closer and the larger the rectangles, the more of the radiation arrives.',
  },
  'mechanical/H-4102': {
    figure: 'view-factor-discs', title: 'Discs and the wall between them',
    labels: { D1: 'D_1', D2: 'D_2', H: 'H', F12: 'F_12', F1w: 'F_1w' },
    caption: 'What does not reach the other disc hits the wall.',
  },
  'mechanical/H-4104': {
    figure: 'crossed-strings', title: 'Strings between two strips',
    labels: { p1a: 'x_1a', p1b: 'x_1b', p2a: 'x_2a', p2b: 'x_2b', L1: 'L_1', L2: 'L_2', Sc: 'S_c', Su: 'S_u' },
    caption: 'Crossed strings less uncrossed ones, over twice the width of the first strip, give the view factor.',
  },
  'mechanical/H-4303': {
    figure: 'sunlit-roof', title: 'A surface in the sun',
    labels: { I: 'I', rs: 'a_s', te: 't_f', tse: 't_s', ae: 'h', ti: 't_n', q: 'q_i' },
    caption: 'The absorbed sunshine leaves again to the air, by radiation to the sky and to the inside.',
  },
  'mechanical/H-4304': {
    figure: 'night-sky', title: 'A roof under a clear sky',
    labels: { tk: 't_k', tf: 't_f', td: 't_d', ts: 't_s', h: 'h', q: 'q_0', qb: 'q_b' },
    caption: 'The clear sky acts like a cold surface. Dry air lets more heat out than humid air.',
  },
  'mechanical/H-1010': {
    figure: 'heat-flow-meter', title: 'Flux and two temperatures',
    labels: { t1: 't_1j', t2: 't_2j', q: 'q_j', d: 'd', k: 'k', R: 'R' },
    caption: 'The same heat passes the sensor and the sample. Difference of temperature over flux gives the resistance.',
  },
  'mechanical/H-1304': {
    figure: 'tapered-fin', title: 'Three tapering fins',
    labels: { t0: 't_0', L: 'L', tb: 't_b', tf: 't_f', tt: 't_t', h: 'h', A: 'η_f' },
    caption: 'Little heat is left near the tip, so little material is needed there.',
  },
  'mechanical/H-1305': {
    figure: 'tapered-fin', title: 'Thickness against length',
    labels: { t0: 't_0', L: 'L', h: 'h' },
    caption: 'For the same material a thick fin has too little surface and a long thin one is cold at its tip. The best lies between.',
  },
  'mechanical/H-3001': {
    figure: 'plate-flow', title: 'Laminar first, turbulent later',
    labels: { v: 'v', tf: 't_f', ts: 't_s', L: 'L', xl: 'x_l', he: 'h_e', hm: 'h_a' },
    caption: 'Where the layer turns turbulent the coefficient rises steeply.',
  },
  'mechanical/H-3002': {
    figure: 'plate-flow', title: 'A heated strip behind a cold start',
    labels: { v: 'v', tf: 't_f', ts: 't_s', L: 'L', x0: 'x_0', he: 'h_e', hm: 'h_a' },
    caption: 'The warm layer starts anew at the strip and is thin there, so the heat passes easily.',
  },
  'mechanical/H-3003': {
    figure: 'cross-flow-cylinder', title: 'A cylinder in the stream',
    labels: { v: 'v', tf: 't_f', ts: 't_s', D: 'D', h: 'h', Q: 'Q_L' },
    caption: 'The coefficient is an average round the surface: high in front, low where the flow breaks away.',
  },
  'mechanical/H-3101': {
    figure: 'tube-entry', title: 'The profile grows from the wall',
    labels: { v: 'v', t1: 't_1', tw: 't_w', t2: 't_2', D: 'D', L: 'L', Le: 'L_e', h: 'h_a' },
    caption: 'Near the start only a thin layer has changed its temperature, so the coefficient is high.',
  },
  'mechanical/H-3104': {
    figure: 'duct-section', title: 'Channel and gap',
    labels: { a: 'a', b: 'b', v: 'v', k: 'k', h: 'h' },
    caption: 'The fluid hardly moves in the corners. A wide flat channel has the higher coefficient.',
  },
  'mechanical/H-3105': {
    figure: 'tube-entry', title: 'Metal conducts across the whole tube',
    labels: { v: 'v', q: 'q_w', D: 'D', h: 'h' },
    caption: 'Liquid metal conducts so well that heat reaches the middle without turbulence.',
  },
  'mechanical/H-3106': {
    figure: 'rough-tube-wall', title: 'Smooth and rough wall',
    labels: { v: 'v', D: 'D', e: 'ε', h: 'h' },
    caption: 'Roughness counts once its peaks stand out of the slow layer at the wall.',
  },
  'mechanical/H-3107': {
    figure: 'duct-run', title: 'Temperature along the duct',
    labels: { m: 'q_m', t1: 't_1', t2: 't_2', tw: 't_w', L: 'L', h: 'h', dtm: 'Δ t_m' },
    caption: 'The difference to the wall falls by the same share on each metre.',
  },
  'mechanical/H-3108': {
    figure: 'insulated-air-duct', title: 'Heat on its way into the air',
    labels: { a: 'a', b: 'b', s: 's', t1: 't_1', v: 'v', hi: 'h_1', to: 't_o', ts: 't_s', ho: 'h_o', tp: 't_p' },
    caption: 'Insulation slows the heat down and keeps the outer surface above the dew point.',
  },
  'mechanical/H-3201': {
    figure: 'inclined-plate', title: 'A leaning warm plate',
    labels: { th: 'θ', L: 'L', ts: 't_s', tf: 't_f', h: 'h', up: 'h' },
    caption: 'From the upper face warm air can leave anywhere. Under the lower face it has to follow the plate.',
  },
  'mechanical/H-3208': {
    figure: 'cabinet-cooling', title: 'Ways out of a closed cabinet',
    labels: { P: 'P', ts: 't_s', tf: 't_f', H: 'H', B: 'B', T: 'T', h1: 'h_1', h2: 'h_2', hr: 'h_r' },
    caption: 'Rising air and radiation both count: from a painted cabinet more than half leaves by radiation.',
  },
  'mechanical/H-3402': {
    figure: 'air-properties', title: 'Air over the temperature',
    labels: { k: 'k', nu: 'ν', rho: 'ρ', t: 't' },
    caption: 'Take the values at the mean of surface and air temperature.',
  },
  'mechanical/H-1008': {
    figure: 'layered-stack', title: 'Across, along and at an angle',
    labels: { kn: 'k_n', kp: 'k_p', th: 'θ', di: 'd_i' },
    caption: 'A thin layer of glue across the way of the heat counts more than thick metal beside it.',
  },
  'mechanical/H-1104': {
    figure: 'heated-conductor', title: 'Insulated wire and flat bar',
    labels: { D: 'D', s: 's', tx: 't_x', k: 'k', ta: 't_a', h: 'h', b: 'b', a: 'a', q: 'q_L' },
    caption: 'The conductor gets hotter until it gives off as much heat as the current produces.',
  },
  'mechanical/H-2105': {
    figure: 'moving-source', title: 'Heat trails behind the source',
    labels: { Q: 'Q', v: 'v', r: 'r', tp: 't_p', xp: 'x_p', ti: 't_i' },
    caption: 'The faster the source, the longer and narrower the hot zone.',
  },
  'mechanical/H-2203': {
    figure: 'ice-cover', title: 'Ice under snow',
    labels: { ds: 'd_s', x: 'x', ks: 'k_s', k: 'k', h: 'h' },
    caption: 'Snow conducts far worse than ice, so a thin cover counts more than much ice.',
  },
  'mechanical/H-2204': {
    figure: 'ground-frost', title: 'The front in uniform ground',
    labels: { X: 'X', k: 'k', Is: 'I_s', dt0: 'Δ t_0' },
    caption: 'The water in the soil gives off its heat of freezing at the front. This heat has to leave through the frozen part.',
  },
  'mechanical/H-2205': {
    figure: 'ground-frost', title: 'Pavement, insulation and soil',
    labels: { lay: 'X', X: 'X', xn: 'x_n', Is: 'I_s', dt0: 'Δ t_0', ld: 'd_i' },
    caption: 'Each layer uses up part of the frost of the winter. What is left decides how far the front goes in the next one.',
  },
  'mechanical/H-2206': {
    figure: 'freezing-index', title: 'Cold and warm season',
    labels: { If: 'I_f', It: 'I_t', tm: 't_m', A: 'A', tf: 'τ_f' },
    caption: 'Both indices are areas under the wave of the temperature. Their difference is the yearly mean times 365 days.',
  },
  'mechanical/H-2301': {
    figure: 'phase-change-store', title: 'Heat taken up at one temperature',
    labels: { t1: 't_1', tm: 't_m', t2: 't_2', Qs: 'Q_s', Qr: 'Q_r', Ql: 'Q_l' },
    caption: 'The closer the two temperatures lie to the melting point, the larger the share of latent heat.',
  },
  'mechanical/H-2303': {
    figure: 'phase-change-plate', title: 'Melt between the fins',
    labels: { q: 'q', tp: 't_p', tm: 't_m', s: 's', k: 'k', kf: 'k_f' },
    caption: 'The plate stays near the melting temperature as long as there is solid left.',
  },
  'mechanical/H-3401': {
    figure: 'water-properties', title: 'Water over the temperature',
    labels: { mu: 'μ', k: 'k', rho: 'ρ', t: 't' },
    caption: 'From 0 to 100 °C the viscosity falls to a sixth. Pressure matters little for the liquid.',
  },
  'mechanical/H-4103': {
    figure: 'annulus-factors', title: 'Cylinder in a shell',
    labels: { F12: 'F_12', F13: 'F_13', F22: 'F_22', L: 'L', D1: 'D_1', D2: 'D_2' },
    caption: 'The shorter the gap beside its width, the more radiation leaves through the ends.',
  },
  'mechanical/H-4105': {
    figure: 'small-surface', title: 'What a small surface sees',
    labels: { a: 'a', b: 'b', D: 'D', c: 'c', th: 'θ', F: 'F_d2', E: 'E' },
    caption: 'The factor is the share of the view that the target fills, weighted with the angle to the normal.',
  },
  'mechanical/H-4106': {
    figure: 'tube-row-radiation', title: 'Tubes before a wall',
    labels: { back: 'F_e', t1: 't_1', q1: 'q_1', D: 'D', s: 's', t2: 't_2', F1: 'F_1', Fe: 'F_e' },
    caption: 'What passes between the tubes is sent back by the insulated wall and gets a second chance.',
  },
  'mechanical/H-4109': {
    figure: 'cavity-hole', title: 'Hole and hollow sphere',
    labels: { L: 'L', D: 'D', e: 'ε', ee: 'ε_e', d: 'd', t: 't' },
    caption: 'The smaller the opening beside the wall, the blacker it looks.',
  },
  'mechanical/H-4201': {
    figure: 'gas-space', title: 'Gas in a chamber',
    labels: { L: 'L', V: 'V', A: 'A' },
    caption: 'Four times the volume over the surface, less a tenth, stands for all the different ways to the wall.',
  },
  'mechanical/H-4202': {
    figure: 'gas-space', title: 'Two gases that radiate',
    labels: { L: 'L', tg: 't_g', tw: 't_w', eg: 'ε_g', pw: 'p_w', pc: 'p_c' },
    caption: 'More gas along the way makes the body of gas blacker, but never quite black.',
  },
  'mechanical/H-4203': {
    figure: 'gas-space', title: 'From the gas into the wall',
    labels: { L: 'L', tg: 't_g', tw: 't_w', eg: 'ε_g', ew: 'ε_w', q: 'q', hc: 'h_c' },
    caption: 'The wall takes up part of the radiation and reflects the rest into the gas.',
  },
  'mechanical/H-4302': {
    figure: 'tilted-sun', title: 'Three kinds of light',
    labels: { Gn: 'G_n', Gd: 'G_d', G3: 'G_3', be: 'β', th: 'θ', G: 'G' },
    caption: 'A wall sees half the sky and the ground in front of it.',
  },
  'mechanical/H-3209': {
    figure: 'wet-cold-surface', title: 'Water and heat from the air',
    labels: { ts: 't_s', ta: 't_a', phi: 'φ', g: 'g', ql: 'q_l', qs: 'q_s', hc: 'h_c' },
    caption: 'Vapour moves to the surface by the same mixing of the air as the heat, so one coefficient gives both.',
  },
  'mechanical/H-5101': {
    figure: 'insulated-vessel', title: 'Shell, heads, supports and nozzle',
    labels: { D: 'D', L: 'L', s: 's', tw: 't_w', ts: 't_s', ta: 't_a', Q1: 'Q_1', Q2: 'Q_2', Qb: 'Q_b', Qs: 'Q_s' },
    caption: 'The better the insulation, the larger the share that supports and bare parts take.',
  },
  'mechanical/H-5102': {
    figure: 'insulated-wall', title: 'Temperature through the insulation',
    labels: { tw: 't_w', ti: 't_i', ts: 't_s', ta: 't_a', s: 's', k: 'k', h: 'h', q: 'q' },
    caption: 'Twice the thickness gives little less than half the heat flux.',
  },
  'mechanical/H-5103': {
    figure: 'support-ring', title: 'Ring and pins through the insulation',
    labels: { tw: 't_w', ta: 't_a', s: 's', k: 'k', b: 'b', d: 'd', tb: 't_b', tp: 't_p', q: 'q_1' },
    caption: 'Steel conducts a thousand times better than insulation, so a share of a thousandth can double the loss.',
  },
  'mechanical/H-5105': {
    figure: 'insulated-wall', title: 'Two layers on a hot face',
    labels: { add: 'Q', tw: 't_o', ts: 't_s', ta: 't_a', s0: 'd_1', x: 'd_2', k: 'k_i', h: 'F', q: 'Q' },
    caption: 'The outer surface settles where convection and radiation give off what the layers let through.',
  },
  'mechanical/H-5107': {
    figure: 'insulated-vessel', title: 'Insulation over shell and heads',
    labels: { D: 'D', L: 'L', s: 's' },
    caption: 'On a small vessel the outer area is much larger than the bare one, and so is the cladding.',
  },
  'mechanical/H-5109': {
    figure: 'bare-and-covered', title: 'Bare flange and insulated pipe',
    labels: { Qb: 'Q_b', Qi: 'Q_i', tw: 't_w', ta: 't_a', s: 's', D: 'D' },
    caption: 'A square metre of bare metal often loses more in a year than its insulation costs.',
  },
  'mechanical/H-5111': {
    figure: 'insulated-wall', title: 'A second layer over the first',
    labels: { add: 'x', tw: 't_w', ta: 't_a', s0: 's_0', x: 'x', h: 'h', q: 'q' },
    caption: 'Each further millimetre saves less than the one before, but costs the same.',
  },
  'mechanical/H-5113': {
    figure: 'insulated-vessel', title: 'Vessel that stands still',
    labels: { fill: 't', t: 't', s: 's', ta: 't_a', Q1: 'Q_0', Qs: 'G_b' },
    caption: 'The temperature falls fast at first and then ever more slowly toward that of the air.',
  },
  'mechanical/H-5201': {
    figure: 'cold-insulation-wet', title: 'Where the vapour condenses',
    labels: { ta: 't_a', ts: 't_s', tc: 't_c', g: 'g', xc: 'x_c', s: 's', Rb: 'R_b' },
    caption: 'The barrier on the warm side lowers the line, so it touches the curve later or only at the wall.',
  },
  'mechanical/H-5202': {
    figure: 'cold-insulation-wet', title: 'Barrier on the warm side',
    labels: { ta: 't_a', tc: 't_c', g: 'g_m', s: 's', Rb: 'R_b' },
    caption: 'The barrier has to be on the warm side. On the cold side it would trap the water in the insulation.',
  },
  'mechanical/H-5203': {
    figure: 'hot-cold-service', title: 'Two services, one thickness',
    labels: { th: 't_h', tm: 't_m', t1: 't_1', tc: 't_c', td: 't_d', t2: 't_2', s: 's' },
    caption: 'In damp air the dew point lies close below the air temperature, so the cold side often governs.',
  },
  'mechanical/H-5205': {
    figure: 'cold-support', title: 'Block between vessel and leg',
    labels: { tw: 't_w', l1: 'l_1', l2: 'l_2', t1: 't_1', te: 't_e', ta: 't_a', Q: 'Q_1', k: 'k_i' },
    caption: 'The block has to reach far enough out for the steel to stay above the dew point.',
  },
  'mechanical/H-5301': {
    figure: 'finger-contact', title: 'Finger on a hot body',
    labels: { to: 't_o', th: 't_h', tx: 't_x', k: 'k', H: 'H' },
    caption: 'A poor conductor cools at its surface as soon as it is touched. Metal brings new heat at once.',
  },
  'mechanical/H-5302': {
    figure: 'touch-limits', title: 'Limits by material',
    labels: { tmax: 't_max', tmin: 't_min', Y: 'Y' },
    caption: 'The factor is small for metals and large for materials that insulate.',
  },
  'mechanical/H-6106': {
    figure: 'heated-water-tank', title: 'Tank with heater and flow',
    labels: { th: 't_h', ta: 't_a', s: 's', P: 'P', Q: 'Q', mi: 'm_i', xi: 'x_i' },
    caption: 'Freezing takes as much heat as cooling the same water by 80 K, so the first ice comes long before the tank is solid.',
  },
  'mechanical/H-6107': {
    figure: 'open-basin', title: 'Four ways of heat at the surface',
    labels: { ts: 't_s', ta: 't_a', tk: 't_k', qe: 'q_e', qc: 'q_c', qr: 'q_r', qg: 'q_g', g: 'g' },
    caption: 'Dry air and wind raise the evaporation, a clear sky the radiation.',
  },
  'mechanical/H-6204': {
    figure: 'borehole-test', title: 'Straight line over the logarithm of time',
    labels: { Q: 'Q', H: 'H', r: 'r', k: 'k', t0: 't_0', m: 'm', t1: 'τ_1' },
    caption: 'The early readings show the borehole, the later ones the ground.',
  },
  'mechanical/H-1401': {
    figure: 'pressed-faces', title: 'Joint of two rough faces, enlarged',
    labels: { p: 'p', k1: 'k_1', k2: 'k_2', i: 'i', kg: 'k_g', dt: 'Δ t', Q: 'Q' },
    caption: 'Twice the pressure nearly doubles the conductance of the spots. The gas in the gap helps at any pressure.',
  },
  'mechanical/H-1402': {
    figure: 'filled-joint', title: 'Filler between two faces',
    labels: { s: 's', k: 'k', kv: 'k_v', rf: 'r_f', Q: 'Q', dt: 'Δ t', A: 'A' },
    caption: 'The drop grows with the thickness, so press the joint until the filler flows out.',
  },
  'mechanical/H-1405': {
    figure: 'spreading-plate', title: 'Source in the middle of a plate',
    labels: { a1: 'a_1', a2: 'a_2', t: 't', k: 'k', h: 'h', tk: 't_k', tx: 't_x' },
    caption: 'A plate that is too thin wastes its outer area, one that is too thick adds resistance of its own.',
  },
  'mechanical/H-1406': {
    figure: 'spreading-plate', title: 'Two sources on one plate',
    labels: { two: 'Q', a2: 'a', t: 't', k: 'k', h: 'h', tk: 't_k', t1: 't_c1', t2: 't_c2', Q1: 'Q_1', Q2: 'Q_2' },
    caption: 'Each source also warms its neighbours, the more so the closer they stand.',
  },
  'mechanical/H-8001': {
    figure: 'furnace-lining', title: 'Temperature through the wall',
    labels: { th: 't_h', t1: 't_1', t2: 't_2', ts: 't_s', ta: 't_a', d1: 'd_1', d2: 'd_2', k: 'k_1', q: 'q' },
    caption: 'Insulation behind the brick saves heat but makes the brick hotter, up to its limit.',
  },
  'mechanical/H-8002': {
    figure: 'kiln-shell', title: 'Lining and shell of a round furnace',
    labels: { D: 'D', Do: 'D_o', th: 't_h', ts: 't_s', q: 'q_s', ta: 't_a' },
    caption: 'A hot spot on the shell shows where the lining has worn thin.',
  },
  'mechanical/H-8003': {
    figure: 'furnace-lining', title: 'The layer to be sized',
    labels: { th: 't_h', t1: 't_1', t2: 't_2', ts: 't_s', ta: 't_a', d1: 'd_1', d2: 'd_n', q: 'q' },
    caption: 'The permitted shell temperature sets the heat flux, and that sets the thickness.',
  },
  'mechanical/H-8004': {
    figure: 'lining-anchor', title: 'Anchor from shell to tip',
    labels: { th: 't_h', ts: 't_s', d: 'd', l: 'l', Da: 'D_a', tt: 't_t', tx: 't_x', c: 'c', k: 'k' },
    caption: 'The dashed line is the lining away from the anchor, the red one the anchor itself.',
  },
  'mechanical/H-8005': {
    figure: 'furnace-lining', title: 'Lined shell with insulation outside',
    labels: { out: 's', th: 't_h', ts: 't_s1', ta: 't_1', d1: 'd_1', d2: 'd_2', q: 'q_1' },
    caption: 'Insulation inside cools the shell, insulation outside warms it.',
  },
  'mechanical/H-8007': {
    figure: 'furnace-lining', title: 'Brick that stores heat',
    labels: { th: 't_h', ts: 't_s', ta: 't_a', d1: 'd_1', d2: 'd_2', q: 'Q' },
    caption: 'The hot, heavy brick inside holds most of the stored heat.',
  },
  'mechanical/H-8101': {
    figure: 'furnace-opening', title: 'Rays through the opening',
    labels: { tf: 't_f', ta: 't_a', b: 'b', d: 'd', Q: 'Q' },
    caption: 'A deep, narrow opening lets out much less than its area suggests.',
  },
  'mechanical/H-8102': {
    figure: 'furnace-leak', title: 'Air in below, gas out above',
    labels: { tf: 't_f', ta: 't_a', h: 'h', z0: 'z_0', ma: 'm_a', mg: 'm_g', dp: 'Δ p' },
    caption: 'A little more pressure in the furnace moves the level of zero pressure down and stops the cold air.',
  },
  'mechanical/H-8103': {
    figure: 'furnace-balance', title: 'Heat into and out of a furnace',
    labels: { P: 'P', ma: 'm_a', Qu: 'Q_u', Qw: 'Q_w', Qo: 'Q_o', Qc: 'Q_c', Qg: 'Q_g', tg: 't_g' },
    caption: 'Each kilowatt lost through walls or openings costs more than a kilowatt of fuel, for the flue takes its share.',
  },
  'mechanical/H-8104': {
    figure: 'furnace-balance', title: 'Flue gas of a furnace',
    labels: { P: 'P', ma: 'e', Qg: 'Q_g', tg: 't_g' },
    caption: 'Each molecule of air too many leaves as hot as the flue gas.',
  },
  'mechanical/H-8105': {
    figure: 'furnace-balance', title: 'Air heated by the flue gas',
    labels: { rec: 'Q', P: 'P_1', t0: 't_0', tc: 't_c', tg: 't_g', t2: 't_2', Qr: 'Q' },
    caption: 'A kilowatt brought back with the air saves more than a kilowatt of fuel.',
  },
  'mechanical/H-8106': {
    figure: 'cooled-pipe', title: 'Bare and covered pipe',
    labels: { tf: 't_f', D: 'D', s: 's', t1: 't_1', t2: 't_2', q0: 'q_0', q1: 'q_1', ts: 't_s', k: 'k' },
    caption: 'The hot surface of the cover radiates back into the furnace what the cold pipe would swallow.',
  },
  'mechanical/H-8201': {
    figure: 'billet-heating', title: 'Temperature across a slab',
    labels: { tf: 't_f', ts: 't_s', tc: 't_c', d: 'd', q: 'q_1', dt: 'Δ t' },
    caption: 'Blue is early, red the moment when the surface reaches its target.',
  },
  'mechanical/H-8203': {
    figure: 'heating-element', title: 'Wire in the furnace',
    labels: { U: 'U', I: 'I', d: 'd', L: 'L', tf: 't_f', te: 't_e', p: 'p' },
    caption: 'A thicker wire has to be longer for the same power, and both lower its surface load.',
  },
  'mechanical/H-9001': {
    figure: 'mli-blanket', title: 'Shields and spacers in vacuum',
    labels: { Th: 'T_h', Tc: 'T_c', s: 's', N: 'N', q: 'q', p: 'p' },
    caption: 'A blanket squeezed to half its thickness can leak more than one with fewer shields.',
  },
  'mechanical/H-9003': {
    figure: 'vacuum-gap', title: 'Gas in a vacuum space',
    labels: { T1: 'T_1', T2: 'T_2', s: 's', p: 'p', q: 'q_g', a1: 'a_1', a2: 'a_2' },
    caption: 'Above the transition pressure the molecules hinder each other, and pumping brings little.',
  },
  'mechanical/H-9006': {
    figure: 'property-integral', title: 'Integral of the conductivity',
    labels: { Tc: 'T_c', Th: 'T_h', kc: 'k_c', kh: 'k_h', km: 'k_m', I: 'I' },
    caption: 'Most of the area lies at the warm end, so a support leaks least when its warm part is long.',
  },
  'mechanical/H-9007': {
    figure: 'cold-neck', title: 'Support with a shield tied to it',
    labels: { Th: 'T_h', Tc: 'T_c', Ti: 'T_i', L: 'L', x: 'x', Qc: 'Q_c', Qi: 'Q_i' },
    caption: 'The shield takes the larger part of the heat at a temperature where cooling is cheap.',
  },
  'mechanical/H-9008': {
    figure: 'cryo-vessel', title: 'Heat into a cold vessel',
    labels: { V: 'V', q: 'q', Qs: 'Q_s', mv: 'm_v', x1: 'x_1', rl: 'ρ_l', rv: 'ρ_v' },
    caption: 'Supports and pipes often leak as much as the whole insulation.',
  },
  'mechanical/H-9009': {
    figure: 'cold-neck', title: 'Neck with rising vapour',
    labels: { Th: 'T_h', Tc: 'T_c', L: 'L', Qc: 'Q_c', Qh: 'Q_h', m: 'm_v', A: 'A' },
    caption: 'The vapour warms up beside the neck and takes the heat out with it.',
  },
  'mechanical/H-9010': {
    figure: 'cryo-line', title: 'Line while it cools down',
    labels: { D: 'D', s: 's', L: 'L', Th: 'T_h', Tc: 'T_c', q: 'q', m: 'm', mv: 'm_v' },
    caption: 'Slow cooling lets the vapour do more of the work and saves liquid.',
  },
  'mechanical/H-9101': {
    figure: 'plate-fin-sink', title: 'Heat sink in still air',
    labels: { B: 'B', L: 'L', H: 'H', t: 't', s: 's', ts: 't_s', ta: 't_a', Q: 'Q' },
    caption: 'The air rises between the fins, so they have to stand upright.',
  },
  'mechanical/H-9102': {
    figure: 'plate-fin-sink', title: 'Heat sink with a fan',
    labels: { B: 'B', Lf: 'L', H: 'H', t: 't', s: 's', ts: 't_s', ta: 't_a', Q: 'P', V: 'V' },
    caption: 'A shroud over the fins keeps the air from going round them.',
  },
  'mechanical/H-9104': {
    figure: 'junction-chain', title: 'From the junction to the air',
    labels: { tj: 't_j', tc: 't_c', ts: 't_s', ta: 't_a', Rc: 'R_c', Ri: 'R_i', Rs: 'R_s', P: 'P' },
    caption: 'Several parts on one sink add their heat in the last resistance only.',
  },
  'mechanical/H-9105': {
    figure: 'cold-plate-channels', title: 'Section through the plate',
    labels: { B: 'B', d: 'd', w: 'w', H: 'H', ts: 't_s', Q: 'P', v: 'v', t1: 't_1' },
    caption: 'More, finer channels cool better and need more pressure.',
  },
  'mechanical/H-9106': {
    figure: 'cabinet-air', title: 'Vents low and high',
    labels: { open: 'V', P: 'P', ta: 't_a', t2: 't_o', H: 'H', V: 'V', A: 'A' },
    caption: 'The higher the upper vent stands above the lower one, the stronger the draught.',
  },
  'mechanical/H-9107': {
    figure: 'cabinet-air', title: 'Heat through the walls',
    labels: { P: 'P', ta: 't_a', ti: 't_i', H: 'H', B: 'B', Qs: 'Q_s', tw: 't_w' },
    caption: 'Each square metre of wall carries only a few watts per degree.',
  },
  'mechanical/H-9108': {
    figure: 'peltier-module', title: 'Module between two plates',
    labels: { Q: 'Q', Qh: 'Q_h', tc: 't_c', th: 't_h', I: 'I', U: 'U', Rn: 'R_n', ta: 't_a' },
    caption: 'If the hot side gets warmer, the module pumps less and needs more power.',
  },
  'mechanical/H-7007': {
    figure: 'wall-waves', title: 'Daily wave through a wall',
    labels: { Te: 'Θ_e', Ti: 'Θ_i', xi: 'ξ', ae: 'α_e', ai: 'α_i', tin: 't_i', tm: 't_m' },
    caption: 'Insulation outside and mass inside damp the wave the most.',
  },
  'mechanical/H-7105': {
    figure: 'walls-by-sun', title: 'Insulation by orientation',
    labels: { Ks: 'K_s', Kn: 'K_n', Kew: 'K_ew', Kew2: 'K_ew', Is: 'I_s', Ie: 'I_e', Iw: 'I_w', ti: 't_i', te: 't_e' },
    caption: 'What the south wall saves goes into the north wall.',
  },
  'mechanical/H-7201': {
    figure: 'window-front', title: 'Parts of the window',
    labels: { Kg: 'K_i', Ag: 'A_i', Kf: 'K_i', lg: 'l_i', psi: 'ψ_i', Kp: 'K_i' },
    caption: 'A small window has a large share of frame and edge, and a higher K.',
  },
  'mechanical/H-7202': {
    figure: 'window-section', title: 'Where the window gets wet',
    labels: { te: 't_e', ti: 't_i', tm: 'θ_min', td: 't_d', Ki: 'K_i', ai: 'α_i' },
    caption: 'Water shows first at the edge of the glass, above the spacer.',
  },
  'mechanical/H-7203': {
    figure: 'window-section', title: 'Sun through glass and frame',
    labels: { I: 'I', Sg: 'S_g', Sf: 'S_f' },
    caption: 'A dark metal frame without a thermal break adds noticeably to the gain.',
  },
  'mechanical/H-7204': {
    figure: 'overhang-fins', title: 'Overhang and fins',
    labels: { Lh: 'L_h', H: 'H', sh: 's_h', hs: 'h_s', W: 'W', sv: 's_v', Lv: 'L_v', eps: 'ε' },
    caption: 'The higher the sun, the longer the shadow of the overhang.',
  },
  'mechanical/H-9201': {
    figure: 'heat-pipe-tilt', title: 'Wick against gravity',
    labels: { pc: 'p_c', re: 'r_e', pb: 'p_b', beta: 'β', Q: 'Q_c', Le: 'L_e', La: 'L_a', Lc: 'L_c' },
    caption: 'Each degree of tilt takes a part of the head that would move liquid.',
  },
  'mechanical/H-9202': {
    figure: 'heat-pipe-run', title: 'Limits inside the pipe',
    labels: { bub: 'Q_b', Le: 'L_e', tw: 't_w', tv: 't_v', Qb: 'Q_b', Qt: 'Q_t', Qs: 'Q_s' },
    caption: 'Bubbles in the wick, torn drops or vapour at the speed of sound end the transport.',
  },
  'mechanical/H-9203': {
    figure: 'wick-kinds', title: 'Four kinds of wick',
    labels: { d: 'd', dl: 'δ', ds: 'd_s', b: 'b', w: 'w', a: 'a', dh: 'd_h' },
    caption: 'Fine wicks under a coarse layer join the good sides of both.',
  },
  'mechanical/H-9204': {
    figure: 'heat-pipe-run', title: 'Temperatures along the pipe',
    labels: { Le: 'L_e', La: 'L_a', Lc: 'L_c', D: 'D', s: 's', tw: 't_w', tv: 't_v', te: 't_e', tc: 't_c', Q: 'Q', Q2: 'Q' },
    caption: 'The vapour is nearly at one temperature. The wicks at both ends take most of the drop.',
  },
  'mechanical/H-9301': {
    figure: 'well-in-pipe', title: 'Heat along the well',
    labels: { tr: 't_r', tf: 't_f', ti: 't_i', L: 'L', Ls: 'L_s', D: 'D', h: 'h' },
    caption: 'Insulating the flange and the neck helps as much as more length.',
  },
  'mechanical/H-9302': {
    figure: 'probe-in-duct', title: 'Sensor in a shield',
    labels: { tg: 't_g', tw: 't_w', ti: 't_i', ts: 't_s', h: 'h' },
    caption: 'The hotter the gas, the faster the error grows.',
  },
  'mechanical/H-9303': {
    figure: 'probe-fast-gas', title: 'Three temperatures of the gas',
    labels: { V: 'V_g', Ma: 'M_a', ts: 't_s', ti: 't_i', tt: 't_t', dt: 'Δ t', r: 'r_u' },
    caption: 'At half the speed of sound air warms by about 5 % of its absolute temperature when it stops.',
  },
  'mechanical/H-9304': {
    figure: 'sensor-step-ramp', title: 'Step and ramp',
    labels: { t63: 't_63', t90: 't_90', dT: 'Δ T', Dw: 'Δ_w' },
    caption: 'A second lag inside a well makes the curve start flat.',
  },
  'mechanical/H-9305': {
    figure: 'surface-sensor', title: 'Leads that cool the spot',
    labels: { ts: 't_s', ti: 't_i', ta: 't_a', dc: 'd_c', di: 'd_i', kb: 'k_b', Q: 'Q', h: 'h' },
    caption: 'Leads laid along the wall first cool a place beside the sensor instead.',
  },
  'mechanical/H-1201': {
    figure: 'buried-body', title: 'Paths of the heat to the surface',
    labels: { t1: 't_1', t2: 't_2', D: 'D', h: 'h', k: 'k', Q: 'Q' },
    caption: 'A body that lies deeper loses less, but below a few diameters the depth hardly matters.',
  },
  'mechanical/H-1202': {
    figure: 'two-cylinders', title: 'Off centre and side by side',
    labels: { s: 's', D1: 'D_1', D2: 'D_2', t1: 't_1', t2: 't_2', sb: 's', g: 'g' },
    caption: 'A small shift costs little. The loss grows fast once the gap is nearly closed.',
  },
  'mechanical/H-1205': {
    figure: 'rectangle-field', title: 'Four sides, one field',
    labels: { tl: 't_l', tr: 't_r', to: 't_o', tu: 't_u', a: 'a', b: 'b', x: 'x', y: 'y', tP: 't_P', tc: 't_c' },
    caption: 'In a flat section the two long sides decide about the middle.',
  },
  'mechanical/H-2106': {
    figure: 'flux-steps', title: 'Flux in steps',
    labels: { t0: 't_0', tm: 't_m', ts: 't_s', tx: 't_x', x: 'x' },
    caption: 'The peak falls at the end of a heating step, not always of the last one.',
  },
  'mechanical/H-2306': {
    figure: 'stratified-tank', title: 'Hot over cold',
    labels: { th: 't_h', tc: 't_c', tu: 't_u', ta: 't_a', H: 'H', D: 'D', Vu: 'V_u', delta: 'δ' },
    caption: 'Tall and narrow tanks lose less of their useful water to the boundary.',
  },
  'mechanical/H-3102': {
    figure: 'annulus-heated', title: 'Two walls, one stream',
    labels: { Di: 'D_i', Do: 'D_o', v: 'v', qi: 'q_i', qo: 'q_o', twi: 't_wi', two: 't_wo', t1: 't_1', t2: 't_2', L: 'L' },
    caption: 'Heat from one wall also warms the other wall.',
  },
  'mechanical/H-3301': {
    figure: 'round-jet', title: 'One nozzle on a plate',
    labels: { D: 'D', z: 'z', U: 'U', tj: 't_j', tw: 't_w', h0: 'h_0', hm: 'h_m', d: 'd', Ua: 'U_a' },
    caption: 'Beyond seven diameters the centre cools less and less.',
  },
  'mechanical/H-3302': {
    figure: 'jet-array', title: 'Nozzles over a web',
    labels: { B: 'B', xn: 'x_n', z: 'z', U: 'U', tj: 't_j', tw: 't_w', hm: 'h_m', G: 'G', Ua: 'U_a' },
    caption: 'Wide spacing saves air, close spacing dries faster.',
  },
  'mechanical/H-6010': {
    figure: 'heat-network', title: 'From the plant to the customers',
    labels: { Qf: 'Q_f', Qd: 'Q_d', Ql: 'Q_l', ts: 't_s', tr: 't_r', tg: 't_g', mw: 'm_w' },
    caption: 'The return loses less than the supply because it is colder.',
  },
  'mechanical/H-6203': {
    figure: 'ground-loop-pipes', title: 'Pipes in a trench',
    labels: { s: 's', h: 'h', D: 'D', tf: 't_f', tg: 't_g', k: 'k', qL: 'q_L', n: 'n' },
    caption: 'The surface renews the heat of the ground from above.',
  },
  'mechanical/H-7408': {
    figure: 'hall-heat-load', title: 'Losses and gains of a hall',
    labels: { ti: 't_i', te: 't_e', Qt: 'Q_t', Qv: 'Q_v', Qg: 'Q_g', Q: 'Q', n: 'n' },
    caption: 'In a well insulated hall the air change is the largest loss.',
  },
  'mechanical/H-8202': {
    figure: 'quench-cooling', title: 'Three stages in a bath',
    labels: { t0: 't_0', tb: 't_b', tau: 'τ', tm: 't_m', vm: 'v_m' },
    caption: 'The curve on the right turns the coefficient into a cooling rate at each temperature.',
  },
  'mechanical/H-8204': {
    figure: 'induction-bar', title: 'Coil and skin',
    labels: { D: 'D', L: 'L', delta: 'δ', H: 'H', f: 'f', m: 'm', P: 'P' },
    caption: 'The core is heated only by conduction from the skin.',
  },
  'mechanical/H-9005': {
    figure: 'soft-vacuum', title: 'Conductivity over pressure',
    labels: { tc: 't_c', th: 't_h', s: 's', p: 'p', ka: 'k_a', q: 'q' },
    caption: 'Multilayer insulation is best in a good vacuum and loses the most when it gets worse.',
  },
  'mechanical/H-1204': {
    figure: 'two-arcs', title: 'Two arcs on one circle',
    labels: { al: 'α', be: 'β', ga: 'γ', de: 'δ', t1: 't_1', t2: 't_2', ki: 'k_i', ke: 'k_e', Q: 'Q' },
    caption: 'The shape factor is the same for the rod and for the solid around it.',
  },
  'mechanical/H-1307': {
    figure: 'radiating-fin', title: 'A fin in empty space',
    labels: { L: 'L', Lr: 'L', delta: 'δ', tb: 't_b', te: 't_e', ts: 't_s', Q: 'Q', D: 'D' },
    caption: 'A longer fin adds area, but the tip is too cold to give off much.',
  },
  'mechanical/H-2010': {
    figure: 'gas-heated-wall', title: 'Three times after the gas came',
    labels: { tg: 't_g', h: 'h', q: 'q', tw: 't_w', tb: 't_b', tx: 't_x', x: 'x', L: 'L', t0: 't_0' },
    caption: 'The spread between the faces is largest soon after the start.',
  },
  'mechanical/H-2011': {
    figure: 'uneven-slab', title: 'Heat set free on a slope',
    labels: { G0: 'G_0', GL: 'G_L', q: 'q', tw: 't_w', tb: 't_b', tx: 't_x', x: 'x', L: 'L', tf: 't_f', h: 'h' },
    caption: 'Heat set free near the insulated face has the longest way out.',
  },
  'mechanical/H-2302': {
    figure: 'melting-curve', title: 'Heat at one temperature',
    labels: { tm: 't_m', r: 'r', cs: 'c_s', cl: 'c_l', dv: 'Δ v', V: 'V', m: 'm', Q: 'Q' },
    caption: 'Leave room in the container for the growth on melting.',
  },
  'mechanical/H-3202': {
    figure: 'free-bodies', title: 'Warm layers that rise',
    labels: { D: 'D', Dc: 'D', H: 'H', tw: 't_w', tf: 't_f', Q: 'Q', h: 'h' },
    caption: 'On a body colder than the fluid the layer flows down instead.',
  },
  'mechanical/H-4006': {
    figure: 'mirror-surfaces', title: 'Mirror and matt',
    labels: { t1: 't_1', t2: 't_2', D1: 'D_1', D2: 'D_2', e1: 'ε_1', e2: 'ε_2', Qs: 'Q_s', Qd: 'Q_d' },
    caption: 'Between two parallel plates both give the same heat.',
  },
  'mechanical/H-4007': {
    figure: 'band-emissivity', title: 'Emissivity in bands',
    labels: { e1: 'ε_1i', e2: 'ε_2i', l: 'λ_i', t1: 't_1', t2: 't_2' },
    caption: 'A hot body radiates at short waves, a cool one at long waves.',
  },
  'mechanical/H-4305': {
    figure: 'plate-collector', title: 'From the sun to the liquid',
    labels: { I: 'I', tc: 't_c', tp: 't_p', W: 'W', D: 'D', hw: 'h_w', hg: 'h_g', Ub: 'U_b', ta: 't_a', Q: 'Q' },
    caption: 'The colder the liquid comes in, the less heat the plate loses.',
  },
  'mechanical/H-6009': {
    figure: 'shallow-trench', title: 'A pipe under a cover',
    labels: { ta: 't_a', tf: 't_f', ts: 't_s', s: 's_i', di: 'd_i', Q: 'Q', ha: 'h_a', Ki: 'K_i' },
    caption: 'The best thickness balances the cost of insulation and heat.',
  },
  'mechanical/H-9109': {
    figure: 'patch-heater', title: 'Trace, supply and duty',
    labels: { A: 'A', Pn: 'P_n', V: 'V_1', I: 'I', R: 'R', w: 'w', d: 'd_1', P: 'P_1' },
    caption: 'The guidance for the watt density depends on how the heater is mounted.',
  },
  'mechanical/H-3004': {
    figure: 'sphere-in-flow', title: 'A ball in a stream',
    labels: { v: 'v', tf: 't_f', tw: 't_w', D: 'D', h: 'h', Q: 'Q' },
    caption: 'A small ball has a higher coefficient than a large one in the same stream.',
  },
  'mechanical/H-3006': {
    figure: 'recovery-skin', title: 'Warmed by its own speed',
    labels: { v: 'v', tf: 't_f', tr: 't_r', t0: 't_0', tw: 't_w', q: 'q' },
    caption: 'Heat flows into the wall as long as it is colder than the recovery temperature.',
  },
  'mechanical/H-3205': {
    figure: 'annulus-gap', title: 'Gas that turns in the gap',
    labels: { Di: 'D_i', Do: 'D_o', ti: 't_i', to: 't_o', tm: 't_m', Qg: 'Q_g', Qr: 'Q_r' },
    caption: 'In a narrow gap the gas stands still and only conducts.',
  },
  'mechanical/H-3304': {
    figure: 'bed-gas-solid', title: 'Gas on its way through the bed',
    labels: { v0: 'v_0', t1: 't_1', t2: 't_2', ts: 't_s', L1: 'L_1', L: 'L', dp: 'd_p', eps: 'ε' },
    caption: 'Small grains have much surface, so the transfer length is short.',
  },
  'mechanical/H-3305': {
    figure: 'bed-grains', title: 'From grain to grain',
    labels: { hw: 'h_w', ke: 'k_e', tb: 't_b', dp: 'd_p', kp: 'k_p', kg: 'k_g', hr: 'f_r', eps: 'ε' },
    caption: 'Radiation joins in when the bed is hot and the grains are large.',
  },
  'mechanical/H-3403': {
    figure: 'gas-blend', title: 'More than an average',
    labels: { mu1: 'μ_i', mu2: 'μ_i', mum: 'μ_m', mux: 'μ_x', p: 'p', T: 't', M: 'M_m', x: 'x_i' },
    caption: 'The larger the difference in molar mass, the further the curve leaves the line.',
  },
  'mechanical/H-7205': {
    figure: 'louvre-rays', title: 'Rays between the slats',
    labels: { s: 's', w: 'w', phi: 'φ', psi: 'ψ', ID: 'I_D', tau: 'τ_Dd', rho: 'ρ_D', rf: 'ρ_f', rb: 'ρ_b' },
    caption: 'Dark slats cut the light that is thrown on, but they get hot.',
  },
  'mechanical/H-7401': {
    figure: 'wall-damping', title: 'A wall that evens out the day',
    labels: { dTo: 'Δ T_o', dTi: 'Δ T_i', L: 'L_i', R: 'k_i', fo: 'f_o', fi: 'f_i', T: 'T', U: 'U' },
    caption: 'The time constant grows with the mass on the inner side of the insulation.',
  },
  'mechanical/H-7402': {
    figure: 'index-scale', title: 'The scale of the index',
    labels: { tpi: 'TPI', tpic: 'TPI_c', tpim: 'TPI_m', C: 'C', tc: 't_c' },
    caption: 'Each 12.5 points stand for 1 K more at the inside surface.',
  },
  'mechanical/H-3204': {
    figure: 'tilted-gap', title: 'Gas between two tilted plates',
    labels: { phi: 'φ', s: 's', t1: 't_1', t2: 't_2', q: 'q', hr: 'h_r' },
    caption: 'With the warm plate above, the gas comes to rest and the layer insulates better.',
  },
  'mechanical/H-3207': {
    figure: 'wall-in-wind', title: 'Wind along a warm wall',
    labels: { v: 'v', tf: 't_f', ts: 't_s', hf: 'h_f', hn: 'h_n', L: 'L', H: 'H' },
    caption: 'On a high warm wall natural convection stays strong even in some wind.',
  },
  'mechanical/H-4206': {
    figure: 'pool-fire', title: 'Fire in a dike',
    labels: { D: 'D_e', S: 'S', Hf: 'H_f', E: 'E', q: 'q', x: 'x', F: 'F' },
    caption: 'A wall hides the bright lower part of the flame.',
  },
  'mechanical/H-4301': {
    figure: 'sun-path', title: 'The sun over the horizon',
    labels: { el: 'α_s', az: 'a_s', H: 'H', L: 'L', noon: 'τ_n', rise: 'τ_r', set: 'τ_u' },
    caption: 'At solar noon the sun stands highest and the shadow is shortest.',
  },
  'mechanical/H-5204': {
    figure: 'frost-layer', title: 'Frost on a cold plate',
    labels: { v: 'v', tf: 't_f', RH: 'RH', ts: 't_s', tw: 't_w', x: 'x', L: 'L', kf: 'k_f', h: 'h', q: 'q' },
    caption: 'The surface warms up as the frost grows, which slows the growth.',
  },
  'mechanical/H-6201': {
    figure: 'borehole-tubes', title: 'Pipes in a borehole',
    labels: { Db: 'D_b', do: 'd_o', cs: 'c_s', kb: 'k_b', ks: 'k_s', H: 'H', V: 'V', Rb: 'R_b' },
    caption: 'Legs close to the wall of the borehole and far from each other work best.',
  },
  'mechanical/H-6205': {
    figure: 'soil-grains', title: 'Water between the grains',
    labels: { kd: 'k_d', kf: 'k_f', k: 'k', Sr: 'S_r', rd: 'ρ_d', n: 'n' },
    caption: 'Quartz grains conduct several times better than other minerals.',
  },
  'mechanical/H-7206': {
    figure: 'glazing-panes', title: 'Heat through a double pane',
    labels: { te: 't_e', ti: 't_i', tso: 't_so', ts: 't_s', he: 'h_e', hi: 'h_i', v: 'v', q: 'q', d: 'd_i', s: 's_i', Nu: 'Nu', eps: 'ε_o' },
    caption: 'The inner face decides whether the room feels cold and whether the pane fogs.',
  },
  'mechanical/H-7405': {
    figure: 'wall-damping', title: 'A daily wave through the wall',
    labels: { L: 'd_i', R: 'k_i', dTo: 'A_e', dTi: 'q_1', fo: 'R_se', fi: 'R_si', T: 'φ_12', U: 'Y_12' },
    caption: 'The peak arrives inside hours later and much smaller.',
  },
  'mechanical/H-9004': {
    figure: 'powder-vacuum', title: 'Powder in a double wall',
    labels: { tc: 't_c', tw: 't_w', d: 'd', q: 'q', kv: 'k_v', ka: 'k_a', p: 'p', pg: 'p_g', km: 'k_m' },
    caption: 'Below the good vacuum more pumping brings hardly anything.',
  },
  'mechanical/H-6102': {
    figure: 'pipes-in-box', title: 'Pipes in one box',
    labels: { to: 't_o', tb: 't_b', ti: 't_i', b: 'b', h: 'h', sw: 's_w', q: 'q', qp: 'q_p' },
    caption: 'The heating pipes keep the water pipe warm, as long as they are on.',
  },
  'mechanical/H-6103': {
    figure: 'thaw-zone', title: 'Thawed zone around a pipe',
    labels: { tg: 't_g', tp: 't_p', H: 'H', r0: 'r_0', z0: 'z_0', x0: 'x_0', s: 's', kt: 'k_t', kf: 'k_f', q: 'q' },
    caption: 'With a cold pipe in thawed ground the same circle is frozen instead.',
  },
  'mechanical/H-6104': {
    figure: 'board-above-pipe', title: 'A board above the pipe',
    labels: { Is: 'I_s', zp: 'z_p', zb: 'z_b', s: 's', B: 'B', u: 'u', X0: 'X_0', X: 'X', d: 'd' },
    caption: 'The board spares the depth of digging, but it needs width.',
  },
  'mechanical/H-6105': {
    figure: 'loop-against-frost', title: 'Water kept moving',
    labels: { t1: 't_1', t2: 't_2', ta: 't_a', m: 'm_n', Q: 'Q', L: 'L' },
    caption: 'When the pump stops, the coldest water at the end freezes first.',
  },
  'mechanical/H-7001': {
    figure: 'layered-wall', title: 'Resistances in a row',
    labels: { h1: 'R_i', h2: 'R_e', R: 'R' },
    caption: 'The surfaces inside and outside add their own resistances to that of the layers.',
  },
  'mechanical/H-7002': {
    figure: 'parallel-paths', title: 'Parts side by side',
    labels: { fb: 'f_b', R1: 'R_i', R2: 'R_e' },
    caption: 'The code takes the mean of the two limits as long as the parts do not differ by more than 1.5 times.',
  },
  'mechanical/H-7003': {
    figure: 'thermal-bridges', title: 'Where a wall unit loses more heat',
    labels: { K: 'K', dK: 'ψ_j', A: 'A', ti: 't_i' },
    caption: 'Edges of windows, slabs and corners are lines of extra heat loss. Their sum is spread over the area of the wall.',
  },
  'mechanical/H-7005': {
    figure: 'layered-wall', title: 'Each layer damps the swing',
    labels: { s1: 'S_1', s2: 'S_2', s3: 'S_3', R: 'D' },
    caption: 'The product of resistance and storage coefficient of each layer adds to the inertia index.',
  },
  'mechanical/H-7006': {
    figure: 'sunlit-roof', title: 'Sun on a roof',
    labels: { I: 'I', rs: 'ρ_s', te: 't_e', tse: 't_se', ae: 'α_e', ti: 't_i', q: 'q_A' },
    caption: 'The absorbed sunshine acts as if the outdoor air were hotter. A light surface absorbs less.',
  },
  'mechanical/H-7101': {
    figure: 'layered-wall', title: 'The inner surface must stay warm',
    labels: { t1: 't_i', t2: 't_e', ts1: 'θ_i', h1: 'R_i', h2: 'R_e', R: 'R_w', td: 't_d' },
    caption: 'The more the wall holds back, the closer its inner surface comes to the temperature of the room.',
  },
  'mechanical/H-7102': {
    figure: 'ground-floor', title: 'Floor and wall next to soil',
    labels: { te: 'θ_e', ti: 't_i', si: 'θ_i', R: 'R' },
    caption: 'Only the inner surface and the insulation stand between the room and the soil.',
  },
  'mechanical/H-7301': {
    figure: 'layered-wall', title: 'Surface against dew point',
    labels: { t1: 't_i', t2: 't_e', ts1: 'θ_i', h1: 'R_i', h2: 'R_e', R: 'R', td: 't_d' },
    caption: 'As long as the inner surface stays above the dew point it stays dry.',
  },
  'mechanical/H-7302': {
    figure: 'vapor-profile', title: 'Vapour pressure against saturation',
    labels: { Pi: 'P_i', Pe: 'P_e', Pm: 'P_1', Ps: 'P_s1', g: 'g_v', tc: 'θ_1', ti: 't_i', te: 't_e' },
    caption: 'Where the vapour pressure would exceed the saturation pressure, water condenses.',
  },
  'mechanical/H-7303': {
    figure: 'vapor-profile', title: 'Condensation behind the insulation',
    labels: { Pm: 'P_c', Ps: 'P_sc', Hi: 'H_i', He: 'H_e', tc: 'θ_c', ti: 't_i', te: 't_e' },
    caption: 'A high resistance to vapour on the warm side and a low one on the cold side keep the insulation dry.',
  },
  'mechanical/K-1001': {
    figure: 'crane-spectrum', title: 'Load spectrum of a crane',
    labels: { P: 'φ_i', C: 'C_i', CT: 'C_T' },
    caption: 'Each bar is one size of load. Its width is the number of lifts, its height the load over the rated load.',
  },
  'mechanical/K-1102': {
    figure: 'crane-iso-hoist-factor', title: 'Hoist factor over the hoisting speed',
    labels: { phi: 'φ_2', vh: 'v_h' },
    caption: 'The factor rises with the speed up to a limit. A higher hoist class stands for a stiffer crane.',
  },
  'mechanical/K-1104': {
    figure: 'crane-rail-step', title: 'Wheel at a step of the rail',
    labels: { hs: 'h_s', r: 'r', v: 'v', e: 'e', P: 'P' },
    caption: 'The wheel climbs the step while it rolls the distance e. The crane above it feels this as a blow.',
  },
  'mechanical/K-1105': {
    figure: 'crane-drive-factor', title: 'Force in the structure after a drive change',
    labels: { F0: 'F_0', F1: 'F_1', F: 'F', dF: 'Δ F' },
    caption: 'The drive force jumps, and the structure swings above the new level before it settles.',
  },
  'mechanical/K-1108': {
    figure: 'crane-japan-combinations', title: 'Five load combinations',
    labels: { sG: 'σ_G', sQ: 'σ_Q', sH: 'σ_H', s1: 'σ_1', s2: 'σ_2', s3: 'σ_3', s4: 'σ_4', s5: 'σ_5' },
    caption: 'Factors for impact and duty raise only the first two combinations. The rare ones may use a higher permissible stress.',
  },
  'mechanical/K-1110': {
    figure: 'crane-hoist-shock', title: 'Load on a rope below a girder',
    labels: { m1: 'm_1', mQ: 'm_Q', c1: 'c_1', c2: 'c_2', v: 'v', t1: 't_1', F: 'F_max' },
    caption: 'The rope pulls more and more until the load leaves the ground. Then the load swings up and down.',
  },
  'mechanical/K-1111': {
    figure: 'crane-rope-drop', title: 'Load that falls into a slack rope',
    labels: { h: 'h', x: 'x', F: 'F', m: 'm' },
    caption: 'The load falls freely until the rope is tight. Then the rope must stop it over a short way.',
  },
  'mechanical/K-1201': {
    figure: 'crane-travel-inertia', title: 'Trolley that starts to move',
    labels: { m: 'm', v: 'v', H: 'H', Rd: 'R_d' },
    caption: 'The mass resists the start, so its force points backward. Only the driven wheel, in red, can push.',
  },
  'mechanical/K-1204': {
    figure: 'crane-load-swing', title: 'Load that lags behind the trolley',
    labels: { dv: 'Δ v', l: 'l', b: 'β_max', x: 'x_max', mQ: 'm_Q' },
    caption: 'While the trolley speeds up, the load stays behind. Afterwards it swings on to both sides.',
  },
  'mechanical/K-1205': {
    figure: 'crane-slewing', title: 'Crane that starts to turn, from above',
    labels: { R: 'R', n: 'n', V: 'V', F: 'F', H: 'H' },
    caption: 'The side force acts while the crane speeds up or slows down, the outward force while it turns.',
  },
  'mechanical/K-1206': {
    figure: 'crane-slew-inertia', title: 'Crane from above while it starts to turn',
    labels: { ri: 'r_i', mi: 'm_i', R: 'R', mQ: 'm_Q', n: 'n', FQ: 'F_Q', Fc: 'F_c' },
    caption: 'Each part counts with the square of its distance from the axis.',
  },
  'mechanical/K-1208': {
    figure: 'crane-luffing-inertia', title: 'Boom that starts to rise',
    labels: { L: 'L', rb: 'r_b', mb: 'm_b', mQ: 'm_Q', ph: 'φ', v: 'v', HQ: 'H_Q', VQ: 'V_Q', M: 'M' },
    caption: 'The drive moment speeds up boom and load. The load pushes back with its inertia.',
  },
  'mechanical/K-1301': {
    figure: 'crane-skew', title: 'Crane that runs skew, from above',
    labels: { l: 'l', a: 'a', SF: 'S_F' },
    caption: 'The skew is drawn too large. The side forces act at the first and the last wheels and turn the crane back.',
  },
  'mechanical/K-1303': {
    figure: 'crane-slip-centre', title: 'Skew crane turning about its slip centre',
    labels: { S: 'S', h: 'h', l: 'l', e: 'e_i', F1: 'F_1', F2: 'F_2' },
    caption: 'The guide at the front pushes, and every wheel pushes back in proportion to its distance from the slip centre.',
  },
  'mechanical/K-1306': {
    figure: 'crane-buffer', title: 'Crane in front of its end stop',
    labels: { m: 'm', v: 'v', s: 's_u', F: 'F' },
    caption: 'The buffer gets shorter by the stroke and takes the energy of the moving mass.',
  },
  'mechanical/K-1308': {
    figure: 'crane-collision', title: 'Two cranes on one rail',
    labels: { m1: 'm_1', m2: 'm_2', v1: 'v_1', v2: 'v_2', c1: 'c_1', c2: 'c_2' },
    caption: 'Both buffers are pressed by the same force until the cranes have the same speed.',
  },
  'mechanical/K-1309': {
    figure: 'crane-rigid-mast', title: 'Load on a rigid mast against a stack',
    labels: { b: 'b', z: 'z', mt: 'm_t', H: 'H', P: 'P' },
    caption: 'The force grows until the rear axle lifts. Then the front wheels carry the whole weight.',
  },
  'mechanical/K-1312': {
    figure: 'crane-earthquake', title: 'Gantry crane on moving ground',
    labels: { H: 'H', h: 'h_s', x: 'x_i', B: 'B', V1: 'V_1', V2: 'V_2' },
    caption: 'The mass of the crane lags behind the ground, so one rail gets more load and the other one less.',
  },
  'mechanical/K-1401': {
    figure: 'crane-hook-wind', title: 'Hook load in the wind',
    labels: { p: 'p', f: 'f', th: 'θ', A: 'A', m: 'm' },
    caption: 'The wind pushes the load to the side until the pull of the ropes balances it.',
  },
  'mechanical/K-1402': {
    figure: 'crane-wind-girders', title: 'Two girders in the wind',
    labels: { p: 'p', b: 'b', d: 'd', a: 'a', F1: 'F_1', eta: 'η' },
    caption: 'The second girder stands in the shelter of the first one and gets only the share η of its force.',
  },
  'mechanical/K-1404': {
    figure: 'crane-tower', title: 'Lattice tower in the wind',
    labels: { H: 'H', b: 'b', w: 'w', Mc: 'M_c', Ff: 'F_f', Fc: 'F_c' },
    caption: 'The force is 20 % larger with the wind on a corner.',
  },
  'mechanical/K-1406': {
    figure: 'crane-total-wind', title: 'Wind on the parts of a crane',
    labels: { F: 'F', h: 'h_i', b: 'β', d1: 'F_a', d2: 'F_b' },
    caption: 'Each part gets its own force. Wind at an angle meets two faces of the crane at once.',
  },
  'mechanical/K-1408': {
    figure: 'crane-gust-height', title: 'Gust over the height',
    labels: { z: 'z', vz: 'v_z', v10: 'v_10' },
    caption: 'The wind gets faster with the height, so the jib head feels more than the weather report says.',
  },
  'mechanical/K-1409': {
    figure: 'crane-japan-wind', title: 'Shapes with their own force coefficient',
    labels: { phi: 'φ', lam: 'λ', D: 'D', h: 'h', qw: 'q_w', W: 'W_w' },
    caption: 'The shape sets the force coefficient: solidity for a truss, length over width for a flat face, diameter for a tube.',
  },
  'mechanical/K-1413': {
    figure: 'crane-frame-temperature', title: 'Frame on a warm day',
    labels: { l: 'l', h: 'h', H: 'H', Ib: 'I_b', Ic: 'I_c' },
    caption: 'The girder grows and pushes the legs apart. The feet cannot move and press back.',
  },
  'mechanical/K-1504': {
    figure: 'crane-load-cases', title: 'Loads on a crane and the three load cases',
    labels: { G: 'σ_G', L: 'σ_L', H: 'σ_H', W: 'σ_W' },
    caption: 'Each load gives a stress at the point of interest, and the load cases add them up.',
  },
  'mechanical/K-2002': {
    figure: 'crane-stress', title: 'Allowable stress on the curve of the steel',
    labels: { fy: 'f_y', fu: 'f_u', sa: 'σ_a' },
    caption: 'Both distances must be large enough. The lower result is the allowable stress.',
  },
  'mechanical/K-2003': {
    figure: 'crane-japan-stress', title: 'Steel and welds with their permissible stresses',
    labels: { st: 'σ_t', sc: 'σ_c', sk: 'σ_k', sw: 'σ_wt', tf: 'τ_f' },
    caption: 'Tension may be highest. Compression, slender members, shear and welds get lower limits.',
  },
  'mechanical/K-2007': {
    figure: 'crane-buckling-coefficient', title: 'Buckling coefficient over the slenderness',
    labels: { sN: 'σ_N', S: 'S', w: 'ω', lr: 'λ_r' },
    caption: 'The coefficient raises the axial stress. Open sections get a larger one than closed sections.',
  },
  'mechanical/K-2010': {
    figure: 'crane-combined-stress', title: 'Stresses in the web below a wheel',
    labels: { sx: 'σ_x', sy: 'σ_y', t: 'τ' },
    caption: 'Bending pulls along the girder, the wheel presses across it, and shear acts on all four sides.',
  },
  'mechanical/K-2101': {
    figure: 'crane-weld-joint', title: 'Bracket with welds in red',
    labels: { M: 'M', V: 'V', y: 'y', a: 'a' },
    caption: 'The flange welds carry most of the moment, the web welds the shear force. The throat of the weld counts, drawn too large.',
  },
  'mechanical/K-2105': {
    figure: 'crane-friction-bolts', title: 'Splice with two friction surfaces',
    labels: { N: 'N', F: 'F', d: 'd' },
    caption: 'The bolts press the plates together. Friction in the red surfaces carries the force.',
  },
  'mechanical/K-2107': {
    figure: 'crane-web-splice', title: 'Bolted splice in the web of a girder',
    labels: { F: 'F', Mw: 'M_w', yn: 'y_n', yf: 'y_f', p: 'p', R: 'R' },
    caption: 'The outer bolt gets its share of the shear force and the largest force from the moment.',
  },
  'mechanical/K-2201': {
    figure: 'crane-fatigue', title: 'Stress in a detail with each lift',
    labels: { s1: 'σ_max', s2: 'σ_min', ds: 'Δσ' },
    caption: 'The range between the largest and the smallest stress sets the life of a weld.',
  },
  'mechanical/K-2208': {
    figure: 'crane-load-history', title: 'Load history as blocks of stress range',
    labels: { sm: 'Δσ_max', s: 'Δ σ_i', n: 'p_i', se: 'Δ σ_e' },
    caption: 'Each block is a group of lifts. The dashed block has the same number of cycles and the same damage.',
  },
  'mechanical/K-2301': {
    figure: 'crane-panel', title: 'Panel between stiffeners',
    labels: { a: 'a', b: 'b', t: 't', s1: 'σ_1', s2: 'ψ', tau: 'τ' },
    caption: 'The four edges are held by flanges and stiffeners. The dashed lines show how the plate bulges.',
  },
  'mechanical/K-2309': {
    figure: 'crane-box', title: 'Section of the box girder',
    labels: { h: 'h', b: 'b', c: 'c', hw: 'h_w', t: 't', fc: 'f_c', ft: 'f_t' },
    caption: 'The section is drawn with one longitudinal stiffener on each web. Plate thickness is drawn too large.',
  },
  'mechanical/K-2401': {
    figure: 'crane-strut', title: 'Strut that bends to the side',
    labels: { l: 'l', N: 'N', M: 'M' },
    caption: 'The buckled shape is drawn much too large.',
  },
  'mechanical/K-2406': {
    figure: 'crane-built-up', title: 'Two chords with lacing or battens',
    labels: { e: 'e', l1: 'l_1', e2: 'e', l2: 'l_1', d: 'd', Ft: 'F_t' },
    caption: 'With lacing, the length counts along the chord for one diagonal. With battens, it counts between two battens.',
  },
  'mechanical/K-2407': {
    figure: 'crane-taper', title: 'Boom with a taper at both ends',
    labels: { l1: 'l_1', l: 'l', I0: 'I_0', Im: 'I_max', N: 'N_cr' },
    caption: 'The middle part keeps its full depth. The ends get narrower in a straight line.',
  },
  'mechanical/K-2501': {
    figure: 'crane-deflection', title: 'Camber and deflection of the girder',
    labels: { l: 'l', a: 'a', c0: 'c_0', mQ: 'm_Q', d: 'δ' },
    caption: 'Upper dashed line: camber made in the shop. Red dashed line: deflection under load. Both are drawn much too large.',
  },
  'mechanical/K-2503': {
    figure: 'crane-camber-stages', title: 'Camber of a girder from cutting to full load',
    labels: { c1: 'c_1', c3: 'c_3', c5: 'c_5', l: 'l' },
    caption: 'Each step lowers the camber. The curves are drawn much higher than they are.',
  },
  'mechanical/K-2505': {
    figure: 'crane-girder-frequency', title: 'Girder and load as two masses',
    labels: { S: 'S', kg: 'k_g', m1: 'm_1', kr: 'k_r', lr: 'l_r', mQ: 'm_Q' },
    caption: 'Left the crane, right the model: the girder is one spring, the ropes are the other.',
  },
  'mechanical/K-2506': {
    figure: 'crane-vibration-decay', title: 'Vibration that dies down',
    labels: { A0: 'A_0', A1: 'A_1', t: 't', Aa: 'A_a', Ab: 'A_b' },
    caption: 'Two measured peaks give the damping. The vibration counts as gone when it stays between the dashed lines.',
  },
  'mechanical/K-2508': {
    figure: 'crane-gantry-sway', title: 'Gantry frame that moves sideways',
    labels: { F: 'F', l: 'l', h: 'h', u: 'u', Ib: 'I_b', Ic: 'I_c' },
    caption: 'The legs bend and the girder turns at the corners. Both let the frame move.',
  },
  'mechanical/K-3002': {
    figure: 'crane-box-section', title: 'Box girder with unequal plates',
    labels: { Bo: 'B_o', co: 'c_o', b: 'b', Bu: 'B_u', hw: 'h_w', yc: 'y_c', xc: 'x_c', t1: 't_1', t2: 't_2', to: 't_o', tu: 't_u' },
    caption: 'The rail stands over the thicker web. The center moves toward the heavier plates.',
  },
  'mechanical/K-3004': {
    figure: 'crane-girder-moments', title: 'Girder with trolley, own weight and a fixed load',
    labels: { S: 'S', c: 'c', a: 'a', q: 'q', F: 'F', P1: 'P_1', P2: 'P_2', M: 'M' },
    caption: 'Below: the moment along the girder. It is largest under the heavier wheel, near the middle.',
  },
  'mechanical/K-3006': {
    figure: 'crane-skew-frame', title: 'Bridge crane from above',
    labels: { L: 'L', W: 'W', b: 'b', S: 'S', T: 'T', M1: 'M_1', M2: 'M_2' },
    caption: 'The rails push the wheels of a carriage in opposite directions. Forces along the rails balance this.',
  },
  'mechanical/K-3007': {
    figure: 'crane-box-stress', title: 'Section of the box girder with its loads',
    labels: { b: 'b', b0: 'b_0', y0: 'y_0', hw: 'h_w', tw: 't_w', t1: 't_1', t2: 't_2', Mt: 'M_t', My: 'M_y' },
    caption: 'The dashed line surrounds the area for torsion. The left arrow shows the horizontal load that bends the girder to the side.',
  },
  'mechanical/K-3011': {
    figure: 'crane-offset-rail', title: 'Box girder with the rail over one web',
    labels: { V: 'V', H: 'H', hr: 'h_r', b: 'b', h: 'h', B: 'B', t1: 't_1', t2: 't_2', tf: 't_f', xs: 'x_s', T: 'T' },
    caption: 'The circle is the shear center. The load passes beside it, so the box twists.',
  },
  'mechanical/K-3014': {
    figure: 'crane-stepped-girder-end', title: 'Lower end of a crane girder',
    labels: { R: 'R', x1: 'x_1', x2: 'x_2', h1: 'h_1', h2: 'h_2', al: 'α', K1: 'K_1', K2: 'K_2' },
    caption: 'Where the bottom flange bends, its force pulls on the webs or presses on them.',
  },
  'mechanical/K-3101': {
    figure: 'crane-wheel-spread', title: 'Wheel load on its way to the web',
    labels: { c: 'c', hr: 'h_r', tw: 't_w', tf: 't_f', a: 'a', P: 'P' },
    caption: 'The load starts with 50 mm at the top of the rail and gets wider at 45 degrees. The welds are drawn in red.',
  },
  'mechanical/K-3102': {
    figure: 'crane-rail-diaphragms', title: 'Rail on full and short diaphragms',
    labels: { a: 'a', S: 'S', W: 'W' },
    caption: 'The view goes through the web. The rail bends most with the wheel halfway between two diaphragms.',
  },
  'mechanical/K-3104': {
    figure: 'crane-girder-diaphragm', title: 'Box girder cut across at a diaphragm',
    labels: { P: 'P', s: 's', x: 'x', b: 'b', d: 'd', bo: 'b_o', hs: 'h_s' },
    caption: 'The wheel load spreads in the flange and reaches the diaphragm on a short width.',
  },
  'mechanical/K-3110': {
    figure: 'crane-side-loads', title: 'Box girder with a walkway on one side',
    labels: { ew: 'e_w', ep: 'e_p', Am: 'A_m', mw: 'm_w', mp: 'm_p' },
    caption: 'The walkway twists the box. Pipes on the other side twist it back a little.',
  },
  'mechanical/K-3212': {
    figure: 'crane-underslung-hanger', title: 'Runway with two trolleys, and one hanger',
    labels: { P: 'P', s: 's', l1: 'l_1', l2: 'l_2', R: 'R', N1: 'N_1', N2: 'N_2', ga: 'γ', H: 'H' },
    caption: 'One trolley below the hanger and the other one close by give the largest load.',
  },
  'mechanical/K-3301': {
    figure: 'crane-wheel-base', title: 'Bridge crane from above',
    labels: { l: 'l', w: 'w' },
    caption: 'The wheel base counts between the outer wheels on one rail.',
  },
  'mechanical/K-3302': {
    figure: 'crane-end-carriage', title: 'End carriage with its moment diagram',
    labels: { x1: 'x_1', x2: 'x_2', w: 'w', Mx: 'M_x', R1: 'R_1', R2: 'R_2', PA: 'P_A', PB: 'P_B' },
    caption: 'The two girders press on the carriage, the wheels carry it. The moment is largest below one of the girders.',
  },
  'mechanical/K-3305': {
    figure: 'crane-wheel-loads', title: 'Trolley at the end of its travel',
    labels: { l: 'l', e: 'e', mb: 'm_b', mt: 'm_t', mQ: 'm_Q', R1: 'R_max', R2: 'R_2' },
    caption: 'The closer the hook comes to a rail, the more the wheels on this side carry.',
  },
  'mechanical/K-3306': {
    figure: 'crane-equalizer', title: 'Equalizer beam with one and two wheels',
    labels: { V: 'V', H: 'H', h: 'h', a1: 'a_1', a2: 'a_2', P1: 'P_1', P2: 'P_2' },
    caption: 'The corner of the crane rests on the pin. Here one wheel sits on the left and two on the right.',
  },
  'mechanical/K-3307': {
    figure: 'crane-uneven-rail', title: 'Frame on four corners',
    labels: { R1: 'R_1', R2: 'R_2', R3: 'R_3', R4: 'R_4', d: 'δ', S: 'S', B: 'B', G: 'G' },
    caption: 'The rail is too high at corner 1. Corners 1 and 3 take more, corners 2 and 4 take less.',
  },
  'mechanical/K-3308': {
    figure: 'crane-trolley-wheels', title: 'Trolley on two rails, from above',
    labels: { w: 'w', k: 'k', xq: 'x_Q', yq: 'y_Q', PFL: 'P_FL', PFR: 'P_FR', PRL: 'P_RL', PRR: 'P_RR' },
    caption: 'The red point is the hook. Front is the side to which the trolley runs.',
  },
  'mechanical/K-3312': {
    figure: 'crane-girder-joint', title: 'Girder on its end carriage from above',
    labels: { Mh: 'M_h', H1: 'H_1', H2: 'H_2', p1: 'p_1', p2: 'p_2', Fb: 'F_b' },
    caption: 'The moment turns the bolt group, so the corner bolt gets the largest force.',
  },
  'mechanical/K-3402': {
    figure: 'crane-gantry-frame', title: 'Gantry frame with a trolley',
    labels: { P: 'P', x: 'x', l: 'l', h: 'h', H: 'H', F: 'F', I1: 'I_1', I2: 'I_2' },
    caption: 'The rails push the feet inward, against the thrust of the legs.',
  },
  'mechanical/K-3404': {
    figure: 'crane-gantry-braking', title: 'Gantry crane that brakes on its rails',
    labels: { mt: 'm_t', T1: 'T_1', F1: 'F_1', B: 'B', h: 'h', S: 'S', x: 'x', b1: 'F_1', b2: 'F_2' },
    caption: 'Girder and trolley push on. The rails hold the crane back at the bottom.',
  },
  'mechanical/K-3405': {
    figure: 'crane-overhang-girder', title: 'Girder with overhangs and its moments',
    labels: { l: 'l', c1: 'c_1', c2: 'c_2', s: 's', q: 'q', P1: 'P_1', P2: 'P_2', M1: 'M_1', Mf: 'M_f' },
    caption: 'The red area shows the shape of the moments: up at the legs, down in the span. They belong to different places of the trolley.',
  },
  'mechanical/K-3408': {
    figure: 'crane-sill-beam', title: 'Beam below the two legs of one side',
    labels: { a: 'a', xi: 'x_i', Pi: 'P_i', Mi: 'M_i', w: 'w', Rl: 'R_l', Rr: 'R_r' },
    caption: 'Each leg brings a load and, from braking or wind, a moment. The bogies carry the ends of the beam.',
  },
  'mechanical/K-3409': {
    figure: 'crane-leg-flange', title: 'Flange between girder and leg',
    labels: { N: 'N', Mx: 'M_x', L: 'L', b: 'b', dy: 'd_y', dx: 'd_x', Ft: 'F_t' },
    caption: 'The moment pulls on the bolts of one edge and presses the other edge together.',
  },
  'mechanical/K-3410': {
    figure: 'crane-gantry-deflection', title: 'Bent shape for two places of the load',
    labels: { P: 'P', l: 'l', c: 'c', h: 'h', f1: 'f_1', f2: 'f_2', H: 'H' },
    caption: 'With the load in the middle, stiff legs press inward at their feet. With the load at the end, the corner turns.',
  },
  'mechanical/K-3411': {
    figure: 'crane-gantry-corners', title: 'Gantry crane from the end and from the side',
    labels: { S: 'S', B: 'B', xP: 'x_P', P: 'P', G: 'G', W: 'W', hW: 'h_W', RL: 'R_L', RR: 'R_R', RLR: 'R_LR', RLF: 'R_LF' },
    caption: 'Wind and braking along the rails load the front corners more and the rear corners less.',
  },
  'mechanical/K-3412': {
    figure: 'crane-side-trolley', title: 'Trolley beside a box girder',
    labels: { aQ: 'a_Q', mQ: 'm_Q', mT: 'm_T', b: 'b', P: 'P', H: 'H', e: 'e' },
    caption: 'The main wheel carries the weight. The rollers above and below keep the trolley from tipping.',
  },
  'mechanical/K-3413': {
    figure: 'crane-semi-gantry', title: 'Semi-gantry crane with its loads',
    labels: { L: 'L', h: 'h', P: 'P', a: 'a', VA: 'V_A', T: 'T', F: 'F' },
    caption: 'If the wheels on the runway are held sideways, the foot of the leg pushes inward and bends the corner.',
  },
  'mechanical/K-3414': {
    figure: 'crane-block-turning', title: 'Block between two trolleys',
    labels: { F1: 'F_1', F2: 'F_2', e: 'e', th: 'θ', m: 'm' },
    caption: 'As the block turns, the hooks come closer in plan and the upper one takes more weight.',
  },
  'mechanical/K-3415': {
    figure: 'crane-tyre-gantry', title: 'Gantry crane on tyres from the front',
    labels: { y: 'y', S: 'S', mt: 'm_t', mQ: 'm_Q', R: 'R' },
    caption: 'The closer the trolley is to one side, the more load goes to the tyres there.',
  },
  'mechanical/K-3416': {
    figure: 'crane-mobile-gantry', title: 'Light gantry on castors on a slope',
    labels: { B: 'B', h: 'h', F: 'F', mQ: 'm_Q' },
    caption: 'The load hangs high above a short wheel base. A hard stop can tip the gantry.',
  },
  'mechanical/K-4001': {
    figure: 'crane-lattice-boom', title: 'Boom on luffing ropes',
    labels: { L: 'L', th: 'θ', be: 'β', T: 'T', FQ: 'F_Q' },
    caption: 'The ropes in red hold the head of the boom. The boom itself is pressed together.',
  },
  'mechanical/K-4002': {
    figure: 'crane-lattice-section', title: 'Lattice boom with four chords',
    labels: { b: 'b', h: 'h', zc: 'z_c', Ac: 'A_c', a: 'α', Ad: 'A_d', Ap: 'A_p' },
    caption: 'The chords carry bending. The diagonals in red carry shear and make the boom softer.',
  },
  'mechanical/K-4003': {
    figure: 'crane-boom-luffing-plane', title: 'Boom bent by its own weight',
    labels: { L: 'L', th: 'θ', m: 'm', N: 'N', Mh: 'M_h' },
    caption: 'The boom sags between foot and head. The axial force then bends it further.',
  },
  'mechanical/K-4004': {
    figure: 'crane-boom-sideways', title: 'Boom on ropes that moves sideways',
    labels: { L: 'L', N: 'N', T: 'T', S: 'S' },
    caption: 'When the head moves to the side, luffing and hoist ropes in red pull it back.',
  },
  'mechanical/K-4008': {
    figure: 'crane-boom-foot', title: 'Foot section of a lattice boom from above',
    labels: { N: 'N', B: 'B', Bf: 'B_f', l: 'l', a: 'a', P1: 'P_1', P2: 'P_2', K1: 'K_1', Q: 'Q' },
    caption: 'Where the taper starts, the chords push outward and need a frame.',
  },
  'mechanical/K-4011': {
    figure: 'crane-boom-raising', title: 'Boom at its first lift',
    labels: { L: 'L', a: 'a', yA: 'y_A', xA: 'x_A', S: 'S', V: 'V', mb: 'm_b', mh: 'm_h', be: 'β' },
    caption: 'The ropes pull at a flat angle and press the boom against its foot.',
  },
  'mechanical/K-4012': {
    figure: 'crane-boom-sag', title: 'Boom that sags between foot and head',
    labels: { th: 'θ', de: 'δ', L: 'L', N0: 'N_0', q: 'q' },
    caption: 'The weight bends the boom. The axial force then acts beside its axis and bends it more.',
  },
  'mechanical/K-4015': {
    figure: 'crane-boom-geometry', title: 'Boom with a jib beside a building',
    labels: { L: 'L', l: 'l', de: 'δ', th: 'θ', R: 'R', h0: 'h_0', Hh: 'H_h', ze: 'z_e', se: 's_e' },
    caption: 'The radius counts from the slew axis, not from the pivot of the boom.',
  },
  'mechanical/K-4016': {
    figure: 'crane-load-boom-gap', title: 'Wide load below a boom',
    labels: { ph: 'φ', h1: 'h_1', h2: 'h_2', h3: 'h_3', w: 'w', Hu: 'H_u', s: 's' },
    caption: 'The top corner of the load is the first point that touches the boom.',
  },
  'mechanical/K-4101': {
    figure: 'crane-boom-forces', title: 'Telescopic boom with a cut section',
    labels: { th: 'θ', s: 's', P: 'P', mo: 'm_o', S: 'S', N: 'N' },
    caption: 'Only what lies beyond the dashed cut loads this section.',
  },
  'mechanical/K-4102': {
    figure: 'crane-boom-overlap', title: 'Overlap of two boom sections',
    labels: { e: 'e', b: 'b', xg: 'x_g', F: 'F', R1: 'R_1', R2: 'R_2', G: 'G' },
    caption: 'The pads are drawn in red: one below at the front, one above at the rear. The arrows show the forces on the inner section.',
  },
  'mechanical/K-4104': {
    figure: 'crane-boom-section', title: 'Boom sections with a flat, folded and round bottom',
    labels: { b: 'b', hs: 'h_s', to: 't_o', ts: 't_s', tu: 't_u', df: 'd_f', bf: 'b_f' },
    caption: 'All sizes run between the mid-lines of the plates.',
  },
  'mechanical/K-4106': {
    figure: 'crane-stepped-boom', title: 'Extended boom as a stepped column',
    labels: { li: 'l_i', Ii: 'I_i', N: 'N', L: 'L', k: 'κ' },
    caption: 'Left the straight boom, right its buckled shape. The dashed line is a hoist rope that points to the foot.',
  },
  'mechanical/K-4109': {
    figure: 'crane-luffing-cylinder', title: 'Boom with its cylinder',
    labels: { L: 'L', d: 'd', th: 'θ', c: 'c', F: 'F', FQ: 'm_Q' },
    caption: 'The cylinder pushes the boom up about its pivot.',
  },
  'mechanical/K-4113': {
    figure: 'crane-knuckle-boom', title: 'Folding boom with two cylinders',
    labels: { L1: 'L_1', L2: 'L_2', t1: 'θ_1', t2: 'θ_2', F1: 'F_1', F2: 'F_2', R: 'R', H: 'H', mQ: 'm_Q' },
    caption: 'Each cylinder holds the moment about its own joint.',
  },
  'mechanical/K-4202': {
    figure: 'crane-a-frame', title: 'A-frame on the turntable',
    labels: { de: 'δ', h: 'h', D: 'D', Z: 'Z', xf: 'x_f', xr: 'x_r', Sw: 'S_w', T: 'T' },
    caption: 'Ropes and the back stay, in red, are in tension. The strut in front is in compression. Both feet count from the slew axis.',
  },
  'mechanical/K-4205': {
    figure: 'crane-boom-stops', title: 'Boom that swings back against its stops',
    labels: { ph: 'φ', MQ: 'M_Q', Mb: 'M_b', F: 'F', c: 'c' },
    caption: 'The load is lost and the stretched ropes throw the boom back until the stops hold it.',
  },
  'mechanical/K-4206': {
    figure: 'crane-boom-balance', title: 'Boom with counterweight on its tail',
    labels: { mb: 'm_b', rb: 'r_b', L: 'L', mc: 'm_c', de: 'δ', ph: 'φ_1', mh: 'm_h' },
    caption: 'The counterweight behind the hinge holds up part of the boom.',
  },
  'mechanical/K-4207': {
    figure: 'crane-level-luffing', title: 'Boom, jib and tie bar in two positions',
    labels: { L: 'L', f: 'f', r: 'r', l: 'l', th: 'θ_1', xC: 'x_C', yC: 'y_C', H: 'H_1' },
    caption: 'While the boom goes up, the tie bar rocks the jib so that its head stays almost level.',
  },
  'mechanical/K-4208': {
    figure: 'crane-double-lever-forces', title: 'Forces in boom, jib and tie bar',
    labels: { L: 'L', f: 'f', r: 'r', mQ: 'm_Q', Fs: 'F_s', Z: 'Z', N: 'N', Fz: 'F_z', MO: 'M_O' },
    caption: 'The tie bar holds the rear end of the jib down. Load and tie bar together press on the boom.',
  },
  'mechanical/K-4209': {
    figure: 'crane-guide-pulley', title: 'Boom with a guide pulley on the tower',
    labels: { L: 'L', th: 'θ', H: 'H', d: 'd', m: 'm' },
    caption: 'When the boom rises, the distance d gets shorter and lets out rope, so the hook stays level.',
  },
  'mechanical/K-4301': {
    figure: 'crane-pillar-jib', title: 'Column and jib under load',
    labels: { a: 'a', H: 'H', P: 'P', q: 'q', M: 'M', d: 'δ', th: 'θ' },
    caption: 'The dashed red line shows the bent crane, much larger than in reality.',
  },
  'mechanical/K-4302': {
    figure: 'crane-column-base', title: 'Column base with a bolt circle',
    labels: { D: 'D', dc: 'd_c', c: 'c', t: 't', M: 'M', N: 'N', Ft: 'F_t', Fc: 'F_c' },
    caption: 'The plate stands on nuts. One side of the bolts pulls, the other side presses.',
  },
  'mechanical/K-4305': {
    figure: 'crane-wall-jib', title: 'Jib crane on a column',
    labels: { R: 'R', h: 'h', z: 'z', Hc: 'H_c', H: 'H', FQ: 'm_Q' },
    caption: 'The jib pulls at the upper bracket and pushes at the lower one with the same force.',
  },
  'mechanical/K-4306': {
    figure: 'crane-floor-ceiling-jib', title: 'Column between floor and ceiling',
    labels: { h: 'h', a: 'a', R: 'R', H: 'H', V: 'V', mQ: 'm_Q' },
    caption: 'Two equal side forces hold the moment. Only the lower bearing carries the weight.',
  },
  'mechanical/K-4307': {
    figure: 'crane-jib-rollers', title: 'Jib with top pivot and lower rollers',
    labels: { mQ: 'm_Q', r: 'r', h: 'h', H: 'H', V: 'V', N: 'N', be: 'β', D: 'D' },
    caption: 'The top pivot pulls on the pillar, and the two rollers press on it lower down.',
  },
  'mechanical/K-4308': {
    figure: 'crane-jib-push', title: 'Jib crane that is turned by hand',
    labels: { R: 'R', h: 'h', ga: 'γ', mQ: 'm_Q', F: 'F_1', H: 'H' },
    caption: 'The two bearings hold the jib and rub. If the column leans, the load also wants to swing to its lowest place.',
  },
  'mechanical/K-4309': {
    figure: 'crane-articulated-jib', title: 'Jib with two arms',
    labels: { l1: 'l_1', l2: 'l_2', ph: 'φ_k', R: 'R', mQ: 'm_Q', T1: 'T_1' },
    caption: 'The load hangs beside the line of the inner arm, so it also twists this arm.',
  },
  'mechanical/K-4310': {
    figure: 'crane-wall-travelling-jib', title: 'Jib crane on wall rails',
    labels: { h: 'h', R: 'R', b: 'b', al: 'α', H: 'H', V1: 'V_1', V2: 'V_2', mQ: 'm_Q' },
    caption: 'The upper rollers pull on their rail and the lower ones press on theirs.',
  },
  'mechanical/K-5001': {
    figure: 'crane-mast-foot', title: 'Tower crane and the loads at its foot',
    labels: { mi: 'm_i', xi: 'x_i', mQ: 'm_Q', R: 'R', Wi: 'W_i', hi: 'h_i', V: 'V', M: 'M', H: 'H' },
    caption: 'All weights and wind forces meet at the mast foot as V, H and M.',
  },
  'mechanical/K-5003': {
    figure: 'crane-mast-panel', title: 'Mast from the side and from above',
    labels: { p: 'p', a: 'a', N: 'N', V: 'V', M: 'M', C: 'C', T: 'T' },
    caption: 'Four chords at the corners and diagonals in each of the four faces.',
  },
  'mechanical/K-5004': {
    figure: 'crane-chord-panel', title: 'Chord between two nodes and its sections',
    labels: { N: 'N', l1: 'l_1', b: 'b', t: 't' },
    caption: 'The chord bows between the nodes. Its section can be a tube, two welded angles or one angle.',
  },
  'mechanical/K-5005': {
    figure: 'crane-lattice-mast', title: 'Lattice mast and its section',
    labels: { N: 'N', L: 'L', b: 'b', Fc: 'F_c' },
    caption: 'The mast bends as a whole. For bending along the diagonal, one chord carries the largest force.',
  },
  'mechanical/K-5009': {
    figure: 'crane-mast-sway', title: 'Free mast with its loads',
    labels: { H: 'H', F: 'F', M: 'M', q: 'q', N: 'N', D: 'Δ', a: 'a' },
    caption: 'The dashed red line shows the bent mast, much larger than in reality.',
  },
  'mechanical/K-5011': {
    figure: 'crane-cross-base', title: 'Cross base from the side and from above',
    labels: { V: 'V', M: 'M', H: 'H', h: 'h', mB: 'm_B', b: 'b', s: 's', R1: 'R_1', R2: 'R_2', R3: 'R_3' },
    caption: 'With the jib over a corner, this corner gets the most and the opposite one the least.',
  },
  'mechanical/K-5012': {
    figure: 'crane-rail-base', title: 'Travelling base from above',
    labels: { a: 'a', b: 'b', th: 'θ', R1: 'R_1', R2: 'R_2', R3: 'R_3', R4: 'R_4', M: 'M' },
    caption: 'The jib points to the right. The corner next to it gets the most load.',
  },
  'mechanical/K-5101': {
    figure: 'crane-jib-single-tie', title: 'Jib with one tie',
    labels: { L: 'L', lt: 'l_t', h: 'h', al: 'α', q: 'q', P: 'P', xm: 'x_max', T: 'T' },
    caption: 'The tie in red pulls the jib up and presses it against the mast.',
  },
  'mechanical/K-5102': {
    figure: 'crane-jib-two-ties', title: 'Jib with two ties',
    labels: { L: 'L', l1: 'l_1', l2: 'l_2', h: 'h', q: 'q', P: 'P', T1: 'T_1', T2: 'T_2' },
    caption: 'Both ties in red stretch under load. Their stiffness decides how they share it.',
  },
  'mechanical/K-5103': {
    figure: 'crane-jib-chords', title: 'Jib from its end',
    labels: { h: 'h', b: 'b', V: 'V', Sh: 'S_h', T: 'T', Ft: 'F_t', Fb: 'F_b1' },
    caption: 'One chord above, two below. The trolley runs on the two at the bottom.',
  },
  'mechanical/K-5104': {
    figure: 'crane-chord-bending', title: 'Chord with two wheels',
    labels: { p: 'p', c: 'c', P: 'P', Mf: 'M_f', Ms: 'M_s', N: 'N' },
    caption: 'Below: the moment along the chord. It is largest under a wheel and turns its sign at the joints.',
  },
  'mechanical/K-5106': {
    figure: 'crane-flat-top-jib', title: 'Jib in sections',
    labels: { L: 'L', xQ: 'x_Q', li: 'l_i', hi: 'h_i', mQ: 'm_Q', f1: 'f_1', No: 'N', Nu: 'N' },
    caption: 'The upper chords pull and the lower chords press. The dashed line shows how the jib sinks.',
  },
  'mechanical/K-5107': {
    figure: 'crane-luffing-tower', title: 'Luffing jib with ropes and counterweight',
    labels: { L: 'L', h: 'h', xh: 'x_h', xc: 'x_c', th: 'θ', R: 'R', mb: 'm_b', mc: 'm_c', mQ: 'm_Q', S: 'S', N: 'N' },
    caption: 'The ropes pull the jib back and press it against its foot.',
  },
  'mechanical/K-5108': {
    figure: 'crane-counterweight', title: 'Masses of a tower crane',
    labels: { mj: 'm_j', xj: 'x_j', mQ: 'm_Q', R: 'R', mg: 'm_g', xg: 'x_g', mc: 'm_c', xc: 'x_c' },
    caption: 'All distances count from the slew axis in the middle of the mast.',
  },
  'mechanical/K-5109': {
    figure: 'crane-tower-head', title: 'Tower head with ties and legs',
    labels: { T1: 'T_1', T2: 'T_2', a1: 'α_1', a2: 'α_2', h: 'h', x1: 'x_1', x2: 'x_2', N1: 'N_1', N2: 'N_2', mh: 'm_h' },
    caption: 'The jib is on the right and the counter-jib on the left. The legs only take what the two ties do not balance.',
  },
  'mechanical/K-5111': {
    figure: 'crane-load-curve', title: 'Allowable load over the radius',
    labels: { mmax: 'm_max', mR: 'm_R', R1: 'R_1', R: 'R', R0: 'R_0', Re: 'R_e', m0: 'm_0' },
    caption: 'Near the mast the rope sets the limit, farther out the moment of the crane.',
  },
  'mechanical/K-5201': {
    figure: 'crane-mast-ties', title: 'Mast with ties to a building',
    labels: { H: 'H', hi: 'h_i', Ft: 'F_t', Mt: 'M_t', w: 'w', Rn: 'R_n', M0: 'M_0' },
    caption: 'The free part above the highest tie loads this tie most.',
  },
  'mechanical/K-5203': {
    figure: 'crane-tie-rods', title: 'Tie from above',
    labels: { N1: 'N_1', N2: 'N_2', N3: 'N_3', ph: 'φ', F: 'F', T: 'T' },
    caption: 'The axes start in the middle of the mast. The direction of the force counts from the line along the wall.',
  },
  'mechanical/K-5204': {
    figure: 'crane-four-ties', title: 'Mast with four rods to a wall, from above',
    labels: { N1: 'N_1', N2: 'N_2', N3: 'N_3', N4: 'N_4', ph: 'φ', F: 'F', T: 'T' },
    caption: 'The axes start in the middle of the mast. The two inner rods cross and hold the force along the wall.',
  },
  'mechanical/K-5205': {
    figure: 'crane-tie-rod-pin', title: 'Tie rod and its pin',
    labels: { N: 'N', l: 'l', G: 'G', d: 'd', tm: 't_m', ts: 't_s' },
    caption: 'The rod sags below its weight, and compression makes the sag grow.',
  },
  'mechanical/K-5207': {
    figure: 'crane-wall-anchor', title: 'Bracket of a tie rod from above',
    labels: { N: 'N', be: 'β', e: 'e', s: 's', Ft: 'F_t' },
    caption: 'The part of the rod force along the wall bends the bracket and pulls on one line of bolts.',
  },
  'mechanical/K-5208': {
    figure: 'crane-internal-climbing', title: 'Crane mast in a shaft',
    labels: { V: 'V', M: 'M', H: 'H', a: 'a', l: 'l', b: 'b', Fo: 'F_o', Fu: 'F_u' },
    caption: 'The two frames press on opposite walls and hold the moment. The beams below carry the weight.',
  },
  'mechanical/K-5209': {
    figure: 'crane-climb-beams', title: 'Tower legs on a beam between two walls',
    labels: { l: 'l', a: 'a', s: 's', P1: 'P_1', P2: 'P_2', A: 'A', B: 'B' },
    caption: 'Two legs of the tower stand on each beam. Brackets carry the beam at the walls.',
  },
  'mechanical/K-5210': {
    figure: 'crane-climbing-balance', title: 'Upper part of the crane on the climbing cylinder',
    labels: { mj: 'm_j', xj: 'x_j', mb: 'm_b', x0: 'x_0', mg: 'm_g', mc: 'm_c', Fc: 'F_c', hr: 'h_r' },
    caption: 'The cylinder in red carries the whole upper part. The rollers only guide it.',
  },
  'mechanical/K-5213': {
    figure: 'crane-embedded-leg', title: 'Leg of a tower crane in its foundation',
    labels: { T: 'T', V: 'V', d: 'd', H: 'H', b: 'b', c: 'c', c1: 'c_1' },
    caption: 'A pull tries to lift the body of concrete above the anchor plate.',
  },
  'mechanical/K-6001': {
    figure: 'crane-outriggers', title: 'Mobile crane on its feet, from above',
    labels: { L: 'L', B: 'B', ph: 'φ', r: 'r', xs: 'x_s', mQ: 'm_Q', R1: 'R_1', R2: 'R_2', R3: 'R_3', R4: 'R_4' },
    caption: 'The foot closest to the load carries the most. In this picture x_s is negative, because the slew axis lies behind the middle of the feet.',
  },
  'mechanical/K-6003': {
    figure: 'crane-outrigger-beam', title: 'Sliding beam in its box',
    labels: { R: 'R', c: 'c', e: 'e', b: 'b', R1: 'R_1', R2: 'R_2' },
    caption: 'The front pad presses down on the beam and the rear pad presses up.',
  },
  'mechanical/K-6004': {
    figure: 'crane-pad', title: 'Foot on a pad',
    labels: { R: 'R', a: 'a', B: 'B_u', t: 't', e: 'e', q: 'q' },
    caption: 'The ground presses on the whole pad. The parts beside the foot bend upward.',
  },
  'mechanical/K-6007': {
    figure: 'crane-crawler-pressure', title: 'Pressure below a track',
    labels: { L: 'L', B: 'B', b: 'b', pmax: 'p_max', pmin: 'p_min', W: 'm' },
    caption: 'Left: one track from the side with the pressure of the ground. Right: both tracks from above, with the centre of all masses in red.',
  },
  'mechanical/K-6008': {
    figure: 'crane-crawler-mats', title: 'Mat across a track',
    labels: { b: 'b', c: 'c', Le: 'L_e', Lm: 'L_m', t: 't', p: 'p', pg: 'p_g' },
    caption: 'The ground presses only on the useful length. The ends of a weak mat carry nothing.',
  },
  'mechanical/K-6009': {
    figure: 'crane-crawler-frame', title: 'Track frame of a crawler crane from the side',
    labels: { R1: 'R_1', R2: 'R_2', a: 'a', l: 'l', p: 'p' },
    caption: 'With the load to the front, the front cross beam and the ground below it carry the most.',
  },
  'mechanical/K-6010': {
    figure: 'crane-pick-carry', title: 'Crane that drives with a load',
    labels: { xc: 'x_c', L: 'L', aQ: 'a_Q', hQ: 'h_Q', mc: 'm_c', mQ: 'm_Q', Rv: 'R_v', Rh: 'R_h', a: 'a' },
    caption: 'The load in front takes weight off the rear axle. When the crane brakes, the load pulls forward at the boom head.',
  },
  'mechanical/K-6012': {
    figure: 'crane-tandem-lift', title: 'Load on two hooks',
    labels: { a: 'a', b: 'b', F1: 'F_1', F2: 'F_2', W: 'm' },
    caption: 'The second hook runs ahead, so the load tilts. The dashed line joins the lifting points.',
  },
  'mechanical/K-6102': {
    figure: 'crane-portal-corners', title: 'Slewing crane on a portal',
    labels: { R: 'R', ph: 'φ', B: 'B', S: 'S', mQ: 'm_Q', mu: 'm_u', Rmax: 'R_max', Rmin: 'R_min' },
    caption: 'The corner below the boom gets the largest load, the one behind it the smallest.',
  },
  'mechanical/K-6103': {
    figure: 'crane-slewing-column', title: 'Slewing column and its upper rollers',
    labels: { R: 'R', h: 'h', mQ: 'm_Q', mu: 'm_u', al: 'α', Ho: 'H_o', Hu: 'H_u', W: 'W', P1: 'P_1', P2: 'P_2' },
    caption: 'Two side forces hold the moment. At the upper ring two roller groups share the force.',
  },
  'mechanical/K-6104': {
    figure: 'crane-portal-jib', title: 'Jib with luffing rope and load',
    labels: { L: 'L', th: 'θ', mJ: 'm_J', T: 'T', mQ: 'm_Q' },
    caption: 'The luffing rope and the load press the jib together. Slewing and wind bend it sideways.',
  },
  'mechanical/K-6106': {
    figure: 'crane-quay-stays', title: 'Boom with forestay and backstay',
    labels: { L: 'L', xs: 'x_s', h: 'h', xa: 'x_a', al: 'α', be: 'β', S: 'S', T: 'T', mQ: 'm_Q', xQ: 'x_Q', V0: 'V_0' },
    caption: 'The forestay carries the outer part of the boom and presses the boom against its hinge.',
  },
  'mechanical/K-6109': {
    figure: 'crane-quay-legs', title: 'Quay crane from the side',
    labels: { S: 'S', x: 'x_i', hx: 'h_x', m: 'm_i', W: 'W_x', R1: 'R_1', R3: 'R_3' },
    caption: 'With the trolley at the outreach, the water side legs carry the most.',
  },
  'mechanical/K-6110': {
    figure: 'crane-storm-ties', title: 'Four ties at the corner of a crane',
    labels: { L: 'L', g: 'g', U: 'U', T: 'T', Tn: 'T_n' },
    caption: 'The loose tie at the right begins to pull only after the corner has lifted.',
  },
  'mechanical/K-6201': {
    figure: 'ship-crane-hoist', title: 'Hoisting coefficient over the speed',
    labels: { psi: 'ψ_CZ', V: 'V_h', Vm: 'V_min' },
    caption: 'Slow cranes use a smallest speed. From 1 m/s the coefficient stays the same.',
  },
  'mechanical/K-6202': {
    figure: 'ship-crane-heel', title: 'Deck crane on a ship that leans',
    labels: { x0: 'x_0', z0: 'z_0', lam: 'λ', mi: 'm_i', SX: 'S_X0', SZ: 'S_Z0' },
    caption: 'When the ship leans, the weight of load and crane gets a part along the deck.',
  },
  'mechanical/K-6205': {
    figure: 'ship-crane-pedestal', title: 'Pedestal with moment and vertical force',
    labels: { M: 'M', Q: 'Q', D: 'D', t: 't' },
    caption: 'The moment presses on one side of the tube, and the vertical force adds to it.',
  },
  'mechanical/K-6207': {
    figure: 'crane-union-purchase', title: 'One hook on two ropes',
    labels: { l: 'l', x: 'x', h1: 'h_1', D: 'Δ', b: 'β', S1: 'S_1', S2: 'S_2', mQ: 'm_Q' },
    caption: 'The higher the hook, the flatter the ropes and the larger their pull.',
  },
  'mechanical/K-6301': {
    figure: 'crane-guyed-derrick', title: 'Mast with guys and boom',
    labels: { H: 'H', L: 'L', th: 'θ', be: 'β', S: 'S_max', Z: 'Z', mQ: 'm_Q', R: 'R' },
    caption: 'The guy opposite the load, in red, carries the largest pull. The dashed guy may go slack.',
  },
  'mechanical/K-6303': {
    figure: 'crane-stiff-leg-derrick', title: 'Derrick with two stiff legs',
    labels: { h: 'h', b: 'b', R: 'R', mQ: 'm_Q', ps: 'ψ', a: 'α', N1: 'N_1' },
    caption: 'The legs hold the mast head. A leg pulls when the boom points away from it and pushes when the boom is above it.',
  },
  'mechanical/K-6304': {
    figure: 'crane-gin-pole', title: 'Leaning pole with back guy',
    labels: { L: 'L', th: 'θ', be: 'β', P: 'P', T: 'T', N: 'N', K: 'K', r: 'r', d: 'd' },
    caption: 'Shear legs look the same from the side, but stand on two feet.',
  },
  'mechanical/K-6306': {
    figure: 'crane-cableway', title: 'Track rope with a load',
    labels: { l: 'l', x: 'x', f: 'f', h: 'h', P: 'P', S: 'S_max' },
    caption: 'The sag counts from the straight dashed line down to the load. The largest tension acts at the higher support.',
  },
  'mechanical/K-6307': {
    figure: 'crane-cable-tower', title: 'Tower with back stay and anchor block',
    labels: { be: 'β', ga: 'γ', h: 'h', mA: 'm_A', T: 'T', S: 'S', VA: 'V_A', N: 'N', W: 'W' },
    caption: 'The back stay holds the pull of the track rope. It presses on the tower and lifts the block.',
  },
  'mechanical/K-6309': {
    figure: 'crane-bridge-launcher', title: 'Launching girder before its nose lands',
    labels: { L: 'L', x1: 'x_1', x2: 'x_2', mi: 'm_i', f: 'f', R1: 'R_1', R2: 'R_2' },
    caption: 'The part behind the front support must outweigh the nose.',
  },
  'mechanical/K-6310': {
    figure: 'crane-girder-erector', title: 'Erecting machine with a girder',
    labels: { L: 'L', x1: 'x_i', Rf: 'R_f', Rr: 'R_r', e: 'e', B: 'B', R1: 'R_1', R2: 'R_2', Fw: 'F_w' },
    caption: 'From the side and from the front. A girder set to one side loads the feet on that side.',
  },
  'mechanical/K-6311': {
    figure: 'crane-hoist-mast', title: 'Hoist mast with wall ties and a cage',
    labels: { e: 'e', L: 'L', h: 'h', a: 'a', mQ: 'm_Q', W: 'W', A: 'A' },
    caption: 'The cage pulls the mast away from the wall. The top tie holds it back.',
  },
  'mechanical/K-6312': {
    figure: 'crane-four-girders', title: 'Trolley on four girders',
    labels: { b1: 'b_1', b2: 'b_2', e: 'e', mQ: 'm_Q' },
    caption: 'The main trolley rests on two outer and two inner girders. The load can hang off the middle.',
  },
  'mechanical/K-6313': {
    figure: 'crane-stacker-mast', title: 'Stacker crane that speeds up',
    labels: { h: 'h', z: 'z', e: 'e', a: 'a', u2: 'u_2', mQ: 'm_Q', mt: 'm_t', kt: 'k_θ' },
    caption: 'The masses stay behind and bend the mast. The load on the forks bends it as well.',
  },
  'mechanical/K-6315': {
    figure: 'crane-light-rail', title: 'Light rail on hangers with a trolley',
    labels: { a: 'a', e: 'e', c: 'c', P: 'P', R: 'R' },
    caption: 'The trolley bends the rail between two hangers. The end at the right is free.',
  },
  'mechanical/K-6316': {
    figure: 'crane-gantry-leg', title: 'Leg of a hydraulic gantry on its base',
    labels: { h: 'h', b: 'b', de: 'δ', P: 'P', H: 'H' },
    caption: 'The load follows the top of the leg and pushes beside the middle of the base.',
  },
  'mechanical/K-6317': {
    figure: 'crane-lift-tower', title: 'Lifting tower between its guys',
    labels: { P: 'P', T1: 'T_1', T2: 'T_2', h: 'h', al: 'α', w: 'w' },
    caption: 'Wind and lean pull on the guys of one side and unload the other side.',
  },
  'mechanical/K-7001': {
    figure: 'crane-tipping-edges', title: 'Supports and tipping edges from above',
    labels: { a: 'a', x: 'x_k', y: 'y_k', mk: 'm_k' },
    caption: 'The crane falls over a line between two outer supports. The red edge is the nearest to the center.',
  },
  'mechanical/K-7002': {
    figure: 'crane-tipping', title: 'Tower crane on its tipping lines',
    labels: { mG: 'm_G', af: 'a_f', ar: 'a_r', aP: 'a_P', mP: 'm_P', Mw: 'M_w1' },
    caption: 'The crane can tip about each of the two red supports: forward with the load, backward when the load drops off.',
  },
  'mechanical/K-7003': {
    figure: 'crane-mobile', title: 'Mobile crane with its load',
    labels: { mG: 'm_G', aG: 'a_G', aP: 'a_P', b: 'b', mF: 'm_F', mP: 'm_P' },
    caption: 'The crane tips about the front supports when the load moment is larger than the moment of its own mass.',
  },
  'mechanical/K-7005': {
    figure: 'crane-tipping-load', title: 'Mobile crane about its tipping edge',
    labels: { R: 'R', xb: 'x_b', a: 'a', xG: 'x_G', mG: 'm_G', mb: 'm_b', mK: 'm_K' },
    caption: 'The crane weight holds. Boom and load tip it about the red edge.',
  },
  'mechanical/K-7007': {
    figure: 'tower-erection-stability', title: 'Tower crane with one part on the hook',
    labels: { mi: 'm_i', xi: 'x_i', R: 'R', h: 'h', mP: 'm_P' },
    caption: 'Ballast and the mounted counter-jib hold the crane. The part on the hook tips it.',
  },
  'mechanical/K-7008': {
    figure: 'crane-stability-checks', title: 'Crane between its two tipping lines',
    labels: { mG: 'm_G', af: 'a_f', ar: 'a_r', aP: 'a_P', mP: 'm_P', Mw: 'M_w1', MD: 'M_D1' },
    caption: 'With load the crane tips over the front line, without load over the rear one.',
  },
  'mechanical/K-7009': {
    figure: 'crane-japan-stability', title: 'Crane between its two tipping lines',
    labels: { G: 'm_G', a: 'a', b: 'b', R: 'R', Q: 'm_Q', MW: 'M_W' },
    caption: 'The load tips the crane to the front. If it springs back, the crane can tip to the rear.',
  },
  'mechanical/K-7011': {
    figure: 'crane-tipping-angle', title: 'Tipping angle of a mobile crane',
    labels: { thA: 'θ_A', xS: 'x_S', hS: 'h_S', H: 'H', R: 'R', mQ: 'm_Q' },
    caption: 'The crane tips when the common centre of mass passes over the tipping line.',
  },
  'mechanical/K-7012': {
    figure: 'mobile-crane-slope', title: 'Mobile crane on a slope',
    labels: { i: 'i', mG: 'm_G', mQ: 'm_Q' },
    caption: 'On a slope the load moves away from the tipping line and the crane moves toward it.',
  },
  'mechanical/K-7013': {
    figure: 'crane-ballast-range', title: 'Crane with ballast and its two tipping edges',
    labels: { a: 'a', b: 'b', xB: 'x_B', B: 'B', G: 'G', x1: 'x_1', P: 'P', R: 'R' },
    caption: 'With load the crane tips about the front edge, without load about the rear edge.',
  },
  'mechanical/K-7015': {
    figure: 'crane-floating-heel', title: 'Floating crane with a load over the side',
    labels: { yQ: 'y_Q', zQ: 'z_Q', D: 'D', mQ: 'm_Q', mB: 'm_B', th: 'θ', Mw: 'M_w' },
    caption: 'The ballast works against the load. The load acts as if it were at the boom head.',
  },
  'mechanical/K-7101': {
    figure: 'crane-drift', title: 'Gantry crane in the wind',
    labels: { Fw: 'F_w', Rb: 'R_b', Rf: 'R_f', N: 'N_req' },
    caption: 'The red wheel is braked. The clamp on the right squeezes the rail head from both sides.',
  },
  'mechanical/K-7103': {
    figure: 'crane-rail-clamp', title: 'Spring clamp on a rail head',
    labels: { a: 'a', b: 'b', S: 'S', N: 'N' },
    caption: 'The spring pushes the levers apart at the top, so the jaws close at the bottom.',
  },
  'mechanical/K-7104': {
    figure: 'crane-rail-skate', title: 'Wheel on a rail skate',
    labels: { P: 'P', r: 'r', t: 't', hs: 'h_s', W: 'W', F1: 'F_1' },
    caption: 'The weight on the tongue presses the skate to the rail, and friction holds the crane.',
  },
  'mechanical/K-7105': {
    figure: 'crane-anchor-pin', title: 'Pin in its guides and in the plate',
    labels: { Fs: 'F_s', d: 'd', s: 's', t: 't', a: 'a', e: 'e', R1: 'R_1', R2: 'R_2', F: 'F' },
    caption: 'The plate in the ground holds the end of the pin. The two guides hold the pin on the crane.',
  },
  'mechanical/K-7106': {
    figure: 'crane-storm-lashing', title: 'Crane tied down against the storm',
    labels: { W: 'W', hW: 'h_W', F: 'F', be: 'β', B: 'B', xS: 'x_S', FV: 'F_V', R: 'R' },
    caption: 'The ropes on the windward side hold the crane down and back.',
  },
  'mechanical/K-7107': {
    figure: 'crane-weathervaning', title: 'Tower crane in the wind, from above',
    labels: { th: 'θ_0', A: 'A_i', x: 'x_i', q: 'q', Mq: 'M_q' },
    caption: 'The wind presses more on the long jib and turns it until it points away from the wind.',
  },
  'mechanical/K-7108': {
    figure: 'crane-wheel-slip', title: 'Crane that starts against the wind',
    labels: { m: 'm', a: 'a', Pi: 'P_i', Fw: 'F_w', F: 'F' },
    caption: 'All driven wheels push with the same force. The one with the least load slips first.',
  },
  'mechanical/K-7202': {
    figure: 'crane-support-loads', title: 'Crane base on four supports',
    labels: { a: 'a', b: 'b', V: 'V_i', Ma: 'M_a', Ha: 'H_a', R1: 'R_1', R2: 'R_2' },
    caption: 'Vertical force and moments at the middle of the base give four different corner loads.',
  },
  'mechanical/K-7204': {
    figure: 'crane-rail-on-ground', title: 'Rail on sleepers and its moment',
    labels: { Pi: 'P_i', t: 't', w: 'w', M1: 'M_1', M2: 'M_2' },
    caption: 'The rail sinks below the wheels and spreads their load over several sleepers.',
  },
  'mechanical/K-7208': {
    figure: 'crane-rail-line-load', title: 'Wheel loads that spread with depth',
    labels: { P: 'P', s: 's', h: 'h', al: 'α', q: 'q', L: 'L' },
    caption: 'The strips overlap below the rail. Evened out over the whole group they give the load per metre.',
  },
  'mechanical/K-8001': {
    figure: 'crane-slewing-ring', title: 'Loads on the ring of a slewing crane',
    labels: { mQ: 'm_Q', R: 'R', mb: 'm_b', xb: 'x_b', mc: 'm_c', xc: 'x_c', V: 'V', M: 'M' },
    caption: 'All weights above the ring meet in one axial load and one tilting moment.',
  },
  'mechanical/L-2006': {
    figure: 'wind-profile', title: 'Wind profile and the height z',
    labels: { z: 'z', q: 'K_z' },
    caption: 'Wind speed grows with height above the ground, faster over open terrain than over a city. K_z scales the velocity pressure from the reference height of 33 ft in Exposure C to the height z and exposure of the site.',
  },
  'mechanical/L-2007': {
    figure: 'wind-profile', title: 'Velocity pressure at a height',
    labels: { q: 'q_z', V: 'V' },
    caption: 'The basic wind speed V is a gust speed at 33 ft over open terrain. The exposure coefficient moves it to the height and terrain of the site, and the velocity pressure q_z is what that wind exerts when it is brought to rest.',
  },
  'mechanical/L-3002': {
    figure: 'wind-profile', title: 'Roughness factor at the height z',
    labels: { z: 'z', q: 'c_r' },
    caption: 'The mean wind grows with the logarithm of the height above the ground. The roughness factor c_r sets how much faster it blows at the height z than the basic wind velocity at 10 m over open country.',
  },
  'mechanical/L-3004': {
    figure: 'wind-profile', title: 'Mean wind velocity at the height z',
    labels: { z: 'z', q: 'I_v', V: 'v_m' },
    caption: 'The mean wind velocity v_m follows a logarithmic profile. The turbulence intensity I_v, the gustiness relative to the mean, is largest near the ground and over rough terrain.',
  },
  'mechanical/L-3005': {
    figure: 'wind-profile', title: 'Peak velocity pressure at the height z',
    labels: { z: 'z', q: 'q_p', V: 'v_m' },
    caption: 'The mean wind velocity v_m follows a logarithmic profile set by the roughness of the terrain. The peak velocity pressure q_p adds the effect of gusts, which is larger near the ground and over rough terrain.',
  },
  'mechanical/L-4003': {
    figure: 'wind-profile', title: 'Wind profile and the height z',
    labels: { z: 'z', q: 'μ_z' },
    caption: 'Wind speed grows with height above the ground. μ_z is the ratio of the wind pressure at the height z over the terrain of the site to the basic wind pressure, which is defined at 10 m over open flat country.',
  },
  'mechanical/L-4005': {
    figure: 'wind-profile', title: 'Wind load on a surface at the height z',
    labels: { z: 'z', q: 'w_k' },
    caption: 'The wind load w_k acts normal to the surface. It is the basic wind pressure scaled for the height, the shape of the building and the dynamic response of the structure.',
  },
  'mechanical/L-4006': {
    figure: 'wind-profile', title: 'Wind load on cladding at the height z',
    labels: { z: 'z', q: 'w_k' },
    caption: 'Cladding responds to short gusts rather than to the mean wind, so its load uses the gust factor and local shape coefficients, which are higher near edges and corners.',
  },
  'mechanical/L-4201': {
    figure: 'wind-profile', title: 'Along-wind vibration of a tall structure',
    labels: { z: 'z', q: 'β_z' },
    caption: 'A tall flexible structure sways in the gusts. β_z adds the background part of the gust loading and the resonant part from vibration in the first mode to the mean wind load at the height z.',
  },
  'mechanical/L-4203': {
    figure: 'wind-profile', title: 'Gust factor at the height z',
    labels: { z: 'z', q: 'β_gz' },
    caption: 'Gusts are stronger relative to the mean wind near the ground and over rough terrain. β_gz turns the mean wind pressure into the peak gust pressure that cladding has to carry.',
  },
  'mechanical/L-4004': {
    figure: 'wind-profile', title: 'Terrain correction at the height z',
    labels: { z: 'z', q: 'η' },
    caption: 'Wind speeds up as it climbs over a hill or escarpment, most near the crest and close to the ground. η scales the height factor of flat ground for that effect, and falls back to 1 at the foot of the slope.',
  },
  'mechanical/V-9002': {
    figure: 'exchanger-temps', title: 'Stream temperatures along a counterflow exchanger',
    labels: { Th1: 'T_h1', Th2: 'T_h2', Tc1: 'T_c1', Tc2: 'T_c2', dT1: 'Δ T_1', dT2: 'Δ T_2' },
    caption: 'Drawn for counterflow: the hot stream enters on the left, the cold stream on the right. The two terminal differences are those between the streams at each end. In parallel flow both streams enter at the same end and the differences are taken there and at the common outlet end.',
  },
  'mechanical/V-9003': {
    figure: 'exchanger-temps', title: 'Terminal temperatures of the two streams',
    labels: { Th1: 'T_h1', Th2: 'T_h2', Tc1: 'T_c1', Tc2: 'T_c2' },
    caption: 'The four terminal temperatures, drawn as they would run in pure counterflow. In a shell with several tube passes part of the tube side runs in parallel flow, so the mean temperature difference is lower by the factor F.',
  },
  'mechanical/V-9004': {
    figure: 'exchanger-temps', title: 'Terminal temperatures of the two streams',
    labels: { Th1: 'T_h1', Th2: 'T_h2', Tc1: 'T_c1', Tc2: 'T_c2' },
    caption: 'The four terminal temperatures, drawn as they would run in pure counterflow, the reference for the factor F. In crossflow the streams run at right angles, so the outlet temperature varies across each outlet face and the values given are the mixed means.',
  },
  'mechanical/V-9005': {
    figure: 'exchanger-temps', title: 'Terminal temperatures of the two streams',
    labels: { Th1: 'T_h1', Th2: 'T_h2', Tc1: 'T_c1', Tc2: 'T_c2' },
    caption: 'Drawn without a temperature cross: the cold outlet stays below the hot outlet. When the cold stream must leave hotter than the hot stream leaves, one shell with several tube passes is no longer enough.',
  },
  'mechanical/V-9006': {
    figure: 'exchanger-temps', title: 'Inlet and outlet temperatures of the two streams',
    labels: { Th1: 'T_h1', Th2: 'T_h2', Tc1: 'T_c1', Tc2: 'T_c2' },
    caption: 'Drawn for counterflow. The effectiveness compares the heat exchanged with the most that could be exchanged, which would bring the stream with the smaller heat capacity rate to the inlet temperature of the other stream.',
  },
  'mechanical/V-9008': {
    figure: 'pipe-section', title: 'Tube cross section',
    labels: { D: 'd_o', t: 's' },
    caption: 'The overall coefficient is referred to the outside surface of the tube. The film and fouling on the inside act on the smaller inside surface, so their resistances are multiplied by the ratio of the diameters.',
  },
  'mechanical/V-9101': {
    figure: 'pipe-section', title: 'Tube cross section',
    labels: { D: 'd_o', t: 's' },
    caption: 'The flow area of one tube is that of its bore, the outside diameter less twice the wall thickness. The tubes of one pass are in parallel; each further pass sends the same flow through fewer tubes.',
  },
  'mechanical/V-9102': {
    figure: 'pipe-section', title: 'Tube cross section',
    labels: { D: 'd_o', t: 's' },
    caption: 'The film coefficient acts on the inside surface of the tube. Referred to the outside surface, on which the overall coefficient is based, it is smaller by the ratio of the inside to the outside diameter.',
  },
  'mechanical/V-9103': {
    figure: 'pipe-section', title: 'Tube cross section',
    labels: { D: 'd_o', t: 's' },
    caption: 'The friction loss is that of the bore over the length of all passes. At each pass the fluid also leaves the tubes, turns in the header and enters the next tubes, which is allowed for by a number of velocity heads.',
  },
  'mechanical/V-9012': {
    figure: 'pipe-section', title: 'Tube cross section',
    labels: { D: 'd_o', t: 's' },
    caption: 'The temperature falls from the hotter fluid through its film, any deposit, the tube wall, the deposit and the film on the other side. The wall temperatures given are those of the metal surfaces.',
  },
  'mechanical/M-1003': {
    figure: 'fit-zones', title: 'Tolerance zones of the hole and the shaft',
    labels: { D: 'D', ES: 'ES', EI: 'EI', es: 'es', ei: 'ei', Smax: 'S_max', Smin: 'S_min' },
    caption: 'Drawn for a clearance fit. Deviations are measured from the zero line, which stands for the nominal size D, and are positive upwards. When the zone of the shaft reaches above the zone of the hole, a clearance turns negative and becomes an interference.',
  },
  'mechanical/M-1010': {
    figure: 'dimension-chain', title: 'Dimensions that add up to a gap',
    labels: { X: 'X_0' },
    caption: 'The gap X_0 is what the other dimensions leave over. A dimension that opens the gap when it grows has the coefficient +1, one that closes it −1. In the worst case every tolerance adds to that of the gap in full.',
  },
  'mechanical/M-1011': {
    figure: 'dimension-chain', title: 'Dimensions that add up to a gap',
    labels: { X: 'X_0' },
    caption: 'The gap X_0 is what the other dimensions leave over. It is unlikely that all parts are at their worst limit in the same assembly, so the tolerances are added as squares and most gaps fall in a narrower band.',
  },
  'mechanical/M-1013': {
    figure: 'bell-limits', title: 'Scatter of a size between its limits',
    labels: { L: 'L', U: 'U', m: 'm', s: 'σ', low: 'ppm_L', high: 'ppm_U' },
    caption: 'The curve shows how often each size turns up. The parts in the tails beyond the limits are out of tolerance.',
  },
  'mechanical/M-1014': {
    figure: 'fit-zones', title: 'Clearances at the operating temperature',
    labels: { D: 'D', Smax: 'S_max,t', Smin: 'S_min,t' },
    caption: 'Each part grows in proportion to its diameter, its expansion coefficient and its own temperature rise. A hole that grows more than the shaft moves the two zones apart; a shaft that grows more moves them together.',
  },
  'mechanical/M-1015': {
    figure: 'material-condition', title: 'Allowed tolerance over the size of a hole',
    labels: { T: 'T', Tmax: 'T_max', dM: 'd_M', dL: 'd_L', da: 'd_a', tz: 't_z' },
    caption: 'With the maximum material condition the tolerance starts with T at the smallest hole and grows by the same amount as the hole. The red point is a measured hole.',
  },
  'mechanical/M-1016': {
    figure: 'hole-position', title: 'Clearance of the screw and zone of the hole axis',
    labels: { F: 'F', H: 'H', T: 'T_1', x: 'x', y: 'y' },
    caption: 'The hole axis may lie anywhere in the red zone, drawn much too large. The red point is a measured hole with the offsets x and y.',
  },
  'mechanical/M-1017': {
    figure: 'gauge-zones', title: 'Zones of the GO and NO GO gauge for a hole',
    labels: { G: 'G', K: 'K', H: 'H', z: 'z', w: 'GO_w' },
    caption: 'The hole has to end between K and G. The new GO gauge (red) lies above K and may wear down to its limit. The NO GO gauge lies on G.',
  },
  'mechanical/M-1018': {
    figure: 'cone-taper', title: 'Cone with its angle at the tip',
    labels: { D: 'D', d: 'd', L: 'L', a: 'α' },
    caption: 'The taper is the difference of the diameters over the length. The lathe slide is set to half of the angle.',
  },
  'mechanical/M-1101': {
    figure: 'feed-marks', title: 'Ridges left by a round tool nose',
    labels: { f: 'f', r: 'r', z: 'Rz' },
    caption: 'Each turn of the work moves the tool on by the feed f. Between the paths of its round nose a ridge is left standing.',
  },
  'mechanical/M-1102': {
    figure: 'hardness-dent', title: 'Dent of a Vickers test and the strength that belongs to it',
    labels: { H: 'HV', m: 'R_m', e: 'R_e' },
    caption: 'Left: a pyramid of diamond presses into the steel. Right: tensile strength (red) and yield strength (dark) grow in a straight line with the hardness.',
  },
  'mechanical/M-1108': {
    figure: 'plastic-growth', title: 'Plastic bar that grows by moisture and heat',
    labels: { l: 'l', dw: 'Δ l_w', dt: 'Δ l_T', s: 'σ' },
    caption: 'A dry bar of the length l grows by Δl_w when it takes up water and by Δl_T when it gets warm. The stress σ stretches it as well. The growth is drawn much too large.',
  },
  'mechanical/M-1109': {
    figure: 'hardened-depth', title: 'Thin test bar and thick part after quenching',
    labels: { D: 'd_eff', s: 'R_mN', k: 'R_m' },
    caption: 'The thin bar is hardened through. In the thick bar only a ring becomes fully hard (red), so its strength is lower.',
  },
  'mechanical/M-1111': {
    figure: 'elastic-cube', title: 'Pull, shear and pressure',
    labels: { E: 'E', nu: 'ν', G: 'G', K: 'K' },
    caption: 'Pulled, a block gets longer and thinner. Pushed sideways it slants, and pressure from all sides makes it smaller. Two of these answers give the third.',
  },
  'mechanical/M-1113': {
    figure: 'stress-element', title: 'Stresses on a small element',
    labels: { sx: 'σ_x', sy: 'σ_y', txy: 'τ_xy', s1: 'σ_1', s3: 'σ_3' },
    caption: 'Turned to the right angle, the element carries normal stresses only: the principal stresses. The theories combine them in different ways into one equivalent stress.',
  },
  'mechanical/M-1115': {
    figure: 'bell-overlap', title: 'Scatter of stress and strength',
    labels: { T: 'σ_m', S: 'S', sT: 's_σ', sS: 's_S', P: 'P_f' },
    caption: 'A part fails when its strength is below its stress. This can happen only where the two curves overlap.',
  },
  'mechanical/M-1201': {
    figure: 'shoulder-fillet', title: 'Shaft shoulder with its fillet',
    labels: { d: 'd', D: 'D', r: 'r', M: 'M', s: 'σ_bk' },
    caption: 'The stress is highest in the fillet, just where the thin part begins. It falls quickly towards the axis.',
  },
  'mechanical/M-1202': {
    figure: 'groove-shaft', title: 'Groove with a round bottom in a shaft',
    labels: { d: 'd', D: 'D', r: 'r', F: 'F', s: 'σ_tk' },
    caption: 'The lines of force crowd together below the groove. The stress peaks at its bottom.',
  },
  'mechanical/M-1203': {
    figure: 'shaft-cross-hole', title: 'Shaft with a hole across it',
    labels: { d: 'd', h: 'd_h', f: 'F', t: 'T', s: 'σ_zmax' },
    caption: 'The stress is highest at the edge of the hole, where the red marks are. Here the hole is turned so that you look through it.',
  },
  'mechanical/M-1204': {
    figure: 'hole-stress', title: 'Strip with a round hole and the stress beside it',
    labels: { s: 'σ_g', m: 'σ_max', d: 'd', w: 'w' },
    caption: 'The arrows beside the hole show the stress in the net section. It is highest at the edge of the hole and falls quickly away from it.',
  },
  'mechanical/M-1208': {
    figure: 'notch-layer', title: 'Groove in a round bar under changing load',
    labels: { r: 'r', w: 'ω', s: 'σ_a', A: 'A' },
    caption: 'The high stress at the bottom of the groove reaches only a thin layer. The constant A stands for the depth over which steel averages it.',
  },
  'mechanical/M-1209': {
    figure: 'gradient-at-notch', title: 'Stress below the root of a notch',
    labels: { r: 'r' },
    caption: 'The stress (red) falls quickly away from the root of the notch. The dashed line shows how steeply it starts to fall.',
  },
  'mechanical/M-1210': {
    figure: 'rough-profile', title: 'Magnified profile of a machined surface',
    labels: { z: 'Rz' },
    caption: 'A changing stress opens a crack at the deepest groove first. The height of the ridges is drawn much too large.',
  },
  'mechanical/M-1211': {
    figure: 'two-notches', title: 'Hole close to a shaft shoulder',
    labels: { a: 'a', r: 'r_1', h: 'r_2', k: 'K' },
    caption: 'Each notch disturbs the stress around it (red). Where the two zones overlap, the effects add up.',
  },
  'mechanical/M-1212': {
    figure: 'notch-hyperbola', title: 'Stress and strain at a notch',
    labels: { se: 'σ_e', smax: 'σ_max', emax: 'ε_max' },
    caption: 'The dashed straight line is the elastic calculation, the black curve the real material. The answer lies where the red curve, on which stress times strain stays the same, meets the black one.',
  },
  'mechanical/M-1213': {
    figure: 'curved-beam', title: 'Hook and the stress in its section',
    labels: { F: 'F', ri: 'r_i', h: 'h', si: 'σ_i', so: 'σ_o' },
    caption: 'In a curved bar the stress does not follow a straight line. It is highest at the inside of the bend.',
  },
  'mechanical/M-1302': {
    figure: 'haigh-diagram', title: 'Amplitude and mean stress, Goodman line',
    labels: { sa: 'σ_a', sm: 'σ_m', rm: 'R_m', sar: 'σ_ar,G' },
    caption: 'The line from the tensile strength R_m through the stress in the part meets the vertical axis at the amplitude that does the same damage without a mean stress. The other rules use other lines or curves.',
  },
  'mechanical/M-1303': {
    figure: 'haigh-diagram', title: 'Haigh diagram',
    labels: { sa: 'σ_a', sm: 'σ_m', limit: 'σ_w', rm: 'R_m', re: 'R_e' },
    caption: 'The point is the stress in the part. The arrow shows a load that grows in proportion; it ends on the Goodman line. Its length over the distance of the point is the safety factor. The dashed line marks yielding.',
  },
  'mechanical/M-1304': {
    figure: 'sn-curve', title: 'S-N line of a machine part',
    labels: { stress: 'σ_a', n: 'N', limit: 'σ_2' },
    caption: 'On logarithmic axes the strength falls along a straight line down to point 2 and stays there if the line is taken as horizontal. The amplitude is read across to the line and down to the cycles.',
  },
  'mechanical/M-1305': {
    figure: 'strain-life', title: 'Strain and life',
    labels: { ea: 'ε_a', N: 'N', ee: 'ε_e', ep: 'ε_p', Nt: 'N_t' },
    caption: 'The full curve is the sum of the steep plastic line and the flat elastic line. Left of their crossing the plastic part decides, right of it the elastic part.',
  },
  'mechanical/M-1306': {
    figure: 'sn-curve', title: 'Straight S-N line of a machine part',
    labels: { stress: 'σ_eq', limit: 'σ_f' },
    caption: 'Stress amplitude against cycles on logarithmic axes. Below the limit σ_f the line goes on or stops, depending on the choice made. The amplitude σ_eq, held constant, would do the same damage as the whole spectrum.',
  },
  'mechanical/M-1307': {
    figure: 'rainflow-history', title: 'Stress over time with its cycles',
    labels: { sj: 'σ_j', dg: 'Δ σ', sm: 'σ_m' },
    caption: 'The small swings (red) are closed loops: the stress comes back to where it left the larger swing. What is left without them is the largest cycle.',
  },
  'mechanical/M-1308': {
    figure: 'load-steps', title: 'Load spectrum and its equivalent load',
    labels: { F: 'F_i', n: 'n_i', eq: 'F_eq', max: 'F_max' },
    caption: 'Each bar is one step with its load and its number of cycles. The dashed line does the same damage as all steps together.',
  },
  'mechanical/M-1309': {
    figure: 'stress-element', title: 'Amplitudes on a small element',
    labels: { sx: 'σ_xa', sy: 'σ_ya', txy: 'τ_a' },
    caption: 'All amplitudes rise and fall together. The criterion uses them like an equivalent stress and adds the mean normal stresses.',
  },
  'mechanical/M-1315': {
    figure: 'life-curve', title: 'Share of parts that still run',
    labels: { eta: 'η', t50: 't_50', R: 'R', tR: 't_R' },
    caption: 'The dots are tested parts that failed. The curve shows which share of the parts reaches a life.',
  },
  'mechanical/M-1317': {
    figure: 'corrosion-fatigue-chart', title: 'Fatigue strength in water over its value in air',
    labels: { k: 'k', R: 'R_m' },
    caption: 'The factor k falls with the tensile strength R_m, in fresh water (dark line) and more in salt water (red line). The dots are the test results. The shaded band is the range with a protected surface.',
  },
  'mechanical/M-1319': {
    figure: 'drop-mass', title: 'Mass that falls onto a beam',
    labels: { m: 'm', h: 'h', dd: 'δ_d', d0: 'δ_0', mp: 'm_p' },
    caption: 'The blue line is the beam under the resting weight, the red one its largest deflection after the fall. Both are drawn much too large.',
  },
  'mechanical/M-1401': {
    figure: 'hertz-contact', title: 'Ball on a round body',
    labels: { F: 'F', R1: 'R_1', R2: 'R_2', half: 'a', p: 'p_0' },
    caption: 'The bodies flatten each other over a small circle of radius a. The pressure is largest in the middle and falls to zero at the edge. The contact is drawn much too large.',
  },
  'mechanical/M-1402': {
    figure: 'hertz-contact', title: 'Cylinder on cylinder, seen along the axes',
    labels: { F: 'F', R1: 'R_1', R2: 'R_2', half: 'b', p: 'p_0' },
    caption: 'The cylinders flatten each other over a narrow strip of the half width b. The pressure is largest in the middle and falls to zero at the edges. The contact is drawn much too large.',
  },
  'mechanical/M-1403': {
    figure: 'hertz-contact', title: 'Contact ellipse of two curved bodies',
    labels: { F: 'F', R1: 'r_1x', R2: 'r_2x', a: 'a', b: 'b', p: 'p_0' },
    caption: 'Bodies that are curved differently in two directions touch over an ellipse with the half axes a and b. Its long side lies where the two surfaces fit each other best.',
  },
  'mechanical/M-1404': {
    figure: 'contact-depth', title: 'Shear stress below a line contact',
    labels: { p: 'p_0', b: 'b', tau: 'τ_max', z: 'z_τ', core: 'z_h' },
    caption: 'The largest shear stress lies below the surface, so fatigue cracks can start there. The hardened layer (blue) has to reach down to z_h, where the stress is low enough for the core.',
  },
  'mechanical/M-1405': {
    figure: 'track-roller', title: 'Track roller on a steel track',
    labels: { F: 'F', D: 'D', l: 'l', H: 'H', p: 'p_0' },
    caption: 'The roller of the diameter D is pressed on the track by the load F. It touches along the length l. The pressure p_0 there must not be too high for the hardness H of the track.',
  },
  'mechanical/M-1406': {
    figure: 'rail-wheel', title: 'Crane wheel on its rail',
    labels: { P: 'P_max', D: 'D', B: 'B', r: 'r', n: 'n' },
    caption: 'Left: wheel on the rail from the side. Right: section with flanges, rail head and useful width.',
  },
  'mechanical/M-1409': {
    figure: 'viscosity-lines', title: 'Viscosity of three oils over the temperature',
    labels: { U: 'U', Y: 'Y', L: 'L', H: 'H' },
    caption: 'All three oils are equally thick at 100 °C. The oil of index 0 is thickest at 40 °C, the one of index 100 thinner. Red: the oil to be judged.',
  },
  'mechanical/M-1413': {
    figure: 'oil-film', title: 'Oil film between two rollers',
    labels: { F: 'F', u: 'u', R1: 'R_1', R2: 'R_2', h: 'h_min', hc: 'h_c' },
    caption: 'The surfaces draw oil into the gap. Under the high pressure the oil gets stiff and the bodies flatten, so the film is even in the middle and thinnest just before the outlet. The film is drawn much too thick.',
  },
  'mechanical/M-1414': {
    figure: 'oil-film', title: 'Oil film between ball and raceway',
    labels: { F: 'F', u: 'u', R1: 'r_1x', R2: 'r_2x', h: 'h_min', hc: 'h_c' },
    caption: 'Section in the direction of motion. The film is even in the middle and thinnest near the outlet and at the sides, where oil escapes. The film is drawn much too thick.',
  },
  'mechanical/M-1415': {
    figure: 'oil-film', title: 'Oil film between rough surfaces',
    labels: { h: 'h_min', rq1: 'Rq_1', rq2: 'Rq_2' },
    caption: 'The film has to be thicker than the peaks of both surfaces together. At three times the combined roughness they hardly ever touch.',
  },
  'mechanical/M-1416': {
    figure: 'starved-inlet', title: 'Oil in front of a rolling contact',
    labels: { x: 'x_i', b: 'b', h: 'h_c', u: 'u' },
    caption: 'The oil fills the gap only from x_i on. The nearer this edge lies to the contact, the thinner the film becomes.',
  },
  'mechanical/M-1417': {
    figure: 'stribeck-curve', title: 'Friction over the Hersey number',
    labels: { mu: 'μ', H: 'H', Htr: 'H_tr' },
    caption: 'Left of the lowest point the surfaces touch and friction rises steeply. Right of it the oil carries, and friction grows with the speed.',
  },
  'mechanical/M-1418': {
    figure: 'wear-slider', title: 'Block that wears off on its track',
    labels: { F: 'F', v: 'v', h: 'h', A: 'A', s: 's' },
    caption: 'The red layer of the depth h is worn off after the way s.',
  },
  'mechanical/M-1419': {
    figure: 'flash-contact', title: 'Sliding rollers and the temperature in their contact',
    labels: { w: 'w', v1: 'v_1', v2: 'v_2', tc: 't_c', tM: 't_M', b: 'b' },
    caption: 'A point of the surface runs through the contact from left to right. It heats up to t_c just behind the middle and cools down behind the contact.',
  },
  'mechanical/M-1420': {
    figure: 'grease-grade', title: 'Greased bearing and the map of the grease grades',
    labels: { d: 'd', D: 'D', n: 'n', DN: 'DN', G: 'G' },
    caption: 'The grade G follows from the working temperature and the speed factor DN, bore times speed in mm·rpm.',
  },
  'mechanical/M-1421': {
    figure: 'oil-cooling', title: 'Oil that carries away the heat',
    labels: { P: 'P_0', Pg: 'P_G', Q: 'Q_0', t1: 't_1', t2: 't_2', V: 'V' },
    caption: 'The oil enters the machine at t_1 and leaves it at t_2. The housing gives off the rest of the heat.',
  },
  'mechanical/M-1501': {
    figure: 'keyway-section', title: 'Hollow shaft with a keyway',
    labels: { d: 'd', di: 'd_i', b: 'b', t: 't', ys: 'y_s' },
    caption: 'The depth t counts from the full circle. The centroid moves away from the keyway by y_s, drawn too large.',
  },
  'mechanical/M-1502': {
    figure: 'bar-torsion', title: 'Twisted flat bar and the stress on its edges',
    labels: { T: 'T', a: 'a', b: 'b', tau: 'τ', t2: 'τ_2' },
    caption: 'The shear stress is zero in the corners and largest in the middle of the long sides.',
  },
  'mechanical/M-1503': {
    figure: 'column-buckling', title: 'Rod under compression',
    labels: { L: 'L', N: 'F', Le: 'L_e' },
    caption: 'The dashed line is the shape of the rod when it buckles. With pinned ends the effective length is the whole length.',
  },
  'mechanical/M-1505': {
    figure: 'flat-cover', title: 'Round plate on its support',
    labels: { d: 'd_a', t: 't', P: 'q', W: 'F' },
    caption: 'The plate rests on a circle with the diameter d_a. A clamped edge cannot tilt there.',
  },
  'mechanical/M-2001': {
    figure: 'shaft-loads', title: 'Torque and speed of a shaft',
    labels: { T: 'T', n: 'n' },
    caption: 'The power passed on by a shaft is its torque T times its angular velocity. At the same power, a shaft that turns more slowly carries more torque.',
  },
  'mechanical/M-2003': {
    figure: 'shaft-beam', title: 'Shaft on two bearings',
    labels: { F: 'F_yi', RA: 'R_A', RB: 'R_B', xi: 'x_i' },
    caption: 'The picture shows one plane; the forces in the other plane act at right angles to the page. All positions count from the same point.',
  },
  'mechanical/M-2005': {
    figure: 'shaft-loads', title: 'Shaft in torsion',
    labels: { T: 'T', L: 'L', th: 'θ', d: 'd', di: 'd_i' },
    caption: 'The torque T twists the ends of the length L by the angle θ: a line along the surface turns into a helix. The shear stress is largest at the outside diameter d, so a bore d_i costs little strength.',
  },
  'mechanical/M-2006': {
    figure: 'shaft-loads', title: 'Shaft in bending and torsion',
    labels: { T: 'T', M: 'M', F: 'F', d: 'd', di: 'd_i' },
    caption: 'The bending moment M and the axial force F give a normal stress, the torque T a shear stress. All are largest at the surface, where they are combined into one equivalent stress.',
  },
  'mechanical/M-2007': {
    figure: 'shaft-loads', title: 'Rotating shaft in bending and torsion',
    labels: { T: 'T_m', M: 'M_a', d: 'd', di: 'd_i' },
    caption: 'The bending moment M_a stays fixed in space while the shaft turns, so each point of the surface goes from tension to compression once per revolution. The torque T_m is steady.',
  },
  'mechanical/M-2009': {
    figure: 'haigh-diagram', title: 'Stress in the shaft and its limits',
    labels: { sa: 'σ_a', sm: 'σ_m', limit: 'σ_f', rm: 'R_m', re: 'R_e' },
    caption: 'The full line is the Goodman line. The Soderberg line ends at the yield strength instead, and the Gerber curve bulges above the Goodman line.',
  },
  'mechanical/M-2010': {
    figure: 'langer-line', title: 'Yield line and Goodman line',
    labels: { Re: 'R_e', sD: 'σ_D', Rm: 'R_m', sa: 'σ_va', sm: 'σ_vm', x: 'σ_m,x' },
    caption: 'Safe parts lie inside both lines. Right of the crossing the yield line (red) sets the limit.',
  },
  'mechanical/M-2011': {
    figure: 'shaft-code-loads', title: 'Shaft with torque, bending and axial force',
    labels: { T: 'T', M: 'M', F: 'F', D: 'D' },
    caption: 'The torque T, the bending moment M and the axial force F act in the same section. B is the ratio of the bore to the outside diameter D. The keyway lowers the allowable stress to 75 %.',
  },
  'mechanical/M-2018': {
    figure: 'shaft-end-cone', title: 'Cylindrical and conical shaft end',
    labels: { d: 'd_1', T: 'T', l: 'l_2', d2: 'd_2' },
    caption: 'Left: cylindrical end with a key. Right: 1:10 cone with a thread for the nut. The key depth is measured in the middle of the cone.',
  },
  'mechanical/M-2101': {
    figure: 'shaft-beam', title: 'Stepped shaft on two bearings',
    labels: { F: 'F_i', RA: 'R_A', RB: 'R_B', y: 'y_max', tA: 'θ_A', tB: 'θ_B', xi: 'x_i' },
    caption: 'The load bends the shaft by y_max and tilts it in the bearings by θ_A and θ_B. All positions are measured from the left end of the shaft. The bent line is drawn much too large.',
  },
  'mechanical/M-2102': {
    figure: 'shaft-slope-limits', title: 'Slope and twist of a loaded shaft',
    labels: { tb: 'θ_b', tg: 'θ_g', L: 'L', phi: 'φ' },
    caption: 'The bend is drawn much too large. θ_b is the slope in the bearing, θ_g the misalignment at the gear and φ the twist over the length L.',
  },
  'mechanical/M-2103': {
    figure: 'shaft-loads', title: 'Shaft in torsion',
    labels: { T: 'T', th: 'θ' },
    caption: 'The torque T twists the ends of the shaft by the angle θ. In a stepped shaft the twists of the steps add up, and the thinnest step gives most of it.',
  },
  'mechanical/M-2104': {
    figure: 'rotor-shaft', title: 'Rotor with one disk',
    labels: { m: 'm', L: 'L', a: 'a', delta: 'δ', d: 'd', n: 'n_c' },
    caption: 'A disk of mass m between two bearings. Its weight bends the shaft by δ. At the critical speed n_c the smallest unbalance makes the shaft whirl. For an overhung disk, a is measured from the outer bearing; for a cantilever, from the clamped end.',
  },
  'mechanical/M-2105': {
    figure: 'rotor-shaft', title: 'Shaft with bodies on it',
    labels: { delta: 'δ_e', n: 'n_c' },
    caption: 'The weights bend the shaft; the more it gives way, the lower its critical speed n_c. δ_e is the deflection of a single mass with the same critical speed. Only one of the bodies is drawn.',
  },
  'mechanical/M-2107': {
    figure: 'rotor-shaft', title: 'Shaft without disks',
    labels: { L: 'L', d: 'd', n: 'n_1' },
    caption: 'A shaft whirls under its own mass too. Its critical speeds fall with the square of the length L between the supports.',
  },
  'mechanical/M-2109': {
    figure: 'torsional-chain', title: 'Rotors joined by elastic shafts',
    labels: { J1: 'J_1', J2: 'J_2', J3: 'J_3', k1: 'k_1', k2: 'k_2' },
    caption: 'The rotors swing against each other while the shafts between them twist. Leave out J_3 and k_2 for a system of two rotors.',
  },
  'mechanical/M-2110': {
    figure: 'torsional-chain', title: 'Start of a chain of rotors',
    labels: { J1: 'J_1', J2: 'J_2', J3: 'J_3', k1: 'k_1', k2: 'k_2' },
    caption: 'Each rotor is joined to the next by an elastic shaft. Only the first three of the rotors are drawn. In the first mode one end swings against the other.',
  },
  'mechanical/M-2111': {
    figure: 'geared-shafts', title: 'Two shafts joined by a gear pair',
    labels: { J1: 'J_1', J2: 'J_2', k1: 'k_1', k2: 'k_2', n1: 'n_1', n2: 'n_2' },
    caption: 'Seen from the fast shaft, the inertia and the stiffness on the slow shaft shrink with the square of the speed ratio n_2/n_1.',
  },
  'mechanical/M-2112': {
    figure: 'rotor-two-planes', title: 'Rotor between two bearings',
    labels: { a: 'L_A', b: 'L_B', m: 'm', ua: 'U_A', ub: 'U_B', n: 'n' },
    caption: 'The unbalance (red) that may remain is shared by the two bearing planes. The bearing nearer to the centre of mass gets the larger share.',
  },
  'mechanical/M-2113': {
    figure: 'two-plane-rotor', title: 'Rotor with two heavy spots and two balancing masses',
    labels: { mA: 'm_A', mB: 'm_B', zA: 'z_A', zB: 'z_B', F1: 'F_1', F2: 'F_2' },
    caption: 'Red: the heavy spots of the rotor. Dark: the masses in the two correction planes. Positions are measured from any fixed point on the axis, here from bearing 1.',
  },
  'mechanical/M-2114': {
    figure: 'vibration-zones', title: 'Zones A to D over the speed',
    labels: { n: 'n', S: 'S_pp', a: 'S_AB', b: 'S_BC', c: 'S_CD' },
    caption: 'The faster a shaft turns, the less it may move. From bottom to top: zones A, B, C and D. Both scales are logarithmic.',
  },
  'mechanical/M-2115': {
    figure: 'shaft-alignment', title: 'Machine to be moved, seen from the side',
    labels: { y0: 'y_0', l1: 'l_1', l2: 'l_2', h1: 'h_1', h2: 'h_2' },
    caption: 'The right machine lies too low and leans, drawn much too large. y_0 is measured at the coupling and counts upwards, so it is negative here. The shims h_1 and h_2 bring the shaft up into line.',
  },
  'mechanical/M-2116': {
    figure: 'shaft-growth', title: 'Fixed and floating bearing',
    labels: { L: 'L', dL: 'Δ L', ts: 't_s', th: 't_h' },
    caption: 'The shaft gets warmer than the housing and grows by ΔL more over the span L. The bearing on the left holds it; the one on the right must be free to move by that much.',
  },
  'mechanical/M-2204': {
    figure: 'tangential-key-pairs', title: 'Shaft and hub with two pairs of tangential keys',
    labels: { d: 'd', b: 'b', t: 't', T: 'T' },
    caption: 'Each pair consists of two wedges (red) and takes the torque in one direction.',
  },
  'mechanical/M-2205': {
    figure: 'keyed-joint', title: 'Parallel key between shaft and hub',
    labels: { T: 'T', d: 'd', b: 'b', h: 'h', l: 'l', p: 'p' },
    caption: 'The torque T presses the flanks of the key against the keyways of shaft and hub (pressure p) and shears the key across its width b. Rounded ends do not bear: they shorten the length l that counts.',
  },
  'mechanical/M-2206': {
    figure: 'key-flanks', title: 'Key between shaft and hub',
    labels: { d: 'd', b: 'b', h: 'h', c: 'h\'', p: 'p', t: 'T_n' },
    caption: 'The shaft pushes the lower part of the key, and the upper part pushes the hub. Only part of the height bears.',
  },
  'mechanical/M-2208': {
    figure: 'woodruff-key', title: 'Woodruff key in shaft and hub',
    labels: { d: 'd', D: 'D', b: 'b', h: 'h', t: 't', l: 'l' },
    caption: 'The slot in the shaft is t deep. The key is sheared at the shaft surface over the length l and the width b.',
  },
  'mechanical/M-2209': {
    figure: 'taper-key', title: 'Key with a slope between shaft and hub',
    labels: { Fe: 'F_e', N: 'N', l: 'l', d: 'd', b: 'b', pm: 'p_max', T: 'T_R' },
    caption: 'Left: driven in, the wedge presses hub and shaft apart. The slope is drawn much too steep. Right: under torque the pressure on the key moves to one edge until the hub starts to slip.',
  },
  'mechanical/M-2210': {
    figure: 'sliding-key', title: 'Hub pushed along a feather key',
    labels: { Fa: 'F_a', rf: 'r_f', l: 'l', d: 'd', t: 't', Ft: 'F_t' },
    caption: 'Left: a fork pushes the hub beside the axis. Right: with one key the hub bears on the key and on the opposite side of the shaft (red).',
  },
  'mechanical/M-2301': {
    figure: 'spline-teeth-30', title: 'Teeth of a splined shaft and its hub',
    labels: { d1: 'd_1', d2: 'd_2', d3: 'd_3', s: 's_0' },
    caption: 'Shaft (light) in the hub (hatched). The flanks carry the load. There is a small gap at the tips and at the roots.',
  },
  'mechanical/M-2303': {
    figure: 'spline-teeth-inch', title: 'Teeth of an inch spline',
    labels: { D: 'D', Dri: 'D_ri', Do: 'D_o', Di: 'D_i', Dre: 'D_re', sv: 's_v' },
    caption: 'Shaft (light) in the hub (hatched). D_ri and D_i belong to the hub, D_o and D_re to the shaft. The space width s_v is measured on the pitch circle D.',
  },
  'mechanical/M-2306': {
    figure: 'spline-pins', title: 'Pins in opposite spaces of a splined shaft',
    labels: { M: 'M_p', Dp: 'D_p', d: 'd' },
    caption: 'A spline with 12 teeth and 30° pressure angle. The two pins (red) touch the flanks near the pitch circle, and the micrometer reads across them.',
  },
  'mechanical/M-2307': {
    figure: 'spline-section', title: 'Splined shaft in its hub',
    labels: { da: 'd_a', di: 'd_i', df: 'd_f', T: 'T', s: 's' },
    caption: 'The teeth touch between the diameters d_i and d_a. The pressure acts on one side of each tooth, drawn in red.',
  },
  'mechanical/M-2311': {
    figure: 'sliding-spline', title: 'Splined shaft that slides in its hub under torque',
    labels: { d: 'd', L: 'L', T: 'T', Fa: 'F_a', p: 'p' },
    caption: 'The teeth touch over the length L. The torque T presses them together, and the force F_a has to overcome the friction to slide the shaft.',
  },
  'mechanical/M-2312': {
    figure: 'spline-shaft-torsion', title: 'Splined shaft and its equivalent round shaft',
    labels: { D: 'D', d: 'd', B: 'B', T: 'T', e: 'd_τ', p: 'τ_max' },
    caption: 'The torque makes the highest stress τ_max in the fillets at the root, drawn in red. A round shaft with the diameter d_τ, the dashed circle, has the same highest stress.',
  },
  'mechanical/M-2314': {
    figure: 'trilobe-shaft', title: 'Shaft of constant width',
    labels: { d1: 'd_1', d2: 'd_2', d3: 'd_3', p: 'p_max' },
    caption: 'The outline is as wide in every direction as a circle of the diameter d_1. Under torque one half of each side presses (red).',
  },
  'mechanical/M-2315': {
    figure: 'square-profile', title: 'Four sides with corners on a circle',
    labels: { d1: 'd_1', d2: 'd_2', p: 'p_max' },
    caption: 'The corners lie on the circle d_1 and have play in the hub. Under torque the leading half of every side presses, hardest near the corner (red).',
  },
  'mechanical/M-2316': {
    figure: 'flat-shaft', title: 'Square shaft end in its hub',
    labels: { s: 's', T: 'T', p: 'p', L: 'L' },
    caption: 'Each flat presses only with its leading half. The pressure p at the edge is the largest.',
  },
  'mechanical/M-2317': {
    figure: 'face-teeth', title: 'Teeth of a face coupling, rolled out flat',
    labels: { F: 'F_V', Ft: 'F_t', phi: 'φ', h: 'h', p: 'p' },
    caption: 'The torque pushes along the row and presses on the red flanks. Because they lean, the halves want to move apart; the clamping force holds them.',
  },
  'mechanical/M-2401': {
    figure: 'press-fit', title: 'Hub pressed on a shaft',
    labels: { p: 'p_max', d: 'd', D: 'D', di: 'd_i', l: 'l' },
    caption: 'Before joining, the shaft is larger than the bore of the hub by the interference. Together they press on each other with the pressure p, and friction over the length l carries torque and axial force.',
  },
  'mechanical/M-2402': {
    figure: 'fit-window', title: 'Hub on a shaft and the zone for its interference',
    labels: { d: 'd', D: 'D', l: 'l', u1: 'U_min', u2: 'U_max', T: 'T' },
    caption: 'Left: the joint. Right: the interference must be large enough to hold the load and small enough to keep the parts elastic.',
  },
  'mechanical/M-2403': {
    figure: 'yield-ring', title: 'Hub with a yielded zone at the bore',
    labels: { d: 'd', Dc: 'D_c', D: 'D', p: 'p' },
    caption: 'The metal around the bore (red) has yielded up to the diameter D_c. The ring outside it is still elastic and keeps up the pressure p.',
  },
  'mechanical/M-2404': {
    figure: 'press-fit', title: 'Pressing a shaft into a hub',
    labels: { F: 'F_in', p: 'p', d: 'd', D: 'D', l: 'l' },
    caption: 'The force F_in has to overcome the friction of the length already joined. It grows during the stroke and is largest at the end, over the whole length l.',
  },
  'mechanical/M-2405': {
    figure: 'press-fit', title: 'Joining with a hot hub',
    labels: { d: 'd', th: 't_h', ts: 't_s' },
    caption: 'The hub at the temperature t_h has a wider bore than the shaft at t_s, so it slides on. When both have the same temperature again, the hub sits tight.',
  },
  'mechanical/M-2406': {
    figure: 'interference-friction', title: 'Shaft held in a hub by pressure and friction',
    labels: { p: 'p', D: 'D', L: 'L', Fr: 'F_r', Tr: 'T_r' },
    caption: 'The pressure p in the joint and the friction coefficient set the axial force F_r and the torque T_r at which the joint slips.',
  },
  'mechanical/M-2407': {
    figure: 'press-fit', title: 'Hub on a spinning shaft',
    labels: { p: 'p', d: 'd', D: 'D', di: 'd_i', l: 'l', th: 'Δ t_h', ts: 'Δ t_s' },
    caption: 'At speed the hub grows more than the shaft and the pressure p falls. A hub that is warmer than the shaft loses more of its grip.',
  },
  'mechanical/M-2409': {
    figure: 'layered-fit', title: 'Shaft, sleeve and hub',
    labels: { d1: 'd_1', d2: 'd_2', d3: 'd_3', p1: 'p_1', p2: 'p_2' },
    caption: 'The two press fits (red) act on each other: the outer pressure squeezes the sleeve and raises the pressure on the shaft.',
  },
  'mechanical/M-2412': {
    figure: 'oil-taper', title: 'Hub pushed up a taper on oil, upper half',
    labels: { po: 'p_o', Fp: 'F_p', a: 'a', d: 'd', D: 'D', l: 'l' },
    caption: 'Oil (red) is pumped through the shaft into the joint until the hub floats. Then it is pushed up by the way a. d and D are diameters; half of each is drawn.',
  },
  'mechanical/M-2413': {
    figure: 'taper-hub', title: 'Tapered shaft end in a hub',
    labels: { F: 'F_a', d: 'd_m', D: 'D', l: 'l', g: 'γ', p: 'p' },
    caption: 'The force presses the hub onto the cone and makes the pressure p. The angle is drawn much too large.',
  },
  'mechanical/M-2414': {
    figure: 'taper-rings', title: 'Three pairs of taper rings, upper half',
    labels: { FV: 'F_V', d: 'd', D: 'D', l: 'l', p: 'p' },
    caption: 'The clamping force pushes the cones over each other. The outer rings press on the hub, the inner ones on the shaft. Friction uses up a part of the force in every pair, so the pressure falls from left to right.',
  },
  'mechanical/M-2415': {
    figure: 'shrink-disc', title: 'Shrink disc on a hollow hub, upper half',
    labels: { FV: 'F_V', beta: 'β', l: 'l', d: 'd', D: 'D', pa: 'p_a' },
    caption: 'The screws pull the two outer rings over the double cone. The inner ring presses on the hub with p_a, and the hub grips the shaft. d and D are diameters; half of each is drawn.',
  },
  'mechanical/M-2503': {
    figure: 'cross-pin', title: 'Pin through hub and shaft',
    labels: { T: 'T', d: 'd', D: 'D', dp: 'd_p', p1: 'p_1', p2: 'p_2' },
    caption: 'The pin is cut at the two dashed lines. The red areas show the pressure on it: growing outwards in the shaft, even in the hub.',
  },
  'mechanical/M-2506': {
    figure: 'ring-groove', title: 'Ring in its groove, upper half',
    labels: { F: 'F', g: 'g', n: 'n', s: 's', d1: 'd_1', d2: 'd_2', h: 'h' },
    caption: 'The part presses on the ring outside its chamfer, the wall of the groove holds against it. The distance h between the two forces tips the ring. d_1 and d_2 are diameters.',
  },
  'mechanical/M-2507': {
    figure: 'ring-lift', title: 'Ring on a turning shaft',
    labels: { n: 'n', b: 'b', d2: 'd_2', R: 'R' },
    caption: 'Centrifugal force (red) bends the ring open. At the loosening speed it no longer grips the bottom of the groove.',
  },
  'mechanical/M-2508': {
    figure: 'ring-pliers', title: 'Ring before and during fitting',
    labels: { d3: 'd_3', d1: 'd_1', F: 'F', b: 'b' },
    caption: 'The pliers pull at the ends. The bending is largest opposite the gap, and there the ring is widest, so it stays round. Dashed: the free ring.',
  },
  'mechanical/M-2511': {
    figure: 'shaft-shoulder', title: 'Ring against a shaft shoulder, upper half',
    labels: { Fa: 'F_a', d: 'd', D: 'D', r: 'r', c1: 'c_1', h: 'h', p: 'p' },
    caption: 'The ring touches the shoulder only between its chamfer and the edge of the shoulder (red). d and D are diameters; half of each is drawn.',
  },
  'mechanical/M-3003': {
    figure: 'bearing-inside', title: 'Balls on their pitch circle and one of them in section',
    labels: { Dw: 'D_w', dm: 'd_m', a: 'α', Z: 'Z' },
    caption: 'Number and size of the balls, pitch circle and contact angle set the rating.',
  },
  'mechanical/M-3004': {
    figure: 'raceway-dent', title: 'Loaded ball in its groove',
    labels: { Q: 'Q_max', p: 'p_0', D: 'D_w' },
    caption: 'The most loaded ball presses on the raceway over a small ellipse. At the static rating the pressure in its middle reaches p_0.',
  },
  'mechanical/M-3005': {
    figure: 'rolling-bearing', title: 'Rolling bearing under radial load',
    labels: { P: 'P' },
    caption: 'P is the radial load that would wear the bearing out as fast as the real radial and axial loads together. A small axial load, up to e times the radial load, does no harm in a single-row bearing.',
  },
  'mechanical/M-3006': {
    figure: 'taper-pair', title: 'Shaft on two tapered roller bearings',
    labels: { Fa: 'F_rA', Fb: 'F_rB', K: 'K_a', Sa: 'S_A', Sb: 'S_B' },
    caption: 'Each radial load wedges its bearing and pushes the shaft away from the cup (S_A, S_B). The outer force K_a comes on top.',
  },
  'mechanical/M-3007': {
    figure: 'rolling-bearing', title: 'Rolling bearing under static load',
    labels: { P: 'P_0' },
    caption: 'The most heavily loaded rolling element at the bottom presses a small dent into the raceway. At P_0 = C_0 the dent is about 0.0001 of the diameter of the rolling element.',
  },
  'mechanical/M-3010': {
    figure: 'bearing-clearance', title: 'Bearing between shaft and housing, upper half',
    labels: { G: 'G_op', di: 'δ_i', de: 'δ_e', ti: 't_i', te: 't_e', d: 'd', D: 'D' },
    caption: 'The fits push the races towards each other, and the warmer inner ring grows more than the outer one. What is left over the ball is the operating clearance. d and D are diameters; half of each is drawn.',
  },
  'mechanical/M-3011': {
    figure: 'ball-groove', title: 'Ball touching both grooves',
    labels: { Dw: 'D_w', ri: 'r_i', re: 'r_e', A: 'A', alpha: 'α_0' },
    caption: 'The red points are the centres of the two groove arcs, the distance A apart. The more clearance, the more the contact line tilts.',
  },
  'mechanical/M-3101': {
    figure: 'rolling-bearing', title: 'Rolling bearing under load',
    labels: { P: 'P', n: 'n' },
    caption: 'Each point of the ring passes under the loaded rolling elements again and again. The life is the number of revolutions before the first sign of fatigue, and it falls with the third power of the load P for balls and more steeply for rollers.',
  },
  'mechanical/M-3102': {
    figure: 'life-factor-map', title: 'Life factor over the viscosity ratio',
    labels: { a: 'a_ISO', k: 'κ', x: 'x_C' },
    caption: 'Each line stands for one value of x_C = e_C·C_u/P. Clean oil, light load and a thick film add up to a much longer life.',
  },
  'mechanical/M-3103': {
    figure: 'nu-one-chart', title: 'Needed viscosity over speed',
    labels: { n: 'n', v: 'ν_1', d: 'd_m' },
    caption: 'Lines for bearings of three sizes, in logarithmic scales. The faster and larger the bearing, the thinner the oil may be.',
  },
  'mechanical/M-3104': {
    figure: 'dirt-particle', title: 'Particle between ball and raceway',
    labels: { k: 'κ', e: 'e_C' },
    caption: 'A hard particle passes under the ball and leaves a dent. Cracks start at its edge later.',
  },
  'mechanical/M-3105': {
    figure: 'load-on-balls', title: 'Load shared by the balls in the lower half',
    labels: { P: 'P', Q: 'Q_ui', p: 'p_u', d: 'd_m' },
    caption: 'The lowest ball carries the most. The fatigue load limit is reached when the pressure at this ball becomes p_u.',
  },
  'mechanical/M-3106': {
    figure: 'rolling-bearing', title: 'Rolling bearing under a changing load',
    labels: { P: 'P_m', n: 'n_m' },
    caption: 'P_m is the constant load that would use up the bearing as fast as the real sequence of loads. Because fatigue grows so steeply with load, short heavy periods count for more than long light ones.',
  },
  'mechanical/M-3107': {
    figure: 'rolling-bearing', title: 'Rolling bearing under load',
    labels: { P: 'P', n: 'n' },
    caption: 'The load P and the number of revolutions wanted set the dynamic load rating to look for in the catalogue. A higher reliability than 90 % calls for a larger rating.',
  },
  'mechanical/Q-1204': {
    figure: 'curve-hump', title: 'Head curve with a hump',
    labels: { H0: 'H_0', Hmax: 'H_max', Hr: 'H_r', Qr: 'Q_r', Qst: 'Q_st' },
    caption: 'Left of the top one head belongs to two flows. There the pump can hunt.',
  },
  'mechanical/Q-2003': {
    figure: 'speed-curves', title: 'Two speeds on one system',
    labels: { Hs: 'H_s', H0: 'H_0', H1: 'H_1', Q1: 'Q_1', H2: 'H_2', Q2: 'Q_2' },
    caption: 'The system curve starts at the static head, so the flow falls faster than the speed, and below a least speed nothing flows.',
  },
  'mechanical/Q-2006': {
    figure: 'unequal-pumps', title: 'Two different pumps on one line',
    labels: { H: 'H', Hs: 'H_s', Q: 'Q', Qa: 'Q_a', Qb: 'Q_z' },
    caption: 'At each head the flows are added. Above the head that the small pump reaches at zero flow, only the large one delivers.',
  },
  'mechanical/Q-3001': {
    figure: 'impeller-eye-triangle', title: 'Impeller eye and velocity triangle at its tip',
    labels: { D: 'D', dh: 'd_h', cm: 'c_m', u: 'u_1', w: 'w_1', b: 'β_f' },
    caption: 'A larger eye lowers the axial velocity and raises the blade speed; in between lies the least relative velocity.',
  },
  'mechanical/Q-3002': {
    figure: 'velocity-triangle', title: 'Velocities at the impeller outlet',
    labels: { u: 'u_2', cu: 'c_u2', cm: 'c_m2', c: 'c_2', w: 'w_2', b: 'β_f', a: 'α_2' },
    caption: 'The absolute velocity is the tip speed plus the velocity along the blade. Its part along the tip speed makes the head.',
  },
  'mechanical/Q-3005': {
    figure: 'volute-sections', title: 'Volute around the base circle',
    labels: { r3: 'r_3', dphi: 'd_φ', dth: 'd_th', Rmax: 'R_max' },
    caption: 'The section grows with the flow it has collected, from the tongue to the throat.',
  },
  'mechanical/Q-3006': {
    figure: 'vaned-diffuser', title: 'Impeller and vaned diffuser',
    labels: { D2: 'D_2', D3: 'D_3', c2: 'c_2' },
    caption: 'The throat between two vanes sets the flow at which diffuser and impeller fit together.',
  },
  'mechanical/Q-3007': {
    figure: 'axial-stage', title: 'Rotor and stator blades of the pump stage',
    labels: { ca: 'c_a', u: 'u', b1: 'β_1', b2: 'β_2', a1: 'α_1', a2: 'α_2' },
    caption: 'Angles count from the axis. β belongs to the velocity seen from the rotor, α to that seen from the casing.',
  },
  'mechanical/Q-3008': {
    figure: 'disc-in-housing', title: 'Impeller as a disc in its casing',
    labels: { D: 'D', s: 's', n: 'n', P: 'P_d' },
    caption: 'The fluid at the disc is thrown outward and flows back along the wall. An open impeller has only one such face.',
  },
  'mechanical/Q-3009': {
    figure: 'wear-ring', title: 'Gap of a wear ring',
    labels: { s: 's', L: 'L', Dp: 'Δ p', QL: 'Q_L', D: 'D' },
    caption: 'The gap is s on the radius. What leaks through it has to be pumped again.',
  },
  'mechanical/Q-3101': {
    figure: 'impeller-thrust', title: 'Pressure on the shrouds of an impeller',
    labels: { D2: 'D_2', Dw: 'D_w', Db: 'D_b', Fa: 'F_a', dp: 'Δ p_2' },
    caption: 'Outside the front ring the pressures balance. Inside it only the back is loaded.',
  },
  'mechanical/Q-3103': {
    figure: 'balance-drum', title: 'Drum behind the last impeller',
    labels: { Fa: 'F_a', Fb: 'F_b', Dh: 'D_h', Db: 'D_b', L: 'L', s: 's', dp: 'Δ p_b', QL: 'Q_L' },
    caption: 'The ring between hub and drum counts for the force. The liquid that passes the gap goes back to the suction.',
  },
  'mechanical/Q-3104': {
    figure: 'stage-thrust', title: 'Thrust of the impellers and the drum',
    labels: { F1: 'F_1', Fd: 'F_d', Ds: 'D_s', Db: 'D_b', dh: 'd_h' },
    caption: 'All stages push to the suction side unless some are turned round. The drum feels the pressure of the whole pump on one side and the suction pressure on the other.',
  },
  'mechanical/Q-3105': {
    figure: 'impeller-side-load', title: 'Overhung impeller and shaft',
    labels: { Fr: 'F_r', FA: 'F_A', FB: 'F_B', a: 'a', l: 'l', da: 'd_a', dl: 'd_l', D: 'D', B: 'B' },
    caption: 'The bent axis is drawn far too large. The two bearings push in opposite directions.',
  },
  'mechanical/Q-3106': {
    figure: 'vertical-pump', title: 'Axial forces on a vertical pump',
    labels: { Fa: 'F_a', W: 'W', Fh: 'F_h', Fm: 'F_m', z: 'z' },
    caption: 'At the start the pressure force is missing, so the inflow can lift a light rotor.',
  },
  'mechanical/Q-3207': {
    figure: 'volute-torus', title: 'Largest section of a volute casing',
    labels: { d: 'd', Rc: 'R_c', t: 't', p: 'p' },
    caption: 'The stress is highest on the side that faces the shaft.',
  },
  'mechanical/Q-3208': {
    figure: 'impeller-disc-stress', title: 'Impeller disc with the pull of its blades',
    labels: { D2: 'D_2', d: 'd', t: 't', Db: 'D_b', pb: 'p_b', sb: 'σ_t' },
    caption: 'The blades are counted as a pull at the outer edge of the disc.',
  },
  'mechanical/Q-3304': {
    figure: 'sealless-pump', title: 'Path of the cooling flow',
    labels: { Q: 'Q', Qc: 'Q_c', t1: 't_1', t2: 't_2', Pe: 'P_e' },
    caption: 'Eddy currents heat the containment shell, and the cooling flow carries this heat away.',
  },
  'mechanical/Q-4003': {
    figure: 'triplex-flow', title: 'Flow over one turn',
    labels: { qx: 'q_max', qm: 'Q' },
    caption: 'Each plunger delivers for half a turn. The sum of three ripples about the mean; the thin lines are single plungers.',
  },
  'mechanical/Q-4004': {
    figure: 'crank-torque', title: 'Torque over one turn',
    labels: { Tmax: 'T_max', Tm: 'T_m', Tmin: 'T_min' },
    caption: 'Three plungers share the work so evenly that the torque hardly varies.',
  },
  'mechanical/Q-4005': {
    figure: 'suction-acceleration', title: 'Head to speed up the liquid',
    labels: { ha: 'h_a' },
    caption: 'Each time a plunger starts to draw, the whole suction column must be sped up. The largest value adds to the friction.',
  },
  'mechanical/Q-4201': {
    figure: 'jet-pump', title: 'Liquid jet pump',
    labels: { p1: 'p_1', Q1: 'Q_1', p2: 'p_2', Q2: 'Q_2', dn: 'd_n', dt: 'd_t', pD: 'p_D' },
    caption: 'The jet drags the suction liquid along, and both mix in the throat. The area ratio is that of the nozzle to the throat.',
  },
  'mechanical/Q-4204': {
    figure: 'air-lift-pump', title: 'Air lift pump in a well',
    labels: { H: 'H', S: 'S', D: 'D', Qa: 'Q_a', Qw: 'Q_w' },
    caption: 'The mixture in the riser is lighter than the water around it, which pushes it up.',
  },
  'mechanical/Q-4205': {
    figure: 'hydraulic-ram', title: 'Drive pipe, valves and tank',
    labels: { H: 'H', h: 'h', L: 'L', D: 'D', Qw: 'Q_w', q: 'q' },
    caption: 'Both heads count from the waste valve. The air vessel smooths the flow to the tank.',
  },
  'mechanical/Q-4206': {
    figure: 'priming-line', title: 'Air in the suction pipe',
    labels: { Hs: 'H_s', D: 'D', V0: 'V_0', S: 'S', pa: 'p_a' },
    caption: 'The air has to leave before the water can reach the pump.',
  },
  'mechanical/Q-4208': {
    figure: 'hand-pump', title: 'Lever, rods and cylinder',
    labels: { Fh: 'F_h', Fr: 'F_r', H: 'H', d: 'd', s: 's' },
    caption: 'The lever ratio compares the two arms on both sides of the pivot.',
  },
  'mechanical/Q-5001': {
    figure: 'wet-well', title: 'Volume between start and stop',
    labels: { Qi: 'Q_i', Qp: 'Q_p', V: 'V_a', dh: 'h_a', A: 'A' },
    caption: 'The pump starts most often when the inflow is half of its flow. The volume between the levels sets how often that is.',
  },
  'mechanical/Q-5003': {
    figure: 'wet-well-levels', title: 'Switching levels',
    labels: { z0: 'z_0', zs2: 'z_s2', z1: 'z_1', z2: 'z_2', za: 'z_a', zf: 'z_f', A: 'A' },
    caption: 'Each pump has its own volume between start and stop. The second one starts above the first and stops before it.',
  },
  'mechanical/Q-5005': {
    figure: 'storm-storage', title: 'Inflow, pumped flow and storage',
    labels: { Qi: 'Q_p', Qo: 'Q_o', Vp: 'V_p', tp: 't_p' },
    caption: 'Example with two pumps that start one after the other. The storage peaks where the inflow falls to the pumped flow.',
  },
  'mechanical/Q-5006': {
    figure: 'intake-model', title: 'Intake at full size and its model',
    labels: { S: 'S', D: 'D', Q: 'Q', Sm: 'S_m', Dm: 'D_m', Qm: 'Q_m', n: 'n_m' },
    caption: 'All lengths of the model are smaller by the scale λ.',
  },
  'mechanical/Q-5009': {
    figure: 'trash-rack-intake', title: 'Trash rack from the side and from above',
    labels: { H1: 'H_1', V1: 'V_1', dh: 'Δ h', beta: 'β', b: 'b', e: 'e' },
    caption: 'The head loss is drawn larger than it is in most intakes.',
  },
  'mechanical/Q-5107': {
    figure: 'pipe-filling', title: 'Water front in a rising pipeline',
    labels: { z: 'z', L: 'L', D: 'D', Qa: 'Q_a', hv: 'h_v' },
    caption: 'The valve behind the pump takes the head that the empty pipe does not need yet.',
  },
  'mechanical/Q-5201': {
    figure: 'heating-loop', title: 'Closed loop with expansion vessel',
    labels: { h: 'h', pt: 'p_t', p0: 'p_0', Q: 'Q', dp: 'Δ p_f' },
    caption: 'The pump works against friction only. The height of the building sets the pressure of the gas in the vessel.',
  },
  'mechanical/Q-5202': {
    figure: 'decoupler-loop', title: 'Two loops with a common pipe',
    labels: { Q1: 'Q_1', Q2: 'Q_2', Qb: 'Q_b', ts: 't_s', t1: 't_1', t2: 't_2', tr: 't_r' },
    caption: 'With more primary than secondary flow the surplus goes down the common pipe. With less, return water comes up and warms the supply.',
  },
  'mechanical/Q-5204': {
    figure: 'building-zones', title: 'Zones of a tall building',
    labels: { zn: 'z_n', hz: 'h_z', pmin: 'p_min', pst: 'p_st' },
    caption: 'The highest tap of a zone needs the least pressure, and the lowest one must stand the largest.',
  },
  'mechanical/Q-5205': {
    figure: 'grade-line', title: 'Grade line over the ground',
    labels: { H1: 'H_1', Hb: 'H_b', hm: 'h_min', i: 'i', x1: 'x_1' },
    caption: 'The line falls with the friction. Where it comes down to the least head above the ground, a booster lifts it again.',
  },
  'mechanical/Q-5208': {
    figure: 'tank-transfer', title: 'From tank to tank',
    labels: { Hs: 'H_s0', A1: 'A_1', A2: 'A_2', Q: 'Q_a', V: 'V' },
    caption: 'One level falls and the other rises, so the pump works against a growing head and the flow drops.',
  },
  'mechanical/Q-6001': {
    figure: 'fan-duct', title: 'Fan between two ducts',
    labels: { ps1: 'p_s1', ps2: 'p_s2', A1: 'A_1', A2: 'A_2', Q: 'Q', pd2: 'p_d2', P: 'P_s' },
    caption: 'The gauges read static pressure. The velocity pressures follow from the flow and the areas, and both together give the total pressure.',
  },
  'mechanical/Q-6006': {
    figure: 'fan-system', title: 'Fan on its ducts',
    labels: { px: 'p_x', p: 'p', Q: 'Q' },
    caption: 'The fan works where the curves cross. Left of its largest pressure flow and pressure may swing.',
  },
  'mechanical/Q-6008': {
    figure: 'fan-part-load', title: 'Power at part load with three kinds of control',
    labels: { x: 'x', yd: 'y_d', yv: 'y_v', ys: 'y_s' },
    caption: 'Drawn from the three polynomials.',
  },
  'mechanical/Q-6106': {
    figure: 'static-regain', title: 'Duct behind a branch',
    labels: { v1: 'v_1', v2: 'v_2', Q: 'Q', L: 'L', D: 'D' },
    caption: 'Behind the branch the air is slower. The pressure won back pays for the way to the next outlet.',
  },
  'mechanical/Q-6109': {
    figure: 'canopy-hood', title: 'Canopy above a tank',
    labels: { x: 'x', P: 'P', uc: 'u_c', Q: 'Q', D: 'D' },
    caption: 'The air has to reach the velocity all around the gap between tank and hood.',
  },
  'mechanical/Q-6111': {
    figure: 'stack-draft', title: 'Draft of a stack',
    labels: { H: 'H', De: 'D_e', ue: 'u_e', tg: 't_g', ta: 't_a', dpn: 'Δ p_n' },
    caption: 'Count the height from the inlet of the gas to the exit.',
  },
  'mechanical/Q-6112': {
    figure: 'duct-bend-thrust', title: 'Forces at a bend and a flexible connector',
    labels: { p: 'p', Q: 'Q', A: 'A', Fp: 'F_p', Fb: 'F_b', th: 'θ' },
    caption: 'The supports must take the force on the bend, and the mounts of the fan the force at the connector.',
  },
  'mechanical/Q-6202': {
    figure: 'axial-blade-triangles', title: 'Velocities before and behind the blades',
    labels: { cm: 'c_m', cm2: 'c_m', b1: 'β_1h', b2: 'β_2h', cu: 'c_uh' },
    caption: 'Drawn at the hub. The slanted arrows show the air as the moving blades meet it.',
  },
  'mechanical/Q-6203': {
    figure: 'fan-blade', title: 'Blade between back plate and shroud',
    labels: { r: 'r', b: 'b', t: 't', l: 'l', be: 'β', N: 'N', f: 'f' },
    caption: 'Left: section through the axis with the bent blade in red. Right: blades that lean backward.',
  },
  'mechanical/Q-6206': {
    figure: 'tunnel-jet-fans', title: 'Jet fans in a tunnel',
    labels: { L: 'L', vt: 'v_t', vj: 'v_j', pa: 'Δ p_a', At: 'A_t' },
    caption: 'The thrust of the jets makes up for the friction, the portals and a pressure against the flow.',
  },
  'mechanical/Q-6303': {
    figure: 'reference-fan', title: 'Reference fan and real fan at the same duty',
    labels: { P0: 'P_0', Pr: 'P_r', Pa: 'P_a', Q: 'Q', p: 'p_f' },
    caption: 'FEI is P_0 over P_a.',
  },
  'mechanical/Q-7110': {
    figure: 'aeration-tank', title: 'From the filter to the bubbles',
    labels: { h: 'h_w', p2: 'p_2', pi: 'Δ p_i', pl: 'Δ p_l', pd: 'Δ p_d' },
    caption: 'The water over the diffusers makes most of the pressure. The losses of pipes and diffusers come on top.',
  },
  'mechanical/Q-7201': {
    figure: 'surge-map', title: 'Distance to surge',
    labels: { H: 'H', Q: 'Q', Qsg: 'Q_sg', Qr: 'Q_r' },
    caption: 'At the same head the machine surges at the flow on the red line. Left of the control line the recycle valve opens.',
  },
  'mechanical/Q-7202': {
    figure: 'recycle-loop', title: 'Recycle line with valve and cooler',
    labels: { mn: 'm_n', mr: 'm_r', t1: 't_1', tr: 't_r', tm: 't_m', Qc: 'Q_c' },
    caption: 'The machine moves the gas for the plant and the gas that goes back.',
  },
  'mechanical/Q-7205': {
    figure: 'compressor-plenum', title: 'Compressor, duct, plenum and throttle',
    labels: { u: 'u', A: 'A', L: 'L', V: 'V', a: 'a' },
    caption: 'The gas in the duct is the mass and the gas in the plenum is the spring of the oscillation.',
  },
  'mechanical/Q-7303': {
    figure: 'vaneless-diffuser', title: 'Spiral path in the diffuser',
    labels: { M2: 'M_2', a2: 'α_2', M3: 'M_3', a3: 'α_3', p2: 'p_2', p3: 'p_3', R: 'R' },
    caption: 'The angles are measured against the circumference. R is the outlet radius over the inlet radius.',
  },
  'mechanical/Q-7304': {
    figure: 'axial-stage', title: 'Rotor and stator blades',
    labels: { ca: 'c_a', u: 'u', b1: 'β_1', b2: 'β_2', a1: 'α_1', a2: 'α_2' },
    caption: 'Angles count from the axis. β belongs to the velocity seen from the rotor, α to that seen from the casing.',
  },
  'mechanical/Q-7307': {
    figure: 'rotating-stall', title: 'Stall zones in the annulus of a compressor',
    labels: { n: 'n', ns: 'n_s' },
    caption: 'A rotor blade overtakes the zones; a stator blade is overtaken by them.',
  },
  'mechanical/Q-8002': {
    figure: 'indicator-diagram', title: 'Pressure in the cylinder',
    labels: { p1: 'p_1', p2: 'p_2', Vh: 'V_h', c: 'c', Q1: 'Q_1', Pi: 'P_i' },
    caption: 'The gas left in the clearance expands first, so new gas enters only over a part of the stroke. The area of the loop is the work.',
  },
  'mechanical/Q-8005': {
    figure: 'valve-events', title: 'Pressure and volume over one turn',
    labels: { pb: 'p_b', pa: 'p_a', v2: 'v_2', v4: 'v_4', W: 'W', Vh: 'V_h', e: 'ε' },
    caption: 'The dots mark where the valves open. The area inside the lines is the indicated work.',
  },
  'mechanical/Q-8006': {
    figure: 'compressor-rod', title: 'Forces on the piston rod',
    labels: { D: 'D', d: 'd', p1: 'p_1', p2: 'p_2', p0: 'p_0', m: 'm', s: 's', l: 'l', N: 'N' },
    caption: 'Shown while the head side discharges: the gas presses the rod. On the way back it pulls, and the load changes its sign.',
  },
  'mechanical/Q-8007': {
    figure: 'rod-reversal', title: 'Load of the crosshead pin over one turn',
    labels: { Fc: 'F_c', Ft: 'F_t' },
    caption: 'The load must change its direction for long enough to let oil in on both sides of the pin.',
  },
  'mechanical/Q-8012': {
    figure: 'choke-filter', title: 'Two bottles with a choke tube',
    labels: { V1: 'V_1', V2: 'V_2', Lc: 'L_c', dc: 'd_c', L: 'L', a: 'a' },
    caption: 'The gas in the thin tube is the mass and that in the bottles the spring of a filter against pulsation.',
  },
  'mechanical/Q-8101': {
    figure: 'lobe-blower', title: 'Gas carried between lobes and casing',
    labels: { Q1: 'Q_1', t1: 't_1', p1: 'p_1', p2: 'p_2', t2: 't_2', N: 'N', Vg: 'V_g' },
    caption: 'Nothing is compressed on the way. The gas on the discharge side flows back into each pocket and compresses it at once.',
  },
  'mechanical/Q-8105': {
    figure: 'vane-compressor', title: 'Rotor, vanes and cells',
    labels: { D: 'D', d: 'd', Vc: 'V_c', ex: 'e_x', to: 'θ_o' },
    caption: 'The dark cell has its largest volume. The outlet angle counts from the line of contact at the top.',
  },
  'mechanical/Q-8304': {
    figure: 'roots-with-backing', title: 'Roots pump and backing pump',
    labels: { pa: 'p_a', Seff: 'S_eff', Sth: 'S_th', pv: 'p_v', Sv: 'S_v' },
    caption: 'The same gas flow passes both pumps, so the pumping speed falls as the pressure rises.',
  },
  'mechanical/Q-8305': {
    figure: 'outgassing-decay', title: 'Outgassing over the time',
    labels: { qs: 'q_s', t: 't' },
    caption: 'Metal gives off less and less gas. Seals fall more slowly and decide the end pressure.',
  },
  'mechanical/Q-8401': {
    figure: 'supersonic-ejector', title: 'Ejector with a supersonic nozzle',
    labels: { m1: 'm_1', m2: 'm_2', po: 'p_o', d3: 'd_3', dt: 'd_t' },
    caption: 'The shock turns the mixture subsonic before the diffuser.',
  },
  'mechanical/Q-8404': {
    figure: 'air-ejector', title: 'Nozzle, mixing tube and diffuser',
    labels: { Q1: 'Q_1', Q2: 'Q_2', d1: 'd_1', d3: 'd_3', p1: 'p_1', c3: 'c_3', pb: 'p_b' },
    caption: 'Pressures count from the space the gas is drawn from.',
  },
  'mechanical/Q-9106': {
    figure: 'converter-motor', title: 'Torque of motor and fan',
    labels: { nN: 'n_N', nmax: 'n_max', Tmax: 'T_max' },
    caption: 'Up to the rated speed the motor holds its torque; above it the power is the limit, while the fan asks for more and more.',
  },
  'mechanical/Q-9108': {
    figure: 'coupling-loss', title: 'Heat in the coupling',
    labels: { PN: 'P_N', P1: 'P_1', P2: 'P_2', n1: 'n_1', nw: 'n_w' },
    caption: 'Input follows the square, output the cube of the speed. The gap between them warms the oil.',
  },
  'mechanical/Q-9205': {
    figure: 'plant-room', title: 'Direct and reverberant sound',
    labels: { LW: 'L_W', r: 'r', Lp: 'L_p', a: 'α_m' },
    caption: 'Absorbing surfaces weaken only the sound that is thrown back, not the direct sound.',
  },
  'mechanical/Q-9206': {
    figure: 'duct-sound-path', title: 'Path of the sound from the fan to the outlet',
    labels: { L1: 'L_250', L2: 'L_o250', D: 'D', B: 'Δ L_B' },
    caption: 'Shown for the octave band of 250 Hz.',
  },
  'mechanical/Q-9304': {
    figure: 'machine-base', title: 'Loads on the base',
    labels: { W: 'W', Tn: 'T_n', Fu: 'F_u', h: 'h', b: 'b', Rmin: 'R_min', Rmax: 'R_max' },
    caption: 'The torque and the turning unbalance force load one row of feet and relieve the other.',
  },
  'mechanical/R-1001': {
    figure: 'con-falling-curve', title: 'Stress of concrete over its strain',
    labels: { f: 'f_cr', e1: 'ε_cr', e: 'ε', s: 'σ' },
    caption: 'After the peak the stress falls while the strain grows. Tension has a curve of the same kind, but falls much faster.',
  },
  'mechanical/R-1002': {
    figure: 'con-stress-curve', title: 'Stress of concrete over its strain',
    labels: { sc: 'σ_c', e0: 'ε_0', eu: 'ε_cu' },
    caption: 'The stress rises along a curve to the design strength and stays there until the concrete crushes.',
  },
  'mechanical/R-1003': {
    figure: 'con-bar-curve', title: 'Stress of a bar over its strain',
    labels: { fy: 'f_y,r', fu: 'f_st,r', ey: 'ε_y', eh: 'ε_uy', eu: 'ε_u', ea: 'ε_a' },
    caption: 'Red: the first loading. Blue: the bar is pushed back after it was pulled. It gets soft early and has no flat part.',
  },
  'mechanical/R-1004': {
    figure: 'con-bond-slip', title: 'Bond stress over the slip of a bar',
    labels: { tcr: 'τ_cr', tu: 'τ_u', tr: 'τ_r', scr: 's_cr', su: 's_u', sr: 's_r', d: 'd', k: 'k_1' },
    caption: 'The bond grows until the ribs shear off the concrete. Then it falls to a rest from friction. The dashed line shows unloading.',
  },
  'mechanical/R-1005': {
    figure: 'con-stress-envelope', title: 'Strength of concrete for two principal stresses',
    labels: { sa: 'σ_a', sb: 'σ_b', fc: 'f_c,r', ft: 'f_t,r' },
    caption: 'Compression is positive. The factor λ leads along the dashed ray to the edge. A small pull takes much of the strength.',
  },
  'mechanical/R-1007': {
    figure: 'con-mean-curve', title: 'Stress of concrete in a test',
    labels: { fm: 'f_cm', e1: 'ε_c1', eu: 'ε_cu1', E: 'E_cm' },
    caption: 'The curve starts with the slope of the modulus, reaches the mean strength and falls a little before the concrete crushes.',
  },
  'mechanical/R-1008': {
    figure: 'con-design-curves', title: 'Design curves of concrete',
    labels: { fcd: 'f_cd', eu: 'ε_cu2', lam: 'λ' },
    caption: 'All three shapes give nearly the same force. The block covers the share λ of the pressed zone.',
  },
  'mechanical/R-1009': {
    figure: 'con-confined-core', title: 'Round column with hoops',
    labels: { D: 'D_c', ph: 'φ', s: 's', s2: 'σ_2' },
    caption: 'The core wants to swell under load. The hoops hold it and press on it from all sides. Between the hoops a part of the core is softer.',
  },
  'mechanical/R-1010': {
    figure: 'con-strength-age', title: 'Strength over the age of the concrete',
    labels: { t: 't', ft: 'f_cmt' },
    caption: 'Concrete gains strength fast in the first days. After 28 days it gains only a little more.',
  },
  'mechanical/R-1011': {
    figure: 'con-mean-curve', title: 'Stress of concrete over its strain',
    labels: { fm: 'f_lcm', E: 'E_lcm', e1: 'ε_lc1' },
    caption: 'Lightweight concrete is softer than normal concrete of the same strength, and it breaks more suddenly.',
  },
  'mechanical/R-1012': {
    figure: 'con-fibre-crack', title: 'Fibres across a crack, and one fibre',
    labels: { ft: 'f_ftk', lf: 'l_f', df: 'd_f' },
    caption: 'Top: the fibres cross the crack and hold its sides together. Below: one fibre with bent ends.',
  },
  'mechanical/R-1101': {
    figure: 'con-creep', title: 'Strain under a lasting load',
    labels: { t0: 't_0', t: 't', ph: 'φ' },
    caption: 'The strain jumps when the load comes. Creep then adds φ times this first strain.',
  },
  'mechanical/R-1102': {
    figure: 'con-shrinkage', title: 'Member that gets shorter as it dries',
    labels: { L: 'L', dL: 'Δ L' },
    caption: 'Water leaves the concrete through its faces. The dashed line shows the size before drying.',
  },
  'mechanical/R-1104': {
    figure: 'con-strain-parts', title: 'Parts of the strain over time',
    labels: { e0: 'ε_el', ec: 'ε_cc', es: 'ε_cs' },
    caption: 'The strain jumps when the load comes on. Creep and shrinkage add to it over the years.',
  },
  'mechanical/R-1105': {
    figure: 'con-strain-parts', title: 'Parts of the strain over time',
    labels: { e0: 'ε_el', ec: 'ε_cc', es: 'ε_cs' },
    caption: 'Example with a constant stress. A stress that comes on slowly adds one more part.',
  },
  'mechanical/R-1106': {
    figure: 'con-held-shrinkage', title: 'New concrete on an older part',
    labels: { es: 'ε_cs', el: 'ε_l', N: 'N', sc: 'σ_ct', sh: 'σ_h' },
    caption: 'Alone the new part shortens freely. Tied to the older part it shortens less, and the difference pulls on it.',
  },
  'mechanical/R-1203': {
    figure: 'con-outer-cover', title: 'Beam with the cover of its stirrup',
    labels: { c: 'c', d: 'd' },
    caption: 'The cover counts from the face to the outside of the outermost bar, here the stirrup.',
  },
  'mechanical/R-1205': {
    figure: 'con-chloride-depth', title: 'Chloride content over the depth',
    labels: { Cs: 'C_s', Ccr: 'C_cr', C: 'C', x: 'x_cr', c: 'c' },
    caption: 'The chloride moves in from the surface. The bars can rust when the depth of the critical content reaches the cover.',
  },
  'mechanical/R-1301': {
    figure: 'con-mix-parts', title: 'Parts of one cubic metre of concrete',
    labels: { w: 'm_w0', c: 'm_c0', f: 'm_f0', g: 'm_g', b: 'm_b0' },
    caption: 'Water and binder make the paste. Sand and stone fill the rest.',
  },
  'mechanical/R-1302': {
    figure: 'con-mix-aggregate', title: 'Sand and stone fill the rest of the mix',
    labels: { w: 'm_w0', c: 'm_c0', s: 'm_s0', g: 'm_g0', a: 'm_a' },
    caption: 'Water and cement are known. Sand and stone share what is left.',
  },
  'mechanical/R-1303': {
    figure: 'con-cube-results', title: 'Cube results with mean and lowest value',
    labels: { mu: 'm_f', mi: 'f_min', fk: 'f_cuk', fn: 'f_n' },
    caption: 'Each dot is one group of cubes. The mean must lie well above the grade, and no dot may fall below the dashed line.',
  },
  'mechanical/R-1304': {
    figure: 'con-cube-results', title: 'Cube results with mean and lowest value',
    labels: { mu: 'm_f', mi: 'f_min', fk: 'f_cuk', fn: 'f_n' },
    caption: 'Each dot is one group of cubes. The mean must lie well above the grade, and no dot may fall below the dashed line.',
  },
  'mechanical/R-1305': {
    figure: 'con-mix-parts', title: 'Parts of one cubic metre of concrete',
    labels: { w: 'm_w', c: 'm_c', f: 'm_m', b: 'm_b' },
    caption: 'Water and binder make the paste. Self-compacting concrete has more paste and less stone than other concrete, so it can flow.',
  },
  'mechanical/R-1306': {
    figure: 'con-mix-parts', title: 'Parts of one cubic metre of concrete',
    labels: { w: 'm_w', c: 'm_c', f: 'm_f', g: 'm_gs' },
    caption: 'High strength needs much binder and little water. A part of the binder is fly ash, slag and silica fume.',
  },
  'mechanical/R-1307': {
    figure: 'con-fibre-cube', title: 'One cubic metre of concrete with fibres',
    labels: { mf: 'm_f', rf: 'ρ_f', mb: 'm_b' },
    caption: 'The fibres take only a small share of the volume, but there are many thousands of them.',
  },
  'mechanical/R-1403': {
    figure: 'con-redistribution', title: 'Moments before and after the cut',
    labels: { M1: 'M_1d', M2: 'M_2d', Mm: 'M_m', L: 'l_0', q: 'q' },
    caption: 'The dashed line has the elastic moments. After the cut the whole line moves down: less at the supports, more in the span.',
  },
  'mechanical/R-1404': {
    figure: 'con-redistribution', title: 'Moments before and after the cut',
    labels: { M1: 'M_Ed', M2: 'M_Ed' },
    caption: 'The dashed line is the elastic moment. The support moment is made smaller, and the moment in the span grows.',
  },
  'mechanical/R-1405': {
    figure: 'con-span-moments', title: 'Beam over several supports and its moments',
    labels: { q: 'w_u', l: 'l_n', M1: 'M_p', MB: 'M_n' },
    caption: 'The span moments lie below the line, the support moments above it. The code gives them as the load times the span squared, divided by a number.',
  },
  'mechanical/R-1406': {
    figure: 'con-redistribution', title: 'Moments of a span before and after the change',
    labels: { M1: 'M_r', Mm: 'M_m' },
    caption: 'Dashed: the elastic moments. Red: less moment at the supports and more in the span.',
  },
  'mechanical/R-1407': {
    figure: 'con-span-moments', title: 'Moments along a continuous beam',
    labels: { q: 'q', l: 'l', M1: 'M_1', MB: 'M_B', M2: 'M_2', MC: 'M_C' },
    caption: 'The red line shows the moments. The beam bends down in the spans and up over the inner supports.',
  },
  'mechanical/R-1409': {
    figure: 'con-tee-slab', title: 'Part of the slab that works with the beam',
    labels: { bf: 'b\'_f', b: 'b', hf: 'h\'_f', h0: 'h_0', sn: 's_n', bo: 'b_o' },
    caption: 'The coloured strip counts as the compressed flange of the beam. Outside it the stress in the slab is too low.',
  },
  'mechanical/R-1410': {
    figure: 'con-tee-slab', title: 'Part of the slab that works with the beam',
    labels: { bf: 'b_eff', b: 'b_w', hf: 'h_f', sn: 'a_2' },
    caption: 'The slab beside the web helps to carry the bending. Farther away its stress fades.',
  },
  'mechanical/R-1411': {
    figure: 'con-storey-frame', title: 'One floor of a frame under floor load',
    labels: { q: 'q_1', l: 'l_1', h1: 'h_1', h2: 'h_2', MA: 'M_A', MB: 'M_Bl', M1: 'M_1' },
    caption: 'The blue line is the moment of the beams, drawn on the pulled side. The columns hold the floor from above and below.',
  },
  'mechanical/R-1413': {
    figure: 'con-frame-drift', title: 'The two parts of the drift of a frame',
    labels: { P: 'P', q: 'q', uM: 'u_M', uN: 'u_N', H: 'H', B: 'B', h: 'h' },
    caption: 'Left: beams and columns bend. Right: the columns on the windward side get longer, and those on the other side get shorter.',
  },
  'mechanical/R-1416': {
    figure: 'con-floor-shortens', title: 'Frame whose floor shortens',
    labels: { L: 'L', H: 'H', d: 'Δ', V: 'V', N: 'N' },
    caption: 'The floor pulls all columns towards the middle. The farther a column stands from the middle, the more it bends.',
  },
  'mechanical/R-1501': {
    figure: 'con-lost-column', title: 'Beam over a lost column, as a beam and as a cable',
    labels: { q: 'q', P: 'P', l1: 'l_1', l2: 'l_2', D: 'Δ', T: 'T' },
    caption: 'Top: the beam must bridge both spans. Bottom: after a large sag its continuous bars hang like a cable and pull on the frame.',
  },
  'mechanical/R-1502': {
    figure: 'con-removed-column', title: 'Frame without one column, and a column under the side load',
    labels: { q: 'q_A', h: 'H_c', bc: 'b_c' },
    caption: 'Left: the column in red is gone, and the beams beside it carry twice the load for a moment. Right: a member that may not fail gets a side load of 80 kPa.',
  },
  'mechanical/R-1503': {
    figure: 'con-floor-ties', title: 'Ties of a floor, seen from above',
    labels: { Fp: 'F_per', Fi: 'F_line', Fc: 'F_col', l1: 'l_1', l2: 'l_2' },
    caption: 'The red tie runs around the floor. The dashed ones follow the lines of the columns and hold the edge columns.',
  },
  'mechanical/R-2001': {
    figure: 'con-tee-stress', title: 'T-section with its stress block',
    labels: { M: 'M', b: 'b', h: 'h', h0: 'h_0', bf: 'b\'_f', hf: 'h\'_f', x: 'x', a: 'a_s', As: 'A_s', At: 'A\'_s' },
    caption: 'The compressed zone of depth x balances the pull in the bars. Here it reaches from the slab into the web.',
  },
  'mechanical/R-2002': {
    figure: 'con-tee-stress', title: 'Section with given bars',
    labels: { M: 'M_u', b: 'b', h: 'h', h0: 'h_0', bf: 'b\'_f', hf: 'h\'_f', x: 'x', a: 'a_s', As: 'A_s', At: 'A\'_s' },
    caption: 'The pull in the bars sets the depth of the compressed zone, and the lever arm between the two gives the strength.',
  },
  'mechanical/R-2003': {
    figure: 'con-strains', title: 'Strain and stress over the height',
    labels: { e: 'ε_cu', xn: 'x_n', x: 'x', h0: 'h_0i', ss: 'σ_s' },
    caption: 'The strain is a straight line. The deeper the neutral axis, the less the bars stretch.',
  },
  'mechanical/R-2004': {
    figure: 'con-bar-gaps', title: 'Bars side by side in a beam',
    labels: { b: 'b', h: 'h', c1: 'c_1', d: 'd', sc: 's_c', As: 'A_s' },
    caption: 'The gap between the bars must let the concrete through. The distance c_1 has the cover and the stirrup in it.',
  },
  'mechanical/R-2005': {
    figure: 'con-ring-section', title: 'Ring-shaped section with bars',
    labels: { r2: 'r_2', r1: 'r_1', rs: 'r_s', al: 'α', As: 'A_s' },
    caption: 'The shaded part is pressed. Its share α of the full circle gives the forces of the concrete and of the bars.',
  },
  'mechanical/R-2007': {
    figure: 'con-side-bars', title: 'Bars along the sides of the web',
    labels: { b: 'b', h: 'h', h0: 'h_0', hw: 'h_w', s: 's', hf: 'h\'_f' },
    caption: 'The red bars hold the sides of the web together between the slab and the main bars.',
  },
  'mechanical/R-2008': {
    figure: 'con-cantilever-bars', title: 'Cantilever beam with top bars',
    labels: { L: 'L', q: 'q', P: 'P', xc: 'x_c', x1: 'x_1', lf: 'l_f', lh: 'l_h' },
    caption: 'The bent bar crosses the middle of the beam height where the straight bars alone are enough.',
  },
  'mechanical/R-2101': {
    figure: 'con-web-crush', title: 'Struts between the cracks of a web',
    labels: { V: 'V', h0: 'h_0', hw: 'h_w', b: 'b' },
    caption: 'The arrows show the concrete struts. When they crush, more stirrups do not help.',
  },
  'mechanical/R-2102': {
    figure: 'con-stirrups', title: 'Stirrups across a sloping crack',
    labels: { V: 'V', a: 'a', s: 's', h0: 'h_0' },
    caption: 'Each stirrup that crosses the crack takes a part of the shear force. The concrete takes the rest.',
  },
  'mechanical/R-2103': {
    figure: 'con-bent-up-bars', title: 'End of a beam with a bent bar',
    labels: { V: 'V', h: 'h', h0: 'h_0', s: 's', a: 'α_s', As: 'A_sb' },
    caption: 'The bent bar crosses the inclined crack and carries a part of the shear force to the top.',
  },
  'mechanical/R-2104': {
    figure: 'con-haunched-beam', title: 'Cantilever with a sloping top side',
    labels: { V: 'V', M: 'M', be: 'β', h0: 'h_0', As: 'A_s', s: 's' },
    caption: 'The sloping bars also pull upwards. This part helps the concrete and the stirrups to carry the shear force.',
  },
  'mechanical/R-2105': {
    figure: 'con-bar-cut-off', title: 'Top bar over a support and the moment line',
    labels: { a: 'a', l1: 'l_1', ld: 'l_d' },
    caption: 'The bar goes on beyond the section where the moment line says that it is no longer needed.',
  },
  'mechanical/R-2106': {
    figure: 'con-stirrups', title: 'Spacing of the stirrups',
    labels: { V: 'V', s: 's_max', h0: 'h_0' },
    caption: 'No crack may pass between two stirrups, so the spacing has a limit even where the strength asks for none.',
  },
  'mechanical/R-2107': {
    figure: 'con-hanger', title: 'Steel beside a secondary beam',
    labels: { F: 'F', b: 'b', h1: 'h_1', s: 's', al: 'α' },
    caption: 'The extra stirrups belong into the zone of length s. The red bars are bent hanger bars.',
  },
  'mechanical/R-2108': {
    figure: 'con-kinked-beam', title: 'Bent beam with extra stirrups',
    labels: { al: 'α', s: 's', h: 'h', As: 'A_s', N: 'N_s' },
    caption: 'The pulled bars want to become straight and push out of the inner corner. The stirrups hold them back.',
  },
  'mechanical/R-2201': {
    figure: 'con-torsion-parts', title: 'Section cut into rectangles',
    labels: { T: 'T', b: 'b', h: 'h', bf: 'b\'_f', hf: 'h\'_f', w: 'W_tw', f: 'W\'_tf' },
    caption: 'The web has its full height. Only the parts of the flange beside it count as flange.',
  },
  'mechanical/R-2202': {
    figure: 'con-torsion-parts', title: 'Torsion shared by web and flange',
    labels: { T: 'T', b: 'b', h: 'h', bf: 'b\'_f', hf: 'h\'_f', w: 'T_w', f: 'T\'_f' },
    caption: 'Each rectangle takes torsion in proportion to its modulus and gets its own closed stirrups.',
  },
  'mechanical/R-2203': {
    figure: 'con-box-torsion', title: 'Hollow box section with stirrups',
    labels: { bh: 'b_h', hh: 'h_h', tw: 't_w', tf: 't_f', h0: 'h_0', T: 'T', V: 'V' },
    caption: 'Torsion runs around in the walls. The outer stirrups carry it together with the shear force.',
  },
  'mechanical/R-2204': {
    figure: 'con-torsion-cage', title: 'Beam under shear and torsion',
    labels: { T: 'T', V: 'V', b: 'b', h: 'h', s: 's' },
    caption: 'The cracks wind around the beam like a screw, so every side needs steel.',
  },
  'mechanical/R-2205': {
    figure: 'con-torsion-bars', title: 'Bars for bending and torsion',
    labels: { Ab: 'A_b', Am: 'A_m', At: 'A_t', b: 'b', h: 'h' },
    caption: 'The torsion bars stand around the whole edge. The bottom bars carry the bending moment as well.',
  },
  'mechanical/R-2206': {
    figure: 'con-column-torsion', title: 'Column with torsion, and its section',
    labels: { N: 'N', V: 'V', T: 'T', b: 'b', h: 'h', cc: 'c_c' },
    caption: 'The cracks wind around the column. The outer tie alone carries the torsion, all legs carry the shear.',
  },
  'mechanical/R-2301': {
    figure: 'con-deep-beam', title: 'Struts and tie in a deep beam',
    labels: { l: 'l_0', h: 'h', z: 'z', As: 'A_s' },
    caption: 'The load runs to the supports in two struts. The bars at the bottom tie their feet together.',
  },
  'mechanical/R-2302': {
    figure: 'con-deep-beam', title: 'Deep beam with its web bars',
    labels: { l: 'l_0', h: 'h', sh: 's_h', sv: 's_v' },
    caption: 'Upright and level bars form a mesh on each side of the beam.',
  },
  'mechanical/R-2303': {
    figure: 'con-deep-beam', title: 'Deep beam on two supports',
    labels: { l: 'l_0', h: 'h' },
    caption: 'Inclined cracks would follow the struts from the load to the supports.',
  },
  'mechanical/R-2304': {
    figure: 'con-deep-mesh', title: 'Face of a deep beam with its mesh',
    labels: { h: 'h', l0: 'l_0', sv: 's_v', sh: 's_h', hz: 'h_z' },
    caption: 'The mesh lies at both faces. The main bars of the span are spread over the lowest fifth of the height.',
  },
  'mechanical/R-2305': {
    figure: 'con-deep-hangers', title: 'Deep beam that carries another beam',
    labels: { s: 's', bb: 'b_b', hb: 'h_b', h1: 'h_1', F: 'F' },
    caption: 'The hangers stand on both sides of the carried beam and lift its load to the upper part of the deep beam.',
  },
  'mechanical/R-2401': {
    figure: 'con-crack-width', title: 'Cracks across the bars',
    labels: { M: 'M_q', w: 'w_max', cs: 'c_s', h0: 'h_0' },
    caption: 'The bars hold the cracks together. Thin bars at close spacing give many fine cracks.',
  },
  'mechanical/R-2402': {
    figure: 'con-stiffness', title: 'Moment and curvature of a beam',
    labels: { B0: 'B_0', Bs: 'B_s', M: 'M_q' },
    caption: 'The slope of a dashed line from the origin is a stiffness. After the first crack it falls.',
  },
  'mechanical/R-2403': {
    figure: 'con-deflection', title: 'Beam that sags at midspan',
    labels: { f: 'f', L: 'L', M: 'M_q' },
    caption: 'The deflection is measured from the straight line between the supports. The red area is the bending moment.',
  },
  'mechanical/Q-8103': {
    figure: 'screw-volume-ratio', title: 'Built-in ratio too small',
    labels: { p1: 'p_1', p2: 'p_2', pi: 'p_i' },
    caption: 'The outlet opens before the gas has the pressure of the line. Gas flows back, and the red area is work lost.',
  },
  'mechanical/R-2406': {
    figure: 'con-floor-swing', title: 'Floor strip that swings',
    labels: { L: 'L', m: 'm', B: 'B', f: 'f' },
    caption: 'The dashed lines are the ends of one swing. A stiffer and lighter floor swings faster and less.',
  },
  'mechanical/R-2501': {
    figure: 'con-tee-stress', title: 'T-section with its stress block',
    labels: { M: 'M_Ed', b: 'b_w', h: 'h', bf: 'b_f', hf: 'h_f', x: 'y', a: 'a_s', As: 'A_s', At: 'A_s2' },
    caption: 'The pressed zone balances the pull in the bars. If it stays inside the slab, the beam works like a wide rectangle.',
  },
  'mechanical/R-2502': {
    figure: 'con-stirrups', title: 'Links across a sloping crack',
    labels: { V: 'V_Ed', s: 's', h0: 'd' },
    caption: 'The links lift the force from one strut to the next. A flat strut crosses more links.',
  },
  'mechanical/R-2503': {
    figure: 'con-near-load', title: 'A load close to the end of a beam',
    labels: { V: 'V_F', a: 'a_v', lw: 'l_w', d: 'd', Asw: 'A_sw', As: 'A_sl' },
    caption: 'Part of the load runs down the shaded strut to the support. The links across this strut count only in the middle part of the gap.',
  },
  'mechanical/R-2504': {
    figure: 'con-flange-shear', title: 'Struts and bars in the flange',
    labels: { dx: 'Δ x', hf: 'h_f', F: 'Δ F_d' },
    caption: 'The force of the outer slab goes to the web through the red struts. The bars across the web hold them together.',
  },
  'mechanical/R-2505': {
    figure: 'con-torsion-cage', title: 'Beam under shear and torsion',
    labels: { T: 'T_Ed', V: 'V_Ed', b: 'b', h: 'h', s: 's_max' },
    caption: 'The cracks wind around the beam like a screw, so all four sides need links and long bars.',
  },
  'mechanical/R-2506': {
    figure: 'con-side-bars', title: 'Bars of a deep beam',
    labels: { b: 'b_w', h: 'h', h0: 'd' },
    caption: 'The main bars lie at the bottom. A deep beam also needs thin bars along its sides, or wide cracks form there.',
  },
  'mechanical/R-2507': {
    figure: 'con-tension-shift', title: 'Pull in the bars along a beam',
    labels: { al: 'a_l', F: 'F_s', V: 'V_Ed' },
    caption: 'Shear moves the line of the pull outwards. This is why some pull is left even at the end support.',
  },
  'mechanical/R-2508': {
    figure: 'con-beam-cross', title: 'A beam that rests on another beam, seen from above',
    labels: { b1: 'b_1', b2: 'b_2', l1: 'l_1', e1: 'e_1', e2: 'e_2' },
    caption: 'The extra links stand close to the crossing. They lift the force to the top of the beam that carries.',
  },
  'mechanical/R-2509': {
    figure: 'con-crack-width', title: 'Cracks across the bars',
    labels: { M: 'M', w: 'w_k', cs: 'c', h0: 'd' },
    caption: 'Between two cracks the concrete helps the bars. Many thin bars give many fine cracks.',
  },
  'mechanical/R-2510': {
    figure: 'con-bar-row', title: 'Bars at equal distances',
    labels: { s: 's_max', d: 'φ_max' },
    caption: 'Thin bars close together keep the cracks fine.',
  },
  'mechanical/R-2511': {
    figure: 'con-cracked-section', title: 'Stresses in a cracked section',
    labels: { b: 'b_w', d: 'd', x: 'x', sc: 'σ_c', ss: 'σ_s', As: 'A_s' },
    caption: 'The concrete is pressed only above the neutral axis. Below it the bars take the whole pull.',
  },
  'mechanical/R-2512': {
    figure: 'con-span-depth', title: 'Span and depth of a beam',
    labels: { l: 'l', d: 'd' },
    caption: 'The longer the span for the same depth, the more the beam sags.',
  },
  'mechanical/R-2513': {
    figure: 'con-deflection', title: 'Beam that sags at midspan',
    labels: { f: 'δ', L: 'l', M: 'M' },
    caption: 'Cracks, creep and shrinkage all make the sag grow.',
  },
  'mechanical/R-2514': {
    figure: 'con-bowed-beam', title: 'Beam from above with its sideways bow, and its section',
    labels: { l0: 'l_0t', e: 'e_i', h: 'h', b: 'b' },
    caption: 'A slender beam can bow sideways and twist. A wide top flange and more held points prevent this.',
  },
  'mechanical/R-2601': {
    figure: 'con-tee-stress', title: 'T-section in bending with its stress block',
    labels: { M: 'M_u', b: 'b_w', bf: 'b_f', hf: 'h_f', h0: 'd', x: 'a', As: 'A_s' },
    caption: 'The top is pressed and the bars at the bottom are pulled. If the block is deeper than the flange, a part of it lies in the web.',
  },
  'mechanical/R-2602': {
    figure: 'con-stirrups', title: 'End of a beam with stirrups and a slanted crack',
    labels: { V: 'V_u', s: 's', h0: 'd' },
    caption: 'The stirrups that cross the slanted crack hold the beam together. The concrete carries the rest.',
  },
  'mechanical/R-2603': {
    figure: 'con-torsion-cage', title: 'Beam under shear and torsion',
    labels: { T: 'T_u', V: 'V_u', b: 'b', h: 'h', s: 's' },
    caption: 'The cracks wind around the beam like a screw, so all four sides need closed stirrups and long bars.',
  },
  'mechanical/R-2604': {
    figure: 'con-deep-beam', title: 'Deep beam with its mesh',
    labels: { l: 'l_n', h: 'h', As: 'A_s', sh: 's', sv: 's_2' },
    caption: 'Much of the load goes straight to the supports as a slanted strut. The mesh keeps the cracks between small.',
  },
  'mechanical/R-2605': {
    figure: 'con-tension-area', title: 'Beam section with the concrete around its bars',
    labels: { b: 'b', h: 'h', d: 'd', dc: 'd_c', A: 'A', sk: 's_k' },
    caption: 'Left: each bar at the bottom has its share of the concrete around it. Right: many thin bars give many fine cracks.',
  },
  'mechanical/R-2606': {
    figure: 'con-deflection', title: 'Beam that sinks under its load',
    labels: { f: 'a', L: 'l', M: 'M_D' },
    caption: 'The beam sinks at once when it is loaded. Creep and shrinkage make it sink further over the years.',
  },
  'mechanical/R-2607': {
    figure: 'con-span-bars', title: 'Beam with bottom bars that end before the supports',
    labels: { l: 'l_n', x: 'x_c', e: 'l_e', p: 'p', la: 'l_a' },
    caption: 'Top: the moment line. The bars that end run on past the point where the bars that go on are enough.',
  },
  'mechanical/R-2701': {
    figure: 'con-tee-stress', title: 'T-beam with its stress block',
    labels: { M: 'M_u', b: 'b_w', h: 'D', h0: 'd', bf: 'b_f', hf: 'h_f', x: 'x_u', As: 'A_st' },
    caption: 'The flange carries most of the pressure, so the pressed zone stays thin and the lever arm stays long.',
  },
  'mechanical/R-2702': {
    figure: 'con-stirrups', title: 'Links across a sloping crack',
    labels: { V: 'V_u', s: 's_v', h0: 'd' },
    caption: 'The concrete carries a part of the shear force. The links that cross the crack carry the rest.',
  },
  'mechanical/R-2703': {
    figure: 'con-torsion-cage', title: 'Beam under torsion',
    labels: { T: 'T_u', V: 'V_u', b: 'b', h: 'D', s: 's_v' },
    caption: 'Torsion opens cracks that wind around the beam. Closed links and bars in the corners hold them.',
  },
  'mechanical/R-2704': {
    figure: 'con-deflection', title: 'Beam that sags under its load',
    labels: { f: 'a', L: 'l', M: 'M' },
    caption: 'The beam sags when the load comes, and then more over the years as the concrete creeps and shrinks.',
  },
  'mechanical/R-2705': {
    figure: 'con-crack-points', title: 'Points where the crack width is checked',
    labels: { b: 'b', h: 'h', d: 'd', x: 'x', As: 'A_s', s: 's', ab: 'a_b', ac: 'a_c', a: 'a', acr: 'a_cr' },
    caption: 'The red lines are the distances to the nearest bar. The longer they are, the wider the crack.',
  },
  'mechanical/R-2706': {
    figure: 'con-deep-beam', title: 'Forces in a deep beam',
    labels: { l: 'l', h: 'D', z: 'z', As: 'A_b' },
    caption: 'The load runs to the supports in two struts. The bars at the bottom tie their feet together.',
  },
  'mechanical/R-2707': {
    figure: 'con-bar-ends', title: 'Beam bars and the moment that they carry',
    labels: { e: 'e', en: 'e_n', L0: 'L_o' },
    caption: 'The red line is the moment. Each bar runs on past the point where the moment allows it to end.',
  },
  'mechanical/R-2801': {
    figure: 'con-quake-beam', title: 'Beam between two columns',
    labels: { M1: 'M_lt', M2: 'M_rb', V: 'V_b', VG: 'V_Gb', l: 'l_n' },
    caption: 'The earthquake turns both ends the same way, and the two moments give a shear force. The load on the beam adds V_Gb.',
  },
  'mechanical/R-2802': {
    figure: 'con-stirrups', title: 'Stirrups across a sloping crack',
    labels: { V: 'V', a: 'a', s: 's', h0: 'h_0' },
    caption: 'In an earthquake a second crack opens the other way, so the concrete takes less of the shear force.',
  },
  'mechanical/R-2803': {
    figure: 'con-dense-stirrups', title: 'Dense stirrups beside the column',
    labels: { ld: 'l_d', s: 's', so: 's_o', As: 'A_s', Ab: 'A\'_s' },
    caption: 'The coloured zone yields in a strong earthquake. Close stirrups keep its concrete together.',
  },
  'mechanical/R-2804': {
    figure: 'con-dense-stirrups', title: 'Dense stirrups beside the column',
    labels: { ld: 'l_d', s: 's' },
    caption: 'The coloured zone yields in a strong earthquake. The special grade asks for a tenth more stirrups there.',
  },
  'mechanical/R-2805': {
    figure: 'con-quake-beam', title: 'Beam between two columns',
    labels: { M1: 'M_t1', M2: 'M_b2', V: 'V_max1', VG: 'V_g', l: 'l_cl' },
    caption: 'When both ends reach their moment strength, balance gives the largest shear force that the beam can ever feel.',
  },
  'mechanical/R-2806': {
    figure: 'con-dense-stirrups', title: 'Close hoops beside the column',
    labels: { ld: 'l_cr', s: 's_max', As: 'A_s', Ab: 'A_s2' },
    caption: 'The plastic hinge forms beside the column. Close hoops keep the bars from buckling there.',
  },
  'mechanical/R-2807': {
    figure: 'con-quake-beam', title: 'Beam between two columns',
    labels: { M1: 'M_h1', M2: 'M_s2', V: 'V_1', VG: 'V_g', l: 'L' },
    caption: 'When both ends reach their moment strength, balance gives the shear force that the links must carry.',
  },
  'mechanical/R-2808': {
    figure: 'con-quake-beam', title: 'Frame beam bent by an earthquake',
    labels: { M1: 'M_pr1', M2: 'M_pr2', V: 'V_e', VG: 'w_u', l: 'l_n' },
    caption: 'The ends of the beam yield. Their moments and the load give the largest shear force. Close hoops hold the ends together.',
  },
  'mechanical/R-2902': {
    figure: 'con-flat-beam', title: 'Wide flat beam on a narrower column',
    labels: { bb: 'b_b', hb: 'h_b', bc: 'b_c', As: 'A_s1' },
    caption: 'Most of the top bars should pass above the column. The others run beside it.',
  },
  'mechanical/R-2903': {
    figure: 'con-curved-beam', title: 'Curved beam on the plan, and its section',
    labels: { R: 'R', th: 'θ_0', b: 'b', h: 'h', Me: 'M_e', Te: 'T_e', M0: 'M_0' },
    caption: 'The load lies outside the line between the ends. So the beam bends and twists at the same time.',
  },
  'mechanical/R-2904': {
    figure: 'con-canopy-beam', title: 'Section through a wall with a canopy',
    labels: { l: 'l', b: 'b', h: 'h', q: 'q', p: 'p', T: 'T', G: 'G_r' },
    caption: 'The canopy twists the beam and wants to tip over. The wall above holds the beam down.',
  },
  'mechanical/R-2905': {
    figure: 'con-crane-girder', title: 'Crane girder with the wheels of two cranes, and its section',
    labels: { P: 'P', W: 'W', c: 'c', l: 'l', H: 'H_k', e: 'e' },
    caption: 'The wheels roll along the girder. The page finds the place that gives the largest moment.',
  },
  'mechanical/R-2906': {
    figure: 'con-tee-fatigue', title: 'Section of the beam and the stress of its bars over time',
    labels: { bf: 'b\'_f', hf: 'h\'_f', b: 'b', h0: 'h_0', x: 'x_0', As: 'A_s', At: 'A\'_s', s1: 'σ_s' },
    caption: 'Each passing load lifts the stress and lets it fall again. The height of this wave is the stress range.',
  },
  'mechanical/R-2907': {
    figure: 'con-fatigue-curve', title: 'Strength of bars under many cycles, and the pressure in the concrete',
    labels: { ds: 'Δ σ_s', rs: 'Δ σ_Rsk', N: 'N', smax: 'σ_cmax', smin: 'σ_cmin' },
    caption: 'The red point is the stress range of the bars. It must stay below the blue line at the same number of cycles.',
  },
  'mechanical/R-3001': {
    figure: 'con-slab-ways', title: 'One way or two ways',
    labels: { l1: 'l_1', l2: 'l_2' },
    caption: 'The arrows show where the load goes. A long slab hands it to the long sides only.',
  },
  'mechanical/R-3002': {
    figure: 'con-slab-bars', title: 'Bars in a strip of a slab',
    labels: { h: 'h', h0: 'h_0', s: 's', as: 'a_s', ad: 'a_d' },
    caption: 'The dots are the main bars. The thin bar on top of them is a distribution bar.',
  },
  'mechanical/R-3003': {
    figure: 'con-edge-top-bars', title: 'Edge of a slab with top bars',
    labels: { le: 'l_e', l0: 'l_0', ab: 'a_sb', ast: 'a_st' },
    caption: 'The beam holds the edge of the slab a little. The short top bars keep the crack along the beam small.',
  },
  'mechanical/R-3004': {
    figure: 'con-load-width', title: 'Slab with a load on a small area, seen from above',
    labels: { lef: 'l_ef', lw: 'l_w', x: 'x', a: 'a', bef: 'b_ef', P: 'P' },
    caption: 'The colored strip carries the load. It is wider when the load is further from the support.',
  },
  'mechanical/R-3005': {
    figure: 'con-slab-bar-spacing', title: 'Main bars and cross bars of a slab',
    labels: { h: 'h', d: 'd', s: 's', as: 'a_s', ac: 'a_c' },
    caption: 'The main bars are the dots. The cross bars lie on top of them and spread point loads to the sides.',
  },
  'mechanical/R-3006': {
    figure: 'con-slab-bars', title: 'Strip of a slab with its bars',
    labels: { h: 'h', s: 's_t', as: 'A_t' },
    caption: 'The bars across the span hold the concrete when it shrinks and cools.',
  },
  'mechanical/R-3007': {
    figure: 'con-mesh-lap', title: 'Two sheets of mesh that overlap, and the slab in section',
    labels: { l1: 'l_1', d: 'd', s: 's', h: 'h', h0: 'h_0' },
    caption: 'Top: the sheets lie one over the other so that force can pass between them. Below: the slab in section, with the main bars in the outer layer.',
  },
  'mechanical/R-3101': {
    figure: 'con-two-way-slab', title: 'Slab with two fixed and two simple edges',
    labels: { a: 'a', b: 'b', ma: 'm_a', mb: 'm_b', ml: 'm_l', mu: 'm_u' },
    caption: 'The slab bends in both directions. Fixed edges are hatched, simple edges are dashed.',
  },
  'mechanical/R-3102': {
    figure: 'con-yield-lines', title: 'Yield lines of a slab on four sides',
    labels: { l1: 'l_1', l2: 'l_2', m1: 'm_1', m2: 'm_2', me: 'm_1e', lm: 'l_m' },
    caption: 'The slab breaks into four stiff parts that turn about their edges. The bars yield along the lines.',
  },
  'mechanical/R-3103': {
    figure: 'con-yield-fan', title: 'Yield lines at a free edge and around a single load',
    labels: { a: 'a', b: 'b', c: 'c', m: 'm', ms: 'm_s', rf: 'r_f', rp: 'r_p', F: 'F_u' },
    caption: 'Left: the edge at the bottom is free, and the red lines are the breaks. Right: the slab breaks like a cone around the load.',
  },
  'mechanical/R-3104': {
    figure: 'con-hillerborg-strips', title: 'Slab with its strips and the loads of the two middle strips',
    labels: { lx: 'l_x', ly: 'l_y', c: 'c', q: 'q', mx: 'm_x1', my: 'm_y1' },
    caption: 'The coloured part gives its load to the short direction only. In the corners each direction takes half.',
  },
  'mechanical/R-3107': {
    figure: 'con-slab-share', title: 'Share of each beam',
    labels: { l1: 'l_1', l2: 'l_2', p: 'p' },
    caption: 'The dashed lines split the slab. Each part loads the beam at its side: a triangle for the short beam, a trapezoid for the long one.',
  },
  'mechanical/R-3109': {
    figure: 'con-two-way-slab', title: 'Two-way slab with its moments',
    labels: { a: 'a', b: 'b', ma: 'm_a', mb: 'm_b', ml: 'm_e', mu: 'm_e' },
    caption: 'The slab cracks at the bottom in the middle and at the top along fixed edges. m_e is the largest moment of all fixed edges.',
  },
  'mechanical/R-3201': {
    figure: 'con-flat-moments', title: 'Column strip of a flat slab with its moments',
    labels: { M7: 'M_7', M5: 'M_5', M1: 'M_1', M3: 'M_3', l: 'l', q: 'q' },
    caption: 'The slab sags in the spans and bends up over the columns. The middle strip has the same shape with smaller moments.',
  },
  'mechanical/R-3202': {
    figure: 'con-flat-frame', title: 'Flat slab with its columns as a frame',
    labels: { l1: 'l_1', h1: 'h_1', h2: 'h_2', h: 'h', M1: 'M_1', M2: 'M_2', M3: 'M_3', q: 'q_k' },
    caption: 'The slab strip and the columns above and below it act as one frame. The columns are held at their far ends.',
  },
  'mechanical/R-3203': {
    figure: 'con-flat-slab-strips', title: 'Strips of a flat slab in plan',
    labels: { l1: 'l_1', l2: 'l_2', bc: 'b_c', bm: 'b_m', mc: 'm_cn' },
    caption: 'The strips along the columns are stiffer and take more of the moment than the middle strip.',
  },
  'mechanical/R-3204': {
    figure: 'con-flat-strips', title: 'Strips of a flat slab, seen from above',
    labels: { l1: 'l_1', l2: 'l_2', bm: 'b_m', c: 'c' },
    caption: 'The strips along the columns are stiffer, so they take the larger part of the moments.',
  },
  'mechanical/R-3205': {
    figure: 'con-flat-slab-strips', title: 'Strips of a flat slab in plan',
    labels: { l1: 'l_1', l2: 'l_2', bc: 'b_c', bm: 'b_m', mc: 'M_3c' },
    caption: 'The frame is as wide as the distance l_2. The strips along the columns take the larger part of its moments.',
  },
  'mechanical/R-3206': {
    figure: 'con-flat-strips', title: 'Floor from above with its strips',
    labels: { l1: 'l_1', l2: 'l_2', c: 'c_1' },
    caption: 'The strips along the columns take more of the moment than the strip between them.',
  },
  'mechanical/R-3207': {
    figure: 'con-equivalent-column', title: 'Column with the slab strips beside it that twist',
    labels: { c2: 'c_2', h: 'h', l2: 'l_2', H: 'H_1', Kt: 'K_t' },
    caption: 'The slab turns the strips beside the column. They twist, so the column holds the slab less firmly than a stiff joint would.',
  },
  'mechanical/R-3209': {
    figure: 'con-column-head', title: 'Column head and drop panel',
    labels: { h: 'h', ha: 'h_a', a: 'a_1', b: 'b_1' },
    caption: 'The dashed punching cone must stay inside the head until it reaches the slab.',
  },
  'mechanical/R-3210': {
    figure: 'con-cross-strips', title: 'Panel of a flat slab with its strips',
    labels: { lx: 'l_x', ly: 'l_y', bc: 'b_c', dc: 'δ_cx', dm: 'δ' },
    caption: 'The column strip (red) sags between the columns. The middle strip (blue) hangs on it and sags further.',
  },
  'mechanical/R-3301': {
    figure: 'con-punching', title: 'Cone and critical perimeter',
    labels: { F: 'F_l', h0: 'h_0', b: 'b_c', hc: 'h_c', um: 'u_m' },
    caption: 'Left: the cone that the column pushes out. Right: the perimeter at half the effective depth from the column.',
  },
  'mechanical/R-3302': {
    figure: 'con-punching', title: 'Stirrups that cross the cone',
    labels: { F: 'F_l', h0: 'h_0', b: 'b_c', hc: 'h_c', um: 'u_m', lz: 'l_z', As: 'A_sv' },
    caption: 'The stirrups hang the cone up in the slab. They must reach far enough from the column.',
  },
  'mechanical/R-3303': {
    figure: 'con-punch-moment', title: 'Shear stress around the column',
    labels: { M: 'M', a1: 'a_1', a2: 'a_2', hc: 'h_c', bc: 'b_c' },
    caption: 'The dashed level is the stress from the force alone. The moment adds to it on one side.',
  },
  'mechanical/R-3304': {
    figure: 'con-punching-perimeter-en', title: 'Control perimeter round an inner column',
    labels: { d2: 'd', c1: 'c_1', c2: 'c_2', u1: 'u_1' },
    caption: 'The control perimeter lies at twice the depth d from the column, with round corners.',
  },
  'mechanical/R-3305': {
    figure: 'con-punching-links', title: 'Rings of shear steel round a column',
    labels: { sr: 's_r', rl: 'r_l', u: 'u_out', st: 'A_sw' },
    caption: 'Each ring of legs crosses the slanted crack. Beyond the outer perimeter the bare slab is strong enough.',
  },
  'mechanical/R-3306': {
    figure: 'con-head-punching', title: 'Column with a widened head',
    labels: { V: 'V_Ed', c: 'c_1', lH: 'l_H', hH: 'h_H', d: 'd', rext: 'r_ext' },
    caption: 'The dashed lines show where the slab can break. One crack starts at the edge of the head and one at the column.',
  },
  'mechanical/R-3307': {
    figure: 'con-punch-moment', title: 'Slab around a column, and the shear stress',
    labels: { M: 'M_u', hc: 'c_1', bc: 'c_2', a1: 'c_AB' },
    caption: 'Left: the critical section around the column. Right: the moment makes the stress larger on one side.',
  },
  'mechanical/R-3308': {
    figure: 'con-punch-moment', title: 'Shear stress around the column',
    labels: { M: 'M_1', a1: 'x_1', hc: 'c_1', bc: 'c_2' },
    caption: 'The dashed level is the stress from the force alone. The moment adds to it on one side.',
  },
  'mechanical/R-3310': {
    figure: 'con-stud-rings', title: 'Headed studs at a column, in plan and in section',
    labels: { bc: 'b_c', uo: 'u_o', s: 's', h: 'h', d: 'd', Fl: 'F_l' },
    caption: 'Left: the studs stand in rings around the column. Right: they cross the slanted crack. Outside the last ring the slab must be strong enough alone.',
  },
  'mechanical/R-3311': {
    figure: 'con-integrity-bars', title: 'Slab that hangs on its bottom bars',
    labels: { N: 'N_G', As: 'A_s', h: 'h' },
    caption: 'After punching, the bottom bars hang through the column like ropes and catch the slab.',
  },
  'mechanical/R-3401': {
    figure: 'con-void-slab', title: 'Slab with tubes and slab with boxes',
    labels: { h: 'h', D: 'D', bw: 'b_w', bx: 'b_x', ht: 'h_t', hl: 'h_l' },
    caption: 'One unit is one void with one rib. Left: round tubes at mid height. Right: boxes between two flanges.',
  },
  'mechanical/R-3402': {
    figure: 'con-tube-panel', title: 'Slab panel with tubes, seen from above',
    labels: { lx: 'l_x', ly: 'l_y', Mx: 'M_x', My: 'M_y' },
    caption: 'x runs along the tubes. The slab is stiffer in this direction and draws more of the load.',
  },
  'mechanical/R-3403': {
    figure: 'con-flat-slab-strips', title: 'Strips of a hollow floor in plan',
    labels: { l1: 'l_1', l2: 'l_2', bc: 'b_c', bm: 'b_c', mc: 'M_2c' },
    caption: 'The strips along the columns take the larger part of the moments. Beams on the lines of the columns take most of their share.',
  },
  'mechanical/R-3404': {
    figure: 'con-tube-bending', title: 'Hollow slab in bending',
    labels: { h: 'h', h0: 'h_0', D: 'D', bw: 'b_w', x: 'x', As: 'A_s' },
    caption: 'The compressed concrete should stay above the tubes. The ribs and the thin flanges carry the shear force.',
  },
  'mechanical/R-3406': {
    figure: 'con-void-panel', title: 'Slab panel with void bodies, seen from above',
    labels: { lx: 'l_x', ly: 'l_y', lb: 'l_b', wb: 'w_b' },
    caption: 'The bodies leave the zones at the columns solid. Count only the bodies that lie in the panel.',
  },
  'mechanical/R-3407': {
    figure: 'con-grid-beams', title: 'Floor of crossing beams in plan',
    labels: { a: 'a', b: 'b', sa: 's_a', sb: 's_b', P: 'P' },
    caption: 'Each crossing takes the load of the shaded panel. Both beams sink by the same amount there and share it.',
  },
  'mechanical/R-3408': {
    figure: 'con-ribbed-slab', title: 'Section through a ribbed slab',
    labels: { s: 's', b: 'b_w', hf: 'h_f', hr: 'h_r', h: 'h', d: 'd', As: 'A_s' },
    caption: 'Narrow ribs close together work almost like a solid slab. The slab between them spreads the load.',
  },
  'mechanical/R-3501': {
    figure: 'con-stair-slab', title: 'Stair slab between two landing beams',
    labels: { l: 'l_n', t: 't', r: 'r', g: 'g_s', p: 'p' },
    caption: 'The span counts in plan. The thickness is measured at right angles to the slope, below the steps.',
  },
  'mechanical/R-3502': {
    figure: 'con-stair-beams', title: 'Cut across the flight and view from the side',
    labels: { ls: 'l_s', b: 'b', h: 'h', A1: 'A_1', As: 'A_s', gs: 'g_s', r: 'r', l: 'l' },
    caption: 'Each step is a small beam between the two side beams. The side beams run from landing to landing.',
  },
  'mechanical/R-3503': {
    figure: 'con-folded-stair', title: 'Slab that bends from the flight into the landing',
    labels: { p1: 'p_1', p2: 'p_2', l1: 'l_1', l2: 'l_2', Ak: 'A_k', R1: 'R_1', R2: 'R_2', al: 'α' },
    caption: 'At the inner corner the bars of both sides cross. Each set ends in the pressed upper part of the slab.',
  },
  'mechanical/R-3504': {
    figure: 'con-spiral-stair', title: 'Spiral stair between two floors, and its plan',
    labels: { H: 'H_s', R: 'R', th: 'θ_0', b: 'b', Hm: 'H', M0: 'M_0' },
    caption: 'The slab hangs free between the floors. In its middle only one moment and one horizontal force act.',
  },
  'mechanical/R-3505': {
    figure: 'con-stair-slab', title: 'Stair slab between two supports',
    labels: { l: 'G', t: 't', r: 'R', g: 'T', p: 'w_1' },
    caption: 'The going counts in plan. Only the slab below the steps carries load.',
  },
  'mechanical/R-3508': {
    figure: 'con-cantilever-slab', title: 'Balcony slab held by a wall',
    labels: { l: 'l', hr: 'h_r', ht: 'h_t', q: 'q_k', F: 'F', Ge: 'G_e', Gr: 'G_r' },
    caption: 'The top bars carry the slab. The weight behind the face of the wall keeps it from tipping over.',
  },
  'mechanical/R-3510': {
    figure: 'con-slab-opening', title: 'Extra bars beside an opening, seen from above',
    labels: { ao: 'a_o', bo: 'b_o', la: 'l_a', A1: 'A_1', A2: 'A_2' },
    caption: 'The thin bars are the normal bars of the slab. The thick ones replace the bars that the opening cuts.',
  },
  'mechanical/R-3601': {
    figure: 'con-floor-shares', title: 'Three walls under one floor, seen from above',
    labels: { V: 'V', a: 'a', b: 'b', F1: 'F_1', F2: 'F_2', F3: 'F_3', M: 'M' },
    caption: 'The walls hold the floor against the side load. The curve below shows how the floor bends in its own plane.',
  },
  'mechanical/R-3602': {
    figure: 'con-transfer-floor', title: 'Plan of a transfer floor beside a wall',
    labels: { Vf: 'V_f', bf: 'b_f', be: 'b_e' },
    caption: 'The dashed wall ends on this floor. The floor hands its shear force to the wall that goes down, through the bars that cross the joint.',
  },
  'mechanical/R-3603': {
    figure: 'con-floor-beam', title: 'Floor that carries load to two walls, seen from above',
    labels: { w: 'w', L: 'L', B: 'B', T: 'T', R: 'R', lw: 'l_w', Nc: 'N_c' },
    caption: 'One edge of the floor is pulled and the other is pressed. The collector in red leads the force into the shorter wall.',
  },
  'mechanical/R-3604': {
    figure: 'con-floor-diaphragm', title: 'Floor from above with the wall that holds it, and a cut through the joint',
    labels: { V: 'V_d', lj: 'l_j', tau: 'τ_d', h: 'h', a: 'a_sj' },
    caption: 'The floor pushes along the joint with the wall. Bars across the joint tie both together.',
  },
  'mechanical/R-3605': {
    figure: 'con-chord-floor', title: 'Floor from above that carries side loads to two walls',
    labels: { V: 'V_u', T: 'T_u', z: 'z', L: 'h_w', F: 'F_c' },
    caption: 'The floor works like a deep beam that lies flat. One edge pulls, the other is pressed. The collector brings the load to the short wall.',
  },
  'mechanical/R-4001': {
    figure: 'con-tied-column', title: 'Column with bars and ties',
    labels: { N: 'N', b: 'b', h: 'h' },
    caption: 'Bars and concrete share the force. The ties keep the bars from buckling outward.',
  },
  'mechanical/R-4002': {
    figure: 'con-spiral-column', title: 'Round column with a spiral',
    labels: { N: 'N', d: 'd', dc: 'd_cor', s: 's' },
    caption: 'The spiral holds the coloured core together. The cover outside does not count.',
  },
  'mechanical/R-4003': {
    figure: 'con-column-length', title: 'Column between two floors',
    labels: { H: 'H', l0: 'l_0' },
    caption: 'The dashed line shows the shape in which the column would buckle.',
  },
  'mechanical/R-4004': {
    figure: 'con-column-area', title: 'Floor area of one column',
    labels: { Af: 'A_f', a: 'a_c' },
    caption: 'The coloured field reaches half way to the next columns. Add it up over all floors.',
  },
  'mechanical/R-4005': {
    figure: 'con-tied-column', title: 'Bars and ties of a column',
    labels: { b: 'b', h: 'h', s: 's' },
    caption: 'Every corner needs a bar. In a large column inner ties hold the bars between the corners.',
  },
  'mechanical/R-4101': {
    figure: 'con-column-bow', title: 'Column that bows between its ends',
    labels: { N: 'N', M1: 'M_1', M2: 'M_2', l: 'l_c' },
    caption: 'The dashed line is the line of the force. In the middle the column stands beside it, and that adds a moment.',
  },
  'mechanical/R-4102': {
    figure: 'con-storey-sway', title: 'Storey that sways',
    labels: { G: 'G', D: 'Δ', H: 'H_0' },
    caption: 'The dashed frame is the one without load. The weight moves with the floor and pushes the frame further.',
  },
  'mechanical/R-4103': {
    figure: 'con-workshop-bent', title: 'Bent of a workshop that sways',
    labels: { N: 'N', M: 'M', h: 'h' },
    caption: 'The roof load moves sideways with the bent. It then adds to the moment at the foot of the column.',
  },
  'mechanical/R-4104': {
    figure: 'con-eccentric', title: 'Force beside the middle of the section',
    labels: { N: 'N', e: 'e_i', x: 'x', b: 'b', h: 'h', As: 'A_s', Ab: "A'_s" },
    caption: 'The concrete presses over the depth of the coloured block. The bars at the far face pull or press less.',
  },
  'mechanical/R-4105': {
    figure: 'con-eccentric', title: 'Section and force',
    labels: { N: 'N', e: 'e_i', x: 'x', b: 'b', h: 'h', As: 'A_s', Ab: "A'_s" },
    caption: 'The strength follows from the balance of the force, the coloured block and the bars at both faces.',
  },
  'mechanical/R-4106': {
    figure: 'con-i-column', title: 'I-section and the force beside its centroid',
    labels: { N: 'N', e: 'e_i', b: 'b', h: 'h', bf: 'b\'_f', hf: 'h\'_f', bt: 'b_f', ht: 'h_f', As: 'A_s', At: 'A\'_s' },
    caption: 'The force acts on the side of the upper flange. The bars in the lower flange are pulled or lightly pressed.',
  },
  'mechanical/R-4107': {
    figure: 'con-web-bars', title: 'Column section with bars along its web',
    labels: { b: 'b', h: 'h', as: 'a_s', As: 'A_s', Asw: 'A_sw', x: 'x', N: 'N' },
    caption: 'The shaded part is pressed. The thin bars in between are partly in tension and partly in compression.',
  },
  'mechanical/R-4108': {
    figure: 'con-ring-section', title: 'Ring-shaped section with bars',
    labels: { r2: 'r_2', r1: 'r_1', rs: 'r_s', al: 'α', As: 'A_s' },
    caption: 'The shaded part is pressed. With more axial force its share α grows and fewer bars are pulled.',
  },
  'mechanical/R-4109': {
    figure: 'con-force-moment', title: 'Strength curve of a column',
    labels: { N0: 'N_0', Nb: 'N_b', Mb: 'M_b', Mp: 'M_p' },
    caption: 'Loads inside the coloured field are safe. The curve bulges out furthest near the balanced point.',
  },
  'mechanical/R-4112': {
    figure: 'con-tension-member', title: 'Pull beside the middle of the section',
    labels: { N: 'N', e: 'e_0', b: 'b', h: 'h', As: 'A_s', Ab: "A'_s" },
    caption: 'The concrete is cracked through. The bars nearer to the pull take the larger part.',
  },
  'mechanical/R-4113': {
    figure: 'con-two-way-pull', title: 'Pull beside the centre in both directions',
    labels: { N: 'N', b: 'b', h: 'h', ex: 'e_x', ey: 'e_y', a: 'a_s', Ac: 'A_c', Ax: 'A_x', Ay: 'A_y' },
    caption: 'The concrete is cracked through, so the bars carry the whole pull. Opposite faces have the same bars.',
  },
  'mechanical/R-4114': {
    figure: 'con-i-column', title: 'Section with flanges and the force beside its centroid',
    labels: { N: 'N_q', e: 'e_0', b: 'b', h: 'h', bf: 'b\'_f', hf: 'h\'_f', bt: 'b_f', ht: 'h_f', As: 'A_s' },
    caption: 'The picture shows a push. The cracks open at the lower flange, where the bars are pulled.',
  },
  'mechanical/R-4201': {
    figure: 'con-column-shear', title: 'Sloping crack in a column',
    labels: { V: 'V', N: 'N', h: 'h', H: 'H_n', s: 's' },
    caption: 'The ties cross the crack and hold its sides together. The axial force presses it closed.',
  },
  'mechanical/R-4203': {
    figure: 'con-two-way-shear', title: 'Column section with a shear force at an angle',
    labels: { b: 'b', h: 'h', Vx: 'V_x', Vy: 'V_y', V: 'V', th: 'θ' },
    caption: 'Each direction has its own strength. Together they follow an ellipse.',
  },
  'mechanical/R-4301': {
    figure: 'con-frame-joint', title: 'Joint of beams and columns',
    labels: { Mu: 'M_u', Ml: 'M_l', Sb: 'S_b' },
    caption: 'The coloured beam ends should yield first. The columns must hold the joint with more moment than the beams bring.',
  },
  'mechanical/R-4302': {
    figure: 'con-quake-column', title: 'Column between two floors',
    labels: { Mt: 'M_t', Mb: 'M_b', V: 'V_d', H: 'H_n' },
    caption: 'The earthquake turns both ends the same way. The sum of the two moments over the clear height gives a shear force.',
  },
  'mechanical/R-4303': {
    figure: 'con-column-shear', title: 'Column in an earthquake',
    labels: { V: 'V', N: 'N', h: 'h', H: 'H_n', s: 's' },
    caption: 'A second crack opens the other way when the push turns round, so the concrete takes less.',
  },
  'mechanical/R-4304': {
    figure: 'con-tied-column', title: 'Axial force on a section',
    labels: { N: 'N', b: 'b', h: 'h' },
    caption: 'The ratio compares the force with the strength of the bare concrete section.',
  },
  'mechanical/R-4305': {
    figure: 'con-dense-ties', title: 'Dense ties at the ends of a column',
    labels: { ld: 'l_d', so: 's_o', H: 'H_n', av: 'a_v', b: 'b' },
    caption: 'The coloured zones may yield in a strong earthquake. Close ties keep their concrete together.',
  },
  'mechanical/R-4306': {
    figure: 'con-dense-ties', title: 'Core inside the ties',
    labels: { so: 's', bc: 'b_c', hc: 'h_c' },
    caption: 'The coloured core counts between the inner faces of the outer tie. Every leg adds to the volume of the ties.',
  },
  'mechanical/R-4307': {
    figure: 'con-transfer-column', title: 'Columns below a transfer beam',
    labels: { NG: 'N_G', M: 'M_0', V: 'V_0', Lb: 'L_b', h: 'h', s: 's_max' },
    caption: 'The wall ends on the beam, and the columns carry it alone. Their ties stand close together over the whole height.',
  },
  'mechanical/R-4308': {
    figure: 'con-transfer-column', title: 'Columns below a transfer beam',
    labels: { NG: 'N_G', M: 'M_0' },
    caption: 'The wall ends on the beam, and the columns carry it alone. They get the largest factors on moment and axial force.',
  },
  'mechanical/R-4309': {
    figure: 'con-dense-ties', title: 'Column with dense ties at its ends, and its section',
    labels: {},
    caption: 'High-strength concrete breaks suddenly. The ties of the core must hold it together, so they grow with the strength.',
  },
  'mechanical/R-4402': {
    figure: 'con-shaped-column', title: 'L-shaped column with a force beside its centre',
    labels: { hc: 'h_c', bc: 'b_c', bf: 'b_f', hf: 'h_f', e: 'e_i', a: 'α', N: 'N' },
    caption: 'The two moments shift the force away from the centre in a slanted direction. The column bends in this direction.',
  },
  'mechanical/R-4403': {
    figure: 'con-shaped-shear', title: 'L-shaped column with a shear force along one limb',
    labels: { V: 'V_c', bc: 'b_c', h0: 'h_c0', s: 's', N: 'N' },
    caption: 'Only the darker limb, which runs along the shear force, counts with its ties.',
  },
  'mechanical/R-4404': {
    figure: 'con-shaped-kinds', title: 'L-, T- and cross-shaped columns',
    labels: { N: 'N', A: 'A' },
    caption: 'The darker ends are hidden columns with extra bars and ties. They let the column carry a larger force.',
  },
  'mechanical/R-4405': {
    figure: 'con-shaped-joint', title: 'Joint of a frame with a shaped column',
    labels: { hc: 'h_c', bc: 'b_c', bf: 'b_f', hf: 'h_f', V: 'V_j', hb: 'h_b0' },
    caption: 'Left: the joint in plan. The crossing limb holds it from the sides and makes it stronger. Right: the joint from the side with its ties.',
  },
  'mechanical/R-4501': {
    figure: 'con-column-length', title: 'Column between two floors',
    labels: { H: 'l', l0: 'l_e' },
    caption: 'The stiffer the beams at both ends, the shorter the part of the column that buckles.',
  },
  'mechanical/R-4502': {
    figure: 'con-lean-column', title: 'Column that leans',
    labels: { N: 'N', H: 'H_i', l: 'l', th: 'θ_i' },
    caption: 'A small lean makes the force act beside the foot. A small side force at the top has the same effect.',
  },
  'mechanical/R-4503': {
    figure: 'con-column-bow', title: 'Column that bows between its ends',
    labels: { N: 'N_Ed', M1: 'M_01', M2: 'M_02', l: 'l_0' },
    caption: 'The force pushes on the bowed column and makes the moment in the middle larger.',
  },
  'mechanical/R-4504': {
    figure: 'con-column-bow', title: 'Column that bows between its ends',
    labels: { N: 'N_Ed', M1: 'M_01', M2: 'M_02', l: 'l_0', ea: 'e_2' },
    caption: 'The bow times the axial force gives the second-order moment in the middle.',
  },
  'mechanical/R-4505': {
    figure: 'con-biaxial', title: 'Section with a force beside both axes',
    labels: { h: 'h', b: 'b', ey: 'e_y', ez: 'e_z' },
    caption: 'The force beside both axes bends the column in two directions at the same time.',
  },
  'mechanical/R-4506': {
    figure: 'con-force-moment', title: 'Strength curve of a column',
    labels: { N0: 'N_max', Nb: 'N_bal', Mb: 'M_bal', Mp: 'M_00' },
    caption: 'Points inside the curve are safe. Below the balanced point, more axial force allows more moment.',
  },
  'mechanical/R-4507': {
    figure: 'con-braced-building', title: 'A building held by one wall',
    labels: { F: 'F_VEd', L: 'L', I: 'I_c', C: 'C_b' },
    caption: 'The dashed line shows the wall as it leans. The loads of all storeys then push it a little farther.',
  },
  'mechanical/R-4508': {
    figure: 'con-tied-column', title: 'Column with bars and ties',
    labels: { N: 'N_Ed', b: 'b', h: 'h', s: 's', d: 'φ', dv: 'φ_w' },
    caption: 'The bars carry a part of the force. The ties keep them from buckling outwards.',
  },
  'mechanical/R-4509': {
    figure: 'con-dense-ties', title: 'Close hoops at the ends of a column',
    labels: { ld: 'l_cr', s: 's', H: 'l_cl', dv: 'd_bw', b: 'b_c' },
    caption: 'The hoops hold the core together at both ends, where the earthquake bends the column most.',
  },
  'mechanical/R-4601': {
    figure: 'con-force-moment', title: 'Strength curve of a column',
    labels: { N0: 'φ P_max', Nb: 'φ P_b', Mb: 'φ M_b' },
    caption: 'Points inside the red area are safe. At the corner the concrete crushes just as the bars yield.',
  },
  'mechanical/R-4602': {
    figure: 'con-column-bow', title: 'Slender column that bends between its ends',
    labels: { N: 'P_u', M1: 'M_1', M2: 'M_2', l: 'l_u' },
    caption: 'The axial force pushes on the bent column and bends it more.',
  },
  'mechanical/R-4603': {
    figure: 'con-tied-column', title: 'Column with bars and ties, and its section',
    labels: { N: 'N_u', b: 'b', h: 'h', s: 's' },
    caption: 'The ties keep the bars from bending out and hold the concrete together.',
  },
  'mechanical/R-4604': {
    figure: 'con-dense-ties', title: 'Column with dense ties at its ends, and its section',
    labels: { ld: 'l_o', so: 's_m', H: 'H_n', hc: 'h_c', b: 'b' },
    caption: 'The ends of the column can yield in an earthquake. Close ties hold the concrete there together.',
  },
  'mechanical/R-4701': {
    figure: 'con-column-length', title: 'Column between two floors',
    labels: { H: 'l', l0: 'l_ex' },
    caption: 'The stiffer the beams at both ends, the shorter the part of the column that buckles.',
  },
  'mechanical/R-4703': {
    figure: 'con-force-moment', title: 'Strength curve of a column',
    labels: { N0: 'P_o', Nb: 'P_b', Mb: 'M_b', Mp: 'M_00', N: 'P_u', M: 'M_R' },
    caption: 'Points inside the curve are safe. Below the balanced point, more axial force allows more moment.',
  },
  'mechanical/R-4704': {
    figure: 'con-biaxial', title: 'Section with a force beside both axes',
    labels: { h: 'h', b: 'b' },
    caption: 'The force beside both axes bends the column in two directions at the same time.',
  },
  'mechanical/R-4705': {
    figure: 'con-column-bow', title: 'Column that bows between its ends',
    labels: { N: 'P_u', M1: 'M_x1', M2: 'M_x2', l: 'l_ex' },
    caption: 'The force pushes on the bowed column and adds a moment in the middle.',
  },
  'mechanical/R-4706': {
    figure: 'con-dense-ties', title: 'Close hoops at the ends of a column',
    labels: { ld: 'l_o', s: 's_v', so: 's_2', H: 'l_c', dv: 'φ_t', b: 'b' },
    caption: 'The hoops hold the core together at both ends, where the earthquake bends the column most.',
  },
  'mechanical/R-4801': {
    figure: 'con-stepped-bent', title: 'Workshop bent with stepped columns',
    labels: { W: 'W', qA: 'q_A', qB: 'q_B', T: 'T_A', MA: 'M_A', MB: 'M_B', H: 'H', Hu: 'H_u', y: 'y' },
    caption: 'The roof beam moves both column tops by the same amount. The moments come from the crane girders on the steps.',
  },
  'mechanical/R-4803': {
    figure: 'con-workshop-column', title: 'Workshop column with the zones that need close links',
    labels: { h: 'h', hc: 'h_c', hb: 'h_b', hf: 'h_f' },
    caption: 'The dark zones need close links: the top, the part beside the crane girder, the corbel and the foot.',
  },
  'mechanical/R-4804': {
    figure: 'con-low-roof-corbel', title: 'Column with a corbel for the lower roof',
    labels: { G: 'N_G', E: 'N_E', a: 'a', h: 'h', As: 'A_s' },
    caption: 'The lower roof presses on the corbel, and in an earthquake it also pulls. The top bars hold both.',
  },
  'mechanical/R-5001': {
    figure: 'con-wall-section', title: 'Section of a wall',
    labels: { hw: 'h_w', bw: 'b_w', x: 'x', As: 'A_s' },
    caption: 'The moment pulls the right end and presses the left one. Spread bars help where they are pulled.',
  },
  'mechanical/R-5002': {
    figure: 'con-wall-section', title: 'Bars of a wall in tension',
    labels: { hw: 'h_w', bw: 'b_w', a: "a'_s", As: 'A_s' },
    caption: 'The concrete is cracked, so only the bars carry the pull.',
  },
  'mechanical/R-5003': {
    figure: 'con-wall-shear', title: 'Sloping crack in a wall',
    labels: { V: 'V', N: 'N', hw: 'h_w', s: 's' },
    caption: 'The horizontal bars cross the crack and hold its sides together. The axial force presses it closed.',
  },
  'mechanical/R-5004': {
    figure: 'con-wall-shear', title: 'Wall under a horizontal force',
    labels: { V: 'V_w', hw: 'h_w' },
    caption: 'The wall should bend before such a crack opens, so the shear force is raised.',
  },
  'mechanical/R-5005': {
    figure: 'con-wall-joint', title: 'Joint between two casts',
    labels: { V: 'V_wj', N: 'N', A: 'A_v' },
    caption: 'The upper part wants to slide on the red joint. The bars and the axial force hold it.',
  },
  'mechanical/R-5007': {
    figure: 'con-wall-buckle', title: 'Thin wall between two floors',
    labels: { q: 'q', h: 'h', t: 't' },
    caption: 'The dashed line shows the shape in which the wall would buckle.',
  },
  'mechanical/R-5008': {
    figure: 'con-wall-bending', title: 'Wall that bends out of its plane',
    labels: { N: 'N', M: 'M_0', H: 'H', t: 't' },
    caption: 'The wall is thin in this direction. The load moves sideways with the bow and adds to the moment.',
  },
  'mechanical/R-5009': {
    figure: 'con-wall-bars', title: 'Net of bars in a wall',
    labels: { bw: 'b_w', s: 's_1' },
    caption: 'Vertical and horizontal bars form a net. A wall up to 160 mm thick may have one net in its middle.',
  },
  'mechanical/R-5101': {
    figure: 'con-wall-zone', title: 'Foot of a tall wall',
    labels: { H: 'H', hz: 'h_z', hd: 'h_d' },
    caption: 'The coloured part may yield in a strong earthquake. It goes on down to the level where the wall is fixed.',
  },
  'mechanical/R-5102': {
    figure: 'con-wall-section', title: 'Wall seen from above',
    labels: { hw: 'h_w', bw: 'b_w' },
    caption: 'The ratio compares the force from gravity with the strength of the bare concrete section.',
  },
  'mechanical/R-5103': {
    figure: 'con-wall-ends', title: 'Confined end of a wall',
    labels: { bw: 'b_w', lc: 'l_c' },
    caption: 'The coloured core has the vertical bars and the closest ties. Ties go on over the whole length l_c.',
  },
  'mechanical/R-5104': {
    figure: 'con-wall-ends', title: 'End of a wall',
    labels: { bw: 'b_w' },
    caption: 'The vertical bars of the end stand in the coloured core. The spread bars follow after it.',
  },
  'mechanical/R-5105': {
    figure: 'con-wall-bars', title: 'Net of bars in a wall',
    labels: { bw: 'b_w', s: 's' },
    caption: 'Vertical and horizontal bars form a net at each face. Short links tie the two nets together.',
  },
  'mechanical/R-5106': {
    figure: 'con-short-legs', title: 'Plan of a wall with short legs',
    labels: { hw: 'h_w', bw: 'b_w', As: 'A_s' },
    caption: 'The long leg decides: a length of four to eight times the thickness makes a short-leg wall.',
  },
  'mechanical/R-5107': {
    figure: 'con-framed-wall', title: 'Plan and view of a wall between two columns',
    labels: { bw: 'b_w', bc: 'b_c', hc: 'h_c', ha: 'h_a', Hn: 'H_n' },
    caption: 'The dark band is the hidden beam at the floor. The columns need close ties near the floor.',
  },
  'mechanical/R-5108': {
    figure: 'con-wall-shear', title: 'Wall under a horizontal force',
    labels: { V: 'V_w', hw: 'h_w' },
    caption: 'The wall should bend before such a crack opens, so the special grade raises the shear force more than the moment.',
  },
  'mechanical/R-5201': {
    figure: 'con-coupling-beam', title: 'Beam between two walls',
    labels: { Ml: 'M_l', Mr: 'M_r', l: 'l_n', h: 'h_b' },
    caption: 'Both ends turn the same way. The sum of the two moments over the clear span gives a shear force.',
  },
  'mechanical/R-5202': {
    figure: 'con-coupling-beam', title: 'Stirrups between two walls',
    labels: { l: 'l_n', h: 'h_b' },
    caption: 'The stirrups stand at the same close spacing over the whole beam.',
  },
  'mechanical/R-5203': {
    figure: 'con-coupling-beam', title: 'Bars between two walls',
    labels: { l: 'l_n', h: 'h_b' },
    caption: 'The bars at the top and at the bottom go well into the walls on both sides.',
  },
  'mechanical/R-5204': {
    figure: 'con-lowered-moments', title: 'Coupling beam with its moment line before and after',
    labels: { Mb: 'M_b', M1: 'M_1', l: 'l_n', h: 'h_b' },
    caption: 'Dashed: the moments from the analysis. Solid: the lowered moments. A flatter line means less shear force.',
  },
  'mechanical/R-5205': {
    figure: 'con-diagonal-bars', title: 'Coupling beam with diagonal bars',
    labels: { l: 'l_n', h: 'h', al: 'α', Asd: 'A_sd', V: 'V_wb' },
    caption: 'One diagonal is pulled and the other is pressed. In an earthquake they change their roles again and again.',
  },
  'mechanical/R-5206': {
    figure: 'con-wall-hole', title: 'Wall with a small opening and extra bars',
    labels: { bw: 'b_w', hw: 'h_w', la: 'l_a' },
    caption: 'The extra bars replace the cut bars. They reach one anchorage length beyond the corners.',
  },
  'mechanical/R-5207': {
    figure: 'con-diagonal-bars', title: 'Coupling beam with diagonal bars',
    labels: { l: 'l', h: 'h', al: 'α', Asd: 'A_si', V: 'V_Ed' },
    caption: 'One diagonal is pulled and the other is pressed. In an earthquake they change their roles again and again.',
  },
  'mechanical/R-5301': {
    figure: 'con-wall-openings', title: 'Wall with a row of openings',
    labels: { F: 'F', H: 'H', L: 'L_w', hs: 'h_s' },
    caption: 'The dashed line shows how the wall bends. The parts beside the openings also bend on their own.',
  },
  'mechanical/R-5302': {
    figure: 'con-coupled-walls', title: 'Two walls with a row of coupling beams',
    labels: { V0: 'V_0', H: 'H', h: 'h', l: 'l', lb: 'l_b', N: 'N', M1: 'M_1', M2: 'M_2', Vb: 'V_b' },
    caption: 'The beams push one wall down and pull the other up. This pair of forces takes a large part of the overturning moment.',
  },
  'mechanical/R-5303': {
    figure: 'con-wide-columns', title: 'Wall with openings as a frame of wide columns',
    labels: { V: 'V', h: 'h', hb: 'h_b', bc: 'b_c', l1: 'l_1', l2: 'l_2', hn: 'h_n' },
    caption: 'Where a pier and a beam cross, the wall is stiff (dark). Only the parts between these zones bend.',
  },
  'mechanical/R-5304': {
    figure: 'con-dual-system', title: 'Frame and wall under the same floors',
    labels: { V0: 'V_0', Vf: 'V_f' },
    caption: 'The floors make frame and wall sway together, although each alone would bend in its own way.',
  },
  'mechanical/R-5305': {
    figure: 'con-dual-system', title: 'Frame beside a wall',
    labels: { V0: 'V_0', Vf: 'V_f' },
    caption: 'The columns take only a part of the storey force. The stiff wall takes the rest.',
  },
  'mechanical/R-5306': {
    figure: 'con-dual-system', title: 'Frame and wall under the same floors',
    labels: { V0: 'M_0', Vf: 'M_c' },
    caption: 'All forces above turn the building over its foot. Frame and wall share this moment.',
  },
  'mechanical/R-5307': {
    figure: 'con-flat-slab-walls', title: 'Flat slabs on columns beside a wall',
    labels: { VE: 'V_E', Vf: 'V_Ef1', Vw: 'V_Ew1' },
    caption: 'The wall must be able to take the whole force. The columns and slabs must still be able to take a fifth.',
  },
  'mechanical/R-5308': {
    figure: 'con-wall-plan', title: 'Plan of a floor on walls',
    labels: { V: 'V', e: 'e', xc: 'x_c', V1: 'V_1', V2: 'V_2', V3: 'V_3' },
    caption: 'The red dot is the centre of stiffness. The force passes beside it, so the floor also turns.',
  },
  'mechanical/R-5401': {
    figure: 'con-core-frame', title: 'Plan of a building with a core and an outer frame',
    labels: { Vf: 'V_f', Vc: 'V_c', V0: 'V_0' },
    caption: 'The stiff core takes most of the shear force. The outer frame is the second line of defence.',
  },
  'mechanical/R-5402': {
    figure: 'con-diagonal-bars', title: 'Beam of a tube with crossed struts',
    labels: { l: 'l_n', h: 'h_b', al: 'α', Asd: 'A_s', V: 'V_b' },
    caption: 'The struts run along both diagonals and reach into the walls or columns at each end.',
  },
  'mechanical/R-5403': {
    figure: 'con-core-corner', title: 'Plan of the corner of a core',
    labels: { hw: 'h_w', co: 'c_o', lc: 'l_c', bw: 'b_w' },
    caption: 'In the bottom zone the corner is held by close links. Openings keep away from it.',
  },
  'mechanical/R-5404': {
    figure: 'con-transfer-beam', title: 'Transfer beam below a wall',
    labels: { l0: 'l_0', h: 'h', b: 'b', lz: 'l_z', bc: 'b_c' },
    caption: 'Near the columns the stirrups stand closer together. The section on the right shows the wall above the beam.',
  },
  'mechanical/R-5405': {
    figure: 'con-transfer-ratio', title: 'Two models that sway under the same force',
    labels: { D1: 'Δ_1', D2: 'Δ_2', H1: 'H_1', H2: 'H_2' },
    caption: 'Each part is fixed at its foot and loaded at its top. The sway over the height tells how soft it is.',
  },
  'mechanical/R-5406': {
    figure: 'con-wall-transfer', title: 'Wall on a transfer beam',
    labels: { ln: 'l_n', hc: 'h_c', z: 'l_z', s1: 'σ_01', s2: 'σ_02', sx: 'σ_x', A1: 'A_s', A2: 'A_sw', A3: 'A_sh' },
    caption: 'The load of the wall flows to the columns like in an arch. So the wall is pushed hardest above the columns and pulled along the beam.',
  },
  'mechanical/R-5407': {
    figure: 'con-transfer-slab', title: 'Thick transfer slab (left) and transfer box (right)',
    labels: { h: 'h', Hb: 'H_b', n: 'n_t' },
    caption: 'The box carries the moment as a pair of forces in its two slabs.',
  },
  'mechanical/R-5408': {
    figure: 'con-outrigger', title: 'Core, outer columns and two outriggers, and the moment in the core',
    labels: { w: 'w', d: 'd', z1: 'z_1', z2: 'z_2', M1: 'M_1', M2: 'M_2', Mb: 'M_b', N: 'N' },
    caption: 'The outriggers push one row of columns and pull the other. Each one takes a step out of the moment of the core.',
  },
  'mechanical/R-5409': {
    figure: 'con-split-level', title: 'Column between floors at different heights',
    labels: { S: 'S_Eh', h: 'h' },
    caption: 'The column between the floors is short and stiff. It gets the forces of both parts of the building.',
  },
  'mechanical/R-5410': {
    figure: 'con-link-bridge', title: 'Bridge between two towers, and one seat from close by',
    labels: { L: 'L', g: 'g_E', u1: 'u_1', u2: 'u_2', w: 'w_g', ls: 'l_s' },
    caption: 'The towers sway apart and together. The seat must be so long that the bridge never slides off.',
  },
  'mechanical/R-5411': {
    figure: 'con-overhang', title: 'Building with storeys that stand out',
    labels: { g: 'g_E', G: 'G_E', F: 'F_v', l: 'l' },
    caption: 'The overhang shakes up and down in an earthquake. This adds to its weight at the root (red).',
  },
  'mechanical/R-5501': {
    figure: 'con-wall-buckle', title: 'Wall between two floors',
    labels: { q: 'N_Ed', h: 'l_w', t: 'h_w' },
    caption: 'The dashed line shows how a slender wall bows. The bow adds to the eccentricity of the load.',
  },
  'mechanical/R-5502': {
    figure: 'con-wall-ends', title: 'Confined end of a wall',
    labels: { bw: 'b_w', lc: 'l_c' },
    caption: 'Close hoops hold the coloured core together when the concrete outside it breaks off.',
  },
  'mechanical/R-5503': {
    figure: 'con-large-wall', title: 'Long wall that rocks on its base',
    labels: { lw: 'l_w', hw: 'h_w', N: 'N_g', V: 'V_a' },
    caption: 'A long wall lifts at one side instead of bending much. So its axial force swings, and its shear gets larger.',
  },
  'mechanical/R-5504': {
    figure: 'con-wall-shear', title: 'Wall with a load on top and a side force',
    labels: { V: 'V_u', N: 'P_u', hw: 'l_w', s: 's_2' },
    caption: 'The side force makes a slanted crack. The bars across it and the concrete carry the shear.',
  },
  'mechanical/R-5505': {
    figure: 'con-boundary-wall', title: 'Wall with close ties at both ends and the stress at its foot',
    labels: { V: 'V_u', N: 'P_u', M: 'M_u', l: 'l_w', h: 'h_w', s: 'σ_e', c: 'l_be' },
    caption: 'If the stress at the pressed edge is high, closely tied bars must hold the concrete together there.',
  },
  'mechanical/R-5506': {
    figure: 'con-wall-buckle', title: 'Braced wall under load',
    labels: { q: 'P_u', h: 'H_w', t: 't' },
    caption: 'The floors hold the wall at the top and at the bottom. Between them it may bow.',
  },
  'mechanical/R-5507': {
    figure: 'con-wall-shear', title: 'Shear wall in an earthquake',
    labels: { V: 'V_u', N: 'P_u', hw: 'L_w' },
    caption: 'The horizontal bars cross the sloping crack and hold its sides together.',
  },
  'mechanical/R-5601': {
    figure: 'con-plate-wall', title: 'Section of the wall with its plate and steel shapes',
    labels: { V: 'V', hw: 'h_w', lp: 'l_sp', b: 'b_w', Aa: 'A_a1', As: 'A_sh' },
    caption: 'The plate in the wall takes a large part of the shear. Studs tie it to the concrete.',
  },
  'mechanical/R-5602': {
    figure: 'con-encased-tube', title: 'Square column with a filled steel tube in its core',
    labels: { b: 'b', h: 'h', D: 'D', Al: 'A_l' },
    caption: 'The steel tube holds the concrete inside it together. Bars and ties hold the concrete outside.',
  },
  'mechanical/R-6001': {
    figure: 'con-joint', title: 'Joint of beams and column',
    labels: { Ml: 'M_l', Mr: 'M_r', h: 'h_b', H: 'H_c', V: 'V_j' },
    caption: 'Both moments turn the joint the same way. The red line shows the level of the shear force inside it.',
  },
  'mechanical/R-6002': {
    figure: 'con-joint-plan', title: 'Joint seen from above',
    labels: { bc: 'b_c', hc: 'h_c', bb: 'b_b', bj: 'b_j' },
    caption: 'The coloured part of the column works in shear. A slim beam does not reach the whole width.',
  },
  'mechanical/R-6003': {
    figure: 'con-flat-beam-joint', title: 'Plan of a flat beam at a column',
    labels: { bb: 'b_b', bc: 'b_c', hc: 'h_c', Vi: 'V_i', Vo: 'V_o' },
    caption: 'The bars above the column load the core of the joint. The bars beside it load the strips outside.',
  },
  'mechanical/R-6004': {
    figure: 'con-joint-ties', title: 'Ties in the joint',
    labels: { b: 'b_cor', h: 'h_cor', s: 's' },
    caption: 'Left: the ties go on through the joint. Right: the core between the inner faces of the outer tie.',
  },
  'mechanical/R-6005': {
    figure: 'con-joint-bars', title: 'Beam bars in an edge joint',
    labels: { lh: 'l_h', lt: 'l_t', hc: 'h_c' },
    caption: 'The bar reaches the outer column bars and then bends. The straight part and the part after the bend both need their length.',
  },
  'mechanical/R-6006': {
    figure: 'con-joint-plan', title: 'Joint seen from above',
    labels: { bc: 'b_c', hc: 'h_c', bb: 'b_w', bj: 'b_j' },
    caption: 'The coloured part of the column works in shear. A slim beam does not reach the whole width.',
  },
  'mechanical/R-6007': {
    figure: 'con-joint-plan', title: 'Joint seen from above',
    labels: { bc: 'b_c', hc: 'h_c', bb: 'b_b', bj: 'b_j' },
    caption: 'The coloured part of the column carries the shear force of the joint.',
  },
  'mechanical/R-6008': {
    figure: 'con-joint-pull', title: 'Joint of a column with two beams in an earthquake',
    labels: { T: 'T_b', V: 'V_col', Vj: 'V_u', h: 'h', d: 'd_b' },
    caption: 'The bars at the top and at the bottom push the joint the same way. It must carry the sum less the shear of the column.',
  },
  'mechanical/R-6010': {
    figure: 'con-weak-floor', title: 'Strong column on a floor of weaker concrete',
    labels: { P: 'P_u', fc: 'f_cc', fs: 'f_cs', h: 'h', Ad: 'A_d', bs: 'b_s' },
    caption: 'The slab around the joint presses on it from the sides, so the weaker concrete can carry more. Extra bars help too.',
  },
  'mechanical/R-6101': {
    figure: 'con-punch-moment', title: 'Shear stress around the column',
    labels: { M: 'M', hc: 'h_c', bc: 'b_c' },
    caption: 'The moment of the earthquake raises the stress on one side of the column and lowers it on the other.',
  },
  'mechanical/R-6102': {
    figure: 'con-punching-links', title: 'Rings of shear steel round a column',
    labels: { rl: 'l_z', u: 'u_o', st: 'A_sv' },
    caption: 'The steel holds the slanted crack closed. Beyond the outer perimeter the bare slab must be strong enough.',
  },
  'mechanical/R-6103': {
    figure: 'con-hidden-beam', title: 'Section through a flat slab above a column',
    labels: { bh: 'b_h', bc: 'b_c', h: 'h', At: 'A_t' },
    caption: 'The hidden beam lies inside the slab. Its stirrups hold the bars together when the load changes its sign.',
  },
  'mechanical/R-6201': {
    figure: 'con-corbel', title: 'Corbel on a column',
    labels: { Fv: 'F_v', Fh: 'F_h', a: 'a_1', h: 'h', h1: 'h_1', c: 'c' },
    caption: 'The bars at the top pull, and the concrete presses along the dashed line towards the column.',
  },
  'mechanical/R-6202': {
    figure: 'con-corbel-strut', title: 'Strut and tie in a corbel',
    labels: { F: 'F_Ed', H: 'H_Ed', a: 'a_c', h: 'h_c', d: 'd', lp: 'l_p' },
    caption: 'The load goes down along the coloured strut. The bars at the top hold its upper end.',
  },
  'mechanical/R-6203': {
    figure: 'con-half-joint', title: 'Beam end with a notch',
    labels: { F: 'F_Ed', H: 'H_Ed', a: 'a_h', d: 'd_n', Ah: 'A_h', Al: 'A_l', Ai: 'A_i' },
    caption: 'The force goes up a strut to the top of the hanger bars. The red bar is a second way: it hangs the force from the top of the nib.',
  },
  'mechanical/R-6204': {
    figure: 'con-corbel', title: 'Corbel with its bars',
    labels: { Fv: 'V_u', Fh: 'N_uc', a: 'a', h: 'h', h1: 'h_1' },
    caption: 'The top bars pull and the concrete below is pressed. The closed ties cross the crack at the column.',
  },
  'mechanical/R-6205': {
    figure: 'con-corbel-strut', title: 'Strut and tie in a corbel',
    labels: { F: 'F_u', H: 'H_u', a: 'a_v', h: 'D', d: 'd' },
    caption: 'The bars at the top pull. The concrete presses along the strut from the load to the foot of the corbel.',
  },
  'mechanical/R-6301': {
    figure: 'con-node-kinds', title: 'Three kinds of nodes',
    labels: { w: 'w' },
    caption: 'The more ties meet in a node, the less stress its concrete can take, because the ties pull it apart.',
  },
  'mechanical/R-6302': {
    figure: 'con-bottle-strut', title: 'Strut that widens in the middle',
    labels: { F: 'F', a: 'a', b: 'b', H: 'H', T: 'T' },
    caption: 'The pressure turns outwards and then inwards again. This pulls the concrete sideways near both ends.',
  },
  'mechanical/R-6303': {
    figure: 'con-strut-tie-beam', title: 'Struts and tie for one load at midspan',
    labels: { F: 'F_Ed', R: 'R', l: 'l', h: 'h', d: 'd', z: 'z', th: 'θ', T: 'T' },
    caption: 'The two struts carry the load to the supports. The tie at the bottom stops their feet from moving apart.',
  },
  'mechanical/R-6401': {
    figure: 'con-bond-length', title: 'Bar held by the concrete',
    labels: { lbd: 'l_bd', cd: 'c_d' },
    caption: 'The bond along the red lines holds the pull in the bar. Thick cover and links across the bar make it shorter.',
  },
  'mechanical/R-6402': {
    figure: 'con-staggered-laps', title: 'Two laps next to each other, seen from above',
    labels: { l0: 'l_u', sl: 's_l', gl: 'g_l', a: 'a', le: 'l_e' },
    caption: 'The laps start at different places along the bars. Close cross bars stand at both ends of each lap.',
  },
  'mechanical/R-6403': {
    figure: 'con-lap-zone', title: 'Laps in two places',
    labels: { ll: 'l_lE', lz: 'l_z', s: 's_l' },
    caption: 'The two laps count apart only if their middles are at least the length l_z away from each other. Ties stand close along a lap.',
  },
  'mechanical/R-6404': {
    figure: 'con-lap-bundle', title: 'Lap with close stirrups, and a bundle of three bars',
    labels: { ll: 'l_l', s: 's', d: 'd', deq: 'd_eq' },
    caption: 'Along the lap the stirrups stand close together. A bundle works like one bar with the same area.',
  },
  'mechanical/R-6405': {
    figure: 'con-headed-bar', title: 'Beam bars with heads in an edge column',
    labels: { lah: 'l_ah', d: 'd', Dh: 'D_h', c: 'c', sn: 's_n' },
    caption: 'The head presses on the concrete behind it, so the bar can end after a short length. Lead it close to the far face of the column.',
  },
  'mechanical/R-6406': {
    figure: 'con-sleeve-row', title: 'Foot of a precast column with grouted sleeves',
    labels: { b: 'b', as: 'a_s', s: 's', sn: 's_n', D: 'D', ls: 'l_s', tj: 't_j', lp: 'l_p' },
    caption: 'Left: the sleeves in the column. Right: the bars of the part below stand up into the sleeves, and grout fills the joint.',
  },
  'mechanical/R-6407': {
    figure: 'con-bar-bend', title: 'Bend of a bar and a cut across several bends',
    labels: { D: 'D_min', F: 'F_bt', s: 's', c: 'c_1', ph: 'φ' },
    caption: 'Left: the bar presses on the concrete inside the bend. Right: bars close together share the same concrete.',
  },
  'mechanical/R-6408': {
    figure: 'con-standard-hooks', title: 'Hook with a right angle and hook with a half circle',
    labels: { l: 'l_dh', D: 'D', t1: 'l_90', t2: 'l_180', d: 'd_b' },
    caption: 'The length counts from the critical section, dashed in red, to the outside of the bend.',
  },
  'mechanical/R-6409': {
    figure: 'con-bar-bundle', title: 'Bundles of bars, and the single bar with the same area',
    labels: { ph: 'φ', sc: 's_c', cb: 'c_b', pn: 'φ_n' },
    caption: 'A bundle counts as one bar with the same area. Its distances start at its outer edge.',
  },
  'mechanical/R-6501': {
    figure: 'con-bent-anchors', title: 'Embedded plate with straight and bent bars',
    labels: { V: 'V', As: 'A_s', Ab: 'A_sb', th: 'θ', la: 'l_a' },
    caption: 'The shear force pulls the bent bars along their length. The straight bars take a smaller part by bending.',
  },
  'mechanical/R-6502': {
    figure: 'con-bearing-length', title: 'End of a precast member on its support',
    labels: { F: 'F_Ed', a: 'a_nom', a1: 'a_1', a2: 'a_2', a3: 'a_3' },
    caption: 'Only the middle part carries the force. The parts at both ends can break off, so they do not count.',
  },
  'mechanical/R-6503': {
    figure: 'con-interface', title: 'New concrete on old concrete',
    labels: { bi: 'b_i' },
    caption: 'The upper part wants to slide on the red face. Roughness and the bars across it hold it.',
  },
  'mechanical/R-6601': {
    figure: 'con-bar-row', title: 'Bars in a slab',
    labels: { s: 's', d: 'd' },
    caption: 'The spacing goes from the centre of one bar to the centre of the next.',
  },
  'mechanical/R-6602': {
    figure: 'con-cut-bars', title: 'Closed stirrup, bar with two bends, and cranked bar',
    labels: { l1: 'l_1', l2: 'l_2', l3: 'l_3', D: 'D', hc: 'h_c', th: 'θ' },
    caption: 'All sizes are outer sizes. The bar runs round the corners, so it is shorter than the sum of the outer sizes.',
  },
  'mechanical/R-6603': {
    figure: 'con-bar-swap', title: 'Planned bars and new bars',
    labels: { d1: 'd_1', d2: 'd_2', b: 'b', h: 'h' },
    caption: 'Left: the bars of the drawing. Right: other bars that carry the same force.',
  },
  'mechanical/R-7001': {
    figure: 'con-tendon-jack', title: 'Jack at the end of a tendon',
    labels: { s: 'σ_con', P: 'P_con', A: 'A_p' },
    caption: 'The jack pulls the tendon and pushes on the concrete. The control stress is the stress behind the anchor.',
  },
  'mechanical/R-7002': {
    figure: 'con-slip-line', title: 'Stress along the tendon before and after the slip',
    labels: { s: 'σ_con', ds: 'σ_l1', lf: 'l_f', x: 'x', sx: 'σ_x' },
    caption: 'When the wedges slip, friction now holds the tendon the other way. Beyond the reach nothing changes.',
  },
  'mechanical/R-7003': {
    figure: 'con-duct-friction', title: 'Tendon in a curved duct',
    labels: { s: 'σ_con', sx: 'σ_x', th: 'θ', x: 'x' },
    caption: 'Each bend presses the tendon against the duct, so the stress falls with the angle and the length.',
  },
  'mechanical/R-7004': {
    figure: 'con-loss-time', title: 'Stress of the steel over time',
    labels: { s: 'σ_con', dl: 'σ_l4', se: 'σ_4', t: 't' },
    caption: 'The steel gives way fast in the first days. After 40 days almost nothing more is lost.',
  },
  'mechanical/R-7005': {
    figure: 'con-shortening', title: 'Member that shortens under its prestress',
    labels: { sc: 'σ_pc', dl: 'σ_l5', r: 'ρ' },
    caption: 'The concrete creeps and shrinks. The member gets shorter, and so does the stretched tendon in it.',
  },
  'mechanical/R-7006': {
    figure: 'con-batch-tension', title: 'Tendons stressed in batches',
    labels: { An: 'A_n', e: 'e', sc: 'σ_con', all: 'Δ σ_1' },
    caption: 'Each later batch presses the concrete a little more, and the first tendon loses one more step of stress.',
  },
  'mechanical/R-7007': {
    figure: 'con-loss-stack', title: 'What is left of the stress at the jack',
    labels: { s: 'σ_con', l1: 'σ_lI', l2: 'σ_lII', se: 'σ_II' },
    caption: 'The first losses come off before the concrete works with the tendon, the second ones over the years.',
  },
  'mechanical/R-7008': {
    figure: 'con-slip-line', title: 'Stress along the tendon before and after the slip',
    labels: { s: 'σ_max', ds: 'Δ σ_sl', lf: 'l_sl', x: 'x' },
    caption: 'Friction eats up the stress along the tendon. When the wedges slip, friction holds the tendon the other way, up to the reach l_sl.',
  },
  'mechanical/R-7009': {
    figure: 'con-loss-stack', title: 'Tendon stress at the jack and after many years',
    labels: { s: 'f_pj', l1: 'Δ f_3', l2: 'Δ f_4', se: 'f_pe' },
    caption: 'Part of the stress is lost at once, for example when the concrete gets shorter. Creep, shrinkage and relaxation take more over the years.',
  },
  'mechanical/R-7011': {
    figure: 'con-slip-line', title: 'Stress along a tendon before and after the wedges slip',
    labels: { s: 'f_pj', ds: 'f_sl', lf: 'l_s', x: 'l_x', sx: 'f_i' },
    caption: 'Friction makes the stress fall away from the jack. When the wedges slip, the stress near the anchor drops.',
  },
  'mechanical/R-7012': {
    figure: 'con-tendon-stretch', title: 'Tendon in two parts, stressed from one end',
    labels: { s: 'σ_con', e: 'Δ L_p', l1: 'l_1', l2: 'l_2' },
    caption: 'The stress falls from the jack to the far end, so each part stretches a little less for its length.',
  },
  'mechanical/R-7013': {
    figure: 'con-tendon-profile', title: 'Parabolic tendon in a beam',
    labels: { q: 'q_e', l: 'l', f: 'f', e1: 'e_1', e2: 'e_2', N: 'N_p' },
    caption: 'A curved tendon under tension wants to be straight, so it pushes the beam up along its whole length.',
  },
  'mechanical/R-7101': {
    figure: 'con-prestress-bending', title: 'Section at its bending strength',
    labels: { b: 'b', h: 'h', x: 'x', a: 'a_p', A: 'A_p', M: 'M_u' },
    caption: 'The tendons and the bars pull at the bottom, and the shaded concrete pushes at the top. Both forces are equal.',
  },
  'mechanical/R-7102': {
    figure: 'con-unbonded-beam', title: 'Beam with an unbonded tendon after it cracked',
    labels: { s: 'σ_pu', h: 'h', l: 'l_0', A: 'A_p' },
    caption: 'The tendon slides in its sheath. A crack makes the whole tendon a little longer, so its stress grows only slowly.',
  },
  'mechanical/R-7103': {
    figure: 'con-prestress-shear', title: 'End of a prestressed beam with a shear crack',
    labels: { V: 'V', N: 'N_p0', s: 's', al: 'α_p', h0: 'h_0' },
    caption: 'Concrete, stirrups and the slope of the tendon carry the shear force together. The prestress presses the crack closed.',
  },
  'mechanical/R-7104': {
    figure: 'con-torsion-cage', title: 'Beam under shear and torsion',
    labels: { T: 'T', V: 'V', b: 'b', h: 'h', s: 's' },
    caption: 'The cracks wind around the beam like a screw, so all four sides need stirrups and long bars. The prestress delays the cracks.',
  },
  'mechanical/R-7105': {
    figure: 'con-eccentric', title: 'Section with a force beside its middle',
    labels: { N: 'N', e: 'e_i', x: 'x', As: 'A_s', Ab: 'A\'_s', b: 'b', h: 'h', a: 'a' },
    caption: 'Tendons lie next to the bars. A central pull or push has no distance e_i.',
  },
  'mechanical/R-7107': {
    figure: 'con-anchor-spiral', title: 'Anchor with a spiral behind its plate',
    labels: { F: 'F_l', a1: 'a_1', s: 's', dc: 'd_c', c: 'c' },
    caption: 'The anchor presses on a small area. The spiral holds the concrete together, so it can take far more pressure.',
  },
  'mechanical/R-7108': {
    figure: 'con-end-splitting', title: 'Force that spreads from the end of a member',
    labels: { P: 'P', e: 'e', h: 'h', l: 'l', T: 'T_s' },
    caption: 'The paths of the force bend outwards and pull the concrete apart. The bars cross this pull.',
  },
  'mechanical/R-7109': {
    figure: 'con-curved-tendon', title: 'Curved tendon and its U-shaped bars',
    labels: { P: 'P', rp: 'r_p', pr: 'p_r', sv: 's_v', cp: 'c_p', dp: 'd_p', Av: 'A_sv1' },
    caption: 'The tendon pushes toward the centre of the curve. The U-shaped bars tie it back into the concrete.',
  },
  'mechanical/R-7110': {
    figure: 'con-transfer', title: 'Stress of the tendon near the end',
    labels: { s: 'σ_pe', f: 'f_py', ltr: 'l_tr', la: 'l_a' },
    caption: 'Bond hands the force to the concrete bit by bit. The full strength needs a longer way than the prestress.',
  },
  'mechanical/R-7111': {
    figure: 'con-secondary-moment', title: 'Moments of the prestress in two spans',
    labels: { l: 'l', M1: 'M_12', M2: 'M_22' },
    caption: 'The primary moment follows the tendon. The secondary moment comes from the supports and has straight lines.',
  },
  'mechanical/R-7112': {
    figure: 'con-least-steel', title: 'Section and its moment over the bend',
    labels: { Mcr: 'M_cr', Mu: 'M_u', Ap: 'A_p', As: 'A_s', hp: 'h_p', hs: 'h_s', b: 'b' },
    caption: 'The red point is the first crack. After it the beam must still be able to carry more, up to the upper line.',
  },
  'mechanical/R-7201': {
    figure: 'con-prestress-section', title: 'Section and the stress over its height',
    labels: { N: 'N_p', e: 'e_p', st: 'σ_pct', sb: 'σ_pcb', h: 'h', yb: 'y_b' },
    caption: 'The force lies below the centroid, so it presses the bottom much more than the top.',
  },
  'mechanical/R-7202': {
    figure: 'con-net-stress', title: 'Load and prestress added up',
    labels: { sl: 'σ_ck', sp: 'σ_pc', sn: 'σ_net' },
    caption: 'The load pulls the bottom edge and the prestress presses it. What is left must stay below the limit of the class.',
  },
  'mechanical/R-7203': {
    figure: 'con-web-stress', title: 'Stresses at one point of the web',
    labels: { V: 'V_k', Mk: 'M_k', sx: 'σ_x', sy: 'σ_y', tau: 'τ', th: 'θ' },
    caption: 'The prestress pushes the square together along the beam. A crack, shown in red, would then run flatter than 45 degrees.',
  },
  'mechanical/R-7204': {
    figure: 'con-prestress-crack', title: 'Crack in a prestressed beam',
    labels: { w: 'w_max', z: 'z', N: 'N_p0', M: 'M_k' },
    caption: 'The crack opens only when the moment beats the prestress. The lever arm lies between the push at the top and the steel.',
  },
  'mechanical/R-7205': {
    figure: 'con-camber', title: 'Camber and deflection',
    labels: { fp: 'f_p', fl: 'f_l', l: 'l', N: 'N_p' },
    caption: 'The prestress bends the beam up, the load bends it down. The net deflection is the difference.',
  },
  'mechanical/R-7206': {
    figure: 'con-lifting', title: 'Prestressed beam on two ropes',
    labels: { M: 'M_k', st: 'σ_t', sb: 'σ_b' },
    caption: 'The prestress bends the beam up, and at the ropes the own weight does the same. The top edge may crack.',
  },
  'mechanical/R-7207': {
    figure: 'con-prestress-swing', title: 'Beam section, and its stresses at the smallest and largest moment',
    labels: { y1: 'y_1', y2: 'y_2', s1a: 'σ_1a', s1b: 'σ_1b', s2b: 'σ_2b' },
    caption: 'The stresses swing between the two red lines. The concrete is pressed to the left of the black line.',
  },
  'mechanical/R-7208': {
    figure: 'con-tendon-count', title: 'Section with its tendons',
    labels: { e: 'e_p', N: 'n', sl: 'σ_lim', A: 'A' },
    caption: 'The lower the tendons lie, the fewer you need. A small pull is allowed to stay at the bottom edge.',
  },
  'mechanical/R-7301': {
    figure: 'con-twist-strip', title: 'Column with the slab strip that twists beside it',
    labels: { l2: 'l_2', c1: 'c_1', c2: 'c_2', lc: 'l_c1', h: 'h' },
    caption: 'Only the slab right at the column turns with it. The strip beside it twists, so the slab turns more, and the column seems softer.',
  },
  'mechanical/R-7305': {
    figure: 'con-retard-tendon', title: 'Beam with a tendon in slow resin, and the tendon from close by',
    labels: { con: 'σ_con', l: 'l', x: 'x', h: 'h', Ap: 'A_p' },
    caption: 'While the resin is soft the tendon can slide. When it is hard it holds the tendon along its whole length.',
  },
  'mechanical/R-7306': {
    figure: 'con-unbonded-beam', title: 'Beam with an unbonded tendon after it cracked',
    labels: { s: 'f_ps', h: 'h', l: 'l', A: 'A_ps' },
    caption: 'The tendon slides in its sheath, so it stretches along its whole length. Bonded bars spread the cracks.',
  },
  'mechanical/R-7307': {
    figure: 'con-hollow-core', title: 'Hollow core slab: cross section and end of the unit',
    labels: { bw: 'b_w', Ap: 'A_p', be: 'b_e', d: 'd', lpt: 'l_pt2', lx: 'l_x', V: 'V_Ed' },
    caption: 'The blue line at the bottom right shows how the prestress grows from the end. The web width b_w is the sum of all webs.',
  },
  'mechanical/R-7401': {
    figure: 'con-external-tee', title: 'Beam with tendons beside its web, and its section',
    labels: { bf: 'b\'_f', b: 'b', h: 'h', h0: 'h_0', x: 'x', Ap: 'A_p', As: 'A_s', ap: 'a_p' },
    caption: 'The tendon lies outside the concrete and moves freely along the beam, so its stress grows only a little before the beam fails.',
  },
  'mechanical/R-7402': {
    figure: 'con-deviator', title: 'External tendon with a deviator and an anchor block',
    labels: { t1: 'θ_1', F: 'F_u', Fl: 'F_l' },
    caption: 'The tendon presses on the deviator where it bends, and on the anchor block at its end.',
  },
  'mechanical/R-7403': {
    figure: 'con-swinging-tendon', title: 'Outer tendon between two holders',
    labels: { T: 'T', L: 'L', m: 'm', f1: 'f_1', f2: 'f_2' },
    caption: 'The free length swings like a guitar string. A shorter free length or a larger pull makes it faster.',
  },
  'mechanical/R-7404': {
    figure: 'con-prestress-bending', title: 'Section at its bending strength',
    labels: { b: 'b', h: 'h', x: 'x', A: 'A_fp', M: 'M_u' },
    caption: 'The fibre tendons do not yield. Either the concrete crushes first or the tendon breaks first.',
  },
  'mechanical/R-7405': {
    figure: 'con-long-building', title: 'Long floor on columns that wants to shorten',
    labels: { L: 'L', dL: 'Δ_L', st: 'σ_t', sp: 'σ_pc' },
    caption: 'A long floor shortens when it gets colder and dries. The columns and walls hold it back, so it is pulled. Prestress works against the pull.',
  },
  'mechanical/R-7406': {
    figure: 'con-steel-encased-beam', title: 'Section of a beam with a steel section and tendons',
    labels: { b: 'b', h: 'h', x: 'x', tw: 't_w', Ap: 'A_p', As: 'A_s' },
    caption: 'The dark zone at the top is pressed. The steel, the tendons (red) and the bars pull below.',
  },
  'mechanical/R-7501': {
    figure: 'con-prestress-end', title: 'Section at the end of a frame beam',
    labels: { b: 'b', h: 'h', ap: 'a_p', h0: 'h_0', x: 'x', Ap: 'A_p', As: 'A_s', Ab: 'A\'_s' },
    caption: 'At the column an earthquake pulls the top of the beam. Tendons and bars share the pull, and the bottom is pressed.',
  },
  'mechanical/R-7502': {
    figure: 'con-tendon-column', title: 'Edge column under a roof beam, and its section',
    labels: { N: 'N', Np: 'N_pe', Mb: 'M_b', b: 'b', h: 'h', Ap: 'A_p', As: 'A_s', hp: 'h_p' },
    caption: 'The roof beam bends the column. Tendons and bars at the outer side take the pull.',
  },
  'mechanical/R-7503': {
    figure: 'con-tendon-joint', title: 'Inner joint of a frame with a tendon through its middle',
    labels: { Vj: 'V_j', hc: 'h_c', Npe: 'N_pe', N: 'N' },
    caption: 'The tendon presses the joint together. This helps against the slanted cracks, together with the ties.',
  },
  'mechanical/R-7504': {
    figure: 'con-rocking-joint', title: 'Precast beam that opens at the column',
    labels: { Lu: 'L_u', h: 'h', Ap: 'A_p', As: 'A_s', Ac: 'A\'_s', M: 'M' },
    caption: 'The beam rocks on its lower corner. The bars stretch over their free length, and the long tendon pulls the gap shut again.',
  },
  'mechanical/R-7601': {
    figure: 'con-prestress-tee', title: 'Prestressed T-section with bars',
    labels: { bf: 'b_f', hf: 'h_f', bw: 'b_w', d: 'd_p', ds: 'd_s', A: 'A_p', As: 'A_s', x: 'x' },
    caption: 'The tendons and the bars pull at the bottom, and the shaded concrete pushes at the top.',
  },
  'mechanical/R-7602': {
    figure: 'con-transfer', title: 'Stress of the tendon near the end',
    labels: { s: 'σ_pm', f: 'σ_pd', ltr: 'l_pt2', la: 'l_bpd' },
    caption: 'Bond hands the force to the concrete bit by bit. The stress at failure needs a longer way than the prestress.',
  },
  'mechanical/R-7603': {
    figure: 'con-prestress-tee', title: 'Prestressed T-section with bars',
    labels: { bf: 'b_f', hf: 'h_f', bw: 'b', d: 'd_p', ds: 'd', A: 'A_p', As: 'A_s', x: 'x' },
    caption: 'Above the line at depth x the concrete is pressed. Below it cracks can open, held by bars and tendons.',
  },
  'mechanical/R-7604': {
    figure: 'con-prestress-tee-height', title: 'Prestressed T-section',
    labels: { bf: 'b_f', hf: 'h_f', bw: 'b_w', d: 'd', D: 'D', A: 'A_p', x: 'x_u' },
    caption: 'The tendons pull at the bottom, and the shaded concrete pushes at the top.',
  },
  'mechanical/R-7605': {
    figure: 'con-prestress-section', title: 'Section with the stress from the prestress',
    labels: { N: 'P_i', e: 'e', st: 'f_1', sb: 'f_2' },
    caption: 'At the transfer the bottom is pressed most. Later the loads turn this around, and the bottom may be pulled.',
  },
  'mechanical/R-7606': {
    figure: 'con-prestress-tee', title: 'Prestressed T-section with tendons and bars',
    labels: { bf: 'b_f', hf: 'h_f', bw: 'b_w', d: 'd_p', ds: 'd', A: 'A_ps', As: 'A_s', x: 'a' },
    caption: 'The flange is pressed. The tendons and the bars at the bottom are pulled.',
  },
  'mechanical/R-8001': {
    figure: 'con-topped-beam', title: 'Precast beam with a cast topping',
    labels: { b: 'b', bf: 'b_f', h1: 'h_1', h: 'h', As: 'A_s', a: 'a_s' },
    caption: 'The precast part carries the wet topping alone. Later the whole depth works together.',
  },
  'mechanical/R-8002': {
    figure: 'con-topping-joint', title: 'Shear along the joint below a topping',
    labels: { V: 'V', s: 's', h0: 'h_0', t: 'τ' },
    caption: 'The topping wants to slide on the precast part. The rough surface and the stirrups hold it.',
  },
  'mechanical/R-8003': {
    figure: 'con-topped-beam', title: 'Precast beam with a topping',
    labels: { b: 'b', h1: 'h_1', h: 'h', As: 'A_s', a: 'a_s' },
    caption: 'At first only the grey part works. The topping helps later, when it is hard.',
  },
  'mechanical/R-8004': {
    figure: 'con-topped-beam', title: 'Precast beam with a topping',
    labels: { b: 'b', bf: 'b\'_f', h1: 'h_1', h: 'h', As: 'A_s', a: 'a_s' },
    caption: 'The precast part bends under its own weight and the wet topping. The whole section carries only what comes later.',
  },
  'mechanical/R-8005': {
    figure: 'con-truss-plank', title: 'Plank with lattice girders on props, and its section',
    labels: { l: 'l', c: 'c', w: 'w', b: 'b', h1: 'h_1', hg: 'h_g', dt: 'd_t', As: 'A_s' },
    caption: 'The girder makes the thin plank stiff until the topping is hard. Its top chord is pushed and could buckle.',
  },
  'mechanical/R-8006': {
    figure: 'con-rib-plank', title: 'Plank with a rib and its topping',
    labels: { b: 'b', h: 'h', hp: 'h_p', hr: 'h_r', br: 'b_r', Np: 'N_p', ap: 'a_p' },
    caption: 'The plank with its rib carries the wet topping. When the topping is hard, the whole depth works.',
  },
  'mechanical/R-8007': {
    figure: 'con-interface', title: 'Joint between new and old concrete',
    labels: { bi: 'b_i', as: 'A_s' },
    caption: 'The new concrete wants to slide on the old one. The rough face and the bars across the joint hold it.',
  },
  'mechanical/R-8104': {
    figure: 'con-shear-keys', title: 'Row of shear keys from the front and in section',
    labels: { L: 'L', w: 'w', s: 's_k', e: 'e_k', t: 't', wb: 'w_b', bk: 'b_k' },
    caption: 'Left: the face of the member with three keys. Right: a cut through the keys. The sides slope so that the mould comes off.',
  },
  'mechanical/R-8105': {
    figure: 'con-key-joint', title: 'Keys at the ends of two precast beams',
    labels: { Lj: 'L_j', Lu: 'L_u', Au: 'A_u', At: 'A_st' },
    caption: 'The red U-shaped bars pass through the column and lap with the bent strands in the keys.',
  },
  'mechanical/R-8106': {
    figure: 'con-precast-seat', title: 'End of a precast beam on its seat',
    labels: { F: 'F_Ed', a: 'a', a1: 'a_1', a2: 'a_2', a3: 'a_3' },
    caption: 'Only the red part carries. The outer edges do not count, and tolerances need extra length.',
  },
  'mechanical/R-8107': {
    figure: 'con-precast-connection', title: 'Beam with a connection (red), and its moments in sidesway',
    labels: { w: 'w', x: 'x', lcr: 'l_cr', M1: 'M_R1', M2: 'M_R2' },
    caption: 'The dark ends of the beam yield. Away from them the moment is small, which is a good place for a joint.',
  },
  'mechanical/R-8203': {
    figure: 'con-facade-panel', title: 'Facade panel with its fixings, from the side and from the front',
    labels: { hp: 'h_p', y2: 'y_2', t: 't', e: 'e', Gk: 'G_k', Wk: 'W_k', V1: 'V_1', H2: 'H_2', sb: 's_b', bp: 'b_p' },
    caption: 'Left: the panel hangs in front of the floor on two bearings and is held at the top. Right: the panel from the front with a window.',
  },
  'mechanical/R-8204': {
    figure: 'con-sandwich-ties', title: 'Sandwich panel with its ties, and one bent tie',
    labels: { to: 't_o', ti: 't_i', G: 'G', W: 'W', hr: 'h_r', s: 's', V: 'V_t', d: 'd' },
    caption: 'The outer layer hangs on the ties beside the inner layer. The ties bend, and those at the top are pulled.',
  },
  'mechanical/R-8205': {
    figure: 'con-wall-floor-joint', title: 'Wall on a floor joint, and the joint between two floor units',
    labels: { N: 'N_Ed', h: 'h', q: 'q_Ed', be: 'b_e', v: 'v_Ed' },
    caption: 'The wall load goes through the filled joint. The key between the floor units shares the load with the next unit.',
  },
  'mechanical/R-8206': {
    figure: 'con-panel-beam', title: 'Panel on two walls, and its section',
    labels: { l: 'l_0', g: 'g_k', f: 'f', b: 'b', h: 'h', h0: 'h_0', As: 'A_s' },
    caption: 'The panel spans between two walls. The dashed line shows the sag, which grows with time.',
  },
  'mechanical/R-8301': {
    figure: 'con-mould-lift', title: 'Panel that is lifted out of its mould',
    labels: { G: 'G', qs: 'q_s', be: 'β', Fs: 'F_s', Fv: 'F_v' },
    caption: 'The mould sucks at the panel while the slings pull it up.',
  },
  'mechanical/R-8302': {
    figure: 'con-lift-points', title: 'Member on two slings with its moments',
    labels: { l: 'l', a: 'a', Fv: 'F_v', Ma: 'M_a', Mf: 'M_f' },
    caption: 'At the best place the moment over the slings is as large as the one in the middle.',
  },
  'mechanical/R-8303': {
    figure: 'con-handling-stress', title: 'Stresses of a panel that bends while it hangs',
    labels: { Mk: 'M_k', st: 'σ_t', sb: 'σ_b', Np: 'N_p', ep: 'e_p' },
    caption: 'The top is pressed and the bottom is pulled. The pull must stay below the strength of the young concrete.',
  },
  'mechanical/R-8304': {
    figure: 'con-wall-brace', title: 'Precast wall panel with a brace',
    labels: { H: 'H', hb: 'h_b', w: 'w_k', G: 'G', N: 'N', a: 'α', Rf: 'R_f' },
    caption: 'The wind can come from both sides, so the brace is pushed or pulled. Its upper end should sit at two thirds of the height or higher.',
  },
  'mechanical/R-8401': {
    figure: 'con-fire-column', title: 'Column with fire on all sides',
    labels: { b: 'b', h: 'h', a: 'a', As: 'A_s', l0: 'l_0', N: 'N_Ed' },
    caption: 'The axis distance a goes from the face to the centre of a bar. It keeps the bars cool.',
  },
  'mechanical/R-8404': {
    figure: 'con-hot-factors', title: 'Strength that is left over temperature',
    labels: { kc: 'k_c', ks: 'k_s', th: 'θ_c' },
    caption: 'Example with siliceous aggregate and hot-rolled bars. The bars keep their strength up to 400 °C and then lose it fast.',
  },
  'mechanical/R-8405': {
    figure: 'con-hot-heat', title: 'Specific heat of concrete over temperature',
    labels: { cp: 'c_p', u: 'u', th: 'θ' },
    caption: 'The water in the concrete boils between 100 and 200 °C. This takes a lot of heat and slows the warming.',
  },
  'mechanical/R-8406': {
    figure: 'con-isotherm', title: 'Beam section with the line of 500 °C',
    labels: { b: 'b', bf: 'b_fi', d: 'd', a5: 'a_500', As: 'A_s', x: 'x' },
    caption: 'Only the concrete inside the dashed line counts. The bars count wherever they are, with the strength at their own temperature.',
  },
  'mechanical/R-8407': {
    figure: 'con-fire-zones', title: 'Zones between two hot sides, with the temperature',
    labels: { b: 'b', az: 'a_z', br: 'b_r', t1: 'θ_1', tn: 'θ_3', tM: 'θ_M' },
    caption: 'The red line falls from the hot faces to the middle. The coloured strips are damaged and do not count.',
  },
  'mechanical/R-8409': {
    figure: 'con-fire-moments', title: 'Beam in a fire with the moments that it can carry',
    labels: { w: 'w_fi', M1: 'M_R1', M2: 'M_R2', Ms: 'M_Rs', l: 'l', d: 'd', t: 'θ' },
    caption: 'Fire weakens the bars at the bottom. The bars over the supports, drawn in red, stay cooler and take more of the load.',
  },
  'mechanical/R-8410': {
    figure: 'con-fire-shear', title: 'Beam with fire at three sides',
    labels: { b: 'b_fi', d: 'd', P: 'θ_P', V: 'V_fi' },
    caption: 'Only the cooler inner part counts. The temperature of the links is read at the red points.',
  },
  'mechanical/R-8413': {
    figure: 'con-spalling', title: 'Beam where the fire has blown the cover off one bar',
    labels: { b: 'b', d: 'd', a: 'a', ts: 'θ_s', t1: 'θ_1' },
    caption: 'The bare bar gets hot and weak. The other bars must then carry its share.',
  },
  'mechanical/R-8501': {
    figure: 'con-enlarged-beam', title: 'Old beam with a new layer below',
    labels: { b: 'b', h1: 'h_01', h0: 'h_0', A2: 'A_s2', A0: 'A_s0', As: 'A_s' },
    caption: 'The old concrete is on top. The new layer below holds the new bars.',
  },
  'mechanical/R-8502': {
    figure: 'con-jacketed-beam', title: 'Old beam with a new layer below, and with a jacket',
    labels: { b: 'b', b1: 'b_1', h1: 'h_01', h0: 'h_0', Ac: 'A_c' },
    caption: 'The light red concrete is new. In the jacket new stirrups go around the old beam and are anchored at the top.',
  },
  'mechanical/R-8503': {
    figure: 'con-jacketed-column', title: 'Old column inside a new layer',
    labels: { b: 'b', b0: 'b_0', h: 'h', h1: 'h_1', a: 'a_s', a0: 'a_s0' },
    caption: 'The old column stands inside a new ring of concrete, bars and stirrups.',
  },
  'mechanical/R-8504': {
    figure: 'con-replaced-zone', title: 'Section with new concrete at the top, and its stresses',
    labels: { b: 'b', h: 'h', hn: 'h_n', x: 'x_n', fc: 'f_c', f0: 'f_c0', As: 'A_s0' },
    caption: 'The new concrete works with its own strength. Below it, the old concrete counts down to the depth of the block.',
  },
  'mechanical/R-8505': {
    figure: 'con-angle-column', title: 'Column with steel angles on its corners',
    labels: { b: 'b', h: 'h', As: 'A_s0', Aa: 'A_a', N: 'N', l0: 'l_0' },
    caption: 'A_s0 and A_a count the bars and angles of one side. The battens tie the angles together and hold the concrete.',
  },
  'mechanical/R-8506': {
    figure: 'con-prop-beam', title: 'Beam with a new prop, and its moments',
    labels: { l: 'l_0', a: 'a', P: 'R', k: 'k', Ms: 'M_s', Mp: 'M_p' },
    caption: 'The prop splits the span. The moment in the span falls, but over the prop the top face may be pulled.',
  },
  'mechanical/R-8507': {
    figure: 'con-rope-mesh', title: 'Beam with wire ropes in a layer of mortar',
    labels: { b: 'b', h: 'h', Ar: 'A_rw', Av: 'A_rwv', s: 's_rw', hr: 'h_rw', As: 'A_s0' },
    caption: 'The ropes along the beam lie under it. The links run up the sides, and the mortar covers all of them.',
  },
  'mechanical/R-8508': {
    figure: 'con-glued-bar', title: 'Bars glued into old concrete',
    labels: { N: 'N_t', ld: 'l_d', s1: 's_1', s2: 's_2', d: 'd', f: 'f_bd' },
    caption: 'The adhesive in the hole passes the force of the bar to the old concrete.',
  },
  'mechanical/R-8601': {
    figure: 'con-glued-plate', title: 'Beam with a steel plate glued below',
    labels: { b: 'b', h0: 'h_0', h: 'h', x: 'x', A0: 'A_s0', tp: 't_sp', bp: 'b_sp' },
    caption: 'The plate works together with the old bars. The shaded part of the concrete is pressed.',
  },
  'mechanical/R-8602': {
    figure: 'con-external-tendon', title: 'Beam with a tendon below it',
    labels: { b: 'b', h: 'h_p', h0: 'h_0', x: 'x', Ap: 'A_p', As: 'A_s0', a: 'α' },
    caption: 'The red dots are the tendons outside the beam. They pull at the depth h_p, deeper than the old bars.',
  },
  'mechanical/R-8603': {
    figure: 'con-strut-column', title: 'Column with bent struts that are pulled straight',
    labels: { N: 'N', N1: 'N_1', L: 'L', dH: 'Δ H', b: 'b', h: 'h', Ap: 'A_p' },
    caption: 'The bent struts are longer than the straight way. Pulled straight, they press against floor and ceiling.',
  },
  'mechanical/R-8604': {
    figure: 'con-fibre-strips', title: 'Beam with strips glued to its sides',
    labels: { V: 'V', bf: 'b_sp', sf: 's_sp', hf: 'h_sp' },
    caption: 'The steel strips cross the slanted crack and hold it together, like stirrups on the outside.',
  },
  'mechanical/R-8605': {
    figure: 'con-plate-column', title: 'Column with a steel plate on its tension side',
    labels: { N: 'N', e: 'e', ei: 'e_i', x: 'x', h0: 'h_0', h: 'h', As: 'A_s0', Asp: 'A_sp' },
    caption: 'The force acts far outside the middle. The bars and the plate on the right are pulled together.',
  },
  'mechanical/R-8606': {
    figure: 'con-fibre-beam', title: 'Beam with a fibre sheet glued below',
    labels: { lc: 'l_c', Af: 'A_f', h: 'h', A0: 'A_s0' },
    caption: 'The sheet runs on by the length l_c past the section where it is fully used.',
  },
  'mechanical/R-8607': {
    figure: 'con-fibre-strips', title: 'Beam with upright fibre strips',
    labels: { V: 'V', bf: 'b_f', sf: 's_f', hf: 'h_f' },
    caption: 'The strips cross the shear crack like stirrups.',
  },
  'mechanical/R-8608': {
    figure: 'con-wrapped-column', title: 'Column with fibre sheets around it',
    labels: { b: 'b', h: 'h', r: 'r', s: 'σ_l', bf: 'b_f', sf: 's_f', N: 'N' },
    caption: 'The sheet presses on the concrete when the concrete wants to spread. In a rectangle only the darker part is held well.',
  },
  'mechanical/R-8609': {
    figure: 'con-tensioned-plate', title: 'Beam with a tensioned carbon fibre plate',
    labels: { l: 'l', sc: 'σ_con', M: 'M', b: 'b', h: 'h', bf: 'b_f', As: 'A_s0' },
    caption: 'The plate is stretched and clamped at both ends, so it works before the new load comes.',
  },
  'mechanical/R-8610': {
    figure: 'con-wire-wrap', title: 'Column with wire wound around it',
    labels: { s: 's_s', b: 'b', h: 'h', r: 'r', A: 'A_cor', d: 'd_w' },
    caption: 'The wire runs over an extra bar at each rounded corner. It holds the concrete inside like close stirrups.',
  },
  'mechanical/R-8702': {
    figure: 'con-old-storey', title: 'Storey of a frame that is pushed sideways',
    labels: { Ve: 'V_e', Hn: 'H_n', N: 'N', Vc: 'V_cy', Vm: 'V_my', h: 'h' },
    caption: 'The columns and the infill wall push back together. The wall counts with 0.7 of its strength.',
  },
  'mechanical/R-8703': {
    figure: 'con-steel-cage', title: 'Column with angles and battens, in section and from the side',
    labels: { b: 'b', h: 'h', c: 'c', t: 't', s: 's', bv: 'b_v', Aa: 'A_1' },
    caption: 'The angles work as extra bars along the column. The battens between them work as stirrups.',
  },
  'mechanical/R-8705': {
    figure: 'con-old-column', title: 'Old column with a short lap and few links',
    labels: { N: 'N', V: 'V_E', LV: 'L_V', lo: 'l_o', sh: 's_h' },
    caption: 'A short lap at the foot and links far apart lower the rotation that an old column can take.',
  },
  'mechanical/R-8706': {
    figure: 'con-jackets', title: 'Beam with sheet strips, and its section',
    labels: { wf: 'w_f', sf: 's_f', bw: 'b_w', d: 'd', R: 'R' },
    caption: 'The strips work like extra links. Round corners keep them from tearing.',
  },
  'mechanical/R-9001': {
    figure: 'con-silo-wall', title: 'Half of a round silo wall in plan',
    labels: { p: 'p_h', d: 'd_n', t: 't', N: 'N_k' },
    caption: 'The goods press outward all around. The two cut walls together hold the push on the diameter.',
  },
  'mechanical/R-9002': {
    figure: 'con-cone-hopper', title: 'Cone hopper below a silo',
    labels: { d2: 'd_2', d1: 'd_1', a: 'α', p: 'p_v2', Nm: 'N_m', h: 'h_h' },
    caption: 'The hopper hangs from its upper edge. It carries the goods inside and the pressure from above.',
  },
  'mechanical/R-9003': {
    figure: 'con-pyramid-hopper', title: 'Rectangular silo with a pyramid hopper, and its plan',
    labels: { an: 'a_n', anh: 'a_nh', al: 'α_a', pv: 'p_v', N: 'N_inca', S: 'S_a', bnh: 'b_nh' },
    caption: 'The sloping plates are pulled down their slope. They also hold each other together sideways.',
  },
  'mechanical/R-9004': {
    figure: 'con-silo', title: 'Deep silo with the pressures of the goods',
    labels: { d: 'd_n', h: 'h_n', s: 's', ph: 'p_h', pv: 'p_v', pf: 'p_f' },
    caption: 'Friction on the wall carries part of the goods, so the pressure hardly grows further down.',
  },
  'mechanical/R-9005': {
    figure: 'con-side-channel', title: 'Plan of the silo with the flow channel at its side',
    labels: { d: 'd_n', rc: 'r_c', ec: 'e_c', th: 'θ_c', pf: 'p_hf', pc: 'p_hc', pa: 'p_ha' },
    caption: 'Inside the channel (blue) the goods push less. Just beside it (red) they push harder than anywhere else.',
  },
  'mechanical/R-9006': {
    figure: 'con-hot-silo-wall', title: 'Temperature in the goods and in the wall',
    labels: { Ts: 'T_s', Ta: 'T_a', h1: 'h_1', h: 'h', dT: 'T_D' },
    caption: 'The heat flows outwards. The temperature falls through the wall, so the cold side is pulled.',
  },
  'mechanical/R-9007': {
    figure: 'con-silo-wall', title: 'Half of the silo in plan with its hoop force',
    labels: { p: 'p_h', d: 'd_n', t: 't', N: 'N_k' },
    caption: 'The two cut walls together hold the push of the goods on the diameter. The tendons press the wall together before.',
  },
  'mechanical/R-9008': {
    figure: 'con-star-cell', title: 'Four silos with the star-shaped cell, and one arc of its wall',
    labels: { p: 'p_h', d: 'd_n', th: 'θ', A: 'M_A', B: 'M_B', C: 'M_C' },
    caption: 'The goods in the star-shaped cell press the arcs against their curve. The largest moments are at the middle A and at the joint B.',
  },
  'mechanical/R-9101': {
    figure: 'con-round-tank', title: 'Wall of a round tank with hoop pull and moment',
    labels: { r: 'r', H: 'H', t: 't', N: 'N', Mb: 'M_b', Mo: 'M_o' },
    caption: 'Blue: hoop pull. Red: vertical moment. A fixed base keeps the wall from moving out, so the hoop pull falls to zero there.',
  },
  'mechanical/R-9102': {
    figure: 'con-flat-tank-wall', title: 'Tank wall fixed at the base and both sides',
    labels: { L: 'L', H: 'H', Ms: 'M_s', Mh: 'M_h', Mv: 'M_v', Mb: 'M_b', qb: 'q_b' },
    caption: 'The circles show where the moments act. The pressure grows from the top to the base.',
  },
  'mechanical/R-9103': {
    figure: 'con-warm-wall', title: 'Tank wall that is warm inside and cold outside',
    labels: { Tm: 'T_m', Ta: 'T_a', h: 'h', N: 'N_θ', le: 'l_e' },
    caption: 'The cold side is pulled. Near the free top of a round wall the wall moves out, and a hoop pull appears there.',
  },
  'mechanical/R-9104': {
    figure: 'con-ring-tendons', title: 'Wall of a round tank with ring tendons',
    labels: { r: 'r', H: 'H', Tb: 'T_b', Tt: 'T_t' },
    caption: 'The tendons stand closer near the base, because the water presses harder there.',
  },
  'mechanical/R-9106': {
    figure: 'con-tank-crack', title: 'Tank wall with water and a crack',
    labels: { hD: 'h_D', h: 'h', w: 'w_k', x: 'x' },
    caption: 'If the pressed zone x is thick enough, the crack does not go through the wall and no water passes.',
  },
  'mechanical/R-9107': {
    figure: 'con-restrained-wall', title: 'Wall on an old base with cracks, and its section',
    labels: { w: 'w_k', sr: 's_r', h: 'h', s: 's', c: 'c', ph: 'φ' },
    caption: 'The new wall wants to shorten, but the old base holds it. The bars split the shortening into many narrow cracks.',
  },
  'mechanical/R-9110': {
    figure: 'con-pool-waves', title: 'Pool that shakes sideways',
    labels: { L: 'L', h: 'h', d: 'd', W0: 'W_0/W', W1: 'W_1/W', k0: 'k_0' },
    caption: 'The lower part of the water moves with the pool. The upper part sloshes as if it hung on springs.',
  },
  'mechanical/R-9201': {
    figure: 'con-tower-section', title: 'Ring section with an opening, and its strains',
    labels: { r2: 'r_2', t: 't', th: 'θ_h', x: 'x', ec: 'ε_c', es: 'ε_s', M: 'M' },
    caption: 'The upper side is pressed, the lower side is pulled. The opening takes away concrete where it is needed most.',
  },
  'mechanical/R-9202': {
    figure: 'con-tower-lean', title: 'Tower shaft that leans to one side',
    labels: { Gt: 'G_t', u: 'u', w2: 'w_2', w1: 'w_1', H: 'H', d1: 'd_1' },
    caption: 'Wind, sun and settlement push the shaft aside. Its weight then bends it further.',
  },
  'mechanical/R-9205': {
    figure: 'con-tower-gusts', title: 'Tower in gusty wind',
    labels: { w1: 'w_1', w2: 'w_2', Yd: 'Y_d', H: 'H', d1: 'd_1', T: 'T' },
    caption: 'The dashed line shows how the tower swings. The top moves most.',
  },
  'mechanical/R-9301': {
    figure: 'con-dome', title: 'Section of a concrete dome with a ring beam',
    labels: { f: 'f', ra: 'r_a', t: 't', n: 'n_h', m: 'm_a', g: 'g', a: 'φ_a' },
    caption: 'The dome is mostly pressed. At its edge it pushes outward and bends over a short length.',
  },
  'mechanical/R-9302': {
    figure: 'con-dome-load', title: 'Dome with a load near its top, and how it bends',
    labels: { Fn: 'F_n', rF: 'r_F', r: 'r', ra: 'r_a', t: 't', w: 'w' },
    caption: 'The shell sinks only near the load. A little further away it hardly feels it.',
  },
  'mechanical/R-9303': {
    figure: 'con-ribbed-shell', title: 'Dome with a dent, and a shell with ribs in section',
    labels: { q: 'q_n', r: 'r_s', t: 't', br: 'b_r', hr: 'h_r', l: 'l_1' },
    caption: 'Left: a thin shell can suddenly dent under its load. Right: ribs make the shell stiff with little concrete.',
  },
  'mechanical/R-9304': {
    figure: 'con-ring-columns', title: 'Ring beam on columns, in plan and from the side',
    labels: { r: 'r_a', p: 'p_L', a: 'θ_x', V: 'V' },
    caption: 'Between two columns the beam is curved, so the load also twists it. The angle starts in the middle of a span.',
  },
  'mechanical/R-9305': {
    figure: 'con-shallow-shell', title: 'Shell with two curvatures on four edge arches',
    labels: { q: 'q_z', a: 'a', b: 'b', fa: 'f_a', n1: 'n_1', v: 'v_ct' },
    caption: 'The middle of the shell is pushed in both directions. Near the corners it is sheared.',
  },
  'mechanical/R-9306': {
    figure: 'con-barrel', title: 'Barrel shell with edge beams, in section and from the side',
    labels: { B: 'B', f: 'f', he: 'h_e', t: 't', l: 'l', q: 'q', T: 'T' },
    caption: 'The whole section bends like one beam. The top is pushed, and the edge beams are pulled.',
  },
  'mechanical/R-9307': {
    figure: 'con-shell-edge', title: 'Shell on edge beams and columns',
    labels: { Te: 'T_e', Ti: 'T_i', t: 't', A: 'A', H: 'H', n: 'n_max' },
    caption: 'A warm shell wants to grow outwards (dashed). The edge beam and the columns hold it.',
  },
  'mechanical/R-9308': {
    figure: 'con-hypar', title: 'Hypar unit with one raised corner',
    labels: { q: 'q', a: 'a', b: 'b', f: 'f', Na: 'N_a', Nb: 'N_b' },
    caption: 'All lines along the edges are straight. The blue diagonal is an arch and is pushed. The red one hangs like a rope and is pulled with the same force.',
  },
  'mechanical/R-9401': {
    figure: 'con-lift-slab', title: 'Columns with parked slabs and one slab that is lifted',
    labels: { Hc: 'H_c', Hj: 'H_j', Hl: 'H_l', G0i: 'G_0i', G01: 'G_01', G0: 'G_0' },
    caption: 'The slabs tie the columns to each other, so all columns buckle together.',
  },
  'mechanical/R-9402': {
    figure: 'con-box-frame', title: 'Closed box in the ground with its pressures and moments',
    labels: { L: 'L', H: 'H', qt: 'q_t', p1: 'p_1', p2: 'p_2', q3: 'q_3', M1: 'M_1', M2: 'M_2', M3: 'M_3', M4: 'M_4' },
    caption: 'L and H run between the middle planes of the slabs and walls. The corners are pulled on the outside, the middle of the slabs on the inside.',
  },
  'mechanical/R-9403': {
    figure: 'con-pipe-rack', title: 'Beam of a pipe rack, and its section with a slanted pressed zone',
    labels: { l0: 'l_0', qv: 'q_v', qh: 'q_h', b: 'b', h: 'h' },
    caption: 'The pipes press down and rub sideways. The beam bends in two directions and is pressed at one corner.',
  },
  'mechanical/R-9404': {
    figure: 'con-pole', title: 'Pole that carries a lamp, and its section at the ground',
    labels: { Fw: 'F_w', wk: 'w_k', Gt: 'G_t', H: 'H', d1: 'd_1', t: 't' },
    caption: 'Wind bends the pole. The largest moment acts at the ground.',
  },
  'mechanical/R-9405': {
    figure: 'con-parapet', title: 'Parapet at the edge of a roof',
    labels: { wk: 'w_k', FE: 'F_E', Gc: 'G_c', qr: 'q_r', h: 'h', t: 't' },
    caption: 'Wind, people and earthquakes push the parapet to either side. Its bars run down into the roof.',
  },
  'mechanical/R-9501': {
    figure: 'con-drift-limit', title: 'Building that leans under side loads',
    labels: { H: 'H', h: 'h', d: 'Δ u' },
    caption: 'The drift is the sideways movement of one storey against the storey below it.',
  },
  'mechanical/R-9502': {
    figure: 'con-tall-weight', title: 'Weight that pushes a swaying building further',
    labels: { G: 'G', q: 'q', u: 'u', H: 'H', EJ: 'EJ_d' },
    caption: 'The building sways by u. Its weight then acts off the middle and bends it further.',
  },
  'mechanical/R-9503': {
    figure: 'con-soft-storey', title: 'Frame with a tall soft storey',
    labels: { Vi: 'V_i', V1: 'V_1', di: 'Δ_i', d1: 'Δ_1', hi: 'h_i', h1: 'h_1' },
    caption: 'The tall lowest storey is softer than the one above, so most of the movement gathers there.',
  },
  'mechanical/R-9504': {
    figure: 'con-weak-storey', title: 'Storey that yields at the ends of its columns',
    labels: { Mt: 'M_t', Mb: 'M_b', Hn: 'H_n', Qi: 'Q_i', Q1: 'Q_1', Qw: 'Q_w' },
    caption: 'The columns yield where the circles are. The wall beside them adds its own shear strength.',
  },
  'mechanical/R-9505': {
    figure: 'con-tower-twist', title: 'Floor that moves and twists',
    labels: { d1: 'δ_1', d2: 'δ_2', B: 'B', ph: 'φ' },
    caption: 'The dashed outline is the floor at rest. One edge moves further because the floor also turns.',
  },
  'mechanical/R-9507': {
    figure: 'con-top-sway', title: 'Tall building that sways in the wind',
    labels: { ax: 'a_x', ay: 'a_y', H: 'H' },
    caption: 'The building swings along the wind and across it. The largest acceleration is at the top.',
  },
  'mechanical/R-9508': {
    figure: 'con-tower-base', title: 'Tower on its base with the pressure below',
    labels: { H: 'H', Bb: 'B_b', B: 'B', M: 'M', N: 'N', pm: 'p_max', Bc: 'B_c' },
    caption: 'Side loads shift the pressure to one edge. Outside of B_c the base has no pressure.',
  },
  'mechanical/R-9510': {
    figure: 'con-storey-shortening', title: 'Column and core wall of a tall building',
    labels: { p: 'p_c', d1: 'δ_1', d2: 'δ_2', lb: 'l_b', hs: 'h_s' },
    caption: 'The column is pressed harder than the wall and gets shorter. The floors between them slope.',
  },
  'mechanical/R-9601': {
    figure: 'con-performance', title: 'Load and sway of a building with the performance levels',
    labels: { V: 'V', n: 'n' },
    caption: 'At level 1 nothing yields. At levels 3 to 5 more and more members yield, but the key members must keep their strength.',
  },
  'mechanical/R-9603': {
    figure: 'con-hinge-column', title: 'Column pushed sideways, with its plastic hinge',
    labels: { LV: 'L_V', Lpl: 'L_pl', th: 'θ_u' },
    caption: 'Most of the rotation comes from the short dark zone at the foot.',
  },
  'mechanical/R-9605': {
    figure: 'con-moment-rotation', title: 'Moment over rotation of a member',
    labels: { M: 'M_y', y: 'θ_y', d: 'θ_SD', u: 'θ_u', K: 'K_e' },
    caption: 'The member bends like a spring, then the bars yield and it turns at the same moment until it fails.',
  },
  'mechanical/R-9701': {
    figure: 'con-formwork-ties', title: 'Wall formwork with joists, walers and ties',
    labels: { p: 'p', t: 't', F: 'F', l1: 'l_1', l2: 'l_2', l3: 'l_3' },
    caption: 'The panel leans on the joists, the joists on the walers. The red ties hold the walers.',
  },
  'mechanical/R-9702': {
    figure: 'con-shoring-post', title: 'Posts with a head and with a coupler',
    labels: { N: 'N', e: 'e_0', l0: 'l_0', D: 'D' },
    caption: 'Left: the adjustable head loads the post in its centre. Right: the coupler hangs the load beside the post.',
  },
  'mechanical/R-9703': {
    figure: 'con-tower-tips', title: 'Shoring tower with the loads that try to tip it',
    labels: { Q: 'Q_3', W: 'F_w', G: 'G_1', z: 'z_w', H: 'H', B: 'B' },
    caption: 'The tower would turn about the red point. Its weight, with half the width as its arm, holds it down.',
  },
  'mechanical/R-9704': {
    figure: 'con-shored-floors', title: 'Fresh floor on two levels of shores',
    labels: { g: 'g', gf: 'g_f', qw: 'q_w', m: 'm', k: 'k_max' },
    caption: 'The fresh floor in light red cannot carry yet. The shores pass its weight on to the floors below.',
  },
  'mechanical/R-9705': {
    figure: 'con-age-steps', title: 'Temperature of young concrete in steps, and its strength',
    labels: { T1: 'T_1', t1: 't_1', T2: 'T_2', t2: 't_2', fc: 'f_cmt', tT: 't_T' },
    caption: 'Left: the temperature in each period. Right: the strength at the age that counts at 20 °C.',
  },
  'mechanical/R-9802': {
    figure: 'con-core-batch', title: 'Core from a wall, and the spread of the core strengths',
    labels: { n: 'n', fm: 'f_m', f1: 'f_e1', f2: 'f_e2', Df: 'Δ_f' },
    caption: 'Left: a core from the member. Right: the strengths scatter about their mean. The value that counts lies between the two limits.',
  },
  'mechanical/R-9803': {
    figure: 'con-core-batch', title: 'Test at a member, and the spread of the strengths',
    labels: { n: 'n', fm: 'm_x', f1: 'x_u', f2: 'x_l', Df: 'Δ_x' },
    caption: 'Left: a place that was tested. Right: the strengths scatter about their mean. The 5 % value lies between the two limits.',
  },
  'mechanical/R-9804': {
    figure: 'con-load-test', title: 'Beam under test with weights, dial gauges and a crack',
    labels: { Qs: 'Q_s', vl: 'v_l', vm: 'v_m', vr: 'v_r', w: 'w_s', qg: 'q_g' },
    caption: 'The gauges at the supports show how far the supports sink. Take this away from the middle gauge to get the bending of the beam itself.',
  },
  'mechanical/S-1001': {
    figure: 'settling-droplet', title: 'Forces on a falling droplet',
    labels: { d: 'd', w: 'w' },
    caption: 'The droplet speeds up until drag and buoyancy balance its weight. From then on it falls with the steady velocity w. A particle lighter than the fluid rises in the same way.',
  },
  'mechanical/S-1003': {
    figure: 'vertical-separator', title: 'Gas velocity below a mesh pad',
    labels: { v: 'v_max' },
    caption: 'Above v_max the gas tears the liquid out of the pad and carries droplets to the outlet. The velocity counts over the free cross-section of the vessel.',
  },
  'mechanical/S-1005': {
    figure: 'settling-droplet', title: 'Droplet that just hangs in the gas',
    labels: { d: 'd_c', v: 'v_g' },
    caption: 'The gas flows upwards as fast as this droplet falls, so it stays where it is. Larger droplets drop out, smaller ones leave with the gas.',
  },
  'mechanical/S-1006': {
    figure: 'gas-drum', title: 'Droplets of many sizes',
    labels: { d: 'd_c' },
    caption: 'A droplet of the cut size just reaches the liquid before the outlet. Larger ones are all caught, of the smaller ones only those that start low enough.',
  },
  'mechanical/S-1007': {
    figure: 'settling-suspension', title: 'Settling suspension',
    labels: { w: 'w_h', C: 'C' },
    caption: 'All particles sink together with a sharp interface to the clear liquid above. The liquid they push aside flows up between them and slows them down.',
  },
  'mechanical/S-1101': {
    figure: 'surge-drum', title: 'Liquid in a separator',
    labels: { Qin: 'Q_l', V: 'V_1' },
    caption: 'The liquid fills part of the vessel. It must stay long enough for gas bubbles to rise out of it, or for a second liquid to separate.',
  },
  'mechanical/S-1102': {
    figure: 'level-settings', title: 'Levels in a vessel',
    labels: { h1: 'h_1', h2: 'h_2', hn: 'h_n', h3: 'h_3', h4: 'h_4', D: 'D', Q: 'Q_l' },
    caption: 'Each step must give enough time at the largest flow, and it must be high enough for the instruments.',
  },
  'mechanical/S-1103': {
    figure: 'vessel-level', title: 'Vessel with its liquid',
    labels: { D: 'D', Lt: 'L' },
    caption: 'The volume between the tangent lines counts; the heads are a reserve. Drawn upright; the numbers hold for a horizontal vessel as well.',
  },
  'mechanical/S-1104': {
    figure: 'vessel-level', title: 'Vessel with dished heads',
    labels: { D: 'D', Lt: 'L' },
    caption: 'The higher the pressure, the more a slender vessel pays, because the wall gets thicker with the diameter.',
  },
  'mechanical/S-1105': {
    figure: 'vessel-level', title: 'Vessel with dished heads',
    labels: { D: 'D', Lt: 'L' },
    caption: 'A long slender vessel has thin walls but much shell, a short one thick walls and heavy heads. The least mass lies in between.',
  },
  'mechanical/S-1106': {
    figure: 'surge-drum', title: 'Vessel after an upset',
    labels: { Qin: 'Q_in', Qout: 'Q_out', V: 'V' },
    caption: 'When one flow stops, the other fills or empties the vessel. The volume up to the limit gives the time that is left.',
  },
  'mechanical/S-1201': {
    figure: 'vertical-separator', title: 'Inlet nozzle of a separator',
    labels: { dn: 'd_min', v: 'v_max' },
    caption: 'A fast jet from the inlet breaks the liquid into fine droplets, which are hard to separate. The limit on the momentum keeps the nozzle large enough.',
  },
  'mechanical/S-1202': {
    figure: 'vertical-separator', title: 'Inlet of a separator',
    labels: { dn: 'd_n' },
    caption: 'The feed carries its momentum into the vessel. The better the inlet device takes it up, the smaller the nozzle may be.',
  },
  'mechanical/S-1206': {
    figure: 'water-boot', title: 'Drum with a water boot',
    labels: { D: 'D', Db: 'D_b', hw: 'h_w', w: 'w', v: 'v_w', Q: 'Q_w' },
    caption: 'The water sinks through the boot to the drain. Oil droplets rise against it only if the boot is wide enough.',
  },
  'mechanical/S-2001': {
    figure: 'vertical-separator', title: 'Vertical separator',
    labels: { D: 'D_min', v: 'v_max' },
    caption: 'The gas rises to the outlet, the liquid falls to the bottom. The diameter must keep the gas slow enough for the droplets to fall or to be caught in the mesh pad.',
  },
  'mechanical/S-2002': {
    figure: 'separator-heights', title: 'Parts of the height',
    labels: { h1: 'h_1', Hh: 'H_h', Hs: 'H_s', Hi: 'H_i', Hd: 'H_d', Hm: 'H_m', H: 'H', D: 'D', dn: 'd_n' },
    caption: 'From the bottom: low level, liquid for the control, clearance to the inlet, room for droplets to fall and the mist eliminator.',
  },
  'mechanical/S-2101': {
    figure: 'gas-drum', title: 'Path of a droplet in a horizontal separator',
    labels: { D: 'D', h: 'h_l', L: 'L_s', v: 'v_g', w: 'w', d: 'd' },
    caption: 'The gas carries the droplet along while it falls. It is caught if it reaches the liquid before the gas reaches the outlet.',
  },
  'mechanical/S-2102': {
    figure: 'vessel-level', title: 'Gas and liquid in a horizontal vessel',
    labels: { D: 'D', Lt: 'L', hz: 'h' },
    caption: 'The liquid takes the segment below the level h, the gas the rest of the circle. Near the middle the area changes fastest with the level.',
  },
  'mechanical/S-2104': {
    figure: 'double-barrel', title: 'Separator with two barrels',
    labels: { Du: 'D_u', Dl: 'D_l', L: 'L', Qg: 'Q_g', Ql: 'Q_l', w: 'w' },
    caption: 'Droplets fall through the gas in the upper barrel. The liquid drains at once into the lower barrel, away from the fast gas.',
  },
  'mechanical/S-2105': {
    figure: 'gas-drum', title: 'Gas over a flowing liquid',
    labels: { v: 'v_g' },
    caption: 'Fast gas makes waves on the liquid and tears droplets off their crests. These droplets were already separated once.',
  },
  'mechanical/S-2201': {
    figure: 'vertical-separator', title: 'Mist eliminator in a separator',
    labels: { v: 'v_d' },
    caption: 'The gas must be fast enough to throw the droplets against the wires or vanes, but not so fast that it tears the liquid off again.',
  },
  'mechanical/S-2202': {
    figure: 'vertical-separator', title: 'Mesh pad in a separator',
    labels: { v: 'v_g' },
    caption: 'The gas flows up through the pad of knitted wire. Droplets hit the wires, run together and fall back against the gas.',
  },
  'mechanical/S-2205': {
    figure: 'gas-coalescer', title: 'Filter coalescer',
    labels: { D: 'D', dc: 'd_c', Q: 'Q_g', va: 'v_a', d: 'd' },
    caption: 'The gas leaves the elements outwards and rises between them. All of it passes the upper end, so there the droplets are most likely to be carried away.',
  },
  'mechanical/S-2301': {
    figure: 'gas-drum', title: 'Droplet in the knock-out drum',
    labels: { D: 'D', h: 'h_l', L: 'L', v: 'v_g', w: 'w', d: 'd' },
    caption: 'The liquid of the relief fills part of the drum. A droplet that starts at the top must reach it before the gas leaves.',
  },
  'mechanical/S-2302': {
    figure: 'vertical-separator', title: 'Drum in front of a compressor',
    labels: { D: 'D', dn: 'd_i' },
    caption: 'The compressor draws the gas in pulses. The drum must hold back the droplets at the highest velocity, not at the mean one.',
  },
  'mechanical/S-2303': {
    figure: 'flash-tank', title: 'Flash drum',
    labels: { W: 'W_f', x: 'x_v', D: 'D_min', v: 'v_max' },
    caption: 'Behind the valve the liquid is hotter than its boiling point at the lower pressure. Part of it turns to vapour, which cools the rest to that point.',
  },
  'mechanical/S-2304': {
    figure: 'flash-tank', title: 'Flash tank with vent',
    labels: { W: 'W', x: 'x_s', D: 'D_t', v: 'v_t', da: 'd_a' },
    caption: 'Boiling water enters at the side and gives off steam. The tank is wide enough for the steam to leave the droplets behind; the vent takes it away.',
  },
  'mechanical/S-2305': {
    figure: 'steam-drum', title: 'Steam drum',
    labels: { D: 'D', hn: 'h_n', h1: 'h_1', W: 'W', A: 'A_g' },
    caption: 'Above the water the steam must stay slow. The water between the normal level and the low trip is the reserve when the feed fails.',
  },
  'mechanical/S-2308': {
    figure: 'reflux-drum', title: 'Reflux drum',
    labels: { D: 'D', L: 'L', Q: 'Q', Qr: 'Q_r', Qd: 'Q_d' },
    caption: 'The drum is half full at its normal level. The liquid keeps pumps and column going while the operator reacts.',
  },
  'mechanical/S-3001': {
    figure: 'settling-droplet', title: 'Droplet in another liquid',
    labels: { d: 'd', w: 'u_d' },
    caption: 'Drawn for a droplet heavier than the liquid around it, such as water in oil. Oil droplets in water rise instead, and all the arrows turn round.',
  },
  'mechanical/S-3002': {
    figure: 'decanter', title: 'Horizontal decanter',
    labels: { D: 'D', L: 'L', u: 'u_d' },
    caption: 'Drawn with the light liquid as droplets in the heavy one. The droplets must reach the interface before the heavy liquid leaves, so the area of the interface sets the size.',
  },
  'mechanical/S-3003': {
    figure: 'upright-decanter', title: 'Upright liquid-liquid separator',
    labels: { D: 'D', hh: 'h_h', hl: 'h_l', wr: 'w_r', wf: 'w_f', Ql: 'Q_l', Qh: 'Q_h' },
    caption: 'Above the feed the light liquid rises, below it the heavy one sinks. Droplets of the other liquid must move faster against the flow.',
  },
  'mechanical/S-3004': {
    figure: 'decanter', title: 'Interface and overflow leg',
    labels: { H1: 'H_1', H3: 'H_i', h1: 'h_1', H2: 'H_o' },
    caption: 'The short column of heavy liquid in the leg balances the taller column of both liquids in the vessel. Raising the leg by a little raises the interface by much more.',
  },
  'mechanical/S-3006': {
    figure: 'plate-pack', title: 'Pack of inclined plates',
    labels: { be: 'β', lp: 'l_p', sp: 's_p', v: 'v_p', w: 'w', Q: 'Q' },
    caption: 'A droplet only has to rise to the plate above. The oil collects there and creeps up to the surface.',
  },
  'mechanical/S-3007': {
    figure: 'oil-basin', title: 'Oil droplet in the basin',
    labels: { L: 'L', H: 'H', Q: 'Q', w: 'w', u: 'v_w' },
    caption: 'A droplet that enters at the bottom must reach the surface before the outlet. The factor F adds length for eddies and uneven flow.',
  },
  'mechanical/S-3008': {
    figure: 'fibre-bed', title: 'Fibre coalescer',
    labels: { L: 'L', Q: 'Q', d: 'd' },
    caption: 'Small droplets touch the fibres, join and leave as large drops that settle quickly.',
  },
  'mechanical/S-3009': {
    figure: 'upright-decanter', title: 'Upright oil treater',
    labels: { D: 'D', hh: 'h_w', hl: 'h_o', wf: 'w' },
    caption: 'The warm oil rises slowly while water droplets sink through it. The oil layer is as high as the retention time asks for.',
  },
  'mechanical/S-3105': {
    figure: 'three-phase-drum', title: 'Oil weir and water weir',
    labels: { Ho: 'H_o', Hw: 'H_wu', Hi: 'H_i', s: 's_o' },
    caption: 'The column of water behind the water weir balances the oil and the water in front of it. A few millimetres at the water weir move the interface much further.',
  },
  'mechanical/S-3106': {
    figure: 'three-phase-drum', title: 'Layers in the separator',
    labels: { L: 'L_e', hl: 'h_l', Hi: 'h_w' },
    caption: 'Each liquid has the volume of its layer over the effective length. Its flow sets how long it stays.',
  },
  'mechanical/X-1001': {
    figure: 'vapor-curve', title: 'Vapour pressure curve',
    labels: { p: 'p_s', t: 't', dp: 'p_t' },
    caption: 'On the curve liquid and vapour are in balance. Its slope p_t tells how much a small change of pressure moves the boiling point.',
  },
  'mechanical/X-1004': {
    figure: 'vapor-curve', title: 'Curve through measured points',
    labels: { p1: 'p_3', t1: 't_3', p2: 'p_1', t2: 't_1', p3: 'p_2', t3: 't_2' },
    caption: 'Two points give the slope, a third one far away gives the bend.',
  },
  'mechanical/X-1203': {
    figure: 'azeotrope-lens', title: 'Liquid and vapour of a real mixture',
    labels: { x: 'x_1', y: 'y_1' },
    caption: 'Activity coefficients above 1 push both curves down. They can touch in the middle.',
  },
  'mechanical/X-1207': {
    figure: 'azeotrope-lens', title: 'The azeotrope as the known point',
    labels: { xa: 'x_1' },
    caption: 'At the azeotrope vapour and liquid agree, so both activity coefficients follow from the pressure alone.',
  },
  'mechanical/X-1213': {
    figure: 'azeotrope-lens', title: 'Azeotrope that boils lowest',
    labels: { xa: 'x_a', ta: 't_a' },
    caption: 'No column at one pressure gets past the azeotrope. With coefficients below 1 the curves bulge upwards and it boils highest.',
  },
  'mechanical/X-1401': {
    figure: 'boiling-lens', title: 'Between bubble and dew point',
    labels: { tb: 't_b', td: 't_d', g: 'Δ t_g' },
    caption: 'Drawn for two components. Between the curves the mixture is part liquid and part vapour.',
  },
  'mechanical/X-1502': {
    figure: 'gas-over-water', title: 'Gas above water',
    labels: { p: 'p_g', P: 'P', t: 't', c: 'c' },
    caption: 'Twice the partial pressure dissolves twice the amount. Warm water holds less.',
  },
  'mechanical/X-2005': {
    figure: 'live-steam-column', title: 'Steam in place of a reboiler',
    labels: { xF: 'x_F', xD: 'x_D', xB: 'x_B', R: 'R', S: 's_F', N: 'N' },
    caption: 'All steam leaves with the bottoms and thins them.',
  },
  'mechanical/X-2012': {
    figure: 'tray-column', title: 'Column with given stages',
    labels: { F: 'x_F', Dd: 'x_D', R: 'R', N: 'N' },
    caption: 'The stages are fixed. Reflux and the share of distillate decide what comes out.',
  },
  'mechanical/X-2101': {
    figure: 'tray-column', title: 'Split between top and bottom',
    labels: { Dd: 'D', N: 'N_min' },
    caption: 'Components lighter than the light key go over the top, those heavier than the heavy key go down.',
  },
  'mechanical/X-2211': {
    figure: 'solvent-swap', title: 'New solvent at constant level',
    labels: { V: 'V', Vn: 'V_n', f0: 'φ_e', dist: 'φ_d', m: 'm_n' },
    caption: 'The old solvent leaves faster than its share when it boils lower.',
  },
  'mechanical/X-2301': {
    figure: 'pressure-swing', title: 'Two columns, two azeotropes',
    labels: { F: 'F', PA: 'P_A', PB: 'P_B', Sh: 'S_h', Sl: 'S_l', xh: 'x_h', xl: 'x_l' },
    caption: 'Drawn with the feed to the lower column. The closer x_h and x_l, the more has to go round.',
  },
  'mechanical/X-2307': {
    figure: 'steam-still', title: 'Distilling with steam',
    labels: { ts: 't_s', P: 'P', po: 'p_o', rs: 'r_s', m: 'm' },
    caption: 'Both liquids press together against the total pressure, so the still boils below the boiling point of each.',
  },
  'mechanical/X-3301': {
    figure: 'sieve-pattern', title: 'Holes in a triangular pattern',
    labels: { p: 'p_u', dh: 'd_h', b: 'b_l', Ap: 'A_p' },
    caption: 'The marked triangle holds half a hole. The open share depends only on the ratio of pitch to hole.',
  },
  'mechanical/X-3302': {
    figure: 'tray-plan', title: 'Tray with one pass',
    labels: { D: 'D', lw: 'l_w', lp: 'l_p', wd: 'w_d', Aa: 'A_a', Ad: 'A_d' },
    caption: 'The liquid enters on the left, crosses the active area and leaves over the weir on the right.',
  },
  'mechanical/X-4202': {
    figure: 'nozzle-cones', title: 'Nozzles above a packing',
    labels: { h: 'h', dc: 'd_c', D: 'D', L: 'L', n: 'n', th: 'θ' },
    caption: 'A larger height widens the circles, but more liquid then hits the wall.',
  },
  'mechanical/X-4208': {
    figure: 'packed-tower', title: 'Bed on its support',
    labels: { D: 'D', H: 'Z', dp: 'Δ p' },
    caption: 'The support carries packing and liquid. The gas carries a part of it, up to lifting the bed.',
  },
  'mechanical/X-5007': {
    figure: 'absorber-stripper', title: 'Solvent going round',
    labels: { G: 'G', y1: 'Y_1', y2: 'Y_2', x1: 'X_1', x2: 'X_2', L: 'L', NA: 'N_A', NS: 'N_S', GS: 'G_S', YS: 'Y_S' },
    caption: 'The lean solvent sets how clean the gas can get, the rich one how much has to go round.',
  },
  'mechanical/X-5102': {
    figure: 'two-films', title: 'Coefficients of both films',
    labels: { yb: 'y_b', yi: 'y_i', kg: 'k_c', kl: 'k_L' },
    caption: 'Each coefficient is the flow over the driving force in its own film.',
  },
  'mechanical/X-5110': {
    figure: 'packed-tower', title: 'Test of a packed column',
    labels: { D: 'D', H: 'Z', ug: 'G', B: 'L', Z1: 'y_1', Z2: 'y_2' },
    caption: 'The contents at both ends and the flows give the height that one transfer unit needs.',
  },
  'mechanical/X-5203': {
    figure: 'two-films', title: 'Reaction in the liquid film',
    labels: { re: 'E', ci: 'c_A', kl: 'k_L', cB: 'c_B', xB: 'x_B', d: 'δ', N: 'N_A' },
    caption: 'The reaction uses up the gas inside the film, so its curve starts steeper and more goes over.',
  },
  'mechanical/X-6001': {
    figure: 'absorber-stripper', title: 'Amine going round',
    labels: { G: 'G', y1: 'y_1', y2: 'y_2', x1: 'α_R', x2: 'α_L', L: 'V_S' },
    caption: 'Each round the amine carries the difference between rich and lean loading.',
  },
  'mechanical/X-6003': {
    figure: 'absorber-stripper', title: 'Heat for the regenerator',
    labels: { L: 'm_S', Q: 'Q', QK: 'Q_K', tR: 't_R', tF: 't_F', R: 'R' },
    caption: 'The reboiler pays for the reaction, for warming the solution and for the steam that leaves at the top.',
  },
  'mechanical/X-6303': {
    figure: 'packed-tower', title: 'Water stripped with air',
    labels: { ug: 'G', B: 'L', Z2: 'c_G' },
    caption: 'Water trickles down, air takes the volatile substance out at the top.',
  },
  'mechanical/X-7101': {
    figure: 'separation-work', title: 'Work hidden in the heat',
    labels: { QR: 'Q_R', TR: 't_R', QC: 'Q_C', TC: 't_C', W: 'W_m' },
    caption: 'Mixing happens by itself, separating costs work. Nearly the same heat leaves the column, but at a lower temperature.',
  },
  'mechanical/X-7301': {
    figure: 'tray-column', title: 'Test at total reflux',
    labels: { Dd: 'x_D', N: 'N_t' },
    caption: 'During the test feed and both products are shut: all vapour comes back as reflux and the column separates best.',
  },
  'mechanical/X-1403': {
    figure: 'equilibrium-drum', title: 'Flash in a drum',
    labels: { F: 'F', V: 'V', L: 'L', t: 't', P: 'P', psi: 'ψ', y: 'y_1', x: 'x_1' },
    caption: 'The light components gather in the vapour, the heavy ones in the liquid.',
  },
  'mechanical/X-1404': {
    figure: 'equilibrium-drum', title: 'Flash behind a valve',
    labels: { F: 'F', tF: 't_F', V: 'V', L: 'L', t: 't', P: 'P', psi: 'ψ', y: 'y_1', x: 'x_1' },
    caption: 'The heat for the vapour comes from the liquid itself, which cools down to the boiling range at the lower pressure.',
  },
  'mechanical/X-1410': {
    figure: 'feed-lines', title: 'Feed lines in the x-y diagram',
    labels: { q: 'q', s: 's_q' },
    caption: 'The line of a boiling feed stands upright, that of saturated vapour is level.',
  },
  'mechanical/X-2001': {
    figure: 'column-flows', title: 'Flows of a column',
    labels: { F: 'F', D: 'D', B: 'B', R: 'R', V1: 'V_1', L1: 'L_1', V2: 'V_2', L2: 'L_2' },
    caption: 'Feed splits into distillate and bottoms. Reflux and boil-up go round inside and do the work of separation.',
  },
  'mechanical/X-2201': {
    figure: 'batch-still', title: 'Still without a column',
    labels: { W0: 'W_0', x0: 'x_0', xW: 'x_W', D: 'D', xD: 'x_D', tau: 'τ' },
    caption: 'Each drop of distillate is richer than the liquid it comes from, and each is poorer than the one before.',
  },
  'mechanical/X-2204': {
    figure: 'batch-still', title: 'Batch column',
    labels: { W0: 'W_0', x0: 'x_0', xW: 'x_W', D: 'D', xD: 'x_A', R: 'R', N: 'N', V: 'V' },
    caption: 'At a constant reflux the first distillate is the purest; the receiver holds the average.',
  },
  'mechanical/X-2205': {
    figure: 'batch-still', title: 'Batch column with rising reflux',
    labels: { W0: 'W_0', x0: 'x_0', xW: 'x_1', D: 'D', xD: 'x_D', R: 'R_1', N: 'N', V: 'V' },
    caption: 'The poorer the still, the more reflux keeps the distillate at the same purity.',
  },
  'mechanical/X-2407': {
    figure: 'short-path', title: 'Short way from film to wall',
    labels: { t: 't', p: 'p_s', P: 'P', s: 's', lam: 'λ', j: 'j' },
    caption: 'With a mean free path longer than the gap most molecules arrive without a collision.',
  },
  'mechanical/X-3108': {
    figure: 'downcomer-gap', title: 'Gap under the downcomer',
    labels: { L: 'L', ha: 'h_g', u: 'u_g', hw: 'h_w', hs: 'h_s' },
    caption: 'As long as the gap lies below the edge of the weir, liquid closes it and no vapour gets into the downcomer.',
  },
  'mechanical/X-3208': {
    figure: 'tray-samples', title: 'Samples around a tray',
    labels: { yi: 'y_i', yo: 'y_o', xi: 'x_i', xo: 'x_o', E: 'E_V' },
    caption: 'The efficiency compares the step that the vapour makes with the step to equilibrium.',
  },
  'mechanical/X-5005': {
    figure: 'recycle-absorber', title: 'Absorber with recirculation',
    labels: { G: 'G', y1: 'y_1', y2: 'y_2', L0: 'L_0', x0: 'x_0', r: 'r', L: 'L', x2: 'x_2', x1: 'x_1', N: 'N_r' },
    caption: 'The recirculated liquid wets the packing but brings solute back to the top.',
  },
  'mechanical/X-5010': {
    figure: 'vent-cooler', title: 'Gas that takes solvent along',
    labels: { G: 'G', y0: 'y_0', t: 't', p: 'p_s', y: 'y', m: 'm_v', me: 'm_e', pc: 'p_c', yc: 'y_c', mc: 'm_c' },
    caption: 'The colder the gas leaves, the less solvent it carries.',
  },
  'mechanical/X-6004': {
    figure: 'lean-rich-profile', title: 'Temperatures in the exchanger',
    labels: { L1: 't_L1', L2: 't_L2', R1: 't_R1', R2: 't_R2', dc: 'Δ t_c', dh: 'Δ t_h', Q: 'Q' },
    caption: 'The closer both lines run, the more heat is recovered and the larger the exchanger.',
  },
  'mechanical/X-6107': {
    figure: 'quench-tower', title: 'Hot gas in a spray tower',
    labels: { t1: 't_1', y1: 'y_1', V1: 'V_1', ts: 't_s', y2: 'y_2', V2: 'V_2', mE: 'm_E', tW: 't_W', G: 'G' },
    caption: 'The heat of the gas goes into evaporating water, not into warming the liquid that circulates.',
  },
  'mechanical/X-7001': {
    figure: 'column-flows', title: 'Heat in at the bottom, out at the top',
    labels: { F: 'F', D: 'D', R: 'R', V1: 'V_1', V2: 'V_2', QC: 'Q_C', mW: 'm_W', QR: 'Q_R', mS: 'm_S' },
    caption: 'Almost all of the heat that the reboiler puts in leaves again through the condenser.',
  },
  'mechanical/X-7002': {
    figure: 'column-flows', title: 'The coolant sets the pressure',
    labels: { P: 'P_t', tp: 't_p', tC: 't_C' },
    caption: 'The overhead product has to condense a little above the temperature of the coolant; that fixes the pressure.',
  },
  'mechanical/X-7103': {
    figure: 'heat-pump-column', title: 'Overhead vapour heats the reboiler',
    labels: { n: 'n', t1: 't_1', p1: 'p_1', Pm: 'P_m', tK: 't_K', p2: 'p_2', t2: 't_2', tR: 't_R', QH: 'Q_H', psi: 'ψ' },
    caption: 'Behind the reboiler the condensate is let down to the pressure of the column and serves as reflux and product.',
  },
  'mechanical/X-1003': {
    figure: 'vapor-curve', title: 'Vapour pressure curve',
    labels: { p: 'p_A', t: 't' },
    caption: 'The curve ends at the critical point. Critical point and acentric factor fix its level and its bend.',
  },
  'mechanical/X-1005': {
    figure: 'towards-critical', title: 'Heat of vaporization over temperature',
    labels: { v0: 'H_0', t0: 't_0', v: 'H_v', t: 't', Tc: 'T_c' },
    caption: 'At the critical point liquid and vapour become one, and no heat is needed any more.',
  },
  'mechanical/X-1008': {
    figure: 'towards-critical', title: 'Density over temperature',
    labels: { v0: 'ρ_1', t0: 't_1', v: 'ρ_L', t: 't', Tc: 'T_c' },
    caption: 'A liquid expands slowly at first and ever faster towards the critical point. Drawn without the density that remains there.',
  },
  'mechanical/X-1201': {
    figure: 'equilibrium-curve', title: 'Equilibrium of an ideal mixture',
    labels: { x: 'x', y: 'y', al: 'α', a1: 'α_1', a2: 'α_2' },
    caption: 'The larger the relative volatility, the further the curve lies above the diagonal.',
  },
  'mechanical/X-1301': {
    figure: 'cubic-isotherm', title: 'Two volumes at one pressure',
    labels: { P: 'P', ZL: 'Z_L', ZV: 'Z_V', t: 't' },
    caption: 'The smallest root belongs to the liquid, the largest to the vapour. The one between them has no meaning.',
  },
  'mechanical/X-5101': {
    figure: 'two-films', title: 'Resistance on both sides',
    labels: { yb: 'y', yi: 'y_i', ci: 'x_i', kg: 'k_y', kl: 'k_x', N: 'N_A' },
    caption: 'The steeper the fall in a film, the larger its share of the resistance. At the interface both sides are in equilibrium.',
  },
  'mechanical/X-5106': {
    figure: 'stefan-tube', title: 'Evaporation from a tube',
    labels: { N: 'N_A', z: 'z', p1: 'p_1', p2: 'p_2', v: 'v_L', dz: 'Δ z' },
    caption: 'The vapour has to find its way through gas at rest. As the level falls, the way gets longer.',
  },
  'mechanical/X-5201': {
    figure: 'two-films', title: 'Reaction in film and bulk',
    labels: { re: 'E', ci: 'c_i', kl: 'k_L', N: 'N_A' },
    caption: 'A fast reaction uses the gas up inside the film. A slow one lets most of it through to the bulk.',
  },
  'mechanical/X-2004': {
    figure: 'column-streams', title: 'Column with several streams',
    labels: { n1: 'n_1', n2: 'n_2', n3: 'n_3', V1: 'V_1', R: 'R', Vb: 'V_b', W: 'W' },
    caption: 'Every stream changes the flows below it. Number the streams from the top to the bottom.',
  },
  'mechanical/X-2007': {
    figure: 'condenser-reflux', title: 'Top of the column',
    labels: { V1: 'V_1', V2: 'V_2', Ri: 'R_i', tR: 't_R', R: 'R', D: 'D', Qc: 'Q_c' },
    caption: 'The cold reflux condenses vapour on the top stage, so more liquid runs down than was pumped back.',
  },
  'mechanical/X-2110': {
    figure: 'column-orders', title: 'Two orders for three substances',
    labels: { Vd: 'V_d', Vh: 'V_h' },
    caption: 'With each substance more, the number of orders grows: 2, 5, 14.',
  },
  'mechanical/X-2202': {
    figure: 'batch-still', title: 'Still and its distillate',
    labels: { W0: 'W_0', x0: 'x_0', xW: 'x_e', D: 'D', xD: 'x_D' },
    caption: 'The light component boils off first, so the still gets poorer all the time.',
  },
  'mechanical/X-2206': {
    figure: 'batch-cycle', title: 'Temperature over one batch',
    labels: { t1: 'τ_1', t2: 'τ_2', ti: 'τ_i', tc: 'τ_c', T0: 't_0', Tb: 't_b', Q1: 'Q_1', Q2: 'Q_2' },
    caption: 'Only the middle part makes distillate. A larger charge spreads the other times over more product.',
  },
  'mechanical/X-2309': {
    figure: 'vapor-curve', title: 'Boiling point at three pressures',
    labels: { p1: 'P_T', t1: 't_T', p2: 'P_B', t2: 't_B', p3: 'P_m', t3: 't_m' },
    caption: 'Low on the curve a small pressure loss already means many degrees.',
  },
  'mechanical/X-3110': {
    figure: 'pressure-profile', title: 'Pressure along the column',
    labels: { P1: 'P_1', P2: 'P_2', dp: 'Δ p', p1: 'p_1', p2: 'p_2', p3: 'p_3' },
    caption: 'Every section adds its loss. Drawn for a demister, trays and a packing.',
  },
  'mechanical/X-5001': {
    figure: 'absorber-lines', title: 'Operating line and equilibrium',
    labels: { y1: 'y_1', y2: 'y_2', x1: 'x_1', x2: 'x_2', lu: 'l_u', lm: 'l_m' },
    caption: 'Drawn in mole ratios, in which the operating line is straight. The dashed line just touches the equilibrium.',
  },
  'mechanical/X-5003': {
    figure: 'absorber-lines', title: 'Driving force in the tower',
    labels: { y1: 'y_1', y2: 'y_2', x1: 'x_1', x2: 'x_2', lu: 'l_u', lm: 'l_m' },
    caption: 'The closer the lines, the more transfer units a piece of the tower needs.',
  },
  'mechanical/X-5301': {
    figure: 'absorber-lines', title: 'Equilibrium of a liquid that warms up',
    labels: { y1: 'y_1', y2: 'y_2', x1: 'x_1', x2: 'x_2', lu: 'l_u', lm: 'l_m' },
    caption: 'The liquid gets warmer to the right, and its equilibrium bends upwards. That asks for more solvent.',
  },
  'mechanical/X-7006': {
    figure: 'column-flows', title: 'What enters and leaves',
    labels: { F: 'F', D: 'D', B: 'W', QC: 'Q_C', QR: 'Q_R' },
    caption: 'Heat enters with the feed and in the reboiler and leaves with the products and in the condenser.',
  },
  'mechanical/X-7205': {
    figure: 'bubble-shift', title: 'Boiling curves at two pressures',
    labels: { t: 't', tc: 't_c', x: 'x', P: 'P', P0: 'P_0', xa: 'x_a' },
    caption: 'Drawn for a pressure above the reference. Read on the wrong curve, the tray seems poorer than it is.',
  },
  'mechanical/X-7303': {
    figure: 'loss-over-load', title: 'Pressure loss over load',
    labels: { F0: 'F_0', dp0: 'Δ p_0', F1: 'F_1', dp1: 'Δ p_1', dpe: 'Δ p_e' },
    caption: 'A blocked column lies above the clean curve at every load. Near flooding the loss shoots up.',
  },
  'mechanical/X-2008': {
    figure: 'murphree-steps', title: 'Real trays in the x-y diagram',
    labels: { xD: 'x_D', xF: 'x_F', xW: 'x_W' },
    caption: 'A tray only reaches the dashed curve, so there are more steps than with ideal trays. The last step is the reboiler.',
  },
  'mechanical/X-2010': {
    figure: 'tangent-pinch', title: 'Line that touches the curve',
    labels: { xD: 'x_D', xF: 'x_F', xp: 'x_p', yp: 'y_p' },
    caption: 'The upper line touches the inflected curve before it meets it at the feed. There the stages crowd together.',
  },
  'mechanical/X-4001': {
    figure: 'packed-tower', title: 'Packing with its liquid',
    labels: { D: 'D', H: 'Z', B: 'u_L' },
    caption: 'The liquid on the packing takes free volume from the gas.',
  },
  'mechanical/X-4002': {
    figure: 'packing-loads', title: 'Pressure loss over gas velocity',
    labels: { uS: 'u_S', uF: 'u_F' },
    caption: 'From the loading point on the gas holds the liquid back. At flooding it no longer runs down.',
  },
  'mechanical/X-4003': {
    figure: 'packed-tower', title: 'Packed column',
    labels: { D: 'D', H: 'Z', ug: 'u_V', dp: 'p_b' },
    caption: 'The liquid narrows the way of the gas, and near the wall the packing is looser.',
  },
  'mechanical/X-4011': {
    figure: 'packing-loads', title: 'Room up to flooding',
    labels: { uF: 'u_F' },
    caption: 'The load can rise until the gas comes too close to flooding and fall until the packing is no longer wet.',
  },
  'mechanical/X-4102': {
    figure: 'packed-tower', title: 'Transfer in a packing',
    labels: { D: 'D', H: 'Z', ug: 'm_V', B: 'm_L' },
    caption: 'The height of the packing is the height of one transfer unit times their number.',
  },
  'mechanical/X-6101': {
    figure: 'scrubber-loop', title: 'Scrubber with its loop',
    labels: { G: 'G', A: 'm_L', F: 'm_F', W: 'm_W' },
    caption: 'Fresh water replaces what evaporates and what carries the salt out.',
  },
  'mechanical/X-6103': {
    figure: 'scrubber-loop', title: 'Limestone scrubber',
    labels: { G: 'm_1', A: 'm_K', F: 'm_F', W: 'm_P' },
    caption: 'The gypsum grows in the tank and is filtered from the stream that leaves.',
  },
  'mechanical/X-6106': {
    figure: 'scrubber-loop', title: 'Spray tower and tank',
    labels: { G: 'V_G', L: 'V_L', D: 'D', V: 'V_T' },
    caption: 'The tank must hold the slurry long enough for the crystals to grow.',
  },
  'mechanical/X-6310': {
    figure: 'packed-tower', title: 'Water stripped with air',
    labels: { ug: 'Q_G', B: 'Q_W', Z2: 'c_1' },
    caption: 'What the water loses leaves with the air at the top.',
  },
  'mechanical/X-1507': {
    figure: 'ammonia-share', title: 'Free ammonia over the pH',
    labels: { f: 'f' },
    caption: 'Below pH 7 almost all of it is ammonium, above pH 11 almost all is free. Warm water shifts the curve to a lower pH.',
  },
  'mechanical/X-3004': {
    figure: 'stepped-column', title: 'Column with two diameters',
    labels: { D: 'D', Ds: 'D_s', h1: 'h', h2: 'h' },
    caption: 'The section with the most vapour decides the diameter of a straight shell.',
  },
  'mechanical/X-4009': {
    figure: 'packing-loads', title: 'Where the methods differ',
    labels: { uF: 'u_1' },
    caption: 'Each method puts the flooding point at another velocity, and the pressure loss with it.',
  },
  'mechanical/X-4101': {
    figure: 'packed-tower', title: 'Transfer in a random packing',
    labels: { D: 'D', ug: 'm_V', B: 'm_L' },
    caption: 'Only the wetted part of the surface takes part in the transfer.',
  },
  'mechanical/X-6111': {
    figure: 'packed-tower', title: 'Exhaust air washed with a liquid',
    labels: { ug: 'G', B: 'L', Z1: 'y_1' },
    caption: 'The less the vapour likes the liquid, the more liquid must be pumped.',
  },
  'mechanical/X-6203': {
    figure: 'glycol-contactor', title: 'Glycol against dew point',
    labels: { w1: 'w', W2: 't_r' },
    caption: 'The gas leaves in contact with the lean glycol, so its strength sets the dew point.',
  },
  'mechanical/X-6204': {
    figure: 'glycol-contactor', title: 'Dryer with triethylene glycol',
    labels: { W1: 'W_1', W2: 'W_2', w1: 'w_1', w2: 'w_2' },
    caption: 'The water that the gas loses thins the glycol.',
  },
  'mechanical/X-6205': {
    figure: 'glycol-contactor', title: 'Trays of a glycol contactor',
    labels: { W1: 'W_1', W2: 'W_2', w1: 'w' },
    caption: 'More trays save glycol, but the lean strength limits the dryness.',
  },
  'mechanical/X-6301': {
    figure: 'packed-tower', title: 'Water stripped with air',
    labels: { D: 'D', H: 'Z', ug: 'Q_G', B: 'Q_W' },
    caption: 'Water and air flow against each other; the height is that of a transfer unit times their number.',
  },
  'mechanical/X-6302': {
    figure: 'tray-stripper', title: 'Low stripper with sieve trays',
    labels: { c1: 'c_1', c2: 'c_2', QG: 'Q_G', pt: 'p_t' },
    caption: 'The blower must overcome the water on all trays.',
  },
  'mechanical/X-6304': {
    figure: 'packed-tower', title: 'Ammonia stripped with air',
    labels: { ug: 'Q_G', B: 'Q_W' },
    caption: 'Only free ammonia passes into the air, so the pH must be high all the way down.',
  },
  'mechanical/X-1409': {
    figure: 'steam-still', title: 'Oil boiling with water',
    labels: { ts: 't_3', P: 'P' },
    caption: 'Water and hydrocarbon press together against the total pressure, so both boil below the boiling point of each.',
  },
  'mechanical/X-2003': {
    figure: 'tray-column', title: 'Stages from one formula',
    labels: { F: 'x_F', Dd: 'x_D', R: 'R', N: 'N' },
    caption: 'Above and below the feed the stages are counted without drawing the steps.',
  },
  'mechanical/X-2203': {
    figure: 'batch-still', title: 'Still without a column',
    labels: { W0: 'z_i', xW: 'x_1', xD: 'y_1' },
    caption: 'The light components leave first, so the still grows heavier.',
  },
  'mechanical/X-2302': {
    figure: 'decanter-columns', title: 'Two columns and a decanter',
    labels: { F: 'F', V1: 'V_1', V2: 'V_2', L1: 'L_1', L2: 'L_2', B1: 'B_1', B2: 'B_2', x1: 'x_1', x2: 'x_2' },
    caption: 'The decanter crosses the azeotrope, and each column boils out one pure product. Drawn with the feed to the decanter.',
  },
  'mechanical/X-2408': {
    figure: 'short-path', title: 'Free evaporation of two substances',
    labels: { p: 'p_1' },
    caption: 'Light molecules leave the film faster than heavy ones at the same pressure.',
  },
  'mechanical/X-4010': {
    figure: 'packed-beds', title: 'Pressure from bed to bed',
    labels: { P0: 'P_0', h: 'h_i', p1: 'p_1', p2: 'p_2', Pn: 'P_n', dp: 'Δ p_t' },
    caption: 'In a vacuum column the thin gas at the top causes most of the loss.',
  },
  'mechanical/X-4109': {
    figure: 'uneven-liquid', title: 'Two parts side by side',
    labels: { a: 'a', r1: 'r_1', r2: 'r_2', f1: 'φ_1', f2: 'φ_2' },
    caption: 'The gas from the poor part leaves with more solute, and the rich part cannot make up for it.',
  },
  'mechanical/X-4205': {
    figure: 'chimney-tray', title: 'Collector with risers',
    labels: { D: 'D', d: 'd_r', hr: 'h_r', hL: 'h_L', ug: 'u_r', QL: 'Q_L' },
    caption: 'The liquid must stay below the top of the risers.',
  },
  'mechanical/X-5004': {
    figure: 'parallel-flow', title: 'Gas and liquid run the same way',
    labels: { G: 'G', L: 'L', y1: 'y_1', x1: 'x_1', y2: 'y_a', x2: 'x_2', N: 'N' },
    caption: 'Both contents run towards equilibrium, so a taller bed soon brings nothing more.',
  },
  'mechanical/X-5006': {
    figure: 'two-towers', title: 'Two towers in series',
    labels: { G: 'G', N1: 'N_1', N2: 'N_2', f1: 'φ_m', f2: 'φ_s', L1: 's_1' },
    caption: 'Fresh liquid to each tower needs no transfer pump, but leaves more solute than counterflow.',
  },
  'mechanical/X-5103': {
    figure: 'two-films', title: 'Coefficient of the liquid side',
    labels: { kl: 'k_L', d: 'δ' },
    caption: 'Three pictures of the surface give the same coefficient with a film thickness, a contact time or a rate of renewal.',
  },
  'mechanical/X-2013': {
    figure: 'tray-column', title: 'Trays against heat',
    labels: { F: 'x_F', Dd: 'x_D', R: 'R_b', N: 'N' },
    caption: 'More reflux saves trays but costs heat; the sum has a flat lowest point a little above the least reflux.',
  },
  'mechanical/X-2210': {
    figure: 'batch-still', title: 'One batch after the other',
    labels: { W0: 'W_0', R: 'R', V: 'V', tau: 't_D' },
    caption: 'The time of distillation follows from the vapour that the product and its reflux need.',
  },
  'mechanical/X-3303': {
    figure: 'valve-rows', title: 'Valves in shifted rows',
    labels: { t: 't', tr: 't_r', tn: 't_n', d0: 'd_0', Aa: 'A_a' },
    caption: 'Each valve takes an area of pitch times distance between the rows.',
  },
  'mechanical/X-4203': {
    figure: 'holed-inlet-pipe', title: 'Closed pipe with holes',
    labels: { up: 'u_p', uh: 'u_h', Dp: 'D_p', dpb: 'Δ p_b' },
    caption: 'The velocity turns into pressure towards the closed end, so the last holes give the most gas.',
  },
  'mechanical/X-6009': {
    figure: 'flash-chain', title: 'Rich solvent in flash stages',
    labels: { m0: 'L', V1: 'G_1', V2: 'G_2', V3: 'G_3', me: 'x_L' },
    caption: 'At each lower pressure more gas leaves the solvent; the last pressure decides how lean it gets.',
  },
  'mechanical/X-6109': {
    figure: 'scrubber-loop', title: 'Scrubber with a soluble alkali',
    labels: { G: 'm_1', A: 'm_R', W: 'm_B' },
    caption: 'The salts leave with the bleed, which sets the strength of the solution.',
  },
  'mechanical/X-6306': {
    figure: 'vacuum-tower', title: 'Two stages under vacuum',
    labels: { QW: 'Q_W', p1: 'c_1', p2: 'c_2', Q1: 'Q_1', Q2: 'Q_2', cE: 'c_E' },
    caption: 'The first pump takes most of the gas at a higher pressure, so the second one stays small.',
  },
  'mechanical/X-7005': {
    figure: 'gravity-reflux', title: 'Reflux without a pump',
    labels: { mR: 'm_R', h: 'h', d: 'd', dpc: 'Δ p_C' },
    caption: 'The height makes up for the pressure loss of condenser, pipe and valve.',
  },
  'mechanical/X-7104': {
    figure: 'paired-columns', title: 'Vapour of one column heats the other',
    labels: { P1: 'P_1', P2: 'P_2', tC1: 't_C1', tR1: 't_R1', tC2: 't_C2', tR2: 't_R2', Q: 'Q' },
    caption: 'The heat is used twice: steam goes only to the column at high pressure.',
  },
  'mechanical/X-7106': {
    figure: 'side-reboiler', title: 'Heat at two levels',
    labels: { F: 'x_F', xI: 'x_I', sQ: 's_Q', tI: 't_I', tE: 't_E' },
    caption: 'The side reboiler takes cheaper heat; the section below it runs with less vapour. Drawn for a reboiler.',
  },
  'mechanical/X-7206': {
    figure: 'tray-column', title: 'Products of a running column',
    labels: { F: 'z_F', Dd: 'x_1' },
    caption: 'Drawing more distillate moves both contents, and the separation factor ties them together.',
  },
  'mechanical/X-7302': {
    figure: 'tray-column', title: 'Streams of a column test',
    labels: { F: 'F', Dd: 'D' },
    caption: 'Feed and products must fit both balances; the measured values are moved as little as possible.',
  },
  'mechanical/X-1210': {
    figure: 'consistency-areas', title: 'Areas that must cancel out',
    labels: { ap: 'A_p', an: 'A_n', g0: 'g_0', g1: 'g_1', xi: 'x_i' },
    caption: 'The area above the axis and the one below it are equal when the data obey the equation of Gibbs and Duhem.',
  },
  'mechanical/X-2207': {
    figure: 'batch-still', title: 'Total reflux with a full drum',
    labels: { W0: 'W_0', V: 'V', D: 'H', xD: 'x_1', R: 'V' },
    caption: 'The drum is emptied only when the column has become steady.',
  },
  'mechanical/X-2306': {
    figure: 'extractive-column', title: 'Solvent enters above the feed',
    labels: { S: 'S', F: 'F', D: 'D', R: 'R', B: 'B', NU: 'N_U', NL: 'N_L' },
    caption: 'The solvent runs down the whole column and leaves with the heavy component.',
  },
  'mechanical/X-3304': {
    figure: 'two-pass-tray', title: 'Tray with two passes, from above',
    labels: { D: 'D', bs: 'b_s', bc: 'b_c', ls: 'l_s', lc: 'l_c', lF: 'l_F' },
    caption: 'The liquid runs from the centre to both sides, and on the next tray back to the centre.',
  },
  'mechanical/X-3305': {
    figure: 'draining-tray', title: 'Liquid runs out after a shutdown',
    labels: { h0: 'h_0', h1: 'h_1', dh: 'd_h', A: 'A' },
    caption: 'The speed falls with the root of the depth, so the last millimetres take long.',
  },
  'mechanical/X-5206': {
    figure: 'packed-tower', title: 'Bed with caustic soda',
    labels: { H: 'Z', B: 'u_L', ug: 'G', Z1: 'y_1', Z2: 'y_2' },
    caption: 'The caustic soda enters at the top and is weakest where the gas is richest.',
  },
  'mechanical/X-7204': {
    figure: 'profile-shift', title: 'Profiles at three draws',
    labels: { nC: 'n_C', a: 't_M', b: 't_L', tC: 't_C' },
    caption: 'Where the profile is steep, a small change of the draw moves the temperature most.',
  },
  'mechanical/X-1405': {
    figure: 'equilibrium-drum', title: 'Feed heated into the two-phase range',
    labels: { F: 'F', psi: 'ψ', t: 't', P: 'P', y: 'y_1', x: 'x_1' },
    caption: 'The vapour is richer in the light components. Its share decides the temperature, and the temperature decides the heat.',
  },
  'mechanical/X-2105': {
    figure: 'tray-column', title: 'Column with several components',
    labels: { F: 'z_i', Dd: 'x_D1', R: 'R', N: 'N' },
    caption: 'Every component is balanced on every stage. The light ones collect at the top, the heavy ones at the bottom.',
  },
  'mechanical/X-2111': {
    figure: 'tray-column', title: 'First check of a separation',
    labels: { F: 'x_F', Dd: 'x_D', R: 'R_m', N: 'N_m' },
    caption: 'The closer the relative volatility is to 1, the more stages and the more vapour it takes.',
  },
  'mechanical/X-6108': {
    figure: 'oxidation-tank', title: 'Air blown into the slurry',
    labels: { L: 'm_L', hs: 'h_s', D: 'D_T', t: 't', Ps: 'P_s', P0: 'P_0', A: 'm_A' },
    caption: 'The bubbles give up only a part of their oxygen on the way up. A deeper tank uses more of it, but the blower needs more pressure.',
  },
  'mechanical/X-7102': {
    figure: 'exergy-stairs', title: 'Where the work value of the steam goes',
    labels: { S: 'E_S', R: 'E_R', K: 'E_K', C: 'E_C', W: 'E_W', M: 'W_m' },
    caption: 'Only the last bar is what the separation itself needs. The heights here are an example.',
  },
  'mechanical/X-7307': {
    figure: 'tray-column', title: 'Same column, two purities',
    labels: { F: 'x_F', Dd: 'x_1', R: 'R_1', N: 'N' },
    caption: 'The stages stay as they are. A lower purity needs less reflux and gives more distillate.',
  },
  'mechanical/X-2009': {
    figure: 'enthalpy-diagram', title: 'Stages in the enthalpy diagram',
    labels: { D: 'x_D', W: 'x_W', F: 'h_F', H: 'H', h: 'h' },
    caption: 'More reflux moves the upper point up and the lower one down. The stages alternate between tie lines and lines to these points.',
  },
  'mechanical/X-2303': {
    figure: 'residue-triangle', title: 'Residue curves in the triangle',
    labels: { a: 'a_1', b: 'b_3', z: 'z_i', x: 'x_1' },
    caption: 'While the liquid boils away its composition moves along the curve, away from the lightest and towards the heaviest boiling point.',
  },
  'mechanical/X-2304': {
    figure: 'extractive-column', title: 'What the solvent has to do',
    labels: { S: 'x_3', F: 'x_s' },
    caption: 'On the trays below the solvent the liquid must hold enough of it to keep the two components apart.',
  },
  'mechanical/X-5304': {
    figure: 'falling-film-tubes', title: 'Absorber with a cooled film',
    labels: { G: 'G', L: 'L', y1: 'y_1', y2: 'y_2', t1: 't_1', t2: 't_2', W1: 't_W1', W2: 't_W2', l: 'l_T' },
    caption: 'The heat of absorption goes from the film through the wall into the water.',
  },
  'mechanical/X-5306': {
    figure: 'cooled-absorber', title: 'Cooler between two stages',
    labels: { y1: 'y_1', y2: 'y_2', t2: 't_2', tv: 't_v', tK: 't_K', t1: 't_1', Q: 'Q_K', k: 'k_u' },
    caption: 'Cold liquid takes up more. Too high in the tower there is little heat to remove, too low the cooling comes too late.',
  },
  'mechanical/X-3103': {
    figure: 'froth-tray', title: 'Froth on a sieve tray',
    labels: { V: 'Q_v', L: 'Q_l', hF: 'h_F', hw: 'h_w', Ht: 'H_t' },
    caption: 'The froth holds much vapour: the clear liquid in it is only a part of its height.',
  },
  'mechanical/X-3204': {
    figure: 'froth-tray', title: 'Where the transfer takes place',
    labels: { V: 'u_a', L: 'Q_l' },
    caption: 'Vapour and liquid exchange the components in the froth between the tray and the crest over the weir.',
  },
  'mechanical/X-5104': {
    figure: 'surface-shapes', title: 'The three surfaces',
    labels: { u: 'u', l1: 'l', l2: 'l', l3: 'l' },
    caption: 'The size l is the length of the plate along the flow and the diameter of the cylinder or tube.',
  },
  'mechanical/X-7201': {
    figure: 'controlled-column', title: 'Way of the liquid',
    labels: { L: 'Q_l', Mi: 'V_L' },
    caption: 'A change of the reflux passes from tray to tray and reaches the sump only after the sum of all lags.',
  },
  'mechanical/X-7202': {
    figure: 'controlled-column', title: 'Hold-ups of the column',
    labels: { F: 'F', D: 'x_D', B: 'x_B', L: 'L_R', V: 'V_B', MD: 'M_D', MB: 'M_B', Mi: 'M_i' },
    caption: 'The impurities leave only with the products. The purer these are, the longer it takes to fill or empty the hold-ups.',
  },
  'mechanical/X-7203': {
    figure: 'controlled-column', title: 'Inputs and products',
    labels: { F: 'z_F', D: 'x_D', B: 'x_B', L: 'l_F', V: 'v_F' },
    caption: 'Reflux and boilup act on both products at once.',
  },
  'mechanical/S-4001': {
    figure: 'tray-column', title: 'Column with trays',
    labels: { D: 'D', Ht: 'H_t', v: 'u_n' },
    caption: 'Above the flooding velocity the vapour carries the liquid up to the next tray. The velocity u_n counts over the column without one downcomer.',
  },
  'mechanical/S-4003': {
    figure: 'sieve-tray', title: 'Liquid in the downcomer',
    labels: { hb: 'h_b', ha: 'h_a', Ht: 'H_t', hw: 'h_w', hwc: 'h_wc' },
    caption: 'The liquid stands in the downcomer until its weight balances the pressure loss of the tray and of the gap h_a. If it reaches the weir above, the column floods.',
  },
  'mechanical/S-4004': {
    figure: 'sieve-tray', title: 'Flow across a sieve tray',
    labels: { uh: 'u_h', hw: 'h_w', hwc: 'h_wc' },
    caption: 'The vapour loses pressure in the holes and in the liquid on the tray. The liquid stands as high as the weir plus the crest h_wc that flows over it.',
  },
  'mechanical/S-4005': {
    figure: 'sieve-tray', title: 'Tray that weeps',
    labels: { uh: 'u_h', weep: 'u_w' },
    caption: 'When the vapour in the holes is slower than the weep velocity, liquid drips through the holes. It then misses the contact with the vapour on the tray.',
  },
  'mechanical/S-4006': {
    figure: 'sieve-tray', title: 'Droplets between two trays',
    labels: { Ht: 'H_t' },
    caption: 'Vapour throws droplets out of the froth. The more free height is left below the next tray, the fewer arrive there.',
  },
  'mechanical/S-4008': {
    figure: 'float-valve', title: 'Float valve',
    labels: { d0: 'd_0', u0: 'u_0' },
    caption: 'The vapour lifts the disc and leaves sideways through the liquid. With little vapour the valves close and liquid runs through.',
  },
  'mechanical/S-4010': {
    figure: 'tray-column', title: 'Real trays of a column',
    labels: { N: 'N' },
    caption: 'On a real tray vapour and liquid do not quite reach equilibrium, so more trays are needed than ideal stages. Drawn with only a few of the N trays.',
  },
  'mechanical/S-4011': {
    figure: 'tray-column', title: 'Streams of the column',
    labels: { F: 'z_i', R: 'R_u', Dd: 'x_D' },
    caption: 'The light components leave at the top, the heavy ones at the bottom. More reflux needs fewer trays but a larger column and more heat.',
  },
  'mechanical/S-4012': {
    figure: 'stage-diagram', title: 'Stages in the x-y diagram',
    labels: { xD: 'x_D', xF: 'x_F', xB: 'x_B' },
    caption: 'Each step between the equilibrium curve and the balance lines is one ideal stage. The lines change over at the feed. Drawn for a boiling feed.',
  },
  'mechanical/S-4013': {
    figure: 'tray-column', title: 'Height of the column',
    labels: { Z: 'Z', Ht: 'H_t', D: 'D' },
    caption: 'The height counts between the tangent lines: trays, space above and below them, and the liquid of the sump.',
  },
  'mechanical/S-4101': {
    figure: 'packed-tower', title: 'Column with random packing',
    labels: { D: 'D', ug: 'u_g', B: 'B' },
    caption: 'Gas climbs through the wet packing. At the flooding velocity it holds the liquid back and the column fills up.',
  },
  'mechanical/S-4102': {
    figure: 'packed-tower', title: 'Packed column',
    labels: { D: 'D', H: 'H', ug: 'u_g', B: 'B', dp: 'Δ p' },
    caption: 'The liquid runs down over the packing as a film, the gas flows up between. Close to flooding the gas holds the liquid back and the loss rises steeply.',
  },
  'mechanical/S-4103': {
    figure: 'packed-tower', title: 'Packed column',
    labels: { D: 'D_u', H: 'H', ug: 'u_g', B: 'B', dp: 'Δ p' },
    caption: 'The allowed loss per metre of packing sets the diameter. A wider column has a smaller loss but needs more packing and more liquid to wet it.',
  },
  'mechanical/S-4105': {
    figure: 'packed-tower', title: 'Packed column',
    labels: { H: 'H_b' },
    caption: 'The bed is as high as the number of ideal stages times the plate height. A steeper equilibrium line or more gas changes the plate height.',
  },
  'mechanical/S-4106': {
    figure: 'packed-tower', title: 'Liquid over the packing',
    labels: { D: 'D', B: 'B' },
    caption: 'Too little liquid leaves parts of the packing dry, and the gas passes them without contact. A slimmer column spreads the same flow over less packing.',
  },
  'mechanical/S-4107': {
    figure: 'packed-tower', title: 'Height of the packing',
    labels: { H: 'H', Z1: 'Z_1', Z2: 'Z_2' },
    caption: 'Drawn for absorption: the gas enters below with the content Z_1 and leaves above with Z_2. In a stripper the liquid gives off the solute and the contents belong to it.',
  },
  'mechanical/S-4108': {
    figure: 'countercurrent-stages', title: 'Stages in counterflow',
    labels: { Z1: 'Z_1', Z2: 'Z_2', Zo: 'Z_o', Zo2: 'Z_o2', N: 'N' },
    caption: 'The cleanest gas meets the freshest liquid, so little solute is left. In absorption the gas gives off the solute, in stripping the liquid.',
  },
  'mechanical/S-4109': {
    figure: 'liquid-distributor', title: 'Pan distributor',
    labels: { D: 'D', h: 'h', d: 'd_o', Q: 'Q', q: 'q' },
    caption: 'The depth of the liquid drives the same flow through every hole. The deeper it stands, the less waves and a tilted pan matter.',
  },
  'mechanical/S-4110': {
    figure: 'structured-packing', title: 'Column with structured packing',
    labels: { H: 'H', D: 'D', Q: 'Q_g', Ql: 'Q_l', th: 'θ' },
    caption: 'Liquid runs down the sheets as a film while the gas climbs through sloping channels between them.',
  },
  'mechanical/S-5001': {
    figure: 'stirred-tank', title: 'Stirred tank',
    labels: { D: 'D', N: 'N' },
    caption: 'Baffles at the wall keep the liquid from turning with the shaft. Without them a vortex forms and the power number is smaller.',
  },
  'mechanical/S-5004': {
    figure: 'stirred-tank', title: 'Flow through the impeller',
    labels: { D: 'D', N: 'N', T: 'T_k', Q: 'Q' },
    caption: 'The impeller moves the flow Q, which returns along the wall. The contents of the tank have turned over once when their volume has passed the impeller.',
  },
  'mechanical/S-5005': {
    figure: 'stirred-tank', title: 'Blending in a stirred tank',
    labels: { D: 'D', N: 'N', T: 'T_k' },
    caption: 'The impeller drives the loops that carry an added liquid through the tank. The blend time ends when the content differs from its final value by less than the chosen share.',
  },
  'mechanical/S-5006': {
    figure: 'stirred-tank', title: 'Solids kept off the bottom',
    labels: { D: 'D', N: 'N_js', dp: 'd_p' },
    caption: 'At the speed N_js no particle rests on the bottom for more than a second or two. The solids are not yet spread evenly up to the surface.',
  },
  'mechanical/S-5007': {
    figure: 'aerated-tank', title: 'Disc turbine with gas',
    labels: { T: 'T', Q: 'Q_g', Pg: 'P_m' },
    caption: 'Bubbles gather behind the blades and lower the power. With too much gas the impeller is flooded and only stirs a column of bubbles.',
  },
  'mechanical/S-5008': {
    figure: 'aerated-tank', title: 'Aerated stirred tank',
    labels: { T: 'T_k', Pg: 'P_g', Q: 'Q_g', V: 'V' },
    caption: 'The turbine breaks the gas into small bubbles. More power makes more surface, more gas makes more bubbles, and both raise the transfer.',
  },
  'mechanical/S-5009': {
    figure: 'stirred-tank', title: 'Stirred tank with a disc turbine',
    labels: { D: 'D', N: 'N' },
    caption: 'The eddies near the blades tear the drops apart until the tension of the interface holds them together.',
  },
  'mechanical/S-5010': {
    figure: 'ribbon-mixer', title: 'Helical ribbon',
    labels: { D: 'D', H: 'H', p: 'p', s: 's_w', N: 'N' },
    caption: 'The ribbon lifts the liquid at the wall and it sinks again near the shaft. Drawn with one ribbon; two ribbons are set half a turn apart.',
  },
  'mechanical/S-5011': {
    figure: 'similar-tanks', title: 'Tank and larger copy',
    labels: { D1: 'D_1', N1: 'N_1', D2: 'D_2', N2: 'N_2' },
    caption: 'All lengths grow by the same factor. The larger impeller turns more slowly unless the blend time has to stay the same.',
  },
  'mechanical/S-5012': {
    figure: 'stirred-tank', title: 'Mean velocity in the tank',
    labels: { D: 'D', N: 'N', T: 'T_k', Q: 'Q' },
    caption: 'The flow through the impeller spread over the cross-section of the tank gives the mean velocity. Each 6 ft/min of it count as one level.',
  },
  'mechanical/S-5013': {
    figure: 'stirred-tank', title: 'Stirred tank with baffles',
    labels: { D: 'D', T: 'T_k' },
    caption: 'The impeller is about a third of the tank wide. The baffles at the wall stop the liquid from turning with it.',
  },
  'mechanical/S-5014': {
    figure: 'agitator-shaft', title: 'Agitator with a jammed blade',
    labels: { P: 'P_g', T: 'T_b', d: 'd', l: 'l', D: 'D', F: 'F_b' },
    caption: 'When something holds one blade, the motor keeps turning. The shaft then twists and bends at the same time.',
  },
  'mechanical/S-5101': {
    figure: 'static-mixer', title: 'Static mixer in a pipe',
    labels: { Q1: 'Q_1', Q2: 'Q_2', d: 'd', L: 'L' },
    caption: 'Each element divides, turns and joins the streams again. The pump pays for the mixing with a higher pressure loss.',
  },
  'mechanical/S-5102': {
    figure: 'jet-tank', title: 'Jet from a pump-around',
    labels: { T: 'T_k', H: 'H', be: 'β', z: 'z_j', dj: 'd_j', Q: 'Q' },
    caption: 'The jet drags the liquid around it along and turns the contents over many times faster than the pump alone. A long path gives the jet more to drag.',
  },
  'mechanical/S-6001': {
    figure: 'cyclone', title: 'Gas cyclone',
    labels: { D: 'D', Q: 'Q', v: 'v_i' },
    caption: 'The gas spirals down along the wall and up again in the middle. Particles that reach the wall during the outer turns slide down to the dust outlet.',
  },
  'mechanical/S-6002': {
    figure: 'cyclone', title: 'Gas cyclone',
    labels: { D: 'D', Q: 'Q', v: 'v_i' },
    caption: 'Most of the pressure is lost in the vortex and in the outlet pipe. The loss is counted in velocity heads of the inlet.',
  },
  'mechanical/S-6003': {
    figure: 'cyclone-dimensions', title: 'Dimensions of a cyclone',
    labels: { D: 'D', De: 'D_e', a: 'a', S: 'S', Lb: 'L_b', Lc: 'L_c', Dd: 'D_d', Q: 'Q' },
    caption: 'All dimensions follow from the diameter of the body. The inlet is a slot of height a and width b along the wall.',
  },
  'mechanical/S-6005': {
    figure: 'cyclone-dimensions', title: 'Hydrocyclone',
    labels: { D: 'D', Q: 'Q_f' },
    caption: 'Coarse grains are thrown to the wall and leave at the bottom. Fine ones follow the water to the pipe in the middle and leave at the top.',
  },
  'mechanical/S-6101': {
    figure: 'settling-basin', title: 'Settling basin',
    labels: { L: 'L', H: 'H', Q: 'Q', w: 'w', u: 'u' },
    caption: 'A particle is caught when it reaches the bottom before the end of the basin. A deeper basin gives more time but also a longer way down, so only the area counts.',
  },
  'mechanical/S-6102': {
    figure: 'thickener', title: 'Thickener',
    labels: { D: 'D', Qf: 'Q_f', Qo: 'Q_o', Qu: 'Q_u' },
    caption: 'The solids pass every content between feed and underflow on their way down. The layer that lets the least through sets the area.',
  },
  'mechanical/S-6104': {
    figure: 'centrifuge-bowl', title: 'Tubular bowl',
    labels: { r1: 'r_1', r2: 'r_2', L: 'L', w: 'N', Q: 'Q' },
    caption: 'The liquid forms a ring at the wall of the turning bowl. A particle is caught when it reaches the wall before the liquid leaves. In a disc stack it only has to cross the gap between two discs.',
  },
  'mechanical/S-6201': {
    figure: 'filter-cake', title: 'Filter cake',
    labels: { A: 'A', dp: 'Δ p', V: 'V' },
    caption: 'The cake grows with every litre of filtrate and does most of the filtering itself. Its resistance grows with it, so the flow becomes slower and slower.',
  },
  'mechanical/S-6202': {
    figure: 'filter-cake', title: 'Test filter',
    labels: { A: 'A', dp: 'Δ p', V: 'V_i' },
    caption: 'The longer the test runs the thicker the cake. The rise of time over volume gives the cake, the value at the start gives the cloth.',
  },
  'mechanical/S-6205': {
    figure: 'bag-filter', title: 'Bag filter',
    labels: { Q: 'Q_g', db: 'd_b', lb: 'l_b', v: 'v_f', W: 'W_d' },
    caption: 'The gas passes through the cloth from outside and leaves the dust on it. Pulses of compressed air throw the dust into the hopper.',
  },
  'mechanical/S-6301': {
    figure: 'particle-bed', title: 'Fixed bed',
    labels: { L: 'L', u: 'u', d: 'd', dp: 'Δ p' },
    caption: 'The velocity u counts over the empty vessel; between the particles the fluid is faster. Drawn with downward flow, which cannot lift the bed.',
  },
  'mechanical/S-6302': {
    figure: 'particle-bed', title: 'Fluidized bed',
    labels: { L: 'H', u: 'u_mf', d: 'd', dp: 'Δ p', up: 'u_mf' },
    caption: 'The upward flow carries the weight of the particles. From this velocity on the pressure loss stays the same and the bed moves like a liquid.',
  },
  'mechanical/S-6303': {
    figure: 'particle-bed', title: 'Bed of mixed sizes',
    labels: { u: 'u', d: 'd_1', up: 'u' },
    caption: 'The upward flow must carry the weight of the largest particles without blowing the smallest ones away.',
  },
  'mechanical/S-6304': {
    figure: 'particle-bed', title: 'Adsorber bed',
    labels: { L: 'H', u: 'u' },
    caption: 'The bed loads up from the side where the flow enters. It is switched before the front reaches the other end, so a part always stays unused.',
  },
  'mechanical/S-6305': {
    figure: 'bed-support', title: 'Balls under a fixed bed',
    labels: { H: 'H', Hk: 'H_k', dp: 'd_p', dt: 'd_t', db: 'd_b', F: 'F' },
    caption: 'Each layer has balls at most twice as large as the one above, so nothing slips through. The grid carries bed, balls and the push of the flow.',
  },
  'mechanical/S-6306': {
    figure: 'particle-bed', title: 'Bed of carbon or resin',
    labels: { L: 'H', u: 'u' },
    caption: 'The contact time is the volume of the bed, grains and gaps together, over the flow.',
  },
  'mechanical/S-7001': {
    figure: 'surge-drum', title: 'Buffer vessel',
    labels: { Qin: 'Q_in', Qout: 'Q_out', V: 'V_w' },
    caption: 'The working volume lies between the low and the high level. It takes up the difference between the two flows.',
  },
  'mechanical/S-7002': {
    figure: 'expansion-tank', title: 'Diaphragm tank, cold and hot',
    labels: { p1: 'p_1', p2: 'p_2', Ve: 'V_e' },
    caption: 'When cold the gas fills the whole tank at the pressure p_1. The water that expands pushes the diaphragm up and compresses the gas to p_2.',
  },
  'mechanical/S-7003': {
    figure: 'open-expansion-tank', title: 'Open expansion tank',
    labels: { Ve: 'V_e', Vr: 'V_r', dh: 'Δ h', Vs: 'V_s' },
    caption: 'When the circuit heats up the liquid grows into the tank and the level rises. The overflow lies above the hot level.',
  },
  'mechanical/S-7004': {
    figure: 'suction-vessel', title: 'Vessel above its pump',
    labels: { hmin: 'h_min', hn: 'h_n', z: 'z', ps: 'p_s', hf: 'h_f', Vw: 'V_w' },
    caption: 'The liquid above the pump gives it the pressure it needs. Below the lowest level the pump cavitates or draws gas.',
  },
  'mechanical/S-7005': {
    figure: 'pulsation-bottle', title: 'Pulsation bottle on a cylinder',
    labels: { b: 'b', s: 's', D: 'D', L: 'L_1', p: 'p', di: 'd_i' },
    caption: 'The bottle takes up the pulses of the piston, so that the line sees an almost steady flow.',
  },
  'mechanical/S-7006': {
    figure: 'deaerator', title: 'Deaerator on its tank',
    labels: { Wm: 'W_m', Wc: 'W_c', Ws: 'W_s', Wv: 'W_v', W: 'W', V: 'V_s' },
    caption: 'Steam heats the falling water to its boiling point, where it can no longer hold oxygen. The gases leave through the vent with a little steam.',
  },
  'mechanical/S-7009': {
    figure: 'batch-vessels', title: 'Vessels that take turns',
    labels: { V: 'V', Vb: 'V_b' },
    caption: 'While one vessel fills, others react or empty. The volume that is under way at any moment sets how many are needed.',
  },
  'mechanical/S-7010': {
    figure: 'seal-drum', title: 'Dip leg in a seal drum',
    labels: { hs: 'h_s', ps: 'p_s', d: 'd', D: 'D' },
    caption: 'Gas passes only when its pressure has pushed the liquid out of the leg. Under vacuum the liquid rises in the leg and must still cover its end.',
  },
  'mechanical/Y-1005': {
    figure: 'spindle-torque', title: 'Torque over speed',
    labels: { Mr: 'M_r', nb: 'n_b', n: 'n', Ma: 'M_a', Mc: 'M_c', nx: 'n_max' },
    caption: 'Below the base speed the torque is the limit, above it the power. The cut must stay below the line at its own speed.',
  },
  'mechanical/Y-1101': {
    figure: 'chip-shear-plane', title: 'From the uncut layer to the chip',
    labels: { h: 'h', hc: 'h_c', phi: 'φ', g: 'γ', vc: 'v_c', vch: 'v_ch' },
    caption: 'The chip is thicker than the layer that was cut and slower by the same ratio. A small shear angle gives a thick chip.',
  },
  'mechanical/Y-1102': {
    figure: 'merchant-circle', title: 'Merchant’s circle',
    labels: { Fc: 'F_c', Ft: 'F_t', F: 'F', N: 'N', Fs: 'F_s', Fn: 'F_n', R: 'R' },
    caption: 'The same resultant is split in three ways: as measured, on the rake face and on the shear plane.',
  },
  'mechanical/Y-1107': {
    figure: 'edge-angle-cut', title: 'Plan view of the cut',
    labels: { ap: 'a_p', f: 'f', k: 'κ', h: 'h', Ff: 'F_f', Fp: 'F_p' },
    caption: 'A flatter edge makes the chip thinner and wider and turns more of the thrust against the work.',
  },
  'mechanical/Y-1401': {
    figure: 'speed-cost-curves', title: 'Cost and time over speed',
    labels: { vco: 'v_co', vt: 'v_t', K: 'K_min', t: 't_min' },
    caption: 'Faster cutting saves time until tool changes eat it up. The cost of the edges moves the cheapest speed further down.',
  },
  'mechanical/Y-2001': {
    figure: 'edge-angle-cut', title: 'Plan view of the cut',
    labels: { ap: 'a_p', f: 'f', k: 'κ', h: 'h', Ff: 'F_f', Fp: 'F_p' },
    caption: 'Feed force and passive force lie in this plane. The main cutting force is square to it and makes nearly all of the power.',
  },
  'mechanical/Y-2004': {
    figure: 'turned-shaft', title: 'Bar between chuck and centre',
    labels: { L: 'L', x: 'x', Fp: 'F_p', D: 'D', d: 'δ' },
    caption: 'The bar gives way to the tool, so it stays too thick by twice the deflection.',
  },
  'mechanical/Y-2006': {
    figure: 'tool-overhang', title: 'Holder in its clamp',
    labels: { l: 'l', h: 'h', b: 'b', F: 'F_c', d: 'δ' },
    caption: 'The deflection grows with the third power of the overhang and falls with the third power of the height.',
  },
  'mechanical/Y-2007': {
    figure: 'boring-bar-cut', title: 'Bar in the bore',
    labels: { L: 'L', D: 'D', Fp: 'F_p', d: 'δ_p' },
    caption: 'The passive force bends the bar away from the wall. Half the overhang makes it eight times stiffer.',
  },
  'mechanical/Y-2101': {
    figure: 'milling-arc', title: 'Arc of contact',
    labels: { D: 'D', ae: 'a_e', phi: 'φ_s' },
    caption: 'The coloured comma is the chip of one tooth. With a small width of cut it stays thinner than the feed per tooth.',
  },
  'mechanical/Y-2106': {
    figure: 'ball-nose-cut', title: 'Ball at a small depth',
    labels: { D: 'D', ap: 'a_p', De: 'D_e', th: 'θ' },
    caption: 'The cutting speed must be set for the diameter at the surface of the work, not for the diameter of the tool.',
  },
  'mechanical/Y-2107': {
    figure: 'scallop-ridges', title: 'Ridges between two paths',
    labels: { r: 'r', s: 's', h: 'h' },
    caption: 'Half the step over leaves a quarter of the ridge height.',
  },
  'mechanical/Z-2001': {
    figure: 'conveyor-section', title: 'Load on a troughed belt',
    labels: { c: 'c', S1: 'S_1', S2: 'S_2', l3: 'l_3', lam: 'λ', psi: 'ψ', h: 'h' },
    caption: 'A belt of 1000 mm at 35° with a surcharge angle of 20°, drawn to scale. The edges of the belt stay free.',
  },
  'mechanical/Z-2006': {
    figure: 'conveyor-section', title: 'Section that carries the flow',
    labels: { A: 'A', l3: 'l_3', lam: 'λ', psi: 'ψ' },
    caption: 'The flow is this section times the speed, less a few percent on a slope.',
  },
  'mechanical/Z-2101': {
    figure: 'conveyor-line', title: 'Belt conveyor with one slope',
    labels: { L: 'L', H: 'H', mG: 'm_G', V: 'V', TE: 'T_E', d: 'δ' },
    caption: 'Friction acts along the whole length of both runs. The lift counts only for the material, since the belt goes up and comes down again.',
  },
  'mechanical/Z-2104': {
    figure: 'belt-loading', title: 'Material comes up to belt speed',
    labels: { V0: 'V_0', V: 'V', la: 'l_a', Ra: 'R_a' },
    caption: 'Until the material is as fast as the belt it slides, rubs on the skirts and pulls the belt back.',
  },
  'mechanical/Z-2106': {
    figure: 'conveyor-pulley', title: 'Forces on a pulley',
    labels: { T1: 'T_1', T2: 'T_2', FT: 'F_T', D: 'D', wrap: 'φ', t: 't', d: 'd' },
    caption: 'Shown for a belt that turns back. The weight of the pulley is added to the pull of the belt.',
  },
  'mechanical/Z-3001': {
    figure: 'drive-tensions', title: 'Slip at the pulley and sag between the idlers',
    labels: { T1: 'T_1', T2: 'T_2', phi: 'φ', TE: 'T_E', Pc: 'P_c', m: 'm_G' },
    caption: 'The slack side must hold the belt on the pulley, and the belt must be tight enough to carry its load between the idlers.',
  },
  'mechanical/Z-4401': {
    figure: 'conveyor-discharge', title: 'Stream behind the head pulley',
    labels: { V: 'V', D: 'D', H1: 'H_1', h: 'h', x: 'x', xu: 'x_u', Vh: 'V_h' },
    caption: 'Drawn to scale for 2.5 m/s and a pulley of 800 mm. The upper edge moves faster than the belt and lands farther out.',
  },
  'mechanical/Y-2008': {
    figure: 'taper-work', title: 'Bar with a taper',
    labels: { D: 'D', d: 'd', l: 'l', L: 'L', a: 'α' },
    caption: 'The compound slide is set to half of the taper angle. An offset tailstock tilts the whole length between the centres.',
  },
  'mechanical/Y-2110': {
    figure: 'end-mill-beam', title: 'End mill as a stepped beam',
    labels: { L1: 'L_1', L2: 'L_2', D1: 'D_1', D2: 'D_2', F: 'F', d: 'δ' },
    caption: 'The fluted part is thinner and has less metal, so its length counts most.',
  },
  'mechanical/Y-2205': {
    figure: 'drill-point', title: 'Travel of the drill',
    labels: { D: 'D', L: 'L', p: 'p', U: 'U', A: 'A', s: 'σ' },
    caption: 'The drill travels the depth of the hole, the length of its point, the approach and the overrun.',
  },
  'mechanical/Y-2210': {
    figure: 'countersink-cut', title: 'Cone at the mouth of a hole',
    labels: { D: 'D', d: 'd', h: 'h', zt: 'z_t', th: 'θ' },
    caption: 'The machine is set by the depth of the tip, the drawing gives the diameter at the surface.',
  },
  'mechanical/Y-2301': {
    figure: 'tap-hole-thread', title: 'Section of the tapped hole',
    labels: { D: 'D', dh: 'd_h', P: 'P', D1: 'D_1' },
    caption: 'A hole wider than the basic minor diameter leaves less than the full height of the thread.',
  },
  'mechanical/Y-2305': {
    figure: 'thread-infeed', title: 'Groove cut in steps of equal area',
    labels: { h: 'h', a1: 'a_1', an: 'a_N', al: 'α' },
    caption: 'The groove gets wider as it gets deeper, so equal areas need smaller and smaller infeeds.',
  },
  'mechanical/Y-2310': {
    figure: 'three-wires', title: 'Wires in the grooves',
    labels: { M: 'M', d2: 'd_2', w: 'w', P: 'P' },
    caption: 'Wires of the best size touch the flanks right at the pitch diameter. Then an error of the thread angle has the least effect.',
  },
  'mechanical/Y-2401': {
    figure: 'broach-teeth', title: 'Teeth in the cut',
    labels: { l: 'l', p: 'p', F: 'F' },
    caption: 'The force depends on how many teeth are in the work at the same time.',
  },
  'mechanical/Y-2501': {
    figure: 'hob-travel', title: 'Path of the hob',
    labels: { A: 'A_1', b: 'b', U: 'U', D: 'D', h: 'h' },
    caption: 'A larger hob needs a longer approach. Cutting several blanks at once spreads it over more gears.',
  },
  'mechanical/Y-3003': {
    figure: 'wheel-contact', title: 'Wheel on flat work',
    labels: { ds: 'd_e', ae: 'a_e', lc: 'l_c', vs: 'v_s', vw: 'v_w' },
    caption: 'A grain cuts along the whole contact, so its chip is long and very thin.',
  },
  'mechanical/Y-3005': {
    figure: 'wheel-contact', title: 'Wheel on flat work',
    labels: { ds: 'd_s', ae: 'a_e', lc: 'l_c' },
    caption: 'Outside grinding bends the work away and shortens the contact. Inside grinding does the opposite.',
  },
  'mechanical/Y-3201': {
    figure: 'spark-pulses', title: 'Pulses over time',
    labels: { U: 'U', I: 'I', ton: 't_on', toff: 't_off', tc: 't_c' },
    caption: 'Longer pulses remove more with each spark and leave deeper craters.',
  },
  'mechanical/Y-3205': {
    figure: 'ecm-gap', title: 'Tool and work',
    labels: { vf: 'v_f', s: 's', A: 'A', I: 'I', U: 'U' },
    caption: 'The gap sets itself: when it gets narrow the current rises and the work dissolves faster.',
  },
  'mechanical/Y-3306': {
    figure: 'abrasive-jet', title: 'Cutting head and plate',
    labels: { p: 'p', do: 'd_o', ma: 'm_a', vj: 'v_j', vf: 'v_f', h: 'h_t', w: 'w' },
    caption: 'The power of the abrasive divided by kerf width and traverse speed gives the depth.',
  },
  'mechanical/Y-4001': {
    figure: 'tool-in-holder', title: 'Tool, holder and spindle',
    labels: { F: 'F', D: 'D', L: 'L', d: 'δ' },
    caption: 'The bending of the tool grows with the third power of its free length, the tilt of the clamping with the second.',
  },
  'mechanical/Y-4101': {
    figure: 'shaft-v-block', title: 'Shaft in a V-block',
    labels: { d: 'd', al: 'α', H: 'H' },
    caption: 'A smaller shaft lies lower. Across the bisector the block centres every shaft without error.',
  },
  'mechanical/Y-4102': {
    figure: 'two-pins-plate', title: 'Plate on two pins',
    labels: { D1: 'D_1', D2: 'D_2', d1: 'd_1', b: 'b', L: 'L' },
    caption: 'The relieved pin guides only across the line of the pins. Along it the plate has room for the tolerance of the distance.',
  },
  'mechanical/Y-4103': {
    figure: 'bore-on-mandrel', title: 'Work on a mandrel',
    labels: { D: 'D', d: 'd', X: 'X_2' },
    caption: 'On a horizontal mandrel the work always hangs on the same side.',
  },
  'mechanical/Y-4201': {
    figure: 'chuck-jaws', title: 'Forces on the jaws',
    labels: { Fj: 'F_j', Ff: 'F_f', n: 'n' },
    caption: 'Gripped from outside, the pull of the turning jaws takes away grip. Gripped from inside, it adds grip.',
  },
  'mechanical/Y-4202': {
    figure: 'chuck-jaws', title: 'Forces on the jaws',
    labels: { Ff: 'F_f', n: 'n' },
    caption: 'The pull of the jaws grows with the square of the speed.',
  },
  'mechanical/Y-4203': {
    figure: 'fixture-forces', title: 'Forces on the work',
    labels: { P: 'P', F: 'F', G: 'G', R: 'R', h: 'h', lc: 'l_c' },
    caption: 'Friction under the work takes part of the side force and the stop takes the rest.',
  },
  'mechanical/Y-4204': {
    figure: 'strap-clamp', title: 'Strap clamp',
    labels: { F: 'F', Fs: 'F_s', Fh: 'F_h', a: 'a', b: 'b' },
    caption: 'The nearer the stud is to the work, the more of its tension reaches the work.',
  },
  'mechanical/Y-4208': {
    figure: 'ring-in-jaws', title: 'Ring pressed by three jaws',
    labels: { d1: 'δ_1', d2: 'δ_2' },
    caption: 'The shape is drawn far too large. Bored round in this state, the ring keeps the same error when it is let go.',
  },
  'mechanical/Y-5001': {
    figure: 'punch-and-die', title: 'Punch, sheet and die',
    labels: { F: 'F', t: 't' },
    caption: 'The force is the area of the cut edge times the shear strength.',
  },
  'mechanical/Y-5005': {
    figure: 'punch-and-die', title: 'Punch, sheet and die',
    labels: { dp: 'd_p', dd: 'd_d', c: 'c', t: 't' },
    caption: 'The blank takes the size of the die, the hole that of the punch.',
  },
  'mechanical/Y-5008': {
    figure: 'strip-of-parts', title: 'Strip with one row of parts',
    labels: { l: 'l', B: 'B', Be: 'B_e', C: 'C', W: 'W' },
    caption: 'Each stroke uses one pitch of the strip.',
  },
  'mechanical/Y-5009': {
    figure: 'staggered-discs', title: 'Three staggered rows',
    labels: { D: 'D', C: 'C', r: 'r', W: 'W' },
    caption: 'Three neighbours form a triangle with equal sides, so the rows are closer than one pitch.',
  },
  'mechanical/Y-5016': {
    figure: 'inclined-blade', title: 'Plate shear from the front',
    labels: { F: 'F', ph: 'φ', t: 't', ba: 'b_a', b: 'b' },
    caption: 'A steeper blade cuts a shorter part at a time and needs less force but more travel.',
  },
  'mechanical/Y-5101': {
    figure: 'air-bend-v-die', title: 'Sheet over a V die',
    labels: { F: 'F', V: 'V', t: 't' },
    caption: 'The sheet works like a beam on the two shoulders with the punch in the middle.',
  },
  'mechanical/Y-5104': {
    figure: 'bend-neutral-line', title: 'Neutral line of a bend',
    labels: { R: 'R', t: 't', rho: 'ρ', A: 'A', B: 'B' },
    caption: 'The inside is pressed together and the outside is stretched. Between them lies the line that keeps its length.',
  },
  'mechanical/Y-5108': {
    figure: 'springback-bend', title: 'Bend under load and after',
    labels: { R1: 'R_1', R2: 'R_2' },
    caption: 'The length of the arc stays the same, so a larger radius means a smaller bend angle.',
  },
  'mechanical/Y-5110': {
    figure: 'air-bend-v-die', title: 'Sheet over a V die',
    labels: { V: 'V', t: 't', R: 'R' },
    caption: 'In air bending the opening of the die sets the inside radius.',
  },
  'mechanical/Y-5201': {
    figure: 'drawn-cup-section', title: 'Cup and flat blank',
    labels: { di: 'd_i', H: 'H', t: 't', rp: 'r_p', rd: 'r_d', df: 'd_f', D: 'D' },
    caption: 'The sheet keeps its thickness, so the cup and the blank have the same surface.',
  },
  'mechanical/Y-5203': {
    figure: 'deep-draw-tool', title: 'Punch, die and blank holder',
    labels: { F: 'F', Fh: 'F_h', Db: 'D_b', Dp: 'D_p' },
    caption: 'The wall of the cup carries the punch force. If the blank is too large, the wall tears.',
  },
  'mechanical/Y-5204': {
    figure: 'deep-draw-tool', title: 'Punch, die and blank holder',
    labels: { Fh: 'F_h', Db: 'D_b', Dp: 'D_p', Rd: 'R_d' },
    caption: 'The holder presses on the ring outside the die radius and keeps it from wrinkling.',
  },
  'mechanical/Y-5206': {
    figure: 'cup-redraws', title: 'Blank and cups after each draw',
    labels: { D: 'D', d1: 'd_1', d2: 'd_2', d: 'd' },
    caption: 'Each draw makes the cup narrower and higher. The surface stays the same.',
  },
  'mechanical/Y-5207': {
    figure: 'deep-draw-tool', title: 'Punch, die and clearance',
    labels: { Dp: 'D_p', Dd: 'D_d', Rd: 'R_d', z: 'z' },
    caption: 'The gap is a little wider than the sheet, because the rim of the blank gets thicker.',
  },
  'mechanical/Y-5209': {
    figure: 'cup-ears', title: 'Ears on a drawn cup',
    labels: { r0: 'r_0', r45: 'r_45', r90: 'r_90', ph: 'φ_e' },
    caption: 'Drawn for a sheet with ears at 45° to the rolling direction.',
  },
  'mechanical/Y-5301': {
    figure: 'hole-flange', title: 'Hole with a collar',
    labels: { d0: 'd_0', D: 'D', H: 'H', t: 't', r: 'r' },
    caption: 'The edge of the pilot hole is stretched to the size of the collar and gets thinner.',
  },
  'mechanical/Y-5401': {
    figure: 'grid-circles', title: 'Grid circle before and after',
    labels: { e1: 'e_1' },
    caption: 'The long axis of the ellipse gives the major strain, which must stay below the limit.',
  },
  'mechanical/Y-5402': {
    figure: 'grid-circles', title: 'Grid circle before and after',
    labels: { e1: 'ε_1' },
    caption: 'The long axis of the ellipse gives the major strain.',
  },
  'mechanical/Y-5403': {
    figure: 'grid-circles', title: 'Grid circle before and after',
    labels: { e1: 'ε_1', e2: 'ε_2' },
    caption: 'What the sheet gains in its plane it loses in thickness.',
  },
  'mechanical/Y-5501': {
    figure: 'three-roll-bender', title: 'Plate between three rolls',
    labels: { Dt: 'D_t', Ds: 'D_s', L: 'L', w: 'w', R1: 'R_1' },
    caption: 'The travel counts from the position where the top roll just touches the flat plate.',
  },
  'mechanical/Y-5502': {
    figure: 'three-roll-bender', title: 'Plate between three rolls',
    labels: { Ds: 'D_s', L: 'L', R1: 'R_1', F: 'F' },
    caption: 'The side rolls push at right angles to the plate, so they carry more than half of the force each.',
  },
  'mechanical/Y-5505': {
    figure: 'tube-bend-section', title: 'Bent tube cut open',
    labels: { D: 'D', t: 't', to: 't_o', ti: 't_i', R: 'R' },
    caption: 'The outside of the bend is stretched and gets thinner. The inside is pressed together.',
  },
  'mechanical/Y-5506': {
    figure: 'tube-bend-section', title: 'Bent tube cut open',
    labels: { D: 'D', t: 't', R: 'R' },
    caption: 'The tighter the bend, the higher the strain of the wall and the moment.',
  },
  'mechanical/Y-5508': {
    figure: 'tube-corner-lengths', title: 'Lengths to the corner',
    labels: { A1: 'A_i', A2: 'A_i', R: 'R_i', th: 'θ_i' },
    caption: 'The tube follows the arc and not the corner, so the cut length is shorter than the sum of the legs.',
  },
  'mechanical/Y-6001': {
    figure: 'upset-cylinder', title: 'Cylinder between flat dies',
    labels: { D0: 'D_0', h0: 'h_0', h1: 'h_1', F: 'F' },
    caption: 'The volume stays the same, so the piece gets wider as it gets lower.',
  },
  'mechanical/Y-6002': {
    figure: 'friction-hill', title: 'Pressure over the width',
    labels: { b: 'b', h: 'h', pe: 'p_e', pk: 'p_max' },
    caption: 'Friction holds the metal back, so the pressure rises toward the middle.',
  },
  'mechanical/Y-6003': {
    figure: 'friction-hill', title: 'Pressure over the diameter',
    labels: { b: 'D', h: 'h', pe: 'p_e', pk: 'p_max' },
    caption: 'Friction holds the metal back, so the pressure rises toward the axis.',
  },
  'mechanical/Y-6004': {
    figure: 'headed-bar', title: 'Bar and head',
    labels: { d: 'd', l: 'l_0', D: 'D', H: 'H' },
    caption: 'If the free length is much more than twice the bar diameter, the bar buckles.',
  },
  'mechanical/Y-6005': {
    figure: 'closed-die-forging', title: 'Part and flash between the dies',
    labels: { F: 'F_2', A: 'A', Af: 'A_f' },
    caption: 'The flash cools fast and closes the gap, so the pressure rises until the die is full.',
  },
  'mechanical/Y-6009': {
    figure: 'forging-hammer', title: 'Ram, forging and anvil',
    labels: { mr: 'm_r', H: 'H', Fz: 'F_z', ma: 'm_a', v: 'v' },
    caption: 'The heavier the anvil, the more of the energy goes into the forging.',
  },
  'mechanical/Y-6101': {
    figure: 'roll-bite', title: 'Strip between two rolls',
    labels: { t0: 't_0', t1: 't_1', R: 'R', al: 'α', L: 'L' },
    caption: 'The rolls pull the strip in only if the coefficient of friction is at least the tangent of the angle of the bite.',
  },
  'mechanical/Y-6102': {
    figure: 'roll-bite', title: 'Strip between two rolls',
    labels: { t0: 't_0', t1: 't_1', R: 'R', L: 'L' },
    caption: 'The force is the mean pressure times the width and the length of the contact.',
  },
  'mechanical/Y-6201': {
    figure: 'extrusion-container', title: 'Billet, container and die',
    labels: { F: 'F', D0: 'D_0', L: 'L', al: 'α', A1: 'A_1' },
    caption: 'In direct extrusion the billet slides along the container, which costs extra pressure.',
  },
  'mechanical/Y-6202': {
    figure: 'extrusion-container', title: 'Billet, container and die',
    labels: { F: 'F', D0: 'D_0', L: 'L', A1: 'A_1' },
    caption: 'As the billet gets shorter, less friction at the container is left.',
  },
  'mechanical/Y-6206': {
    figure: 'wire-draw-die', title: 'Wire in a die',
    labels: { D0: 'D_0', D1: 'D_1', al: 'α', F: 'F' },
    caption: 'The drawn wire carries the whole force, so it must be stronger than the draw stress.',
  },
  'mechanical/Y-6207': {
    figure: 'wire-draw-die', title: 'Wire in a die',
    labels: { D0: 'D_0', D1: 'D_1', al: 'α' },
    caption: 'Each die takes the wire of the die before it.',
  },
  'mechanical/Y-6301': {
    figure: 'powder-press', title: 'Filling and pressing',
    labels: { hf: 'h_f', h: 'h', p: 'p' },
    caption: 'The mass stays the same, so the fill is as many times higher as the part is denser.',
  },
  'mechanical/Y-6303': {
    figure: 'compact-wall-friction', title: 'Powder column in the die',
    labels: { p0: 'p_0', pm: 'p_min', H: 'H', D: 'D' },
    caption: 'Pressed from one end, the far end gets the lowest pressure and density.',
  },
  'mechanical/Y-6304': {
    figure: 'sintered-part-shrinkage', title: 'Part before and after sintering',
    labels: { ld: 'l_d', ls: 'l_s', hg: 'h_g', hs: 'h_s' },
    caption: 'The die is made larger by the shrinkage. The height often shrinks by another share.',
  },
  'mechanical/Z-3103': {
    figure: 'belt-grip', title: 'Material held by friction',
    labels: { d: 'δ', V: 'V', mu: 'μ_1', a: 'a_max', b: 'b_max' },
    caption: 'Uphill, gravity works against the start and helps the brake. Downhill it is the other way round.',
  },
  'mechanical/Z-3301': {
    figure: 'belt-concave', title: 'From level to uphill',
    labels: { R: 'R_c', Tc: 'T_c', q: 'm_B', dd: 'Δδ', Z: 'Z' },
    caption: 'The tension pulls the belt off the rollers, its weight holds it down. The larger the radius, the less it lifts.',
  },
  'mechanical/Z-3303': {
    figure: 'belt-convex', title: 'From uphill to level',
    labels: { R: 'R_c', Tc: 'T_c', Pk: 'P_k', Fk: 'F_k', dd: 'Δδ' },
    caption: 'The belt tension presses on the rollers of the curve, on top of the weight of belt and material.',
  },
  'mechanical/Z-3305': {
    figure: 'belt-transition', title: 'From the pulley to the trough',
    labels: { x: 'x', y: 'y', Tt: 'T_t', lam: 'λ' },
    caption: 'Over this length the edge of the belt takes a longer way than its middle and is stretched more.',
  },
  'mechanical/Z-4001': {
    figure: 'idler-load', title: 'Load on the centre roller',
    labels: { F1: 'F_1', Feq: 'F_eq', Pc: 'P_c', mG: 'm_G' },
    caption: 'Two thirds of the material and one third of the belt rest on the centre roller, shared by its two bearings.',
  },
  'mechanical/Z-4301': {
    figure: 'belt-take-up', title: 'Vertical take-up with a hanging weight',
    labels: { Tu: 'T_u', mw: 'm_w', mcw: 'm_cw', su: 's_u' },
    caption: 'The weight, together with the pulley and its frame, balances the tension of both belt runs.',
  },
  'mechanical/Z-6001': {
    figure: 'screw-conveyor', title: 'Screw in its trough',
    labels: { D: 'D', d: 'd', S: 'S', n: 'n', v: 'v' },
    caption: 'Each turn moves the material by one pitch at most. Only part of the trough is filled.',
  },
  'mechanical/Z-6009': {
    figure: 'screw-blank', title: 'Flat ring and finished flight',
    labels: { d0: 'd_0', D0: 'D_0', a: 'α', S: 'S', D: 'D' },
    caption: 'To scale for a flight of 300 mm on a pipe of 76 mm with a pitch of 300 mm. Both edges keep their length.',
  },
  'mechanical/Z-6401': {
    figure: 'apron-section', title: 'Section between the skirts',
    labels: { B: 'B', h: 'h', hs: 'h_s', mG: 'm_G' },
    caption: 'The code takes the material two thirds as deep as the skirts are high.',
  },
  'mechanical/Z-6404': {
    figure: 'apron-section', title: 'Load that rubs along the skirts',
    labels: { h: 'h', mG: 'm_G' },
    caption: 'The chains carry pan and material on rollers. The material also rubs along both fixed skirts.',
  },
  'mechanical/Z-6501': {
    figure: 'bucket-elevator', title: 'Buckets on their way up',
    labels: { S: 'S', V: 'V', W: 'W' },
    caption: 'The flow is the load of one bucket times the number of buckets that pass.',
  },
  'mechanical/Z-6503': {
    figure: 'bucket-elevator', title: 'Tension at the head',
    labels: { H: 'H', S: 'S', W: 'W', T: 'T_m' },
    caption: 'The rising run hangs on the head wheel with chain, buckets and material.',
  },
  'mechanical/Z-6504': {
    figure: 'bucket-elevator', title: 'Tension at the head',
    labels: { H: 'H', S: 'S', W: 'W', T: 'T_m' },
    caption: 'The belt carries the rising run and must be tight enough for the head pulley to drive it.',
  },
  'mechanical/Z-6505': {
    figure: 'bucket-elevator', title: 'Drive at the head',
    labels: { H: 'H', V: 'V', M: 'M_t' },
    caption: 'The material is raised by the lift; the pick-up in the boot counts as extra height.',
  },
  'mechanical/Z-6507': {
    figure: 'bucket-pole', title: 'Forces on a grain at the head',
    labels: { l: 'l_p', D: 'D', p: 'p', n: 'n_h' },
    caption: 'The resultant of weight and centrifugal force points away from the pole. The faster the wheel, the lower the pole.',
  },
  'mechanical/Z-5301': {
    figure: 'roller-pitch', title: 'Load on its rollers',
    labels: { l: 'l', p: 'p', m: 'm' },
    caption: 'Three rollers must be under the load at every moment, so the pitch is at most a third of its length.',
  },
  'mechanical/Z-5304': {
    figure: 'roller-pitch', title: 'Load on free rollers',
    labels: { p: 'p', m: 'm' },
    caption: 'Every roller that the load reaches must first be brought to its speed. This limits the speed on a long slope.',
  },
  'mechanical/Z-5311': {
    figure: 'roller-pitch', title: 'Load on driven rollers',
    labels: { m: 'm', v: 'v' },
    caption: 'One roller holds the motor and drives the others of its zone by belts.',
  },
  'mechanical/Z-5310': {
    figure: 'bend-guard', title: 'Load in the bend',
    labels: { r: 'r', w: 'w', l: 'l', K: 'K' },
    caption: 'To scale for a load of 700 x 400 mm and an inner radius of 800 mm, with 50 mm of clearance at the outer corners.',
  },
  'mechanical/Z-5309': {
    figure: 'taper-roller', title: 'Cone with its tip in the centre of the bend',
    labels: { r: 'r_b', b: 'b', di: 'd_i', do: 'd_o', t: 'τ_r' },
    caption: 'The upper line of the roller is level. Its speed grows outwards just as that of the load.',
  },
  'mechanical/Z-5111': {
    figure: 'load-incline', title: 'Load on a rising belt',
    labels: { b: 'β', h: 'h_s', er: 'e_r', ef: 'e_f' },
    caption: 'The load tips when the line of the resultant force passes the edge of its base.',
  },
  'mechanical/Z-5402': {
    figure: 'gap-pull', title: 'Two belts with a step in speed',
    labels: { s1: 's_1', s2: 's_2', l: 'l', v1: 'v_1', v2: 'v_b' },
    caption: 'The time between two loads stays the same, so their distance grows with the speed.',
  },
  'mechanical/Z-5303': {
    figure: 'roller-section', title: 'Tube, bearings and fixed axle',
    labels: { F: 'F', b: 'b', L: 'L', c: 'c', D: 'D', d: 'd' },
    caption: 'The tube bends between the bearings and the axle between its supports in the frame.',
  },
  'mechanical/Z-9001': {
    figure: 'pile-section', title: 'Pile in section',
    labels: { H: 'H_p', D: 'D_p', a: 'α' },
    caption: 'All around the pile the surface lies at the angle of repose.',
  },
  'mechanical/Z-9003': {
    figure: 'pile-section', title: 'Crater above an opening in the middle',
    labels: { H: 'H', a: 'α', b: 'β', Dc: 'D_c' },
    caption: 'To scale for 37 and 60 deg. Only the material inside the dashed line flows out by itself.',
  },
  'mechanical/Z-9002': {
    figure: 'windrow', title: 'Pile from above and in section',
    labels: { L: 'L_r', B: 'B', H: 'H_p', a: 'α' },
    caption: 'Between the tips the section is a triangle; both ends together make one cone.',
  },
  'mechanical/Z-4404': {
    figure: 'chute-flow', title: 'Layer on the chute',
    labels: { t: 'θ', L: 'L', h0: 'h_0', he: 'h_e', v0: 'v_0', ve: 'v_e' },
    caption: 'As the material speeds up its layer gets thinner, since the same flow passes everywhere.',
  },
  'mechanical/Z-7001': {
    figure: 'shaker-trough', title: 'Trough on leaf springs',
    labels: { b: 'β', a: 'a' },
    caption: 'The trough swings along a slanted line. The amplitude is half of the way from end to end.',
  },
  'mechanical/Z-7002': {
    figure: 'shaker-trough', title: 'Material thrown forward',
    labels: { b: 'β', a: 'a', v: 'v' },
    caption: 'In each upward stroke the material is thrown forward and lands further along the trough.',
  },
  'mechanical/Z-7005': {
    figure: 'shaker-trough', title: 'Trough on leaf springs',
    labels: { a: 'a', L: 'L', m: 'm_1' },
    caption: 'The leaves stand at right angles to the motion and are clamped at both ends.',
  },
  'mechanical/Z-7105': {
    figure: 'rotary-feeder', title: 'Rotor in its housing',
    labels: { D: 'D', d: 'd', n: 'n_r' },
    caption: 'The cells fill from above and empty below; the empty cells carry gas back up.',
  },
  'mechanical/Z-7106': {
    figure: 'belt-feeder', title: 'Opening that rises towards the gate',
    labels: { h0: 'h_0', hg: 'h_g', L: 'L', v: 'v_b', e: 'ε' },
    caption: 'As the opening rises along the outlet, the belt can take in new material everywhere.',
  },
  'mechanical/Z-8001': {
    figure: 'conveying-line', title: 'Pressure line with a rotary valve',
    labels: { p1: 'p_1', p2: 'p_2', v1: 'v_1', v2: 'v_2', Qs: 'Q_s', Qg: 'Q_g', D: 'D' },
    caption: 'The pressure falls along the pipe, so the air expands and gets faster.',
  },
  'mechanical/Z-8102': {
    figure: 'conveying-line', title: 'Section of a conveying line',
    labels: { Qs: 'Q_s', Qg: 'Q_g', v1: 'v', D: 'D', H: 'H' },
    caption: 'Friction, acceleration, lift and bends each take their share of the pressure.',
  },
  'mechanical/Z-8108': {
    figure: 'stepped-pipe', title: 'Air speed along a stepped pipe',
    labels: { vm: 'v_m', v12: 'v_12', v23: 'v_23', v2: 'v_2', D1: 'D_1', D2: 'D_2', D3: 'D_3', p1: 'p_1', p12: 'p_12', p23: 'p_23', p2: 'p_2' },
    caption: 'At each enlargement the air speed drops back to the least value, never below it.',
  },
  'mechanical/Z-8206': {
    figure: 'blow-tank', title: 'Tank with its air supply',
    labels: { V: 'V', mb: 'm_b' },
    caption: 'A batch is filled in from above, put under pressure and pushed out into the pipe.',
  },
  'mechanical/Z-8207': {
    figure: 'blow-tank', title: 'Tank and receiver',
    labels: { V: 'V', mb: 'm_b', pc: 'p_c', Vs: 'V_s', ph: 'p_h' },
    caption: 'The receiver bridges the high demand while a batch is conveyed.',
  },
  'mechanical/Z-7201': {
    figure: 'hopper-feeder', title: 'Hopper above a feeder',
    labels: { D: 'D', B: 'B', hs: 'h_s', a: 'α', L: 'L', Q: 'Q_i' },
    caption: 'Across the slot on the left, along it on the right.',
  },
  'mechanical/Z-7202': {
    figure: 'hopper-feeder', title: 'Material sheared out of the hopper',
    labels: { B: 'B', L: 'L_h', psi: 'ψ', v: 'v', Q: 'Q' },
    caption: 'The dashed line is the shear plane. It rises towards the gate by the release angle.',
  },
  'mechanical/Z-5203': {
    figure: 'sprocket-shaft', title: 'Shaft under the pull of the belt',
    labels: { FW: 'F_W', l: 'l', y: 'y_W', az: 'α_z' },
    caption: 'The more the shaft bends, the worse the outer sprockets engage.',
  },
  'mechanical/Z-5204': {
    figure: 'belt-sag', title: 'Return strand with its free span',
    labels: { s: 's', h1: 'h_1', h2: 'h_2', Ts: 'T_s2' },
    caption: 'Dashed: the belt at the start. Solid: in service, after it has grown.',
  },
  'mechanical/Z-5205': {
    figure: 'curved-belt', title: 'Belt in a curve, seen from above',
    labels: { l: 'l', R: 'R', th: 'θ', b: 'b', Fd: 'F_d', pc: 'p_c' },
    caption: 'The pull presses the belt against the inner rail.',
  },
  'mechanical/Z-4008': {
    figure: 'belt-flap', title: 'Belt between two idlers',
    labels: { a: 'a', T: 'T', v: 'v', D: 'D' },
    caption: 'The free belt swings like a string. An unbalanced roller drives it once per turn.',
  },
  'mechanical/Z-4010': {
    figure: 'lump-impact', title: 'Lump on elastic idlers',
    labels: { m: 'm', h: 'h', k: 'k', d: 'δ' },
    caption: 'The fall and the travel of the springs both add to the energy.',
  },
  'mechanical/Z-4103': {
    figure: 'pulley-face', title: 'Pulley with crown',
    labels: { b: 'b', L: 'L', c: 'c_u', D: 'D', De: 'D_e', C: 'C' },
    caption: 'The crown is drawn much larger than it is.',
  },
  'mechanical/Z-4111': {
    figure: 'wrap-pressure', title: 'Pressure around the pulley',
    labels: { T1: 'T_1', T2: 'T_2', p1: 'p_1', p2: 'p_2', ar: 'α_r', as: 'α_s' },
    caption: 'The belt arrives on the tight side and rests at first. Only on the creep arc does its tension fall.',
  },
  'mechanical/Z-4203': {
    figure: 'belt-splice', title: 'Stepped splice',
    labels: { ls: 'l_s', Lv: 'L_v', T: 'T' },
    caption: 'At every step one ply is cut, so its force must pass through the rubber.',
  },
  'mechanical/Z-4209': {
    figure: 'belt-roll', title: 'Belt on a core',
    labels: { D: 'D_r', d: 'd', L: 'L_r', t: 't' },
    caption: 'Length times thickness equals the ring between core and outer diameter.',
  },
  'mechanical/Z-4210': {
    figure: 'conveyor-loop', title: 'Closed belt with take-up',
    labels: { C: 'C', D1: 'D_1', D2: 'D_2', h: 'h', Db: 'D_b', Dt: 'D_t' },
    caption: 'The take-up loop adds two drops and the arcs on three pulleys.',
  },
  'mechanical/Y-7002': {
    figure: 'riser-on-plate', title: 'Riser and section to feed',
    labels: { D: 'D_R', T: 'T', FD: 'FD' },
    caption: 'Beyond the feeding distance the middle of the plate freezes before metal can reach it.',
  },
  'mechanical/Y-7003': {
    figure: 'riser-on-plate', title: 'Riser on its section',
    labels: { D: 'D_R', H: 'H_R', T: 'T' },
    caption: 'The thinner the section for its length and width, the smaller the share of metal in the riser.',
  },
  'mechanical/Y-7005': {
    figure: 'riser-on-plate', title: 'Top riser on a casting',
    labels: { D: 'D_R', H: 'H_R' },
    caption: 'The riser must freeze later than the casting and still hold enough liquid metal.',
  },
  'mechanical/Y-7006': {
    figure: 'sprue-gating', title: 'Basin and tapered sprue',
    labels: { hb: 'h_b', hs: 'h_s', At: 'A_t', Af: 'A_f' },
    caption: 'The falling metal gets faster and thinner, so a sprue that stays full is narrower at its foot.',
  },
  'mechanical/Y-7007': {
    figure: 'sprue-gating', title: 'Head and casting height',
    labels: { H: 'H', ch: 'c_h', p: 'p' },
    caption: 'The metal over the gate pushes back, so the head falls while the mould fills.',
  },
  'mechanical/Y-7009': {
    figure: 'cope-lift', title: 'Forces on the cope',
    labels: { F: 'F', m: 'm_w', h: 'h', A: 'A' },
    caption: 'The metal lifts the cope with its pressure times the area seen from above.',
  },
  'mechanical/Y-7010': {
    figure: 'core-in-mould', title: 'Core between its prints',
    labels: { F: 'F_k', Fr: 'F_r', p: 'p' },
    caption: 'The core is much lighter than the metal it displaces, so it is pushed up.',
  },
  'mechanical/Y-7011': {
    figure: 'pattern-allowance', title: 'Part, casting and pattern',
    labels: { L: 'L', Lc: 'L_c', Lp: 'L_p', z: 'z', ph: 'φ', h: 'h' },
    caption: 'The dashed line is the pattern: contraction and draft are added to the raw casting.',
  },
  'mechanical/Y-7013': {
    figure: 'centrifugal-mould', title: 'Rotating mould with level axis',
    labels: { Do: 'D_o', Di: 'D_i', L: 'L', N: 'N' },
    caption: 'The faster the mould turns, the more firmly the metal lies against its wall.',
  },
  'mechanical/Y-7103': {
    figure: 'mold-clamp', title: 'Closed mould under pressure',
    labels: { Fc: 'F_c', p: 'p', A: 'A_c' },
    caption: 'The pressure on the projected area opens the mould; the machine must hold against it.',
  },
  'mechanical/Y-7104': {
    figure: 'shot-sleeve', title: 'Cold chamber sleeve',
    labels: { D: 'D', L: 'L', h0: 'h_0', v: 'v_c' },
    caption: 'At the critical speed the wave just reaches the top of the sleeve and pushes the air out ahead.',
  },
  'mechanical/Y-7105': {
    figure: 'shot-sleeve', title: 'Plunger and sleeve',
    labels: { Dp: 'D_p', v: 'v_p' },
    caption: 'A smaller plunger gives more pressure, a larger one more flow.',
  },
  'mechanical/Y-7106': {
    figure: 'mould-cooling', title: 'Cooled die',
    labels: { d: 'd', Tm: 'T_m', Tw: 'T_w' },
    caption: 'In the steady state the channels, the spray and the air take away what each shot brings.',
  },
  'mechanical/Y-7202': {
    figure: 'mould-cooling', title: 'Wall between mould halves',
    labels: { s: 's', Tm: 'T_m', Tw: 'T_w' },
    caption: 'The heat has to flow from the middle of the wall to the faces, so the time grows with the square of the thickness.',
  },
  'mechanical/Y-7203': {
    figure: 'injection-unit', title: 'Screw drawn back for a shot',
    labels: { D: 'D', s: 's', sc: 's_c', V: 'V_s' },
    caption: 'The stroke of the screw pushes the melt into the mould; the cushion keeps the pressure up.',
  },
  'mechanical/Y-7204': {
    figure: 'melt-channel', title: 'Speed across the channel',
    labels: { s: 's', L: 'L', Q: 'Q', dp: 'Δ p', tw: 'τ_w' },
    caption: 'Shear makes the melt thin near the wall, so its speed is nearly even in the middle.',
  },
  'mechanical/Y-7205': {
    figure: 'runner-branches', title: 'Two branches from one sprue',
    labels: { L1: 'L_1', L2: 'L_2', d1: 'd_1', d2: 'd_2' },
    caption: 'The longer branch needs the larger diameter to fill in the same time.',
  },
  'mechanical/Y-7207': {
    figure: 'mould-cooling', title: 'Cooling channels',
    labels: { d: 'd', Q: 'Q' },
    caption: 'Turbulent water takes the heat away much better than a slow, smooth flow.',
  },
  'mechanical/Y-7209': {
    figure: 'sleeve-on-core', title: 'Part on its core',
    labels: { d: 'd', L: 'L', t: 't', ph: 'φ', F: 'F' },
    caption: 'The part has shrunk onto the core; draft lets it come free after a short way.',
  },
  'mechanical/Y-7210': {
    figure: 'support-plate', title: 'Plate over the spacer blocks',
    labels: { L: 'L', h: 'h', lc: 'l_c', F: 'F', f: 'f' },
    caption: 'The deflection grows with the third power of the gap.',
  },
  'mechanical/Y-7301': {
    figure: 'sheet-heater', title: 'Sheet under a heater',
    labels: { t: 't', Th: 'T_h', q: 'q_0', Tf: 'T_f' },
    caption: 'The heat enters at the face, so the middle of a thick sheet lags behind.',
  },
  'mechanical/Y-7302': {
    figure: 'thermoformed-part', title: 'Sheet drawn into a mould',
    labels: { t0: 't_0', t: 't_m', H: 'H', L: 'L' },
    caption: 'The clamped sheet gets thinner as its surface grows.',
  },
  'mechanical/Y-7303': {
    figure: 'extruder-screw', title: 'Metering zone and die',
    labels: { D: 'D', h: 'h', L: 'L', p: 'p_w', d: 'd' },
    caption: 'The turning screw drags the melt forward; the pressure at the die pushes a part of it back.',
  },
  'mechanical/Y-7304': {
    figure: 'parison-blow', title: 'Parison and blown part',
    labels: { Dp: 'D_p', tp: 't_p', Dm: 'D_m', t: 't' },
    caption: 'The section of the ring stays the same, so the wall gets thin as the diameter grows.',
  },
  'mechanical/Y-7305': {
    figure: 'squeeze-disc', title: 'Charge between the platens',
    labels: { F: 'F_e', pm: 'p_max', D: 'D', h: 'h_1' },
    caption: 'The curve shows the pressure: it is highest in the middle and zero at the edge.',
  },
  'mechanical/Y-7307': {
    figure: 'laminate-section', title: 'Layers of a laminate',
    labels: { t: 't_l', t1: 't_1', f: 'φ_f' },
    caption: 'More pressure squeezes resin out: the laminate gets thinner and the fibre share rises.',
  },
  'mechanical/Y-7308': {
    figure: 'resin-front', title: 'Resin front in the fibres',
    labels: { L: 'L', dp: 'Δ p', v: 'v' },
    caption: 'The longer the wet part, the slower the front moves.',
  },
  'mechanical/Y-7401': {
    figure: 'laser-hatch', title: 'Scan lines in a layer',
    labels: { P: 'P', v: 'v', h: 'h', t: 't' },
    caption: 'The energy density counts the volume that the scan lines cover, not the size of the melt pool.',
  },
  'mechanical/Y-7402': {
    figure: 'powder-bed', title: 'Build with its layers',
    labels: { H: 'H', t: 't' },
    caption: 'Every layer costs the same time for new powder, whether it holds one part or many.',
  },
  'mechanical/Y-7404': {
    figure: 'printed-bead', title: 'Section of the bead',
    labels: { w: 'w', h: 'h', df: 'd_f', v: 'v' },
    caption: 'The volume of filament that goes in comes out as the bead.',
  },
  'mechanical/Y-7405': {
    figure: 'powder-bed', title: 'Parts, supports and loose powder',
    labels: { H: 'H', A: 'A', mp: 'm_p' },
    caption: 'Most of the powder is not melted; what sieving loses must be replaced.',
  },
  'mechanical/Y-8004': {
    figure: 'jominy-bar', title: 'End quench bar and its curve',
    labels: { J0: 'J_0', Jx: 'J_x', x: 'x' },
    caption: 'The end cools fastest and is hardest; alloyed steel stays hard further along the bar.',
  },
  'mechanical/Y-8005': {
    figure: 'quenched-bar', title: 'Bar that just hardens through',
    labels: { D: 'D_c', H: 'H' },
    caption: 'At the critical diameter the centre is half martensite; a milder quench makes this diameter smaller.',
  },
  'mechanical/Y-8008': {
    figure: 'transformation-curve', title: 'Share transformed over time',
    labels: { t1: 't_1', t2: 't_2', f1: 'f_1', f2: 'f_2', t50: 't_50' },
    caption: 'Two measured points fix the exponent and the time of the curve.',
  },
  'mechanical/Y-8010': {
    figure: 'quench-tank', title: 'Load in the quench tank',
    labels: { m: 'm', T1: 'T_1', Tb: 'T_b', V: 'V_b', Pc: 'P_c' },
    caption: 'The bath takes up the heat of the load at once; the cooler has until the next load to remove it.',
  },
  'mechanical/Y-8101': {
    figure: 'carbon-profile', title: 'Carbon over the depth',
    labels: { Cs: 'C_s', C0: 'C_0', x: 'x', Cx: 'C_x' },
    caption: 'The profile stretches with the square root of time.',
  },
  'mechanical/Y-8102': {
    figure: 'carbon-profile', title: 'Effective case depth',
    labels: { Cs: 'C_s', C0: 'C_0', Cl: 'C_l', x: 'x' },
    caption: 'The effective depth is where the carbon falls to the limit; twice the depth needs four times the time.',
  },
  'mechanical/Y-8103': {
    figure: 'boost-diffuse', title: 'Profile after boost and diffuse',
    labels: { C1: 'C_1', C2: 'C_2', C0: 'C_0', Cl: 'C_l', xe: 'x_e' },
    caption: 'The diffuse step lowers the carbon at the surface while the case still gets deeper.',
  },
  'mechanical/Y-8106': {
    figure: 'furnace-cycle', title: 'Cycle and its equivalent',
    labels: { Tr: 'T_r', tq: 't_q' },
    caption: 'Heating and cooling count for less than the same time at the reference temperature.',
  },
  'mechanical/Y-8201': {
    figure: 'scan-hardening', title: 'Coil or beam over a surface',
    labels: { P: 'P', v: 'v', s: 's', lh: 'l_h' },
    caption: 'The power needed grows with the depth and the speed.',
  },
  'mechanical/Y-8202': {
    figure: 'electrolyte-bath', title: 'Part in a plating bath',
    labels: { I: 'I_t', A: 'A', s: 's_m', j: 'j' },
    caption: 'Every ampere hour deposits the same mass of metal, apart from the losses.',
  },
  'mechanical/Y-8203': {
    figure: 'oxide-layer', title: 'Oxide layer on aluminium',
    labels: { so: 's_o', sg: 's_g', sl: 's_l' },
    caption: 'The layer is thicker than the metal it uses up, so the part grows.',
  },
  'mechanical/Y-8204': {
    figure: 'coated-sheet', title: 'Sheet coated on both sides',
    labels: { s1: 's_1', s2: 's_2', h: 'h', ht: 'h_t' },
    caption: 'Designations such as Z275 give the mass of both sides together.',
  },
  'mechanical/Y-8205': {
    figure: 'wet-dry-film', title: 'Wet and dry film',
    labels: { sw: 's_w', sd: 's_d' },
    caption: 'Only the solids stay; the wet film must be thicker by the solvent and the thinner.',
  },
  'mechanical/Y-8207': {
    figure: 'spray-tracks', title: 'Tracks and passes of the gun',
    labels: { mf: 'm_f', v: 'v', a: 'a', s: 's_n' },
    caption: 'Speed and step set the thickness of a pass; whole passes build up the coating.',
  },
  'mechanical/Y-9001': {
    figure: 'piece-time-bar', title: 'Time of one piece',
    labels: { TC: 'T_C', Ti: 'T_i', Tw: 'T_w', Tu: 'T_u' },
    caption: 'In small batches the share of the setup can be larger than the cutting time.',
  },
  'mechanical/Y-9003': {
    figure: 'line-balance', title: 'Stations against the takt',
    labels: { Tt: 'T_t', Tc: 'T_c' },
    caption: 'The slowest station sets the cycle; the gaps above the other bars are lost time.',
  },
  'mechanical/Y-9004': {
    figure: 'equipment-time-bars', title: 'From planned to good time',
    labels: { Tp: 'T_p', L1: 'L_1', L2: 'L_2', L3: 'L_3', Tg: 'T_g' },
    caption: 'The effectiveness is the good time over the planned time.',
  },
  'mechanical/Y-9006': {
    figure: 'learning-curve', title: 'Value over the number of the unit',
    labels: { Yb: 'Y_b', Xa: 'X_a', Xb: 'X_b', Yt: 'Y_t' },
    caption: 'The total of a lot is the sum of its units, shown as the shaded area.',
  },
  'mechanical/Y-9102': {
    figure: 'break-even-lines', title: 'Total cost of two processes',
    labels: { F1: 'F_1', F2: 'F_2', Ne: 'N_e' },
    caption: 'Below the break-even number the process with the lower fixed cost is cheaper.',
  },
  'mechanical/Y-9105': {
    figure: 'stock-sawtooth', title: 'Stock over time',
    labels: { Q: 'Q_o', Br: 'B_r', Ss: 'S_s', tL: 't_L' },
    caption: 'The order goes out at the reorder point and arrives before the safety stock is needed.',
  },
  'mechanical/Y-9201': {
    figure: 'stations-in-line', title: 'Stations with work between them',
    labels: { ti: 't_i', L: 'L', la: 'λ', W: 'W' },
    caption: 'More work in progress than the critical number only makes the lead time longer.',
  },
  'mechanical/Y-9202': {
    figure: 'machine-queue', title: 'Jobs in front of a machine',
    labels: { la: 'λ', tm: 't_m', Lq: 'L_q', W: 'W' },
    caption: 'With random arrivals the queue grows without limit as the use comes near 100 %.',
  },
  'mechanical/Y-9203': {
    figure: 'stations-in-line', title: 'Machines without and with buffers',
    labels: { ti: 'τ', la: 'P_0' },
    caption: 'Without buffers any failure stops the whole line; with large buffers only the worst machine counts.',
  },
  'mechanical/Y-9301': {
    figure: 'control-chart', title: 'Means of subgroups',
    labels: { U: 'U_x', M: 'x_m', L: 'L_x' },
    caption: 'A point outside the limits is a sign that the process has changed.',
  },
  'mechanical/Y-9302': {
    figure: 'control-chart', title: 'Shares of defectives',
    labels: { U: 'U_p', M: 'p_m', L: 'L_p' },
    caption: 'With small samples the lower limit is zero and only the upper one gives a signal.',
  },
  'mechanical/Y-9303': {
    figure: 'control-chart', title: 'Counts of defects',
    labels: { U: 'U_c', M: 'c_m', L: 'L_c' },
    caption: 'The limits lie three times the root of the mean away from it.',
  },
  'mechanical/Y-9304': {
    figure: 'ewma-chart', title: 'Weighted mean between its limits',
    labels: { U: 'U_z', M: 'μ_0', L: 'L_z', z: 'z_n' },
    caption: 'The weighted mean collects small shifts that single values do not show.',
  },
  'mechanical/Y-9305': {
    figure: 'sampling-curve', title: 'Operating characteristic',
    labels: { Pa: 'P_a', p: 'p', p95: 'p_95', p10: 'p_10' },
    caption: 'A steeper curve separates good from bad lots better and needs a larger sample.',
  },
  'mechanical/Y-9401': {
    figure: 'gauge-spread', title: 'Spread of parts and gauge',
    labels: { sP: 'σ_P', sg: 'σ_g', T: 'T' },
    caption: 'The gauge should spread much less than the parts and the tolerance.',
  },
  'mechanical/Y-9403': {
    figure: 'warm-part-length', title: 'Warm part on a scale',
    labels: { Lm: 'L_m', L20: 'L_20', dLp: 'Δ L_p', tp: 't_p', ts: 't_s' },
    caption: 'With equal coefficients and temperatures the growth of part and scale cancels.',
  },
  'mechanical/Y-9404': {
    figure: 'sine-bar', title: 'Sine bar on gauge blocks',
    labels: { L: 'L', h: 'h_b', al: 'α_b' },
    caption: 'The same error in height turns a steep bar more than a flat one.',
  },
  'mechanical/Y-9405': {
    figure: 'taper-over-pins', title: 'Taper and dovetail over pins',
    labels: { M1: 'M_1', M2: 'M_2', H: 'H', D: 'D', d: 'd', M: 'M_p', W: 'W_c', th: 'θ' },
    caption: 'Two readings at known heights give the angle; the pins stand in for a corner that no gauge can reach.',
  },
  'mechanical/Y-9406': {
    figure: 'arc-chord-height', title: 'Arc, chord and height',
    labels: { c: 'c', h: 'h_a', R: 'R_a' },
    caption: 'A flat arc needs a very exact height, because its radius grows with one over the height.',
  },
  'mechanical/Y-1006': {
    figure: 'arc-tool-path', title: 'Tool inside an arc',
    labels: { R: 'R', Rc: 'R_c', D: 'D', vf: 'v_f', vc: 'v_c' },
    caption: 'Inside an arc the centre has the shorter way, so its feed must be lower than that at the wall.',
  },
  'mechanical/Y-1007': {
    figure: 'move-speed-profile', title: 'Feed rate during one move',
    labels: { vf: 'v_f', v1: 'v_1', v2: 'v_2', vm: 'v_m', L: 'L', t: 't' },
    caption: 'The area under the line is the length of the move; a short move never reaches the programmed feed.',
  },
  'mechanical/Y-1109': {
    figure: 'nose-in-cut', title: 'Round nose in the cut',
    labels: { r: 'r', ap: 'a_p', f: 'f' },
    caption: 'Along the rounded nose the chip gets thinner and thinner, down to nothing at the tip.',
  },
  'mechanical/Y-2010': {
    figure: 'eccentric-work', title: 'Mass beside the axis',
    labels: { m: 'm', e: 'e', F: 'F', mw: 'm_w', rw: 'r_w', n: 'n' },
    caption: 'The force turns with the spindle and grows with the square of the speed.',
  },
  'mechanical/Y-2109': {
    figure: 'ramp-moves', title: 'Ramping into a slot',
    labels: { D: 'D', l: 'l', a: 'a', a1: 'a_1', be: 'β' },
    caption: 'Each pass goes down by the same depth; the last one cleans the bottom.',
  },
  'mechanical/Y-2111': {
    figure: 'plunge-steps', title: 'Plunging along a wall',
    labels: { D: 'D', s: 's', ae: 'a_e', hr: 'h_r' },
    caption: 'A wide step saves plunges but leaves high ridges on the wall.',
  },
  'mechanical/Y-2206': {
    figure: 'peck-cycle', title: 'Peck cycle with full retract',
    labels: { q: 'q', l: 'l', R: 'R' },
    caption: 'Each return trip gets longer, so the time lost grows with the square of the number of pecks.',
  },
  'mechanical/Y-2207': {
    figure: 'long-drill', title: 'Long drill under thrust',
    labels: { L: 'L', D: 'D', F: 'F', M: 'M' },
    caption: 'The free length counts twice: half the length carries four times the thrust.',
  },
  'mechanical/Y-2211': {
    figure: 'centre-hole', title: 'Centre hole',
    labels: { D: 'D_r', d: 'd', l: 'l', t: 't_r', th: 'θ', Fa: 'F_a' },
    caption: 'Only the cone carries the shaft; the pilot keeps the tip of the centre free.',
  },
  'mechanical/Y-2307': {
    figure: 'thread-mill-orbit', title: 'Thread mill in a hole',
    labels: { D: 'D', Dc: 'D_c', Dp: 'D_p', vm: 'v_m', vf: 'v_f' },
    caption: 'The centre moves on a small circle while the edge covers the whole thread.',
  },
  'mechanical/Y-2308': {
    figure: 'rolled-profile', title: 'Rolled thread and its blank',
    labels: { P: 'P', d: 'd', d1: 'd_1', d0: 'd_0' },
    caption: 'The metal pressed out of the roots fills the crests; the volume stays the same.',
  },
  'mechanical/Y-2406': {
    figure: 'saw-teeth', title: 'Band saw in the stock',
    labels: { vc: 'v_c', vf: 'v_f', p: 'p', b: 'b' },
    caption: 'The chip of a tooth has to fit into the gap before it over the whole width.',
  },
  'mechanical/Y-3009': {
    figure: 'wheel-life', title: 'Wheel, new and worn',
    labels: { ds: 'd_s', de: 'd_e', bs: 'b_s' },
    caption: 'Grinding wear and dressing together use up the ring between both diameters.',
  },
  'mechanical/Y-3011': {
    figure: 'centreless-wheels', title: 'Tilted regulating wheel',
    labels: { th: 'θ_r', vf: 'v_f', dw: 'd_w', bs: 'b_s', nr: 'n_r' },
    caption: 'The tilt splits the speed of the regulating wheel into turning and feeding.',
  },
  'mechanical/Y-3013': {
    figure: 'dresser-lead', title: 'Diamond on the wheel',
    labels: { rd: 'r_d', ad: 'a_d', fd: 'f_d', vd: 'v_r' },
    caption: 'A small lead closes the wheel, a large one leaves it rough and sharp.',
  },
  'mechanical/Y-3101': {
    figure: 'honing-cross', title: 'Honing marks in a bore',
    labels: { L: 'L', ls: 'l_s', lu: 'l_u', al: 'α_r' },
    caption: 'A faster stroke makes the marks cross at a wider angle.',
  },
  'mechanical/Y-3102': {
    figure: 'lap-plate', title: 'Part on a lapping plate',
    labels: { F: 'F', A: 'A', v: 'v', h: 'h' },
    caption: 'Twice the pressure or twice the speed removes twice as much, within limits.',
  },
  'mechanical/Y-3203': {
    figure: 'wire-offset', title: 'Wire in its kerf',
    labels: { b: 'b', d: 'd', g: 'g', lo: 'l_o', vf: 'v_f' },
    caption: 'The offset covers half of the wire, the spark gap and the stock for the trim cuts.',
  },
  'mechanical/Y-3204': {
    figure: 'electrode-wear', title: 'Metal left by a worn electrode',
    labels: { h: 'h', de1: 'δ_1', A: 'A' },
    caption: 'The next electrode only has to remove what the wear of this one left.',
  },
  'mechanical/Y-3407': {
    figure: 'common-cut-grid', title: 'Cut apart and with common cuts',
    labels: { a: 'a', b: 'b', s: 's', k: 'k' },
    caption: 'With common cuts neighbours share an edge and only the kerf lies between them.',
  },
  'mechanical/Y-4002': {
    figure: 'runout-teeth', title: 'Paths of the teeth',
    labels: { hn: 'h_n', hx: 'h_x', fz: 'f_z' },
    caption: 'The high tooth takes metal that the next one should have cut.',
  },
  'mechanical/Y-4005': {
    figure: 'stability-pockets', title: 'Stable speeds',
    labels: { nb: 'n_b', n2: 'n_2', n: 'n' },
    caption: 'The deep pockets lie where whole numbers of waves fit between two teeth.',
  },
  'mechanical/Y-4105': {
    figure: 'bushing-tilt', title: 'Drill leaning in a bushing',
    labels: { H: 'H', h: 'h', B: 'B', de2: 'δ_2' },
    caption: 'A long bushing close to the part keeps the drill in place.',
  },
  'mechanical/Y-4107': {
    figure: 'allowance-layers', title: 'Stock from blank to part',
    labels: { L0: 'L_0', L1: 'L_1', Lb: 'L_b' },
    caption: 'Every layer must stay thick enough even when the size before it is at its worst limit.',
  },
  'mechanical/Y-4205': {
    figure: 'vise-jaws', title: 'Part in a vise',
    labels: { Fs: 'F_s', Fx: 'F_x', Fz: 'F_z', M: 'M' },
    caption: 'Friction acts at both jaws, so the part is held by twice the clamping force times the coefficient.',
  },
  'mechanical/Y-4206': {
    figure: 'vacuum-plate', title: 'Plate on a vacuum table',
    labels: { dp: 'Δ p', Fx: 'F_x', Fz: 'F_z', h: 'h', a: 'a', A: 'A' },
    caption: 'The air presses on the sealed area only; the seal should be as wide as the part allows.',
  },
  'mechanical/Y-4209': {
    figure: 'pressed-sleeve', title: 'Sleeve pressed out by oil',
    labels: { p: 'p', l: 'l', d: 'd', X: 'X' },
    caption: 'Part of the pressure is used up to close the clearance; the rest clamps.',
  },
  'mechanical/Y-4210': {
    figure: 'lever-clamp', title: 'Cylinder with a lever',
    labels: { l1: 'l_1', l2: 'l_2', Fc: 'F_c', Fs: 'F_s', D: 'D' },
    caption: 'A longer arm on the side of the cylinder saves force but costs stroke.',
  },
  'mechanical/Y-4302': {
    figure: 'coolant-jet', title: 'Coolant jet',
    labels: { p: 'p', d: 'd', v: 'v' },
    caption: 'The jet should be about as fast as the wheel, or the air around the wheel throws it off.',
  },
  'mechanical/Z-9101': {
    figure: 'stringer-beam', title: 'Stringer between two stands',
    labels: { L: 'L', ao: 'a_o', Po: 'P_o', f: 'f', R: 'R' },
    caption: 'The return idlers and the weight of the stringer act in the same way and are added.',
  },
  'mechanical/Z-9103': {
    figure: 'pulley-foot-frame', title: 'Head frame from the side',
    labels: { T1: 'T_1', T2: 'T_2', h: 'h', a: 'a', x: 'x', Nr: 'N_r', Nf: 'N_f' },
    caption: 'Both strands pull towards the tail and try to lift the front feet.',
  },
  'mechanical/Z-3006': {
    figure: 'tandem-drive', title: 'Belt over two drive pulleys',
    labels: { T1: 'T_1', Tm: 'T_m', T2: 'T_2', F1: 'F_1', F2: 'F_2', a1: 'α_1', a2: 'α_2' },
    caption: 'The tight side of the second pulley is the slack side of the first.',
  },
  'mechanical/Z-5002': {
    figure: 'tube-belt', title: 'Closed belt and its flat width',
    labels: { d: 'd', h: 'h', lo: 'l_o', B: 'B' },
    caption: 'The flat belt on the right is drawn smaller.',
  },
  'mechanical/Z-5006': {
    figure: 'cleat-pockets', title: 'Material in front of the cleats',
    labels: { dl: 'δ', hc: 'h_c', ac: 'a_c', be: 'β', v: 'v' },
    caption: 'The surface starts at the edge of the cleat and rises at the surcharge angle.',
  },
  'mechanical/Z-9201': {
    figure: 'pull-cord', title: 'Cord pulled aside between two eyes',
    labels: { se: 's_e', y: 'y', F: 'F_h', T: 'T_c', xs: 'x_s' },
    caption: 'The extra length of the triangle is the travel of the switch.',
  },
  'mechanical/Z-3111': {
    figure: 'ramp-shapes', title: 'Acceleration over time',
    labels: { T: 'T', a0: 'a_m' },
    caption: 'All four shapes give the same change of speed, so their areas are equal.',
  },
  'mechanical/Z-9106': {
    figure: 'belt-wind', title: 'Empty belt in the wind',
    labels: { v: 'v_w', fL: 'f_L', fG: 'f_G', B: 'B' },
    caption: 'The lift may act nearer to the windward edge and then turns the belt over about the other one.',
  },
  'mechanical/Z-5101': {
    figure: 'slider-bed-belt', title: 'Belt on a slider bed',
    labels: { m: 'm', F1: 'F_1', F2: 'F_2', dA: 'd_A', v: 'v', muT: 'μ_T' },
    caption: 'Only the upper strand slides on the bed; the lower one runs on rollers.',
  },
  'mechanical/Z-5105': {
    figure: 'fitted-belt-loop', title: 'Belt at rest and its take-up',
    labels: { X: 'X', F: 'F' },
    caption: 'At rest the pull is the same all round the belt.',
  },
  'mechanical/Z-5106': {
    figure: 'drum-shaft-load', title: 'Drive drum with its shaft load',
    labels: { F1: 'F_1', F2: 'F_2', FW: 'F_WA', b: 'β' },
    caption: 'The shaft load is the vector sum of the two belt pulls.',
  },
  'mechanical/Z-5108': {
    figure: 'belt-sag-rollers', title: 'Belt between two support rollers',
    labels: { ls: 'l_s', m0: 'm_0', F: 'F' },
    caption: 'A higher pull or a shorter spacing gives less sag.',
  },
  'mechanical/Z-4207': {
    figure: 'belt-layers', title: 'Layers of a belt',
    labels: { t1: 't_1', tk: 't_k', t2: 't_2', t: 't', B: 'B' },
    caption: 'The thickness is drawn much larger than the width.',
  },
  'mechanical/Z-6109': {
    figure: 'vertical-screw', title: 'Screw in its casing',
    labels: { D: 'D', S: 'S', n: 'n', vz: 'v_z' },
    caption: 'Friction at the casing keeps the material from turning as fast as the screw.',
  },
  'mechanical/Z-9005': {
    figure: 'chevron-pile', title: 'Pile built in layers',
    labels: { A: 'A', A1: 'A_1', Q: 'Q' },
    caption: 'The stacker travels along the pile, at right angles to the picture, and adds one layer in each pass.',
  },
  'mechanical/Z-9007': {
    figure: 'bucket-wheel', title: 'Wheel in front of the pile',
    labels: { D: 'D', n: 'n', Fu: 'F_u' },
    caption: 'The digging force of the pile acts on the cutting circle against the rotation.',
  },
  'mechanical/Z-9012': {
    figure: 'yard-machine-tipping', title: 'Loads about the tipping axis',
    labels: { Gm: 'G_m', f: 'f', PV: 'P_V', a: 'a', PH: 'P_H', h: 'h' },
    caption: 'The red triangle marks the tipping axis at the outer rail.',
  },
  'mechanical/Z-4105': {
    figure: 'pulley-shaft-hubs', title: 'Pulley shaft and its bent line',
    labels: { F: 'F', T: 'T', c: 'c', L: 'L', d: 'd', dL: 'd_L', th: 'θ' },
    caption: 'Between the hubs the bending moment stays the same.',
  },
  'mechanical/Z-4304': {
    figure: 'winch-take-up', title: 'Winch and rope in four parts',
    labels: { FT: 'F_T', Sz: 'S_z', X: 'X', D: 'D' },
    caption: 'Each sheave adds friction, so the rope pull is highest at the winch while the belt is tensioned.',
  },
  'mechanical/Z-4505': {
    figure: 'tramp-metal-detector', title: 'From the detector to the stop point',
    labels: { v: 'v', L: 'L_min', xs: 'x_s', e: 'e' },
    caption: 'The object runs on while the detector, the switch and the belt react.',
  },
  'mechanical/Z-4506': {
    figure: 'weigh-span-alignment', title: 'Weighed idlers out of line',
    labels: { a: 'a', dh: 'd_h', T: 'T', Fm: 'F_m', Lw: 'L_w' },
    caption: 'The belt tension presses on idlers that stand too high; the height is drawn much too large.',
  },
  'mechanical/Z-9203': {
    figure: 'belt-run-back', title: 'Belt running back',
    labels: { L: 'L', H: 'H', qG: 'q_G', F0: 'F_0', x: 'x_m' },
    caption: 'The load leaves at the tail, so the pull falls until friction balances it.',
  },
  'mechanical/Z-1105': {
    figure: 'stopping-pair', title: 'Two belts stop at the same moment',
    labels: { ms: 'm_s' },
    caption: 'The shaded area is what the first belt brings and the next one no longer takes away.',
  },
  'mechanical/Z-3110': {
    figure: 'coasting-with-flywheel', title: 'Speed while coasting',
    labels: { v: 'v', t0: 't_0', tc: 't_c', sc: 's_c' },
    caption: 'The area below the line is the distance.',
  },
  'mechanical/Z-4411': {
    figure: 'spiral-chute-load', title: 'Load on a spiral chute',
    labels: { R: 'R', v: 'v_1', H: 'H', al: 'α' },
    caption: 'The faster the load, the harder it presses on the outer guard, and this friction limits its speed.',
  },
  'mechanical/Z-5110': {
    figure: 'knife-edge-belt', title: 'Belt around a fixed nose',
    labels: { F1: 'F_1', F2: 'F_2', FN: 'F_N', v: 'v', r: 'r', be: 'β' },
    caption: 'The radius of the nose is drawn much too large.',
  },
  'mechanical/Z-5502': {
    figure: 'carrier-spacing', title: 'Hanging loads on a slope and in a bend',
    labels: { p2: 'p_2', l: 'l', al: 'α', p3: 'p_3', Rb: 'R' },
    caption: 'Spacings count along the track. In the bend the inner corners come closest.',
  },
  'mechanical/Z-6104': {
    figure: 'screw-coupling', title: 'End of a screw pipe with its coupling shaft',
    labels: { Do: 'D_o', Di: 'D_i', d: 'd', db: 'd_b', T: 'T', Fa: 'F_a' },
    caption: 'Each bolt is sheared in two planes, one at each side of the shaft.',
  },
  'mechanical/Z-6202': {
    figure: 'feeder-screw-pitch', title: 'Screw below a bin outlet',
    labels: { q: 'q', S0: 'S_0', SL: 'S_L', L: 'L', D: 'D', Q: 'Q' },
    caption: 'The growing pitch makes room for more material at every turn.',
  },
  'mechanical/Z-6405': {
    figure: 'pan-impact', title: 'Pan with its layer and a falling lump',
    labels: { L: 'L', hm: 'h_m', hf: 'h_f', mS: 'm_S', y: 'y' },
    caption: 'The dashed line is the bent pan, drawn much too deep.',
  },
  'mechanical/Z-6509': {
    figure: 'elevator-throw', title: 'Material leaves the buckets at the head',
    labels: { th: 'θ', n: 'n', H: 'H', XL: 'X_L' },
    caption: 'The inner path must clear the falling buckets and the lip of the chute.',
  },
  'mechanical/Z-7008': {
    figure: 'crank-trough', title: 'Trough driven by a crank through a spring',
    labels: { a: 'a', m: 'm', kd: 'k_d', k: 'k', e: 'e', n: 'n', Fd: 'F_d' },
    caption: 'Near resonance the carrying springs supply most of the inertia force.',
  },
  'mechanical/Z-7010': {
    figure: 'magnet-feeder-gap', title: 'Electromagnetic feeder',
    labels: { m1: 'm_1', m2: 'm_2', k: 'k', de: 'δ', Fp: 'F_p', a1: 'a_1' },
    caption: 'The magnet only pulls; the springs push the trough back.',
  },
  'mechanical/Z-7013': {
    figure: 'shaken-trough-beam', title: 'Trough between two vibrating supports',
    labels: { L: 'L', a: 'a', am: 'a_m', q: 'q' },
    caption: 'The middle moves farther than the supports, more so the closer the speed is to the bending frequency.',
  },
  'mechanical/Z-4405': {
    figure: 'curved-chute-stream', title: 'Stream in a curved chute',
    labels: { R: 'R', v0: 'v_0', ve: 'v_e', H0: 'H_0', He: 'H_e' },
    caption: 'Angles count from the vertical. The stream should leave with a small vertical speed.',
  },
  'mechanical/Z-5312': {
    figure: 'pallet-chain-loops', title: 'Rollers with chain loops from roller to roller',
    labels: { m: 'm', l: 'l', t: 't', D: 'D', v: 'v', FK: 'F_K' },
    caption: 'The first loop carries the torque of all rollers behind it.',
  },
  'mechanical/Z-5503': {
    figure: 'overhead-chain-route', title: 'Track of an overhead conveyor',
    labels: { v: 'v', Tn: 'T_n', T0: 'T_0', L: 'L_j', H: 'H_j' },
    caption: 'The route is entered section by section, from behind the drive back to it.',
  },
  'mechanical/Z-5504': {
    figure: 'track-moving-loads', title: 'Track beam with a row of loads',
    labels: { L: 'L', p: 'p', P: 'P', g0: 'g_0', y: 'y', Rh: 'R' },
    caption: 'The dashed line is the bent beam, drawn much too deep.',
  },
  'mechanical/Z-6303': {
    figure: 'flight-wedge', title: 'Material in front of the flights',
    labels: { t: 't', h: 'h', de: 'δ', v: 'v' },
    caption: 'The surface lies flatter than the trough, so each space is only partly filled.',
  },
  'mechanical/Z-6304': {
    figure: 'scraper-chain-runs', title: 'Scraper chain with its two runs',
    labels: { v: 'v', FG: 'F_G', T0: 'T_0', L: 'L', qM: 'q_M' },
    caption: 'The loaded run goes to the drive. The digging force counts only for reclaimers.',
  },
  'mechanical/Z-6513': {
    figure: 'super-elevator-buckets', title: 'Elevator with large buckets between two chains',
    labels: { H: 'H', S: 'S', V: 'V', Db: 'D_b', Pt: 'P_t', Wb: 'W_b' },
    caption: 'The buckets hang close together, so that each one pours over the back of the one before.',
  },
  'mechanical/Z-6515': {
    figure: 'swing-buckets', title: 'Buckets that hang from pins',
    labels: { R: 'R', t: 't', H: 'H', v: 'v', be: 'β_b' },
    caption: 'In a bend a bucket leans; the lean is drawn too large.',
  },
  'mechanical/Z-7012': {
    figure: 'spiral-lift-hops', title: 'Grain on a climbing, vibrating track',
    labels: { al: 'α_T', be: 'β', r: 'r', v: 'v_m' },
    caption: 'A spiral track unrolls into such a slope.',
  },
  'mechanical/Z-7103': {
    figure: 'table-feeder-cone', title: 'Rotary table feeder with its plough',
    labels: { Ds: 'D_s', h: 'h', be: 'β', r: 'r', R1: 'R_1', DT: 'D_T', n: 'n' },
    caption: 'The plough takes the part of the cone that lies outside its tip.',
  },
  'mechanical/Z-8303': {
    figure: 'venturi-feeder-jet', title: 'Venturi feeder below a hopper',
    labels: { p1: 'p_1', dt: 'd_t', vt: 'v_t', MS: 'M_S', D: 'D', v2: 'v_2', p2: 'p_2' },
    caption: 'In the throat the pressure is as low as in the hopper; the diffuser raises it again.',
  },
  'mechanical/Z-9102': {
    figure: 'conveyor-stand-wind', title: 'Stand below a belt conveyor in side wind',
    labels: { W: 'W', V: 'V', hW: 'h_W', h: 'h', b: 'b', N1: 'N_1', N2: 'N_2', Db: 'D' },
    caption: 'With the diagonal the posts are only pressed. Without it they bend at their feet.',
  },
  'mechanical/Z-3401': {
    figure: 'curve-idler-forces', title: 'Belt on banked idlers in a curve',
    labels: { FT: 'F_T', FH: 'F_H', la: 'λ', be: 'β', Fi: 'F_i', Fc: 'F_c', Fo: 'F_o' },
    caption: 'The inside of the curve is on the left and is raised. Arrows show how the rolls push the belt.',
  },
  'mechanical/Z-4403': {
    figure: 'impact-plate-rebound', title: 'Grain between head pulley, plate and next belt',
    labels: { v: 'v', R: 'R', d1: 'd_1', y2: 'y_2', h2: 'h_2', x3: 'x_3', vn: 'v_n' },
    caption: 'Real material does not bounce like one grain; the path shows the limit.',
  },
  'mechanical/Z-4107': {
    figure: 'pulley-disc-bending', title: 'Pulley with two flat end discs',
    labels: { F2: 'F', a: 'a', b: 'b', d: 'd', Dh: 'D_h', Di: 'D_i', t: 't' },
    caption: 'Each disc brings half of F to the shaft. The dashed line is the bent shaft, drawn much too deep. It tilts the hubs and bends the discs.',
  },
  'mechanical/Y-1004': {
    figure: 'facing-disc', title: 'Facing towards the centre',
    labels: { D1: 'D_1', Dg: 'D_g', D2: 'D_2', n: 'n_1', f: 'f' },
    caption: 'Outside the shaded core the cutting speed is held; inside it the spindle is at its limit and the speed drops.',
  },
  'mechanical/Y-1105': {
    figure: 'rake-planes', title: 'One face, four slopes',
    labels: { k: 'κ', gx: 'γ_x', gy: 'γ_y', go: 'γ_o', la: 'λ' },
    caption: 'All four angles describe the same flat face; two of them fix the others.',
  },
  'mechanical/Y-1307': {
    figure: 'flank-wear-curve', title: 'Wear over time',
    labels: { Vx: 'V_x', T: 'T' },
    caption: 'The tool life is read where the line between two readings crosses the limit.',
  },
  'mechanical/Y-2009': {
    figure: 'parting-blade', title: 'Blade in the bar',
    labels: { w: 'w', f: 'f', D: 'D', n: 'n' },
    caption: 'The blade cuts over its full width; near the centre the cutting speed falls to nothing.',
  },
  'mechanical/Y-2402': {
    figure: 'broach-teeth', title: 'Teeth in the cut',
    labels: { l: 'L', p: 'p' },
    caption: 'All chip of a tooth has to stay in the gullet until the tooth leaves the work.',
  },
  'mechanical/Y-2404': {
    figure: 'shaper-stroke', title: 'One double stroke',
    labels: { Lw: 'L_w', le: 'l_e', Ls: 'L_s', vc: 'v_c', vr: 'v_r' },
    caption: 'Only the way forward cuts; the faster the way back, the less time is lost.',
  },
  'mechanical/Y-3006': {
    figure: 'grit-chip-room', title: 'Room between the grits',
    labels: { sg: 's_g', hg: 'h_g', vs: 'v_s', vw: 'v_w' },
    caption: 'If the chips do not fit between the grits, the wheel loads up and burns the work.',
  },
  'mechanical/Y-3008': {
    figure: 'grinding-heat', title: 'Heat in the contact',
    labels: { q: 'q', lc: 'l_c', ae: 'a_e', vw: 'v_w', Tm: 'T_m' },
    caption: 'The heat is taken as a triangle over the contact that moves along the work.',
  },
  'mechanical/Y-3103': {
    figure: 'peen-dents', title: 'Dents after one and after many passes',
    labels: { C1: 'C_1', CN: 'C_N' },
    caption: 'Each pass covers the same share of what is still free, so full coverage is never quite reached.',
  },
  'mechanical/Y-3104': {
    figure: 'almen-curve', title: 'Arc height of the strips',
    labels: { ts: 't_s', Is: 'I_s', he: 'h_e' },
    caption: 'Saturation is the time after which twice the time adds a tenth to the arc height.',
  },
  'mechanical/Y-3202': {
    figure: 'spark-circuit', title: 'Circuit and voltage of the capacitor',
    labels: { U0: 'U_0', Rc: 'R_c', C: 'C', Uc: 'U_c', Ud: 'U_d', tc: 't_c' },
    caption: 'The energy of the capacitor goes into one spark; then it is charged again.',
  },
  'mechanical/Y-3206': {
    figure: 'ecm-gap', title: 'Tool and work',
    labels: { vf: 'f', s: 'h_1', U: 'U' },
    caption: 'A wide gap dissolves slowly and closes, a narrow one dissolves fast and opens, until both meet at the steady gap.',
  },
  'mechanical/Y-3301': {
    figure: 'grain-dent', title: 'Dent of one grain',
    labels: { dg: 'd_g', de: 'δ', v: 'v' },
    caption: 'The energy of the grain is used up by the dent; brittle work breaks out further than the dent.',
  },
  'mechanical/Y-3302': {
    figure: 'ultrasonic-slurry', title: 'Tool, slurry and work',
    labels: { F: 'F', a0: 'a_0', dg: 'd_g' },
    caption: 'The force splits over the grains; a hard work and a soft tool take different dents.',
  },
  'mechanical/Y-3304': {
    figure: 'water-intensifier', title: 'Double-acting intensifier',
    labels: { po: 'p_o', pw: 'p_w', D: 'D', d: 'd', s: 's' },
    caption: 'The pressure grows by the ratio of the ring around the plunger to the plunger itself.',
  },
  'mechanical/Y-3403': {
    figure: 'plasma-bevel', title: 'Bevel cut',
    labels: { s: 's', b: 'b', be: 'β' },
    caption: 'For a bevel the length of the cut face counts, not the thickness of the plate.',
  },
  'mechanical/Y-4007': {
    figure: 'lathe-centres-forces', title: 'Forces on a shaft between centres',
    labels: { Fc: 'F_c', Fa: 'F_a', Vh: 'V_h', Vt: 'V_t', x: 'x', L: 'L', K: 'K', D: 'D' },
    caption: 'The closer the tool is to the tailstock, the more of the cut the tailstock carries.',
  },
  'mechanical/Y-5015': {
    figure: 'die-stations-plan', title: 'Stations under the slide',
    labels: { Fi: 'F_i', xi: 'x_i', F: 'F', xc: 'x_c', a: 'a', b: 'b' },
    caption: 'The sum of the forces acts at the load centre; the die should be shifted until this point lies under the middle of the press.',
  },
  'mechanical/Y-5103': {
    figure: 'bottoming-die', title: 'Bend at the bottom of the stroke',
    labels: { Fc: 'F_c', w: 'w', p: 'p' },
    caption: 'The width counts as seen along the stroke, not along the slope.',
  },
  'mechanical/Y-5111': {
    figure: 'brake-bending', title: 'Ram and bed under load',
    labels: { b: 'b', Lr: 'L_r', Lb: 'L_b', dr: 'δ_r', db: 'δ_b' },
    caption: 'Only the bend between the middle and the ends of the part has to be made up by crowning.',
  },
  'mechanical/Y-5208': {
    figure: 'ironing-pass', title: 'Wall in the ironing die',
    labels: { t0: 't_0', t1: 't_1', al: 'α', Fp: 'F_p' },
    caption: 'The punch rubs along with the wall and carries part of the load through the die.',
  },
  'mechanical/Y-5210': {
    figure: 'stroke-work-area', title: 'Work of a stroke',
    labels: { Fm: 'F_m', Wf: 'W_f' },
    caption: 'The rectangle with the mean force has the same area as the curve.',
  },
  'mechanical/Y-5304': {
    figure: 'shear-spin-cone', title: 'Blank and cone',
    labels: { t0: 't_0', t1: 't_1', al: 'α' },
    caption: 'Every ring keeps its distance from the axis; a steeper cone gets a thinner wall.',
  },
  'mechanical/Y-5306': {
    figure: 'tube-in-square-die', title: 'Tube in the die',
    labels: { p: 'p_c', rc: 'r_c' },
    caption: 'The flat sides lie against the die early; the corner needs by far the highest pressure.',
  },
  'mechanical/Y-5308': {
    figure: 'tube-seal-plunger', title: 'End of the tube',
    labels: { Fa: 'F_a', p: 'p', lg: 'l_g', Fc: 'F_c' },
    caption: 'The plunger works against the pressure, the friction in the guide and the wall itself.',
  },
  'mechanical/Y-5309': {
    figure: 'stretch-over-block', title: 'Sheet over a block',
    labels: { R: 'R', ph: 'φ', Fg: 'F_g', F0: 'F_0' },
    caption: 'Friction on the block leaves the crown with the smallest pull and the least stretch.',
  },
  'mechanical/Y-5504': {
    figure: 'shell-flat-ends', title: 'Shell with flat ends',
    labels: { Di: 'D_i', lf: 'l_f', ep: 'e_p' },
    caption: 'The dashed circle is the wanted shape; the flat ends leave a peak at the seam.',
  },
  'mechanical/Y-5509': {
    figure: 'section-three-rolls', title: 'Bar between three rolls',
    labels: { F: 'F', Fo: 'F_o', L: 'L' },
    caption: 'Under load the bar must be bent tighter than wanted because it springs back.',
  },
  'mechanical/Y-6010': {
    figure: 'press-force-curve', title: 'Allowed force over the stroke',
    labels: { Fn: 'F_n', Fa: 'F_a', F: 'F', s: 's', sn: 's_n' },
    caption: 'The point of the job must lie below the curve.',
  },
  'mechanical/Y-6108': {
    figure: 'roll-crown-sag', title: 'Rolls bend apart',
    labels: { b: 'b', L: 'L', D: 'D' },
    caption: 'A crown ground on the rolls makes up for the bend at one force only.',
  },
  'mechanical/Y-6205': {
    figure: 'extrusion-container', title: 'Billet, container and die',
    labels: { F: 'F', D0: 'D_b', L: 'L_b', A1: 'A' },
    caption: 'The last piece of the billet, the butt, stays in the container and is cut off.',
  },
  'mechanical/Y-6209': {
    figure: 'tube-plug-die', title: 'Tube between die and plug',
    labels: { t0: 't_0', t1: 't_1', al: 'α', F: 'F' },
    caption: 'Friction at a plug that stands still adds to the pull; a mandrel that moves along takes some of it away.',
  },
  'mechanical/Y-6306': {
    figure: 'oil-in-pores', title: 'Oil between the grains',
    labels: { Po: 'P_o', Pc: 'P_c' },
    caption: 'Weighing tells how much of the pore space the oil can reach.',
  },
  'mechanical/Y-1108': {
    figure: 'oblique-edge', title: 'Inclined edge from above',
    labels: { b: 'b', i: 'i', h: 'η', Fc: 'F_c', Fr: 'F_r' },
    caption: 'The edge is turned from the square to the cutting motion, so the chip pushes the tool sideways.',
  },
  'mechanical/Y-2403': {
    figure: 'broach-tooth', title: 'Tooth of a broach',
    labels: { h: 'h', t: 't', q: 'q', fz: 'f_z', s: 'σ' },
    caption: 'The force at the edge bends the tooth; the stress is largest at the root.',
  },
  'mechanical/Y-3012': {
    figure: 'centreless-contacts', title: 'Three contacts of the work',
    labels: { h: 'h', dw: 'd_w', ds: 'd_s', dr: 'd_r', g: 'γ' },
    caption: 'Work above the line of the wheel centres turns an error into one of another shape, which rounds it off.',
  },
  'mechanical/Y-4104': {
    figure: 'three-pads', title: 'Pads from above',
    labels: { N1: 'N_1', N2: 'N_2', N3: 'N_3', F: 'F', xc: 'x_c', yc: 'y_c' },
    caption: 'As long as the sum of the forces falls inside the triangle, every pad carries load.',
  },
  'mechanical/Y-4207': {
    figure: 'magnetic-chuck', title: 'Flux through the work',
    labels: { t: 't', wp: 'w_p', B: 'B', Fs: 'F_s', Fm: 'F_m' },
    caption: 'The flux must pass sideways through the work; a thin part is saturated and holds less.',
  },
  'mechanical/Y-5202': {
    figure: 'box-blank', title: 'Box and blank from above',
    labels: { A: 'A', B: 'B', a: 'a', b: 'b', R: 'R', rc: 'r_c' },
    caption: 'Walls are folded out straight; each corner gets an arc with the area of a quarter cup.',
  },
  'mechanical/Y-5302': {
    figure: 'hole-flange', title: 'Hole with a collar',
    labels: { d0: 'd_0', D: 'd_1', t: 't' },
    caption: 'All the metal between the pilot hole and the collar is stretched to the size of the collar.',
  },
  'mechanical/Y-5303': {
    figure: 'sheet-dome', title: 'Dome from a clamped sheet',
    labels: { a: 'a', h: 'h', t: 't', t0: 't_0', p: 'p', R: 'R' },
    caption: 'No sheet flows in from the rim, so the dome is paid for by its thickness.',
  },
  'mechanical/Y-5305': {
    figure: 'shear-spin-cone', title: 'Blank and cone',
    labels: { t0: 't_0', t1: 't', al: 'α' },
    caption: 'The work of the shear in each ring comes from the drive of the spindle.',
  },
  'mechanical/Y-5405': {
    figure: 'hill-locus', title: 'Yield loci',
    labels: { sx: 'σ_x', sy: 'σ_y', s0: 'σ_0', sb: 'σ_b' },
    caption: 'A large r value pushes the locus out where both stresses pull.',
  },
  'mechanical/Y-5507': {
    figure: 'tube-springback', title: 'In the tool and after release',
    labels: { R: 'R', D: 'D', dth: 'Δθ' },
    caption: 'Released, the tube opens and its radius grows.',
  },
  'mechanical/Y-5510': {
    figure: 'roll-forming-flower', title: 'Leg folded over five stands',
    labels: { a: 'a', H: 'H', L: 'L', d: 'd' },
    caption: 'The edge runs a longer way than the bend line and is stretched by the difference.',
  },
  'mechanical/Y-5511': {
    figure: 'sheet-leveller', title: 'Sheet between the rolls',
    labels: { T: 'T', dl: 'δ', F: 'F' },
    caption: 'Each roll bends the sheet the other way, past its yield point.',
  },
  'mechanical/Y-6204': {
    figure: 'can-extrusion', title: 'Can, punch and die',
    labels: { D: 'D', d: 'd', H: 'H', s: 's', F: 'F' },
    caption: 'The metal under the punch can only escape upwards and becomes the wall.',
  },
  'mechanical/Y-6302': {
    figure: 'heckel-line', title: 'Samples on a straight line',
    labels: { p: 'p', A: 'A_H', k: 'k_H' },
    caption: 'At low pressure the grains only slide together, and the points lie off the line.',
  },
  'mechanical/Y-7102': {
    figure: 'thin-wall-fill', title: 'Metal in a thin wall',
    labels: { s: 's', l: 'l', v: 'v', Td: 'T_d', Tm: 'T_m' },
    caption: 'Both faces take heat while the metal runs; it must reach the end before it freezes.',
  },
  'mechanical/Y-8007': {
    figure: 'temper-softening', title: 'Softening of martensite',
    labels: { HV: 'HV', HVq: 'HV_q', T: 'T' },
    caption: 'The curve ends at 400 °C, where other processes take over.',
  },
  'mechanical/Y-8105': {
    figure: 'layer-growth', title: 'Depth over time',
    labels: { x1: 'x_1', t1: 't_1', x: 'x', t: 't' },
    caption: 'Twice the depth takes four times as long; a hotter job grows faster.',
  },
  'mechanical/Y-9407': {
    figure: 'regular-marks', title: 'Regular marks of the same height',
    labels: { Rt: 'R_t' },
    caption: 'The same height gives a different Ra for each shape.',
  },
  'mechanical/Y-2208': {
    figure: 'deep-hole-drill', title: 'Way of the coolant',
    labels: { d: 'd', L: 'L', Q: 'Q', vf: 'v_f' },
    caption: 'The narrow duct takes the pressure; the flute needs enough speed to carry the chips.',
  },
  'mechanical/Y-2309': {
    figure: 'thread-roll-dies', title: 'Blank between two dies',
    labels: { dk: 'd_k', P: 'P_x', T: 'T_x', v: 'v' },
    caption: 'Every half turn the other die meets the ridge and presses it a little deeper.',
  },
  'mechanical/Y-2503': {
    figure: 'hob-chip-comma', title: 'Chip between two passes of the tooth',
    labels: { fa: 'f_a', T: 'T', hx: 'h_x' },
    caption: 'Each turn of the gear moves the hob on by the feed; the chip lies between the two arcs.',
  },
  'mechanical/Y-3402': {
    figure: 'beam-focus', title: 'Lens and focus',
    labels: { D: 'D', f: 'f', d0: 'd_f', z: 'z', d: 'd' },
    caption: 'A wide beam at the lens gives a small focus with little depth.',
  },
  'mechanical/Y-4008': {
    figure: 'hollow-shank-seat', title: 'Shank in the spindle',
    labels: { d: 'd', di: 'd_i', D: 'D', L: 'L', F: 'F_d' },
    caption: 'At speed the wide spindle grows more than the thin shank, and the seat loses its interference.',
  },
  'mechanical/Y-5013': {
    figure: 'fine-blanking', title: 'Three forces on the sheet',
    labels: { Fs: 'F_s', Fr: 'F_r', Fc: 'F_c', t: 't' },
    caption: 'The ring and the counter punch keep the sheet under pressure, so it shears without a crack.',
  },
  'mechanical/Y-5014': {
    figure: 'sheared-edge', title: 'Zones of the cut edge',
    labels: { t: 't', hr: 'h_r', hb: 'h_b', hf: 'h_f', hg: 'h_g', th: 'θ_f' },
    caption: 'The smooth band is sheared; below it the sheet has cracked.',
  },
  'mechanical/Y-6011': {
    figure: 'hot-stress-curves', title: 'Flow stress of steel 43CrNi',
    labels: { s: 'σ', T: 'T' },
    caption: 'Drawn with the constants of the source: a hotter and slower pass needs less force.',
  },
  'mechanical/Y-6103': {
    figure: 'sticking-roll-hill', title: 'Pressure on the arc of contact',
    labels: { h1: 'h_1', h2: 'h_2', hn: 'h_n', pm: 'p_m', l: 'l' },
    caption: 'Drawn for strip from 10 to 7 mm. Friction points to the neutral point from both sides.',
  },
  'mechanical/Y-6203': {
    figure: 'rod-extrusion-die', title: 'Punch, billet and die',
    labels: { F: 'F', D: 'D', d: 'd', a: 'α', L: 'L' },
    caption: 'A steep cone shears the metal, a slim one rubs on a long wall; the best angle lies between.',
  },
  'mechanical/Y-8104': {
    figure: 'probe-carbon-curve', title: 'Voltage and carbon',
    labels: { E: 'E', Cp: 'C_p' },
    caption: 'A few millivolts more mean much more carbon.',
  },
};
