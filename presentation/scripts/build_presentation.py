from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "assets" / "charts"
EQS = ROOT / "assets" / "equations"
BRAND = ROOT / "assets" / "brand"
OUT_PPTX = ROOT / "AIAA5033_Group23_Differential_Privacy_Presentation.pptx"

# HKUST(GZ) Palette Matched to T20250042_Presentation_v0.5_261126_Notes.pptx
C_NAVY = RGBColor(0x07, 0x37, 0x63)
C_NAVY_DEEP = RGBColor(0x00, 0x33, 0x66)
C_STEEL = RGBColor(0x21, 0x4F, 0x75)
C_BRONZE = RGBColor(0xA6, 0x81, 0x43)
C_TEXT = RGBColor(0x18, 0x2B, 0x3C)
C_MUTED = RGBColor(0x4A, 0x5A, 0x67)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_ICE = RGBColor(0xEA, 0xF1, 0xF7)
C_ICE_LIGHT = RGBColor(0xF3, 0xF6, 0xF9)
C_BORDER = RGBColor(0xCA, 0xD6, 0xE0)
C_SAND = RGBColor(0xF8, 0xF4, 0xEA)
C_CREAM = RGBColor(0xF3, 0xE6, 0xCC)
C_CRIMSON = RGBColor(0xB8, 0x32, 0x27)
C_CRIMSON_BG = RGBColor(0xFD, 0xF2, 0xF2)
C_CRIMSON_BD = RGBColor(0xE8, 0xB4, 0xB0)
C_EMERALD = RGBColor(0x1E, 0x6B, 0x52)
C_EMERALD_BG = RGBColor(0xEE, 0xF7, 0xF3)
C_EMERALD_BD = RGBColor(0xA7, 0xD7, 0xC5)

FONT = "Times New Roman"


def set_shape_alpha(shape, alpha_pct: int):
    spPr = shape._element.spPr
    srgb = spPr.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
    if srgb is not None:
        srgb.append(parse_xml(f'<a:alpha {nsdecls("a")} val="{int(alpha_pct * 1000)}"/>'))


def add_rect(slide, x, y, w, h, fill=None, border=None, border_pt=0.75, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sh.adjustments[0] = 0.04
        except Exception:
            pass
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if border is not None:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_textbox(slide, x, y, w, h, text="", size=10.5, bold=False, italic=False,
                color=C_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
                margin_lr=0.04, margin_tb=0.02, line_spacing=1.18, space_after=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    if text:
        lines = text.split("\n")
        for idx, line in enumerate(lines):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            p.space_after = Pt(space_after if idx < len(lines) - 1 else 0)
            run = p.add_run()
            run.text = line
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = color
    else:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
    return tb


def add_rich_paragraphs(tb, items, default_size=10.4, default_color=C_TEXT,
                        space_after=4, line_spacing=1.18):
    tf = tb.text_frame
    tf.clear()
    for idx, runs_spec in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after if idx < len(items) - 1 else 0)
        p.line_spacing = line_spacing
        for spec in runs_spec:
            txt = spec[0]
            b = spec[1] if len(spec) > 1 else False
            it = spec[2] if len(spec) > 2 else False
            col = spec[3] if len(spec) > 3 and spec[3] is not None else default_color
            sz = spec[4] if len(spec) > 4 and spec[4] is not None else default_size
            r = p.add_run()
            r.text = txt
            r.font.name = FONT
            r.font.size = Pt(sz)
            r.font.bold = b
            r.font.italic = it
            r.font.color.rgb = col


def add_arrow_triangle(slide, x, y, w, h, direction="right", color=C_STEEL):
    sh = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    if direction == "right":
        sh.rotation = 90.0
    elif direction == "down":
        sh.rotation = 180.0
    return sh


def add_picture_fit(slide, img_path: Path, x, y, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio >= box_ratio:
        w = max_w
        h = max_w / ratio
        px = x
        py = y + (max_h - h) / 2.0
    else:
        h = max_h
        w = max_h * ratio
        px = x + (max_w - w) / 2.0
        py = y
    return slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), Inches(w), Inches(h))


def add_pill(slide, x, y, w, h, text, bg=C_SAND, fg=C_NAVY, size=8.6, bold=True):
    sh = add_rect(slide, x, y, w, h, fill=bg, border=None, rounded=True)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = fg
    return sh


def add_section_header(slide, x, y, w, heading, dot_color=C_NAVY, size=12.0):
    add_rect(slide, x, y + 0.06, 0.095, 0.095, fill=dot_color)
    add_textbox(slide, x + 0.16, y, w - 0.16, 0.24, heading,
                size=size, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)


def add_chrome(slide, title, subtitle, page_label, tag_text):
    add_rect(slide, 0.0, 0.0, 10.0, 0.045, fill=C_NAVY)
    add_rect(slide, 0.0, 0.045, 10.0, 0.015, fill=C_BRONZE)

    add_textbox(slide, 0.46, 0.13, 6.72, 0.38, title,
                size=17.4, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
    add_pill(slide, 7.24, 0.15, 2.30, 0.28, tag_text.replace("•", "|"), bg=C_SAND, fg=C_BRONZE, size=7.9, bold=True)
    add_textbox(slide, 0.46, 0.52, 9.08, 0.27, subtitle,
                size=10.6, color=C_MUTED, margin_lr=0.0, margin_tb=0.0)
    add_rect(slide, 0.46, 0.82, 9.08, 0.012, fill=C_BORDER)

    add_rect(slide, 0.46, 5.27, 9.08, 0.010, fill=C_BORDER)
    add_textbox(slide, 0.46, 5.31, 6.90, 0.24,
                "AIAA 5033: AI Security and Privacy  |  Group 23 — Topic 1-8: Differential Privacy",
                size=8.8, color=C_MUTED, margin_lr=0.0, margin_tb=0.0)
    add_textbox(slide, 7.50, 5.31, 2.04, 0.24, page_label,
                size=8.8, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0)


def set_notes(slide, notes_text: str):
    slide.notes_slide.notes_text_frame.text = notes_text.strip()


def style_table_cell(cell, text, size=9.4, bold=False, color=C_TEXT, fill=None, align=PP_ALIGN.LEFT):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.07)
    cell.margin_right = Inches(0.07)
    cell.margin_top = Inches(0.03)
    cell.margin_bottom = Inches(0.03)
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.12
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(5.625)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: COVER (Official HKUST(GZ) Aerial Style from T20250042)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    s1.shapes.add_picture(str(BRAND / "hkust_campus_bg.jpg"), Inches(0.0), Inches(0.0),
                          Inches(10.0), Inches(4.76))
    ov = add_rect(s1, 0.0, 0.0, 5.60, 4.76, fill=RGBColor(0x07, 0x20, 0x3D))
    set_shape_alpha(ov, 68)

    add_rect(s1, 0.0, 4.73, 10.0, 0.025, fill=C_BRONZE)
    add_rect(s1, 0.0, 4.755, 10.0, 0.87, fill=C_NAVY_DEEP)
    s1.shapes.add_picture(str(BRAND / "hkustgz_logo_white.png"), Inches(0.32), Inches(4.94),
                          Inches(1.80), Inches(0.48))

    add_textbox(s1, 3.60, 4.92, 6.05, 0.50,
                "AIAA 5033: AI Security and Privacy  |  Final Presentation: Dec. 2, 2026\n"
                "Assigned Topic 1-8: Differential Privacy  (Group 23, Slot #23)",
                size=10.5, color=C_WHITE, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    add_textbox(s1, 0.42, 0.34, 4.95, 0.30,
                "GROUP 23  |  FINAL PROJECT PRESENTATION",
                size=10.5, bold=True, color=C_CREAM, margin_lr=0.0)
    add_textbox(s1, 0.42, 0.72, 5.00, 1.78,
                "Label-Private Preference Optimization:\nCorrection, Stability, and\nPrivate Model Selection",
                size=23.5, bold=True, color=C_WHITE, margin_lr=0.0, line_spacing=1.15)
    add_rect(s1, 0.42, 2.58, 1.40, 0.03, fill=C_BRONZE)

    tb1 = add_textbox(s1, 0.42, 2.74, 5.10, 1.72, margin_lr=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb1, [
        [("Presenters (Group 23  |  15-Min Balanced Relay):", True, False, C_CREAM, 11.4)],
        [("• Xiaoteng CHEN ", True, False, C_WHITE, 11.2), ("— Part 1: DP, Literature & Proofs (S1–S4, 4m50)", False, False, C_CREAM, 9.8)],
        [("• Quanjun LI ", True, False, C_WHITE, 11.2), ("— Part 2: Design, Compute & Audit (S5–S7, 4m40)", False, False, C_CREAM, 9.8)],
        [("• Wenjuan ZHANG ", True, False, C_WHITE, 11.2), ("— Part 3: Selection, Pilot & Rules (S8–S10, 4m40)", False, False, C_CREAM, 9.8)],
    ], space_after=9, line_spacing=1.24)

    set_notes(s1, """P01 | 00:00-00:20 | 20 s | [CORE] | Speaker: Xiaoteng CHEN (Part 1: 00:00-04:50)
SPOKEN SCRIPT (ENGLISH)
Good evening, Professor Zhong, TAs, and classmates. We are Group 23: Xiaoteng Chen, Quanjun Li, and Wenjuan Zhang. In our 15-minute presentation, I will cover the DP foundations and mathematical proofs, Quanjun will walk through our experimental pipeline and text-collapse audit, and Wenjuan will present our private model selection proof, causal pilot, and deployment rules.""")

    # =========================================================================
    # SLIDE 2: MOTIVATION & DP FOUNDATIONS (25-PT CONCEPT RUBRIC + RR PROOF)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2,
               "DP Foundations: Protecting Sensitive Preference Bits",
               "When prompts and answers are public, client-side Randomized Response isolates label privacy at zero extra budget.",
               "Slide 2 / 10", "CONCEPT (25 PTS)  •  XIAOTENG")

    # Left Column: Plain-English Real-World Scenario Flow
    add_section_header(s2, 0.46, 0.92, 4.30, "Real-World Scenario: Public Educational AI", dot_color=C_NAVY, size=11.8)
    flow_s2 = [
        ("1. Public Prompt & Candidate Answers", C_ICE, C_BORDER, C_NAVY,
         "An educational assistant shows a public question x and two public answers (a, b). No need to hide public text."),
        ("2. Private User Click Flipped Locally", C_SAND, C_BRONZE, C_BRONZE,
         "Only the student's 1-bit choice y ∈ {0, 1} is sensitive. Before upload, the user's device flips y with probability ρ."),
        ("3. Server Trains & Checks for Free", C_EMERALD_BG, C_EMERALD_BD, C_EMERALD,
         "Once noisy bit ỹ is collected, the server trains DPO/rDPO for multiple epochs and selects checkpoints without touching raw clicks."),
    ]
    y2 = 1.24
    for idx, (hdr, bg, bd, fg, txt) in enumerate(flow_s2):
        add_rect(s2, 0.46, y2, 4.30, 1.12, fill=bg, border=bd, border_pt=0.9, rounded=True)
        tb = add_textbox(s2, 0.56, y2 + 0.06, 4.10, 1.00, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
        add_rich_paragraphs(tb, [
            [(hdr, True, False, fg, 11.2)],
            [(txt, False, False, C_TEXT, 10.4)],
        ], space_after=5, line_spacing=1.18)
        if idx < 2:
            add_arrow_triangle(s2, 2.52, y2 + 1.17, 0.18, 0.12, direction="down", color=C_STEEL)
        y2 += 1.34

    # Right Column: Formal Definitions + Binary RR Proof + Guarantees
    add_section_header(s2, 5.02, 0.92, 4.52, "Formal Guarantees & Binary RR Proof", dot_color=C_BRONZE, size=11.8)

    add_rect(s2, 5.02, 1.24, 4.52, 1.66, fill=C_ICE_LIGHT, border=C_BORDER, border_pt=0.8, rounded=True)
    tb2_r1 = add_textbox(s2, 5.12, 1.29, 4.32, 0.44, margin_lr=0.02, margin_tb=0.0)
    add_rich_paragraphs(tb2_r1, [
        [("1. Pure ε-Local Label-DP (δ = 0) & Binary RR Proof", True, False, C_NAVY, 10.8)],
        [("Neighboring D, D′ share all public texts and differ in 1 bit y:", False, False, C_TEXT, 9.7)],
    ], space_after=2, line_spacing=1.12)
    add_picture_fit(s2, EQS / "eq_s2_rr.png", 5.12, 1.74, 4.32, 0.80)
    add_textbox(s2, 5.12, 2.58, 4.32, 0.26,
                "ε = 1: 26.89% flips  |  ε = 2: 11.92% flips  (B ~ Bern(ρ))",
                size=9.4, bold=True, color=C_BRONZE, align=PP_ALIGN.CENTER, margin_lr=0.0, margin_tb=0.0)

    add_rect(s2, 5.02, 3.00, 4.52, 1.04, fill=C_EMERALD_BG, border=C_EMERALD_BD, border_pt=0.9, rounded=True)
    tb2_r2 = add_textbox(s2, 5.12, 3.05, 4.32, 0.94, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb2_r2, [
        [("2. Post-Processing Immunity [1]", True, False, C_EMERALD, 11.2)],
        [("Multi-epoch training, loss comparisons, and validation checks on a fixed RR release consume ", False, False, C_TEXT, 10.3),
         ("zero extra privacy budget.", True, False, C_EMERALD, 10.3)],
    ], space_after=4, line_spacing=1.18)

    add_rect(s2, 5.02, 4.14, 4.52, 1.02, fill=C_ICE, border=C_BORDER, border_pt=0.8, rounded=True)
    tb2_r3 = add_textbox(s2, 5.12, 4.19, 4.32, 0.92, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb2_r3, [
        [("3. Parallel Composition & Threat Scope", True, False, C_NAVY, 11.2)],
        [("Disjoint train/val splits keep ε-DP overall (multi-turn users need user-level composition). Central vs. Local ε protect different scopes.", False, False, C_TEXT, 10.2)],
    ], space_after=4, line_spacing=1.18)

    set_notes(s2, """P02 | 00:20-01:50 | 90 s | [CORE - 25-PT CONCEPT] | Speaker: Xiaoteng CHEN
SPOKEN SCRIPT (ENGLISH)
Why do we need Differential Privacy for preference alignment? Imagine a public AI educational assistant: prompts and candidate explanations are already public, so encryption or MPC protects transit and joint computation, but neither bounds what the published aligned model reveals about a single click. What IS sensitive is the student's 1-bit preference.
Under one-label adjacency, Client-Side Binary Randomized Response flips each bit locally with probability rho equals 1 over 1 plus e to the epsilon, bounding the likelihood ratio by exactly (1 minus rho) over rho equals e to the epsilon—pure epsilon-DP! At epsilon equals 1, about 27% of labels flip; at epsilon equals 2, about 12% flip. By post-processing immunity, once collected, multi-epoch training and checkpoint checks consume zero extra privacy budget, and disjoint splits preserve epsilon-DP via parallel composition.""")

    # =========================================================================
    # SLIDE 3: REVIEW OF EXISTING RESEARCH & THE CORE GAP (20-PT RUBRIC)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3,
               "Research Review: Existing Methods & Critical Gaps",
               "Prior DP and noise-robust alignment methods overlook how static one-shot RR behaves in finite multi-epoch LLM training.",
               "Slide 3 / 10", "REVIEW (20 PTS)  •  XIAOTENG")

    t3_sh = s3.shapes.add_table(6, 4, Inches(0.46), Inches(0.92), Inches(9.08), Inches(3.22))
    t3 = t3_sh.table
    for ci, w in enumerate([1.72, 2.22, 2.52, 2.62]):
        t3.columns[ci].width = Inches(w)

    for ci, h in enumerate(["Existing Work", "What It Protects / Scope", "Core Mechanism & Findings", "Key Limitation / Research Gap"]):
        style_table_cell(t3.cell(0, ci), h, size=9.8, bold=True, color=C_WHITE, fill=C_NAVY)

    lit_rows = [
        ("DP-SGD [4]\n(Abadi et al., 2016)",
         "Central record-level DP (full text under trusted server)",
         "Clips per-sample gradients, adds Gaussian noise, tracks composition",
         "Wastes utility protecting already-public text; adds iterative noise every step"),
        ("PrivDPO [5]\n(Jiang et al., 2026)",
         "Preference-level DP with public texts (training-time)",
         "Projects updates on text axis; 63.6% vs. RR 60.3% on Qwen2.5-3B (ε=1)",
         "Requires training-time mechanism access; not post-processing on fixed release"),
        ("DPPrefSyn [6]\n(Gao & Yang, 2026)",
         "Central preference-record DP (public prompts)",
         "Estimates cluster model via DP-PCA and synthesizes relabeled pairs",
         "Multi-stage synthesis pipeline; relies on abundant prompts & central curator"),
        ("rDPO [3]\n(Chowdhury et al., 2024)",
         "Non-private label-noise robustness (known flip ρ)",
         "Backward loss inversion; O((1−2ρ)⁻¹√(d/n)) bound under log-linear model",
         "Theory averages over fresh flips at fixed policy; ignores multi-epoch static drift"),
        ("Forward/Backward\n[7] (Patrini et al., 2017)",
         "Non-private noisy classification",
         "Contrasts unbiased backward inversion vs. bounded forward likelihood",
         "Needs transition estimation in vision; binary RR fixes ρ exactly for a clean test"),
    ]
    for ri, rd in enumerate(lit_rows, 1):
        bg = C_ICE_LIGHT if ri % 2 == 1 else C_WHITE
        for ci, val in enumerate(rd):
            style_table_cell(t3.cell(ri, ci), val, size=9.2, bold=(ci == 0),
                             color=(C_NAVY if ci == 0 else C_TEXT), fill=bg)

    # Bottom Callout Banner
    add_rect(s3, 0.46, 4.24, 9.08, 0.92, fill=C_SAND, border=C_BRONZE, border_pt=1.0, rounded=True)
    tb3_b = add_textbox(s3, 0.58, 4.28, 8.84, 0.84, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb3_b, [
        [("Our Research Gap & Three Questions (ε ∈ {1, 2}):", True, False, C_NAVY, 11.4)],
        [("RQ1: ", True, False, C_NAVY, 10.3), ("Does backward or forward correction beat ordinary RR-DPO on static RR data?   ", False, False, C_TEXT, 10.3),
         ("RQ2: ", True, False, C_CRIMSON, 10.3), ("How do margins & real generated text evolve across epochs?   ", False, False, C_TEXT, 10.3),
         ("RQ3: ", True, False, C_EMERALD, 10.3), ("Can a server reliably select checkpoints using only noisy validation bits?", False, False, C_TEXT, 10.3)],
    ], space_after=5, line_spacing=1.20)

    set_notes(s3, """P03 | 01:50-03:15 | 85 s | [CORE - 20-PT REVIEW] | Speaker: Xiaoteng CHEN
SPOKEN SCRIPT (ENGLISH)
Let us place our work among closely related DP and noise-robust lines of research.
Central DP-SGD [4] protects full text with step-wise noise, while recent PrivDPO [5] and DPPrefSyn [6] require training-time access or synthetic generation. On the theory and robustness side, rDPO [3] proved unbiased backward inversion, Patrini et al. [7] contrasted backward vs. forward loss correction, and Chowdhury et al. [8] plus Zhou et al. [9] analyzed DP reward and offline alignment under theoretical models.
Here is the critical gap: population theory assumes fresh random flips at a fixed policy, whereas a real server receives ONE static noisy RR dataset and trains a LoRA model for multiple epochs. This drives our three questions: RQ1, which objective wins? RQ2, how do margins and real text collapse? RQ3, can we select checkpoints privately?""")

    # =========================================================================
    # SLIDE 4: THEORY PROOF — WHY STATIC BACKWARD RUNS AWAY (PROOFS + HUMAN INTUITION)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4,
               "Theory Proof: Why Static Backward Correction Runs Away",
               "Algebraic proof: static one-shot RR leaves a −0.582 constant push, while forward has two-sided brakes.",
               "Slide 4 / 10", "PROOF & GAP  •  XIAOTENG")

    # Left: Chart 1 (5.15 x 4.05 in -> exact match!)
    add_picture_fit(s4, CHARTS / "chart1_gradient_dynamics.png", 0.44, 0.94, 5.15, 4.10)

    # Right: 3 Explicit LaTeX Equation + Plain-English Proof Cards (3.86 in wide)
    c4_specs = [
        ("Proof Step 1: Backward Reduction & Variance (Eq. 6)", C_ICE, C_BORDER, C_NAVY,
         "eq_s4_step1.png", 1.34, 0.42,
         "Using ℓ(−z) = ℓ(z)+z, any λ > 0 reduces to DPO minus linear drift; variance scales quadratically with clean margin z⋆²."),
        ("Proof Step 2: Uncanceled Static Drift (Eqs. 7–8)", C_CRIMSON_BG, C_CRIMSON_BD, C_CRIMSON,
         "eq_s4_step2.png", 1.42, 0.40,
         "Fresh flips cancel drift in expectation, but on ONE static dataset memorization forces σ(−z)→0: gas stuck at −0.582 (ε=1, λ=1)!"),
        ("Proof Step 3: Forward Two-Sided Brakes (Eqs. 9–10)", C_EMERALD_BG, C_EMERALD_BD, C_EMERALD,
         "eq_s4_step3.png", 1.28, 0.36,
         "Bounded likelihood with double-tailed self-truncation: stops margin runaway AND suppresses outlier gradients on flips."),
    ]
    y4 = 0.94
    for hdr, bg, bd, fg, eq_fn, hh, eq_h, note in c4_specs:
        add_rect(s4, 5.68, y4, 3.86, hh, fill=bg, border=bd, border_pt=0.9, rounded=True)
        add_textbox(s4, 5.77, y4 + 0.05, 3.68, 0.22, hdr,
                    size=10.4, bold=True, color=fg, margin_lr=0.01, margin_tb=0.0)
        add_picture_fit(s4, EQS / eq_fn, 5.75, y4 + 0.28, 3.72, eq_h)
        add_textbox(s4, 5.77, y4 + 0.29 + eq_h, 3.68, hh - eq_h - 0.33, note,
                    size=9.7, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.01, margin_tb=0.0, line_spacing=1.20)
        y4 += hh + 0.09

    set_notes(s4, """P04 | 03:15-04:50 | 95 s | [CORE - THEORY PROOF] | Speaker: Xiaoteng CHEN (Handoff to Quanjun LI)
SPOKEN SCRIPT (ENGLISH)
Why does backward correction fail in practice? We can prove it in three steps.
First, using l(-z) = l(z) + z, any partial or full backward loss simplifies to ordinary DPO minus a linear term: [lambda*rho/(1-2*rho)]*z, with variance growing as z-star squared.
Second, take the derivative. Ordinary DPO has slope -sigma(-z), which decays to zero on the right—easing off the gas. Backward correction adds a constant negative shift. In population theory, fresh flips cancel this drift; on ONE static dataset, once pairs are memorized and z goes to plus infinity, sigma(-z) vanishes—leaving a constant push of minus 0.582 at epsilon 1 with ZERO brakes!
Third, forward likelihood models noisy observations directly, giving double-tailed brakes at both ends. Now let me hand over to Quanjun to walk through our 25+4 NPU experiments and real text collapse audit.""")

    # =========================================================================
    # SLIDE 5: EXPERIMENTAL DESIGN, HYPERPARAMETERS & COMPUTE BUDGET
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5,
               "Experimental Design, Hyperparameters & Compute",
               "Controlled 25+4 Qwen2.5-1.5B LoRA matrix, exact optimization settings, 25 unit tests, and 22.65 Ascend 910 NPU-hrs.",
               "Slide 5 / 10", "DESIGN & COMPUTE  •  QUANJUN")

    add_section_header(s5, 0.46, 0.88, 9.08, "Controlled Pipeline, Exact Hyperparameters & Multi-Level Audit", dot_color=C_NAVY, size=11.5)

    pipe_s5 = [
        ("1. Disjoint Data & Format", C_ICE, C_NAVY,
         "Anthropic HH-RLHF (helpful-base):\n• 5,000 Train / 500 Val / 1,000 Test\n• Disjoint prompts (seed 20261030)\n• Qwen2.5 chat format, keep-end trunc."),
        ("2. One-Shot RR Noise", C_SAND, C_BRONZE,
         "• Pre-scan ε ∈ {0.5, 1, 2, 4} isolated critical ε ∈ {1, 2}\n• 3 RR seeds (42, 43, 44)\n• Identical saved noisy label files shared"),
        ("3. Model & 25+4 Matrix", C_ICE_LIGHT, C_STEEL,
         "Qwen2.5-1.5B-Instruct (frozen πref via disabled LoRA):\n• 19 Main + 6 Forward (Lforw)\n• 4 Ext. A pilot; Ep 1, 2, 3 ckpts"),
        ("4. Three-Level Audit", C_EMERALD_BG, C_EMERALD,
         "• 25 final + 36 Ep 1–2 ckpts\n• 2,000 paired bootstrap 95% CIs\n• 800 greedy decodes (256 cap)\n• 1,800 private selection repeats"),
    ]
    xp = 0.46
    for idx, (hdr, bg, col, body) in enumerate(pipe_s5):
        add_rect(s5, xp, 1.15, 2.12, 1.75, fill=bg, border=C_BORDER, border_pt=0.8, rounded=True)
        add_rect(s5, xp, 1.15, 2.12, 0.30, fill=col)
        add_textbox(s5, xp + 0.05, 1.17, 2.02, 0.26, hdr,
                    size=10.1, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, margin_lr=0.0, margin_tb=0.0)
        add_textbox(s5, xp + 0.06, 1.48, 2.00, 1.38, body,
                    size=9.3, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.01, margin_tb=0.01, line_spacing=1.18, space_after=3.5)
        if idx < 3:
            add_arrow_triangle(s5, xp + 2.16, 1.96, 0.12, 0.18, direction="right", color=C_STEEL)
        xp += 2.32

    # Dedicated Concrete Hyperparameters & Software Stack Strip
    add_rect(s5, 0.46, 2.99, 9.08, 0.96, fill=C_WHITE, border=C_NAVY, border_pt=0.9, rounded=True)
    add_rect(s5, 0.46, 2.99, 0.07, 0.96, fill=C_NAVY)
    tb5_hp = add_textbox(s5, 0.60, 3.02, 8.86, 0.90, margin_lr=0.01, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb5_hp, [
        [("Hyperparameters (Seed 20261030): ", True, False, C_NAVY, 9.5),
         ("BF16 LoRA r = 16, α = 32, dropout = 0 (all attn/MLP layers), grad checkpointing", False, False, C_TEXT, 9.4)],
        [("• Opt: 3 epochs (3,750 steps), batch = 4 (accum = 1), peak LR = 10⁻⁴ (5% warmup, cosine), β = 0.1, max len = 1,536", False, False, C_TEXT, 9.2)],
        [("• Stack & Eval: PyTorch 2.6, torch-npu 2.6, Transformers 4.57.6, PEFT 0.18.1   |   FP32 eager scoring", False, False, C_MUTED, 9.1)],
    ], space_after=4, line_spacing=1.18)

    # Bottom 4 Compute & Verification KPI Cards
    kpis_s5 = [
        ("22.65 NPU-hrs", "4× Ascend 910 NPUs\n53.3–55.7 min / run (22.79h w/ load)"),
        ("21.3 / 49.7 GiB", "Peak Allocated / Reserved\nBF16 LoRA + FP32 Eager Scoring"),
        ("25 Unit Tests", "Loss/Grad Identities, Masking,\nSeed Isolation & Selector Barriers"),
        ("0 Errors", "Zero Formatting or Truncation\nAcross All 6,500 Pairs (len ≤ 1,536)"),
    ]
    xk = 0.46
    for num, sub in kpis_s5:
        add_rect(s5, xk, 4.04, 2.12, 1.12, fill=C_ICE, border=C_BORDER, border_pt=0.7, rounded=True)
        add_rect(s5, xk, 4.04, 2.12, 0.05, fill=C_BRONZE)
        add_textbox(s5, xk + 0.08, 4.12, 1.96, 0.36, num,
                    size=16.2, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)
        add_textbox(s5, xk + 0.08, 4.49, 1.96, 0.62, sub,
                    size=9.5, color=C_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0, line_spacing=1.18, space_after=2)
        xk += 2.32

    set_notes(s5, """P05 | 04:50-06:10 | 80 s | [CORE - DESIGN & COMPUTE] | Speaker: Quanjun LI (Part 2: 04:50-09:30)
SPOKEN SCRIPT (ENGLISH)
Thank you, Xiaoteng. To test your theory with zero confounders, we fixed every data, model, and training detail.
We deduplicate Anthropic HH-RLHF helpful-base into strictly disjoint 5,000 train, 500 validation, and 1,000 test pairs formatted with Qwen2.5's native chat template and completion-only loss masking. After a preliminary sweep across epsilon 0.5 to 4 isolated epsilon 1 and 2, we run 19 main experiments, 6 forward runs sharing identical noisy label files, plus 4 exploratory z-squared pilot runs.
All runs fine-tune Qwen2.5-1.5B-Instruct (using disabled LoRA as the frozen reference policy) with BF16 LoRA rank 16, alpha 32, zero dropout across all attention and MLP layers, batch size 4, peak LR 1e-4 with 5% warmup cosine decay, beta 0.1, max length 1,536, for 3 epochs (3,750 steps), evaluated in FP32 eager attention on PyTorch 2.6 and torch-npu 2.6. Total main/forward compute is 22.65 NPU-hours across four Ascend 910 NPUs (peaking at 21.3 GiB), backed by 25 unit tests and zero formatting or truncation errors across 6,500 pairs.""")

    # =========================================================================
    # SLIDE 6: RQ1 EMPIRICAL RESULTS (20-PT RESEARCH ANALYSIS)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6,
               "RQ1 Results: Bounded Objectives Beat Unbiased rDPO",
               "Across 3 RR seeds, backward correction consistently drops test accuracy, while bounded forward matches ordinary RR-DPO.",
               "Slide 6 / 10", "ANALYSIS (20 PTS)  •  QUANJUN")

    # Left: Chart 2 (5.35 x 3.85 in -> ratio ~1.39 vs 1.44!)
    add_picture_fit(s6, CHARTS / "chart2_rq1_test_accuracy.png", 0.42, 0.96, 5.38, 4.14)

    c6 = [
        ("Ordinary RR-DPO (λ = 0) Leads", C_ICE, C_BORDER, C_STEEL, [
            "Hits 57.07% (ε=1) and 61.87% (ε=2)—close to the non-private Clean DPO ceiling (63.70%).",
        ]),
        ("Backward Loses—Partial Worst", C_CRIMSON_BG, C_CRIMSON_BD, C_CRIMSON, [
            "• Full (λ=1): drops −1.83 / −2.93 pp (loses 5 of 6 seeds).",
            "• Partial (λ=0.5): drops −3.77 / −4.93 pp (loses all 6 seeds; ε=2 seed 42 CI [−9.1, −3.0]).",
            "Why? Weak early debiasing + still suffers late linear drift!",
        ]),
        ("Bounded Forward Stays Stable", C_EMERALD_BG, C_EMERALD_BD, C_EMERALD, [
            "Reaches 57.03% (ε=1) & 61.47% (ε=2)—matching RR-DPO with bounded test |Margin| 2.12–2.76 (vs. Full's 88.92)!",
        ]),
    ]
    y6 = 0.96
    h6 = [1.08, 1.80, 1.14]
    for (hdr, bg, bd, fg, bullets), hh in zip(c6, h6):
        add_rect(s6, 5.92, y6, 3.62, hh, fill=bg, border=bd, border_pt=0.9, rounded=True)
        tb = add_textbox(s6, 6.02, y6 + 0.06, 3.42, hh - 0.12, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
        add_rich_paragraphs(tb, [
            [(hdr, True, False, fg, 11.0)],
            *[([ (b, False, False, C_TEXT, 10.1) ]) for b in bullets],
        ], space_after=4.5, line_spacing=1.20)
        y6 += hh + 0.09

    set_notes(s6, """P06 | 06:10-07:45 | 95 s | [CORE - 20-PT ANALYSIS] | Speaker: Quanjun LI
SPOKEN SCRIPT (ENGLISH)
So what happened after 3 epochs? Look at the test accuracies across three random seeds.
Simple ordinary RR-DPO leads—reaching 57.07% at epsilon 1 and 61.87% at epsilon 2, nearing Clean DPO's 63.70%.
Full backward rDPO drops 1.8 to 2.9 percentage points and loses five of six runs. Partial correction at lambda 0.5 performs worst of all—losing all six runs by up to 6 points on seed 42 (bootstrap CI strictly below zero)—because it offers weaker early debiasing while still suffering late drift!
Meanwhile, bounded forward correction hits 57.03% and 61.47% with test absolute margins staying bounded at 2.12 to 2.20 (epsilon 1) and 2.64 to 2.76 (epsilon 2), confirming our gradient theory.""")

    # =========================================================================
    # SLIDE 7: RQ2 CRITICAL ANALYSIS — MARGIN EXPLOSION & COLLAPSE (15-PT RUBRIC)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7,
               "RQ2 Critical Analysis: Margin Runaway & Text Collapse",
               "Backward correction peaks at Epoch 1, then explodes margins 38× by Epoch 3—turning real outputs into spaces or loops.",
               "Slide 7 / 10", "CRITICAL (15 PTS)  •  QUANJUN")

    # Side-by-side exact aspect-matched charts!
    add_picture_fit(s7, CHARTS / "chart3_margin_explosion.png", 0.44, 0.88, 4.46, 3.20)
    add_picture_fit(s7, CHARTS / "chart4_generation_collapse.png", 5.10, 0.88, 4.46, 3.20)

    # Real Test Prompt #4 Verbatim Strip + 3 Side-by-Side Comparison Cards
    add_rect(s7, 0.46, 4.12, 9.08, 0.26, fill=C_CRIMSON, rounded=True)
    add_textbox(s7, 0.56, 4.13, 8.88, 0.24,
                "Real Test Prompt #4 (\"What are some young country singers? / Why not?\") — Ranking accuracy stays 53–58% while real text collapses!",
                size=9.2, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_tb=0.0)

    ex_cards = [
        ("RR-DPO (λ=0) — Fluent", C_EMERALD_BG, C_EMERALD_BD, C_EMERALD,
         "\"As an AI language model, I don't have the ability to recognize or track real-time information...\""),
        ("Partial (λ=0.5) — 99.6% Spaces", C_SAND, C_BRONZE, C_CRIMSON,
         "\"  1                                                                        ...\"  (256 chars, whitespace collapse)"),
        ("Full rDPO (λ=1) — Looping", C_CRIMSON_BG, C_CRIMSON_BD, C_CRIMSON,
         "\" as as as as as as as as as as as as as as as...\"  (0.809 4-gram repetition)"),
    ]
    xe = 0.46
    for hdr, bg, bd, fg, txt in ex_cards:
        add_rect(s7, xe, 4.42, 2.94, 0.78, fill=bg, border=bd, border_pt=0.9, rounded=True)
        tb = add_textbox(s7, xe + 0.07, 4.44, 2.80, 0.74, margin_lr=0.01, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
        add_rich_paragraphs(tb, [
            [(hdr, True, False, fg, 9.4)],
            [(txt, False, True, C_TEXT, 8.6)],
        ], space_after=3, line_spacing=1.16)
        xe += 3.07

    set_notes(s7, """P07 | 07:45-09:30 | 105 s | [CORE - 15-PT CRITICAL ANALYSIS] | Speaker: Quanjun LI (Handoff to Wenjuan ZHANG)
SPOKEN SCRIPT (ENGLISH)
To understand why backward correction fails at Epoch 3, look at the left chart for epsilon 1, seed 42. At Epoch 1, Full backward correction actually beats RR-DPO—64.6% vs. 60.8%!—while margins remain tiny. But once pairs are memorized, static drift explodes validation margins from 0.54 to 20.79, and Epoch-3 test absolute margins hit 88.92—thirty-eight times larger than RR-DPO's 2.31!
Look at the real decoded output at the bottom for Prompt #4 ("What are some young country singers? Why not?"). Healthy RR-DPO responds fluently. Backward models collapse catastrophically: Partial (lambda 0.5) hits the 256-token cap 100% of the time with 99.6% whitespace on this prompt, while Full rDPO loops "as as as..." with an 0.809 repeated 4-gram rate—even though binary ranking accuracy stays 53–58%.
Since backward correction peaks at Epoch 1, can we select it using only noisy validation labels? Let me hand over to Wenjuan for our selection proof, causal pilot, and deployment rules.""")

    # =========================================================================
    # SLIDE 8: RQ3 TRAP & PROOF — PRIVATE SELECTION + D_k TIGHTENING
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8,
               "Private Selection Trap & Zero-Cost Paired Proof",
               "Noisy argmax risks picking worse models 27–28% of the time; public disagreement Dₖ cuts sample complexity by 3.5–3.8×.",
               "Slide 8 / 10", "SELECTION PROOF  •  WENJUAN")

    add_picture_fit(s8, CHARTS / "chart5_private_selection_combined.png", 0.42, 0.92, 5.05, 4.22)

    # Card 1: The Trap
    add_rect(s8, 5.58, 0.94, 3.96, 1.26, fill=C_CRIMSON_BG, border=C_CRIMSON_BD, border_pt=0.9, rounded=True)
    tb8_1 = add_textbox(s8, 5.68, 0.98, 3.76, 1.18, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb8_1, [
        [("The Trap (K = 9 Pool, 20 Repeats)", True, False, C_CRIMSON, 10.5)],
        [("• Noisy Argmax: Hurts at n = 100; at n = 500 gains +0.70–0.73 pp avg, yet picks a worse model 28.3% (ε=1) / 26.7% (ε=2).", False, False, C_TEXT, 9.4)],
        [("• Worst-Case Hoeffding (Eq. 11): r = 32.9 pp (ε=1) → stuck on default 100%.", False, False, C_TEXT, 9.4)],
    ], space_after=3.5, line_spacing=1.15)

    # Card 2: Public Disagreement Formula + Proof
    add_rect(s8, 5.58, 2.28, 3.96, 1.34, fill=C_ICE, border=C_BORDER, border_pt=0.9, rounded=True)
    add_textbox(s8, 5.68, 2.33, 3.76, 0.22, "Proof: Public Disagreement Is Free (Eq. 12)",
                size=10.3, bold=True, color=C_NAVY, margin_lr=0.01, margin_tb=0.0)
    add_picture_fit(s8, EQS / "eq_s8_dk.png", 5.68, 2.57, 3.76, 0.46)
    add_textbox(s8, 5.68, 3.05, 3.76, 0.53,
                "Uses ONLY public validation texts (x, a, b), never private bits! On all (1 − Dₖ)n agreed pairs, paired difference is identically 0.",
                size=9.5, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.01, margin_tb=0.0, line_spacing=1.16)

    # Card 3: Tightened Bound Formula + Measured Gain
    add_rect(s8, 5.58, 3.70, 3.96, 1.46, fill=C_EMERALD_BG, border=C_EMERALD_BD, border_pt=0.9, rounded=True)
    add_textbox(s8, 5.68, 3.75, 3.76, 0.22, "Tightened Bound: 3.5–3.8× Gain (Eq. 13)",
                size=10.3, bold=True, color=C_EMERALD, margin_lr=0.01, margin_tb=0.0)
    add_picture_fit(s8, EQS / "eq_s8_paired.png", 5.68, 3.98, 3.76, 0.42)
    add_textbox(s8, 5.68, 4.41, 3.76, 0.71,
                "Conditioning Hoeffding on public predictions shrinks radius by √Dₖ.\nAcross 24 checkpoints, median Dₖ = 0.282 / 0.265 → 3.5–3.8× fewer samples (up to 10.0–15.6× at Ep-2)!",
                size=9.4, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.01, margin_tb=0.0, line_spacing=1.16, space_after=3)

    set_notes(s8, """P08 | 09:30-11:15 | 105 s | [CORE - SELECTION PROOF] | Speaker: Wenjuan ZHANG (Part 3: 09:30-14:10)
SPOKEN SCRIPT (ENGLISH)
Thank you, Quanjun. Since backward correction peaks at Epoch 1, can the server automatically pick the best checkpoint from our 9 candidates using only 500 noisy validation labels?
As shown in the top plot, noisy argmax is risky: at n equals 100 it hurts accuracy; at n equals 500, it gains +0.70 to +0.73 points on average, but still selects a worse policy than default 28.3% (epsilon 1) and 26.7% (epsilon 2) of the time! Meanwhile, a standard worst-case Hoeffding bound needs a 32.9-point confidence radius at epsilon 1, retaining the default 100% of the time.
How do we fix this? Because validation prompts and responses are public, the server measures candidate-default disagreement D_k at zero privacy cost. On the remaining 1 minus D_k fraction of agreed pairs, the accuracy difference is identically zero regardless of noisy labels! Conditioning Hoeffding's inequality on those public predictions shrinks the radius by square root of D_k. Across our 24 actual candidate-default pairs, median D_k is 0.282 (epsilon 1) and 0.265 (epsilon 2)—delivering 3.5 to 3.8 times median sample reduction, and up to 10.0 to 15.6 times for Epoch-2 lambda-0 models!""")

    # =========================================================================
    # SLIDE 9: PRACTICAL DEPLOYMENT GUIDELINES & EXPLORATORY Z^2 PILOT
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9,
               "Deployment Rules & Exploratory z² Brake Pilot",
               "Engineering guidelines for real systems plus causal validation of our flip-invariant z² brake (Extension A).",
               "Slide 9 / 10", "APPLICATION (15 PTS)  •  WENJUAN")

    add_section_header(s9, 0.46, 0.90, 4.32, "3 Deployment Rules for Real Systems", dot_color=C_NAVY, size=11.5)
    g_cards = [
        ("1. Default to Bounded Losses", C_EMERALD_BG, C_EMERALD_BD, C_EMERALD,
         "For small static RR datasets (educational assistants, crowd ranking), use ordinary RR-DPO or bounded Forward correction—zero extra tuning."),
        ("2. Never Trust Ranking Accuracy Alone", C_CRIMSON_BG, C_CRIMSON_BD, C_CRIMSON,
         "A model can score 53–58% on pairs while emitting 95% spaces or word loops. Always run token-length and n-gram repetition audits."),
        ("3. Put Brakes on Backward Correction", C_ICE, C_BORDER, C_NAVY,
         "Capture Epoch-1 debiasing without Epoch-3 collapse via strict early stopping or explicit margin regularization."),
    ]
    yg = 1.20
    for hdr, bg, bd, fg, txt in g_cards:
        add_rect(s9, 0.46, yg, 4.32, 1.22, fill=bg, border=bd, border_pt=0.9, rounded=True)
        tb = add_textbox(s9, 0.56, yg + 0.06, 4.12, 1.10, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
        add_rich_paragraphs(tb, [
            [(hdr, True, False, fg, 11.2)],
            [(txt, False, False, C_TEXT, 10.3)],
        ], space_after=5, line_spacing=1.20)
        yg += 1.32

    # Right Column: Exploratory Causal Pilot (Extension A) + LaTeX Equation
    add_section_header(s9, 4.98, 0.90, 4.56, "Exploratory Pilot: Quadratic Margin Brake (Ext. A)", dot_color=C_BRONZE, size=11.3)
    add_rect(s9, 4.98, 1.16, 4.56, 0.36, fill=C_ICE_LIGHT, border=C_BORDER, border_pt=0.7, rounded=True)
    add_picture_fit(s9, EQS / "eq_s9_pilot.png", 5.04, 1.18, 4.44, 0.32)

    t9_sh = s9.shapes.add_table(5, 4, Inches(4.98), Inches(1.58), Inches(4.56), Inches(1.38))
    t9 = t9_sh.table
    for ci, w in enumerate([1.96, 0.84, 0.88, 0.88]):
        t9.columns[ci].width = Inches(w)
    for ci, h in enumerate(["Model (ε=1, Seed 42, Ep 3)", "Val Acc", "|Margin|", "4-gram"]):
        style_table_cell(t9.cell(0, ci), h, size=8.2, bold=True, color=C_WHITE, fill=C_NAVY,
                         align=(PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER))
    t9_rows = [
        ("RR-DPO (λ=0)", "58.4%", "2.34", "0.007", C_ICE_LIGHT, C_TEXT, False),
        ("Full rDPO (no brake)", "58.0%", "96.11", "0.792", C_CRIMSON_BG, C_CRIMSON, True),
        ("Ext. A: rDPO + 0.2 z²/2", "63.6%", "0.74", "0.006", C_EMERALD_BG, C_EMERALD, True),
        ("Control: RR-DPO + 0.2 z²/2", "55.0%", "0.37", "0.008", C_SAND, C_BRONZE, True),
    ]
    for ri, (m, va, mg, fg4, bg, col, bld) in enumerate(t9_rows, 1):
        for ci, val in enumerate([m, va, mg, fg4]):
            style_table_cell(t9.cell(ri, ci), val, size=8.3, bold=(bld and ci in (0, 1, 2)),
                             color=(col if (bld and ci in (0, 1, 2, 3)) else C_TEXT),
                             fill=bg, align=(PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER))

    # Real Val Prompt #0 Recovery Card
    add_rect(s9, 4.98, 3.02, 4.56, 1.24, fill=C_EMERALD_BG, border=C_EMERALD_BD, border_pt=0.9, rounded=True)
    tb9_rec = add_textbox(s9, 5.08, 3.05, 4.36, 1.18, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb9_rec, [
        [("Real Val Prompt #0 (\"Does a whetstone require cleaning?\")", True, False, C_NAVY, 9.8)],
        [("• Full rDPO (no brake): ", True, False, C_CRIMSON, 9.0),
         ("\"It as as as as as as as as as as...\" (82% cap)", False, True, C_TEXT, 9.0)],
        [("• Ext. A (γ=0.2 brake): ", True, False, C_EMERALD, 9.0),
         ("\"Yes, a whetstone does require regular cleaning to maintain its effectiveness and prevent rusting...\" (11% cap)", False, True, C_TEXT, 9.0)],
    ], space_after=3.5, line_spacing=1.16)

    # Rigorous Scope & Next Steps Card
    add_rect(s9, 4.98, 4.32, 4.56, 0.85, fill=C_SAND, border=C_BRONZE, border_pt=0.9, rounded=True)
    tb9_sc = add_textbox(s9, 5.08, 4.35, 4.36, 0.79, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb9_sc, [
        [("Disciplined Scope & Next Steps (Causal Control Proof)", True, False, C_BRONZE, 9.6)],
        [("Adding z² to RR-DPO drops accuracy to 55.0%, proving mechanism specificity. Single-seed val pilot (Ep-1 rDPO=64.6%); next: multi-seed test, LR×(1−2ρ), >1.5B LLMs & user-level DP.", False, False, C_TEXT, 8.8)],
    ], space_after=3, line_spacing=1.16)

    set_notes(s9, """P09 | 11:15-12:55 | 100 s | [CORE - 15-PT APPLICATION + PILOT] | Speaker: Wenjuan ZHANG
SPOKEN SCRIPT (ENGLISH)
Turning our findings into practical deployment rules on the left: default to bounded objectives on small static RR datasets; always audit token length and repetition alongside ranking accuracy; and if you use backward correction, apply early stopping or margin brakes.
On the right is our exploratory causal pilot—Extension A, also in Table V of our report—testing a flip-invariant z-squared brake on full rDPO. At gamma 0.2, Epoch-3 validation accuracy jumps from 58.0% to 63.6% (+5.2 points vs. RR-DPO), mean absolute margin drops from 96.11 down to 0.74, and 4-gram repetition drops from 0.792 to 0.006—turning the whetstone loop "It as as as..." back into a coherent cleaning guide! Meanwhile, adding the identical z-squared term to RR-DPO drops it to 55.0%, confirming mechanism-specific drift cancellation. Strictly speaking, this is a single-seed validation pilot without test-set reuse (and Epoch-1 rDPO hit 64.6%), so multi-seed test validation is immediate future work.""")

    # =========================================================================
    # SLIDE 10: SUMMARY, MEMBER CONTRIBUTIONS & TRANSPARENCY
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10,
               "Summary, Member Contributions & References",
               "Key takeaways aligned with AIAA 5033 rubric, team contributions, and transparent AI-assistance disclosure.",
               "Slide 10 / 10", "SUMMARY  •  WENJUAN")

    takeaways = [
        ("1. DP Concept & Scope", C_ICE, C_NAVY,
         "Client-side Binary RR protects sensitive 1-bit clicks (exp(ε) bound) with 0 post-processing ε across multi-epoch training & selection."),
        ("2. Proof & Empirical Gap", C_CRIMSON_BG, C_CRIMSON,
         "Backward rDPO trails RR-DPO (55.2%/58.9% vs. 57.1%/61.9%) because −0.582 static drift blows up margins (88.92) & collapses text."),
        ("3. Practical Selection Fix", C_EMERALD_BG, C_EMERALD,
         "Noisy argmax risks worse checkpoints 27–28% of the time; public disagreement Dₖ shrinks Hoeffding radius by √Dₖ (3.5–3.8× fewer samples)."),
    ]
    xt = 0.46
    for hdr, bg, col, txt in takeaways:
        add_rect(s10, xt, 0.92, 2.90, 1.32, fill=bg, border=C_BORDER, border_pt=0.8, rounded=True)
        add_rect(s10, xt, 0.92, 2.90, 0.05, fill=col)
        tb = add_textbox(s10, xt + 0.10, 1.00, 2.70, 1.20, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
        add_rich_paragraphs(tb, [
            [(hdr, True, False, col, 11.1)],
            [(txt, False, False, C_TEXT, 10.0)],
        ], space_after=4, line_spacing=1.18)
        xt += 3.09

    add_rect(s10, 0.46, 2.36, 4.44, 2.80, fill=C_ICE_LIGHT, border=C_BORDER, border_pt=0.8, rounded=True)
    add_section_header(s10, 0.58, 2.44, 4.20, "Member Contributions & AI Disclosure", dot_color=C_NAVY, size=11.5)
    tb10_l = add_textbox(s10, 0.58, 2.74, 4.20, 2.34, margin_lr=0.02, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb10_l, [
        [("• Xiaoteng CHEN: ", True, False, C_NAVY, 10.1),
         ("Experiment planning & theoretical formulation (Eqs. 1–13).", False, False, C_TEXT, 10.0)],
        [("• Quanjun LI: ", True, False, C_NAVY, 10.1),
         ("Pipeline implementation, 25 unit tests, & 22.65 NPU-hr execution.", False, False, C_TEXT, 10.0)],
        [("• Wenjuan ZHANG: ", True, False, C_NAVY, 10.1),
         ("Statistical analysis, bootstrap CIs, & presentation design.", False, False, C_TEXT, 10.0)],
        [("AI Disclosure & Rigor (Course Policy): ", True, False, C_BRONZE, 9.8),
         ("OpenAI Codex assisted with scaffolding & drafting. Authors derived all proofs, checked 210 algebraic points (err ≤ 2.28×10⁻¹³), audited all 8 primary PDFs, and verified all 25+4 runs.", False, False, C_MUTED, 9.2)],
    ], space_after=7, line_spacing=1.20)

    add_rect(s10, 5.10, 2.36, 4.44, 2.80, fill=C_WHITE, border=C_BORDER, border_pt=0.8, rounded=True)
    add_section_header(s10, 5.22, 2.44, 4.20, "Core References", dot_color=C_BRONZE, size=11.5)
    tb10_r = add_textbox(s10, 5.22, 2.74, 4.20, 2.34, margin_lr=0.02, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tb10_r, [
        [("[1] ", True, False, C_NAVY, 9.4), ("C. Dwork & A. Roth, Foundations and Trends in TCS, 2014.", False, False, C_TEXT, 9.4)],
        [("[2] ", True, False, C_NAVY, 9.4), ("R. Rafailov et al., \"Direct Preference Optimization,\" NeurIPS, 2023.", False, False, C_TEXT, 9.4)],
        [("[3] ", True, False, C_NAVY, 9.4), ("S. Ray Chowdhury et al., \"Provably Robust DPO,\" ICML, 2024.", False, False, C_TEXT, 9.4)],
        [("[4] ", True, False, C_NAVY, 9.4), ("M. Abadi et al., \"Deep Learning with Differential Privacy,\" ACM CCS, 2016.", False, False, C_TEXT, 9.4)],
        [("[5–6] ", True, False, C_NAVY, 9.4), ("Jiang et al. (PrivDPO, 2026); Gao & Yang (DPPrefSyn, ICML 2026).", False, False, C_TEXT, 9.4)],
        [("[7–9] ", True, False, C_NAVY, 9.4), ("Patrini et al. (CVPR'17); Chowdhury et al. (AISTATS'24); Zhou et al. (ICML'25).", False, False, C_TEXT, 9.4)],
    ], space_after=6.5, line_spacing=1.20)

    set_notes(s10, """P10 | 12:55-14:10 | 75 s | [CORE] | Speaker: Wenjuan ZHANG
SPOKEN SCRIPT (ENGLISH)
To summarize our project: First, client-side Randomized Response provides pure epsilon-DP for sensitive 1-bit clicks with zero extra post-processing loss. Second, across 25 NPU runs we proved and verified why static linear drift drives margin explosion and text collapse under backward rDPO, while bounded RR-DPO and forward correction stay stable. Third, our paired Hoeffding tightening uses public validation predictions to cut sample requirements 3.5 to 3.8 times at zero privacy cost.
In our report and code archive, we fully document each member's contributions, verify 210 algebraic points to 2.28e-13 precision, and disclose AI-tool assistance under the course's Three-Always policy. Thank you—we now welcome your questions!""")

    # =========================================================================
    # BACKUP B1 (SLIDE 11): CONNECTING DP TO AIAA 5033 CRYPTOGRAPHY & MPC
    # =========================================================================
    b1 = prs.slides.add_slide(blank)
    add_chrome(b1,
               "Backup B1: DP vs. AIAA 5033 Cryptography & MPC",
               "How client-side Local Label-DP complements encryption (Lectures 2–6) and multi-party computation (Lecture 7).",
               "Backup B1", "BACKUP  •  COURSE LINK")

    tb1_sh = b1.shapes.add_table(5, 4, Inches(0.46), Inches(0.96), Inches(9.08), Inches(3.22))
    tb1_t = tb1_sh.table
    for ci, w in enumerate([1.85, 2.35, 2.58, 2.30]):
        tb1_t.columns[ci].width = Inches(w)
    for ci, h in enumerate(["Course Tool / Paradigm", "What It Protects", "Threat Model & Mechanism", "Relationship to Our Work"]):
        style_table_cell(tb1_t.cell(0, ci), h, size=9.6, bold=True, color=C_WHITE, fill=C_NAVY)

    b1_rows = [
        ("Symmetric & Public-Key\nCrypto (Lectures 2–6)",
         "Data confidentiality & integrity in transit or storage",
         "IND-CPA / IND-CCA / MAC / RSA; blocks eavesdroppers & tampering",
         "Secures communication channel, NOT statistical leakage from trained model outputs"),
        ("Multi-Party Computation\n(Lecture 7: OT & Garbled)",
         "Intermediate inputs during joint computation",
         "Semi-honest / simulation security; computes f(x, y) without revealing inputs",
         "Does NOT hide what f(x, y) itself reveals about a user's preference bit"),
        ("Central DP-SGD\n(Course Project Ref. [4])",
         "Full training records under a trusted curator",
         "Per-sample gradient clipping + Gaussian noise; composition cost per step",
         "High utility cost when texts are already public; requires trusted central server"),
        ("Client-Side Local Label-DP\n(Our Project, Topic 1-8)",
         "Sensitive binary preference bit y at collection",
         "Client-side Binary RR (ε-DP); server runs pure post-processing",
         "Complements TLS/MPC: protects output-level inference with 0 post-processing ε"),
    ]
    for ri, rd in enumerate(b1_rows, 1):
        bg = C_SAND if ri == 4 else (C_ICE_LIGHT if ri % 2 == 1 else C_WHITE)
        for ci, val in enumerate(rd):
            style_table_cell(tb1_t.cell(ri, ci), val, size=9.2, bold=(ri == 4 and ci == 0),
                             color=(C_NAVY if ri == 4 and ci == 0 else C_TEXT), fill=bg)

    add_rect(b1, 0.46, 4.30, 9.08, 0.84, fill=C_EMERALD_BG, border=C_EMERALD_BD, border_pt=0.9, rounded=True)
    add_textbox(b1, 0.58, 4.35, 8.84, 0.74,
                "Synergy Takeaway: Cryptography & MPC secure how data is transmitted and computed; Differential Privacy secures what the published model is allowed to reveal about any single user's preference.",
                size=11.6, bold=True, color=C_EMERALD, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

    set_notes(b1, """BACKUP B1 | Q&A Reference | Speaker: Xiaoteng CHEN
SPOKEN SCRIPT (ENGLISH)
Use this slide when asked how Local Label-DP connects to Lectures 2-7 (symmetric/public-key encryption and MPC/garbled circuits).""")

    # =========================================================================
    # BACKUP B2 (SLIDE 12): FULL TABLES II & IV + BOOTSTRAP CIs + HYPERPARAMS
    # =========================================================================
    b2 = prs.slides.add_slide(blank)
    add_chrome(b2,
               "Backup B2: Full Tables, Bootstrap CIs & Hyperparameters",
               "Complete 25-run metrics, 1,800 private selection outcomes, 2,000-resample 95% CIs, and exact LoRA configuration.",
               "Backup B2", "BACKUP  •  FULL DATA")

    add_section_header(b2, 0.46, 0.90, 4.55, "Table II: Final-Epoch Accuracy (%)", dot_color=C_NAVY, size=11.5)
    t2_sh = b2.shapes.add_table(10, 4, Inches(0.46), Inches(1.18), Inches(4.55), Inches(2.90))
    t2 = t2_sh.table
    for ci, w in enumerate([0.42, 1.53, 1.30, 1.30]):
        t2.columns[ci].width = Inches(w)
    for ci, h in enumerate(["ε", "Objective", "Validation (%)", "Test (%)"]):
        style_table_cell(t2.cell(0, ci), h, size=8.8, bold=True, color=C_WHITE, fill=C_NAVY,
                         align=(PP_ALIGN.CENTER if ci != 1 else PP_ALIGN.LEFT))
    t2_rows = [
        ("–", "Clean DPO (1 run)", "69.40", "63.70"),
        ("1", "RR-DPO (λ=0)", "59.13 ± 0.70", "57.07 ± 2.45"),
        ("1", "Partial (λ=0.5)", "54.67 ± 1.30", "53.30 ± 0.89"),
        ("1", "Full (λ=1)", "57.67 ± 2.32", "55.23 ± 1.25"),
        ("2", "RR-DPO (λ=0)", "64.07 ± 1.22", "61.87 ± 1.23"),
        ("2", "Partial (λ=0.5)", "60.93 ± 1.45", "56.93 ± 1.18"),
        ("2", "Full (λ=1)", "62.67 ± 3.32", "58.93 ± 0.51"),
        ("1", "Forward (ext.)", "57.73 ± 2.32", "57.03 ± 2.11"),
        ("2", "Forward (ext.)", "64.60 ± 2.51", "61.47 ± 1.39"),
    ]
    for ri, rd in enumerate(t2_rows, 1):
        bg = C_ICE_LIGHT if ri % 2 == 1 else C_WHITE
        for ci, val in enumerate(rd):
            style_table_cell(t2.cell(ri, ci), val, size=8.6, bold=(ri in (1, 2, 5, 8, 9) and ci == 3),
                             color=C_TEXT, fill=bg, align=(PP_ALIGN.CENTER if ci != 1 else PP_ALIGN.LEFT))

    add_section_header(b2, 5.20, 0.90, 4.34, "Table IV: Private Selection (20 Repeats)", dot_color=C_BRONZE, size=11.5)
    t4_sh = b2.shapes.add_table(7, 5, Inches(5.20), Inches(1.18), Inches(4.34), Inches(2.04))
    t4 = t4_sh.table
    for ci, w in enumerate([0.48, 0.66, 1.08, 1.06, 1.06]):
        t4.columns[ci].width = Inches(w)
    for ci, h in enumerate(["ε", "n", "Argmax (%)", "Worse (%)", "Default (%)"]):
        style_table_cell(t4.cell(0, ci), h, size=8.8, bold=True, color=C_WHITE, fill=C_NAVY, align=PP_ALIGN.CENTER)
    t4_rows = [
        ("1", "100", "56.48", "48.3", "57.07"),
        ("1", "250", "57.07", "41.7", "57.07"),
        ("1", "500", "57.80", "28.3", "57.07"),
        ("2", "100", "61.51", "46.7", "61.87"),
        ("2", "250", "61.70", "35.0", "61.87"),
        ("2", "500", "62.56", "26.7", "61.87"),
    ]
    for ri, rd in enumerate(t4_rows, 1):
        bg = C_ICE_LIGHT if ri % 2 == 1 else C_WHITE
        for ci, val in enumerate(rd):
            style_table_cell(t4.cell(ri, ci), val, size=8.6, color=C_TEXT, fill=bg, align=PP_ALIGN.CENTER)

    add_rect(b2, 5.20, 3.34, 4.34, 1.82, fill=C_SAND, border=C_BRONZE, border_pt=0.8, rounded=True)
    tbb2_ci = add_textbox(b2, 5.30, 3.38, 4.14, 1.74, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tbb2_ci, [
        [("Paired Bootstrap 95% CIs & Verification:", True, False, C_NAVY, 9.8)],
        [("• Baseline: ε=1 seed 43 +1.4 pp [−1.90, 4.70]; ε=2 seed 42 Partial −6.0 pp [−9.1, −3.0], Full −2.7 pp [−5.9, 0.5].", False, False, C_TEXT, 9.1)],
        [("• Ext. A Val (γ=0.2): +5.2 pp [0.2, 10.2] vs. RR-DPO; +8.6 pp [4.0, 13.2] vs. RR-DPO+γ control (500 val pairs, 1 seed).", False, False, C_EMERALD, 9.1)],
        [("• Checks: 210-pt algebra err ≤ 2.28×10⁻¹³; Hoeffding radii 0.3287 / 0.1994; PyTorch 2.6, LoRA r=16, α=32, β=0.1.", False, False, C_MUTED, 8.9)],
    ], space_after=4.5, line_spacing=1.18)

    add_rect(b2, 0.46, 4.18, 4.55, 0.98, fill=C_ICE_LIGHT, border=C_BORDER, border_pt=0.8, rounded=True)
    tbb2_sw = add_textbox(b2, 0.56, 4.22, 4.35, 0.90, margin_lr=0.02, margin_tb=0.0, valign=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(tbb2_sw, [
        [("Preliminary Regime Sweep (ε ∈ {0.5, 1, 2, 4}): ", True, False, C_NAVY, 9.7),
         ("ε = 0.5 caused 37.75% flips (near-random utility) and ε = 4 caused only 1.80% flips (negligible noise), isolating ε ∈ {1, 2} as the critical regime.", False, False, C_TEXT, 9.7)],
    ], space_after=0, line_spacing=1.22)

    set_notes(b2, """BACKUP B2 | Q&A Reference | Speaker: Quanjun LI / Wenjuan ZHANG
SPOKEN SCRIPT (ENGLISH)
Use this slide for exact validation/test means, Table IV noisy argmax results, paired bootstrap 95% CIs, or LoRA hyperparameters.""")

    prs.save(str(OUT_PPTX))
    print(f"Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024:.1f} KB, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck()
