"""Plots the Taylor and polyfit Ackermann quartic fits against the exact geometry."""
import numpy as np
import matplotlib.pyplot as plt

from src.ackermann import exact_left, evalpoly, error_metrics
from src.methods.numpy_polyfit import fit_ackermann_polycoef
from src.methods.taylor_differentiation import ackermann_polycoef


def plot_comparison(L, W, max_angle_deg, n, save_path=None):
    """Draw the two fits vs the exact curve, plus their error. Show or save."""
    s = W / (2.0 * L)
    delta = np.linspace(-np.radians(max_angle_deg), np.radians(max_angle_deg), n)
    delta_deg = np.degrees(delta)
    truth = exact_left(delta, s)

    taylor = ackermann_polycoef(L, W)[0]
    polyfit = fit_ackermann_polycoef(L=L, W=W, delta_deg=max_angle_deg, num_samples=n)[0]
    taylor_y = evalpoly(taylor, delta)
    polyfit_y = evalpoly(polyfit, delta)

    _, taylor_rmse, _ = error_metrics(taylor, delta, truth)
    _, polyfit_rmse, _ = error_metrics(polyfit, delta, truth)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 8))

    # Top: the curves overlaid.
    ax1.plot(delta_deg, np.degrees(truth), "k", lw=2, label="exact Ackermann")
    ax1.plot(delta_deg, np.degrees(taylor_y), "r--", label="Taylor")
    ax1.plot(delta_deg, np.degrees(polyfit_y), "b:", label="polyfit")
    ax1.set_xlabel("reference steer angle [deg]")
    ax1.set_ylabel("left-wheel angle [deg]")
    ax1.set_title("Ackermann quartic fits vs exact geometry")
    ax1.legend()
    ax1.grid(alpha=0.3)

    # Bottom: how far each fit is off.
    ax2.axhline(0, color="gray", lw=0.8)
    ax2.plot(delta_deg, np.degrees(taylor_y - truth), "r",
             label=f"Taylor (RMSE={taylor_rmse:.3f} deg)")
    ax2.plot(delta_deg, np.degrees(polyfit_y - truth), "b",
             label=f"polyfit (RMSE={polyfit_rmse:.3f} deg)")
    ax2.set_xlabel("reference steer angle [deg]")
    ax2.set_ylabel("error: fit - exact [deg]")
    ax2.set_title("Fit error across the steering range")
    ax2.legend()
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=130)
    else:
        plt.show()
    return fig
