#include "AStar3D.hpp"
#include "BFS3D.hpp"
#include "Dijkstra3D.hpp"
#include "LayoutIO.hpp"
#include "JsonOutput.hpp"
#include "PhysicalRouting.hpp"
#include "NegotiatedRouting.hpp"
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
        std::string congestionVariant;
        std::string congestionNetOrder;
        Cost congestionAlpha=-1, congestionBeta=-1;
        int congestionMaxIterations=-1;
        double congestionRuntimeMs=-1;
        std::size_t congestionSelectiveLimit=64;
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
                             "              [--congestion d0|d1|d2|d3] [--congestion-alpha N] [--congestion-beta N]\n"
                             "              [--congestion-max-iterations N] [--congestion-runtime-ms N]\n"
                             "              [--congestion-net-order numeric|reverse] [--congestion-selective-limit N]\n"
                             "              [--help]\n"
                             "Defaults: data/chip_layout_hell.txt, astar, output.json, 10 total passes.\n"
                             "Nearest selector defaults to multisource; it applies only with --terminal-order nearest.\n"
                             "Exit: 0 validated success; 2 routing incomplete/conflicted; 1 input/I/O error.\n";
                return 0;
            }
            if (arg!="--input" && arg!="--output" && arg!="--algorithm" &&
                arg!="--max-iterations" && arg!="--net-order" && arg!="--terminal-order" &&
                arg!="--nearest-selector" &&
                arg!="--physical-routing" && arg!="--physical-config" && arg!="--congestion" &&
                arg!="--congestion-alpha" && arg!="--congestion-beta" && arg!="--congestion-max-iterations" &&
                arg!="--congestion-runtime-ms" && arg!="--congestion-net-order" && arg!="--congestion-selective-limit" && arg!="--steiner-lookahead" &&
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
            else if (arg=="--congestion") {
                if (value!="d0" && value!="d1" && value!="d2" && value!="d3") throw std::invalid_argument("congestion must be d0|d1|d2|d3"); congestionVariant=value;
            } else if (arg=="--congestion-alpha") congestionAlpha=static_cast<Cost>(nonnegativeSize(value,"congestion-alpha"));
            else if (arg=="--congestion-beta") congestionBeta=static_cast<Cost>(nonnegativeSize(value,"congestion-beta"));
            else if (arg=="--congestion-max-iterations") congestionMaxIterations=positiveInteger(value);
            else if (arg=="--congestion-runtime-ms") congestionRuntimeMs=static_cast<double>(nonnegativeSize(value,"congestion-runtime-ms"));
            else if (arg=="--congestion-net-order") {
                if (value!="numeric" && value!="reverse") throw std::invalid_argument("congestion-net-order must be numeric|reverse"); congestionNetOrder=value;
            } else if (arg=="--congestion-selective-limit") congestionSelectiveLimit=static_cast<std::size_t>(nonnegativeSize(value,"congestion-selective-limit"));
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
            if (!congestionVariant.empty()) config.congestion_variant=congestionVariant;
            if (!congestionNetOrder.empty()) config.net_order=congestionNetOrder;
            if (congestionAlpha>=0) config.congestion_alpha=congestionAlpha;
            if (congestionBeta>=0) config.congestion_beta=congestionBeta;
            if (congestionMaxIterations>=0) config.congestion_max_iterations=congestionMaxIterations;
            if (congestionRuntimeMs>=0) config.congestion_runtime_budget_ms=congestionRuntimeMs;
            CongestionConfig cc;
            cc.variant=config.congestion_variant=="d1"?CongestionVariant::D1:
                       config.congestion_variant=="d2"?CongestionVariant::D2:
                       config.congestion_variant=="d3"?CongestionVariant::D3:CongestionVariant::D0;
            cc.alpha=config.congestion_alpha; cc.beta=config.congestion_beta;
            cc.max_iterations=config.congestion_max_iterations; cc.runtime_budget_ms=config.congestion_runtime_budget_ms;
            cc.reverse_net_order=config.net_order=="reverse"; cc.selective_limit=congestionSelectiveLimit;
            CongestionRun congestion=routeCongested(layout,config,cc);
            writeCongestionRun(output,layout,config,congestion);
            std::cout << (congestion.initial.valid?"SUCCESS":"INCOMPLETE")
                      << ": variant "<<congestion.variant<<", incumbent unrouted "<<congestion.incumbent.unrouted
                      << ", total overflow "<<congestion.incumbent.total_overflow<<", ";
            std::cout<<congestion.runtime_ms<<" ms\n";
            return congestion.incumbent.valid&&congestion.incumbent.unrouted==0&&congestion.incumbent.total_overflow==0?0:2;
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
