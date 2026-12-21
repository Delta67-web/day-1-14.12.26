# -*- coding: utf-8 -*-
"""Saper: interfeys na Python (pygame), logika v C++ (modul saper_core).

Zapusk:   python main.py
Upravlenie:
  levaya knopka myshi - otkryt kletku
  pravaya knopka      - postavit/snyat flazhok
  klavisha R          - nachat zanovo
"""
import sys
import time

import pygame

try:
    import saper_core
except ImportError:
    sys.exit("Ne nayden modul saper_core.\n"
             "Snachala sobrite yadro komandoy:  python build.py")

# --- NASTROYKI SLOZHNOSTI (rasskommentiruyte nuzhnuyu stroku) ---
COLS, ROWS, MINES = 9, 9, 10        # novichok
# COLS, ROWS, MINES = 16, 16, 40   # lyubitel
# COLS, ROWS, MINES = 30, 16, 99   # ekspert

CELL = 44       # razmer kletki v pikselyakh
HEADER = 76     # vysota verkhney paneli
MARGIN = 16     # otstup ot krayev okna

WIDTH = COLS * CELL + MARGIN * 2
HEIGHT = ROWS * CELL + HEADER + MARGIN

NUM_COLORS = {
    1: (25, 118, 210), 2: (56, 142, 60), 3: (198, 40, 40),
    4: (69, 39, 160), 5: (121, 85, 72), 6: (0, 151, 167),
    7: (33, 33, 33), 8: (158, 158, 158),
}

COL_BG = (192, 198, 204)
COL_HEADER = (222, 226, 230)
COL_CLOSED = (120, 144, 156)
COL_BORDER = (90, 110, 125)
COL_OPEN = (236, 239, 241)
COL_TEXT = (25, 25, 25)


def pixel_to_cell(mx, my):
    """Ekrannye koordinaty -> (stolbec, stroka) ili None, esli mimo polya."""
    cx = (mx - MARGIN) // CELL
    cy = (my - HEADER) // CELL
    if 0 <= cx < COLS and 0 <= cy < ROWS:
        return int(cx), int(cy)
    return None


def draw_flag(surface, cx, cy):
    x = MARGIN + cx * CELL
    y = HEADER + cy * CELL
    mid = x + CELL // 2
    pygame.draw.line(surface, (40, 40, 40),
                     (mid - 6, y + 10), (mid - 6, y + CELL - 10), 3)
    pygame.draw.polygon(surface, (211, 47, 47), [
        (mid - 6, y + 10),
        (mid + 11, y + 17),
        (mid - 6, y + 24),
    ])


def draw_mine(surface, cx, cy):
    x = MARGIN + cx * CELL
    y = HEADER + cy * CELL
    pygame.draw.circle(surface, (25, 25, 25),
                       (x + CELL // 2, y + CELL // 2), 11)
    pygame.draw.circle(surface, (255, 255, 255),
                       (x + CELL // 2 - 3, y + CELL // 2 - 4), 3)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Saper: C++ yadro + Python interfeys")
    font_big = pygame.font.SysFont("arial", 30, bold=True)
    font_num = pygame.font.SysFont("arial", 22, bold=True)

    board = saper_core.Board(COLS, ROWS, MINES)
    start_time = None   # moment pervogo khoda
    end_time = None     # moment konca igry

    clock = pygame.time.Clock()
    running = True

    def game_over():
        return board.is_won() or board.is_lost()

    def elapsed():
        if start_time is None:
            return 0
        t = end_time if end_time is not None else time.time()
        return min(int(t - start_time), 999)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                board = saper_core.Board(COLS, ROWS, MINES)
                start_time = None
                end_time = None

            elif event.type == pygame.MOUSEBUTTONDOWN and not game_over():
                pos = pixel_to_cell(*event.pos)
                if pos is None:
                    continue
                cx, cy = pos
                if event.button == 1:      # LKM - otkryt
                    result = board.open(cx, cy)
                    if result == 1:
                        end_time = time.time()
                    elif board.is_won() and end_time is None:
                        end_time = time.time()
                    if board.is_generated() and start_time is None:
                        start_time = time.time()
                elif event.button == 3:    # PKM - flazhok
                    board.toggle_flag(cx, cy)

        # ---------- otрисovka ----------
        screen.fill(COL_BG)
        pygame.draw.rect(screen, COL_HEADER, (0, 0, WIDTH, HEADER))

        text = font_big.render("MINY: %d" % (MINES - board.flags()), True, COL_TEXT)
        screen.blit(text, (MARGIN, 20))
        text = font_big.render("VREMYA: %d" % elapsed(), True, COL_TEXT)
        screen.blit(text, (WIDTH - MARGIN - text.get_width(), 20))

        for cy in range(ROWS):
            for cx in range(COLS):
                mine, opened, flag, adj = board.cell(cx, cy)
                x = MARGIN + cx * CELL
                y = HEADER + cy * CELL
                if opened:
                    pygame.draw.rect(screen, COL_OPEN,
                                     (x + 1, y + 1, CELL - 2, CELL - 2))
                    if mine:
                        draw_mine(screen, cx, cy)
                    elif adj > 0:
                        label = font_num.render(str(adj), True, NUM_COLORS[adj])
                        rect = label.get_rect(
                            center=(x + CELL // 2, y + CELL // 2))
                        screen.blit(label, rect)
                else:
                    pygame.draw.rect(screen, COL_CLOSED,
                                     (x + 1, y + 1, CELL - 2, CELL - 2))
                    if flag:
                        draw_flag(screen, cx, cy)
                pygame.draw.rect(screen, COL_BORDER, (x, y, CELL, CELL), 1)

        # posle proigrysha pokazat vse miny
        if board.is_lost():
            for (mx_, my_) in board.all_mines():
                _, opened, flag, _ = board.cell(mx_, my_)
                if not opened and not flag:
                    draw_mine(screen, mx_, my_)

        if game_over():
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            msg = "POBEDA!" if board.is_won() else "VZRYV!"
            label = font_big.render(msg + "  R - zanovo", True, (255, 255, 255))
            rect = label.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            screen.blit(label, rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
