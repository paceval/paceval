"""Exercise the default multi-graph search and its isolated ablations."""
import argparse
import csv
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

POSITIONS = (
    ("incident", "rn1qkbnr/pbpppppp/1p6/8/2P5/4PN2/PP1P1PPP/RNBQKB1R b KQkq - 2 3", 4),
    ("middlegame", "r2qkbnr/pppb1ppp/8/4p3/QnP1P3/3p1NN1/PP1P1PPP/R1B1KB1R w KQkq - 4 8", 3),
)


def search(binary, graph, fen, depth, out, flags):
    args = [str(binary), "--mode", "alphabeta", "--model", "4", "--graph-file", str(graph),
            "--fen", fen, "--depth", str(depth), "--quiescence", "2", "--search-ms", "0",
            "--search-nodes", "0", "--plies", "1", "--output", str(out), "--no-board", *flags]
    result = subprocess.run(args, capture_output=True, text=True, timeout=80)
    assert result.returncode == 0, result.stdout + result.stderr
    with (out / "selfplay_timeline.csv").open() as stream:
        row, = csv.DictReader(stream)
    assert int(row["search_depth_actual"]) == depth
    trace, = (line for line in result.stdout.splitlines() if line.startswith("V14_SEARCH "))
    counters = {key: int(value) for key, value in
                (part.split("=") for part in trace.split()[1:])}
    return (out / "root_move_rankings.csv").read_bytes(), row, counters


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", type=Path)
    parser.add_argument("graph", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        adaptive = directory / "nonzero.tsv"
        adaptive.write_text(args.graph.read_text() + "\nfeature.king_tactics\t0.5000\n")
        for name, fen, depth in POSITIONS:
            graph = args.graph if name == "incident" else adaptive
            baseline, old, _ = search(args.binary, graph, fen, depth, directory / f"{name}-reference",
                                      ["--no-v3-grouping", "--no-evasion-batching"])
            modes = {"default": [], "group_only": ["--no-evasion-batching"],
                     "batch_only": ["--no-v3-grouping"]}
            for mode, flags in modes.items():
                ranking, row, counters = search(args.binary, graph, fen, depth, directory / f"{name}-{mode}", flags)
                assert ranking == baseline, (name, mode)
                for field in ("chosen_uci", "tree_nodes", "leaf_nodes", "terminal_leaves"):
                    assert row[field] == old[field], (name, mode, field)
                assert (counters["grouped_base_rows"] > 0) == (mode != "batch_only"), counters
                if mode == "group_only":
                    assert counters["evasion_batches"] == 0, counters
                if name == "incident" and mode != "group_only":
                    assert counters["evasion_batches"] > 0, counters
                print(name, mode, "PASS", counters, flush=True)


if __name__ == "__main__":
    main()
