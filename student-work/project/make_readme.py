"""Builds README_BranchPrediction.pdf.

Usage (on the host, from the repo root):
    python -m pip install reportlab
    python student-work/project/make_readme.py student-work/project/README_BranchPrediction.pdf
"""
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = sys.argv[1]

body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=12.5,
                      alignment=TA_JUSTIFY, spaceAfter=4)
bullet = ParagraphStyle("bullet", parent=body, alignment=0, leftIndent=14, bulletIndent=4,
                        spaceAfter=2)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13, leading=16,
                    spaceBefore=10, spaceAfter=4,
                    textColor=colors.HexColor("#1f3a5f"))
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5,
                    leading=13, spaceBefore=6, spaceAfter=3)
title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=17,
                       leading=21, alignment=TA_CENTER, spaceAfter=4)
sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=9.5, leading=12,
                     alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
code = ParagraphStyle("code", fontName="Courier", fontSize=8.3, leading=10.2,
                      leftIndent=6, rightIndent=6, spaceBefore=2, spaceAfter=6,
                      backColor=colors.HexColor("#f2f2f2"),
                      borderColor=colors.HexColor("#cccccc"), borderWidth=0.5,
                      borderPadding=5)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=10.5)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
note = ParagraphStyle("note", parent=body, backColor=colors.HexColor("#fff6dd"),
                      borderColor=colors.HexColor("#e0b84c"), borderWidth=0.6,
                      borderPadding=5, spaceBefore=4, spaceAfter=8)

S = []
P = lambda t, s=body: S.append(Paragraph(t, s))
B = lambda t: S.append(Paragraph(t, bullet, bulletText="\u2022"))
H = lambda t: S.append(Paragraph(t, h1))
H2 = lambda t: S.append(Paragraph(t, h2))
C = lambda t: S.append(Preformatted(t.strip("\n"), code))
N = lambda t: S.append(Paragraph(t, note))


def T(rows, widths):
    data = [[Paragraph(c, cellb if i == 0 else cell) for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6ecf3")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    S.append(t)
    S.append(Spacer(1, 6))


# ===================================================================== title
P("Branch Prediction Project: README", title)
P("ECE 462/562 Fall 2026 &middot; ua-chipyard &middot; student-work/project/",
  sub)
S.append(Spacer(1, 10))

# ===================================================================== 1
H("1. What this is")
P("This README explains how our branch prediction project was set up on top "
  "of the course Chipyard environment (the <b>ua-chipyard</b> repository). "
  "It lists every file that was added, why it was added, and every command "
  "needed to build the processors, run the benchmark, and collect results. "
  "It covers four steps:")
B("<b>Step 1:</b> Read the project handout (project.pdf) and analyze the "
  "course baseline processor.")
B("<b>Step 2:</b> Write the 2-page project proposal "
  "(Project_Proposal.pdf).")
B("<b>Step 3:</b> Confirm what the course processor configurations "
  "contain.")
B("<b>Step 4:</b> Write the Chipyard configurations that add branch "
  "prediction to <i>BaselineConfig</i> (BranchPredConfigs.scala).")

# ===================================================================== 2
H("2. Files added to the repository")
P("All project files live in <b>student-work/project/</b>. Nothing in "
  "<i>course/</i> was modified; the course rules forbid editing instructor "
  "files.")
T([
    ["File", "Purpose"],
    ["Project_Proposal.pdf", "2-page project proposal for D2L (due Oct 2, "
     "11:59 pm)."],
    ["make_proposal.py", "Python script that generates Project_Proposal.pdf. "
     "Edit it (e.g., to fill in group member names) and re-run it."],
    ["BranchPredConfigs.scala", "Chipyard configurations: BaselineConfig plus "
     "a branch predictor (BTB / RAS / BHT)."],
    ["README_BranchPrediction.pdf", "This document."],
    ["make_readme.py", "Python script that generates this README."],
], [1.9 * inch, 4.9 * inch])

# ===================================================================== 3
H("3. Step 1: Understanding the baseline")
P("The course gives two processor configurations, both defined in "
  "<i>course/configs/CourseRocketConfig.scala</i>:")
T([
    ["Configuration", "Cores", "Branch prediction", "Other features"],
    ["BaselineConfig", "1 Rocket (in-order, 5-stage)",
     "<b>None</b> (btb = None): no BTB, no BHT, no RAS",
     "No FPU, slowest multiply/divide, 4 KiB direct-mapped L1 I$ and D$, "
     "blocking D$, no L2, 8 performance counters"],
    ["CourseRocketConfig", "1 Rocket", "Yes (Rocket defaults)",
     "Stock Chipyard RocketConfig: FPU, fast multiplier, larger caches, L2"],
], [1.35 * inch, 1.35 * inch, 1.7 * inch, 2.4 * inch])
P("<b>Why not just compare against CourseRocketConfig?</b> It differs from "
  "BaselineConfig in many ways besides branch prediction (FPU, multiplier, "
  "caches, L2). A speedup measured between those two could not be "
  "attributed to the predictor. So every project configuration is "
  "<b>BaselineConfig with only the predictor changed</b>.")
P("The Quiz 3 run (student-work/quiz3_isp_results.txt) confirms there is no "
  "predictor in BaselineConfig:")
B("<b>gain</b>: bp_tgt_ms = 8,194, about 2 per pixel. Each call to and "
  "return from the non-inlined clamp8() misses, because there is no BTB or "
  "RAS.")
B("<b>detect</b>: bp_dir_ms = 32,772, about half of its 65,568 branches. "
  "With no direction predictor, every taken branch is a misprediction.")

# ===================================================================== 4
H("4. Step 2: The project proposal")
P("The proposal (Project_Proposal.pdf) follows every required section of the "
  "handout: topic and research question, motivation, related work (5 "
  "papers), baseline and proposed modification, methodology, hypotheses, "
  "timeline and responsibilities, and references. In short:")
B("<b>Research question:</b> on a short-pipeline in-order core, which "
  "predictor components (BTB, RAS, BHT) recover the most lost CPI, and is a "
  "stronger direction predictor (tournament) worth its storage?")
B("<b>Modification A:</b> configuration study with Rocket's built-in "
  "predictor (this README, Section 6).")
B("<b>Modification B:</b> implement a tournament predictor (bimodal + "
  "gshare + chooser) in rocket-chip's BTB.scala, compared at equal storage.")
B("<b>Graduate extension:</b> software if-conversion of data-dependent "
  "branches, and interaction with other bottlenecks (D$, multiplier).")
H2("Regenerating the proposal (on your Windows host, not in Docker)")
P("Before submitting, replace the [Member 1] to [Member 5] placeholders in "
  "make_proposal.py, then run:")
C("""
cd C:\\Users\\jeane\\ua-chipyard
python -m pip install reportlab pypdf
python student-work/project/make_proposal.py student-work/project/Project_Proposal.pdf
""")

# ===================================================================== 5
H("5. Step 3: How Rocket's branch predictor is configured")
P("In Rocket, all three prediction structures are controlled by <b>one</b> "
  "tile parameter, <i>btb</i>. Setting it to <i>None</i> (as BaselineConfig "
  "does) removes all three. Setting it to <i>Some(BTBParams(...))</i> turns "
  "them back on:")
C("""
BTBParams(
  nEntries   = 28,              // BTB entries (predicts branch/jump targets)
  nMatchBits = 14,              // tag bits per BTB entry
  nPages     = 6,               // page-number sharing table
  nRAS       = 6,               // return-address stack depth
  bhtParams  = Some(BHTParams(  // direction predictor (gshare-style)
    nEntries      = 512,        //   number of counters
    counterLength = 1,          //   bits per saturating counter
    historyLength = 8,          //   global history length
    historyBits   = 3)))        //   history bits hashed into the index
""")
N("<b>Check first:</b> the default values above were written from memory. "
  "Confirm them in the container before relying on them (Section 7, "
  "step 3).")

# ===================================================================== 6
H("6. Step 4: The configuration file (BranchPredConfigs.scala)")
P("The file defines one reusable config fragment and five configurations.")
H2("6.1 The fragment: WithProjBranchPredictor")
C("""
class WithProjBranchPredictor(btb: BTBParams) extends Config((site, here, up) => {
  case TilesLocated(InSubsystem) => up(TilesLocated(InSubsystem), site) map {
    case tp: RocketTileAttachParams =>
      tp.copy(tileParams = tp.tileParams.copy(btb = Some(btb)))
    case other => other
  }
})
""")
P("It takes the list of Rocket tiles that the configs to its right have "
  "already built, and copies each tile with <i>btb = Some(btb)</i>. "
  "Everything else in the tile (caches, MulDiv, FPU) stays the same. In "
  "Chipyard, a fragment on the <b>left</b> of <i>++</i> overrides the "
  "configs on its right. That is why the fragment is always written as "
  "<i>new WithProjBranchPredictor(...) ++ new BaselineConfig</i>.")
P("The name has a <i>Proj</i> prefix on purpose. The course file hpm.h "
  "mentions a <i>WithBranchPredictor</i> config. If the instructor later "
  "releases a class with that name, a different name avoids a "
  "duplicate-class build error.")
H2("6.2 The configurations")
T([
    ["Config name", "Predictor setting", "Experiment"],
    ["BaselineConfig (course)", "btb = None", "Reference (speedup = 1.00)"],
    ["BPBtbOnlyConfig", "BTBParams(nRAS = 0, bhtParams = None)",
     "E1: BTB only"],
    ["BPBtbRasConfig", "BTBParams(bhtParams = None)", "E1: BTB + RAS"],
    ["BPFullConfig", "BTBParams()", "E1: BTB + RAS + BHT (Rocket default)"],
    ["BPFull2bitConfig", "BHTParams(counterLength = 2)",
     "E2: 2-bit counters"],
    ["BPBtb8Config", "BTBParams(nEntries = 8)", "E2: small BTB"],
], [1.7 * inch, 2.75 * inch, 2.35 * inch])

# ===================================================================== 7
H("7. Building and running: step-by-step commands")
H2("Step 1: Start the course container (on the Windows host)")
P("Open a terminal in the repository folder. Docker Desktop must be "
  "running.")
C("""
cd C:\\Users\\jeane\\ua-chipyard
git pull                          # get the latest course files
docker compose run --rm chipyard  # start the container
""")
P("Inside the container, <i>/workspace/student-work</i> is the same folder "
  "as <i>student-work</i> on your computer, so files you edit in VS Code "
  "are seen by the container immediately.")

H2("Step 2: Load the Chipyard environment (inside the container)")
C("""
cd /workspace/chipyard
source env.sh
""")

H2("Step 3: Check Rocket's predictor parameter names and defaults")
C("""
grep -n "case class BTBParams" -A 10 \\
  /workspace/chipyard/generators/rocket-chip/src/main/scala/rocket/BTB.scala
grep -n "case class BHTParams" -A 6 \\
  /workspace/chipyard/generators/rocket-chip/src/main/scala/rocket/BTB.scala
grep -n "nRAS" \\
  /workspace/chipyard/generators/rocket-chip/src/main/scala/rocket/*.scala
""")
P("Compare the field names with Section 5. If a name differs, fix "
  "BranchPredConfigs.scala. The last command shows whether <i>nRAS = 0</i> "
  "is handled (look for a check like <i>if (nRAS &gt; 0)</i>).")

H2("Step 4: Link the project config file into Chipyard (IMPORTANT)")
N("The course README says .scala files under student-work/ are made "
  "available automatically. The actual startup script "
  "(scripts/install-course-configs.sh) only links files from "
  "course/configs/. Our file must be linked by hand, <b>every time a new "
  "container is started</b> (the container is deleted on exit because of "
  "<font name=\"Courier\">--rm</font>).")
C("""
ln -sf /workspace/student-work/project/BranchPredConfigs.scala \\
       /workspace/chipyard/generators/chipyard/src/main/scala/config/

# verify Chipyard can see the new configs
cd /workspace/chipyard/sims/verilator
make find-configs | grep BP
""")

H2("Step 5: Build the baseline and the predictor configurations")
P("Each build compiles Scala, generates Verilog, and builds a Verilator "
  "simulator. Expect several minutes to much longer per configuration. Only "
  "rebuild a configuration when its hardware changes.")
C("""
cd /workspace/chipyard/sims/verilator
make CONFIG=BaselineConfig      # skip if already built for Quiz 3
make CONFIG=BPBtbOnlyConfig
make CONFIG=BPBtbRasConfig
make CONFIG=BPFullConfig
make CONFIG=BPFull2bitConfig
make CONFIG=BPBtb8Config
""")
P("Each successful build creates "
  "<i>simulator-chipyard.harness-&lt;CONFIG&gt;</i> in the same "
  "folder.")

H2("Step 6: Build the benchmark")
P("The software is the same for every configuration, so it is built once:")
C("""
make -C /workspace/course/benchmarks
ls /workspace/output/isp_bench.riscv
""")

H2("Step 7: Run the benchmark on one configuration")
P("The <i>quiz-run</i> command is hard-coded to BaselineConfig, so run the "
  "simulator directly for the project configs:")
C("""
cd /workspace/chipyard/sims/verilator
./simulator-chipyard.harness-BPFullConfig /workspace/output/isp_bench.riscv
""")

H2("Step 8: Run all configurations and save the results")
C("""
mkdir -p /workspace/student-work/project/results
cd /workspace/chipyard/sims/verilator
for cfg in BaselineConfig BPBtbOnlyConfig BPBtbRasConfig \\
           BPFullConfig BPFull2bitConfig BPBtb8Config; do
  echo "=== $cfg ==="
  ./simulator-chipyard.harness-$cfg /workspace/output/isp_bench.riscv \\
    | tee /workspace/student-work/project/results/$cfg.txt
done
""")
P("The results are written to <i>student-work/project/results/</i>, which is "
  "also visible on your computer. They stay there after the container "
  "exits.")

H2("Step 9: Sanity-check that the predictor is really on")
B("<b>BPFullConfig, gain phase:</b> bp_tgt_ms should drop from about 8,194 "
  "(baseline) to near zero, because the BTB and RAS now predict the clamp8 "
  "call and return.")
B("<b>BPBtbOnlyConfig vs BPBtbRasConfig:</b> the difference in bp_tgt_ms "
  "shows how much the RAS alone contributes (function returns).")
B("<b>BPBtbRasConfig vs BPFullConfig:</b> the difference in bp_dir_ms "
  "shows what the BHT contributes.")
B("<b>CHECKSUM</b> must be identical for every configuration. The "
  "predictor changes timing, never results.")
P("If the counters for a predictor config look the same as BaselineConfig, "
  "the predictor was not applied. Check that the right simulator binary was "
  "run, and that the fragment is to the left of BaselineConfig.")

# ===================================================================== 8
H("8. Computing the metrics")
T([
    ["Metric", "Formula"],
    ["CPI", "cycles / instret"],
    ["Speedup vs. baseline", "cycles(BaselineConfig) / cycles(config)"],
    ["Direction MPKI", "bp_dir_ms / instret x 1000"],
    ["Target MPKI", "bp_tgt_ms / instret x 1000"],
    ["Misprediction rate", "(bp_dir_ms + bp_tgt_ms) / branch"],
    ["Predictor storage (BHT)", "BHT nEntries x counterLength bits (plus "
     "history register)"],
], [1.9 * inch, 4.9 * inch])
P("Do this per phase (gain, vfilter, downscale, bgmodel, detect), not only "
  "for the whole program. The phases behave very differently, and "
  "explaining why is the core of the analysis.")

# ===================================================================== 9
H("9. Adding a new configuration for a sweep")
P("Copy one of the existing classes in BranchPredConfigs.scala, give it a "
  "new name, and change <b>one</b> parameter. Example, a 128-entry BHT:")
C("""
class BPBht128Config extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(nEntries = 128)))) ++
  new BaselineConfig)
""")
P("Then build it with <i>make CONFIG=BPBht128Config</i> (Step 5), and add "
  "it to the loop in Step 8. Because builds are slow, plan the whole sweep "
  "in advance (about 12 to 15 hardware configurations in total, per the "
  "proposal).")

# ===================================================================== 10
H("10. Troubleshooting")
T([
    ["Problem", "Fix"],
    ["make: config BPFullConfig not found / class not found",
     "The file was not linked. Repeat Step 4 (needed after every container "
     "restart)."],
    ["Scala error: value nRAS / counterLength is not a member",
     "Parameter names differ in this rocket-chip version. Check them with "
     "Step 3 and edit BranchPredConfigs.scala."],
    ["BPBtbOnlyConfig fails to build", "nRAS = 0 may not be allowed. Use "
     "nRAS = 1 and note this in the report."],
    ["Duplicate class WithBranchPredictor",
     "An instructor file now defines that name. Our fragment uses the "
     "name WithProjBranchPredictor to avoid this. Do not rename it."],
    ["Simulator binary not found", "The make for that CONFIG did not finish. "
     "Re-run Step 5 and read the error."],
    ["Counters all read zero", "Using a config without WithNPerfCounters. "
     "All BP* configs inherit it from BaselineConfig."],
], [2.4 * inch, 4.4 * inch])

# ===================================================================== 11
H("11. Next steps")
B("Submit Project_Proposal.pdf on D2L (after filling in group names).")
B("Run Section 7 for the five BP* configurations and record per-phase "
  "results (experiment E1).")
B("Add the riscv-tests benchmarks (qsort, median, towers, dhrystone, ...) as "
  "extra workloads.")
B("Implement the tournament predictor in rocket-chip's BTB.scala "
  "(Modification B), packaged as a patch like course/patches/clamp8/.")

doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.85 * inch,
                        rightMargin=0.85 * inch, topMargin=0.75 * inch,
                        bottomMargin=0.75 * inch,
                        title="Branch Prediction Project README",
                        author="ECE 462/562 Project Group")


def footer(canvas, d):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawRightString(letter[0] - 0.85 * inch, 0.45 * inch,
                           f"Page {d.page}")
    canvas.drawString(0.85 * inch, 0.45 * inch,
                      "Branch Prediction Project README")
    canvas.restoreState()


doc.build(S, onFirstPage=footer, onLaterPages=footer)
