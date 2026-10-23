from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether)
import sys

OUT = sys.argv[1]

body = ParagraphStyle("body", fontName="Times-Roman", fontSize=10, leading=12,
                      alignment=TA_JUSTIFY, spaceAfter=3)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=12, bulletIndent=2,
                        spaceAfter=1)
h1 = ParagraphStyle("h1", fontName="Times-Bold", fontSize=11, leading=13,
                    spaceBefore=5, spaceAfter=2)
title = ParagraphStyle("title", fontName="Times-Bold", fontSize=14, leading=17,
                       alignment=TA_CENTER, spaceAfter=3)
sub = ParagraphStyle("sub", fontName="Times-Roman", fontSize=10, leading=12,
                     alignment=TA_CENTER, spaceAfter=1)
cell = ParagraphStyle("cell", fontName="Times-Roman", fontSize=8.5, leading=10)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Times-Bold")
ref = ParagraphStyle("ref", parent=body, fontSize=9, leading=10.5,
                     leftIndent=14, firstLineIndent=-14, spaceAfter=1)

S = []
P = lambda t, s=body: S.append(Paragraph(t, s))
B = lambda t: S.append(Paragraph(t, bullet, bulletText="•"))
H = lambda t: S.append(Paragraph(t, h1))


def table(rows, widths, header=True):
    data = [[Paragraph(c, cellb if (header and i == 0) else cell) for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, hAlign="CENTER")
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.black),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 1.5),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
          ("LEFTPADDING", (0, 0), (-1, -1), 3),
          ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6")))
    t.setStyle(TableStyle(st))
    return t


# ---------------------------------------------------------------- header
P("How Much Prediction Does an In-Order RISC-V Core Need? "
  "Decomposing Rocket's Branch Predictor and Adding a Tournament Predictor",
  title)
P("ECE 462/562 Project Proposal &mdash; Fall 2026", sub)
P("Group members: [Member 1], [Member 2], [Member 3], [Member 4 (optional)], "
  "[Member 5 (optional)]", sub)
S.append(Spacer(1, 4))

# ---------------------------------------------------------------- 1
H("1. Topic and Research Question")
P("We will study branch prediction on the course's in-order, 5-stage Rocket "
  "core. The course <i>BaselineConfig</i> has no branch prediction at all "
  "(<i>btb = None</i>): there is no branch target buffer (BTB), branch "
  "history table (BHT), or return-address stack (RAS). Every taken branch or "
  "jump costs a front-end bubble. We will add these structures back one at a "
  "time, sweep their parameters, and implement a new direction predictor in "
  "Rocket's front end.")
P("<b>Primary research question:</b> On a short-pipeline in-order RISC-V "
  "core, which predictor components (BTB, RAS, BHT) recover the most of the "
  "CPI lost to control hazards? Does a stronger direction predictor (a "
  "bimodal/gshare tournament predictor) justify its extra storage when the "
  "misprediction penalty is only a few cycles? Secondary questions: (i) What "
  "fraction of branch-related CPI comes from target versus direction "
  "mispredictions? (ii) At what table sizes do returns diminish for embedded "
  "and image-processing workloads? (iii) For branches that depend on input "
  "data, which no predictor can learn, is software if-conversion a better "
  "remedy than hardware?")

# ---------------------------------------------------------------- 2
H("2. Motivation")
P("Most branch-prediction research targets deep out-of-order cores, where a "
  "misprediction flushes tens of instructions and large predictors such as "
  "TAGE or perceptron predictors pay off. Embedded in-order cores like Rocket "
  "have tight area and power budgets and a short misprediction penalty, so it "
  "is unclear how much predictor they need. Our Quiz 3 measurements of the "
  "course ISP benchmark on <i>BaselineConfig</i> (Table I) show that the "
  "answer depends on the workload. In <i>gain</i>, about two target "
  "mispredictions occur per pixel, from the call to and return from the "
  "non-inlined <i>clamp8()</i>. A BTB and RAS should remove these. In "
  "<i>detect</i>, half of the 65,568 branches are direction mispredictions "
  "caused by data-dependent threshold tests. In <i>vfilter</i>, D$ misses "
  "dominate, so Amdahl's Law caps any gain from prediction. This variation "
  "makes the core a good platform for asking where prediction actually pays "
  "off.")
S.append(Spacer(1, 2))
S.append(Paragraph("TABLE I. BaselineConfig (no prediction) per-phase "
                   "counters for isp_bench, from Quiz 3", ParagraphStyle(
                       "cap", parent=sub, fontSize=8.5, spaceAfter=2)))
S.append(table([
    ["Phase", "Cycles", "Instret", "CPI", "Branches", "bp_dir_ms",
     "bp_tgt_ms", "D$ miss"],
    ["gain", "233,847", "57,295", "4.08", "12,258", "4,126", "8,194", "8"],
    ["vfilter", "516,582", "139,795", "3.70", "7,938", "15,160", "3",
     "15,333"],
    ["downscale", "450,608", "106,002", "4.25", "11,298", "7,913", "2",
     "580"],
    ["bgmodel", "127,865", "44,372", "2.88", "5,128", "4,342", "2", "4,627"],
    ["detect", "593,820", "426,156", "1.39", "65,568", "32,772", "34", "33"],
], [0.85 * inch, 0.7 * inch, 0.7 * inch, 0.45 * inch, 0.7 * inch,
    0.75 * inch, 0.75 * inch, 0.65 * inch]))
S.append(Spacer(1, 3))

# ---------------------------------------------------------------- 3
H("3. Related Work")
P("Smith [1] introduced dynamic bimodal prediction with saturating counters. "
  "Yeh and Patt [2] proposed two-level adaptive prediction, which uses branch "
  "history to capture correlated behavior. McFarling [3] introduced gshare "
  "and the combining (tournament) predictor, which uses a chooser table to "
  "select between a local/bimodal component and a global-history component; "
  "this is the design we will implement. Jim&eacute;nez and Lin [4] and "
  "Seznec and Michaud [5] (TAGE) represent the state of the art for large, "
  "high-performance predictors. Unlike these works, which evaluate "
  "predictors mostly in trace-driven simulation of deep pipelines, we "
  "evaluate cycle-accurately in synthesizable RTL (Rocket/Chipyard [6], [7]) "
  "on a short in-order pipeline, under small storage budgets.")

# ---------------------------------------------------------------- 4
H("4. Baseline and Proposed Modification")
P("<b>Baseline:</b> <i>BaselineConfig</i> "
  "(course/configs/CourseRocketConfig.scala). It is a single-core Rocket "
  "with no BTB/BHT/RAS, no FPU, the slowest multiplier/divider, 4 KiB "
  "direct-mapped L1 I$ and D$, a blocking D$, no L2, and 8 hardware "
  "performance counters. All non-predictor parameters stay fixed, so "
  "differences can be attributed to the predictor alone.")
B("<b>Modification A (configuration study):</b> new Scala configs under "
  "student-work/project/ that re-enable Rocket's <i>BTBParams</i> "
  "incrementally (BTB only; BTB+RAS; BTB+RAS+BHT) and sweep BTB entries, RAS "
  "depth, BHT entries, counter width, and global-history length.")
B("<b>Modification B (new hardware):</b> a <i>tournament direction "
  "predictor</i> (bimodal table + gshare table + 2-bit chooser) added to "
  "rocket-chip's BTB.scala and selected by a new configuration parameter. It "
  "will be packaged as a rocket-chip patch plus config, in the same style as "
  "the course clamp8 extension. It will be compared against Rocket's "
  "built-in gshare-style BHT at <i>equal storage budgets</i>.")

# ---------------------------------------------------------------- 5
H("5. Proposed Methodology")
B("<b>Workloads:</b> the course isp_bench (5 phases, each measured "
  "separately) and the riscv-tests benchmarks shipped with the toolchain "
  "(qsort, median, towers, rsort, dhrystone, spmv, multiply, mm). Together "
  "they cover loop-dominated, recursive, sorting, and data-dependent control "
  "flow. CoreMark is optional.")
B("<b>Simulator and measurement:</b> Chipyard 1.14 Verilator RTL simulation "
  "(cycle-accurate). Counters are read with the course mcycle/minstret "
  "harness and hpm.h, which separates direction mispredictions (BHT) from "
  "target mispredictions (BTB/RAS).")
B("<b>Metrics:</b> cycles, CPI, and speedup vs. BaselineConfig; direction "
  "and target MPKI; misprediction rate; estimated control-hazard cycles; and "
  "predictor storage in bits as an area proxy.")
B("<b>Experiments:</b> (E1) component ablation: none, BTB, BTB+RAS, "
  "BTB+RAS+BHT. (E2) size and parameter sweeps of BTB, RAS, BHT entries, "
  "counter bits, and history bits. (E3) Rocket BHT vs. our tournament "
  "predictor at matched storage (e.g., 1, 2, and 4 Kbit). (E4, graduate "
  "extension) branchless (if-converted) versions of the data-dependent "
  "compares in detect/bgmodel, plus a re-run of key configurations with a "
  "larger, non-blocking D$ and fast multiplier, to show how other "
  "bottlenecks change the value of prediction.")
B("<b>Feasibility:</b> each Verilator build is slow, so we budget about "
  "12&ndash;15 hardware configurations and script runs and CSV collection.")

# ---------------------------------------------------------------- 6
H("6. Expected Outcomes / Hypotheses")
B("<b>H1:</b> A BTB plus RAS removes almost all target mispredictions "
  "(e.g., the clamp8 call/return in gain), giving the largest single "
  "speedup in gain. vfilter will barely change because it is D$-bound.")
B("<b>H2:</b> Once a BTB exists, direction mispredictions dominate the "
  "remaining misprediction cost. Moving from 1-bit to 2-bit counters will "
  "noticeably reduce loop-exit mispredictions.")
B("<b>H3:</b> Because these kernels have few static branches, BTB and BHT "
  "benefits will saturate at small sizes (roughly 16&ndash;32 BTB entries, "
  "128&ndash;512 BHT entries).")
B("<b>H4:</b> The tournament predictor will reduce direction MPKI modestly, "
  "but its overall speedup will be smaller than the MPKI reduction suggests "
  "because Rocket's penalty is short. It will not fix detect's "
  "data-dependent branches, where if-conversion should beat every hardware "
  "predictor we evaluate.")

# ---------------------------------------------------------------- 7
H("7. Timeline and Responsibilities")
S.append(table([
    ["Dates", "Milestone", "Lead"],
    ["Oct 2", "Proposal and group members submitted", "All"],
    ["Oct 3 &ndash; 17", "Study Frontend.scala/BTB.scala; verify HPM event "
     "encodings; build run/CSV scripts; port riscv-tests workloads",
     "M1 (RTL), M2 (scripts), M3 (workloads)"],
    ["Oct 18 &ndash; 31", "E1 component ablation; begin E2 sweeps",
     "M2, M3"],
    ["Oct 18 &ndash; Nov 14", "Implement and verify tournament predictor "
     "(Modification B)", "M1 (+M4)"],
    ["Nov 1 &ndash; 21", "Complete E2; E3 iso-storage comparison", "All"],
    ["Nov 15 &ndash; 25", "E4 graduate extension (if-conversion, "
     "bottleneck interaction)", "M3 (+M5)"],
    ["Nov 22 &ndash; Dec 4", "Analysis, figures, IEEE-format final report",
     "All"],
    ["Dec 5 &ndash; 9", "Slides, rehearsal, presentation", "All"],
], [1.05 * inch, 4.15 * inch, 1.6 * inch]))

# ---------------------------------------------------------------- refs
H("References")
refs = [
    "J. E. Smith, \"A study of branch prediction strategies,\" in <i>Proc. "
    "8th Int. Symp. Computer Architecture (ISCA)</i>, 1981, pp. 135&ndash;148.",
    "T.-Y. Yeh and Y. N. Patt, \"Two-level adaptive training branch "
    "prediction,\" in <i>Proc. 24th Int. Symp. Microarchitecture "
    "(MICRO)</i>, 1991, pp. 51&ndash;61.",
    "S. McFarling, \"Combining branch predictors,\" Digital Western "
    "Research Laboratory, Tech. Note TN-36, Jun. 1993.",
    "D. A. Jim&eacute;nez and C. Lin, \"Dynamic branch prediction with "
    "perceptrons,\" in <i>Proc. 7th Int. Symp. High-Performance Computer "
    "Architecture (HPCA)</i>, 2001, pp. 197&ndash;206.",
    "A. Seznec and P. Michaud, \"A case for (partially) TAgged GEometric "
    "history length branch prediction,\" <i>J. Instruction-Level "
    "Parallelism</i>, vol. 8, 2006.",
    "K. Asanovic <i>et al.</i>, \"The Rocket Chip generator,\" EECS "
    "Dept., Univ. of California, Berkeley, Tech. Rep. UCB/EECS-2016-17, 2016.",
    "A. Amid <i>et al.</i>, \"Chipyard: Integrated design, simulation, and "
    "implementation framework for custom SoCs,\" <i>IEEE Micro</i>, vol. 40, "
    "no. 4, pp. 10&ndash;21, 2020.",
]
for i, r in enumerate(refs, 1):
    S.append(Paragraph(f"[{i}] {r}", ref))

doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.8 * inch,
                        rightMargin=0.8 * inch, topMargin=0.7 * inch,
                        bottomMargin=0.7 * inch,
                        title="Branch Prediction Project Proposal",
                        author="ECE 462/562 Project Group")
doc.build(S)
