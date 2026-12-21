#pragma once
// Ядро игры "Сапёр" на C++.
// Этот класс знает ВСЁ о правилах игры и НИЧЕГО о картинках и окнах.

#include <tuple>
#include <utility>
#include <vector>

// Одна клетка поля
struct Cell {
    bool mine = false;   // тут мина?
    bool open = false;   // клетка открыта?
    bool flag = false;   // стоит флажок?
    int adjacent = 0;    // сколько мин вокруг (от 0 до 8)
};

class Board {
public:
    // width x height клеток, mines мин
    Board(int width, int height, int mines);

    // Расставить мины. Клетка (safe_x, safe_y) гарантированно без мины —
    // это первый клик игрока, он не должен проигрывать сразу.
    void generate(unsigned seed, int safe_x, int safe_y);

    // Открыть клетку. Возвращает:
    //   0  — всё хорошо (возможно, открылся каскад соседей);
    //   1  — там была мина, игра проиграна;
    //  -1  — некорректный ход (вне поля, игра уже кончилась).
    int open(int x, int y);

    // Поставить/снять флажок
    void toggle_flag(int x, int y);

    // --- помощники для тестов и интерфейса ---
    int  adjacent(int x, int y) const;
    void set_mine(int x, int y);  // только для тестов

    bool is_won()  const;
    bool is_lost() const;
    bool is_generated() const;    // мины уже расставлены?

    int width()  const;
    int height() const;
    int mines()  const;
    int flags()  const;           // сколько флажков стоит сейчас

    // Информация о клетке: (мина, открыта, флажок, соседей)
    std::tuple<bool, bool, bool, int> cell(int x, int y) const;

    // Клетки, открытые ПОСЛЕДНИМ ходом (для каскада в интерфейсе)
    std::vector<std::pair<int, int>> last_opened() const;

    // Координаты всех мин (интерфейсу — чтобы показать их после проигрыша)
    std::vector<std::pair<int, int>> all_mines() const;

private:
    Cell& at(int x, int y);
    const Cell& at(int x, int y) const;
    bool in_bounds(int x, int y) const;

    void flood_open(int x, int y);     // каскадное открытие пустых клеток
    void recount_adjacent();           // пересчитать цифры вокруг мин
    void check_win();                  // все ли безопасные клетки открыты

    int width_, height_, mines_;
    std::vector<Cell> cells_;
    bool generated_ = false;
    bool won_ = false, lost_ = false;
    int flags_ = 0;
    std::vector<std::pair<int, int>> last_opened_;
};
