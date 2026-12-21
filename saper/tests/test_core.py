# -*- coding: utf-8 -*-
"""Testy yadra Sapera na Python (pytest).

Zapusk iz papki proekta:  pytest -v
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pytest  # noqa: E402
import saper_core  # noqa: E402


def make_board(w=9, h=9, m=10):
    return saper_core.Board(w, h, m)


def test_invalid_arguments():
    with pytest.raises(Exception):
        make_board(0, 9, 1)
    with pytest.raises(Exception):
        make_board(9, 9, 100)  # min bolshe, chem kletok


def test_out_of_bounds():
    b = make_board(3, 3, 1)
    b.generate(1, 0, 0)
    assert b.open(-1, 0) == -1
    assert b.open(0, -1) == -1
    assert b.open(3, 3) == -1
    assert b.open(3, 0) == -1


def test_first_click_never_mine():
    for seed in range(100):
        b = make_board(9, 9, 10)
        b.generate(seed, 4, 4)
        assert b.open(4, 4) != 1


def test_mine_count_is_exact():
    for seed in range(20):
        b = make_board(9, 9, 10)
        b.generate(seed, 4, 4)
        assert len(b.all_mines()) == 10


def test_safe_cell_is_not_mine():
    for seed in range(50):
        b = make_board(9, 9, 10)
        b.generate(seed, 0, 0)
        assert b.cell(0, 0)[0] is False  # pervyy element korteja = "mina"


def test_adjacent_counts():
    b = make_board(5, 5, 0)
    b.generate(42, 0, 0)
    b.set_mine(2, 2)
    assert b.adjacent(1, 1) == 1
    assert b.adjacent(3, 3) == 1
    assert b.adjacent(2, 1) == 1
    assert b.adjacent(0, 0) == 0
    assert b.adjacent(-1, 0) == -1


def test_flag_toggles():
    b = make_board(3, 3, 1)
    b.generate(1, 0, 0)
    b.toggle_flag(2, 2)
    assert b.flags() == 1
    assert b.cell(2, 2)[2] is True
    b.toggle_flag(2, 2)
    assert b.flags() == 0
    assert b.cell(2, 2)[2] is False


def test_open_flagged_does_nothing():
    b = make_board(3, 3, 1)
    b.generate(1, 0, 0)
    b.toggle_flag(2, 2)
    b.open(2, 2)
    assert b.cell(2, 2)[1] is False  # kletka tak i ostalas zakrytoy


def test_win():
    b = make_board(3, 3, 1)
    b.generate(7, 0, 0)
    mines = {(x, y) for x in range(3) for y in range(3) if b.cell(x, y)[0]}
    assert len(mines) == 1
    for x in range(3):
        for y in range(3):
            if (x, y) not in mines:
                res = b.open(x, y)
                # 0 - otkryto; -1 - igra uzhe zakonchilas pobedoy ranee
                assert res in (0, -1)
    assert b.is_won()
    assert not b.is_lost()


def test_loss():
    for seed in range(50):
        b = make_board(9, 9, 10)
        b.generate(seed, 0, 0)
        mines = b.all_mines()
        assert b.open(mines[0][0], mines[0][1]) == 1
        assert b.is_lost()
        assert not b.is_won()


def test_cascade_opens_safe_cells():
    b = make_board(9, 9, 10)
    b.generate(0, 4, 4)
    b.open(4, 4)
    for x, y in b.last_opened():
        assert b.cell(x, y)[0] is False   # kaskad ne otkryvaet miny
        assert b.cell(x, y)[1] is True    # vse perechislennye kletki otkryty


def test_auto_generate_on_first_open():
    b = make_board(9, 9, 10)
    assert not b.is_generated()
    b.open(0, 0)
    assert b.is_generated()
    assert b.cell(0, 0)[0] is False
