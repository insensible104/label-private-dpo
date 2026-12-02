import math
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

OUT_DIR = Path(__file__).resolve().parent / "assets" / "charts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Clean stale chart files from prior iterations
for old in OUT_DIR.glob("*.png"):
    old.unlink()

# HKUST(GZ) Palette Matched to T20250042_Presentation_v0.5_261126_Notes.pptx
NAVY = "#073763"
STEEL = "#214F75"
BRONZE = "#A68143"
SLATE = "#4A5A67"
CRIMSON = "#B83227"
EMERALD = "#1E6B52"
LIGHT_GRID = "#DCE4EC"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "axes.edgecolor": "#CAD6E0",
    "axes.linewidth": 0.9,
    "axes.titlesize": 12.0,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.8,
    "xtick.labelsize": 9.8,
    "ytick.labelsize": 9.8,
    "legend.fontsize": 9.0,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
    "savefig.facecolor": "#FFFFFF",
    "savefig.dpi": 240,
})


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", linewidth=0.7, color=LIGHT_GRID, alpha=0.95)
    ax.set_axisbelow(True)


def save_chart(fig, filename):
    out = OUT_DIR / filename
    fig.savefig(out, dpi=240, bbox_inches="tight", pad_inches=0.08,
                pil_kwargs={"optimize": True})
    plt.close(fig)
    print(f"Saved {out.name} ({out.stat().st_size / 1024:.1f} KB)")


def sigmoid(u):
    return 1.0 / (1.0 + np.exp(-u))


def make_chart1_gradient_dynamics():
    # Target Slide 5 left box: 5.15 x 4.05 in (ratio ~1.27) -> figsize=(6.1, 4.75)
    z = np.linspace(-6.0, 6.0, 600)
    rho = 1.0 / (1.0 + math.exp(1.0))  # eps=1 -> 0.2689414
    drift_full = -rho / (1.0 - 2.0 * rho)        # -0.5819767
    drift_part = -0.5 * rho / (1.0 - 2.0 * rho)  # -0.290988

    grad_rrdpo = -sigmoid(-z)
    grad_partial = -sigmoid(-z) + drift_part
    grad_full = -sigmoid(-z) + drift_full
    grad_forward = -((1.0 - 2.0 * rho) * sigmoid(z) * sigmoid(-z)) / (
        rho + (1.0 - 2.0 * rho) * sigmoid(z)
    )

    fig, ax = plt.subplots(figsize=(6.1, 4.75))
    style_axes(ax)
    ax.grid(axis="x", linestyle=":", linewidth=0.6, color=LIGHT_GRID, alpha=0.8)

    ax.axhline(0.0, color=SLATE, linewidth=1.0, zorder=1)
    ax.axhline(drift_full, color=CRIMSON, linestyle=":", linewidth=1.3, alpha=0.85, zorder=1)

    ax.plot(z, grad_rrdpo, color=STEEL, linewidth=2.5, label=r"Ordinary RR-DPO ($\lambda=0$)", zorder=3)
    ax.plot(z, grad_partial, color=BRONZE, linewidth=2.3, linestyle="--",
            label=r"Partial Backward ($\lambda=0.5$)", zorder=3)
    ax.plot(z, grad_full, color=CRIMSON, linewidth=2.7,
            label=r"Full Backward rDPO ($\lambda=1$)", zorder=4)
    ax.plot(z, grad_forward, color=EMERALD, linewidth=2.6,
            label=r"Bounded Forward ($L_{\mathrm{forw}}$)", zorder=5)

    ax.annotate(
        "No brakes: constant −0.582 push\non static noisy data",
        xy=(4.2, drift_full),
        xytext=(0.8, -1.04),
        fontsize=9.3,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FDF2F2", edgecolor="#E8B4B0", lw=0.9),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.3),
        zorder=6,
    )

    ax.annotate(
        r"Two-sided brakes $\to 0$" + "\n(stops runaway & noisy outliers)",
        xy=(-4.2, -0.04),
        xytext=(-5.75, -0.47),
        fontsize=9.2,
        fontweight="bold",
        color=EMERALD,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#EEF7F3", edgecolor="#A7D7C5", lw=0.9),
        arrowprops=dict(arrowstyle="->", color=EMERALD, lw=1.3),
        zorder=6,
    )

    ax.annotate(
        r"Eases off the gas $\to 0$",
        xy=(4.5, -0.02),
        xytext=(2.1, 0.11),
        fontsize=9.2,
        fontweight="bold",
        color=STEEL,
        arrowprops=dict(arrowstyle="->", color=STEEL, lw=1.2),
        zorder=6,
    )

    ax.set_xlim(-6.0, 6.0)
    ax.set_ylim(-1.68, 0.24)
    ax.set_xlabel(r"Preference Margin $z = (1 - 2\tilde{y})h$", fontweight="bold", color="#182B3C")
    ax.set_ylabel(r"Update Push $\partial L / \partial z$", fontweight="bold", color="#182B3C")
    ax.set_title(r"Why Backward rDPO Never Stops ($\varepsilon = 1, \rho = 26.89\%$)", color=NAVY, pad=9)
    ax.legend(loc="lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#CAD6E0", fontsize=8.9)

    save_chart(fig, "chart1_gradient_dynamics.png")


def make_chart2_rq1_test_accuracy():
    # Target Slide 6 left box: 5.30 x 3.65 in (ratio ~1.45) -> figsize=(6.5, 4.45)
    methods = ["RR-DPO\n($\\lambda=0$)", "Partial\n($\\lambda=0.5$)", "Full\n($\\lambda=1$)", "Forward\n(ext.)"]
    colors = [STEEL, BRONZE, CRIMSON, EMERALD]

    data = {
        1: {"title": r"$\varepsilon = 1$ (26.89% flips)", "means": [57.07, 53.30, 55.23, 57.03], "sds": [2.45, 0.89, 1.25, 2.11]},
        2: {"title": r"$\varepsilon = 2$ (11.92% flips)", "means": [61.87, 56.93, 58.93, 61.47], "sds": [1.23, 1.18, 0.51, 1.39]},
    }

    fig, axes = plt.subplots(1, 2, figsize=(6.5, 4.45), sharey=True)
    x = np.arange(len(methods))

    for ax, eps in zip(axes, [1, 2]):
        style_axes(ax)
        d = data[eps]
        ax.axhline(63.70, color=SLATE, linestyle="--", linewidth=1.4, zorder=2)
        ax.text(3.38, 64.08, "Clean DPO: 63.70%", fontsize=8.8, fontweight="bold", color=SLATE, ha="right")

        for i in range(len(methods)):
            ax.errorbar(
                x[i], d["means"][i], yerr=d["sds"][i],
                fmt="o", markersize=9.0, color=colors[i], ecolor=colors[i],
                elinewidth=2.2, capsize=5.5, capthick=1.9, zorder=4
            )
            y_label = d["means"][i] + d["sds"][i] + 0.40
            if eps == 2 and i in (0, 3) and y_label > 62.6:
                y_label = d["means"][i] - d["sds"][i] - 1.25
            ax.text(x[i], y_label, f"{d['means'][i]:.2f}%",
                    ha="center", va="bottom", fontsize=9.6, fontweight="bold", color=colors[i])

        ax.set_xticks(x)
        ax.set_xticklabels(methods, fontsize=9.2)
        ax.set_xlim(-0.55, 3.55)
        ax.set_ylim(50.0, 65.8)
        ax.set_title(d["title"], color=NAVY, pad=8, fontsize=11.5)

    axes[0].set_ylabel("Final Test Accuracy (%)", fontweight="bold", color="#182B3C")
    fig.suptitle("Test Accuracy Across 3 Random Seeds (Mean ± 1 SD)",
                 fontsize=12.2, fontweight="bold", color=NAVY, y=0.99)
    fig.tight_layout()
    save_chart(fig, "chart2_rq1_test_accuracy.png")


def make_chart3_margin_explosion():
    # Target Slide 7 Left box: 4.46 x 3.20 in (ratio ~1.39) -> figsize=(5.5, 3.96)
    epochs = np.array([1, 2, 3])
    val_clean = [66.2, 70.2, 69.4]
    val_rrdpo = [60.8, 61.4, 58.4]
    val_partial = [63.0, 54.8, 56.0]
    val_full = [64.6, 54.2, 58.0]

    # Exact 4-line Mean Signed Validation Margins from baseline_study trajectory.csv
    margin_clean = [0.66, 1.38, 1.65]
    margin_rrdpo = [0.28, 0.43, 0.52]
    margin_partial = [0.39, 1.89, 9.09]
    margin_full = [0.54, 3.53, 20.79]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.5, 3.96), sharex=True)
    style_axes(ax1)
    style_axes(ax2)

    ax1.plot(epochs, val_clean, color=SLATE, linestyle="--", marker="s", markersize=5.0, linewidth=1.8, label="Clean")
    ax1.plot(epochs, val_rrdpo, color=STEEL, marker="o", markersize=5.8, linewidth=2.2, label="RR-DPO")
    ax1.plot(epochs, val_partial, color=BRONZE, marker="^", markersize=5.8, linewidth=2.0, label="Partial")
    ax1.plot(epochs, val_full, color=CRIMSON, marker="D", markersize=5.6, linewidth=2.4, label="Full rDPO")

    ax1.annotate(
        "Epoch 1: Full wins (64.6%)",
        xy=(1.02, 64.6), xytext=(1.32, 66.2),
        fontsize=8.5, fontweight="bold", color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.20", facecolor="#FDF2F2", edgecolor="#E8B4B0", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
    )
    ax1.set_ylim(52.0, 72.5)
    ax1.set_ylabel("Val Accuracy (%)", fontweight="bold", color="#182B3C", fontsize=9.6)
    ax1.set_title(r"Epoch 1–3 Trajectory ($\varepsilon = 1$, RR Seed 42)", color=NAVY, pad=26, fontsize=11.0)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=4, frameon=True,
               facecolor="#FFFFFF", edgecolor="#CAD6E0", fontsize=7.9, columnspacing=0.9, handlelength=1.5)

    ax2.plot(epochs, margin_clean, color=SLATE, linestyle="--", marker="s", markersize=4.8, linewidth=1.7, label="Clean")
    ax2.plot(epochs, margin_rrdpo, color=STEEL, marker="o", markersize=5.8, linewidth=2.2, label="RR-DPO")
    ax2.plot(epochs, margin_partial, color=BRONZE, marker="^", markersize=5.8, linewidth=2.1, label="Partial")
    ax2.plot(epochs, margin_full, color=CRIMSON, marker="D", markersize=5.6, linewidth=2.5, label="Full rDPO")

    # Clean endpoint labels without any overlap
    ax2.text(2.96, 0.15, "0.52", ha="right", va="top", fontsize=8.4, fontweight="bold", color=STEEL)
    ax2.text(2.96, 2.45, "1.65", ha="right", va="bottom", fontsize=8.2, fontweight="bold", color=SLATE)
    ax2.text(2.96, 9.09 + 0.85, "9.09", ha="right", va="bottom", fontsize=8.6, fontweight="bold", color=BRONZE)
    ax2.text(2.94, 20.79 + 0.65, "20.79", ha="right", va="bottom", fontsize=9.2, fontweight="bold", color=CRIMSON)
    ax2.text(1.94, 3.53 + 0.95, "3.53", ha="right", va="bottom", fontsize=8.4, fontweight="bold", color=CRIMSON)

    ax2.text(
        1.03, 22.0,
        "Epoch-3 Test |Margin|:\n• RR-DPO: 2.31\n• Partial: 46.79\n• Full: 88.92 (38×!)",
        fontsize=8.3, fontweight="bold", color="#182B3C", va="top",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#F3F6F9", edgecolor="#CAD6E0", lw=0.9),
    )

    ax2.set_xticks(epochs)
    ax2.set_xticklabels(["Epoch 1", "Epoch 2", "Epoch 3"], fontsize=9.6, fontweight="bold")
    ax2.set_xlim(0.85, 3.15)
    ax2.set_ylim(-1.6, 24.5)
    ax2.set_ylabel("Mean Val Margin", fontweight="bold", color="#182B3C", fontsize=9.6)

    fig.tight_layout(h_pad=0.8)
    save_chart(fig, "chart3_margin_explosion.png")


def make_chart4_generation_collapse():
    # Target Slide 7 Right box: 4.46 x 3.20 in (ratio ~1.39) -> figsize=(5.5, 3.96)
    labels = [
        "Clean\nDPO",
        r"$\varepsilon=1$" + "\nRR-DPO",
        r"$\varepsilon=1$" + "\nPartial",
        r"$\varepsilon=1$" + "\nFull",
        r"$\varepsilon=2$" + "\nRR-DPO",
        r"$\varepsilon=2$" + "\nFull",
    ]
    cap_rates = [5.0, 6.0, 100.0, 83.0, 6.0, 86.0]
    ws_shares = [18.2, 17.6, 94.8, 30.5, 18.5, 82.5]

    x = np.arange(len(labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=(5.5, 3.96))
    style_axes(ax)

    bars1 = ax.bar(x - width / 2, cap_rates, width, color=NAVY)
    bars2 = ax.bar(x + width / 2, ws_shares, width, color=BRONZE)
    for idx in [2, 3, 5]:
        bars1[idx].set_color(CRIMSON)
        bars2[idx].set_color("#D97706")

    for b in bars1:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.8, f"{h:.0f}%",
                ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#182B3C")
    for b in bars2:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.8, f"{h:.1f}%",
                ha="center", va="bottom", fontsize=8.1, fontweight="bold", color="#7C2D12")

    ax.annotate(
        "Whitespace Collapse\n(87/100 >90% spaces)",
        xy=(2.18, 95.5), xytext=(0.75, 76.0),
        fontsize=8.2, fontweight="bold", color=CRIMSON, ha="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FDF2F2", edgecolor="#E8B4B0", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
        zorder=6,
    )
    ax.annotate(
        "Loops 'as as as...'\n(0.809 4-gram rep)",
        xy=(2.92, 83.5), xytext=(4.05, 102.5),
        fontsize=8.2, fontweight="bold", color=CRIMSON, ha="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FDF2F2", edgecolor="#E8B4B0", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
        zorder=6,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 121)
    ax.set_ylabel("Percentage (%)", fontweight="bold", color="#182B3C", fontsize=9.8)
    ax.set_title("Real Text Audit (100 Test Prompts, Seed 42)", color=NAVY, pad=40, fontsize=11.2)

    p1 = mpatches.Patch(color=NAVY, label="256-Token Cap (Healthy)")
    p2 = mpatches.Patch(color=CRIMSON, label="256-Token Cap (Collapsed)")
    p3 = mpatches.Patch(color=BRONZE, label="Whitespace % (Healthy)")
    p4 = mpatches.Patch(color="#D97706", label="Whitespace % (Collapsed)")
    ax.legend(handles=[p1, p2, p3, p4], loc="lower center", bbox_to_anchor=(0.5, 1.015),
              ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#CAD6E0", fontsize=7.6)

    save_chart(fig, "chart4_generation_collapse.png")


def make_chart5_private_selection_combined():
    # Target Slide 8 Left box: 5.05 x 4.10 in (ratio ~1.23) -> figsize=(6.0, 4.88)
    n_vals = ["n = 100", "n = 250", "n = 500"]
    x = np.arange(len(n_vals))
    width = 0.32
    worse_e1 = [48.3, 41.7, 28.3]
    worse_e2 = [46.7, 35.0, 26.7]

    dk = np.linspace(0.05, 1.0, 200)
    r_e1 = 32.9 * np.sqrt(dk)
    r_e2 = 19.9 * np.sqrt(dk)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 4.88))
    style_axes(ax1)
    style_axes(ax2)

    # Top panel: Worse-than-default risk
    w1 = ax1.bar(x - width / 2, worse_e1, width, color=CRIMSON, label=r"$\varepsilon = 1$ Risk (%)")
    w2 = ax1.bar(x + width / 2, worse_e2, width, color=BRONZE, label=r"$\varepsilon = 2$ Risk (%)")
    for bar in list(w1) + list(w2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%",
                 ha="center", va="bottom", fontsize=8.6, fontweight="bold", color="#182B3C")

    ax1.annotate(
        "n = 500: +0.7 pp avg gain,\nbut 27–28% worse-model risk!",
        xy=(1.86, 33.8), xytext=(1.12, 50.5),
        fontsize=8.4, fontweight="bold", color=CRIMSON, ha="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FDF2F2", edgecolor="#E8B4B0", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.1),
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(n_vals, fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, 64)
    ax1.set_ylabel("Picks Worse (%)", fontweight="bold", color="#182B3C", fontsize=9.8)
    ax1.set_title("Trap: Noisy Argmax Risk (20 Validation Repeats)", color=NAVY, pad=6, fontsize=11.0)
    ax1.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CAD6E0", fontsize=8.3)

    # Bottom panel: Disagreement-aware tightening with measured empirical D_k band
    ax2.grid(axis="x", linestyle=":", linewidth=0.6, color=LIGHT_GRID, alpha=0.8)
    ax2.axvspan(0.265, 0.282, color=EMERALD, alpha=0.14, zorder=1)
    ax2.axvline(0.265, color=EMERALD, linestyle="--", linewidth=1.2)
    ax2.axvline(0.282, color=EMERALD, linestyle="--", linewidth=1.2)

    ax2.plot(dk, r_e1, color=NAVY, linewidth=2.5, label=r"$\varepsilon = 1$ (Worst-case 32.9 pp)")
    ax2.plot(dk, r_e2, color=STEEL, linewidth=2.5, label=r"$\varepsilon = 2$ (Worst-case 19.9 pp)")
    ax2.scatter([0.282, 0.265, 1.0, 1.0],
                [32.9 * math.sqrt(0.282), 19.9 * math.sqrt(0.265), 32.9, 19.9],
                color=[NAVY, STEEL, NAVY, STEEL], s=48, zorder=5)

    ax2.text(0.300, 17.0, "17.5 pp", fontsize=8.4, fontweight="bold", color=NAVY, va="top")
    ax2.text(0.300, 9.7, "10.2 pp", fontsize=8.4, fontweight="bold", color=STEEL, va="top")
    ax2.text(0.98, 33.6, "32.9 pp", fontsize=8.8, fontweight="bold", color=NAVY, ha="right")
    ax2.text(0.98, 20.6, "19.9 pp", fontsize=8.8, fontweight="bold", color=STEEL, ha="right")

    ax2.annotate(
        "Measured median $D_k = 0.265$–$0.282$:\n• Radius ~0.51–0.53× (3.5–3.8× fewer $n$)\n• Ep-2 ($\\lambda=0$): $D_k = 0.064$–$0.160$ (up to 15.6×!)",
        xy=(0.2735, 23.0), xytext=(0.325, 30.2),
        fontsize=8.2, fontweight="bold", color=EMERALD,
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#EEF7F3", edgecolor="#A7D7C5", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=EMERALD, lw=1.1),
        zorder=6,
    )
    ax2.set_xlim(0.05, 1.03)
    ax2.set_ylim(0, 41.5)
    ax2.set_xlabel(r"Public Disagreement Rate $D_k$ (Zero Privacy Cost)", fontweight="bold", color="#182B3C", fontsize=9.8)
    ax2.set_ylabel("Certifiable Radius (pp)", fontweight="bold", color="#182B3C", fontsize=9.8)
    ax2.set_title(r"Fix: Paired Tightening ($n=500, K=9, \alpha=0.05$)", color=NAVY, pad=6, fontsize=11.0)
    ax2.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#CAD6E0", fontsize=8.2)

    fig.tight_layout(h_pad=1.2)
    save_chart(fig, "chart5_private_selection_combined.png")


if __name__ == "__main__":
    make_chart1_gradient_dynamics()
    make_chart2_rq1_test_accuracy()
    make_chart3_margin_explosion()
    make_chart4_generation_collapse()
    make_chart5_private_selection_combined()
    print("All 5 aspect-matched charts generated successfully.")
