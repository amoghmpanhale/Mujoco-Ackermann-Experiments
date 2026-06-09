"""Comparison figure for the Ackermann quartic fits (Taylor vs numpy.polyfit).

Kept out of main.py because the rendering is large and has nothing to do with
the command-line table: main.py owns the numbers, this module owns the picture.
(Single Responsibility.)

The figure has three rows, each answering one question:
  1. Do the fitted curves match the exact geometry?       -> overlay + zoom inset
  2. Where in the steering range does the error live?      -> error profile
  3. How does each fit degrade as the steering lock grows? -> metric sweeps
"""
from dataclasses import dataclass

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from src.ackermann import exact_left, evalpoly, error_metrics
from src.methods.numpy_polyfit import fit_ackermann_polycoef
from src.methods.taylor_differentiation import ackermann_polycoef

# One consistent color per series across every panel: truth, Taylor, polyfit.
GT_COLOR, TAYLOR_COLOR, POLYFIT_COLOR = "#222222", "#d1495b", "#2e86ab"


@dataclass
class ComparisonCurves:
    """Truth + both fits sampled across the steering range (everything rows 1-2 need).

    Bundled into one object so the drawing helpers take a single readable argument
    instead of a dozen positional arrays. All angles are in degrees.
    """
    delta_deg: np.ndarray          # x-axis: reference steer angle
    truth_deg: np.ndarray          # exact left-wheel angle
    taylor_deg: np.ndarray         # Taylor quartic prediction
    polyfit_deg: np.ndarray        # polyfit quartic prediction
    taylor_resid_deg: np.ndarray   # Taylor minus truth
    polyfit_resid_deg: np.ndarray  # polyfit minus truth
    taylor_rmse: float
    taylor_max: float
    polyfit_rmse: float
    polyfit_max: float


def _curves(L, W, max_angle_deg, n):
    """Evaluate truth and both fits across +/- max_angle_deg (n samples)."""
    s = W / (2.0 * L)
    lock = np.radians(max_angle_deg)
    delta = np.linspace(-lock, lock, n)
    truth = exact_left(delta, s)

    taylor, _  = ackermann_polycoef(L, W)
    polyfit, _ = fit_ackermann_polycoef(L=L, W=W, delta_deg=max_angle_deg, num_samples=n)
    taylor_y, polyfit_y = evalpoly(taylor, delta), evalpoly(polyfit, delta)

    _, taylor_rmse, taylor_max   = error_metrics(taylor,  delta, truth)
    _, polyfit_rmse, polyfit_max = error_metrics(polyfit, delta, truth)

    return ComparisonCurves(
        delta_deg=np.degrees(delta),
        truth_deg=np.degrees(truth),
        taylor_deg=np.degrees(taylor_y),
        polyfit_deg=np.degrees(polyfit_y),
        taylor_resid_deg=np.degrees(taylor_y - truth),
        polyfit_resid_deg=np.degrees(polyfit_y - truth),
        taylor_rmse=taylor_rmse, taylor_max=taylor_max,
        polyfit_rmse=polyfit_rmse, polyfit_max=polyfit_max,
    )


def _lock_sweep(L, W, max_angle_deg, n):
    """Re-score both methods at a range of steering locks.

    Taylor's coefficients are geometry-only and fixed, so we compute them once;
    polyfit refits to each lock. This reveals how the two trade off as the usable
    range grows. Returns (locks, sse, rmse, mx) where each metric array has shape
    (len(locks), 2): column 0 = Taylor, column 1 = polyfit.
    """
    s = W / (2.0 * L)
    sweep_max = max(45.0, max_angle_deg * 1.3)
    locks = np.linspace(2.0, sweep_max, 80)
    taylor_coef = ackermann_polycoef(L, W)[0]  # fixed across the sweep

    sse, rmse, mx = [], [], []
    for lock_deg in locks:
        delta = np.linspace(-np.radians(lock_deg), np.radians(lock_deg), n)
        truth = exact_left(delta, s)
        polyfit_coef = fit_ackermann_polycoef(L=L, W=W, delta_deg=lock_deg, num_samples=n)[0]
        st = error_metrics(taylor_coef, delta, truth)
        sp = error_metrics(polyfit_coef, delta, truth)
        sse.append((st[0], sp[0])); rmse.append((st[1], sp[1])); mx.append((st[2], sp[2]))
    return locks, np.array(sse), np.array(rmse), np.array(mx)


def _draw_overlay(ax, c, max_angle_deg):
    """Row 1: the three curves overlaid, plus a zoom inset near full lock."""
    ax.plot(c.delta_deg, c.truth_deg,   color=GT_COLOR,      lw=2.8,            label="ground truth (exact Ackermann)")
    ax.plot(c.delta_deg, c.taylor_deg,  color=TAYLOR_COLOR,  lw=1.9, ls="--",   label="Taylor quartic")
    ax.plot(c.delta_deg, c.polyfit_deg, color=POLYFIT_COLOR, lw=1.9, ls=":",    label="polyfit quartic")
    ax.set(xlabel="reference steer angle  δ  [deg]", ylabel="left-wheel angle  [deg]",
           title="The three curves overlaid — at this scale the fits sit on top of the truth")
    ax.legend(loc="upper left")

    # The fits only visibly diverge near full lock, so zoom in on that corner.
    axins = ax.inset_axes([0.60, 0.07, 0.37, 0.46])
    for y, color, ls in [(c.truth_deg, GT_COLOR, "-"),
                         (c.taylor_deg, TAYLOR_COLOR, "--"),
                         (c.polyfit_deg, POLYFIT_COLOR, ":")]:
        axins.plot(c.delta_deg, y, color=color, lw=2.0, ls=ls)
    near_lock = c.delta_deg >= max_angle_deg * 0.78
    axins.set_xlim(max_angle_deg * 0.78, max_angle_deg)
    axins.set_ylim(c.truth_deg[near_lock].min(), c.taylor_deg[near_lock].max())
    axins.set_title("zoom near full lock", fontsize=9)
    axins.grid(alpha=0.25)
    ax.indicate_inset_zoom(axins, edgecolor="#888")


def _draw_error_profile(ax, c):
    """Row 2: residual error across the steering range, with ±RMSE bands."""
    ax.axhline(0, color="#aaa", lw=0.8)
    ax.axhspan(-c.taylor_rmse,  c.taylor_rmse,  color=TAYLOR_COLOR,  alpha=0.08)
    ax.axhspan(-c.polyfit_rmse, c.polyfit_rmse, color=POLYFIT_COLOR, alpha=0.12)
    ax.plot(c.delta_deg, c.taylor_resid_deg, color=TAYLOR_COLOR, lw=2.2,
            label=f"Taylor error   (RMSE={c.taylor_rmse:.3f}°, max={c.taylor_max:.3f}°)")
    ax.plot(c.delta_deg, c.polyfit_resid_deg, color=POLYFIT_COLOR, lw=2.2,
            label=f"polyfit error  (RMSE={c.polyfit_rmse:.3f}°, max={c.polyfit_max:.3f}°)")

    # Mark each curve's worst-case point.
    for resid, color in [(c.taylor_resid_deg, TAYLOR_COLOR), (c.polyfit_resid_deg, POLYFIT_COLOR)]:
        i = int(np.argmax(np.abs(resid)))
        ax.scatter([c.delta_deg[i]], [resid[i]], color=color, s=55, zorder=6,
                   edgecolor="white", linewidth=1)
    ax.set(xlabel="reference steer angle  δ  [deg]", ylabel="error:  poly − exact  [deg]",
           title="The error itself, across the steering range  (shaded = ±RMSE band, dots = max error)")
    ax.legend(loc="upper center")


def _draw_metric_sweeps(fig, gs, locks, sse, rmse, mx, max_angle_deg):
    """Row 3: each error metric vs steering lock, one log-scale panel each."""
    panels = [("SSE  [deg²]  (depends on sample count)", sse),
              ("RMSE  [deg]  (typical / average error)", rmse),
              ("Max error  [deg]  (worst case at lock)", mx)]
    for i, (title, metric) in enumerate(panels):
        ax = fig.add_subplot(gs[2, i])
        ax.plot(locks, metric[:, 0], color=TAYLOR_COLOR,  lw=2.2, label="Taylor")
        ax.plot(locks, metric[:, 1], color=POLYFIT_COLOR, lw=2.2, label="polyfit")
        ax.axvline(max_angle_deg, color="#888", ls="--", lw=1.2)  # the lock we actually use
        ax.set_yscale("log")
        ax.set(xlabel="steering lock  [deg]", title=title)
        ax.legend(loc="upper left", fontsize=9)


def plot_comparison(L, W, max_angle_deg, n, save_path=None):
    """Render the three-row comparison figure; show it, or save if save_path is given."""
    s = W / (2.0 * L)
    curves = _curves(L, W, max_angle_deg, n)
    locks, sse, rmse, mx = _lock_sweep(L, W, max_angle_deg, n)

    plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.25,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig = plt.figure(figsize=(13, 14), constrained_layout=True)
    gs = GridSpec(3, 3, figure=fig, height_ratios=[1.15, 1.0, 0.95])
    fig.suptitle(f"Ackermann quartic fit — Taylor vs polyfit   "
                 f"(L={L}, W={W}, s=W/2L={s:.3f})", fontsize=14, fontweight="bold")

    _draw_overlay(fig.add_subplot(gs[0, :]), curves, max_angle_deg)
    _draw_error_profile(fig.add_subplot(gs[1, :]), curves)
    _draw_metric_sweeps(fig, gs, locks, sse, rmse, mx, max_angle_deg)

    if save_path:
        fig.savefig(save_path, dpi=130, bbox_inches="tight")
    else:
        plt.show()
    return fig
