# Phase E Multi-Net — Final Results

## Primary result

On 36 certified feasible layouts, D0, D1, D2, and D3 each achieved a layout-observation complete zero-overflow rate of **1.000**. Paired layout differences were zero for:

- D1 versus D0: absolute effect 0.000, 95% layout-bootstrap interval [0.000, 0.000]
- D2 versus D1: 0.000, [0.000, 0.000]
- D3 versus D2: 0.000, [0.000, 0.000]

Thus the negotiated-congestion variants showed no routing-feasibility or quality benefit on this certified feasible population.

## Computational effort

For certified feasible layouts:

| Variant | Mean nodes | Mean reroute attempts | Mean runtime ms | Mean objective |
|---|---:|---:|---:|---:|
| D0 | 304.667 | 0 | 4.303 | 71.333 |
| D1 | 609.333 | 3.500 | 7.114 | 71.333 |
| D2 | 609.333 | 3.500 | 8.192 | 71.333 |
| D3 | 304.667 | 0 | 3.850 | 71.333 |

D1/D2 approximately doubled expanded nodes and rerouted all 36 feasible layouts without improving quality. D3 preserved D0 work and quality in this population.

## Separate populations

- **Certified infeasible:** no variant found a complete route; mean unrouted nets were 2.667 per observation and overflow remained zero. D0 used 38.5 mean nodes; D1/D2/D3 used 115.5.
- **Unknown feasibility:** each variant achieved 50% complete zero-overflow routing and 50% legitimate incompleteness; no correctness claim is made for feasibility or mathematical infeasibility.
- **All layouts:** zero-overflow and complete routing rates were 81.25% for all variants. Mean objective and wirelength were identical across variants.

## Secondary findings

Every observation had zero maximum and total overflow. No timeout, process error, infrastructure error, validator error, or incomplete ledger entry remained. Differences therefore concern routing completeness, reroute work, node expansion, search count, runtime, and route quality rather than overflow relief.

The completed single-net campaign and aborted forensic evidence remain separate and are not pooled into these results.
