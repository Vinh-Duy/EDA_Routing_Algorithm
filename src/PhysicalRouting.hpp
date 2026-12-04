#ifndef PHYSICAL_ROUTING_HPP
#define PHYSICAL_ROUTING_HPP
#include "IRouter3D.hpp"
#include <fstream>
#include <sstream>
#include <map>
#include <set>
#include <queue>
#include <chrono>

struct PhysicalConfig {
    std::string mode="soft";
    std::map<int,std::string> directions;
    std::map<std::string,int> edge_capacity;
    std::set<int> blocked_vertices;
    Cost horizontal=1, vertical=1, nonpreferred=0, via=6, soft_penalty=100;
    Cost congestion_alpha=100, congestion_beta=50;
    int default_capacity=1;
    int congestion_max_iterations=10;
    double congestion_runtime_budget_ms=1000.0;
    std::string congestion_variant="d0";
    std::string net_order="numeric";
    std::size_t selective_limit=64;
    bool parsed=false;
};

struct PhysicalNetResult {
    std::string name;
    bool routed=false;
    std::vector<Point3D> path;
    std::vector<std::pair<Point3D,Point3D>> edges;
};
inline bool operator==(const PhysicalNetResult& a,const PhysicalNetResult& b) {
    return a.name==b.name && a.routed==b.routed && a.path==b.path && a.edges==b.edges;
}

struct PhysicalValidation {
    bool success=false;
    int unrouted=0, invalid=0;
    Cost wirelength=0, vias=0, objective=0;
    Cost total_overflow=0, max_overflow=0;
    std::vector<std::string> errors;
};

struct PhysicalRun {
    std::vector<PhysicalNetResult> nets;
    PhysicalValidation validation;
    std::uint64_t nodes_expanded=0, edges_examined=0, searches=0;
    double runtime_ms=0;
};

inline std::string physicalVertexKey(Point3D p) {
    return std::to_string(p.z)+","+std::to_string(p.x)+","+std::to_string(p.y);
}
inline std::string physicalResourceKey(Point3D a,Point3D b) {
    if (a.z==b.z) {
        if (pointLess(b,a)) std::swap(a,b);
        return "P:"+physicalVertexKey(a)+":"+physicalVertexKey(b);
    }
    if (pointLess(b,a)) std::swap(a,b);
    return "V:"+physicalVertexKey(a)+":"+physicalVertexKey(b);
}

inline PhysicalConfig readPhysicalConfig(const std::string& filename,const Layout& l) {
    std::ifstream in(filename);
    if (!in) throw std::runtime_error("Cannot open physical config: "+filename);
    PhysicalConfig c;
    std::set<std::string> seen;
    std::set<std::string> seenEdges;
    std::set<std::string> seenBlocked;
    std::string line, key;
    constexpr Cost maxPhysicalCost=1000000000000LL;
    auto finishExtra=[](std::istringstream& ss,const std::string& key) {
        std::string extra; if (ss>>extra) throw std::invalid_argument("Trailing token in "+key+" config");
    };
    auto parseCost=[&](std::istringstream& ss,const std::string& key,Cost& target) {
        long long v; if (!(ss>>v)||v<0||v>maxPhysicalCost) throw std::invalid_argument("Invalid "+key);
        target=static_cast<Cost>(v); finishExtra(ss,key);
    };
    while (std::getline(in,line)) {
        std::istringstream ss(line); ss >> key;
        if (key.empty()) continue;
        if (seen.count(key) && key!="EDGE" && key!="BLOCKED") throw std::invalid_argument("Duplicate config key: "+key);
        if (key=="LAYERS") {
            int n; if (!(ss>>n)||n<=0||n!=l.layers) throw std::runtime_error("LAYERS mismatch"); finishExtra(ss,key); seen.insert(key);
        } else if (key=="DIRECTION") {
            int z; std::string d; if (!(ss>>z>>d)||z<0||z>=l.layers||(d!="horizontal"&&d!="vertical"&&d!="both")) throw std::runtime_error("Invalid DIRECTION"); finishExtra(ss,key);
            if (!c.directions.emplace(z,d).second) throw std::invalid_argument("Duplicate DIRECTION for layer "+std::to_string(z)); seen.insert("DIRECTION:"+std::to_string(z));
        } else if (key=="PLANAR_HORIZONTAL_COST") { parseCost(ss,key,c.horizontal); seen.insert(key); }
        else if (key=="PLANAR_VERTICAL_COST") { parseCost(ss,key,c.vertical); seen.insert(key); }
        else if (key=="NONPREFERRED_PENALTY") { parseCost(ss,key,c.nonpreferred); seen.insert(key); }
        else if (key=="VIA_COST") { parseCost(ss,key,c.via); seen.insert(key); }
        else if (key=="SOFT_OVERFLOW_PENALTY") { parseCost(ss,key,c.soft_penalty); seen.insert(key); }
        else if (key=="CONGESTION_VARIANT") {
            std::string variant; if (!(ss>>variant)||(variant!="d0"&&variant!="d1"&&variant!="d2"&&variant!="d3")) throw std::invalid_argument("Invalid CONGESTION_VARIANT"); finishExtra(ss,key); c.congestion_variant=variant; seen.insert(key);
        } else if (key=="CONGESTION_ALPHA") { parseCost(ss,key,c.congestion_alpha); seen.insert(key); }
        else if (key=="CONGESTION_BETA") { parseCost(ss,key,c.congestion_beta); seen.insert(key); }
        else if (key=="CONGESTION_MAX_ITERATIONS") {
            long long v; if (!(ss>>v)||v<0||v>1000000LL) throw std::invalid_argument("Invalid CONGESTION_MAX_ITERATIONS"); finishExtra(ss,key); c.congestion_max_iterations=(int)v; seen.insert(key);
        } else if (key=="CONGESTION_RUNTIME_MS") {
            long long v; if (!(ss>>v)||v<0||v>1000000000000LL) throw std::invalid_argument("Invalid CONGESTION_RUNTIME_MS"); finishExtra(ss,key); c.congestion_runtime_budget_ms=(double)v; seen.insert(key);
        } else if (key=="CONGESTION_NET_ORDER") {
            std::string order; if (!(ss>>order)||(order!="numeric"&&order!="reverse")) throw std::invalid_argument("Invalid CONGESTION_NET_ORDER"); finishExtra(ss,key); c.net_order=order; seen.insert(key);
        } else if (key=="CONGESTION_SELECTIVE_LIMIT") {
            long long v; if (!(ss>>v)||v<0||v>1000000LL) throw std::invalid_argument("Invalid CONGESTION_SELECTIVE_LIMIT"); finishExtra(ss,key); c.selective_limit=(std::size_t)v; seen.insert(key);
        } else if (key=="DEFAULT_CAPACITY") {
            long long v; if (!(ss>>v)||v<0||v>1000000000LL) throw std::invalid_argument("Invalid DEFAULT_CAPACITY"); c.default_capacity=static_cast<int>(v); finishExtra(ss,key); seen.insert(key);
        } else if (key=="MODE") {
            std::string mode; if (!(ss>>mode)||(mode!="hard"&&mode!="soft")) throw std::invalid_argument("Invalid MODE"); finishExtra(ss,key); c.mode=mode; seen.insert(key);
        } else if (key=="EDGE") {
            int z1,x1,y1,z2,x2,y2; long long capacity; if (!(ss>>z1>>x1>>y1>>z2>>x2>>y2>>capacity)||capacity<0||capacity>1000000000LL) throw std::invalid_argument("Invalid EDGE"); finishExtra(ss,key);
            Point3D a{z1,x1,y1},b{z2,x2,y2}; if (!l.contains(a)||!l.contains(b)||distance(a,b)!=1) throw std::runtime_error("Invalid EDGE endpoint");
            std::string resource=physicalResourceKey(a,b); if (!seenEdges.insert(resource).second) throw std::invalid_argument("Duplicate EDGE resource"); c.edge_capacity[resource]=static_cast<int>(capacity);
        } else if (key=="BLOCKED") {
            int z,x,y; if (!(ss>>z>>x>>y)) throw std::invalid_argument("Invalid BLOCKED"); finishExtra(ss,key); Point3D p{z,x,y}; if (!l.contains(p)) throw std::invalid_argument("BLOCKED outside layout");
            std::string vertex=physicalVertexKey(p); if (!seenBlocked.insert(vertex).second) throw std::invalid_argument("Duplicate BLOCKED vertex"); c.blocked_vertices.insert(l.index(p));
        } else throw std::invalid_argument("Unknown physical config key: "+key);
    }
    if (seen.find("LAYERS")==seen.end() || seen.find("MODE")==seen.end()) throw std::invalid_argument("Physical config requires LAYERS and MODE");
    if (c.directions.size()!=static_cast<std::size_t>(l.layers)) throw std::runtime_error("Every layer requires DIRECTION");
    c.parsed=true;
    return c;
}

inline int physicalCapacity(const PhysicalConfig& c,const std::string& resource) {
    auto found=c.edge_capacity.find(resource);
    return found==c.edge_capacity.end()?c.default_capacity:found->second;
}

inline bool physicalLegal(const Layout& l,const PhysicalConfig& c,Point3D p,const Net3D& net) {
    if (!l.contains(p) || l.cells[l.index(p)]=="#") return false;
    if (c.blocked_vertices.count(l.index(p))) return false;
    for (const auto& other:l.nets) {
        if (other.name==net.name) continue;
        std::vector<Point3D> terminals=other.terminals.empty()
            ? std::vector<Point3D>{other.src,other.dst}:other.terminals;
        if (std::find(terminals.begin(),terminals.end(),p)!=terminals.end()) return false;
    }
    return true;
}

inline Cost physicalEdgeCost(const PhysicalConfig& c,Point3D a,Point3D b,
                             const std::string& resource,const std::map<std::string,int>& usage,
                             const std::set<std::string>& ownResources) {
    Cost result=0;
    if (a.z!=b.z) result=c.via;
    else {
        bool horizontal=a.y!=b.y;
        result=horizontal?c.horizontal:c.vertical;
        auto found=c.directions.find(a.z);
        if (found!=c.directions.end()) {
            if ((found->second=="horizontal"&&!horizontal)||(found->second=="vertical"&&horizontal)) result+=c.nonpreferred;
        }
    }
    if (c.mode=="soft") {
        int used=usage.count(resource)?usage.at(resource):0;
        if (!ownResources.count(resource) && used>=physicalCapacity(c,resource)) result+=c.soft_penalty;
    }
    return result;
}

inline PhysicalRun routePhysical(const Layout& l,const PhysicalConfig& c,
                                 const std::string& algorithm) {
    if (algorithm=="bfs") throw std::invalid_argument("BFS is unit-edge mode; physical routing requires dijkstra or astar");
    auto start=std::chrono::steady_clock::now();
    PhysicalRun run;
    std::map<std::string,int> usage;

    for (const auto& net:l.nets) {
        std::vector<Point3D> terminals=net.terminals.empty()?std::vector<Point3D>{net.src,net.dst}:net.terminals;
        PhysicalNetResult result; result.name=net.name;
        std::vector<bool> own(l.cells.size(),false);
        std::set<std::string> ownResources;
        std::vector<std::pair<Point3D,Point3D>> netEdges;
        if (!terminals.empty() && physicalLegal(l,c,terminals.front(),net)) {
            own[l.index(terminals.front())]=true;
        }

        bool complete=!terminals.empty();
        for (Point3D terminal:terminals) {
            if (!physicalLegal(l,c,terminal,net)) { complete=false; break; }
            if (own[l.index(terminal)]) continue;
            const int target=l.index(terminal);
            const Cost infinity=std::numeric_limits<Cost>::max();
            std::vector<Cost> best(l.cells.size(),infinity);
            std::vector<int> parent(l.cells.size(),-1);
            using Entry=std::pair<Cost,int>; std::priority_queue<Entry,std::vector<Entry>,std::greater<Entry>> open;
            for (std::size_t i=0;i<own.size();++i) if (own[i]) {
                best[i]=0; open.emplace(0,static_cast<int>(i));
            }
            ++run.searches;
            int goal=-1;
            while (!open.empty()) {
                auto [distance,id]=open.top(); open.pop();
                if (distance!=best[id]) continue;
                ++run.nodes_expanded;
                if (id==target) { goal=id; break; }
                Point3D p=l.point(id);
                for (Point3D q:neighbors(p)) {
                    if (!physicalLegal(l,c,q,net)) continue;
                    ++run.edges_examined;
                    int next=l.index(q);
                    std::string resource=physicalResourceKey(p,q);
                    int used=usage.count(resource)?usage[resource]:0;
                    bool reusable=ownResources.count(resource)!=0;
                    if (c.mode=="hard" && !reusable && used>=physicalCapacity(c,resource)) continue;
                    Cost edgeCost=physicalEdgeCost(c,p,q,resource,usage,ownResources);
                    if (distance>std::numeric_limits<Cost>::max()-edgeCost) continue;
                    Cost candidate=distance+edgeCost;
                    if (candidate<best[next]) {
                        best[next]=candidate; parent[next]=id; open.emplace(candidate,next);
                    }
                }
            }
            if (goal<0) { complete=false; break; }
            std::vector<Point3D> path;
            for (int id=goal,steps=0;id>=0&&steps<static_cast<int>(l.cells.size());++steps) {
                path.push_back(l.point(id));
                if (own[id]) break;
                id=parent[id];
            }
            if (path.empty() || !own[l.index(path.back())]) { complete=false; break; }
            std::reverse(path.begin(),path.end());
            for (std::size_t i=1;i<path.size();++i) {
                Point3D a=path[i-1],b=path[i];
                netEdges.push_back({a,b});
                std::string resource=physicalResourceKey(a,b);
                ownResources.insert(resource);
                own[l.index(a)]=true; own[l.index(b)]=true;
            }
        }

        if (complete) {
            std::set<std::string> uniqueResources;
            std::set<std::pair<int,int>> uniqueVertexPairs;
            std::vector<std::pair<Point3D,Point3D>> uniqueEdges;
            for (const auto& edge:netEdges) {
                int ai=l.index(edge.first),bi=l.index(edge.second);
                if (ai>bi) std::swap(ai,bi);
                if (uniqueVertexPairs.insert({ai,bi}).second) uniqueEdges.push_back(edge);
            }
            result.routed=complete;
            result.edges=std::move(uniqueEdges);
            std::set<std::string> committedResources;
            for (const auto& edge:result.edges)
                committedResources.insert(physicalResourceKey(edge.first,edge.second));
            for (const std::string& resource:committedResources)
                ++usage[resource];
        }
        if (!complete) result.routed=false;
        run.nets.push_back(std::move(result));
    }

    for (std::size_t i=0;i<run.nets.size();++i) {
        if (!run.nets[i].routed) ++run.validation.unrouted;
        run.validation.invalid+=run.nets[i].routed?0:1;
    }

    std::map<std::string,int> finalUsage;
    for (const auto& net:run.nets) if (net.routed) {
        std::set<std::string> netResources;
        for (const auto& edge:net.edges) netResources.insert(physicalResourceKey(edge.first,edge.second));
        for (const std::string& resource:netResources) ++finalUsage[resource];
    }
    for (const auto& entry:finalUsage) {
        int capacity=physicalCapacity(c,entry.first);
        Cost overflow=entry.second>capacity?entry.second-capacity:0;
        run.validation.total_overflow+=overflow;
        run.validation.max_overflow=std::max(run.validation.max_overflow,overflow);
    }

    std::set<std::string> resourcesWithRoutes;
    for (const auto& net:run.nets) if (net.routed) {
        for (const auto& edge:net.edges) {
            std::string resource=physicalResourceKey(edge.first,edge.second);
            resourcesWithRoutes.insert(resource);
            if (edge.first.z==edge.second.z) ++run.validation.wirelength;
            else ++run.validation.vias;
        }
    }
    run.validation.objective=0;
    for (const auto& net:run.nets) if (net.routed) {
        for (const auto& edge:net.edges) {
            if (edge.first.z!=edge.second.z) run.validation.objective+=c.via;
            else {
                bool horizontal=edge.first.y!=edge.second.y;
                Cost cost=horizontal?c.horizontal:c.vertical;
                auto found=c.directions.find(edge.first.z);
                if (found!=c.directions.end() &&
                    ((found->second=="horizontal"&&!horizontal)||(found->second=="vertical"&&horizontal)))
                    cost+=c.nonpreferred;
                run.validation.objective+=cost;
            }
        }
    }
    run.validation.success=run.validation.unrouted==0&&run.validation.invalid==0;
    if (c.mode=="hard") {
        for (const auto& entry:finalUsage) if (entry.second>physicalCapacity(c,entry.first)) {
            run.validation.success=false;
            run.validation.errors.push_back("hard capacity violation: "+entry.first);
        }
    }
    run.runtime_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
    return run;
}

inline void writePhysicalRun(const std::string& filename,const Layout& l,const PhysicalConfig& c,
                            const PhysicalRun& run) {
    std::ofstream out(filename);
    if (!out) throw std::runtime_error("Cannot open physical output: "+filename);
    out<<std::boolalpha<<"{\n";
    out<<"  \"schema_version\": 3,\n";
    out<<"  \"routing_mode\": \"physical_capacity\",\n";
    out<<"  \"mode\": \""<<c.mode<<"\",\n";
    out<<"  \"success\": "<<run.validation.success<<",\n";
    out<<"  \"termination_reason\": \""<<(run.validation.success?"success":(run.validation.unrouted>0?"incomplete":"invalid"))<<"\",\n";
    out<<"  \"algorithm\": \"dijkstra\",\n";
    out<<"  \"dimensions\": ["<<l.layers<<","<<l.rows<<","<<l.cols<<"],\n";
    out<<"  \"cost_model\": {\"planar_horizontal\":"<<c.horizontal
       <<",\"planar_vertical\":"<<c.vertical<<",\"nonpreferred\":"<<c.nonpreferred
       <<",\"via\":"<<c.via<<",\"soft_overflow_penalty\":"<<c.soft_penalty<<"},\n";
    out<<"  \"metrics\": {\"wirelength\":"<<run.validation.wirelength
       <<",\"via_count\":"<<run.validation.vias
       <<",\"objective\":"<<run.validation.objective
       <<",\"total_overflow\":"<<run.validation.total_overflow
       <<",\"max_overflow\":"<<run.validation.max_overflow
       <<",\"unrouted_nets\":"<<run.validation.unrouted
       <<",\"nodes_expanded\":"<<run.nodes_expanded
       <<",\"edges_examined\":"<<run.edges_examined
       <<",\"search_count\":"<<run.searches
       <<",\"runtime_ms\":"<<run.runtime_ms<<"},\n";
    out<<"  \"nets\": [";
    for (std::size_t n=0;n<run.nets.size();++n) {
        if(n) out<<",";
        const auto& net=run.nets[n];
        out<<"{\"name\":\""<<net.name<<"\",\"routed\":"<<net.routed<<",\"edges\":[";
        for(std::size_t e=0;e<net.edges.size();++e){
            if(e) out<<",";
            const auto& edge=net.edges[e];
            out<<"[{\"z\":"<<edge.first.z<<",\"x\":"<<edge.first.x<<",\"y\":"<<edge.first.y
               <<"},{\"z\":"<<edge.second.z<<",\"x\":"<<edge.second.x<<",\"y\":"<<edge.second.y<<"}]";
        }
        out<<"]}";
    }
    out<<"]\n}\n";
    out.close();
    if (!out) throw std::runtime_error("Failed writing physical output: "+filename);
}
#endif
