#ifndef NEGOTIATED_ROUTING_HPP
#define NEGOTIATED_ROUTING_HPP
#include "PhysicalRouting.hpp"
#include <chrono>
#include <ctime>
#include <sstream>
#include <iomanip>

enum class CongestionVariant { D0, D1, D2, D3 };

struct CongestionConfig {
    CongestionVariant variant=CongestionVariant::D0;
    Cost alpha=100;
    Cost beta=50;
    int max_iterations=10;
    double runtime_budget_ms=1000.0;
    bool reverse_net_order=false;
    std::size_t selective_limit=64;
};

struct CongestionQuality {
    int unrouted=0;
    Cost total_overflow=0;
    Cost max_overflow=0;
    Cost objective=0;
    Cost wirelength=0;
    Cost vias=0;
    bool valid=false;
};

struct CongestionRun {
    std::string variant="d0";
    std::string termination_reason="iteration_limit";
    int attempts=0;
    int completed_iterations=0;
    std::uint64_t reroute_attempts=0;
    std::uint64_t successful_reroutes=0;
    std::uint64_t failed_reroutes=0;
    std::uint64_t nodes_expanded=0;
    std::uint64_t edges_examined=0;
    std::uint64_t searches=0;
    double runtime_ms=0;
    CongestionQuality initial;
    CongestionQuality final;
    CongestionQuality incumbent;
    std::vector<PhysicalNetResult> nets;
    std::vector<std::string> trace;
    std::vector<std::map<std::string,Cost>> history_trace;
};

inline CongestionQuality congestionQuality(const Layout& l,const PhysicalConfig& pc,
                                           const std::vector<PhysicalNetResult>& nets) {
    CongestionQuality q;
    q.valid=!nets.empty() && nets.size()==l.nets.size();
    std::map<std::string,int> usage;
    for (const auto& net:nets) {
        if (!net.routed) { ++q.unrouted; q.valid=false; continue; }
        std::set<std::string> resources;
        for (const auto& edge:net.edges) {
            resources.insert(physicalResourceKey(edge.first,edge.second));
            if (edge.first.z==edge.second.z) ++q.wirelength;
            else ++q.vias;
            if (edge.first.z!=edge.second.z) q.objective+=pc.via;
            else {
                bool horizontal=edge.first.y!=edge.second.y;
                Cost cost=horizontal?pc.horizontal:pc.vertical;
                auto d=pc.directions.find(edge.first.z);
                if (d!=pc.directions.end() &&
                    ((d->second=="horizontal"&&!horizontal)||(d->second=="vertical"&&horizontal)))
                    cost+=pc.nonpreferred;
                q.objective+=cost;
            }
        }
        for (const auto& resource:resources) ++usage[resource];
    }
    q.valid=q.valid && q.unrouted==0;
    for (const auto& entry:usage) {
        Cost overflow=entry.second>physicalCapacity(pc,entry.first)
            ? entry.second-physicalCapacity(pc,entry.first):0;
        q.total_overflow+=overflow;
        q.max_overflow=std::max(q.max_overflow,overflow);
    }
    if (pc.mode=="hard" && q.total_overflow!=0) q.valid=false;
    return q;
}

inline bool congestionQualityLess(const CongestionQuality& a,const CongestionQuality& b) {
    if (!b.valid) return a.valid;
    if (!a.valid) return false;
    if (a.unrouted!=b.unrouted) return a.unrouted<b.unrouted;
    if (a.total_overflow!=b.total_overflow) return a.total_overflow<b.total_overflow;
    if (a.max_overflow!=b.max_overflow) return a.max_overflow<b.max_overflow;
    if (a.objective!=b.objective) return a.objective<b.objective;
    if (a.wirelength!=b.wirelength) return a.wirelength<b.wirelength;
    return a.vias<b.vias;
}


inline bool checkedDynamicCost(Cost base,Cost present,Cost history,Cost& result) {
    if (base<0 || present<0 || history<0) return false;
    if (base>std::numeric_limits<Cost>::max()-present) return false;
    Cost withPresent=base+present;
    if (withPresent>std::numeric_limits<Cost>::max()-history) return false;
    result=withPresent+history;
    return true;
}

inline PhysicalNetResult routeOneCongested(const Layout& l,const PhysicalConfig& pc,
                                           const Net3D& net,const std::map<std::string,int>& usage,
                                           const std::map<std::string,Cost>& history,
                                           const CongestionConfig& cc,
                                           std::uint64_t& nodes,std::uint64_t& edges,
                                           std::uint64_t& searches) {
    PhysicalNetResult result; result.name=net.name;
    std::vector<Point3D> terminals=net.terminals.empty()
        ? std::vector<Point3D>{net.src,net.dst}:net.terminals;
    std::vector<bool> own(l.cells.size(),false);
    std::set<std::string> ownResources;
    std::vector<std::pair<Point3D,Point3D>> netEdges;
    bool complete=!terminals.empty();
    if (complete && !physicalLegal(l,pc,terminals.front(),net)) complete=false;
    if (complete) own[l.index(terminals.front())]=true;

    for (Point3D terminal:terminals) {
        if (!complete) break;
        if (!physicalLegal(l,pc,terminal,net)) { complete=false; break; }
        if (own[l.index(terminal)]) continue;
        const int target=l.index(terminal);
        std::vector<Cost> best(l.cells.size(),std::numeric_limits<Cost>::max());
        std::vector<int> parent(l.cells.size(),-1);
        using Entry=std::pair<Cost,int>;
        std::priority_queue<Entry,std::vector<Entry>,std::greater<Entry>> open;
        for (std::size_t i=0;i<own.size();++i) if (own[i]) {
            best[i]=0; open.emplace(0,static_cast<int>(i));
        }
        ++searches;
        int goal=-1;
        while (!open.empty()) {
            auto [distance,id]=open.top(); open.pop();
            if (distance!=best[id]) continue;
            ++nodes;
            if (id==target) { goal=id; break; }
            Point3D p=l.point(id);
            for (Point3D q:neighbors(p)) {
                if (!physicalLegal(l,pc,q,net)) continue;
                ++edges;
                int next=l.index(q);
                std::string resource=physicalResourceKey(p,q);
                int used=usage.count(resource)?usage.at(resource):0;
                bool sameNetResource=ownResources.count(resource)!=0;
                if (pc.mode=="hard" && !sameNetResource && used>=physicalCapacity(pc,resource)) continue;

                Cost base=pc.via;
                if (p.z==q.z) {
                    bool horizontal=p.y!=q.y;
                    base=horizontal?pc.horizontal:pc.vertical;
                    auto d=pc.directions.find(p.z);
                    if (d!=pc.directions.end() &&
                       ((d->second=="horizontal"&&!horizontal)||(d->second=="vertical"&&horizontal)))
                        base=base+pc.nonpreferred;
                }
                Cost present=0;
                if (!sameNetResource && cc.alpha>0) {
                    long long prospective=(long long)used+1-(long long)physicalCapacity(pc,resource);
                    prospective=prospective>0?prospective:0;
                    if (prospective>std::numeric_limits<long long>::max()/std::max<Cost>(1,cc.alpha)) { complete=false; break; }
                    present=(Cost)prospective*(Cost)cc.alpha;
                }
                Cost historical=history.count(resource)?history.at(resource):0;
                Cost effective=0;
                if (!checkedDynamicCost(base,present,historical,effective)) { complete=false; break; }
                if (distance>std::numeric_limits<Cost>::max()-effective) { complete=false; break; }
                Cost candidate=distance+effective;
                if (candidate<best[next]) { best[next]=candidate; parent[next]=id; open.emplace(candidate,next); }
            }
            if (!complete) break;
        }
        if (!complete || goal<0) { complete=false; break; }

        std::vector<Point3D> path;
        for (int id=goal,steps=0;id>=0&&steps<(int)l.cells.size();++steps) {
            path.push_back(l.point(id));
            if (own[id]) break;
            id=parent[id];
        }
        if (path.empty() || !own[l.index(path.back())]) { complete=false; break; }
        std::reverse(path.begin(),path.end());
        for (std::size_t i=1;i<path.size();++i) {
            Point3D a=path[i-1],b=path[i];
            netEdges.push_back({a,b});
            ownResources.insert(physicalResourceKey(a,b));
            own[l.index(a)]=true; own[l.index(b)]=true;
        }
    }

    if (complete) {
        std::set<std::pair<int,int>> unique;
        std::vector<std::pair<Point3D,Point3D>> dedup;
        for (const auto& edge:netEdges) {
            int ai=l.index(edge.first),bi=l.index(edge.second); if (ai>bi) std::swap(ai,bi);
            if (unique.insert({ai,bi}).second) dedup.push_back(edge);
        }
        result.edges=std::move(dedup); result.routed=true;
    } else result.routed=false;
    return result;
}

inline void commitRoutesAndUsage(const Layout& l,const PhysicalConfig& pc,
                                 std::vector<PhysicalNetResult>& nets,
                                 std::map<std::string,int>& usage) {
    (void)l; (void)pc;
    usage.clear();
    for (const auto& net:nets) if (net.routed) {
        std::set<std::string> resources;
        for (const auto& edge:net.edges) resources.insert(physicalResourceKey(edge.first,edge.second));
        for (const auto& resource:resources) ++usage[resource];
    }
}

inline CongestionRun routeCongested(const Layout& l,const PhysicalConfig& pc,
                                    const CongestionConfig& cc) {
    auto start=std::chrono::steady_clock::now();
    CongestionRun run;
    run.variant=cc.variant==CongestionVariant::D1?"d1":cc.variant==CongestionVariant::D2?"d2":cc.variant==CongestionVariant::D3?"d3":"d0";
    if (cc.variant==CongestionVariant::D0) {
        PhysicalRun d0=routePhysical(l,pc,"dijkstra");
        run.nets=d0.nets;
        run.nodes_expanded=d0.nodes_expanded; run.edges_examined=d0.edges_examined; run.searches=d0.searches;
        run.initial=congestionQuality(l,pc,run.nets); run.final=run.initial; run.incumbent=run.initial;
        run.termination_reason=run.initial.valid?"success":"iteration_limit";
        run.completed_iterations=0; run.attempts=0;
        run.runtime_ms=d0.runtime_ms;
        return run;
    }

    std::vector<PhysicalNetResult> routes(l.nets.size());
    std::map<std::string,int> usage;
    std::map<std::string,Cost> history;
    std::uint64_t nodes=0,edges=0,searches=0;
    bool initial_timeout=false;
    for (std::size_t i=0;i<l.nets.size();++i) {
        if (std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count()>cc.runtime_budget_ms) {
            initial_timeout=true; break;
        }
        std::size_t n=cc.reverse_net_order?l.nets.size()-1-i:i;
        routes[n]=routeOneCongested(l,pc,l.nets[n],usage,history,cc,nodes,edges,searches);
        if (routes[n].routed) {
            std::set<std::string> resources;
            for (const auto& edge:routes[n].edges) resources.insert(physicalResourceKey(edge.first,edge.second));
            for (const auto& resource:resources) ++usage[resource];
        }
        // Initial routing is not a reroute operation.
    }
    commitRoutesAndUsage(l,pc,routes,usage);
    run.initial=congestionQuality(l,pc,routes);
    run.incumbent=run.initial;
    if (initial_timeout) run.termination_reason="runtime_limit";
    std::vector<PhysicalNetResult> incumbent=routes;
    if (initial_timeout) {
        run.nets=incumbent;
        run.final=congestionQuality(l,pc,routes);
        run.nodes_expanded=nodes; run.edges_examined=edges; run.searches=searches;
        run.runtime_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
        return run;
    }

    std::set<std::string> seenStates;
    std::string stateSignature;
    for (int iteration=1;iteration<=cc.max_iterations;++iteration) {
        ++run.attempts;
        if (std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count()>cc.runtime_budget_ms) {
            run.termination_reason="runtime_limit"; break;
        }
        bool anyConflict=false;
        if (cc.variant==CongestionVariant::D3) {
            std::map<std::string,int> overflowUsage;
            for (const auto& entry:usage) if (entry.second>physicalCapacity(pc,entry.first)) {
                overflowUsage[entry.first]=entry.second; anyConflict=true;
            }
            if (!anyConflict) {
                bool incomplete=false; for (const auto& route:routes) if (!route.routed) incomplete=true;
                if (!incomplete) { run.termination_reason="zero_overflow"; ++run.completed_iterations; break; }
            }

            std::set<std::size_t> selected;
            for (const auto& conflict:overflowUsage) {
                for (std::size_t i=0;i<routes.size();++i) if (routes[i].routed) {
                    for (const auto& edge:routes[i].edges)
                        if (physicalResourceKey(edge.first,edge.second)==conflict.first) selected.insert(i);
                }
            }
            for (std::size_t i=0;i<routes.size();++i) if (!routes[i].routed) selected.insert(i);
            std::vector<std::size_t> order(selected.begin(),selected.end());
            if (cc.reverse_net_order) std::reverse(order.begin(),order.end());
            if (order.size()>cc.selective_limit) order.resize(cc.selective_limit);

            for (std::size_t n:order) {
                run.trace.push_back("iteration="+std::to_string(iteration)+" selected="+l.nets[n].name);
                std::vector<PhysicalNetResult> snapshot=routes;
                std::map<std::string,int> snapshotUsage=usage;
                routes[n].routed=false; routes[n].edges.clear();
                commitRoutesAndUsage(l,pc,routes,usage);
                PhysicalNetResult candidate=routeOneCongested(l,pc,l.nets[n],usage,history,cc,nodes,edges,searches);
                ++run.reroute_attempts;
                if (candidate.routed) { routes[n]=std::move(candidate); ++run.successful_reroutes; }
                else { routes=snapshot; usage=snapshotUsage; ++run.failed_reroutes; }
                commitRoutesAndUsage(l,pc,routes,usage);
            }
        } else {
            routes.assign(l.nets.size(),PhysicalNetResult{});
            usage.clear();
            for (std::size_t i=0;i<l.nets.size();++i) {
                std::size_t n=cc.reverse_net_order?l.nets.size()-1-i:i;
                routes[n]=routeOneCongested(l,pc,l.nets[n],usage,history,cc,nodes,edges,searches);
                ++run.reroute_attempts;
                if (routes[n].routed) ++run.successful_reroutes; else ++run.failed_reroutes;
                if (routes[n].routed) {
                    std::set<std::string> resources;
                    for (const auto& edge:routes[n].edges) resources.insert(physicalResourceKey(edge.first,edge.second));
                    for (const auto& resource:resources) ++usage[resource];
                }
            }
            commitRoutesAndUsage(l,pc,routes,usage);
        }

            ++run.completed_iterations;
        run.trace.push_back("iteration="+std::to_string(iteration)+" reroutes="+std::to_string(run.reroute_attempts)+" failed="+std::to_string(run.failed_reroutes)+" usage="+std::to_string(usage.size()));
        CongestionQuality current=congestionQuality(l,pc,routes);
        if (!run.incumbent.valid || congestionQualityLess(current,run.incumbent)) {
            run.incumbent=current; incumbent=routes;
        }

        if (cc.variant==CongestionVariant::D2) {
            std::map<std::string,int> finalUsage;
            commitRoutesAndUsage(l,pc,routes,finalUsage);
            for (const auto& entry:finalUsage) {
                int capacity=physicalCapacity(pc,entry.first);
                Cost overflow=entry.second>capacity?(Cost)(entry.second-capacity):0;
                if (overflow>0) {
                    if (overflow>std::numeric_limits<Cost>::max()/std::max<Cost>(1,cc.beta)) { run.termination_reason="cost_limit"; break; }
                    Cost increment=cc.beta*overflow;
                    Cost previous=history.count(entry.first)?history.at(entry.first):0;
                    if (previous>std::numeric_limits<Cost>::max()-increment) { run.termination_reason="cost_limit"; break; }
                    history[entry.first]=previous+increment;
                }
            }
            run.history_trace.push_back(history);
        }

        CongestionQuality currentAfter=congestionQuality(l,pc,routes);
        stateSignature.clear();
        for (const auto& entry:usage) stateSignature+=entry.first+":"+std::to_string(entry.second)+";";
        for (const auto& route:routes) {
            stateSignature+=route.name+":"+(route.routed?"1":"0")+":";
            for (const auto& edge:route.edges)
                stateSignature+=physicalResourceKey(edge.first,edge.second)+",";
            stateSignature+=";";
        }
        if (cc.variant==CongestionVariant::D2)
            for (const auto& entry:history) stateSignature+=entry.first+"=h"+std::to_string(entry.second)+";";
        if (seenStates.count(stateSignature)) { run.termination_reason="oscillation"; break; }
        seenStates.insert(stateSignature);
        if (currentAfter.valid && currentAfter.total_overflow==0) { run.termination_reason="success"; break; }
    }
    if (run.termination_reason=="iteration_limit" && run.attempts>=cc.max_iterations) run.termination_reason="iteration_limit";
    run.nets=incumbent;
    run.final=congestionQuality(l,pc,routes);
    run.nodes_expanded=nodes; run.edges_examined=edges; run.searches=searches;
    run.runtime_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
    return run;
}

inline void writeCongestionRun(const std::string& filename,const Layout& l,const PhysicalConfig& pc,
                               const CongestionRun& run) {
    std::ofstream out(filename);
    if (!out) throw std::runtime_error("Cannot open congestion output: "+filename);
    auto writeQuality=[&](const CongestionQuality& q) {
        out<<"{\"valid\":"<<std::boolalpha<<q.valid<<std::noboolalpha
           <<",\"unrouted\":"<<q.unrouted
           <<",\"total_overflow\":"<<q.total_overflow
           <<",\"max_overflow\":"<<q.max_overflow
           <<",\"objective\":"<<q.objective
           <<",\"wirelength\":"<<q.wirelength
           <<",\"vias\":"<<q.vias<<"}";
    };
    out<<"{\n  \"schema_version\": 4,\n";
    out<<"  \"routing_mode\": \"physical_capacity\",\n";
    out<<"  \"mode\": \""<<pc.mode<<"\",\n";
    out<<"  \"variant\": \""<<run.variant<<"\",\n";
    out<<"  \"algorithm\": \""<<(run.variant=="d0"?"dijkstra":"negotiated_dijkstra")<<"\",\n";
    out<<"  \"success\": "<<std::boolalpha<<(run.incumbent.valid&&run.incumbent.unrouted==0&&run.incumbent.total_overflow==0)<<std::noboolalpha<<",\n";
    out<<"  \"termination_reason\": \""<<run.termination_reason<<"\",\n";
    out<<"  \"dimensions\": ["<<l.layers<<","<<l.rows<<","<<l.cols<<"],\n";
    out<<"  \"configuration\": {\"present_alpha\":"<<pc.congestion_alpha
       <<",\"history_beta\":"<<pc.congestion_beta
       <<",\"max_iterations\":"<<pc.congestion_max_iterations
       <<",\"runtime_budget_ms\":"<<pc.congestion_runtime_budget_ms
       <<",\"net_order\":\""<<pc.net_order<<"\",\"selective_limit\":"<<pc.selective_limit<<"},\n";
    out<<"  \"metrics\": {\"attempted_iterations\":"<<run.attempts
       <<",\"completed_iterations\":"<<run.completed_iterations
       <<",\"reroute_attempts\":"<<run.reroute_attempts
       <<",\"successful_reroutes\":"<<run.successful_reroutes
       <<",\"failed_reroutes\":"<<run.failed_reroutes
       <<",\"nodes_expanded\":"<<run.nodes_expanded
       <<",\"edges_examined\":"<<run.edges_examined
       <<",\"search_count\":"<<run.searches
       <<",\"runtime_ms\":"<<run.runtime_ms
       <<",\"initial_quality\":"; writeQuality(run.initial);
    out<<",\"final_quality\":"; writeQuality(run.final);
    out<<",\"incumbent_quality\":"; writeQuality(run.incumbent);
    out<<",\"wirelength\":"<<run.incumbent.wirelength
       <<",\"via_count\":"<<run.incumbent.vias
       <<",\"objective\":"<<run.incumbent.objective
       <<",\"total_overflow\":"<<run.incumbent.total_overflow
       <<",\"max_overflow\":"<<run.incumbent.max_overflow
       <<",\"unrouted_nets\":"<<run.incumbent.unrouted<<"},\n";
    out<<"  \"nets\": [";
    for (std::size_t n=0;n<run.nets.size();++n) {
        if(n) out<<",";
        const auto& net=run.nets[n];
        out<<"{\"name\":\""<<net.name<<"\",\"routed\":"<<std::boolalpha<<net.routed<<std::noboolalpha<<",\"edges\":[";
        for(std::size_t e=0;e<net.edges.size();++e){
            if(e) out<<",";
            const auto& edge=net.edges[e];
            out<<"[{\"z\":"<<edge.first.z<<",\"x\":"<<edge.first.x<<",\"y\":"<<edge.first.y
               <<"},{\"z\":"<<edge.second.z<<",\"x\":"<<edge.second.x<<",\"y\":"<<edge.second.y<<"}]";
        }
        out<<"]}";
    }
    out<<"],\n  \"trace\": [";
    for(std::size_t i=0;i<run.trace.size();++i){ if(i) out<<","; out<<"\""<<run.trace[i]<<"\""; }
    out<<"]\n}\n";
    out.close();
    if (!out) throw std::runtime_error("Failed writing congestion output: "+filename);
}
#endif
