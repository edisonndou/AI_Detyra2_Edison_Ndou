"""Gjeneron CNF/DIMACS dhe mund të zgjidhë planin e uljes."""
import argparse
from itertools import combinations
import json
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver


def seating_formula(genders, apart, together):
    if len(genders) != 100 or set(genders) - {"F", "M"}:
        raise ValueError("Priten 100 vlera F ose M.")
    for pairs in (apart, together):
        for first, second in pairs:
            if any(type(guest) is not int or not 1 <= guest <= 100
                   for guest in (first, second)):
                raise ValueError("Indekset e mysafirëve duhet të jenë 1–100.")
    guests = range(1, 101)
    tables = range(1, 11)
    variables = IDPool()
    x = {(guest, table): variables.id((guest, table))
         for guest in guests for table in tables}
    formula = CNF()

    for guest in guests:
        seats = [x[guest, table] for table in tables]
        formula.append(seats)
        for first, second in combinations(seats, 2):
            formula.append([-first, -second])

    for table in tables:
        seats = [x[guest, table] for guest in guests]
        formula.extend(CardEnc.equals(seats, 10, vpool=variables, encoding=EncType.seqcounter))
        for gender in ("F", "M"):
            group = [x[guest, table] for guest in guests if genders[guest - 1] == gender]
            formula.extend(CardEnc.atmost(group, 6, vpool=variables, encoding=EncType.seqcounter))
        for first, second in apart:
            formula.append([-x[first, table], -x[second, table]])
        for first, second in together:
            formula.append([-x[first, table], x[second, table]])
            formula.append([x[first, table], -x[second, table]])

    return formula, x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", help="JSON me genders, apart dhe together")
    parser.add_argument("--dimacs", type=Path, help="Shtegu ku ruhet formula CNF")
    args = parser.parse_args()
    try:
        data = (json.loads(args.input.read_text(encoding="utf-8")) if args.input
                else {"genders": "MF" * 50, "apart": [[1, 11], [2, 12]],
                      "together": [[1, 2], [11, 12]]})
        formula, x = seating_formula(data["genders"], data["apart"], data["together"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

    print("SAT kodoi kapacitetin, gjininë dhe çiftet në klauzola.")
    print(f"CNF | variabla={formula.nv} | klauzola={len(formula.clauses)}")
    if args.dimacs:
        formula.to_file(str(args.dimacs))
    with Solver(name="g3", bootstrap_with=formula.clauses) as solver:
        if not solver.solve():
            print("UNSAT")
            return
        positive = {literal for literal in solver.get_model() if literal > 0}
    print("SAT")
    for table in range(1, 11):
        guests = [guest for guest in range(1, 101) if x[guest, table] in positive]
        women = sum(data["genders"][guest - 1] == "F" for guest in guests)
        print(f"Tavolina {table:2} | F={women}, M={10 - women} |", *guests)


if __name__ == "__main__":
    main()
