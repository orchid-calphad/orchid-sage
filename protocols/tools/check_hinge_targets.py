#!/usr/bin/env python3
"""Check the hinge's target-line energies against pycalphad before a fit trusts the cells.

  FIT_PYTHON -I protocols/tools/check_hinge_targets.py --tdb DB.tdb --hinge H.json --element TI
        [--values VALUES.json] [--fixed-x-step 0.05] [--cloud-points-multiple 31] [--tol 10] [--pdens 5000]

The hinge penalty (phaseforgeplus.utils.hinge) reads each expected phase's energy at a fixed composition from a grid of
site fractions: one sublattice is solved for x and the others are stepped by fixed_x_step. For an ordered phase with
antisites off its ideal composition the grid can miss the ordered minimum (Al-Ti at 1468 K, Ti3Al (D0_19) at x_Ti 0.695:
815 J/mol-atom too high at the default 0.05, 15 at 0.005; L1_0 TiAl at tie-line ends: 17 to 127 at 0.05, below 2 at
0.005), so the cell compares every other phase with a line that is too high. For every target point (phase, x) of every cell this prints the hinge's energy, pycalphad's
minimum of that phase alone at the same T and x, and their difference, and exits 1 if any exceeds the tolerance: --tol
J/mol-atom or one tenth of the cell's smallest sigma, whichever is smaller.

pycalphad's value can be lower because the phase splits inside a miscibility gap at that x; such points are flagged,
not failed, since the hinge then reads the single-configuration branch by design.
--values: JSON {symbol: value} for the database's FUNCTIONs (default: the TDB as written).
Only the documented keys of a cell (T, x, expected, sigma, tie_line, confidence, penalize) are passed to the hinge.
"""
import argparse
import json
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
from phaseforgeplus.utils.hinge import HingeOptions, HingePenalty  # noqa: E402
from pycalphad import Database, equilibrium, variables as v  # noqa: E402

KEYS = ("T", "x", "expected", "sigma", "tie_line", "confidence", "penalize")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tdb", required=True)
    ap.add_argument("--hinge", required=True, help="JSON list of cells, or {'cells': [...]}")
    ap.add_argument("--element", required=True, help="the element whose mole fraction is x")
    ap.add_argument("--values", help="JSON {symbol: value}")
    ap.add_argument("--fixed-x-step", type=float, default=HingeOptions.fixed_x_step)
    ap.add_argument("--cloud-points-multiple", type=int, default=HingeOptions.cloud_points_multiple)
    ap.add_argument("--tol", type=float, default=10.0, help="J/mol-atom")
    ap.add_argument("--pdens", type=int, default=5000)
    a = ap.parse_args()

    db = Database(a.tdb)
    if a.values:
        for s, x in json.load(open(a.values)).items():
            db.symbols[s] = float(x)
    raw = json.load(open(a.hinge))
    cells = [{k: c[k] for k in KEYS if k in c} for c in (raw["cells"] if isinstance(raw, dict) else raw)]
    opts = HingeOptions(fixed_x_step=a.fixed_x_step, cloud_points_multiple=a.cloud_points_multiple)
    hinge = HingePenalty(db, [], cells, a.element, opts)
    comps = sorted({str(e) for e in db.elements if str(e) not in ("/-",)})
    theta = np.zeros(0)
    worst, failed = 0.0, 0
    for cell, (pa, pb) in zip(hinge.cells, hinge._targets):
        sig = min(cell.sigma.values()) if isinstance(cell.sigma, dict) else cell.sigma
        tol = min(a.tol, float(sig) / 10)  # a cell with sigma 10 tolerates 1 J/mol-atom
        for phase, x in dict.fromkeys((pa, pb)):
            g_hinge = hinge._minimum_at(phase, x, cell.temperature, theta)[0]
            eq = equilibrium(db, comps, [phase], {v.T: cell.temperature, v.P: 101325, v.N: 1, v.X(a.element): x},
                             calc_opts={"pdens": a.pdens})
            g_pyc = float(eq.GM.values.squeeze())
            split = int(np.count_nonzero(eq.Phase.values.squeeze() == phase)) > 1
            d = g_hinge - g_pyc
            bad = d > tol and not split
            failed += bad
            worst = max(worst, d if not split else 0.0)
            print(f"{'FAIL' if bad else ('split' if split else 'ok  ')}  T {cell.temperature:.2f} K  x {x:.4f}  {phase:<14}"
                  f" hinge {g_hinge:12.1f}  pycalphad {g_pyc:12.1f}  diff {d:+9.1f} J/mol-atom")
    print(f"{failed} target point(s) above tolerance (min of {a.tol} J/mol-atom and sigma/10); largest {worst:+.1f} (fixed_x_step {a.fixed_x_step}, "
          f"cloud_points_multiple {a.cloud_points_multiple})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
