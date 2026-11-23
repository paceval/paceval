# JOSHUA V14.1

![JOSHUA V14.1 research cover](figures/joshua_v14_cover.png)

JOSHUA is a C++17 chess-engine research demonstrator with a local paceval mathematical runtime. It makes a fixed evaluation model and the search decisions driven by it observable. A position enters as a FEN, and the engine writes the legal root alternatives, scores, selected move, stop status and actual graph catalog. This is useful when evaluating a change to a decision system whose model and search policy need separate validation.

## What changed in V14.1

- A V3 cache miss uses one real paceval call for the V3 base and the twelve V4 hidden outputs when the fused adaptive model is active. Cache hits reuse the V3 value and evaluate only the hidden graphs.
- The final quiescence evasion layer batches nonterminal positions the search already needs. Terminal checks, root ranking and the adaptive graph policy retain their V14 semantics.
- Use `--no-v3-grouping` and `--no-evasion-batching` to isolate each change. See [V14.1 release validation](V14_1_RELEASE_VALIDATION.md) for the test evidence and limits.

## V14 baseline behavior

- A single legal root reply is selected without iterative deepening. Its reported depth and search-node count are zero. The score is labelled as a static child evaluation or an exact terminal value.
- Alpha-beta keeps complete root rankings. It precomputes move ordering, skips repeated legal-move generation at the quiescence entry and evaluates stand pat only outside check.
- The transposition table accepts an exact result or a bound that already closes the current window. Keys retain the move-rule clock, remaining depth and root-relative ply. Other entries can order moves.
- V4 positions with identical 32-feature V3 inputs reuse the original paceval V3 graph result. Cache misses execute the same graph and independent check. The original twelve hidden graphs and the fused adaptive output continue to run on the supplied runtime.
- The long-graph executable now registers its minimax handle with the SDK wrapper before evaluation. The controller records the forced-root score type and accepts exact terminal handling without an adaptive score.

See the [English whitepaper](JOSHUA_Chess_Research_Whitepaper_EN.pdf) and [release validation](V14_RELEASE_VALIDATION.md). The [formula inventory](results/math_execution_inventory.csv) maps each evaluation stage to its execution owner.

## Build and run on Linux x86-64

Use a C++17 compiler, CMake 3.16 or later, zlib development headers, Python 3 and an authorized compatible paceval shared library. The default build resolves SDK symbols dynamically. The library is required for paceval execution. The bundled executables import glibc symbols up to version 2.38. Build from source on an older Linux distribution.

```bash
export PACEVAL_RUNTIME=/absolute/path/libpaceval_linux_sharedLIB.so
python3 -m pip install -r requirements-validation.txt
cmake -S src -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j 2
ctest --test-dir build --output-on-failure
```

Run the verified one-reply position and inspect the generated timeline.

```bash
build/joshua --mode alphabeta --model 4 --graph-file config/active_graph.tsv \
  --depth 7 --quiescence 2 --plies 1 --no-board \
  --search-ms 2500 --search-nodes 7000 \
  --fen 'rr4k1/p4ppp/2p5/5b2/q7/4QPP1/KP2P2P/5BNR w - - 0 23' \
  --output results/local_forced
```

`--no-forced-root-fastpath` and `--no-v3-base-cache` support controlled comparisons. Pass `--search-ms 0` or `--search-nodes 0` to disable that limit for a bounded experiment. The wall clock is checked at node intervals, so the CLI time is a soft limit. A budget exhaustion before any complete iteration remains an error for a branching root.

## Controlled Stockfish smoke test

Install standalone Stockfish and use a fresh output directory. The following runs one color pair, capped at ten plies per game, with learning frozen. The controller checks legality through the independent referee. The stockfish parameters describe this functional test only.

```bash
python3 scripts/stockfish_match.py \
  --stockfish /usr/games/stockfish --joshua build/joshua --referee build/joshua_referee \
  --output stockfish_v14_smoke --depth 3 --quiescence 2 --joshua-search-ms 2500 \
  --joshua-search-nodes 7000 --move-timeout 12 --stockfish-nodes 1000 \
  --teacher-nodes 2500 --stockfish-skill 20 --minimum-pairs-per-version 4 \
  --champion-pairs 4 --progress-seconds 2 --max-logs-mb 25 --max-games 2 \
  --max-plies 10 --no-adapt
```

For a larger frozen-model trial, use a fresh output directory and set depth to 7, the JOSHUA wall budget to 65000 ms, the node budget to 750000, the external watchdog to 120 seconds, the game cap to 8 and the ply cap to 400. The controller rotates archived ZIP logs at the configured limit. Preserve the archives externally together with `match_index.json`, `strength_summary.json`, the active graph TSV, expression and catalog, and any version and candidate reports.

## Reproduce the search comparisons

Build the original V13 source independently, with the same toolchain and the same authorized runtime. The [comparison script](scripts/benchmark_v14.py) uses the [frozen FEN set](results/v14/positions.csv), verifies move legality with python-chess and captures the complete output for each comparison.

```bash
python3 scripts/benchmark_v14.py --v13 /absolute/path/to/v13/build/joshua \
  --v14 build/joshua --suite short --output /tmp/joshua-v14-short
```

Use fresh output directories for `--suite budget` and `--suite wall`. The budget suite uses the same node caps in both engines, while the wall suite disables the node cap. The reference suite compares the complete set of root scores against independent full-width enumeration at depth 3 under the material model. The V4 fused and unfused numerical checks are covered by CTest.

## Scientific scope

The archived 65-second and 180-second matches used different openings. Depth, graph point count and chess strength have distinct evidence requirements. The V14 experiments address search behavior and model consistency. Playing-strength improvement remains unestablished. The FEN-only command carries no pre-root repetition history, and the recursive search still lacks path-based repetition scoring. The match controller separately adjudicates repeated positions. Champion/Challenger policy remains in place when adaptation is enabled.

Technical references include Knuth and Moore's analysis of alpha-beta, FIDE's draw rules, the paceval API and the upstream Stockfish project. [Alpha-beta research](https://doi.org/10.1016/0004-3702(75)90019-3) · [FIDE Laws of Chess](https://handbook.fide.com/chapter/E012023) · [paceval API](https://paceval.com/api/) · [Stockfish releases](https://github.com/official-stockfish/Stockfish/releases)

See [source and licensing notices](LICENSE_NOTICES.md) before redistribution.
