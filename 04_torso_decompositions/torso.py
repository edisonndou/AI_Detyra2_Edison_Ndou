"""Torso Decompositions — simulated annealing dhe iterated local search."""
import argparse
from itertools import accumulate
import json
from math import exp
from pathlib import Path
from random import Random


def read_graph(path):
    edges = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.partition("#")[0].strip()
        if line:
            left, right = map(int, line.split())
            if min(left, right) < 0 or left == right:
                raise ValueError("Priten brinjë mes dy nyjeve të ndryshme, me indekse ≥ 0.")
            edges.append((left, right))
    if not edges:
        raise ValueError("Grafi duhet të ketë të paktën një brinjë.")
    size = max(max(edge) for edge in edges) + 1
    adjacency = [0] * size
    for left, right in edges:
        adjacency[left] |= 1 << right
        adjacency[right] |= 1 << left
    return adjacency


def eliminate(adjacency, vertex):
    """Lidh fqinjët aktivë me njëri-tjetrin dhe heq kulmin."""
    neighbours = adjacency[vertex]
    removed = 1 << vertex
    pending = neighbours
    while pending:
        bit = pending & -pending
        other = bit.bit_length() - 1
        adjacency[other] = (adjacency[other] | (neighbours ^ bit)) & ~removed
        pending ^= bit
    adjacency[vertex] = 0
    return neighbours.bit_count()


def minimum_degree_order(graph):
    adjacency = graph.copy()
    remaining = set(range(len(graph)))
    order = []
    while remaining:
        vertex = min(remaining, key=lambda v: (adjacency[v].bit_count(), v))
        remaining.remove(vertex)
        eliminate(adjacency, vertex)
        order.append(vertex)
    return tuple(order)


class ParetoArchive:
    """Mban gjerësinë më të mirë të vizituar për çdo prag t."""
    def __init__(self, graph):
        self.graph = graph
        self.best = {}

    def evaluate(self, order):
        adjacency = self.graph.copy()
        degrees = [eliminate(adjacency, vertex) for vertex in order]
        if max(degrees) > 500:
            return (501,) * len(order)
        widths = tuple(reversed(tuple(accumulate(reversed(degrees), max))))
        for cutoff, width in enumerate(widths):
            if cutoff not in self.best or width < self.best[cutoff][0]:
                self.best[cutoff] = (width, order)
        return widths

    def front(self):
        front = []
        minimum_width = 501
        for cutoff, (width, order) in sorted(self.best.items()):
            if width < minimum_width:
                front.append((width, cutoff, order))
                minimum_width = width
        return front


def weighted_score(widths, weight):
    if widths[0] == 501:
        return 1 + 501 / len(widths)
    return min((weight * width + (1 - weight) * cutoff) / len(widths)
               for cutoff, width in enumerate(widths))


def swap(order, rng):
    left, right = rng.sample(range(len(order)), 2)
    neighbour = list(order)
    neighbour[left], neighbour[right] = neighbour[right], neighbour[left]
    return tuple(neighbour)


def anneal(start, score, budget, rng):
    current = start
    value = score(current)
    for step in range(budget):
        candidate = swap(current, rng)
        candidate_value = score(candidate)
        temperature = 0.06 * 0.01 ** (step / max(1, budget - 1))
        difference = candidate_value - value
        if difference <= 0 or rng.random() < exp(-difference / temperature):
            current, value = candidate, candidate_value


def iterated_local_search(start, score, budget, rng):
    best = current = start
    best_value = current_value = score(start)
    stalled = 0
    for _ in range(budget):
        candidate = swap(current, rng)
        value = score(candidate)
        if value < current_value:
            current, current_value = candidate, value
            stalled = 0
            if value < best_value:
                best, best_value = candidate, value
        else:
            stalled += 1
        if stalled >= 20:
            current = best
            for _ in range(3):
                current = swap(current, rng)
            current_value = score(current)
            stalled = 0


def search(graph, method, budget, rng):
    archive = ParetoArchive(graph)
    start = minimum_degree_order(graph)
    weights = (0.15, 0.35, 0.5, 0.65, 0.85, 0.97)
    for weight in weights:
        method(start, lambda order: weighted_score(archive.evaluate(order), weight), budget, rng)
    return archive.front()


def format_report(front, vertex_count):
    points = []
    for width, cutoff, order in front:
        fields = {
            "width": width,
            "threshold": cutoff,
            "torso_size": vertex_count - cutoff,
            "decision_vector": [*order, cutoff],
        }
        lines = ",\n".join(
            f"    {json.dumps(name)}: {json.dumps(value)}" for name, value in fields.items()
        )
        points.append("  {\n" + lines + "\n  }")
    return "[\n" + ",\n".join(points) + "\n]" if points else "[]"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path, nargs="?", default=Path(__file__).with_name("torso_demo.gr"))
    parser.add_argument("--steps", type=int, default=150, help="Lëvizje për secilën peshë dhe metodë")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, help="Fronti Pareto i bashkuar si JSON")
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps duhet të jetë pozitiv.")
    try:
        graph = read_graph(args.graph)
        combined = ParetoArchive(graph)
        methods = (
            (anneal, "Simulated Annealing mund të pranojë edhe lëvizje më të dobëta."),
            (iterated_local_search, "Iterated Local Search ndryshon renditjen kur kërkimi ngec."),
        )
        for method, description in methods:
            front = search(graph, method, args.steps, Random(args.seed))
            print(description)
            print(f"{method.__name__}: {[(width, cutoff) for width, cutoff, _ in front]}")
            for _, _, order in front:
                combined.evaluate(order)
        report = format_report(combined.front(), len(graph))
        if args.output:
            args.output.write_text(report + "\n", encoding="utf-8")
        else:
            print(report)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
