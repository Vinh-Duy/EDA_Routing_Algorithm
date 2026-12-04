#ifndef ROUTING_ENGINE_HPP
#define ROUTING_ENGINE_HPP
#include "RouteValidation.hpp"
#include "Search3D.hpp"
#include <chrono>
#include <map>
#include <set>
#include <sstream>

enum class NetOrder { Numeric, Reverse };
enum class TerminalOrder { Input, Nearest };
enum class NearestSelector { Repeated, MultiSource };
enum class LookaheadMode { Off, Path, Attachment };

struct LookaheadConfig {
    std::size_t max_candidate_count=16;
    std::size_t max_attachment_candidates=8;
    std::size_t max_alternative_paths_per_attachment=4;
    Cost max_immediate_cost_excess=0;
    std::size_t max_candidate_generation_work=2048;
    std::size_t max_rollout_work=128;
};

struct LookaheadCandidateRecord {
    Point3D terminal{};
    Point3D attachment{};
    Path path;
    std::string path_edge_hash;
    Cost immediate_search_cost=0;
    Cost incremental_physical_cost=0;
    Cost final_physical_cost=0;
    bool rollout_success=false;
    bool selected=false;
    std::string rejection_reason;
};
struct RoutingRun {
    std::vector<Path> paths;
    std::vector<RouteTree3D> trees;
    std::vector<Cost> search_costs;
    std::vector<int> search_counts;
    std::vector<std::vector<Point3D>> attached_terminals;
    std::uint64_t selection_dijkstra_runs=0;
    std::uint64_t selection_settled_vertices=0;
    std::uint64_t selection_edges_examined=0;
    std::uint64_t selection_heap_pushes=0;
    std::uint64_t selection_heap_pops=0;
    std::uint64_t route_searches=0;
    std::uint64_t route_nodes_expanded=0;
    std::uint64_t lookahead_candidates=0;
    std::uint64_t lookahead_rollouts=0;
    std::uint64_t lookahead_rollout_searches=0;
    std::uint64_t lookahead_work=0;
    double lookahead_generation_runtime_ms=0;
    double lookahead_evaluation_runtime_ms=0;
    double lookahead_rollout_runtime_ms=0;
    double validation_runtime_ms=0;
    double selection_runtime_ms=0;
    double route_runtime_ms=0;
    Cost search_cost_total=0;
    Validation validation;
    int passes=0;
    std::uint64_t expanded=0;
    double runtime_ms=0;
    std::string termination_reason="iteration_limit";
    std::string net_order="numeric";
    std::string terminal_order="input";
    std::string nearest_selector="multisource";
    std::string lookahead="off";
    std::vector<std::vector<LookaheadCandidateRecord>> lookahead_records;
};
struct LookaheadCandidate {
    Path path;
    Cost search_cost=0;
    std::string rejection_reason;
};
inline bool sameUndirectedEdge(Point3D a, Point3D b, Point3D c, Point3D d) {
    return (a==c && b==d) || (a==d && b==c);
}
inline Cost physicalPathIncrement(const Path& path, const RouteTree3D& tree) {
    Cost result=0;
    for (std::size_t i=1;i<path.size();++i) {
        bool existing=false;
        for (const auto& edge:tree.edges)
            if (sameUndirectedEdge(path[i-1],path[i],edge.a,edge.b)) { existing=true; break; }
        if (!existing) result += path[i-1].z==path[i].z ? 1 : VIA_STEP_COST;
    }
    return result;
}
inline bool pathLexicographicallyLess(const Path& a, const Path& b) {
    for (std::size_t i=0;i<std::min(a.size(),b.size());++i) {
        if (a[i]!=b[i]) return pointLess(a[i],b[i]);
    }
    return a.size()<b.size();
}
inline std::string canonicalPathEdgeHash(const Path& path) {
    std::vector<std::string> edges;
    for (std::size_t i=1;i<path.size();++i) {
        Point3D a=path[i-1], b=path[i];
        if (pointLess(b,a)) std::swap(a,b);
        std::ostringstream edge;
        edge << a.z << ',' << a.x << ',' << a.y << '-'
             << b.z << ',' << b.x << ',' << b.y;
        edges.push_back(edge.str());
    }
    std::sort(edges.begin(),edges.end());
    std::ostringstream result;
    for (std::size_t i=0;i<edges.size();++i) {
        if (i) result << ';';
        result << edges[i];
    }
    return result.str();
}
inline bool lookaheadScoreLess(Cost finalCost, Cost immediate, Point3D attachment,
                               Point3D terminal, const Path& path,
                               Cost bestFinalCost, Cost bestImmediate, Point3D bestAttachment,
                               Point3D bestTerminal, const Path& bestPath) {
    if (finalCost!=bestFinalCost) return finalCost<bestFinalCost;
    if (immediate!=bestImmediate) return immediate<bestImmediate;
    if (attachment!=bestAttachment) return pointLess(attachment,bestAttachment);
    if (terminal!=bestTerminal) return pointLess(terminal,bestTerminal);
    return pathLexicographicallyLess(path,bestPath);
}
inline std::vector<LookaheadCandidate> enumerateLookaheadCandidates(
        const Layout& l, const Net3D& net, const Path& baselinePath,
        const std::vector<bool>& ownTree, const std::vector<int>& occupancy,
        const std::vector<Cost>& history, LookaheadMode mode, Cost baselineSearchCost,
        const LookaheadConfig& config) {
    if (baselinePath.empty()) return {};
    const Point3D baselineAttachment=baselinePath.front();
    struct State { Cost cost; Path path; std::vector<bool> visited; };
    auto less=[](const State& a,const State& b) {
        if (a.cost!=b.cost) return a.cost>b.cost;
        return pathLexicographicallyLess(b.path,a.path);
    };
    std::priority_queue<State,std::vector<State>,decltype(less)> open(less);
    State initial{0,{baselinePath.back()},std::vector<bool>(l.cells.size(),false)};
    initial.visited[l.index(initial.path.front())]=true;
    open.push(std::move(initial));
    const Cost limit=baselineSearchCost+config.max_immediate_cost_excess;
    std::vector<LookaheadCandidate> candidates;
    std::set<Path,decltype(&pathLexicographicallyLess)> seen(&pathLexicographicallyLess);
    std::map<int,std::size_t> pathsPerAttachment;
    std::set<int> attachments;
    std::size_t generationWork=0;
    candidates.push_back({baselinePath,baselineSearchCost,{}});
    seen.insert(baselinePath);
    attachments.insert(l.index(baselineAttachment));
    pathsPerAttachment[l.index(baselineAttachment)]=1;
    while (!open.empty() && candidates.size()<config.max_candidate_count &&
           generationWork<config.max_candidate_generation_work) {
        ++generationWork;
        State current=open.top();
        open.pop();
        const int id=l.index(current.path.back());
        if (ownTree[id]) {
            std::reverse(current.path.begin(),current.path.end());
            const int attachment=l.index(current.path.front());
            const bool allowedMode=mode==LookaheadMode::Attachment || current.path.front()==baselineAttachment;
            const bool newAttachment=attachments.count(attachment)==0;
            std::string rejection;
            if (!allowedMode) rejection="mode_filter";
            else if (newAttachment && attachments.size()>=config.max_attachment_candidates)
                rejection="attachment_limit";
            else if (pathsPerAttachment[attachment]>=config.max_alternative_paths_per_attachment)
                rejection="path_limit";
            else if (current.cost>limit) rejection="cost_limit";
            else if (!seen.insert(current.path).second) rejection="duplicate_path";
            if (rejection.empty()) {
                attachments.insert(attachment);
                ++pathsPerAttachment[attachment];
                candidates.push_back({std::move(current.path),current.cost,{}});
            } else {
                candidates.push_back({std::move(current.path),current.cost,std::move(rejection)});
            }
            continue;
        }
        if (current.cost>limit || current.path.size()>l.cells.size()) continue;
        const Point3D point=current.path.back();
        for (const Point3D next:neighbors(point)) {
            if (!l.legal(next,net)) continue;
            const int nextId=l.index(next);
            if (current.visited[nextId]) continue;
            const Cost nextCost=current.cost+edgeCost(point,next,nextId,occupancy,history,ownTree[nextId]);
            if (nextCost>limit) continue;
            State nextState=current;
            nextState.path.push_back(next);
            nextState.visited[nextId]=true;
            nextState.cost=nextCost;
            open.push(std::move(nextState));
        }
    }
    return candidates;
}
inline void addPathToTree(const Layout& l, const Path& path, RouteTree3D& tree,
                          std::vector<bool>& ownTree) {
    for (std::size_t step=1;step<path.size();++step) {
        const int a=l.index(path[step-1]), b=l.index(path[step]);
        TreeEdge3D edge{path[step-1],path[step]};
        if (b<a) std::swap(edge.a,edge.b);
        tree.edges.push_back(edge);
        ownTree[a]=true; ownTree[b]=true;
    }
}
inline void canonicalizeTree(RouteTree3D& tree) {
    std::sort(tree.edges.begin(),tree.edges.end(),[](const TreeEdge3D& a,const TreeEdge3D& b) {
        return std::tie(a.a.z,a.a.x,a.a.y,a.b.z,a.b.x,a.b.y) <
               std::tie(b.a.z,b.a.x,b.a.y,b.b.z,b.b.x,b.b.y);
    });
    tree.edges.erase(std::unique(tree.edges.begin(),tree.edges.end()),tree.edges.end());
}
inline RoutingRun routeAll(const Layout& l, const IRouter3D& router, int maxIterations,
                           NetOrder order=NetOrder::Numeric,
                           TerminalOrder terminalOrder=TerminalOrder::Input,
                           NearestSelector nearestSelector=NearestSelector::MultiSource,
                           LookaheadMode lookaheadMode=LookaheadMode::Off,
                           const LookaheadConfig& lookaheadConfig=LookaheadConfig{}) {
    if (maxIterations<1 || maxIterations>10000) throw std::invalid_argument("max-iterations must be 1..10000");
    l.validateShape();
    auto start=std::chrono::steady_clock::now();
    RoutingRun run;
    run.net_order=order==NetOrder::Reverse ? "reverse" : "numeric";
    run.terminal_order=terminalOrder==TerminalOrder::Nearest ? "nearest" : "input";
    run.nearest_selector=nearestSelector==NearestSelector::Repeated ? "repeated" : "multisource";
    run.lookahead=lookaheadMode==LookaheadMode::Path ? "steiner_path_lookahead" :
                  lookaheadMode==LookaheadMode::Attachment ? "steiner_attachment_lookahead" : "off";
    if (lookaheadMode!=LookaheadMode::Off && terminalOrder!=TerminalOrder::Nearest)
        throw std::invalid_argument("Steiner lookahead requires nearest terminal order");
    run.paths.resize(l.nets.size()); run.trees.resize(l.nets.size()); run.search_costs.resize(l.nets.size());
    run.search_counts.resize(l.nets.size()); run.attached_terminals.resize(l.nets.size());
    run.lookahead_records.resize(l.nets.size());
    std::vector<int> occupancy(l.cells.size(),0);
    std::vector<Cost> history(l.cells.size(),0);
    for (int pass=0;pass<maxIterations;++pass) {
        ++run.passes;
        // Full rip-up: all occupancy is rebuilt, never erased via display symbols.
        std::fill(occupancy.begin(),occupancy.end(),0);
        run.search_cost_total=0;
        // Keep stored net/path indices canonical; only the search schedule changes.
        for (std::size_t position=0;position<l.nets.size();++position) {
            const std::size_t n=order==NetOrder::Reverse ? l.nets.size()-1-position : position;
            const auto& net=l.nets[n];
            const std::vector<Point3D> terminals=net.terminals.empty()
                ? std::vector<Point3D>{net.src,net.dst} : net.terminals;
            run.attached_terminals[n].clear();
            RouteTree3D tree;
            std::vector<bool> ownTree(l.cells.size(),false);
            if (!terminals.empty() && l.contains(terminals.front())) ownTree[l.index(terminals.front())]=true;
            Path legacyPath;
            if (terminals.size()==2 && terminals.front()==terminals.back())
                legacyPath.push_back(terminals.front());
            Cost netSearchCost=0;
            auto addRoute=[&](Point3D terminal,const SearchResult& result) {
                if (result.search_cost>std::numeric_limits<Cost>::max()-netSearchCost ||
                    result.search_cost>std::numeric_limits<Cost>::max()-run.search_cost_total)
                    throw std::overflow_error("Accumulated route-tree search cost overflow");
                netSearchCost+=result.search_cost;
                run.search_cost_total+=result.search_cost;
                run.attached_terminals[n].push_back(terminal);
                if (terminals.size()==2) legacyPath=result.path;
                addPathToTree(l,result.path,tree,ownTree);
            };
            auto treeSources=[&]() {
                std::vector<int> sources;
                for (std::size_t cell=0;cell<ownTree.size();++cell)
                    if (ownTree[cell]) sources.push_back(static_cast<int>(cell));
                return sources;
            };
            auto accountRouteSearch=[&](const SearchResult& result) {
                ++run.route_searches;
                run.route_nodes_expanded+=result.expanded;
                run.expanded+=result.expanded;
            };
            if (terminalOrder==TerminalOrder::Input) {
                for (std::size_t t=1;t<terminals.size();++t) {
                    Point3D terminal=terminals[t];
                    if (!l.contains(terminal)) continue;
                    int target=l.index(terminal);
                    if (ownTree[target]) continue;
                    const auto routeStart=std::chrono::steady_clock::now();
                    auto result=router.routeToTree(l,net,treeSources(),target,occupancy,history,ownTree);
                    run.route_runtime_ms+=std::chrono::duration<double,std::milli>(
                        std::chrono::steady_clock::now()-routeStart).count();
                    ++run.search_counts[n];
                    accountRouteSearch(result);
                    if (!result.path.empty()) addRoute(terminal,result);
                }
            } else {
                while (true) {
                    const auto selectionStart=std::chrono::steady_clock::now();
                    const auto selection=nearestSelector==NearestSelector::Repeated
                        ? selectNearestByRepeatedDijkstra(l,net,terminals,occupancy,history,ownTree)
                        : selectNearestByMultiSourceDijkstra(l,net,terminals,treeSources(),
                                                             occupancy,history,ownTree);
                    run.selection_runtime_ms+=std::chrono::duration<double,std::milli>(
                        std::chrono::steady_clock::now()-selectionStart).count();
                    run.selection_dijkstra_runs+=selection.dijkstra_runs;
                    run.selection_settled_vertices+=selection.settled_vertices;
                    run.selection_edges_examined+=selection.edges_examined;
                    run.selection_heap_pushes+=selection.heap_pushes;
                    run.selection_heap_pops+=selection.heap_pops;
                    run.search_counts[n]+=static_cast<int>(selection.dijkstra_runs);
                    run.expanded+=selection.settled_vertices;
                    if (!selection.found) break;
                    const std::size_t selected=selection.terminal_index;
                    const auto routeStart=std::chrono::steady_clock::now();
                    auto result=router.routeToTree(l,net,treeSources(),l.index(terminals[selected]),
                                                   occupancy,history,ownTree);
                    run.route_runtime_ms+=std::chrono::duration<double,std::milli>(
                        std::chrono::steady_clock::now()-routeStart).count();
                    ++run.search_counts[n];
                    accountRouteSearch(result);
                    if (result.path.empty()) break;
                    if (lookaheadMode==LookaheadMode::Off) {
                        addRoute(terminals[selected],result);
                    } else {
                        const auto generationStart=std::chrono::steady_clock::now();
                        const auto candidates=enumerateLookaheadCandidates(
                            l,net,result.path,ownTree,occupancy,history,lookaheadMode,
                            result.search_cost,lookaheadConfig);
                        run.lookahead_generation_runtime_ms+=std::chrono::duration<double,std::milli>(
                            std::chrono::steady_clock::now()-generationStart).count();
                        run.lookahead_candidates+=candidates.size();
                        std::vector<std::size_t> recordIndexes;
                        for (const auto& candidate:candidates) {
                            run.lookahead_records[n].push_back(
                                {terminals[selected],candidate.path.front(),candidate.path,
                                 canonicalPathEdgeHash(candidate.path),candidate.search_cost,
                                 physicalPathIncrement(candidate.path,tree),0,false,false,
                                 candidate.rejection_reason});
                            recordIndexes.push_back(run.lookahead_records[n].size()-1);
                        }
                        struct Scored {
                            bool valid=false;
                            Cost finalCost=0;
                            Cost immediate=0;
                            Path path;
                            RouteTree3D tree;
                            std::vector<bool> ownTree;
                            std::vector<Point3D> attached;
                        };
                        Scored best;
                        std::size_t work=0;
                        const auto evaluationStart=std::chrono::steady_clock::now();
                        for (std::size_t candidateIndex=0;candidateIndex<candidates.size();++candidateIndex) {
                            const auto& candidate=candidates[candidateIndex];
                            if (!candidate.rejection_reason.empty()) continue;
                            if (work++>=lookaheadConfig.max_rollout_work) {
                                run.lookahead_records[n][recordIndexes[candidateIndex]].rejection_reason=
                                    "rollout_limit";
                                continue;
                            }
                            ++run.lookahead_rollouts;
                            RouteTree3D rolloutTree=tree;
                            std::vector<bool> rolloutOwnTree=ownTree;
                            addPathToTree(l,candidate.path,rolloutTree,rolloutOwnTree);
                            std::vector<Point3D> rolloutAttached{terminals[selected]};
                            bool complete=true;
                            const auto rolloutStart=std::chrono::steady_clock::now();
                            while (true) {
                                const auto sources=[&]() {
                                    std::vector<int> values;
                                    for (std::size_t cell=0;cell<rolloutOwnTree.size();++cell)
                                        if (rolloutOwnTree[cell]) values.push_back(static_cast<int>(cell));
                                    return values;
                                }();
                                const auto nextSelection=nearestSelector==NearestSelector::Repeated
                                    ? selectNearestByRepeatedDijkstra(l,net,terminals,occupancy,history,rolloutOwnTree)
                                    : selectNearestByMultiSourceDijkstra(l,net,terminals,sources,occupancy,history,rolloutOwnTree);
                                run.selection_dijkstra_runs+=nextSelection.dijkstra_runs;
                                run.selection_settled_vertices+=nextSelection.settled_vertices;
                                run.selection_edges_examined+=nextSelection.edges_examined;
                                run.selection_heap_pushes+=nextSelection.heap_pushes;
                                run.selection_heap_pops+=nextSelection.heap_pops;
                                run.search_counts[n]+=static_cast<int>(nextSelection.dijkstra_runs);
                                run.expanded+=nextSelection.settled_vertices;
                                if (!nextSelection.found) break;
                                const Point3D nextTerminal=terminals[nextSelection.terminal_index];
                                const auto nextResult=router.routeToTree(l,net,sources,l.index(nextTerminal),
                                                                          occupancy,history,rolloutOwnTree);
                                ++run.lookahead_rollout_searches;
                                ++run.route_searches;
                                run.route_nodes_expanded+=nextResult.expanded;
                                run.expanded+=nextResult.expanded;
                                ++run.search_counts[n];
                                if (nextResult.path.empty()) { complete=false; break; }
                                addPathToTree(l,nextResult.path,rolloutTree,rolloutOwnTree);
                                rolloutAttached.push_back(nextTerminal);
                                if (rolloutAttached.size()>=terminals.size()) break;
                            }
                            run.lookahead_rollout_runtime_ms+=std::chrono::duration<double,std::milli>(
                                std::chrono::steady_clock::now()-rolloutStart).count();
                            canonicalizeTree(rolloutTree);
                            const auto validationStart=std::chrono::steady_clock::now();
                            const auto checked=validateRouteTrees(l,{rolloutTree});
                            run.validation_runtime_ms+=std::chrono::duration<double,std::milli>(
                                std::chrono::steady_clock::now()-validationStart).count();
                            if (!complete || !checked.success) {
                                run.lookahead_records[n][recordIndexes[candidateIndex]].rejection_reason=
                                    complete ? "invalid_rollout" : "unreachable_rollout";
                                continue;
                            }
                            const Cost finalCost=checked.weighted_cost;
                            run.lookahead_records[n][recordIndexes[candidateIndex]].final_physical_cost=finalCost;
                            run.lookahead_records[n][recordIndexes[candidateIndex]].rollout_success=true;
                            const Cost immediate=physicalPathIncrement(candidate.path,tree);
                            const Point3D attachment=candidate.path.front();
                            const bool better=!best.valid || lookaheadScoreLess(
                                finalCost,immediate,attachment,terminals[selected],candidate.path,
                                best.finalCost,best.immediate,best.path.front(),terminals[selected],best.path);
                            if (better) best={true,finalCost,immediate,candidate.path,std::move(rolloutTree),
                                             std::move(rolloutOwnTree),std::move(rolloutAttached)};
                        }
                        run.lookahead_evaluation_runtime_ms+=std::chrono::duration<double,std::milli>(
                            std::chrono::steady_clock::now()-evaluationStart).count();
                        run.lookahead_work+=work;
                        if (best.valid) {
                            for (std::size_t i=0;i<candidates.size();++i)
                                if (candidates[i].path==best.path)
                                    run.lookahead_records[n][recordIndexes[i]].selected=true;
                            tree=std::move(best.tree); ownTree=std::move(best.ownTree);
                            run.attached_terminals[n]=std::move(best.attached);
                            break;
                        } else {
                            addRoute(terminals[selected],result);
                        }
                    }
                }
            }
            canonicalizeTree(tree);
            run.paths[n]=std::move(legacyPath); run.trees[n]=std::move(tree);
            run.search_costs[n]=netSearchCost;
            for (std::size_t cell=0;cell<ownTree.size();++cell) if (ownTree[cell]) ++occupancy[cell];
        }
        const auto validationStart=std::chrono::steady_clock::now();
        run.validation=validateRouteTrees(l,run.trees);
        run.validation_runtime_ms+=std::chrono::duration<double,std::milli>(
            std::chrono::steady_clock::now()-validationStart).count();
        if (run.validation.success) {
            run.termination_reason="success";
            break;
        }
        if (run.validation.unresolved_conflicts==0) {
            run.termination_reason="unreachable";
            break;
        }
        if (!router.respondsToCongestion()) {
            run.termination_reason="congestion_insensitive";
            break;
        }
        for (std::size_t cell=0;cell<history.size();++cell)
            if (run.validation.owners[cell].size()>1) history[cell]+=HISTORY_INCREMENT;
    }
    run.runtime_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
    return run;
}
#endif
