// Konsolnye testy yadra na chistom C++ - bez kakikh-libo bibliotek.
// Sobirayutsya i zapuskayutsya avtomaticheski komandoy:  python build.py

#include "saper_core.h"

#include <iostream>
#include <tuple>

static int failures = 0;
static int checks = 0;

#define CHECK(cond)                                                          \
    do {                                                                     \
        ++checks;                                                            \
        if (!(cond)) {                                                       \
            ++failures;                                                      \
            std::cerr << "PROVAL: " #cond "  (stroka " << __LINE__ << ")\n"; \
        }                                                                    \
    } while (0)

int main() {
    // 1. Granitsy polya: vykhod za kray ne dolzhen padat programmu
    {
        Board b(3, 3, 1);
        b.generate(1, 0, 0);
        CHECK(b.open(-1, 0) == -1);
        CHECK(b.open(0, -1) == -1);
        CHECK(b.open(3, 3) == -1);
        CHECK(b.open(3, 0) == -1);
    }

    // 2. Pervyy klik - nikogda ne mina
    for (unsigned seed = 0; seed < 100; ++seed) {
        Board b(9, 9, 10);
        b.generate(seed, 4, 4);
        CHECK(b.open(4, 4) != 1);
    }

    // 3. Podschet sosednikh min
    {
        Board b(5, 5, 0);
        b.generate(42, 0, 0);
        b.set_mine(2, 2);
        CHECK(b.adjacent(1, 1) == 1);
        CHECK(b.adjacent(3, 3) == 1);
        CHECK(b.adjacent(2, 1) == 1);
        CHECK(b.adjacent(0, 0) == 0);
        CHECK(b.adjacent(-1, 0) == -1);
    }

    // 4. Pobeda: otkryty vse bezopasnye kletki
    {
        Board b(3, 3, 1);
        b.generate(7, 0, 0);
        for (int x = 0; x < 3; ++x) {
            for (int y = 0; y < 3; ++y) {
                if (!std::get<0>(b.cell(x, y))) {  // ne mina - otkryvaem
                    b.open(x, y);
                }
            }
        }
        CHECK(b.is_won());
        CHECK(!b.is_lost());
    }

    // 5. Proigrysh: otkryli minu
    {
        Board b(9, 9, 10);
        b.generate(0, 0, 0);
        auto mines = b.all_mines();
        CHECK(b.open(mines.front().first, mines.front().second) == 1);
        CHECK(b.is_lost());
        CHECK(!b.is_won());
    }

    // 6. Kaskad: vse otkrytye kletki - bezopasnye i deystvitelno otkryty
    {
        Board b(9, 9, 10);
        b.generate(0, 4, 4);
        b.open(4, 4);
        bool ok = true;
        for (auto [x, y] : b.last_opened()) {
            if (std::get<0>(b.cell(x, y))) ok = false;   // mina sredi otkrytykh?
            if (!std::get<1>(b.cell(x, y))) ok = false;  // kletka ne otkryta?
        }
        CHECK(ok);
        CHECK(!b.last_opened().empty());
    }

    // 7. Flazhki schitayutsya pravilno
    {
        Board b(3, 3, 1);
        b.generate(1, 0, 0);
        b.toggle_flag(2, 2);
        CHECK(b.flags() == 1);
        b.toggle_flag(2, 2);
        CHECK(b.flags() == 0);
    }

    if (failures == 0) {
        std::cout << "OK: vse proverki proyd (" << checks << " proverok)\n";
        return 0;
    }
    std::cout << "Provaleno proverok: " << failures << " iz " << checks << "\n";
    return 1;
}
