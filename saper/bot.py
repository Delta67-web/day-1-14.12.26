# -*- coding: utf-8 -*-
"""Avtoigrok na Python: gonyaet C++ yadro po N partiy.

Eto integratsionnyy test: Python-upravlyaet, C++ schitaet.

Zapusk:   python bot.py          (100 partiy)
          python bot.py 500      (500 partiy)
"""
import random
import sys

import saper_core

SIZE = 9
MINES = 10


def neighbors(x, y):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < SIZE and 0 <= ny < SIZE:
                yield nx, ny


def play_once():
    """Odna partiya. Vozvrashaet 'win', 'loss' ili 'stuck'."""
    board = saper_core.Board(SIZE, SIZE, MINES)
    if board.open(SIZE // 2, SIZE // 2) == 1:
        return "loss"  # ne dolzhno sluchatsya: pervyy khod vsegda bezopasnyy

    for _ in range(5000):
        if board.is_won():
            return "win"
        if board.is_lost():
            return "loss"

        progressed = False
        # Prostaya logika: po kazhdoy otkrytoy tsifre
        # esli min vokrug uzhe vse pomecheny -> otkryvat ostalnykh sosedey;
        # esli zakrytykh sosedey rovno stolko, skolko min -> stavit flazhki.
        for x in range(SIZE):
            for y in range(SIZE):
                mine, opened, flag, adj = board.cell(x, y)
                if not opened:
                    continue
                closed = [n for n in neighbors(x, y)
                          if not board.cell(n[0], n[1])[1]]
                flagged = [n for n in closed if board.cell(n[0], n[1])[2]]
                unknown = [n for n in closed if not board.cell(n[0], n[1])[2]]

                if adj == len(flagged) and unknown:
                    for nx, ny in unknown:
                        if board.open(nx, ny) == 1:
                            return "loss"
                    progressed = True
                elif len(closed) == adj and unknown:
                    for nx, ny in unknown:
                        if not board.cell(nx, ny)[2]:
                            board.toggle_flag(nx, ny)
                    progressed = True

        if not progressed:
            closed_free = [(x, y) for x in range(SIZE) for y in range(SIZE)
                           if not board.cell(x, y)[1]
                           and not board.cell(x, y)[2]]
            if not closed_free:
                return "stuck"
            x, y = random.choice(closed_free)
            if board.open(x, y) == 1:
                return "loss"
    return "stuck"


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    stats = {"win": 0, "loss": 0, "stuck": 0}
    for i in range(n):
        stats[play_once()] += 1
        if (i + 1) % 20 == 0:
            print("Partiya %d/%d: pobed %d, proigryshey %d"
                  % (i + 1, n, stats["win"], stats["loss"]))
    print("\nItog: %d partiy -> pobed %d (%d%%), proigryshey %d, zatikov %d"
          % (n, stats["win"], stats["win"] * 100 // n,
             stats["loss"], stats["stuck"]))


if __name__ == "__main__":
    main()
