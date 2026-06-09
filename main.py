#!/usr/bin/env python3
"""Compare Taylor-expansion vs numpy.polyfit Ackermann polycoef for MuJoCo.
Prints the error table and pops up the comparison plots.
Usage: main.py [L] [W] [max_angle_deg] [n_samples]  (defaults: 1.2 1.0 23 400)"""

import sys
import numpy as np

from src.ackermann import exact_left, error_metrics
from graph import plot_comparison
from src.methods.numpy_polyfit import fit_ackermann_polycoef
from src.methods.taylor_differentiation import ackermann_polycoef


def fmt(coef):
    # Format as a MuJoCo polycoef string; integers printed without decimals.
    parts = []
    for v in coef:
        parts.append(str(int(round(v))) if abs(v - round(v)) < 1e-12 else f"{v:.8f}")
    return " ".join(parts)


def main(L, W, max_angle_deg, n, show_plot=True):
    s = W / (2.0 * L)
    max_angle = np.radians(max_angle_deg)
    delta = np.linspace(-max_angle, max_angle, n)
    target = exact_left(delta, s)

    taylor_left,  taylor_right  = ackermann_polycoef(L, W)
    polyfit_left, polyfit_right = fit_ackermann_polycoef(L=L, W=W, delta_deg=max_angle_deg, num_samples=n)

    rows = "\n".join(
        f"{name:<8} | {sse:>12.3e} | {rmse:>11.5f} | {mx:>13.5f}"
        for name, coef in (("taylor", taylor_left), ("polyfit", polyfit_left))
        for sse, rmse, mx in [error_metrics(coef, delta, target)]
    )

    print(
        f"geometry : L={L}  W={W}  s={s:.6f}    range: +/-{max_angle_deg}deg  n={n}\n\n"
        f"{'method':<8} | {'SSE [deg^2]':>12} | {'RMSE [deg]':>11} | {'max err [deg]':>13}\n"
        f"{'-' * 54}\n"
        f"{rows}\n\n"
        f"left:   taylor={fmt(taylor_left)!r}   polyfit={fmt(polyfit_left)!r}\n"
        f"right:  taylor={fmt(taylor_right)!r}  polyfit={fmt(polyfit_right)!r}"
    )

    if show_plot:
        plot_comparison(L, W, max_angle_deg, n)


if __name__ == "__main__":
    L = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2
    W = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    max_angle_deg = float(sys.argv[3]) if len(sys.argv) > 3 else 23.0
    n = int(sys.argv[4])   if len(sys.argv) > 4 else 400
    main(L, W, max_angle_deg, n)
