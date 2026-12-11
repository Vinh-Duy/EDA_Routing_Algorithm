CXX = c++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra -Wpedantic
PYTHON ?= python3
HEADERS := $(wildcard src/*.hpp)

.PHONY: all test sanitize benchmark figures visualize ci clean
all: router
router: src/main.cpp $(HEADERS) benchmarks/record_build.py Makefile
	$(CXX) $(CXXFLAGS) src/main.cpp -o $@
	$(PYTHON) benchmarks/record_build.py --compiler="$(CXX)" --flags="$(CXXFLAGS)"
build/multinet-layout-config-parser: benchmarks/parse_layout_config.cpp $(HEADERS)
	mkdir -p build
	$(CXX) -std=c++17 -Isrc benchmarks/parse_layout_config.cpp -o $@
build/test_router: tests/test_router.cpp $(HEADERS)
	mkdir -p build
	$(CXX) $(CXXFLAGS) -Isrc tests/test_router.cpp -o $@
test: router build/test_router build/multinet-layout-config-parser
	./build/test_router
	$(PYTHON) -m unittest discover -s tests -v
sanitize:
	mkdir -p build
	$(CXX) -std=c++17 -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer -Isrc tests/test_router.cpp -o build/test_router_sanitized
	UBSAN_OPTIONS="$${UBSAN_OPTIONS:-halt_on_error=1:print_stacktrace=1}" ./build/test_router_sanitized
benchmark: router
	$(PYTHON) benchmarks/run_benchmarks.py --skip-build --repetitions 20
figures:
	$(PYTHON) visualization/plot_results.py --csv build/benchmarks/results.csv --output-dir build/benchmarks/figures
visualize:
	$(PYTHON) visualization/visualize.py --input examples/sample-route.json --png build/routing.png --no-show
ci: router build/test_router build/multinet-layout-config-parser
	./build/test_router
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) tests/smoke_cli.py
clean:
	rm -f router build/test_router build/test_router_sanitized build/router-build.json build/multinet-layout-config-parser
