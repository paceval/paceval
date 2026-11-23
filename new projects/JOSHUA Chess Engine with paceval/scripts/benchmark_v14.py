#!/usr/bin/env python3
"""Compare authentic paceval builds using fixed chess positions and budgets."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import subprocess

import chess


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def run(binary, graph, root, label, fen, depth, q, millis, nodes, flags=(), model=4):
    out = root / label
    out.mkdir(parents=True, exist_ok=True)
    args = [str(binary.resolve()), "--mode", "alphabeta", "--model", str(model),
            "--depth", str(depth), "--quiescence", str(q), "--plies", "1",
            "--search-ms", str(millis), "--search-nodes", str(nodes),
            "--fen", fen, "--no-board", "--output", str(out.resolve()), *flags]
    if model == 4:
        args.extend(("--graph-file", str(graph.resolve())))
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, timeout=(millis / 1000 + 45) if millis else 120)
    (out / "console.log").write_text(result.stdout)
    result.check_returncode()
    row, = rows(out / "selfplay_timeline.csv")
    ranks = rows(out / "root_move_rankings.csv")
    evidence = json.loads((out / "run_evidence.json").read_text())
    board = chess.Board(fen)
    assert board.is_valid()
    legal = {move.uci() for move in board.legal_moves}
    assert int(row["legal_root_moves"]) == len(legal)
    assert {rank["uci"] for rank in ranks} == legal
    board.push_uci(row["chosen_uci"])
    assert board.fen(en_passant="fen") == row["fen_after"]
    assert evidence["adaptive_graph_version"] == 0
    trace = re.findall(r"^V14_SEARCH (.*)$", result.stdout, re.MULTILINE)
    alpha_beta = re.findall(r"alpha-beta TT_hits=(\d+) cutoffs=(\d+)", result.stdout)
    return {
        "status": "AUTHENTIC_PACEVAL", "case": label, "fen": fen, "model": model,
        "target_depth": depth, "quiescence": q, "ms_limit": millis, "node_limit": nodes,
        "completed_depth": int(row["search_depth_actual"]), "stop": row["search_budget_stop"],
        "root_moves": len(legal), "chosen": row["chosen_uci"],
        "score_kind": row.get("score_kind", "search"),
        "nodes": int(row["tree_nodes"]), "terminal_leaves": int(row["terminal_leaves"]),
        "graph_points": evidence["paceval_graph_point_evaluations"],
        "graph_registrations": evidence["paceval_graphs_created"],
        "adaptive_graph_points": evidence["adaptive_graph_evaluations"],
        "tt_hits": int(alpha_beta[0][0]), "alpha_beta_cutoffs": int(alpha_beta[0][1]),
        "search_seconds": float(row["tree_generation_s"]),
        "scores": {r["uci"]: float(r["white_score_cp"]) for r in ranks},
        **({k: int(v) for k, v in (word.split("=") for word in trace[0].split())} if trace else {})
    }


def independent_value(board, depth, ply):
    moves = list(board.legal_moves)
    if not moves:
        return (-30000 + ply) if board.is_check() else 0
    if board.halfmove_clock >= 100 or board.is_insufficient_material():
        return 0
    if not depth:
        values = (0, 100, 320, 330, 500, 900, 0)
        return (1 if board.turn else -1) * sum(
            values[piece.piece_type] * (1 if piece.color else -1)
            for piece in board.piece_map().values())
    best = -32001
    for move in moves:
        board.push(move)
        best = max(best, -independent_value(board, depth - 1, ply + 1))
        board.pop()
    return best


def verify_full_width(fen, depth, trial):
    board = chess.Board(fen)
    turn = 1 if board.turn else -1
    for move in list(board.legal_moves):
        board.push(move)
        expected = -turn * independent_value(board, depth - 1, 1)
        board.pop()
        assert trial["scores"][move.uci()] == expected, (trial["case"], move, expected)
    trial["python_full_width"] = "PASS"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--v13", type=Path, required=True)
    parser.add_argument("--v14", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--suite", choices=("short", "reference", "budget", "wall"), default="short")
    parser.add_argument("--case", action="append", default=[], help="Limit to named FEN cases.")
    args = parser.parse_args()
    assert Path(os.environ["PACEVAL_RUNTIME"]).is_file()
    repo = Path(__file__).resolve().parents[1]
    graph = repo / "config/active_graph.tsv"
    positions = {r["case"]: r["fen"] for r in rows(repo / "results/v14/positions.csv")}
    cases = []
    if args.suite == "short":
        for name in positions:
            cases.append((name, 3, 2, 0, 0, 4))
    if args.suite in ("short", "reference"):
        for name in ("mate", "castling", "en_passant", "promotion", "draw_50", "stalemate_child"):
            cases.append((name, 3, 0, 0, 0, 1))
    elif args.suite == "budget":
        for ms in (65000, 180000):
            for name in ("initial", "historical_midgame", "endgame", "forced"):
                cases.append((name, 7, 2, ms, 30000, 4))
    elif args.suite == "wall":
        # The two engines run sequentially. One branching
        # position is sufficient for a controlled wall-clock diagnostic.
        for ms in (65000, 180000):
            cases.append(("historical_midgame", 7, 2, ms, 0, 4))
    for name, depth, q, ms, nodes, model in cases:
        if args.case and name not in args.case:
            continue
        tag = f"{name}-d{depth}-q{q}-ms{ms}-n{nodes}"
        fen = positions[name]
        before = run(args.v13, graph, args.output, tag + "-v13", fen, depth, q, ms, nodes, model=model)
        after = run(args.v14, graph, args.output, tag + "-v14", fen, depth, q, ms, nodes, model=model)
        report = {"v13": before, "v14": after}
        if name == "forced":
            assert before["chosen"] == after["chosen"] == "e3a3"
            assert after["completed_depth"] == after["nodes"] == 0
            assert after["forced_root"] == 1 and after["score_kind"] == "forced_root_child"
        elif before["completed_depth"] == after["completed_depth"]:
            report["root_score_max_abs_difference"] = max(abs(before["scores"][m] - after["scores"][m])
                                                           for m in before["scores"])
            report["root_scores_agree"] = all(math.isclose(before["scores"][m], after["scores"][m],
                                                           rel_tol=1e-8, abs_tol=1e-7)
                                              for m in before["scores"])
            if args.suite == "short":
                assert report["root_scores_agree"], report
        if model == 1:
            verify_full_width(fen, depth, after)
        if args.suite == "short" and name in ("initial", "historical_midgame", "endgame"):
            cache_off = run(args.v14, graph, args.output, tag + "-v14-no-base-cache",
                            fen, depth, q, ms, nodes, ("--no-v3-base-cache",), model=model)
            assert cache_off["scores"] == after["scores"]
            assert cache_off["graph_points"] - after["graph_points"] == after["base_cache_hits"]
            report["v14_no_base_cache"] = cache_off
        if args.suite == "short" and name == "forced":
            fastpath_off = run(args.v14, graph, args.output, tag + "-v14-no-fastpath",
                               fen, depth, q, ms, nodes, ("--no-forced-root-fastpath",), model=model)
            assert fastpath_off["chosen"] == after["chosen"] and fastpath_off["completed_depth"] == depth
            report["v14_no_fastpath"] = fastpath_off
        with (args.output / "comparisons.jsonl").open("a") as stream:
            stream.write(json.dumps(report, sort_keys=True) + "\n")
        print(tag, "PASS", flush=True)


if __name__ == "__main__":
    main()
