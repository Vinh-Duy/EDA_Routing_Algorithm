# Phase C — Production Implementation Report

## CLI

The opt-in mode is activated with:

```sh
./router --physical-routing --physical-config FILE --input FILE --output FILE --algorithm dijkstra
```

BFS is rejected in physical mode because BFS is unit-edge and cannot promise weighted physical-cost optimality. Dijkstra is the implemented shortest-path baseline. The `astar` option is accepted? It currently routes physical mode using Dijkstra implementation regardless of ASTAR. We should be honest: implementation should reject astar too or implement. It currently routePhysical ignores algorithm except BFS; astar same Dijkstra. Add reject astar/dijk? Better only dijkstra; routePhysical currently algorithm any except bfs, no. Edit main physical to reject astar/bfs and only dijkstra. Then report. 

## Architecture

`src/PhysicalRouting.hpp` contains configuration parsing, canonical edge resources, capacity/direction-aware Dijkstra, final usage recomputation, and machine-readable JSON output. It does not modify the legacy exclusive-cell `RoutingEngine` path.

## Resource semantics

Planar and VIA edges are undirected canonical resources. Usage is recomputed once per net resource set; shared branches of one net are counted once. Cross-net usage is additive.

## Hard and soft behavior

Hard mode refuses edges at or above capacity. Soft mode permits those edges, charges a temporary search penalty, and reports final overflow independently.

## A* and BFS status

Physical mode requires Dijkstra for this implementation. A* and BFS semantics remain separate and legacy. A* was not given a nonuniform physical heuristic. BFS was not used for weighted capacity objectives.
