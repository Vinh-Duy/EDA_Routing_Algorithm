#include "AStar2D.hpp"
#include "BFS2D.hpp"
#include "AStar3D.hpp"
#include "BFS3D.hpp"
#include "Dijkstra3D.hpp"
#include "LayoutIO.hpp"
#include "RoutingEngine.hpp"
#include "PhysicalRouting.hpp"
#include "NegotiatedRouting.hpp"
#include <functional>
#include <iostream>
#include <random>
#include <limits>
#include <filesystem>

void require(bool value, const char* message) { if (!value) throw std::runtime_error(message); }
Layout parse(const std::string& text) { std::istringstream in(text); return readLayout(in); }
SearchResult search(const Layout& l, const IRouter3D& router) {
    return router.route(l,l.nets[0],std::vector<int>(l.cells.size()),std::vector<Cost>(l.cells.size()));
}
// Independent Bellman-Ford oracle: no production edgeCost, neighbors, or priority queue.
Cost oracle(const Layout& l, const std::vector<int>& occ, const std::vector<Cost>& history, bool unit) {
    const Cost inf=1000000000;
    std::vector<Cost> d(l.cells.size(),inf); d[l.index(l.nets[0].src)]=0;
    for (std::size_t round=1;round<l.cells.size();++round) {
        bool changed=false;
        for (std::size_t a=0;a<l.cells.size();++a) for (std::size_t b=0;b<l.cells.size();++b) {
            Point3D p=l.point(static_cast<int>(a)),q=l.point(static_cast<int>(b));
            if (!l.legal(p,l.nets[0]) || !l.legal(q,l.nets[0]) ||
                std::abs(p.z-q.z)+std::abs(p.x-q.x)+std::abs(p.y-q.y)!=1 || d[a]==inf) continue;
            Cost cost=unit ? 1 : (p.z==q.z ? 1 : 6)+history[b]+(occ[b] ? 100 : 0);
            if (d[b]>d[a]+cost) { d[b]=d[a]+cost; changed=true; }
        }
        if (!changed) break;
    }
    return d[l.index(l.nets[0].dst)];
}
int main() {
    int passed=0;
    auto test=[&](const char* name,const std::function<void()>& fn) {
        try { fn(); ++passed; std::cout << "PASS " << name << '\n'; }
        catch(const std::exception& e) { std::cerr << "FAIL " << name << ": " << e.what() << '\n'; std::exit(1); }
    };
    AStar3D astar; BFS3D bfs; Dijkstra3D dijkstra;
    std::vector<const IRouter3D*> routers={&astar,&bfs,&dijkstra};
    test("single net and adjacent endpoints",[&] {
        auto l=parse("1 2\nS1 T1\n");
        for(auto r:routers) { auto run=routeAll(l,*r,10); require(run.validation.success,"single net"); require(run.validation.wirelength==1,"one edge"); }
    });
    test("unreachable is failure with zero conflicts",[&] {
        auto l=parse("1 3\nS1 # T1\n");
        for(auto r:routers) { auto run=routeAll(l,*r,10); require(!run.validation.success && run.validation.unrouted_nets==1 && run.validation.unresolved_conflicts==0,"unreachable"); }
    });
    test("VIA at target and multi-layer accounting",[&] {
        auto l=parse("3 1 1\nS1\n.\nT1\n");
        for(auto r:routers) { auto run=routeAll(l,*r,10); require(run.validation.success && run.validation.via_count==2 && run.validation.wirelength==0 && run.validation.weighted_cost==12,"VIA count"); }
    });
    test("obstacle avoidance and deterministic repeat",[&] {
        auto l=parse("3 3\nS1 # T1\n. # .\n. . .\n");
        for(auto r:routers) { auto a=search(l,*r), b=search(l,*r); require(a.path==b.path && a.path.size()==7 && validateRoutes(l,{a.path}).success,"obstacle detour"); }
    });
    test("source equals destination and invalid endpoints",[&] {
        Layout l{1,1,1,{"."},{{"Net1",{0,0,0},{0,0,0}}}};
        for(auto r:routers) require(search(l,*r).path.size()==1 && routeAll(l,*r,1).validation.success,"zero length");
        l.cells[0]="#"; for(auto r:routers) require(search(l,*r).path.empty(),"blocked source");
        l.nets[0].src={-1,0,0}; for(auto r:routers) require(search(l,*r).path.empty(),"out of bounds");
    });
    test("zero-edge tree still validates terminal legality",[&] {
        Layout legal{1,1,1,{"."},{{"Net1",{0,0,0},{0,0,0}}}};
        require(validateRouteTrees(legal,{RouteTree3D{}}).success,"legal coincident terminal rejected");
        Layout blocked{1,1,1,{"#"},{{"Net1",{0,0,0},{0,0,0}}}};
        auto invalid=validateRouteTrees(blocked,{RouteTree3D{}});
        require(!invalid.success && !invalid.local_valid[0] && invalid.invalid_nets==1,
                "illegal zero-edge terminal accepted");
        Layout foreign{1,1,2,{"S2","."},
            {{"Net1",{0,0,0},{0,0,0}},{"Net2",{0,0,0},{0,0,1}}}};
        invalid=validateRouteTrees(foreign,{RouteTree3D{},RouteTree3D{}});
        require(!invalid.success && !invalid.local_valid[0],"foreign zero-edge terminal accepted");
    });
    test("validator rejects jumps obstacles pins cycles wrong endpoints",[&] {
        auto l=parse("2 3\nS1 # T1\nS2 . T2\n");
        for(const Path& p:std::vector<Path>{{{0,0,0},{0,0,2}},{{0,0,0},{0,0,1},{0,0,2}},
            {{0,0,0},{0,1,0},{0,1,1},{0,1,2},{0,0,2}},{{0,0,0},{0,1,1},{0,0,0},{0,0,2}},
            {{0,0,2}},{{0,0,0},{100,0,0},{0,0,2}}})
            require(!validateRoutes(l,{p,{}}).local_valid[0],"invalid path accepted");
        require(!validateRoutes(l,{}).success,"missing paths");
    });
    test("overlap at VIA cell retains both net identities",[&] {
        Layout l{2,2,3,std::vector<std::string>(12,"."),
            {{"Net1",{0,0,0},{1,0,1}},{"Net2",{1,1,1},{1,0,2}}}};
        auto v=validateRoutes(l,{{{0,0,0},{0,0,1},{1,0,1}},{{1,1,1},{1,0,1},{1,0,2}}});
        require(!v.success && v.unresolved_conflicts==1 && v.routed_nets==0 && v.owners[l.index({1,0,1})].size()==2,"VIA overlap hidden");
    });
    test("input validation and nonconsecutive net ids",[&] {
        for(const std::string& s:std::vector<std::string>{"","0 2\n","-1 2\n","1 2 junk\nS1 T1\n","1 3\nS1 T1\n",
            "1 2\nS1 T1 .\n","1 2\nS1 S1\n","1 2\nS1 .\n","1 2\nT1 T1\n","1 2\nS1 T2\n",
            "1 2\n. .\n","1 2\nS0 T0\n","1 2\nS01 T01\n","1 2\nX T1\n","1 2\nS1 T1\n. .\n",
            "2147483647 2147483647 2147483647\n"}) {
            bool rejected=false; try { parse(s); } catch(const std::exception&) { rejected=true; }
            require(rejected,"bad input accepted");
        }
        require(parse("1 4\nS2 T2 S9 T9\n").nets.size()==2,"gapped ids lost");
    });
    test("successful and impossible multi-net",[&] {
        auto good=parse("3 3\nS1 . T1\n# # #\nS2 . T2\n");
        auto bad=parse("3 3\n# S1 #\nS2 . T2\n# T1 #\n");
        for(auto r:routers) {
            require(routeAll(good,*r,3).validation.success,"separate nets");
            auto run=routeAll(bad,*r,3);
            require(!run.validation.success && run.validation.unresolved_conflicts==1 &&
                    run.passes==(r->respondsToCongestion() ? 3 : 1),"unavoidable overlap");
        }
    });
    test("BFS stops unchanged reroutes without hiding conflicts",[&] {
        auto l=readLayoutFile("benchmarks/layouts/congestion.txt");
        auto first=routeAll(l,bfs,1), later=routeAll(l,bfs,10000);
        require(later.paths==first.paths && later.expanded==first.expanded && later.passes==1,
                "BFS repeated unchanged work");
        require(!later.validation.success && later.validation.unresolved_conflicts>0 &&
                later.termination_reason=="congestion_insensitive", "BFS hid unresolved conflicts");
        require(later.search_costs==first.search_costs,"cost must reflect executed pass");
        for (auto r:{static_cast<const IRouter3D*>(&astar),static_cast<const IRouter3D*>(&dijkstra)}) {
            auto shortRun=routeAll(l,*r,1), resolved=routeAll(l,*r,10);
            require(shortRun.termination_reason=="iteration_limit" && !shortRun.validation.success,
                    "weighted pass limit");
            require(resolved.validation.success && resolved.passes>1 && resolved.termination_reason=="success",
                    "weighted reroutes stopped early");
        }
        auto impossible=parse("1 3\nS1 # T1\n");
        for(auto r:routers) require(routeAll(impossible,*r,10).termination_reason=="unreachable",
                                   "unreachable stop reason");
    });
    test("history resolves congestion with consistent occupancy",[&] {
        auto l=readLayoutFile("benchmarks/layouts/congestion.txt");
        auto first=routeAll(l,astar,1), later=routeAll(l,astar,10);
        require(!first.validation.success && later.validation.success && later.passes>1,"rerouting regression");
        require(validateRoutes(l,later.paths).success,"stale occupancy");
    });
    test("200 seeded graphs vs independent weighted and unit-cost oracle",[&] {
        std::mt19937 random(20261016);
        for(int trial=0;trial<200;++trial) {
            Layout l{2,3,3,std::vector<std::string>(18,"."),{{"Net1",{0,0,0},{1,2,2}}}};
            std::vector<int> occ(18); std::vector<Cost> history(18);
            for(int i=1;i<17;++i) { if(random()%5==0) l.cells[i]="#"; occ[i]=random()%2; history[i]=random()%11; }
            Cost expected=oracle(l,occ,history,false);
            for(auto r:{static_cast<const IRouter3D*>(&astar),static_cast<const IRouter3D*>(&dijkstra)}) {
                auto found=r->route(l,l.nets[0],occ,history);
                require((expected==1000000000)==found.path.empty(),"reachability mismatch");
                if(!found.path.empty()) require(found.search_cost==expected && validateRoutes(l,{found.path}).success,"weighted optimality");
            }
            auto found=bfs.route(l,l.nets[0],occ,history); expected=oracle(l,occ,history,true);
            require((expected==1000000000)==found.path.empty(),"BFS reachability");
            if(!found.path.empty()) require(static_cast<Cost>(found.path.size()-1)==expected,"BFS step optimality");
        }
    });
    test("negative penalties and broken reconstruction rejected",[&] {
        auto l=parse("1 2\nS1 T1\n"); bool rejected=false;
        try { astar.route(l,l.nets[0],{0,0},{0,-1}); } catch(const std::invalid_argument&) { rejected=true; }
        require(rejected,"negative cost"); rejected=false;
        try { reconstruct(l,0,1,{-1,-1}); } catch(const std::logic_error&) { rejected=true; }
        require(rejected,"broken reconstruction");
    });
    test("legacy 2D implementations edge cases",[&] {
        AStar2D a; BFS2D b;
        for(IRouter2D* r:std::vector<IRouter2D*>{&a,&b}) {
            std::vector<std::vector<std::string>> grid={{"S1",".","T1"}};
            require(r->route(grid,{0,0},{0,2},"o1") && grid[0][1]=="o1","2D route");
            require(r->route(grid,{0,0},{0,0},"o1"),"2D same endpoint");
            grid.clear(); require(!r->route(grid,{0,0},{0,0},"o1"),"empty grid");
            grid={{".","#"}}; require(!r->route(grid,{0,0},{0,1},"o1"),"blocked destination");
        }
    });
    test("malformed API layouts rejected before indexing",[&] {
        for (auto l:std::vector<Layout>{
            {1,1,2,{"."},{{"Net1",{0,0,1},{0,0,1}}}},
            {0,1,1,{"."},{}}, {1,-1,1,{},{}},
            {2147483647,2147483647,2147483647,{},{}}}) {
            bool rejected=false;
            try { validateRoutes(l,{{{0,0,1}}}); } catch(const std::invalid_argument&) { rejected=true; }
            require(rejected,"validator indexed malformed storage");
            rejected=false;
            try { routeAll(l,astar,1); } catch(const std::invalid_argument&) { rejected=true; }
            require(rejected,"driver accepted malformed storage");
        }
    });
    test("extreme penalties rejected and bounded large costs stay exact",[&] {
        auto l=parse("1 2\nS1 T1\n");
        for(auto r:routers) {
            bool rejected=false;
            try { r->route(l,l.nets[0],{0,0},{0,std::numeric_limits<Cost>::max()}); }
            catch(const std::invalid_argument&) { rejected=true; }
            require(rejected,"overflowing penalty accepted");
            Cost h=std::numeric_limits<Cost>::max()/8/2;
            auto result=r->route(l,l.nets[0],{0,1},{0,h});
            require(result.search_cost==h+101,"large cost overflow");
        }
    });
    test("reverse schedule preserves net identity and default ordering",[&] {
        auto l=readLayoutFile("benchmarks/layouts/congestion.txt");
        for(auto r:routers) {
            auto original=routeAll(l,*r,10), explicitDefault=routeAll(l,*r,10,NetOrder::Numeric);
            require(original.paths==explicitDefault.paths && original.expanded==explicitDefault.expanded,
                    "default ordering changed");
            auto reverse=routeAll(l,*r,10,NetOrder::Reverse), again=routeAll(l,*r,10,NetOrder::Reverse);
            require(reverse.paths==again.paths && reverse.net_order=="reverse","reverse not deterministic");
            for(std::size_t i=0;i<l.nets.size();++i)
                require(!reverse.paths[i].empty() && reverse.paths[i].front()==l.nets[i].src &&
                        reverse.paths[i].back()==l.nets[i].dst,"net/path identity lost");
            auto checked=validateRoutes(l,reverse.paths);
            require(checked.invalid_nets==0 && checked.success==reverse.validation.success,"reverse validity mismatch");
        }
        require(routeAll(l,astar,1,NetOrder::Reverse).validation.success,
                "reverse order should resolve this fixture in one pass");
    });
    test("incremental multi-terminal growth shares branches deterministically",[&] {
        auto l=readLayoutFile("benchmarks/multiterminal/layouts/four_terminal_branch.txt");
        require(l.nets.size()==1 && l.nets[0].terminals.size()==5,"P terminals were not grouped");
        for (auto r:routers) {
            auto first=routeAll(l,*r,10),again=routeAll(l,*r,10);
            require(first.validation.success && first.trees==again.trees,"tree growth not deterministic");
            require(first.paths[0].empty() && first.trees[0].edges.size()==4,"tree edge representation");
            require(first.validation.wirelength==4 && first.validation.via_count==0 &&
                    first.validation.branch_count==1 && first.validation.unconnected_terminals==0,
                    "four-terminal tree metrics");
            auto checked=validateRouteTrees(l,first.trees);
            require(checked.success && checked.branch_counts[0]==1,"independent tree validation");
        }
    });
    test("nearest terminal ordering is selectable, weighted, and deterministic",[&] {
        auto l=parse("3 5\nT1 . . . .\n. S1 P1 . .\n. . . . .\n");
        auto input=routeAll(l,astar,1);
        auto nearest=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest);
        require(input.terminal_order=="input" && input.attached_terminals[0].size()==2 &&
                input.attached_terminals[0][0]==l.nets[0].dst,
                "default input order changed");
        require(nearest.terminal_order=="nearest" && nearest.attached_terminals[0].size()==2 &&
                nearest.attached_terminals[0][0]==l.nets[0].terminals[2],
                "nearest terminal was not selected first");
        require(nearest.validation.success && nearest.search_counts[0]>=2,
                "nearest search accounting or completion failed");

        auto weighted=parse("2 1 3\nS1 . P1\nT1 # #\n");
        auto weightedNearest=routeAll(weighted,bfs,1,NetOrder::Numeric,TerminalOrder::Nearest);
        require(weightedNearest.attached_terminals[0][0]==weighted.nets[0].terminals[2],
                "nearest order minimized unweighted hops instead of weighted distance");

        auto tie=parse("1 5\nP1 . S1 . T1\n");
        auto first=routeAll(tie,dijkstra,1,NetOrder::Numeric,TerminalOrder::Nearest);
        auto again=routeAll(tie,dijkstra,1,NetOrder::Numeric,TerminalOrder::Nearest);
        require(first.attached_terminals==again.attached_terminals &&
                first.attached_terminals[0][0]==Point3D{0,0,0},
                "equal-distance tie did not use coordinate ordering");

        auto unreachable=parse("1 5\nS1 P1 # . T1\n");
        auto partial=routeAll(unreachable,astar,1,NetOrder::Numeric,TerminalOrder::Nearest);
        require(!partial.validation.success && partial.termination_reason=="unreachable" &&
                partial.attached_terminals[0]==std::vector<Point3D>{{0,0,1}} &&
                partial.validation.unconnected_terminals==1,
                "unreachable candidate blocked a reachable terminal or was accepted");
    });
    test("repeated and multisource nearest selectors choose identical candidates",[&] {
        auto compare=[&](Layout l, const std::vector<Point3D>& treePoints,
                         const std::vector<int>& occupancy, const std::vector<Cost>& history,
                         bool expectedFound, std::size_t expectedIndex) {
            const auto& net=l.nets[0];
            const auto terminals=net.terminals.empty()
                ? std::vector<Point3D>{net.src,net.dst} : net.terminals;
            std::vector<bool> ownTree(l.cells.size(),false);
            std::vector<int> sources;
            for (Point3D point:treePoints) {
                ownTree[l.index(point)]=true;
                sources.push_back(l.index(point));
            }
            auto old=selectNearestByRepeatedDijkstra(
                l,net,terminals,occupancy,history,ownTree);
            auto optimized=selectNearestByMultiSourceDijkstra(
                l,net,terminals,sources,occupancy,history,ownTree);
            require(old.found==expectedFound && optimized.found==expectedFound,
                    "selector reachability differs from expectation");
            if (expectedFound)
                require(old.terminal_index==expectedIndex &&
                        optimized.terminal_index==expectedIndex,
                        "selector chose an unexpected terminal");
            else
                require(!old.found && !optimized.found,"unreachable selectors returned a candidate");
        };
        auto zeroPenalty=[](const Layout& l) {
            return std::pair<std::vector<int>,std::vector<Cost>>(
                std::vector<int>(l.cells.size()),std::vector<Cost>(l.cells.size()));
        };
        {
            auto l=parse("3 5\nT1 . . . .\n. S1 P1 . .\n. . . . .\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src},occupancy,history,true,2);
        }
        {
            auto l=parse("1 5\nP1 . S1 . T1\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src},occupancy,history,true,2);
        }
        {
            auto l=parse("2 1 3\nS1 . P1\nT1 # #\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src},occupancy,history,true,2);
        }
        {
            auto l=parse("1 5\nS1 . P1 # T1\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src},occupancy,history,true,2);
        }
        {
            auto l=parse("3 3\nS1 . P1\n. . T1\n. . .\n");
            auto [occupancy,history]=zeroPenalty(l);
            occupancy[l.index({0,0,1})]=1;
            history[l.index({0,0,1})]=5;
            compare(l,{l.nets[0].src},occupancy,history,true,1);
        }
        {
            auto l=parse("1 7\nS1 . P1 # T1 # P1\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src},occupancy,history,true,2);
        }
        {
            auto l=parse("1 5\nS1 # P1 . T1\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src},occupancy,history,false,0);
        }
        {
            auto l=parse("1 5\nS1 . P1 . T1\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src,l.nets[0].terminals[2]},
                    occupancy,history,true,1);
        }
        {
            auto l=parse("1 7\nP1 . . S1 . . T1\n");
            auto [occupancy,history]=zeroPenalty(l);
            compare(l,{l.nets[0].src,{0,0,2},{0,0,4}},
                    occupancy,history,true,2);
        }
    });
    test("seeded randomized repeated/multisource nearest-selector differential",[&] {
        std::mt19937 random(20261204);
        for (int trial=0;trial<500;++trial) {
            const int layers=random()%2+1;
            Layout l;
            l.layers=layers; l.rows=4; l.cols=4;
            l.cells.assign(layers*16,".");
            std::vector<Point3D> terminals;
            for (int i=0;i<5;++i) {
                Point3D p{static_cast<int>(random()%layers),
                          static_cast<int>(random()%4),static_cast<int>(random()%4)};
                if (std::find(terminals.begin(),terminals.end(),p)==terminals.end()) terminals.push_back(p);
            }
            while (terminals.size()<2) terminals.push_back({0,0,0});
            if (terminals[0]==terminals[1]) terminals[1]={0,3,3};
            l.nets={{"Net1",terminals[0],terminals[1],terminals}};
            for (std::size_t i=0;i<l.cells.size();++i)
                if (random()%7==0) l.cells[i]="#";
            for (Point3D terminal:terminals) l.cells[l.index(terminal)]=".";
            l.cells[l.index(terminals[0])]=std::string("S1");
            l.cells[l.index(terminals[1])]=std::string("T1");

            std::vector<int> occupancy(l.cells.size());
            std::vector<Cost> history(l.cells.size());
            std::vector<bool> ownTree(l.cells.size(),false);
            std::vector<int> sources;
            ownTree[l.index(terminals[0])]=true;
            sources.push_back(l.index(terminals[0]));
            for (std::size_t i=0;i<occupancy.size();++i) {
                if (random()%9==0) occupancy[i]=1;
                if (random()%11==0) history[i]=random()%13;
            }

            auto old=selectNearestByRepeatedDijkstra(l,l.nets[0],terminals,occupancy,history,ownTree);
            auto optimized=selectNearestByMultiSourceDijkstra(l,l.nets[0],terminals,sources,
                                                               occupancy,history,ownTree);
            require(old.found==optimized.found,"randomized selector reachability mismatch");
            require(old.distance==optimized.distance && old.terminal_index==optimized.terminal_index,
                    "randomized selector candidate/distance mismatch");
        }
    });
    test("physical capacity mode exact fixtures and overflow accounting",[&] {
        auto horizontal=parse("1 3\nS1 . T1\n");
        PhysicalConfig soft;
        soft.mode="soft"; soft.directions[0]=std::string("horizontal");
        soft.default_capacity=1; soft.horizontal=1; soft.vertical=1; soft.via=6;
        auto routed=routePhysical(horizontal,soft,"dijkstra");
        require(routed.validation.success && routed.nets.size()==1 && routed.validation.wirelength==2 && routed.validation.vias==0,
                "physical horizontal route is invalid");

        auto viaLayout=parse("3 1 1\nS1\n.\nT1\n");
        PhysicalConfig viaConfig=soft; viaConfig.directions.clear(); viaConfig.directions[0]=std::string("horizontal");
        viaConfig.directions[1]=std::string("both"); viaConfig.directions[2]=std::string("vertical");
        routed=routePhysical(viaLayout,viaConfig,"dijkstra");
        require(routed.validation.success && routed.validation.vias==2 && routed.validation.wirelength==0,
                "physical VIA route is invalid");

        PhysicalConfig hard=soft; hard.mode="hard";
        hard.edge_capacity[physicalResourceKey({0,0,0},{0,0,1})]=0;
        routed=routePhysical(horizontal,hard,"dijkstra");
        require(!routed.validation.success && routed.validation.unrouted==1,
                "hard zero-capacity edge was accepted");

    });
    test("full-route randomized repeated/multisource differential",[&] {
        std::mt19937 random(20261204+1);
        for(int trial=0;trial<200;++trial) {
            Layout l; l.layers=1;l.rows=4;l.cols=4;l.cells.assign(16,".");
            std::vector<Point3D> pins;
            for(int i=0;i<4;++i) {
                Point3D p{0,static_cast<int>(random()%4),static_cast<int>(random()%4)};
                if(std::find(pins.begin(),pins.end(),p)==pins.end()) pins.push_back(p);
            }
            while(pins.size()<2) pins.push_back({0,0,0});
            for(std::size_t i=0;i<l.cells.size();++i) if(random()%9==0) l.cells[i]="#";
            for(Point3D p:pins) l.cells[l.index(p)]=".";
            l.cells[l.index(pins[0])]=std::string("S1"); l.cells[l.index(pins[1])]=std::string("T1");
            for(std::size_t i=2;i<pins.size();++i) l.cells[l.index(pins[i])]=std::string("P1");
            l.nets={{"Net1",pins[0],pins[1],pins}};
            auto repeated=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,NearestSelector::Repeated);
            auto multisource=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,NearestSelector::MultiSource);
            require(repeated.attached_terminals==multisource.attached_terminals,"full-route selected-terminal sequence differs");
            require(repeated.trees==multisource.trees,"full-route tree differs");
            require(repeated.validation.success==multisource.validation.success,"full-route success differs");
            require(repeated.validation.wirelength==multisource.validation.wirelength &&
                    repeated.validation.via_count==multisource.validation.via_count &&
                    repeated.validation.weighted_cost==multisource.validation.weighted_cost,
                    "full-route objective differs");
            require(validateRouteTrees(l,repeated.trees).success==repeated.validation.success,
                    "independent validator disagrees with repeated route");
            require(validateRouteTrees(l,multisource.trees).success==multisource.validation.success,
                    "independent validator disagrees with multisource route");
        }
    });
    test("Phase D D0 matches accepted PhysicalRoute Dijkstra baseline",[&] {
        auto l=parse("1 3\nS1 . T1\n");
        PhysicalConfig pc; pc.mode="hard"; pc.directions[0]=std::string("horizontal");
        pc.default_capacity=1; pc.horizontal=1; pc.vertical=1; pc.via=6;
        auto baseline=routePhysical(l,pc,"dijkstra");
        CongestionConfig cc; cc.variant=CongestionVariant::D0; cc.max_iterations=1;
        auto d0=routeCongested(l,pc,cc);
        require(d0.nets==baseline.nets,"D0 differs from the accepted Phase C route");
        require(d0.initial.objective==baseline.validation.objective &&
                d0.initial.wirelength==baseline.validation.wirelength,
                "D0 quality differs from Phase C quality");
        require(d0.reroute_attempts==0 && d0.successful_reroutes==0 && d0.failed_reroutes==0,
                "D0 initial routing was miscounted as rerouting");
    });
    test("Phase D variants are deterministic and maintain incumbent quality",[&] {
        auto l=parse("1 3\nS1 . T1\n");
        PhysicalConfig pc; pc.mode="hard"; pc.directions[0]=std::string("horizontal");
        pc.default_capacity=1; pc.horizontal=1; pc.vertical=1; pc.via=6;
        pc.congestion_alpha=100; pc.congestion_beta=50;
        for (CongestionVariant variant:{CongestionVariant::D0,CongestionVariant::D1,CongestionVariant::D2,CongestionVariant::D3}) {
            CongestionConfig cc; cc.variant=variant; cc.alpha=100; cc.beta=50; cc.max_iterations=4;
            auto first=routeCongested(l,pc,cc), again=routeCongested(l,pc,cc);
            require(first.nets==again.nets,"Phase D replay is not deterministic");
            require(first.incumbent.valid && first.incumbent.unrouted==0 && first.incumbent.total_overflow==0,
                    "Phase D did not retain a valid zero-overflow incumbent");
            require(first.incumbent.objective==2 && first.incumbent.wirelength==2,
                    "Phase D incumbent physical objective is wrong");
            if (variant==CongestionVariant::D1 || variant==CongestionVariant::D2)
                require(first.reroute_attempts==1 && first.successful_reroutes==1,
                        "D1/D2 initial routing was counted as rerouting or reroute loop mismatch");
            if (variant==CongestionVariant::D3)
                require(first.reroute_attempts==0,
                        "D3 rerouted a net that had no overflow conflict");
        }
    });
    test("Phase D hard blocked route has rollback-safe incomplete state",[&] {
        auto l=parse("1 3\nS1 # T1\n");
        PhysicalConfig pc; pc.mode="hard"; pc.directions[0]=std::string("horizontal");
        pc.default_capacity=1;
        CongestionConfig cc; cc.variant=CongestionVariant::D2; cc.alpha=100; cc.beta=50; cc.max_iterations=3;
        auto run=routeCongested(l,pc,cc);
        require(run.nets.size()==1 && !run.nets[0].routed && run.failed_reroutes>=1,
                "Phase D did not record failed reroute rollback");
        require(run.initial.valid==false && run.initial.unrouted==1,
                "Phase D invalid incumbent state was not classified as incomplete");
    });
    test("bounded Steiner lookahead is opt-in, deterministic, and validated",[&] {
        auto l=parse("3 5\n. . P1 . .\n. S1 . . T1\n. . P1 . .\n");
        auto baseline=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest);
        LookaheadConfig config;
        config.max_candidate_count=8;
        config.max_attachment_candidates=4;
        config.max_alternative_paths_per_attachment=3;
        config.max_immediate_cost_excess=4;
        config.max_rollout_work=16;
        auto path=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,
                           NearestSelector::MultiSource,LookaheadMode::Path,config);
        auto attachment=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,
                                 NearestSelector::MultiSource,LookaheadMode::Attachment,config);
        auto again=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,
                            NearestSelector::MultiSource,LookaheadMode::Attachment,config);
        require(baseline.lookahead=="off" && path.lookahead=="steiner_path_lookahead" &&
                attachment.lookahead=="steiner_attachment_lookahead",
                "lookahead is not opt-in or not identified");
        require(path.validation.success && attachment.validation.success &&
                validateRouteTrees(l,attachment.trees).success,
                "lookahead produced an invalid tree");
        require(attachment.trees==again.trees &&
                attachment.attached_terminals==again.attached_terminals,
                "lookahead is not deterministic");
        require(path.lookahead_candidates>=1 && path.lookahead_rollouts>=1 &&
                path.lookahead_rollouts<=config.max_rollout_work &&
                attachment.lookahead_work<=config.max_rollout_work,
                "lookahead resource limits were not enforced");
    });
    test("six fixed Steiner fixtures have identical repeated and multisource routes",[&] {
        for (const auto& entry:std::filesystem::directory_iterator("benchmarks/steiner/layouts")) {
            const auto l=readLayoutFile(entry.path().string());
            const auto old=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,
                                    NearestSelector::Repeated);
            const auto optimized=routeAll(l,astar,1,NetOrder::Numeric,TerminalOrder::Nearest,
                                         NearestSelector::MultiSource);
            require(old.attached_terminals==optimized.attached_terminals,
                    "terminal sequence changed on fixed fixture");
            require(old.trees==optimized.trees &&
                    old.validation.success==optimized.validation.success &&
                    old.termination_reason==optimized.termination_reason &&
                    old.validation.weighted_cost==optimized.validation.weighted_cost &&
                    old.validation.wirelength==optimized.validation.wirelength &&
                    old.validation.via_count==optimized.validation.via_count,
                    "route semantics changed on fixed fixture");
            require(optimized.selection_dijkstra_runs<=old.selection_dijkstra_runs,
                    "multisource selector used more selection searches");
        }
    });
    test("multi-terminal VIA cost and obstacle avoidance",[&] {
        auto via=readLayoutFile("benchmarks/multiterminal/layouts/multilayer_via.txt");
        auto detour=readLayoutFile("benchmarks/multiterminal/layouts/obstacle_detour.txt");
        for(auto r:routers) {
            auto a=routeAll(via,*r,10);
            require(a.validation.success && a.validation.wirelength==1 && a.validation.via_count==1 &&
                    a.validation.weighted_cost==7,"tree VIA accounting");
            auto b=routeAll(detour,*r,10);
            require(b.validation.success && b.validation.invalid_nets==0,"tree obstacle detour");
        }
    });
    test("partial trees and malformed extra terminals stay failures",[&] {
        auto l=readLayoutFile("benchmarks/multiterminal/layouts/incomplete_terminal.txt");
        for(auto r:routers) {
            auto run=routeAll(l,*r,10);
            require(!run.validation.success && run.validation.unconnected_terminals==1 &&
                    run.validation.unrouted_nets==1 && run.validation.invalid_nets==0 &&
                    run.termination_reason=="unreachable","partial tree was reported complete");
        }
        for(const std::string& text:{"1 3\nS1 P1 T2\n","1 3\nS1 S1 T1\n","1 4\nS1 T1 T1 .\n"}) {
            bool rejected=false; try { (void)parse(text); } catch(const std::exception&) { rejected=true; }
            require(rejected,"malformed terminal group accepted");
        }
    });
    test("different nets cannot share tree cells",[&] {
        auto l=parse("3 3\n. S1 .\nS2 . T2\n. T1 .\n");
        RouteTree3D a{{{{0,0,1},{0,1,1}},{{0,1,1},{0,2,1}}}};
        RouteTree3D b{{{{0,1,0},{0,1,1}},{{0,1,1},{0,1,2}}}};
        auto checked=validateRouteTrees(l,{a,b});
        require(!checked.success && checked.unresolved_conflicts==1 && checked.routed_nets==0 &&
                checked.local_valid[0] && checked.local_valid[1],"cross-net ownership was not detected");
        auto cycle=a; cycle.edges.push_back({{0,0,1},{0,1,1}});
        checked=validateRouteTrees(l,{cycle,b});
        require(checked.invalid_nets==1 && !checked.local_valid[0],"duplicate tree edge accepted");
    });
    std::cout << passed << " C++ test groups passed\n";
}
