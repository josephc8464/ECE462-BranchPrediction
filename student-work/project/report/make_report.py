"""Build the IEEE-format project report (report/BranchPrediction_Report.pdf).

Tables are filled from results/all_results.csv, so re-running
    python parse_results.py
    python report/make_figures.py
    python report/make_report.py
after more simulations finish updates every table and figure. Cells for runs
that have not finished print as an em dash.
"""
import csv
import math
import os

from reportlab.platypus import Paragraph, Spacer

import ieee_layout as L

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "results", "all_results.csv")
FIG = os.path.join(HERE, "fig")
OUT = os.path.join(HERE, "BranchPrediction_Report.pdf")

R = {(r["config"], r["bench"], r["phase"]): r
     for r in csv.DictReader(open(CSV))}
ISP = ["gain", "vfilter", "downscale", "bgmodel", "detect"]
BPB = ["pattern", "thr_br", "thr_bl", "bsearch", "towers", "qsort", "interp"]
DASH = "&mdash;"


def g(cfg, b, p, k):
    r = R.get((cfg, b, p))
    return int(r[k]) if r else None


def sp(cfg, b, p):
    base, c = g("BaselineConfig", b, p, "cycles"), g(cfg, b, p, "cycles")
    return base / c if base and c else None


def f3(x):
    return DASH if x is None else f"{x:.3f}"


def f2(x):
    return DASH if x is None else f"{x:.2f}"


def mpki(cfg, b, p, k):
    v, i = g(cfg, b, p, k), g(cfg, b, p, "instret")
    return None if v is None else 1000.0 * v / i


def gmean(xs):
    xs = [x for x in xs if x]
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else None


# --------------------------------------------------------------- numbers used
isp_tot = (sum(g("BaselineConfig", "isp_bench", p, "cycles") for p in ISP) /
           sum(g("BPFullConfig", "isp_bench", p, "cycles") for p in ISP))
bp_tot = (sum(g("BaselineConfig", "bp_bench", p, "cycles") for p in BPB) /
          sum(g("BPFullConfig", "bp_bench", p, "cycles") for p in BPB))

S = []
add = S.append

# ============================================================== title block
T = [
    Paragraph("How Much Branch Prediction Does an In-Order RISC-V Core "
              "Need? A Component and Design-Space Study on Rocket", L.title),
    Paragraph("[Member 1], [Member 2], [Member 3]", L.author),
    Paragraph("<i>Department of Electrical and Computer Engineering, "
              "University of Arizona, Tucson, AZ, USA</i>", L.author),
    Paragraph("ECE 462/562 Computer Architecture &mdash; Fall 2026 Project "
              "Report", L.author),
]

# ================================================================= abstract
add(Paragraph(
    "<i>Abstract</i>&mdash;Branch prediction research largely targets deep "
    "out-of-order cores, yet many RISC-V systems use short in-order "
    "pipelines where a misprediction costs only a few cycles. We ask how "
    "much prediction such a core actually needs. Starting from a Rocket "
    "core with prediction disabled, we re-enable the branch target buffer "
    "(BTB), return-address stack (RAS), and branch history table (BHT) "
    "component by component, then sweep their sizes, counter width, and "
    "history length. A three-line rocket-chip fix was needed to make "
    "BTB-only configurations elaborate. Using cycle-accurate RTL simulation "
    "of an image-processing pipeline and seven control-flow microbenchmarks, "
    f"we find that Rocket's default 1.8-Kbit predictor speeds up the image "
    f"pipeline by {isp_tot:.2f}&times; and the microbenchmarks by "
    f"{bp_tot:.2f}&times;. Every removed misprediction saves almost exactly "
    "three cycles, so speedup is predictable from misprediction counts "
    "alone. Table sizes are irrelevant at these footprints (8 to 64 BTB "
    "entries, 64 to 2048 BHT counters change cycles by under 0.1%), whereas "
    "the BHT itself, counter width, and history length matter. Finally, "
    "software if-conversion is a net loss on this core: the branch-free "
    "kernel runs 24% slower than the branchy one even though it removes "
    "every data-dependent misprediction.", L.abstract))
add(Paragraph("<i>Index Terms</i>&mdash;branch prediction, RISC-V, Rocket, "
              "in-order processor, design-space exploration", L.abstract))

# ============================================================ I. intro
add(L.section(1, "Introduction"))
add(L.P(
    "Control hazards are one of the classic limits on pipelined performance. "
    "Out-of-order cores with deep pipelines lose tens of cycles per "
    "misprediction, which has driven two decades of increasingly elaborate "
    "predictors, from gshare and tournament designs [3] to perceptron [4] and "
    "TAGE predictors [5], [12]. Embedded and application-class RISC-V cores "
    "are different: Rocket [6], a widely used open-source core, has a "
    "five-stage in-order pipeline and resolves branches in its memory "
    "stage, so a misprediction costs a handful of cycles. Its default "
    "predictor is correspondingly small: a 28-entry fully associative BTB, "
    "a 512-entry gshare-style BHT with one-bit counters, and a 6-entry RAS."))
add(L.P(
    "This raises a practical design question that the high-performance "
    "literature does not answer: on a short in-order pipeline, which "
    "predictor components are worth their area, and how large do they need "
    "to be? We study this question on the course baseline, a deliberately "
    "minimal Rocket configuration with prediction removed entirely, using "
    "cycle-accurate RTL simulation in Chipyard [7]."))
add(L.P(
    "Our contributions are: (1) a component ablation (BTB, BTB+RAS, full) "
    "and a seven-point design-space sweep of Rocket's predictor on an "
    "image-processing pipeline and a new suite of control-flow "
    "microbenchmarks; (2) a simple, validated cost model: every removed "
    "misprediction event saves three cycles, so a core's branch CPI can be "
    "read directly from its counters; (3) evidence that predictor "
    "<i>organization</i> (presence of a BHT, counter width, history length) "
    "matters far more than predictor <i>size</i> at these footprints; "
    "(4) a hardware-versus-software comparison showing that if-conversion "
    "loses on this core; and (5) a small rocket-chip fix that makes "
    "BTB-only and no-RAS configurations elaborate."))

# ============================================================ II. related
add(L.section(2, "Related Work"))
add(L.P(
    "Smith [1] introduced dynamic prediction with saturating counters, and "
    "Lee and Smith [8] analyzed branch target buffers, which remove the "
    "fetch bubble of taken branches by predicting the target before "
    "decode. Yeh and Patt [2] and Pan <i>et al.</i> [10] showed that "
    "branch history captures correlation between branches; McFarling [3] "
    "folded global history into the index (gshare) and combined predictors "
    "with a chooser. Rocket's BHT is a gshare variant. Kaeli and Emma [9] "
    "proposed the return-address stack for subroutine returns, and Driesen "
    "and H&ouml;lzle [13] studied indirect-branch prediction, which a "
    "last-target BTB handles poorly. Perceptron [4] and TAGE [5], [12] "
    "predictors represent the state of the art for large budgets."))
add(L.P(
    "Allen <i>et al.</i> [11] introduced if-conversion, which replaces "
    "control dependence with data dependence so that unpredictable branches "
    "disappear at the cost of executing both paths. Most prior "
    "evaluations use trace-driven simulation of deep pipelines. We instead "
    "measure synthesizable RTL of a short in-order pipeline [6], [7], at "
    "storage budgets of one to three kilobits, and compare hardware "
    "prediction against if-conversion on the same core."))

# ============================================================ III. method
add(L.section(3, "Methodology"))
add(L.subsection("A", "Baseline System"))
add(L.P(
    "The baseline is the course <i>BaselineConfig</i>: a single Rocket "
    "core (RV64IMAC, five-stage, in order) with no BTB, BHT, or RAS "
    "(<i>btb = None</i>), no FPU, a one-bit-per-cycle multiplier/divider, "
    "4-KiB direct-mapped L1 instruction and data caches, a blocking data "
    "cache, no L2, and eight hardware performance counters. Without a "
    "predictor, Rocket fetches sequentially, so every taken branch and "
    "every jump is resolved in the memory stage and redirects the front "
    "end. Every other parameter is held fixed in all experiments, so "
    "differences are attributable to the predictor alone."))
add(L.subsection("B", "Rocket's Branch Predictor"))
add(L.P(
    "All three structures are controlled by one tile parameter, "
    "<i>BTBParams</i>. The BTB is fully associative with pseudo-LRU "
    "replacement and stores compressed targets (14 match bits plus a "
    "6-entry shared page table). It is allocated only when a taken branch "
    "or jump mispredicts. The BHT holds <i>n</i> counters indexed by the "
    "fetch PC XORed with a multiplicative hash of a global history "
    "register (default: 512 one-bit counters, 8 history bits hashed into "
    "3 index bits); it updates when a branch resolves. The RAS (6 entries) "
    "is pushed and popped by a predecoder in the second fetch stage, which "
    "also redirects jumps and predicted-taken branches that miss in the "
    "BTB. A misprediction is detected in the memory stage and flushes the "
    "three younger instructions."))
add(L.subsection("C", "Configurations and a Rocket-Chip Fix"))
add(L.P(
    "Each configuration is <i>BaselineConfig</i> plus one config fragment "
    "that replaces the tile's <i>btb</i> field (Table I). Table I also "
    "lists approximate predictor storage: 33 bits per BTB entry plus a "
    "150-bit page table, <i>n</i>&times;<i>c</i> BHT bits plus history, "
    "and 39 bits per RAS entry. When we first built the BTB-only and "
    "BTB+RAS configurations, elaboration failed: rocket-chip leaves the "
    "BTB's BHT response and RAS-head outputs undriven when "
    "<i>bhtParams = None</i> or <i>nRAS = 0</i>. We added default "
    "assignments (BHT reads as not-taken, RAS empty) ahead of the optional "
    "blocks; configurations that include those structures override them, "
    "so their hardware is unchanged."))

cfg_rows = [
    ["Config", "BTB", "RAS", "BHT (n &times; bits, hist.)", "Kbit"],
    ["BaselineConfig", "0", "0", "none", "0"],
    ["BPBtbOnlyConfig", "28", "0", "none", "1.07"],
    ["BPBtbRasConfig", "28", "6", "none", "1.31"],
    ["BPFullConfig (default)", "28", "6", "512 &times; 1, 8&rarr;3", "1.83"],
    ["BPBtb8Config", "8", "6", "512 &times; 1, 8&rarr;3", "1.17"],
    ["BPBtb64Config", "64", "6", "512 &times; 1, 8&rarr;3", "3.02"],
    ["BPBht64Config", "28", "6", "64 &times; 1, 8&rarr;3", "1.38"],
    ["BPBht2048Config", "28", "6", "2048 &times; 1, 8&rarr;3", "3.36"],
    ["BPFull2bitConfig", "28", "6", "512 &times; 2, 8&rarr;3", "2.34"],
    ["BPHist1Config", "28", "6", "512 &times; 1, 1&rarr;1", "1.82"],
    ["BPHist6Config", "28", "6", "512 &times; 1, 8&rarr;6", "1.83"],
]
add(L.table("TABLE I<br/>P<font size=6>REDICTOR CONFIGURATIONS</font> "
            "(hist. = history bits &rarr; index bits)", cfg_rows,
            [1.18 * 72, 0.32 * 72, 0.32 * 72, 1.2 * 72, 0.4 * 72]))

add(L.subsection("D", "Workloads"))
add(L.P(
    "<i>isp_bench</i> is the course image-signal-processing benchmark, "
    "measured per phase: <i>gain</i> (a multiply and an out-of-line "
    "<i>clamp8()</i> call per pixel), <i>vfilter</i> (column-order 3-tap "
    "blur, D$-bound), <i>downscale</i> (3&times;3 weighted downscale, "
    "nested loops with a trip count of three, multiply/divide-bound), "
    "<i>bgmodel</i> (temporal statistics over an 8-frame ring), and "
    "<i>detect</i> (data-dependent thresholding)."))
add(L.P(
    "We wrote <i>bp_bench</i> to isolate predictor structures, using the "
    "same measurement harness: <i>pattern</i> (a period-4 branch), "
    "<i>thr_br</i>/<i>thr_bl</i> (the same threshold-and-accumulate over "
    "random bytes written with a branch and branch-free), <i>bsearch</i> "
    "(binary search with random keys), <i>towers</i> (recursive Towers of "
    "Hanoi), <i>qsort</i> (recursive quicksort), and <i>interp</i> (a "
    "switch-dispatched bytecode interpreter whose dispatch compiles to one "
    "indirect jump through a jump table). We checked the disassembly to "
    "confirm that gcc kept the intended branches."))
add(L.subsection("E", "Simulation and Metrics"))
add(L.P(
    "All runs use Chipyard 1.14 Verilator RTL simulation, with programs "
    "compiled by gcc 13.2 at -O2; benchmark code is built without "
    "the compressed extension. We preload each program into simulated DRAM "
    "(<i>+loadmem</i>), because the default serial loader was slower than "
    "the benchmarks themselves; measured regions are unaffected because the "
    "counters bracket each kernel. We report cycles, speedup over the "
    "baseline, and misprediction events per kilo-instruction (MPKI) from "
    "Rocket's <i>branch misprediction</i> (direction) and "
    "<i>control-flow target misprediction</i> events. These events fire "
    "once per memory-stage redirect, so a branch that is replayed after a "
    "data-cache miss can be counted twice. The simulator is deterministic, "
    "and every run produced the reference checksum."))

# ============================================================ IV. results
add(L.section(4, "Experimental Results"))
add(L.subsection("A", "Overall Effect of the Default Predictor"))
add(L.P(
    f"Fig. 1 shows the speedup of the default predictor over the baseline. "
    f"Across <i>isp_bench</i> it is {isp_tot:.3f}&times; in total cycles, "
    f"ranging from {sp('BPFullConfig','isp_bench','downscale'):.3f}&times; "
    f"(<i>downscale</i>) to "
    f"{sp('BPFullConfig','isp_bench','gain'):.3f}&times; (<i>gain</i>); "
    f"across <i>bp_bench</i> it is {bp_tot:.3f}&times;, up to "
    f"{sp('BPFullConfig','bp_bench','interp'):.2f}&times; on "
    f"<i>interp</i>. Table II gives the misprediction rates. The gains are "
    "modest compared with out-of-order cores, and they follow from Amdahl's "
    "law: <i>vfilter</i> and <i>downscale</i> spend most of their time on "
    "data-cache misses and a 64-cycle multiplier, so even eliminating "
    "their control hazards would help little."))
add(L.figure(os.path.join(FIG, "fig1_speedup.png"),
             "Fig. 1. Speedup of Rocket's default predictor (BPFullConfig) "
             "over the no-prediction baseline, per measured phase."))

t2 = [["Phase", "Br/KI", "Dir MPKI base", "Dir MPKI pred.",
       "Tgt MPKI base", "Tgt MPKI pred."]]
for b, phs in (("isp_bench", ISP), ("bp_bench", BPB)):
    for p in phs:
        t2.append([p, f"{1000*g('BaselineConfig',b,p,'branch')/g('BaselineConfig',b,p,'instret'):.0f}",
                   f"{mpki('BaselineConfig',b,p,'bp_dir_ms'):.1f}",
                   f"{mpki('BPFullConfig',b,p,'bp_dir_ms'):.1f}",
                   f"{mpki('BaselineConfig',b,p,'bp_tgt_ms'):.1f}",
                   f"{mpki('BPFullConfig',b,p,'bp_tgt_ms'):.1f}"])
add(L.table("TABLE II<br/>M<font size=6>ISPREDICTION EVENTS PER "
            "KILO-INSTRUCTION, BASELINE VS. DEFAULT PREDICTOR</font>", t2,
            [0.62 * 72, 0.4 * 72, 0.6 * 72, 0.6 * 72, 0.6 * 72, 0.6 * 72]))

add(L.subsection("B", "A Three-Cycle Cost Model"))
add(L.P(
    "Fig. 2 plots, for each phase, the cycles saved by the default "
    "predictor against the number of misprediction events it removes. "
    "Eleven of twelve phases lie on a line of slope 3.0 (individual ratios "
    "2.75 to 3.10): each removed event saves exactly the three cycles of a "
    "memory-stage redirect. This makes Rocket's branch cost directly "
    "computable as CPI<sub>branch</sub> &asymp; 3 &times; MPKI / 1000. For "
    "example, the baseline's <i>gain</i> phase incurs 215 events per "
    "kilo-instruction, worth 0.64 CPI, and the predictor recovers "
    "essentially all of it."))
add(L.figure(os.path.join(FIG, "fig2_penalty.png"),
             "Fig. 2. Cycles saved vs. misprediction events removed by the "
             "default predictor. The dashed line has slope 3."))
add(L.P(
    "The outlier is <i>vfilter</i> (1.42 cycles per event). In the "
    "baseline it reports 15,160 direction events for only 7,938 branches, "
    "which is impossible if each branch counts once. The phase walks a column, "
    "so nearly every access misses the 4-KiB data cache. The likely cause "
    "is Rocket replaying the instructions after a missing load, so the loop "
    "branch is redirected twice; only one of those redirects costs cycles "
    "that a predictor can recover. Counter-based analyses of this core should therefore "
    "treat these events as redirects rather than unique branches."))

add(L.subsection("C", "Component Ablation"))
abl = [["Phase", "BTB", "BTB+RAS", "Full", "2-bit"]]
for p in ISP:
    abl.append([p, f3(sp("BPBtbOnlyConfig", "isp_bench", p)),
                f3(sp("BPBtbRasConfig", "isp_bench", p)),
                f3(sp("BPFullConfig", "isp_bench", p)),
                f3(sp("BPFull2bitConfig", "isp_bench", p))])
add(L.table("TABLE III<br/>S<font size=6>PEEDUP OVER BASELINE BY "
            "COMPONENT</font> (isp_bench)", abl,
            [0.85 * 72, 0.55 * 72, 0.6 * 72, 0.55 * 72, 0.55 * 72]))
add(L.P(
    "Table III adds the components one at a time. The BTB alone captures "
    "the entire <i>gain</i> speedup (1.187&times;). That phase's 8,194 "
    "baseline target mispredictions are the call to and return from "
    "<i>clamp8()</i>, plus its loop back-edge. With a single call site, "
    "the return always goes to the same address, so a last-target BTB "
    "predicts it, and adding the RAS changes nothing. BTB-only and "
    "BTB+RAS cycle counts differ by less than 0.05% on every "
    "<i>isp_bench</i> phase. A RAS only pays off with several call sites "
    "or recursion: in <i>towers</i>, the baseline incurs 5,121 target "
    "events (91 per kilo-instruction), and the default predictor removes "
    "all of them."))
add(L.P(
    "The BHT is where the remaining benefit lies. On <i>detect</i>, whose "
    "threshold branch depends on pixel data, the BTB alone yields only "
    f"{f3(sp('BPBtbOnlyConfig','isp_bench','detect'))}&times;, versus "
    f"{f3(sp('BPFullConfig','isp_bench','detect'))}&times; with the BHT, "
    "because the BTB always predicts a branch taken once the branch has "
    "an entry. On <i>downscale</i> the BTB-only configuration gives no "
    "speedup at all (7,917 vs. 7,913 direction events). Its inner loops "
    "have a trip count of three; the full predictor brings their 9 taken "
    "branches per output pixel down to about 4.4 redirects. We have not "
    "yet established why BTB-only does not at least remove the taken "
    "back-edges here, as it does on <i>vfilter</i>. One hypothesis is the "
    "fetch predecoder, which takes its direction from the BHT response and "
    "therefore treats every BTB-missing branch as not-taken."))

add(L.subsection("D", "Design-Space Sweep: Size vs. Organization"))
sw = [["Config", "Kbit"] + ISP]
for cfg, kb in (("BPBtb8Config", "1.17"), ("BPFullConfig", "1.83"),
                ("BPBtb64Config", "3.02"), ("BPBht64Config", "1.38"),
                ("BPBht2048Config", "3.36"), ("BPFull2bitConfig", "2.34"),
                ("BPHist1Config", "1.82"), ("BPHist6Config", "1.83")):
    sw.append([cfg.replace("Config", "").replace("BP", ""), kb] +
              [f3(sp(cfg, "isp_bench", p)) for p in ISP])
add(L.table("TABLE IV<br/>S<font size=6>PEEDUP OVER BASELINE ACROSS THE "
            "SWEEP</font> (isp_bench; &mdash; = run not yet complete)", sw,
            [0.6 * 72, 0.3 * 72] + [0.52 * 72] * 5))
add(L.P(
    "Table IV shows that predictor <i>size</i> is irrelevant at these "
    "footprints. Shrinking the BTB from 28 to 8 entries, growing it to 64, "
    "or changing the BHT from 64 to 2048 counters moves no phase by more "
    "than 0.1%. Each phase's hot loop contains only a few static branches, "
    "so even the smallest tables never thrash and aliasing is rare. Of the "
    "configurations we measured, the 64-counter BHT is the cheapest: about "
    "1.4 Kbit with no measurable loss."))
add(L.P(
    "Predictor <i>organization</i> does matter (Fig. 3). Two-bit "
    "counters cut <i>downscale</i>'s direction events from 3,834 to 2,510, "
    "because a one-bit counter mispredicts twice per short-loop execution "
    "(at the exit and again on re-entry) and a two-bit counter only once. "
    "History length behaves the same way. With one history bit, "
    "<i>downscale</i> regresses to 6,974 events, nearly back to the "
    "baseline, because the three iterations of an inner loop become "
    "indistinguishable. With six history bits it falls to 1,911. The "
    "trend reverses on <i>detect</i>: its threshold outcome is "
    "uncorrelated with prior branches, so extra history only spreads one "
    "branch's behavior over more counters that each must be trained. With "
    "one history bit, <i>detect</i>'s direction events fall from 4,217 to "
    f"1,635 and its speedup rises to {f3(sp('BPHist1Config','isp_bench','detect'))}"
    "&times;. The 2-bit counter also loses slightly on <i>detect</i> "
    "(4,648 vs. 4,217 events). These opposing trends are exactly the case "
    "for a tournament predictor that chooses per branch between a "
    "history-indexed and a bimodal component [3]."))
add(L.figure(os.path.join(FIG, "fig3_direction.png"),
             "Fig. 3. Direction-misprediction events for direction-predictor "
             "variants on the loop-dominated isp_bench phases."))

add(L.subsection("E", "Hardware Prediction vs. If-Conversion"))
add(L.P(
    "<i>thr_br</i> and <i>thr_bl</i> compute the same result over random "
    "bytes, which defeat any predictor: the default predictor still "
    f"mispredicts {g('BPFullConfig','bp_bench','thr_br','bp_dir_ms'):,} of "
    "the 8,192 data-dependent branches, about 50%. The branch-free "
    "version removes these mispredictions entirely (0.1 MPKI). Yet Fig. 4 "
    "shows it is slower: 100.8k vs. 81.2k cycles with the predictor, and "
    "125.6k vs. 93.8k without it. If-conversion raises the work from about 6 to "
    "11 instructions per element (90k vs. 49k retired instructions), and on a single-issue core every extra instruction "
    "costs a cycle. The branch's expected cost is only 0.5 &times; 3 = 1.5 "
    "cycles per element, compared with about 5 cycles of added work. "
    "If-conversion pays off only when the misprediction penalty exceeds "
    "the extra work, which holds on deep or wide out-of-order cores but "
    "not here."))
add(L.figure(os.path.join(FIG, "fig4_ifconv.png"),
             "Fig. 4. Branchy vs. branch-free (if-converted) threshold "
             "kernel, with and without branch prediction."))

add(L.subsection("F", "Limits: Indirect and Data-Dependent Branches"))
add(L.P(
    "The largest residual costs come from two sources a small predictor "
    "cannot address. <i>interp</i> dispatches through one indirect jump "
    "whose target is random among eight opcodes. A last-target BTB is "
    "right only when consecutive opcodes repeat, so 2,393 of 2,944 "
    "dispatches (81%) still mispredict, close to the 7/8 expected. This "
    "phase would need an indirect-target predictor [13]. <i>bsearch</i> "
    "and <i>qsort</i> keep 58 and 78 direction MPKI because their "
    "comparisons depend on random keys. Even so, the predictor helps them "
    "(1.31&times; and 1.13&times;) by removing every loop and jump "
    "redirect."))

# ============================================================ V. conclusion
add(L.section(5, "Conclusions and Future Work"))
add(L.P(
    "On Rocket's five-stage in-order pipeline, branch prediction is worth "
    f"{isp_tot:.2f}&times; on an image-processing pipeline and "
    f"{bp_tot:.2f}&times; on control-heavy kernels. Its value is captured "
    "by a simple rule: each removed misprediction event saves three cycles. "
    "A BTB alone recovers all jump and return costs for single-call-site "
    "code, the BHT is essential for data-dependent and short-trip-count "
    "branches, and table size is irrelevant from 64 counters and 8 BTB "
    "entries upward. Organization matters: two-bit counters and longer "
    "history help loop-dominated phases but hurt a data-dependent one. "
    "If-conversion, often recommended for unpredictable branches, is a net "
    "loss on this core because the extra instructions cost more than the "
    "three-cycle penalty they avoid."))
add(L.P(
    "The opposing effects of history length motivate our next step: a "
    "tournament predictor (bimodal + gshare + chooser) implemented in "
    "rocket-chip's BTB, evaluated at matched storage. Further directions "
    "include a small indirect-target predictor for interpreter dispatch, "
    "finding the cause of the BTB-only anomaly on <i>downscale</i>, "
    "extending the sweep on <i>bp_bench</i> to every configuration, and "
    "pairing prediction with the faster multiplier and larger caches, "
    "which would raise the fraction of cycles that control hazards account "
    "for."))

# ============================================================ references
add(Spacer(1, 4))
add(Paragraph("R<font size=8>EFERENCES</font>", L.sec))
REFS = [
    "J. E. Smith, &ldquo;A study of branch prediction strategies,&rdquo; in "
    "<i>Proc. 8th Annu. Int. Symp. Computer Architecture (ISCA)</i>, 1981, "
    "pp. 135&ndash;148.",
    "T.-Y. Yeh and Y. N. Patt, &ldquo;Two-level adaptive training branch "
    "prediction,&rdquo; in <i>Proc. 24th Annu. Int. Symp. "
    "Microarchitecture (MICRO)</i>, 1991, pp. 51&ndash;61.",
    "S. McFarling, &ldquo;Combining branch predictors,&rdquo; Digital "
    "Western Research Laboratory, Tech. Note TN-36, Jun. 1993.",
    "D. A. Jim&eacute;nez and C. Lin, &ldquo;Dynamic branch prediction with "
    "perceptrons,&rdquo; in <i>Proc. 7th Int. Symp. High-Performance "
    "Computer Architecture (HPCA)</i>, 2001, pp. 197&ndash;206.",
    "A. Seznec and P. Michaud, &ldquo;A case for (partially) TAgged "
    "GEometric history length branch prediction,&rdquo; <i>J. "
    "Instruction-Level Parallelism</i>, vol. 8, 2006.",
    "K. Asanovic <i>et al.</i>, &ldquo;The Rocket Chip generator,&rdquo; "
    "EECS Dept., Univ. California, Berkeley, Tech. Rep. UCB/EECS-2016-17, "
    "2016.",
    "A. Amid <i>et al.</i>, &ldquo;Chipyard: Integrated design, "
    "simulation, and implementation framework for custom SoCs,&rdquo; "
    "<i>IEEE Micro</i>, vol. 40, no. 4, pp. 10&ndash;21, 2020.",
    "J. K. F. Lee and A. J. Smith, &ldquo;Branch prediction strategies and "
    "branch target buffer design,&rdquo; <i>Computer</i>, vol. 17, no. 1, "
    "pp. 6&ndash;22, 1984.",
    "D. R. Kaeli and P. G. Emma, &ldquo;Branch history table prediction of "
    "moving target branches due to subroutine returns,&rdquo; in <i>Proc. "
    "18th Annu. Int. Symp. Computer Architecture (ISCA)</i>, 1991, "
    "pp. 34&ndash;42.",
    "S.-T. Pan, K. So, and J. T. Rahmeh, &ldquo;Improving the accuracy of "
    "dynamic branch prediction using branch correlation,&rdquo; in "
    "<i>Proc. 5th Int. Conf. Architectural Support for Programming "
    "Languages and Operating Systems (ASPLOS)</i>, 1992, pp. 76&ndash;84.",
    "J. R. Allen, K. Kennedy, C. Porterfield, and J. Warren, "
    "&ldquo;Conversion of control dependence to data dependence,&rdquo; in "
    "<i>Proc. 10th ACM Symp. Principles of Programming Languages "
    "(POPL)</i>, 1983, pp. 177&ndash;189.",
    "A. Seznec, &ldquo;A new case for the TAGE branch predictor,&rdquo; in "
    "<i>Proc. 44th Annu. IEEE/ACM Int. Symp. Microarchitecture "
    "(MICRO)</i>, 2011, pp. 117&ndash;127.",
    "K. Driesen and U. H&ouml;lzle, &ldquo;Accurate indirect branch "
    "prediction,&rdquo; in <i>Proc. 25th Annu. Int. Symp. Computer "
    "Architecture (ISCA)</i>, 1998, pp. 167&ndash;178.",
    "A. Waterman and K. Asanovic, Eds., <i>The RISC-V Instruction Set "
    "Manual, Volume I: Unprivileged ISA</i>, RISC-V International, 2019.",
]
for i, r in enumerate(REFS, 1):
    add(Paragraph(f"[{i}]&nbsp;&nbsp;{r}", L.ref))

L.build(OUT, T, S, "How Much Branch Prediction Does an In-Order RISC-V "
        "Core Need?")
print("wrote", OUT)
