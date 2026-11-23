# JOSHUA V14.1: Chess Search with Persistent paceval Mathematical Graphs

![Original JOSHUA chess research title illustration, restored from the V13 release](figures/JOSHUA_Chess_Research_Cover_2400x1200.png)

**Research release: 23 November 2026.** C++17, Linux Intel/AMD x86-64, authentic local paceval Mathematical Engine, fully legal chess-state handling, depth-limited Alpha-Beta, mathematical graph evaluation, autonomous Stockfish matches, and guarded adaptive-graph experiments. **This V14.1 release improves the mathematical execution organization and validates search equivalence on specified cases. It does not establish a gain in chess playing strength.**

The [**full English scientific whitepaper**](JOSHUA_Chess_Research_Whitepaper_EN.pdf) restores the original chess-and-computation title illustration and documents the real board positions, formula derivations, execution architecture, examples, and results. For V14.1-specific provenance consult [V14.1 release validation](V14_1_RELEASE_VALIDATION.md), [the previous V14 release audit](V14_RELEASE_VALIDATION.md), and the [exact mathematical graph catalog](docs/MATHEMATICAL_PACEVAL_GRAPH_CATALOG.md).

## 1. Purpose and scientific research question

JOSHUA is a research-oriented chess engine that deliberately separates *chess rules and search control* from *mathematical evaluation*. Given a legal board position, it enumerates legal decisions, explores continuations, evaluates board-derived mathematical features with **real persistent paceval computation graphs**, and records the final root ranking and chosen legal move.

The research investigates whether reusable mathematical graph construction, neural network conversion into executable formulas, graph reuse, independent multi-graph evaluation and auditable model updates can support a decision engine. It is **not** a claim that a formula engine replaces chess move generation or a modern dedicated chess engine's search and evaluation stack. In particular, the standard depth-seven search remains a C++ Alpha-Beta tree with paceval mathematical leaf scoring. The `joshua_long_graph` executable is a separate bounded full-width minimax-graph experiment.

The original paceval SDK and a compatible, **user-authorized** runtime are required for actual calculations. Neither the public GitHub package nor this README substitutes a native C++ imitation of paceval.

## 2. What actually changed in V14.1

The baseline V14 already handles forced root replies immediately; retains all legal root candidate scores; checks legal terminal conditions; has budget-safe iterative search and soundly restricted transposition cutoffs; reuses the classical V3 graph result for identical base inputs; and uses a composed V4-plus-adaptive final graph.

V14.1 adds two **independently disableable** execution changes:

| Change | Implemented behavior | How to isolate it |
|---|---|---|
| Grouped base/hidden graph evaluation | On a V3 cache miss, **one genuine** `paceval_dGetMultipleComputationsResultsExt` call evaluates the V3 base and all 12 independent V4 hidden graphs using the common feature declaration; the fused final graph then consumes their results. V3 cache hits still reuse their previously verified base value. | `--no-v3-grouping` |
| Final-level check-evasion batching | At the last quiescence level while in check, the host first identifies legal replies, terminal states, cache hits and required nonterminal scoring inputs. Already-needed distinct nonterminal evaluations can be batched without assuming that every ordinary Alpha-Beta branch is required. | `--no-evasion-batching` |

For controlled reference runs, `--no-v3-base-cache` disables the base cache and `--no-fused-adaptive` selects the previous separated final score path. All these paths still call the authentic paceval library. **A reduction in SDK call count is not by itself a demonstrated increase in completed depth or chess strength.**

## 3. The implementation: genuine mathematical graph responsibilities

| Component | Responsible implementation | Exact role |
|---|---|---|
| Chessboard and legal move rules | C++ chess state and independent `joshua_referee` | Legal moves, king safety, castling, en passant, promotion, checkmate/stalemate, SAN/UCI/FEN continuity |
| V1/V2/V3 classical evaluation | Persistent paceval graphs | Material, piece-square/positional, pawn structure, king shelter, tempo and composite scores |
| V4 neural inference | 12 independent paceval sigmoid graphs plus output graph | Mathematical function of 48 real board features, using fixed trained constants |
| V14.1 grouped V3+V4 stage | Genuine paceval multi-computation API | 13 independent graph results in one SDK invocation on a base-cache miss |
| Approved adaptive correction | Versioned whitelisted score expression; persistent paceval graph | Bounded coefficients and selected nonlinear chess feature products |
| V13/V14 fused score | Persistent paceval graph | Composes the neural residual and bounded adaptive correction with the classical V3 base |
| Completed root score reduction | Persistent paceval extreme-value graph | Max/min of completed move scores, independently checked against C++ |
| Alpha-Beta, quiescence, budgets, TT, move ordering | C++ host | Adaptive decision-tree traversal; not falsely described as graph evaluation |
| Automatic opponent and model management | Python controller + C++ referee | Alternating-color Stockfish games, logging, suggestions, frozen challenger/champion comparisons and rollback |
| Full-tree research demonstrations | `joshua_long_graph` and actual paceval minimax expressions | Bounded complete legal finite-horizon decision graph, separate from the main Alpha-Beta engine |

A typical V3 score in heuristic centipawn-like units is

```math
E_3 = 100(wp-bp)+320(wn-bn)+330(wb-bb)+500(wr-br)+900(wq-bq) + 13C+17D+3A+18K+P+S+H+T.
```

The 48 inputs to V4 include all 32 V3 features and 16 tactical proxy values. Twelve sigmoid hidden graphs calculate

```math
h_j(x) = \frac{1}{1+\exp(-(b_j + \sum_{i=1}^{48} W_{ji}(x_i-\mu_i)/\sigma_i))},\qquad j=1,\ldots,12.
```

The neural output contributes a clipped residual, and the adaptive model contributes another bounded correction:

```math
E_{\mathrm{final}}(s) = E_3(s) + \operatorname{clip}_{[-150,150]}\bigl(R_{V4}(s)\bigr)
  + \operatorname{clip}_{[-160,160]}\bigl(A_{\mathrm{approved}}(s)\bigr).
```

This is a *symbolic explanation*; the actual, fully parenthesized generated expression and decimal coefficients are exported by the executable. The formula's compiled internal representation is not available as a portable serialized paceval SDK graph. See [the mathematical catalog](docs/MATHEMATICAL_PACEVAL_GRAPH_CATALOG.md), [literal V4 graph expressions](formulas/v4_graph_expressions.tsv) and [original V13 composition notes](docs/V13_DEPTH7_GRAPH_FUSION.md).

## 4. Search depth, correctness and two real chess examples

The primary executable searches successive **complete** root iterations up to the requested target, typically `--depth 7 --quiescence 2`. The actual completed depth can be lower when a wall-clock or node cap stops the next iteration. Only a **fully completed** iteration is published. Quiescence extends selected captures and check replies, not every legal branch by two extra full plies.

**V13 genuine depth-seven nonterminal test.** With the original Linux paceval runtime, the legal FEN `8/7k/8/8/8/6K1/7P/8 w - - 0 1` reached depth **7/7**, selected `g3f4` (`Kf4`) and recorded 31,652 cumulatively visited search nodes and 1,077 distinct feature vectors. A deliberate 4,500-node cap on the normal initial position instead returned the last completed depth (depth 2). These are historical V13 technical checks, **not a proof of V14.1 depth-seven performance in a middlegame**.

![Real depth-seven endgame board before and after the recorded move](figures/v13_verified_depth7_board_pair.png)

**V14 forced-root example from a real Stockfish 16 archive.** Position `rr4k1/p4ppp/2p5/5b2/q7/4QPP1/KP2P2P/5BNR w - - 0 23` has exactly **one legal move**, `e3a3` (`Qa3`). V14/V14.1 can select it without iterative deepening, recording `search_depth_actual=0`, zero search tree nodes and a labelled child or terminal score. That is a correct *decision fastpath*, **not** a completed depth-seven search.

![Actual one-reply board before and after Qa3](figures/joshua_v14_forced_boards.png)

The [full whitepaper](JOSHUA_Chess_Research_Whitepaper_EN.pdf) additionally includes real archived Joshua-versus-Stockfish board scenes (`1...Nh6` and `6.Qg4`), the original V13 depth-seven evidence and the V14.1 multigraph integration.

## 5. Verified findings and their boundaries

| Evidence | Result | Correct interpretation |
|---|---|---|
| Historical V10 Stockfish archive | 250 completed indexed games, 0 Joshua wins, 8 draws, 242 losses | Prior **depth-two** era; cannot be compared as equal-budget V14.1 tournament |
| Previous V13 65-second research subset | 67 JOSHUA turns, mean completed depth about 3.72 | Historical subset with its own openings and parameters |
| Previous V13 180-second research subset | 63 JOSHUA turns, mean completed depth about 4.37; one depth-seven turn in a forced position | Different openings; not a controlled strength comparison |
| Later V13 archive reconstruction | 17 retained game archives; **784** primary Joshua searches, **75** reached depth 7 (all root fanouts at most eight); 709 hit the time limit | Later, larger archive, **not** the same 130-turn subset; shows that completed depth depends strongly on branching |
| V14.1 real SDK tests | **62 CTest checks passed** with the supplied paceval 4.27 runtime identified by SHA-256 in the validation file | Verified correctness of the tested rules, graphs, output and regression cases; no proof of absence of intermittent faults |
| V14.1 fixed-depth ablations | Full root rankings and chosen moves matched across default/individually disabled grouping and evasion batching for the specified incident and middlegame | Functional equivalence on these cases, not a universal proof |
| V14.1 previously failing FEN | 232 evasion-batch calls scoring 704 necessary positions; 15 extra V3 points under one grouping configuration | Evidence that the optimization path ran and that batching also has overhead/duplicate opportunities |
| V14 vs V14.1 single paired 65-second FEN | Both completed **depth 5**, both chose `c7c5`; V14 stopped for time, V14.1 for nodes | A single paired observation; **no established depth or playing-strength improvement** |

The V14.1 validation uses the newer authenticated original paceval 4.27 Linux library whose SHA-256 is `e24defcbc1038d8a47c549dfac4b533f3e83be7e02d25d3a9f54260082895ca6`. An earlier *different binary with the same version string* was associated with a numeric incident. Do not conflate versions by SDK version text alone; record the binary hash. The current tests do not prove the earlier intermittent failure cannot recur.

Detailed evidence: [V14.1](V14_1_RELEASE_VALIDATION.md), [V14](V14_RELEASE_VALIDATION.md), [archived V13 search reconstruction](results/v14_1/archive_summary.txt), [single-pair data](results/v14_1/budget65.json), [ablation counters](results/v14_1/fixed_depth_ablations.txt) and [API execution inventory](results/math_execution_inventory.csv).

## 6. Reproducible build: Linux x86-64

**Requirements:** C++17 compiler (GCC or Clang), CMake 3.16+, zlib development headers, Python 3, optional `python-chess` for validation, compatible glibc and **an authorized original paceval shared library**. Prebuilt binaries were linked against glibc symbols up to 2.38; rebuild from source on an older Linux distro. The GitHub archive is source/binary/documentation; it deliberately does not distribute a proprietary paceval runtime or license material.

```bash
cd /path/to/JOSHUA_V14_1_GitHub
export PACEVAL_RUNTIME=/absolute/path/libpaceval_linux_sharedLIB.so
python3 -m pip install -r requirements-validation.txt
cmake -S src -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j 2
ctest --test-dir build --output-on-failure
```

To inspect the genuine historical forced-root position in isolation:

```bash
build/joshua --mode alphabeta --model 4 --graph-file config/V14_factory_graph.tsv \
  --depth 7 --quiescence 2 --plies 1 --no-board \
  --search-ms 2500 --search-nodes 7000 \
  --fen 'rr4k1/p4ppp/2p5/5b2/q7/4QPP1/KP2P2P/5BNR w - - 0 23' \
  --output results/local_forced
```

To compare *the same mathematical evaluation* with individual V14.1 features disabled, run in clean output folders with identical FEN, graph file, depth, budget and SDK library hash:

```bash
build/joshua --mode alphabeta --model 4 --depth 3 --quiescence 2 \
  --plies 1 --no-board --fen '8/7k/8/8/8/6K1/7P/8 w - - 0 1' \
  --graph-file config/V14_factory_graph.tsv \
  --no-v3-grouping --no-evasion-batching --output results/ablation_baseline
```

Remove one or both `--no-...` flags for paired trials. The reference output directories must be distinct. The **full** fixed-depth root scores, not just the chosen move, must agree within the established numerical tolerances.

## 7. Existing private Linux installation and actual Stockfish matches

The flat private deployment **does not include a proprietary paceval library**; keep your already authorized `.so` and the existing `stockfish_sessions` data. The ZIP contains a factory graph only, so it does not overwrite your actively learned graph TSV. Stop any currently running Joshua process before upgrading and back up the deployment.

```bash
cd "$HOME/Dropbox/joshua_autoplay"
unzip -o "$HOME/Downloads/JOSHUA_V14.1_Linux_x64.zip"
chmod 755 joshua joshua_referee joshua_selfplay joshua_long_graph run_stockfish_matches.sh
export PACEVAL_RUNTIME=/absolute/path/to/your/libpaceval_linux_sharedLIB.so
```

Run a **small functional Stockfish smoke test**, two color-swapped games capped at 10 plies each. These games are intentionally **not** complete competitive matches; learning is frozen:

```bash
./run_stockfish_matches.sh \
  --stockfish /usr/games/stockfish --max-games 2 --max-plies 10 \
  --depth 3 --quiescence 2 --joshua-search-ms 2500 \
  --joshua-search-nodes 7000 --move-timeout 12 \
  --stockfish-nodes 1000 --teacher-nodes 2500 --stockfish-skill 20 \
  --minimum-pairs-per-version 4 --champion-pairs 4 \
  --progress-seconds 2 --max-logs-mb 25 --no-adapt
```

For **real full-length** alternating-color games, use `--max-plies 400`, `--depth 7`, `--joshua-search-ms 65000`, `--joshua-search-nodes 750000`, and `--move-timeout 120`, keeping a fresh output directory or separately archived prior sessions. Specify `--max-games 2` for an initial complete pair or `--max-games 0` for continuous operation; the controller does not prove that any specific requested depth completes. The controller can adapt candidate graphs by default; use `--no-adapt` for a strength comparison with a fixed champion.

**Read the effect of the limits correctly:** a 65,000 ms soft budget and a 750,000-node hard cap can stop a position at depth 3-6, even though the target is 7. Retain actual depth and stop reason per move. External Stockfish must be installed separately.

## 8. Graph learning, independent referee and audit trail

The controller records the board before Joshua's move, the played legal UCI/SAN move, the resulting FEN, match outcomes, teacher scores, model state and candidate assessment. The independent C++ referee validates chess legality and match termination; it does *not* certify that the move is a strong decision. A candidate graph can change only within the approved bounded formula/parameter family. After local training/holdout checks, the frozen old champion and challenger must finish actual color-paired games; incomplete games **cannot** promote a challenger. The release does not establish that a candidate has ever improved the engine's actual playing strength.

Human-readable mathematical and match outputs:

| Output | What it proves / contains |
|---|---|
| `stockfish_sessions/active_graph.tsv` | Current version and permitted learned coefficients; not a serialized optimized computation graph |
| `stockfish_sessions/active_graph_expression.txt` | Exact adaptive formula text created for execution |
| `stockfish_sessions/active_full_graph_catalog.csv` | Registered paceval formula strings and **actually evaluated** graph-point counters |
| `stockfish_sessions/archives/game_*.zip` | Game/move logs, timestamps, FENs, root rankings, graph evidence, adaptive gate reports |
| `paceval_v13_fused_score.txt` inside a move output | Full generated combined neural plus adaptive paceval expression |
| `results/v14_1/fixed_depth_ablations.txt` | V14.1 graph grouping and terminal-evasion batch trace counters |
| `results/math_execution_inventory.csv` | Each function and its true owner (C++ host versus paceval) |
| `formulas/v4_graph_expressions.tsv` | Stored literal neural expression graph definitions |

The rotating ZIP history has a user-configurable cap (historically 25 MB). Old per-game ZIPs are deleted when the cap is reached; back them up separately for any 250-game research analysis. Model snapshots, summary reports and active state must be backed up as well.

## 9. Reproducible research plan and unresolved questions

1. Fix a representative FEN suite (opening, tactical middlegame, king/pawn endgame, check replies, castling, en passant, promotion and draw thresholds). Verify identical legal root rankings at fixed depth across all optimization ablations.
2. Collect graph counters, grouped API calls, actual completed depth, node counts, budget stops and independent numerical checks. Investigate possible repeated base keys within a pending batch; grouping can do redundant work when caches are cold.
3. Run paired search tests at equal node budget and separately at equal elapsed time with the *same SDK binary hash*, CPU and thread settings, graph version and FEN. A single FEN pair is only an observation, not a general conclusion.
4. Compare complete Stockfish color-swapped games under a **frozen score model** before studying the autonomous learning gate. Track game samples and independent openings; avoid over-interpreting draws or score variation.
5. Implement further search or graph transformations only with correctness gates. Investigate TT reuse, safe move ordering, path-aware repetition, persistent worker processes, safe batch speculation and CPU thread oversubscription.

### Scientific limits

JOSHUA's FEN-only search has no pre-root repetition history, and its recursive search has not yet added full path-based repetition scoring. The separate match controller detects repetition in played games. The Stockfish 15.1/16 archive and the supplied current paceval 4.27 build have separate provenance and must not be silently mixed. Static opening and middlegame positions are not a statistically representative tournament. An enlarged mathematical graph, more SDK batch rows or fewer SDK calls cannot by itself prove improved depth, correctness across every case, tactical quality or Elo.

## 10. Project structure and further reading

```text
src/                 C++ engine, chess rules, native paceval API wrapper, referee
bin/                 Compiled Linux Intel/AMD x86-64 programs
scripts/             Real Stockfish match controller, model gates, tests, paper generators
config/              Factory graph and locally maintained active learned state
formulas/            Human-readable trained V4 weights and literal formula expressions
figures/             Original chess research cover and verified FEN board diagrams
results/v14_1/       V14.1 SDK verification, real search data and ablation evidence
results/v14/         Earlier V14 fixed-depth and Stockfish smoke evidence
docs/                Mathematical, historical and implementation reference notes
tests/               CTest/Python/SDK and independent chess regression tests
JOSHUA_Chess_Research_Whitepaper_EN.pdf   One current English whitepaper
```

**References:** [paceval Mathematical Engine API](https://paceval.com/api/), [Stockfish project](https://github.com/official-stockfish/Stockfish), [FIDE Laws of Chess](https://handbook.fide.com/chapter/E012023), Knuth & Moore, *An Analysis of Alpha-Beta Pruning* (1975), [DOI](https://doi.org/10.1016/0004-3702(75)90019-3). Consult [licensing and source provenance](LICENSE_NOTICES.md) before public release.

**Regenerating the whitepaper:** `python3 scripts/make_v14_1_whitepaper.py`. This documentation-only tool requires `reportlab`, `Pillow` and `matplotlib`; the older `scripts/make_v14_whitepaper.py` now forwards to the current generator and no longer recreates the obsolete dark cover. The original cover is `figures/JOSHUA_Chess_Research_Cover_2400x1200.png` (SHA-256 `3f603289c5c4c41ca954cc3ecea504e37a43755e7b802396d1b552f2655373d7`).

**Release integrity:** This documentation restoration changes the README, PDF, cover reference and the paper-generation script. It does **not** alter the four compiled C++ engine programs or claim to have rerun the complete original V14.1/Stockfish test suite under a new runtime.
