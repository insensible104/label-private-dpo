from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "assets" / "equations"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "mathtext.fontset": "stix",
    "font.family": "STIXGeneral",
})


def render_eq(filename: str, lines: list[str], color: str, fontsize: float = 17.5, line_gap: float = 0.0):
    n = len(lines)
    fig_h = 0.55 if n == 1 else 0.98
    fig = plt.figure(figsize=(7.2, fig_h), dpi=600)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)

    if n == 1:
        ax.text(0.5, 0.5, lines[0], color=color, fontsize=fontsize,
                ha="center", va="center", transform=ax.transAxes)
    else:
        ys = [0.73 + line_gap, 0.25 - line_gap]
        for y, txt in zip(ys, lines):
            ax.text(0.5, y, txt, color=color, fontsize=fontsize,
                    ha="center", va="center", transform=ax.transAxes)

    out_path = OUT / filename
    fig.savefig(out_path, dpi=600, transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    im = Image.open(out_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        pad = 16
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(im.width, bbox[2] + pad)
        y1 = min(im.height, bbox[3] + pad)
        im.crop((x0, y0, x1, y1)).save(out_path)
        im = Image.open(out_path)
    print(f"Saved {out_path.name} ({im.width}x{im.height}, {out_path.stat().st_size / 1024:.1f} KB)")


def main():
    render_eq(
        "eq_s2_rr.png",
        [
            r"$\Pr[M(D)\in S] \leq e^{\varepsilon}\,\Pr[M(D')\in S]$",
            r"$\widetilde{y} = y \oplus B,\quad \rho = \frac{1}{1+e^{\varepsilon}} \;\Longrightarrow\; \frac{1-\rho}{\rho} = e^{\varepsilon}$",
        ],
        color="#0D2B4F",
        fontsize=16.5,
        line_gap=0.02,
    )
    render_eq(
        "eq_s4_step1.png",
        [
            r"$L_{\lambda}(z) = \ell(z) - \frac{\lambda\rho}{1-2\rho}\,z,\qquad \mathrm{Var}_{B}[L_{\mathrm{back}}] = \frac{\rho(1-\rho)}{(1-2\rho)^2}\,z_{\star}^{2}$",
        ],
        color="#0D2B4F",
        fontsize=16.5,
    )
    render_eq(
        "eq_s4_step2.png",
        [
            r"$\frac{\partial L_{\lambda}(z)}{\partial z} = -\sigma(-z) - \frac{\lambda\rho}{1-2\rho} \;\longrightarrow\; -\frac{\lambda\rho}{1-2\rho} = -0.582 \;\;(z\to+\infty)$",
        ],
        color="#A62C37",
        fontsize=15.5,
    )
    render_eq(
        "eq_s4_step3.png",
        [
            r"$L_{\mathrm{forw}}(z) = -\log[\rho+(1-2\rho)\sigma(z)],\quad \frac{\partial L_{\mathrm{forw}}}{\partial z} = -\frac{(1-2\rho)\sigma(z)\sigma(-z)}{\rho+(1-2\rho)\sigma(z)} \to 0\;(z\to\pm\infty)$",
        ],
        color="#1E6B52",
        fontsize=14.5,
    )
    render_eq(
        "eq_s8_dk.png",
        [
            r"$D_k = \frac{1}{n}\sum_{i=1}^{n}\mathbb{I}\!\left[\hat{y}_i^{(k)} \neq \hat{y}_i^{(b)}\right] \in [0, 1]$",
        ],
        color="#0D2B4F",
        fontsize=17.5,
    )
    render_eq(
        "eq_s8_paired.png",
        [
            r"$r_k^{\mathrm{paired}} = \sqrt{D_k}\,r = \frac{\sqrt{2\,D_k\log(2(K-1)/\alpha)/n}}{1-2\rho_{\mathrm{val}}},\qquad n_{\min}\longrightarrow D_k\,n_{\min}$",
        ],
        color="#1E6B52",
        fontsize=15.8,
    )
    render_eq(
        "eq_s9_pilot.png",
        [
            r"$L_{\mathrm{pilot}}(z) = L_{\mathrm{back}}(z) + \frac{\gamma}{2}z^{2} \;\Longrightarrow\; -\sigma(-z) - \frac{\rho}{1-2\rho} + \gamma z = 0$",
        ],
        color="#0D2B4F",
        fontsize=16.2,
    )

    # Contact sheet preview
    files = sorted(OUT.glob("eq_*.png"))
    imgs = [Image.open(f).convert("RGBA") for f in files]
    max_w = max(im.width for im in imgs) + 40
    total_h = sum(im.height + 34 for im in imgs) + 20
    canvas = Image.new("RGBA", (max_w, total_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    y = 14
    for f, im in zip(files, imgs):
        draw.text((16, y), f"{f.name} ({im.width}x{im.height})", fill=(60, 70, 80, 255))
        y += 18
        canvas.paste(im, (16, y), im)
        y += im.height + 16
    canvas.save("/tmp/eq_preview.png")
    print("Saved /tmp/eq_preview.png")


if __name__ == "__main__":
    main()
