"""Headless graph computations for the six-type boundary system.

Matrices count occurrences (rows: source, columns: target). The numerical
dimension formula assumes the geometric hypotheses of the manuscript.
"""

import math
import operator

import numpy as np

from .squaregrid import MIDGRID_ALPHABET

COUNTING_CLASSES = ("A", "B", "C", "D")
CLASS_OF = {"R": "A", "l": "A", "L": "B", "r": "B", "S": "C", "s": "D"}


def membership_matrix():
    """J maps each of R,r,L,l,S,s to its unique counting class."""
    return np.array([[int(CLASS_OF[u] == x) for x in COUNTING_CLASSES]
                     for u in MIDGRID_ALPHABET], dtype=int)


def counting_quotient(six):
    """Return M with B6 J = J M, rejecting non-equitable partitions."""
    six = np.asarray(six)
    if six.shape != (6, 6):
        raise ValueError("expected a six-by-six occurrence matrix")
    if not np.issubdtype(six.dtype, np.integer) or np.any(six < 0):
        raise ValueError("expected nonnegative integer occurrence counts")
    j = membership_matrix()
    # Object dtype prevents overflow in integer sums.
    aggregated = six.astype(object) @ j
    representatives = [MIDGRID_ALPHABET.index(u) for u in "RLSs"]
    m = aggregated[representatives, :]
    if not np.array_equal(aggregated, j @ m):
        raise ValueError("six-type matrix does not admit the counting quotient")
    return np.array(m, dtype=int)


def rooted_path_counts(matrix, depth):
    """All rooted length-n path counts M**n @ 1, with exact Python integers.

    At depth zero the empty path counts once at every root. Parallel edges
    count separately. No expanded substitution words need to be constructed.
    """
    depth = operator.index(depth)
    if depth < 0:
        raise ValueError("depth must be nonnegative")
    m = np.asarray(matrix)
    if m.ndim != 2 or m.shape[0] != m.shape[1]:
        raise ValueError("expected a square matrix")
    if any(not isinstance(x, (int, np.integer)) or x < 0 for x in m.flat):
        raise ValueError("expected nonnegative integer occurrence counts")
    m = m.astype(object)
    return tuple(np.linalg.matrix_power(m, depth) @ np.ones(len(m), dtype=object))


def reachable_vertices(matrix, root):
    """Indices reachable from root, including root itself, in input order."""
    matrix = np.asarray(matrix)
    root = operator.index(root)
    if not 0 <= root < len(matrix):
        raise IndexError("root index outside matrix")
    visited = {root}
    pending = [root]
    while pending:
        u = pending.pop()
        for v in np.flatnonzero(matrix[u]):
            v = int(v)
            if v not in visited:
                visited.add(v)
                pending.append(v)
    return tuple(sorted(visited))


def _components(matrix, root=None):
    """Strongly connected components (graphs here have at most six vertices)."""
    reach = {u: set(reachable_vertices(matrix, u)) for u in range(len(matrix))}
    remaining = set(reach) if root is None else set(reach[operator.index(root)])
    components = []
    while remaining:
        u = min(remaining)
        component = tuple(sorted(v for v in reach[u] if u in reach[v]))
        components.append(component)
        remaining.difference_update(component)
    return components, reach


def _block_radius(matrix, component):
    block = np.asarray(matrix[np.ix_(component, component)], dtype=float)
    return float(np.max(np.abs(np.linalg.eigvals(block))))


def spectral_radius(matrix, root=None):
    """Numerical radius on the full graph, or on the graph reachable from root.

    Compute eigenvalues block by block. In reducible examples with comparable
    critical SCCs (notably II and III), a direct eigensolve on a defective
    full matrix can split a repeated eigenvalue by much more than roundoff.
    """
    m = np.asarray(matrix)
    components, _ = _components(m, root)
    return max((_block_radius(m, c) for c in components), default=0.0)


def critical_components_comparable(matrix, root=None, *, tolerance=1e-9):
    """Numerical test of whether distinct maximal-radius SCCs communicate.

    Under the paper's hypotheses, comparability is equivalent to infinite
    Hausdorff measure at the dimension. Near-ties require exact analysis.
    """
    m = np.asarray(matrix)
    components, reach = _components(m, root)
    if not components:
        return False
    radii = [_block_radius(m, c) for c in components]
    maximum = max(radii)
    critical = [c for c, radius in zip(components, radii)
                if math.isclose(radius, maximum, rel_tol=tolerance,
                                abs_tol=tolerance)]
    return any(a != b and b[0] in reach[a[0]]
               for a in critical for b in critical)
