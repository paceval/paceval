#!/usr/bin/env python3
"""Verify archived game transitions and inventory all five source snapshots."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from zipfile import ZipFile

import chess


def file_digest(data):
    return sha256(data).hexdigest()


def inspect_game(archive, latest):
    with ZipFile(BytesIO(archive)) as game:
        assert game.testzip() is None

        def load(name):
            path = next(p for p in game.namelist() if p.rsplit("/", 1)[-1] == name)
            return json.loads(game.read(path))

        summary = load("summary.json")
        moves = load("moves.json")
        adaptation = load("adaptation.json")
        board = chess.Board(moves[0]["fen_before"])
        positions = {}
        for move in moves:
            assert board.fen(en_passant="fen") == move["fen_before"], (summary["game"], move)
            positions[move["ply"]] = board.copy()
            board.push_uci(move["uci"])
            assert board.fen(en_passant="fen") == move["fen_after"], (summary["game"], move)
        result = {
            "game": summary["game"], "result": summary["result"], "termination": summary["termination"],
            "plies": len(moves), "stockfish": summary.get("stockfish_id"),
            "model": summary.get("model_used"), "model_after": summary.get("model_after"),
            "adaptation_status": adaptation["status"],
        }
        if latest:
            plies = []
            for name in game.namelist():
                if not name.endswith("/selfplay_timeline.csv"):
                    continue
                folder = name.rsplit("/", 1)[0]
                ply = int(folder.rsplit("_", 1)[-1])
                row, = list(csv.DictReader(StringIO(game.read(name).decode())))
                ev = json.loads(game.read(folder + "/run_evidence.json"))
                console = game.read(folder + "/engine_console.log").decode(errors="replace")
                assert "DEPTH_COMPLETED" in console
                assert ev["adaptive_graph_evaluations"] > 0
                assert ev["paceval_graph_point_evaluations"] == int(row["paceval_graph_points_total"])
                assert positions[ply].legal_moves.count() == int(row["legal_root_moves"])
                assert moves[ply - 1]["uci"] == row["chosen_uci"]
                assert moves[ply - 1]["fen_before"] == row["fen_before"]
                plies.append({"ply": ply, "uci": row["chosen_uci"],
                              "root_moves": int(row["legal_root_moves"]),
                              "depth": int(row["search_depth_actual"]), "stop": row["search_budget_stop"],
                              "graph_points": ev["paceval_graph_point_evaluations"],
                              "model": ev["adaptive_graph_version"],
                              "adaptive_points": ev["adaptive_graph_evaluations"],
                              "ms_limit": ev["v13_search_ms_budget"], "node_limit": ev["v13_search_node_budget"]})
            result["depth_counts"] = dict(Counter(ply["depth"] for ply in plies))
            result["plies_with_search"] = sorted(plies, key=lambda ply: ply["ply"])
        return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("handoff", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sources = []
    for path in sorted(args.handoff.glob("0[26]*/*.zip")):
        with ZipFile(path) as source:
            names = source.namelist()
            tree = {name.split("/src/", 1)[-1]: file_digest(source.read(name))
                    for name in names if "/src/" in name and name.endswith((".cpp", ".h"))}
            sources.append({"archive": path.name, "source_files": tree,
                            "tactical_fens": [name for name in names if name.endswith("/v12_critical_positions.csv")]})
    matches = []
    for path in sorted(args.handoff.glob("0[45]*/*.zip")):
        latest = path.parent.name.startswith("04")
        with ZipFile(path) as pack:
            names = sorted(n for n in pack.namelist() if "/archives/game_" in n and n.endswith(".zip"))
            games = [inspect_game(pack.read(name), latest) for name in names]
            matches.append({"archive": path.name, "games": games})
    args.output.write_text(json.dumps({"sources": sources, "match_archives": matches}, indent=2) + "\n")


if __name__ == "__main__":
    main()
