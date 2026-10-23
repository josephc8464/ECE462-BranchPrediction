"""Builds Reproduction_Guide.pdf: how to rerun every experiment and rebuild
the IEEE report from scratch.

Usage (on the host, from the repo root):
    python -m pip install reportlab
    python student-work/project/make_guide.py student-work/project/Reproduction_Guide.pdf
"""
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (KeepTogether, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = sys.argv[1]

body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=12.5,
                      alignment=TA_LEFT, spaceAfter=4)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=4,
                        spaceAfter=2)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13, leading=16,
                    spaceBefore=10, spaceAfter=4,
                    textColor=colors.HexColor("#1f3a5f"))
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5,
                    leading=13, spaceBefore=7, spaceAfter=3)
title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=17,
                       leading=21, alignment=TA_CENTER, spaceAfter=4)
sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=9.5, leading=12,
                     alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
code = ParagraphStyle("code", fontName="Courier", fontSize=8.1, leading=10,
                      leftIndent=6, rightIndent=6, spaceBefore=2, spaceAfter=7,
                      backColor=colors.HexColor("#f2f2f2"),
                      borderColor=colors.HexColor("#cccccc"), borderWidth=0.5,
                      borderPadding=5)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.3, leading=10.3)
cellc = ParagraphStyle("cellc", parent=cell, fontName="Courier", fontSize=7.8)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
note = ParagraphStyle("note", parent=body, backColor=colors.HexColor("#fff6dd"),
                      borderColor=colors.HexColor("#e0b84c"), borderWidth=0.6,
                      borderPadding=5, spaceBefore=4, spaceAfter=9)
tip = ParagraphStyle("tip", parent=note, backColor=colors.HexColor("#e9f3ec"),
                     borderColor=colors.HexColor("#6fae84"))

S = []
P = lambda t, s=body: S.append(Paragraph(t, s))
B = lambda t: S.append(Paragraph(t, bullet, bulletText="\u2022"))
H = lambda t: S.append(Paragraph(t, h1))
H2 = lambda t: S.append(Paragraph(t, h2))
C = lambda t: S.append(Preformatted(t.strip("\n"), code))
N = lambda t: S.append(Paragraph(t, note))
TIP = lambda t: S.append(Paragraph(t, tip))
WHERE_HOST = "<font color='#1f6f3f'><b>[HOST]</b></font> "
WHERE_CTR = "<font color='#8a3b12'><b>[CONTAINER]</b></font> "


def T(rows, widths, mono_col=None):
    data = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            st = cellb if i == 0 else (cellc if j == mono_col else cell)
            line.append(Paragraph(c, st))
        data.append(line)
    t = Table(data, colWidths=widths, hAlign="LEFT", repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6ecf3")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    S.append(t)
    S.append(Spacer(1, 6))


# Shell snippet that defines the config list across lines (fits the page).
DEF = ('export CONFIGS="BaselineConfig BPFullConfig BPBtbOnlyConfig '
       'BPBtbRasConfig \\\n  BPFull2bitConfig BPBtb8Config BPBtb64Config '
       'BPBht64Config \\\n  BPBht2048Config BPHist1Config BPHist6Config"')

# ===================================================================== title
P("Branch Prediction Project: Reproduction Guide", title)
P("How to run every experiment and rebuild the IEEE report from scratch "
  "&middot; ECE 462/562 Fall 2026", sub)
S.append(Spacer(1, 10))

# ===================================================================== 0
H("0. Overview")
P("This guide reproduces <b>BranchPrediction_Report.pdf</b> end to end: "
  "patch Rocket, build 11 processor configurations, run 2 benchmarks on "
  "each (22 simulations), collect the counters, draw the figures, and "
  "typeset the report. Every command is given exactly. Each command block "
  "is labeled with where it runs:")
B(WHERE_HOST + "your Windows computer: PowerShell or the VS Code terminal, "
  "in the repository folder <i>C:\\Users\\jeane\\ua-chipyard</i>.")
B(WHERE_CTR + "inside the Chipyard Docker container (bash).")
P("<b>The 7 stages:</b>")
T([
    ["Stage", "What happens", "Where", "Time (8-core PC)"],
    ["1", "Install host tools, start a persistent container", "Host",
     "10 min"],
    ["2", "Prepare Chipyard: environment, rocket-chip patch, config link",
     "Container", "2 min"],
    ["3", "Compile the two benchmarks (and sanity-check on Spike)",
     "Container", "2 min"],
    ["4", "Build the 11 simulators", "Container",
     "~7 min each, ~1.5 h total"],
    ["5", "Run 22 simulations", "Container", "several hours"],
    ["6", "Check the results", "Container / host", "5 min"],
    ["7", "Build figures and the report PDF", "Host", "1 min"],
], [0.5 * inch, 3.3 * inch, 1.1 * inch, 1.9 * inch])

# ===================================================================== files
H("1. The project files")
P("Everything lives in <b>student-work/project/</b>, which the container "
  "sees as <i>/workspace/student-work/project/</i>. Files you edit on "
  "Windows appear in the container immediately, and results written by the "
  "container appear on Windows immediately.")
T([
    ["Path", "Purpose"],
    ["BranchPredConfigs.scala", "The 11 Chipyard configs: BaselineConfig + "
     "one predictor change each (fragment WithProjBranchPredictor)."],
    ["patches/btb-optional-structures.patch", "3-line rocket-chip fix so "
     "BTB-only / no-RAS configs elaborate (required for BPBtbOnly and "
     "BPBtbRas)."],
    ["bench/bp_bench.c", "Our 7-kernel branch microbenchmark (pattern, "
     "thr_br, thr_bl, bsearch, towers, qsort, interp)."],
    ["run_config.sh", "Runs isp_bench and bp_bench on one config with "
     "+loadmem; writes results/&lt;CONFIG&gt;__&lt;bench&gt;.txt."],
    ["build_and_run_all.sh", "Builds a list of configs and starts each "
     "one's runs as soon as its build finishes."],
    ["parse_results.py", "Collects all results/*.txt into "
     "results/all_results.csv."],
    ["report/make_figures.py", "Draws Fig. 1-4 into report/fig/ from the "
     "CSV."],
    ["report/ieee_layout.py", "IEEE two-column page layout (Times, 10 pt, "
     "US Letter)."],
    ["report/make_report.py", "Writes the report text, fills the tables "
     "from the CSV, outputs report/BranchPrediction_Report.pdf."],
    ["results/", "Raw simulator output (22 .txt files) + "
     "all_results.csv."],
    ["logs/", "Build and pipeline logs."],
], [2.35 * inch, 4.45 * inch], mono_col=0)

# ===================================================================== 1
H("2. Stage 1: Host setup and a persistent container")
H2("1a. Install the report tools (once)")
P(WHERE_HOST + "Python 3 is needed only for the figures and the report.")
C("""
cd C:\\Users\\jeane\\ua-chipyard
python -m pip install reportlab matplotlib pillow
""")
H2("1b. Start a container that is NOT deleted on exit")
P(WHERE_HOST + "The course instructions use <font name='Courier'>--rm</font>, which deletes the "
  "container, and every simulator you built, when you exit. For this "
  "project, give the container a name and drop <font name='Courier'>--rm</font>:")
C("""
docker compose run --name bp-project chipyard
""")
P("Later, to get back into the same container with all builds intact:")
C("""
docker start bp-project            # if it was stopped (e.g., after a reboot)
docker exec -it bp-project bash    # open a shell inside it (any number of times)
""")
TIP("<b>Already have a container with builds?</b> The container used for "
    "the report is <i>ua-chipyard-chipyard-run-2901ef94234e</i>. It "
    "already has the patch applied and all 11 simulators built. Enter it "
    "with <i>docker exec -it ua-chipyard-chipyard-run-2901ef94234e "
    "bash</i>, then skip to Stage 5. List containers with <i>docker ps "
    "-a</i>.")

# ===================================================================== 2
H("3. Stage 2: Prepare Chipyard (every new container)")
H2("2a. Load the environment")
P(WHERE_CTR + "Do this in every new shell.")
C("""
cd /workspace/chipyard
source env.sh
""")
H2("2b. Apply the rocket-chip patch")
P(WHERE_CTR + "Rocket leaves two BTB outputs undriven when a BTB has no "
  "BHT or no RAS, so <i>BPBtbOnlyConfig</i> and <i>BPBtbRasConfig</i> fail "
  "with <i>sink ... not fully initialized in \"BTB\"</i>. The patch adds "
  "default values; configs with a BHT/RAS are unaffected.")
C("""
cd /workspace/chipyard/generators/rocket-chip
P=/workspace/student-work/project/patches/btb-optional-structures.patch
git apply -R --check $P 2>/dev/null && echo "already applied" || git apply $P
git diff --stat            # should show: src/main/scala/rocket/BTB.scala | 6 ++++++
""")
H2("2c. Link the project configs into Chipyard")
P(WHERE_CTR + "The course startup script only links <i>course/configs/</i>; "
  "our file must be linked by hand (once per container).")
C("""
ln -sf /workspace/student-work/project/BranchPredConfigs.scala \\
       /workspace/chipyard/generators/chipyard/src/main/scala/config/
""")
H2("2d. Fix Windows line endings on the scripts (only if needed)")
P(WHERE_CTR + "If a script fails with <i>$'\\r': command not found</i>, "
  "it was saved with Windows line endings. Convert:")
C("""
sed -i 's/\\r$//' /workspace/student-work/project/*.sh
""")

# ===================================================================== 3
H("4. Stage 3: Build the benchmarks")
P(WHERE_CTR + "isp_bench comes from the course; bp_bench is ours. Both use "
  "the course measurement harness (metrics.h / hpm.h).")
C("""
make -C /workspace/course/benchmarks          # -> /workspace/output/isp_bench.riscv

cd /workspace/student-work/project/bench
riscv64-unknown-elf-gcc -std=gnu99 -O2 -Wall -Wextra -fno-common \\
  -fno-builtin-printf -march=rv64imafd -mabi=lp64d -mcmodel=medany \\
  -specs=htif_nano.specs -I/workspace/course/benchmarks \\
  bp_bench.c -o bp_bench.riscv -static -T htif.ld
riscv64-unknown-elf-objdump -d bp_bench.riscv > bp_bench.dump   # optional
""")
H2("3a. Sanity check on Spike (seconds, not hours)")
P(WHERE_CTR + "Spike is a fast ISA simulator. It cannot give real cycle "
  "counts (its counters are zero and every instruction takes one cycle), "
  "but it confirms the program runs and prints the correct checksum. Note "
  "the <b>c</b> in the ISA string: the C library startup code uses "
  "compressed instructions, so Spike fails immediately without it.")
C("""
spike --isa=rv64imafdc /workspace/student-work/project/bench/bp_bench.riscv
spike --isa=rv64imafdc /workspace/output/isp_bench.riscv
""")
P("Expected last lines: <i>CHECKSUM,533162669505619245</i> (bp_bench) and "
  "<i>CHECKSUM,16354626226523808691</i> (isp_bench).")

# ===================================================================== 4
H("5. Stage 4: Build the 11 simulators")
P(WHERE_CTR + "Each build elaborates Scala, generates Verilog, and compiles "
  "a Verilator model: about 6 to 8 minutes alone, much longer if "
  "simulations are running at the same time. A build is skipped if the "
  "simulator already exists. Run it in the background so it survives "
  "closing the terminal:")
C(f"""
cd /workspace/chipyard/sims/verilator
mkdir -p /workspace/student-work/project/logs
{DEF}
nohup bash -c 'for c in $CONFIGS; do
  [ -x simulator-chipyard.harness-$c ] && continue
  make CONFIG=$c > /workspace/student-work/project/logs/build_$c.log 2>&1
  echo "$c build exit=$?"
done' > /workspace/student-work/project/logs/builds.log 2>&1 &
""")
P("Watch progress, and check which simulators exist:")
C("""
cat /workspace/student-work/project/logs/builds.log     # 'exit=0' = success
ls /workspace/chipyard/sims/verilator | grep simulator-
""")

# ===================================================================== 5
H("6. Stage 5: Run the 22 simulations")
P(WHERE_CTR + "<i>run_config.sh</i> runs both benchmarks on one config. "
  "It preloads each program into simulated DRAM with <b>+loadmem</b>. "
  "The course default loads programs over a slow serial link, and for "
  "bp_bench that never finished. Each simulation uses one CPU core; run "
  "about (cores &minus; 2) configs at once. On 8 cores, 4 to 6 in parallel "
  "is a good choice. Start this only after Stage 4 finishes, so "
  "simulations don't slow the builds down:")
C(f"""
cd /workspace/chipyard && source env.sh
{DEF}
nohup bash -c 'printf "%s\\n" $CONFIGS |
  xargs -P 5 -I{{}} bash /workspace/student-work/project/run_config.sh {{}}' \\
  > /workspace/student-work/project/logs/runs.log 2>&1 &
""")
P("To run a single config (or only one benchmark):")
C("""
bash /workspace/student-work/project/run_config.sh BPFullConfig              # both
bash /workspace/student-work/project/run_config.sh BPFullConfig bp_bench     # one
""")
N("<b>Expect hours, not minutes.</b> RTL simulation runs only a few "
  "thousand cycles per second. One isp_bench run took about 25 minutes "
  "with the CPU idle and over an hour with 7 simulations running at once. "
  "Plan the full sweep as an overnight job. Results stream into the "
  "<i>results/</i> files phase by phase, so you can watch them fill in.")

# ===================================================================== 6
H("7. Stage 6: Check the results")
P(WHERE_CTR + "A finished run ends with a CHECKSUM line. This lists every "
  "run that is <b>not</b> finished yet (empty output = all 22 done):")
C("""
cd /workspace/student-work/project/results
for f in *__*.txt; do grep -q CHECKSUM $f || echo "running: $f"; done
grep -l CHECKSUM *__*.txt | wc -l          # target: 22
""")
P("<b>Correctness checks</b>. All four must hold:")
B("Every isp_bench file ends with <i>CHECKSUM,16354626226523808691</i> and "
  "every bp_bench file with <i>CHECKSUM,533162669505619245</i>. The "
  "predictor changes timing, never results.")
B("<i>BaselineConfig</i> isp_bench <i>gain</i> = <b>233847</b> cycles "
  "(identical to the Quiz 3 run; the simulator is deterministic).")
B("<i>BPFullConfig</i> isp_bench <i>gain</i>: bp_tgt_ms drops from 8194 to "
  "about 3. That proves the predictor is really enabled.")
B("<i>BPFullConfig</i> isp_bench <i>gain</i> = <b>197073</b> cycles. If "
  "you get exactly these numbers, your setup matches the report.")
P("Spot-check a file:")
C("""
grep -v '^%' BPFullConfig__isp_bench.txt
""")

# ===================================================================== 7
H("8. Stage 7: Build the figures and the report")
P(WHERE_HOST + "Run on Windows (the container has no reportlab). Each "
  "script re-reads the data, so you can rerun them at any time, even "
  "while simulations are still going. Unfinished cells print as an "
  "em dash.")
C("""
cd C:\\Users\\jeane\\ua-chipyard\\student-work\\project
python parse_results.py               # -> results/all_results.csv
python report/make_figures.py         # -> report/fig/fig1..fig4 .png
python report/make_report.py          # -> report/BranchPrediction_Report.pdf
copy report\\BranchPrediction_Report.pdf .
""")
P("<b>Before submitting:</b>")
B("Put your names in <i>report/make_report.py</i>. Search for "
  "<i>[Member 1]</i> and rerun the last two commands.")
B("<b>Tables and figures update automatically; the prose does not.</b> If "
  "new results change a conclusion, edit the matching sentence in "
  "make_report.py. Example: if <i>BPHist6Config</i>'s detect phase lands "
  "differently than Section IV-D assumes. Each paragraph is one "
  "<i>add(L.P(...))</i> call, in section order.")
B("Check the page count: the course requires 4 to 6 pages. Open the PDF "
  "after every rebuild.")

# ===================================================================== 8
H("9. Adding a new experiment")
P("Example: a 2-bit BHT with 6 history bits. (1) Add a config to "
  "<i>BranchPredConfigs.scala</i>:")
C("""
class BPFull2bitHist6Config extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(counterLength = 2, historyBits = 6)))) ++
  new BaselineConfig)
""")
P("(2) Build and run it " + WHERE_CTR + " (3) Rebuild the report " +
  WHERE_HOST + ". To show it in Table IV, add a line to the <i>sw</i> list "
  "in make_report.py.")
C("""
cd /workspace/chipyard/sims/verilator && make CONFIG=BPFull2bitHist6Config
bash /workspace/student-work/project/run_config.sh BPFull2bitHist6Config
""")
P("Each <i>BHTParams</i>/<i>BTBParams</i> field is documented at the top "
  "of BranchPredConfigs.scala. The real definitions are in "
  "<i>generators/rocket-chip/src/main/scala/rocket/BTB.scala</i>.")

# ===================================================================== 9
H("10. Troubleshooting")
T([
    ["Symptom", "Cause and fix"],
    ["Build error: <i>sink \"io_resp_bits_bht_...\" not fully initialized "
     "in \"BTB\"</i>", "Patch not applied in this container. Do step 2b, "
     "then <i>rm -rf generated-src/*&lt;CONFIG&gt;*</i> and rebuild."],
    ["<i>make: ... CONFIG not found</i> / class not found",
     "Config file not linked (step 2c), or a Scala typo. Check the end of "
     "logs/build_&lt;CONFIG&gt;.log."],
    ["Simulation prints nothing for a very long time",
     "Running without +loadmem (serial loading). Use run_config.sh, which "
     "passes +loadmem."],
    ["Spike: <i>trap_illegal_instruction, epc 0x80000000</i>",
     "Missing the C extension: use <font name='Courier'>--isa=rv64imafdc</font>."],
    ["<i>timeout</i> does not stop a simulator",
     "The simulator ignores SIGTERM. Use <i>timeout -s KILL N</i>, or "
     "<i>kill -9 &lt;pid&gt;</i> (find it with <i>ps aux | grep "
     "simulator-</i>)."],
    ["<i>pkill -f run_config.sh</i> killed my own shell",
     "<i>pkill -f</i> matches its own command line. Kill by PID instead."],
    ["Everything got very slow", "Too many simulations and builds at once. "
     "Check with <i>top</i>; keep parallel runs at or below cores &minus; 2."],
    ["Lost all builds after exiting", "The container was started with <font name='Courier'>--rm</font>. "
     "Use a named container (step 1b)."],
    ["Report has em dashes in tables", "Those runs haven't finished. Rerun "
     "Stage 7 once they have."],
    ["<i>$'\\r': command not found</i>", "Windows line endings: step 2d."],
], [2.4 * inch, 4.4 * inch])

# ===================================================================== quick
H("11. Quick reference: the whole thing in one block")
P(WHERE_CTR + "After <font name='Courier'>docker compose run --name bp-project chipyard</font>:")
C(f"""
cd /workspace/chipyard && source env.sh
P=/workspace/student-work/project
(cd generators/rocket-chip && (git apply -R --check $P/patches/btb-optional-structures.patch \\
   2>/dev/null || git apply $P/patches/btb-optional-structures.patch))
ln -sf $P/BranchPredConfigs.scala generators/chipyard/src/main/scala/config/
make -C /workspace/course/benchmarks
(cd $P/bench && riscv64-unknown-elf-gcc -std=gnu99 -O2 -fno-common \\
   -fno-builtin-printf -march=rv64imafd -mabi=lp64d -mcmodel=medany \\
   -specs=htif_nano.specs -I/workspace/course/benchmarks bp_bench.c \\
   -o bp_bench.riscv -static -T htif.ld)
cd sims/verilator
{DEF}
for c in $CONFIGS; do make CONFIG=$c; done
printf "%s\\n" $CONFIGS | xargs -P 5 -I{{}} bash $P/run_config.sh {{}}
""")
P(WHERE_HOST + "then:")
C("""
cd C:\\Users\\jeane\\ua-chipyard\\student-work\\project
python parse_results.py && python report/make_figures.py && python report/make_report.py
""")

doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.85 * inch,
                        rightMargin=0.85 * inch, topMargin=0.75 * inch,
                        bottomMargin=0.75 * inch,
                        title="Branch Prediction Project - Reproduction Guide",
                        author="ECE 462/562 Project Group")


def footer(canvas, d):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(0.85 * inch, 0.45 * inch,
                      "Branch Prediction Project - Reproduction Guide")
    canvas.drawRightString(letter[0] - 0.85 * inch, 0.45 * inch,
                           f"Page {d.page}")
    canvas.restoreState()


doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
