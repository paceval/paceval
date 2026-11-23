#!/usr/bin/env python3
"""Independently grade selected legal alternatives with fixed-node Stockfish."""
import argparse
import json
from pathlib import Path

import chess
import chess.engine


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stockfish", type=Path)
    parser.add_argument("comparisons", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    nodes = 50000
    report = []
    with chess.engine.SimpleEngine.popen_uci(str(args.stockfish.resolve())) as engine:
        assert engine.id["name"].startswith("Stockfish")
        engine.configure({"Threads": 1, "Hash": 32, "Skill Level": 20})
        for path in args.comparisons:
            for line in path.read_text().splitlines():
                row = json.loads(line)
                baseline, candidate = row["v13"], row["v14"]
                case = baseline["case"]
                if not case.startswith(("historical_midgame", "v12_", "v13_game")):
                    continue
                board = chess.Board(baseline["fen"])
                choices = sorted({baseline["chosen"], candidate["chosen"]})
                variants = [("unrestricted", None)]
                variants.extend((choice, [chess.Move.from_uci(choice)]) for choice in choices)
                findings = {}
                for label, restriction in variants:
                    info = engine.analyse(board, chess.engine.Limit(nodes=nodes), game=object(),
                                          root_moves=restriction)
                    score = info["score"].pov(board.turn)
                    findings[label] = {
                        "cp": score.score(), "mate": score.mate(), "depth": info["depth"],
                        "nodes": info["nodes"], "pv": [move.uci() for move in info.get("pv", [])],
                    }
                report.append({"status": "PASS", "uci_id": engine.id["name"], "node_limit": nodes,
                               "case": case, "fen": baseline["fen"], "v13": baseline["chosen"],
                               "v14": candidate["chosen"], "stockfish_evaluations": findings})
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
