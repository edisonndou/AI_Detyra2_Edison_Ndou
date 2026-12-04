"""Killer Sudoku si CSP me propagim dhe kërkim MRV."""
import argparse
import json
from itertools import combinations, permutations
from pathlib import Path

DIGITS = frozenset(range(1, 10))
ROWS = tuple(tuple(9 * r + c for c in range(9)) for r in range(9))
COLS = tuple(zip(*ROWS))
BOXES = tuple(tuple(9 * (r + dr) + c + dc for dr in range(3) for dc in range(3))
              for r in range(0, 9, 3) for c in range(0, 9, 3))
UNITS = ROWS + COLS + BOXES


def read_puzzle(data):
    givens = data.get("givens", ["000000000"] * 9)
    if len(givens) != 9 or any(len(row) != 9 or set(row) - set("0123456789") for row in givens):
        raise ValueError("Priten nëntë vargje me nga nëntë shifra, 0 për bosh.")
    domains = [DIGITS if digit == "0" else frozenset({int(digit)})
               for row in givens for digit in row]
    covered = set()
    constraints = []
    for cage in data["cages"]:
        cells = []
        for row, col in cage["cells"]:
            if not (1 <= row <= 9 and 1 <= col <= 9):
                raise ValueError("Koordinatat e kafazit duhet të jenë 1–9.")
            cell = (row - 1) * 9 + col - 1
            if cell in covered:
                raise ValueError("Çdo qelizë duhet të paraqitet në vetëm një kafaz.")
            covered.add(cell)
            cells.append(cell)
        if not 1 <= len(cells) <= 9:
            raise ValueError("Një kafaz duhet të ketë 1–9 qeliza.")
        tuples = tuple(values
                       for digits in combinations(sorted(DIGITS), len(cells))
                       if sum(digits) == cage["sum"]
                       for values in permutations(digits))
        constraints.append((tuple(cells), tuples))
    if len(covered) != 81:
        raise ValueError("Kafazet duhet t'i mbulojnë të 81 qelizat.")
    return domains, constraints


def filter_unit(domains, unit):
    fixed = [next(iter(domains[cell])) for cell in unit if len(domains[cell]) == 1]
    if len(fixed) != len(set(fixed)):
        return False
    for cell in unit:
        if len(domains[cell]) > 1:
            domains[cell] = domains[cell].difference(fixed)
    for digit in DIGITS:
        possible = [cell for cell in unit if digit in domains[cell]]
        if not possible:
            return False
        if len(possible) == 1:
            domains[possible[0]] = frozenset({digit})
    return True


def propagate(domains, constraints):
    while True:
        previous = domains.copy()
        for unit in UNITS:
            if not filter_unit(domains, unit):
                return None
        active = []
        for cells, tuples in constraints:
            valid = [values for values in tuples
                     if all(value in domains[cell] for cell, value in zip(cells, values))]
            if not valid:
                return None
            for cell, values in zip(cells, zip(*valid)):
                domains[cell] = frozenset(values)
            active.append((cells, valid))
        if previous == domains:
            return active
        constraints = active


def solve(domains, constraints):
    active = propagate(domains, constraints)
    if active is None:
        return None
    candidates = [cell for cell, values in enumerate(domains) if len(values) > 1]
    if not candidates:
        return [next(iter(values)) for values in domains]
    cell = min(candidates, key=lambda index: len(domains[index]))
    for value in sorted(domains[cell]):
        child = domains.copy()
        child[cell] = frozenset({value})
        answer = solve(child, active)
        if answer is not None:
            return answer
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("killer.json"))
    args = parser.parse_args()
    try:
        puzzle = read_puzzle(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    answer = solve(*puzzle)
    print("CSP ngushtoi vlerat e qelizave dhe provoi alternativat kur duhej.")
    if answer is None:
        print("Pa zgjidhje")
        return
    for row in ROWS:
        print(*(answer[cell] for cell in row))


if __name__ == "__main__":
    main()
