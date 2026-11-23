#!/usr/bin/env python3
"""Regenerate the English V14 whitepaper and the verified chess figures."""
import csv
import json
from pathlib import Path
from math import hypot

import chess
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "JOSHUA_Chess_Research_Whitepaper_EN.pdf"
RESULTS = ROOT / "results/v14"
FIGURES = ROOT / "figures"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DARK = "#14252b"
TEAL = "#24675d"
PAPER = "#f7f5ed"
LIGHT_SQUARE = "#f0dfbe"
DARK_SQUARE = "#9ca889"
ACCENT = "#bd6d36"
GLYPHS = {"k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟"}


def draw_board(pdf, board, x, y, size, arrow=None):
    pdf.saveState()
    square_size = size / 8
    for square in chess.SQUARES:
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        pdf.setFillColor(Hex(DARK_SQUARE if (file + rank) % 2 == 0 else LIGHT_SQUARE))
        pdf.rect(x + file * square_size, y + rank * square_size, square_size, square_size, stroke=0, fill=1)
    pdf.setFont("ChessGlyphs", square_size * 0.82)
    for square, piece in board.piece_map().items():
        file, rank = chess.square_file(square), chess.square_rank(square)
        pdf.setFillColor(Hex("#fffdf2" if piece.color else DARK))
        pdf.setStrokeColor(Hex(DARK))
        pdf.setLineWidth(0.45)
        glyph = GLYPHS[piece.symbol().lower()]
        text = pdf.beginText(x + (file + 0.5) * square_size -
                             pdfmetrics.stringWidth(glyph, "ChessGlyphs", square_size * 0.82) / 2,
                             y + (rank + 0.18) * square_size)
        text.setTextRenderMode(2)
        text.textOut(glyph)
        text.setTextRenderMode(0)
        pdf.drawText(text)
    pdf.setFillColor(Hex(DARK))
    pdf.setFont("Sans", 7)
    for index in range(8):
        offset = (0.5 + index) * square_size
        pdf.drawCentredString(x + offset, y - 11, chess.FILE_NAMES[index])
        pdf.drawRightString(x - 5, y + offset - 2, str(index + 1))
    if arrow:
        pdf.setStrokeColor(Hex(ACCENT))
        pdf.setLineWidth(2.5)
        pdf.setDash(3, 2)
        for square in (arrow.from_square, arrow.to_square):
            file, rank = chess.square_file(square), chess.square_rank(square)
            pdf.rect(x + file * square_size + 2, y + rank * square_size + 2,
                     square_size - 4, square_size - 4, stroke=1, fill=0)
        pdf.setDash()
        start_x = x + (chess.square_file(arrow.from_square) + 0.5) * square_size
        start_y = y + (chess.square_rank(arrow.from_square) + 0.5) * square_size
        end_x = x + (chess.square_file(arrow.to_square) + 0.5) * square_size
        end_y = y + (chess.square_rank(arrow.to_square) + 0.5) * square_size
        distance = hypot(end_x - start_x, end_y - start_y)
        dx, dy = (end_x - start_x) / distance, (end_y - start_y) / distance
        tip_x, tip_y = end_x - dx * square_size * 0.52, end_y - dy * square_size * 0.52
        pdf.line(start_x + dx * square_size * 0.54, start_y + dy * square_size * 0.54, tip_x, tip_y)
        pdf.line(tip_x, tip_y, tip_x - 6 * dx + 4 * dy, tip_y - 6 * dy - 4 * dx)
        pdf.line(tip_x, tip_y, tip_x - 6 * dx - 4 * dy, tip_y - 6 * dy + 4 * dx)
    pdf.restoreState()


def build_cover(board):
    im = Image.new("RGB", (2400, 1200), DARK)
    draw = ImageDraw.Draw(im)
    title = ImageFont.truetype(FONT, 170)
    subtitle = ImageFont.truetype(FONT, 56)
    pieces = ImageFont.truetype(FONT, 88)
    label = ImageFont.truetype(FONT, 29)
    draw.rectangle((120, 145, 230, 157), fill="#dfa36d")
    draw.text((120, 268), "JOSHUA V14.1", font=title, fill=PAPER)
    draw.text((131, 509), "Chess search with persistent", font=subtitle, fill="#dee6cf")
    draw.text((131, 584), "paceval evaluation graphs", font=subtitle, fill="#dee6cf")
    draw.text((133, 960), "C++17    /    RESEARCH REPORT    /    NOVEMBER 2026",
              font=label, fill="#dfa36d")
    for square in chess.SQUARES:
        file, rank = chess.square_file(square), chess.square_rank(square)
        x, y = 1432 + 105 * file, 168 + 105 * (7 - rank)
        draw.rectangle((x, y, x + 104, y + 104), fill=DARK_SQUARE if (file + rank) % 2 == 0 else LIGHT_SQUARE)
        piece = board.piece_at(square)
        if piece:
            draw.text((x + 52, y + 51), GLYPHS[piece.symbol().lower()], font=pieces, anchor="mm",
                      fill=PAPER if piece.color else DARK, stroke_width=1, stroke_fill=DARK)
    im.save(FIGURES / "joshua_v14_cover.png", optimize=True)


def Hex(value):
    return colors.HexColor(value)


class Paper:
    def __init__(self):
        self.pdf = Canvas(str(OUT), pagesize=A4, pageCompression=1, invariant=True)
        self.pdf.setTitle("JOSHUA V14.1 | Chess search with persistent paceval evaluation graphs")
        self.width, self.height = A4
        self.page = 0

    def heading(self, title, label):
        self.page += 1
        pdf = self.pdf
        pdf.setFillColor(Hex(PAPER))
        pdf.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        pdf.setFillColor(Hex(TEAL))
        pdf.setFont("SansBold", 10)
        pdf.drawString(43, 799, "JOSHUA V14.1    /    " + label.upper())
        pdf.setStrokeColor(Hex("#b9c7b8"))
        pdf.line(43, 783, 552, 783)
        pdf.setFillColor(Hex(DARK))
        pdf.setFont("SansBold", 29)
        pdf.drawString(43, 741, title)
        pdf.setFont("Sans", 9)
        pdf.drawString(43, 33, "Engine search and mathematical execution")
        pdf.drawRightString(552, 33, str(self.page))
        return 701

    def paragraph(self, text, y, font="Sans", size=11, width=509):
        pdf = self.pdf
        words = text.split()
        lines = []
        line = ""
        for word in words:
            joined = (line + " " + word).strip()
            if pdfmetrics.stringWidth(joined, font, size) > width and line:
                lines.append(line)
                line = word
            else:
                line = joined
        lines.append(line)
        pdf.setFont(font, size)
        pdf.setFillColor(Hex(DARK))
        for line in lines:
            assert y > 55, "Whitepaper text overflow"
            pdf.drawString(43, y, line)
            y -= size * 1.45
        return y - 10

    def subsection(self, title, text, y):
        y = self.paragraph(title, y, "SansBold", 14)
        return self.paragraph(text, y)

    def finish_page(self):
        self.pdf.showPage()


def load_positions():
    with (RESULTS / "positions.csv").open() as stream:
        return {row["case"]: chess.Board(row["fen"]) for row in csv.DictReader(stream)}


def main():
    for name, path in (("ChessGlyphs", FONT),
                       ("Sans", FONT),
                       ("SansBold", FONT.replace(".ttf", "-Bold.ttf")),
                       ("Mono", FONT.replace("Sans.ttf", "SansMono.ttf"))):
        pdfmetrics.registerFont(TTFont(name, path))
    boards = load_positions()
    forced = boards["forced"]
    assert forced.is_valid() and list(forced.legal_moves) == [chess.Move.from_uci("e3a3")]
    reply = next(iter(forced.legal_moves))
    assert forced.san(reply) == "Qa3"
    future = forced.copy()
    future.push(reply)
    build_cover(forced)
    figure = Canvas(str(FIGURES / "joshua_v14_forced_boards.pdf"), pagesize=(525, 270), invariant=True)
    draw_board(figure, forced, 18, 30, 225, reply)
    draw_board(figure, future, 280, 30, 225, reply)
    figure.save()

    p = Paper()
    c = p.pdf
    y = p.heading("Chess search with persistent", "research report")
    y = p.paragraph("paceval evaluation graphs", 706, "SansBold", 29)
    c.drawImage(str(FIGURES / "joshua_v14_cover.png"), 43, 370, width=509, height=254.5)
    y = p.subsection("Abstract", "JOSHUA V14.1 evaluates chess positions with the original local paceval runtime. "
                     "This release studies search accounting, repeated graph inputs and complete root rankings on "
                     "fixed positions. It adds a distinct path for an only legal move and verifies bounded search "
                     "against the original V13 source, independent chess rules and a material-only full-width reference.", 329)
    p.paragraph("The work addresses a reproducibility problem in decision-system development. A recorded position, "
                "model, resource budget and result can be inspected independently. The tests support functional "
                "conclusions about the search and evaluation pipeline. Playing-strength improvement remains unestablished.", y)
    p.finish_page()

    y = p.heading("A forced reply in the archive", "chess evidence")
    y = p.paragraph("Game 4, ply 45 of the Stockfish 16 V13 archive. White was to move. "
                    "Independent move generation found one legal reply, Queen to a3 (e3a3). "
                    "Amber outlines and arrows mark the queen's move.", y)
    draw_board(c, forced, 55, 366, 220, reply)
    draw_board(c, future, 316, 366, 220, reply)
    c.setFillColor(Hex(DARK))
    c.setFont("SansBold", 10)
    c.drawString(55, 332, "Before the reply")
    c.drawString(316, 332, "After Qa3")
    y = p.paragraph(forced.fen(en_passant="fen"), 302, "Mono", 9)
    y = p.paragraph(future.fen(en_passant="fen"), y, "Mono", 9)
    y = p.subsection("What the depth field means", "With a single legal move, V14 can decide immediately. "
                     "It reports zero completed search plies and zero search nodes. A nonterminal child may "
                     "receive one static evaluation. An immediately terminal child has a rule-derived result. "
                     "The timeline identifies these two score types explicitly.", y - 12)
    p.paragraph("Every branching-root depth reported as complete includes every legal move. If time or nodes "
                "expire partway through an iteration, the previous complete ranking remains authoritative.", y)
    p.finish_page()

    y = p.heading("Search and evaluation", "method")
    y = p.subsection("Alpha-beta and the transposition table", "The host executes iterative alpha-beta with "
                     "a full window per root alternative. It orders moves by the preferred move, promotion "
                     "and capture, preserving order on equal priority. A cached exact score can return directly. "
                     "A lower bound can return at or above beta, and an upper bound can return at or below alpha. "
                     "Other entries can order moves. Remaining depth, halfmove clock and ply remain in the key.", y)
    y = p.subsection("Quiescence and terminal events", "The horizon enters quiescence without an extra legal-move "
                     "generation pass. The quiescence node checks mate and stalemate before evaluating. Its stand-pat "
                     "score is available outside check. The bounded evasion and tactical extension policies follow "
                     "the V13 configuration. Auto-claim behavior is a defined research policy.", y)
    y = p.subsection("Persistent mathematical graphs", "A V4 leaf supplies literal board features to paceval. V14.1 groups the V3 base on cache misses with the twelve hidden graphs and batches independent nonterminal replies at the final quiescence evasion layer. "
                     "The V3 weighted score uses the first 32 features. Twelve persistent sigmoid graphs receive all "
                     "48 features, and a fused graph combines the hidden outputs, the V3 base and the bounded adaptive "
                     "correction. The V3 cache keys exactly those 32 inputs and stores the original graph result.", y)
    y = p.subsection("Execution and independent checking", "The alpha-beta path evaluates scalar base scores and "
                     "uses the SDK multi-graph interface for hidden units. Its final root min or max runs in paceval. "
                     "Research mode and the long-graph executable use batches of independent inputs. "
                     "Native reference code checks the graph arithmetic, and Python checks full-width material search.", y)
    p.paragraph("The SDK graph catalog records the complete executed expressions, the registration order "
                "and the number of evaluated graph-point pairs. A point represents one graph evaluated on one input.", y)
    p.finish_page()

    y = p.heading("Functional verification", "results")
    y = p.subsection("Archive reconstruction", "The original V13 handoff 65-second group contained 67 JOSHUA search turns. "
                     "The completed-depth counts for 3, 4, 5, 6 and 7 were 33, 23, 8, 3 and 0. "
                     "The 180-second group contained 63 turns, with corresponding counts of 3, 44, 7, 8 and 1. "
                     "Stockfish won all four matches, and the openings differed between budget groups.", y)
    y = p.subsection("Fixed-horizon checks", "The CTest suite exercised the original SDK, fused and "
                     "unfused scores, legal moves, numeric CSV input, full-width graph execution and controller "
                     "policies. The independent full-width material cases cover mate, stalemate, castling, "
                     "en passant, promotion and the 50-move threshold. The V4 comparisons hold the model "
                     "and FEN fixed. The cache ablations verify the same scores and account for the avoided base points.", y)
    y = p.subsection("Resource limits and external peer", "The technical audit records completed depth at "
                     "fixed node and soft wall-clock limits. The wall-clock diagnostic is a single paired trial "
                     "per budget on one middlegame. It carries workload variability. A separate Stockfish 15.1 "
                     "UCI smoke ran both colors and was capped at ten plies per game. Fixed-node evaluations "
                     "provide a heuristic cross-check for selected archived positions.", y)
    comparison = RESULTS / "wall_comparisons.jsonl"
    if comparison.is_file():
        for line in comparison.read_text().splitlines():
            result = json.loads(line)
            first, second = result["v13"], result["v14"]
            y = p.paragraph(f"Single middlegame trial, {first['ms_limit'] // 1000} s. "
                            f"Completed depth {first['completed_depth']} in V13 and "
                            f"{second['completed_depth']} in V14. Both chose {second['chosen']}.",
                            y, "SansBold", 10)
    y = p.paragraph("The V14.1 release checks passed with the newer paceval 4.27 build. The two fixed-depth "
                    "positions produced identical exported root rankings across both optimizations and their "
                    "isolated ablations. The former failure position batched 704 required replies in 232 "
                    "evasion batches.", y)
    p.paragraph("Raw evidence is under results/v14_1. Historical V14 comparisons and the Stockfish smoke "
                "remain in results/v14.", y)
    p.finish_page()

    y = p.heading("Limits and references", "interpretation")
    y = p.subsection("What remains open", "A FEN has no pre-root repetition history. The controller tracks "
                     "repetition for actual play, and recursive search retains the inherited absence of path-aware "
                     "repetition scoring. V14 retains the existing Champion/Challenger gate. The trials freeze "
                     "version 0 and do not establish candidate promotion or a general playing-strength change.", y)
    y = p.paragraph("The full root-ranking interface requires an exact score per alternative. This release "
                    "keeps that contract. Principal variation search, deeper transposition reuse across different "
                    "horizons and a persistent process across match plies remain experiments.", y)
    y = p.subsection("Related work", "Knuth and Moore formalize the behavior of alpha-beta. The current "
                     "Stockfish project uses neural evaluation and a mature search stack. The small JOSHUA model "
                     "and the instrumented graph pipeline serve a reproducible research purpose. FIDE articles "
                     "5 and 9 provide the rules context for the implemented terminals and draw policy.", y)
    for label, url in (
        ("Knuth and Moore (1975), An analysis of alpha-beta pruning", "https://doi.org/10.1016/0004-3702(75)90019-3"),
        ("paceval Mathematical Engine API", "https://paceval.com/api/"),
        ("FIDE Laws of Chess", "https://handbook.fide.com/chapter/E012023"),
        ("Stockfish source and release notes", "https://github.com/official-stockfish/Stockfish/releases"),
    ):
        c.setFillColor(Hex(TEAL))
        c.drawString(43, y, label)
        c.linkURL(url, (43, y - 2, 52 + pdfmetrics.stringWidth(label, "Sans", 11), y + 11), relative=0)
        y -= 24
    p.finish_page()
    c.save()


if __name__ == "__main__":
    main()
