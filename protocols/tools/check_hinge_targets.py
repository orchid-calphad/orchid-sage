#!/usr/bin/env python3
"""Check the hinge's target-line energies against pycalphad before a fit trusts the cells.

  FIT_PYTHON -I protocols/tools/check_hinge_targets.py --tdb DB.tdb --hinge H.json --element TI
        [--components AL TI] [--values VALUES.json] [--fixed-x-step 0.05] [--tol 10] [--pdens 5000]
        [--phaseforge-src PhaseForgePlus/src]

The hinge penalty (phaseforgeplus.utils.hinge) reads each expected phase's energy at a fixed composition from a grid of
site fractions: one sublattice is solved for x and the others are stepped by fixed_x_step. For an ordered phase with
antisites off its ideal composition the grid can miss the ordered minimum (Al-Ti at 1468 K, Ti3Al (D0_19) at x_Ti 0.695:
815 J/mol-atom too high at the default 0.05, 15 at 0.005; L1_0 TiAl at tie-line ends: 17 to 127 at 0.05, below 2 at
0.005), so the cell compares every other phase with a line that is too high. For every target point (phase, x) of every
cell this prints the hinge's energy, pycalphad's minimum of that phase alone at the same T and x, and their difference.
A point fails when the difference is larger than the tolerance in either direction, when either energy is not
finite, or when pycalphad cannot compute the point. The tolerance is --tol J/mol-atom or one tenth of the cell's smallest
sigma, whichever is smaller.

pycalphad's value can be lower because the phase splits inside a miscibility gap at that x. Such points are marked
split and counted, not compared, since the hinge then reads the single-configuration branch by design.
A cell the hinge does not accept (two expected phases without tie_line, more than two expected phases, a stoichiometric
phase alone, ...) is reported as not checked, with the hinge's reason, and counted.

The hinge takes binary databases only. --components scopes a larger database to two elements: other elements, the
species made of them, and every phase left with an empty sublattice are removed, as pycalphad does for a subsystem.
--values: JSON {symbol: value} for the database's FUNCTIONs (default: the TDB as written).
--phaseforge-src: the directory that holds the phaseforgeplus package, for a PhaseForge+ that is not installed
(-I ignores PYTHONPATH).
Only the documented keys of a cell (T, x, expected, sigma, tie_line, confidence, penalize) are passed to the hinge.

Exit status: 0 every point checked and within tolerance, 1 a point failed, 3 the database or a phase model cannot be
built for the hinge (nothing compared), 4 no point failed but some cells were not checked. 2 is a usage error.
"""
import argparse
import json
import math
import sys
import warnings
from pathlib import Path

KEYS = ("T", "x", "expected", "sigma", "tie_line", "confidence", "penalize")
FAILED, CANNOT_BUILD, NOT_CHECKED = 1, 3, 4
VACANCY = ("VA", "/-")


def scoped(db, components: list[str]):
    """The binary subsystem of db: only the given elements, as pycalphad reads a subsystem."""
    keep = {c.upper() for c in components} | set(VACANCY)
    db.elements = {e for e in db.elements if str(e) in keep}
    db.species = {s for s in db.species if set(s.constituents) <= keep}
    for name in list(db.phases):
        phase = db.phases[name]
        subs = tuple(frozenset(s for s in sub if s.name in keep) for sub in phase.constituents)
        if not all(subs):
            del db.phases[name]
        else:
            phase.constituents = subs
    return db


def build(db, cells: list[dict], element: str, opts, HingePenalty) -> tuple[object | None, list[tuple[dict, str]]]:
    """The hinge for the cells it accepts, and the cells it does not, each with the hinge's reason.

    A NotImplementedError (a phase model the hinge cannot build) is not caught: it concerns the database, not a cell.
    """
    try:
        return HingePenalty(db, [], cells, element, opts), []
    except ValueError:
        pass
    accepted, refused = [], []
    for cell in cells:
        try:
            HingePenalty(db, [], [cell], element, opts)
            accepted.append(cell)
        except ValueError as e:
            refused.append((cell, str(e)))
    return (HingePenalty(db, [], accepted, element, opts) if accepted else None), refused


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tdb", required=True)
    ap.add_argument("--hinge", required=True, help="JSON list of cells, or {'cells': [...]}")
    ap.add_argument("--element", required=True, help="the element whose mole fraction is x")
    ap.add_argument("--components", nargs=2, metavar=("A", "B"), help="scope the database to these two elements")
    ap.add_argument("--values", help="JSON {symbol: value}")
    ap.add_argument("--fixed-x-step", type=float, help="HingeOptions.fixed_x_step (default: PhaseForge+'s)")
    ap.add_argument("--tol", type=float, default=10.0, help="J/mol-atom")
    ap.add_argument("--pdens", type=int, default=5000)
    ap.add_argument("--phaseforge-src", help="directory holding the phaseforgeplus package")
    a = ap.parse_args()

    if a.phaseforge_src:
        src = Path(a.phaseforge_src).resolve()
        if not (src / "phaseforgeplus").is_dir():
            ap.error(f"--phaseforge-src: no phaseforgeplus package in {src}")
        sys.path.insert(0, str(src))
    warnings.filterwarnings("ignore")
    import numpy as np
    from phaseforgeplus.utils.hinge import HingeOptions, HingePenalty
    from pycalphad import Database, equilibrium, variables as v

    element = a.element.upper()
    db = Database(a.tdb)
    if a.components:
        if element not in {c.upper() for c in a.components}:
            ap.error(f"--element {element} is not one of --components {' '.join(a.components)}")
        db = scoped(db, a.components)
    elements = sorted(str(e) for e in db.elements if str(e) not in VACANCY)
    if len(elements) != 2:
        print(f"the hinge takes binary databases only; {a.tdb} has elements {' '.join(elements)}. "
              "Name the two with --components.")
        return CANNOT_BUILD
    if a.values:
        for s, x in json.load(open(a.values)).items():
            db.symbols[s] = float(x)
    raw = json.load(open(a.hinge))
    cells = [{k: c[k] for k in KEYS if k in c} for c in (raw["cells"] if isinstance(raw, dict) else raw)]
    opts = HingeOptions() if a.fixed_x_step is None else HingeOptions(fixed_x_step=a.fixed_x_step)
    try:
        hinge, refused = build(db, cells, element, opts, HingePenalty)
    except NotImplementedError as e:
        print(f"the hinge cannot build a phase model of this database: {e}")
        return CANNOT_BUILD
    for cell, why in refused:
        print(f"not checked  T {cell.get('T')} K  x {cell.get('x')}  expected {cell.get('expected')}: {why}")

    comps = sorted(str(e) for e in db.elements if str(e) != "/-")
    theta = np.zeros(0)
    checked = failed = split_points = 0
    worst = 0.0
    for cell, (pa, pb) in zip(hinge.cells, hinge._targets) if hinge else ():
        sig = min(cell.sigma.values()) if isinstance(cell.sigma, dict) else cell.sigma
        tol = min(a.tol, float(sig) / 10)  # a cell with sigma 10 tolerates 1 J/mol-atom
        for phase, x in dict.fromkeys((pa, pb)):
            g_hinge = hinge._minimum_at(phase, x, cell.temperature, theta)[0]
            g_pyc, is_split, why = math.nan, False, ""
            if math.isfinite(g_hinge):  # pycalphad's solver does not survive the parameters that make it non-finite
                try:
                    eq = equilibrium(db, comps, [phase], {v.T: cell.temperature, v.P: 101325, v.N: 1, v.X(element): x},
                                     calc_opts={"pdens": a.pdens})
                    g_pyc = float(eq.GM.values.squeeze())
                    is_split = int(np.count_nonzero(eq.Phase.values.squeeze() == phase)) > 1
                except Exception as e:  # a point pycalphad cannot compute is not a checked point
                    why = f"  (pycalphad: {type(e).__name__}: {e})"
            d = g_hinge - g_pyc
            if math.isfinite(d) and is_split:
                split_points += 1
                tag = "split"
            else:
                checked += 1
                bad = not math.isfinite(d) or abs(d) > tol
                failed += bad
                worst = max(worst, abs(d)) if math.isfinite(d) else math.inf
                tag = "FAIL" if bad else "ok"
            print(f"{tag:<5} T {cell.temperature:.2f} K  x {x:.4f}  {phase:<14}"
                  f" hinge {g_hinge:12.1f}  pycalphad {g_pyc:12.1f}  diff {d:+9.1f} J/mol-atom{why}")
    print(f"{checked} target point(s) compared, {failed} above tolerance (min of {a.tol} J/mol-atom and sigma/10), "
          f"largest |diff| {worst:.1f}; {split_points} split, not compared; {len(refused)} of {len(cells)} cell(s) "
          f"not checked (fixed_x_step {opts.fixed_x_step})")
    if failed:
        return FAILED
    return NOT_CHECKED if refused else 0


if __name__ == "__main__":
    sys.exit(main())
