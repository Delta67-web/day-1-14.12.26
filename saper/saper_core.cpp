#include "saper_core.h"

#include <algorithm>
#include <random>
#include <stdexcept>

Board::Board(int width, int height, int mines)
    : width_(width), height_(height), mines_(mines) {
    if (width <= 0 || height <= 0) {
        throw std::invalid_argument("razmer polya dolzhen byt polozhitelnym");
    }
    if (mines < 0 || mines > width * height) {
        throw std::invalid_argument("slishkom mnogo min dlya takogo polya");
    }
    cells_.assign(static_cast<std::size_t>(width) * height, Cell{});
}

Cell& Board::at(int x, int y) {
    return cells_[static_cast<std::size_t>(y) * width_ + x];
}

const Cell& Board::at(int x, int y) const {
    return cells_[static_cast<std::size_t>(y) * width_ + x];
}

bool Board::in_bounds(int x, int y) const {
    return x >= 0 && y >= 0 && x < width_ && y < height_;
}

void Board::recount_adjacent() {
    for (int y = 0; y < height_; ++y) {
        for (int x = 0; x < width_; ++x) {
            Cell& c = at(x, y);
            c.adjacent = 0;
            if (c.mine) continue;
            for (int dy = -1; dy <= 1; ++dy) {
                for (int dx = -1; dx <= 1; ++dx) {
                    if (dx == 0 && dy == 0) continue;
                    int nx = x + dx, ny = y + dy;
                    if (in_bounds(nx, ny) && at(nx, ny).mine) ++c.adjacent;
                }
            }
        }
    }
}

void Board::generate(unsigned seed, int safe_x, int safe_y) {
    cells_.assign(static_cast<std::size_t>(width_) * height_, Cell{});
    generated_ = false;
    won_ = lost_ = false;
    flags_ = 0;
    last_opened_.clear();

    // Все номера клеток перемешиваем детерминированно (по seed),
    // поэтому одна и та же партия воспроизводится — удобно для тестов.
    std::vector<int> positions;
    positions.reserve(static_cast<std::size_t>(width_) * height_);
    for (int i = 0; i < width_ * height_; ++i) positions.push_back(i);

    std::mt19937 rng(seed);
    std::shuffle(positions.begin(), positions.end(), rng);

    int placed = 0;
    for (int idx : positions) {
        if (placed >= mines_) break;
        int x = idx % width_;
        int y = idx / width_;
        if (x == safe_x && y == safe_y) continue;  // первый клик всегда чист
        at(x, y).mine = true;
        ++placed;
    }

    recount_adjacent();
    generated_ = true;
}

void Board::flood_open(int x, int y) {
    // Итеративный обход в глубину: без рекурсии, значит без переполнения
    // стека даже на огромных полях.
    std::vector<std::pair<int, int>> stack;
    stack.emplace_back(x, y);

    while (!stack.empty()) {
        auto [cx, cy] = stack.back();
        stack.pop_back();

        Cell& c = at(cx, cy);
        if (c.open || c.flag || c.mine) continue;

        c.open = true;
        last_opened_.emplace_back(cx, cy);

        // Пустая клетка (0 мин вокруг) — расширяемся на соседей.
        // Клетка с цифрой каскад дальше не тянет.
        if (c.adjacent == 0) {
            for (int dy = -1; dy <= 1; ++dy) {
                for (int dx = -1; dx <= 1; ++dx) {
                    if (dx == 0 && dy == 0) continue;
                    int nx = cx + dx, ny = cy + dy;
                    if (in_bounds(nx, ny)) stack.emplace_back(nx, ny);
                }
            }
        }
    }
}

void Board::check_win() {
    for (const Cell& c : cells_) {
        if (!c.mine && !c.open) return;  // осталась закрытая безопасная клетка
    }
    won_ = true;
}

int Board::open(int x, int y) {
    if (!in_bounds(x, y)) return -1;
    if (won_ || lost_) return -1;

    last_opened_.clear();

    // Первый ход: если мины ещё не расставлены — расставляем сейчас,
    // гарантируя, что нажатая клетка будет пустой.
    if (!generated_) {
        unsigned seed = static_cast<unsigned>(std::random_device{}());
        generate(seed, x, y);
    }

    Cell& c = at(x, y);
    if (c.flag || c.open) return 0;  // на флажок и на открытую клетку не давим

    if (c.mine) {
        c.open = true;   // интерфейс покажет подорванную мину
        lost_ = true;
        return 1;
    }

    flood_open(x, y);
    check_win();
    return 0;
}

void Board::toggle_flag(int x, int y) {
    if (!in_bounds(x, y)) return;
    if (won_ || lost_) return;

    Cell& c = at(x, y);
    if (c.open) return;

    if (c.flag) { c.flag = false; --flags_; }
    else        { c.flag = true;  ++flags_; }
}

void Board::set_mine(int x, int y) {
    if (!in_bounds(x, y)) return;
    at(x, y).mine = true;
    recount_adjacent();
}

int Board::adjacent(int x, int y) const {
    if (!in_bounds(x, y)) return -1;
    return at(x, y).adjacent;
}

bool Board::is_won()  const { return won_; }
bool Board::is_lost() const { return lost_; }
bool Board::is_generated() const { return generated_; }

int Board::width()  const { return width_; }
int Board::height() const { return height_; }
int Board::mines()  const { return mines_; }
int Board::flags()  const { return flags_; }

std::tuple<bool, bool, bool, int> Board::cell(int x, int y) const {
    if (!in_bounds(x, y)) return {false, false, false, -1};
    const Cell& c = at(x, y);
    return {c.mine, c.open, c.flag, c.adjacent};
}

std::vector<std::pair<int, int>> Board::last_opened() const {
    return last_opened_;
}

std::vector<std::pair<int, int>> Board::all_mines() const {
    std::vector<std::pair<int, int>> result;
    for (int y = 0; y < height_; ++y) {
        for (int x = 0; x < width_; ++x) {
            if (at(x, y).mine) result.emplace_back(x, y);
        }
    }
    return result;
}
