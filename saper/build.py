# -*- coding: utf-8 -*-
"""Sborka yadra Sapera odnoy komandoy:  python build.py

Chto delaet:
  1) nahodit pybind11 (iz pip-paketa);
  2) konfiguriruet i sobiraet proekt cherez CMake;
  3) zapuskaet C++-testy (esli oni sobralis);
  4) kopiruet gotovyy modul saper_core v papku proekta.
"""
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, "build")


def run(cmd, **kwargs):
    print("> " + " ".join(cmd))
    try:
        subprocess.check_call(cmd, **kwargs)
    except FileNotFoundError:
        sys.exit("Ne naydena komanda '%s'. Ustanovite ee (sm. README, shag 2-3) "
                 "i zapustite build.py zanovo." % cmd[0])


def main():
    try:
        import pybind11
    except ImportError:
        sys.exit("Net paketa pybind11. Vypolnite:  pip install pybind11")

    py_dir = pybind11.get_cmake_dir()
    print("pybind11 nayden: %s\n" % py_dir)

    run(["cmake", "-S", ROOT, "-B", BUILD,
         "-Dpybind11_DIR=" + py_dir,
         "-DCMAKE_BUILD_TYPE=Release"])
    run(["cmake", "--build", BUILD, "--config", "Release"])

    # --- zapuskaem C++-testy, esli ispolnyaemyy fayl sobralsya ---
    exe = None
    for pattern in (os.path.join(BUILD, "saper_tests"),
                    os.path.join(BUILD, "saper_tests.exe"),
                    os.path.join(BUILD, "Release", "saper_tests.exe")):
        if os.path.isfile(pattern):
            exe = pattern
            break
    if exe:
        print("\n--- Zapusk C++-testov ---")
        subprocess.run([exe], cwd=ROOT)
    else:
        print("\n(C++-testy ne sobralis - modul igry vse ravno gotov; "
              "posmotrite vyvod sborki vyshe)")

    # --- kopiruem modul v papku proekta ---
    ext = ".pyd" if os.name == "nt" else ".so"
    candidates = sorted(glob.glob(os.path.join(BUILD, "**", "saper_core*" + ext),
                                  recursive=True))
    if not candidates:
        sys.exit("Modul saper_core ne nayden sredi sobrannykh faylov - "
                 "pokazhite vyvod sborki vyshe tselikom.")
    dst = os.path.join(ROOT, "saper_core" + ext)
    shutil.copy2(candidates[0], dst)
    print("\nGotovo! Modul skopirovan: " + dst)
    print("Teper mozhno igrat:  python main.py")
    print("Testy Python:        pytest -v")


if __name__ == "__main__":
    main()
