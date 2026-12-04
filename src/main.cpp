#include "AStar3D.hpp"
#include "BFS3D.hpp"
#include "Dijkstra3D.hpp"
#include "LayoutIO.hpp"
#include "JsonOutput.hpp"
#include "PhysicalRouting.hpp"
#include <iostream>
#include <memory>
#include <filesystem>

int main(int argc, char** argv) {
    try {
        std::string input="data/chip_layout_hell.txt", output="output.json", algorithm="astar";
        int maxIterations=10;
        NetOrder order=NetOrder::Numeric;
        TerminalOrder terminalOrder=TerminalOrder::Input;
        NearestSelector nearestSelector=NearestSelector::MultiSource;
        LookaheadMode lookaheadMode=LookaheadMode::Off;
        LookaheadConfig lookaheadConfig;
        bool physicalRouting=false;
        std::string physicalConfigFile;
        auto nonnegativeSize=[](const std::string& value,const char* name) {
            std::size_t parsed=0;
            try {
                std::size_t consumed=0;
                const auto number=std::stoull(value,&consumed);
                if (consumed!=value.size()) throw std::invalid_argument("trailing");
                parsed=static_cast<std::size_t>(number);
            } catch (...) {
                throw std::invalid_argument(std::string(name)+" must be a non-negative integer");
            }
            return parsed;
        };
        for (int i=1;i<argc;++i) {
            std::string arg=argv[i];
            if (arg=="--help") {
                std::cout << "Usage: router [--input FILE] [--algorithm astar|bfs|dijkstra]\n"
                             "              [--output FILE] [--max-iterations N] [--net-order numeric|reverse]\n"
                             "              [--terminal-order input|nearest] [--nearest-selector repeated|multisource]\n"
                             "              [--steiner-lookahead off|path|attachment]\n"
                             "              [--lookahead-cost-excess N] [--lookahead-max-rollout-work N]\n"
                             "              [--physical-routing --physical-config FILE]\n"
                             "              [--help]\n"
                             "Defaults: data/chip_layout_hell.txt, astar, output.json, 10 total passes.\n"
                             "Nearest selector defaults to multisource; it applies only with --terminal-order nearest.\n"
                             "Exit: 0 validated success; 2 routing incomplete/conflicted; 1 input/I/O error.\n";
                return 0;
            }
            if (arg!="--input" && arg!="--output" && arg!="--algorithm" &&
                arg!="--max-iterations" && arg!="--net-order" && arg!="--terminal-order" &&
                arg!="--nearest-selector" &&
                arg!="--physical-routing" && arg!="--physical-config" && arg!="--steiner-lookahead" &&
                arg!="--lookahead-cost-excess" && arg!="--lookahead-max-rollout-work")
                throw std::invalid_argument("Unknown option: "+arg);
            if (arg=="--physical-routing") {
                physicalRouting=true;
                continue;
            }
            if (++i>=argc) throw std::invalid_argument("Missing value for "+arg);
            std::string value=argv[i];
            if (arg=="--input") input=value;
            else if (arg=="--physical-config") physicalConfigFile=value;
            else if (arg=="--output") output=value;
            else if (arg=="--algorithm") algorithm=value;
            else if (arg=="--net-order") {
                if (value!="numeric" && value!="reverse")
                    throw std::invalid_argument("net-order must be numeric or reverse");
                order=value=="reverse" ? NetOrder::Reverse : NetOrder::Numeric;
            }
            else if (arg=="--terminal-order") {
                if (value!="input" && value!="nearest")
                    throw std::invalid_argument("terminal-order must be input or nearest");
                terminalOrder=value=="nearest" ? TerminalOrder::Nearest : TerminalOrder::Input;
            }
            else if (arg=="--nearest-selector") {
                if (value!="repeated" && value!="multisource")
                    throw std::invalid_argument("nearest-selector must be repeated or multisource");
                nearestSelector=value=="repeated" ? NearestSelector::Repeated : NearestSelector::MultiSource;
            }
            else if (arg=="--steiner-lookahead") {
                if (value!="off" && value!="path" && value!="attachment")
                    throw std::invalid_argument("steiner-lookahead must be off, path, or attachment");
                lookaheadMode=value=="path" ? LookaheadMode::Path :
                              value=="attachment" ? LookaheadMode::Attachment : LookaheadMode::Off;
                if (lookaheadMode!=LookaheadMode::Off) terminalOrder=TerminalOrder::Nearest;
            }
            else if (arg=="--lookahead-cost-excess")
                lookaheadConfig.max_immediate_cost_excess=
                    static_cast<Cost>(nonnegativeSize(value,"lookahead-cost-excess"));
            else if (arg=="--lookahead-max-rollout-work")
                lookaheadConfig.max_rollout_work=nonnegativeSize(value,"lookahead-max-rollout-work");
            else maxIterations=positiveInteger(value);
        }
        std::unique_ptr<IRouter3D> router;
        if (algorithm=="astar") router=std::make_unique<AStar3D>();
        else if (algorithm=="bfs") router=std::make_unique<BFS3D>();
        else if (algorithm=="dijkstra") router=std::make_unique<Dijkstra3D>();
        else throw std::invalid_argument("Algorithm must be astar, bfs, or dijkstra");
        // equivalent() detects relative aliases, symlinks, and hardlinks alike.
        // Check before opening an output stream, which would truncate the input.
        if (std::filesystem::exists(output) && std::filesystem::equivalent(input,output))
            throw std::invalid_argument("Input and output must refer to different files");
        Layout layout=readLayoutFile(input);
        if (physicalRouting) {
            if (algorithm!="dijkstra") throw std::invalid_argument("Physical routing currently requires --algorithm dijkstra");
            if (physicalConfigFile.empty()) throw std::invalid_argument("Physical routing requires --physical-config FILE");
            PhysicalConfig config=readPhysicalConfig(physicalConfigFile,layout);
            PhysicalRun physical=routePhysical(layout,config,algorithm);
            writePhysicalRun(output,layout,config,physical);
            std::cout << (physical.validation.success?"SUCCESS":"INCOMPLETE")
                      << ": "<<layout.nets.size()-physical.validation.unrouted<<'/'<<layout.nets.size()
                      << " routed nets, total overflow "<<physical.validation.total_overflow
                      << ", max overflow "<<physical.validation.max_overflow<<"; "
                      <<physical.runtime_ms<<" ms\n";
            return physical.validation.success?0:2;
        }
        RoutingRun run=routeAll(layout,*router,maxIterations,order,terminalOrder,nearestSelector,
                                lookaheadMode,lookaheadConfig);
        writeRun(output,algorithm,layout,run);
        std::cout << (run.validation.success ? "SUCCESS" : "INCOMPLETE") << ": "
                  << run.validation.routed_nets << '/' << layout.nets.size() << " valid nets, "
                  << run.validation.unrouted_nets << " empty paths, " << run.validation.unresolved_conflicts
                  << " conflicting cells, " << run.validation.unconnected_terminals
                  << " unconnected terminals; " << run.runtime_ms << " ms\n";
        return run.validation.success ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "ERROR: " << error.what() << '\n';
        return 1;
    }
}
