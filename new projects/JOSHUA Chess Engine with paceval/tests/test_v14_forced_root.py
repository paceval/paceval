"""Exercise forced roots in the real engine and the production match controller."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from stockfish_match import joshua_choice, parse_model

FEN = "rr4k1/p4ppp/2p5/5b2/q7/4QPP1/KP2P2P/5BNR w - -"


def main():
    binary, graph = (Path(arg).resolve() for arg in sys.argv[1:])
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for halfmove, fullmove, kind in ((0, 23, "forced_root_child"),
                                        (99, 51, "forced_root_terminal")):
            out = root / kind
            choice = joshua_choice(binary, f"{FEN} {halfmove} {fullmove}", parse_model(graph),
                                   graph, 7, 2, 25, out, None, 5)
            with (out / "selfplay_timeline.csv").open() as stream:
                row, = list(csv.DictReader(stream))
            evidence = json.loads((out / "run_evidence.json").read_text())
            assert choice["move"] == "e3a3"
            assert choice["evidence"]["score_kind"] == kind
            assert row["search_depth_actual"] == row["tree_nodes"] == "0"
            assert row["search_budget_stop"] == "none"
            assert "DEPTH_COMPLETED" not in (out / "engine_console.log").read_text()
            assert (evidence["adaptive_graph_evaluations"] > 0) == (halfmove == 0)
            if halfmove:
                assert choice["score"] == 0.0
                assert row["terminal_leaves"] == "1"


if __name__ == "__main__":
    main()
