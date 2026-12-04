"""A* për Blocked N-Queens, me koordinata të brendshme 0-based."""
import argparse
from heapq import heappop, heappush
from itertools import combinations
from math import inf
from pathlib import Path
import re

from pysat.solvers import Solver


def read_board(path):
    source = re.sub(r"%[^\n]*", "", path.read_text(encoding="utf-8"))
    pattern = r"num\s*\(\s*(\d+)\s*\)\s*\.|block\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*\."
    if re.sub(pattern, "", source).strip():
        raise ValueError("Priten fakte num(i). dhe block(i,j).")
    facts = re.findall(pattern, source)
    indices = {int(number) for number, _, _ in facts if number}
    n = max(indices, default=0)
    blocked = {(int(row) - 1, int(col) - 1) for _, row, col in facts if row}
    if not n or indices != set(range(1, n + 1)):
        raise ValueError("Priten indekset e njëpasnjëshme nga 1 në N.")
    if any(not (0 <= row < n and 0 <= col < n) for row, col in blocked):
        raise ValueError("Katror i bllokuar jashtë tabelës.")
    return n, blocked


def remaining_domains(n, blocked, state):
    return [
        [col for col in range(n)
         if (row, col) not in blocked
         and all(col != placed and abs(col - placed) != row - previous
                 for previous, placed in enumerate(state))]
        for row in range(len(state), n)
    ]


def zero(domains, first_row):
    return 0


def remaining(domains, first_row):
    return len(domains)


def forward_check(domains, first_row):
    return len(domains) if all(domains) else inf


def sat_relaxation(domains, first_row):
    """Kufizimet rresht/kolonë dhe vetëm diagonalet r-c."""
    groups = {}
    with Solver(name="g3") as solver:
        variable = 0
        for row, domain in enumerate(domains, first_row):
            row_variables = []
            for col in domain:
                variable += 1
                row_variables.append(variable)
                for key in (("col", col), ("diag", row - col)):
                    groups.setdefault(key, []).append(variable)
            solver.add_clause(row_variables)
            for left, right in combinations(row_variables, 2):
                solver.add_clause([-left, -right])
        for group in groups.values():
            for left, right in combinations(group, 2):
                solver.add_clause([-left, -right])
        return len(domains) if solver.solve() else inf


HEURISTICS = {
    "zero": (zero, "A* vlerësoi vetëm koston deri te gjendja."),
    "remaining": (remaining, "A* numëroi vendosjet e mbetura."),
    "forward": (forward_check, "A* hoqi degët me rreshta pa qeliza të lejueshme."),
    "sat": (sat_relaxation, "A* përdori SAT për të hequr degë të pamundura."),
}


def astar(n, blocked, heuristic):
    domains = remaining_domains(n, blocked, ())
    estimate = heuristic(domains, 0)
    queue = []
    if estimate != inf:
        heappush(queue, (estimate, 0, (), domains))
    expanded = 0
    while queue:
        _, negative_depth, state, domains = heappop(queue)
        depth = -negative_depth
        if depth == n:
            return state, expanded
        expanded += 1
        for col in domains[0]:
            child = (*state, col)
            child_depth = depth + 1
            child_domains = remaining_domains(n, blocked, child)
            estimate = heuristic(child_domains, child_depth)
            if estimate != inf:
                heappush(queue, (child_depth + estimate, -child_depth, child, child_domains))
    return None, expanded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path, nargs="?", default=Path(__file__).with_name("queens.lp"))
    parser.add_argument("--heuristic", choices=(*HEURISTICS, "all"), default="all")
    args = parser.parse_args()
    try:
        n, blocked = read_board(args.board)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    names = HEURISTICS if args.heuristic == "all" else (args.heuristic,)
    for name in names:
        heuristic, description = HEURISTICS[name]
        state, expanded = astar(n, blocked, heuristic)
        print(description)
        answer = (" ".join(f"queen({row},{col + 1})." for row, col in enumerate(state, 1))
                  if state is not None else "Pa zgjidhje")
        print(f"{name} | zgjerime={expanded} | {answer}")


if __name__ == "__main__":
    main()
