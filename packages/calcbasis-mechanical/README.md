# calcbasis-mechanical

Mechanical engineering domain pack for [CalcBasis](https://calcbasis.com).

| ID | Calculation | Status |
| --- | --- | --- |
| `mechanical/B-01` | ISO metric thread geometry and tensile stress area | implemented, verified by test cases |
| `mechanical/B-02-short` | Torque–preload, nut-factor form `T = K·F·d` | implemented, verified by test cases |
| `mechanical/B-02-long` | Bolt torque–preload with separate thread and bearing friction (long form) | implemented, verified by test cases |
| `mechanical/B-05` | Bolt stress under working load and yield safety factor | implemented, verified by test cases |

Importing `calcbasis_mechanical` registers these calculations with the `calcbasis` engine.

Results are for reference only and must be reviewed by a qualified engineer.
