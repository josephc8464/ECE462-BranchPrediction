// ECE 462/562 project - branch predictor configurations built on BaselineConfig
//
// Every config here is BaselineConfig with exactly one thing changed: the
// tile's `btb` parameter. Caches, MulDiv, FPU, perf counters stay identical,
// so any cycle difference vs. BaselineConfig is due to the predictor alone.
//
// In Rocket all three structures live under one parameter:
//   BTBParams(
//     nEntries   = 28,              // BTB entries (target prediction)
//     nMatchBits = 14,              // tag bits per entry
//     nPages     = 6,               // page-number sharing table
//     nRAS       = 6,               // return-address stack depth
//     bhtParams  = Some(BHTParams(  // direction predictor (gshare-style)
//       nEntries      = 512,
//       counterLength = 1,          // bits per saturating counter
//       historyLength = 8,          // global history length
//       historyBits   = 3)))        // history bits hashed into the index
// Confirm the default values values above in generators/rocket-chip/src/main/scala/rocket/BTB.scala
//
// Build from chipyard/sims/verilator:
//   make CONFIG=BPFullConfig
//
package chipyard     //This places all of these classes in the chipyard package

//import Chipyard/Rocket classes needed to construct and modify the processor configuration
import org.chipsalliance.cde.config._
import freechips.rocketchip.subsystem._
import freechips.rocketchip.rocket._
import freechips.rocketchip.tile._


// Replace the `btb` field of every Rocket tile already in the config.
// Must sit to the LEFT of BaselineConfig so it sees the baseline tile.
class WithProjBranchPredictor(btb: BTBParams) extends Config((site, here, up) => {
  case TilesLocated(InSubsystem) => up(TilesLocated(InSubsystem), site) map {
    case tp: RocketTileAttachParams =>
      tp.copy(tileParams = tp.tileParams.copy(btb = Some(btb)))
    case other => other
  }
})

// ---------------------------------------------------------------------------
// E1: component ablation
// ---------------------------------------------------------------------------

/** BTB only: predicts targets of taken branches/jumps, no RAS, no BHT. */
class BPBtbOnlyConfig extends Config(
  new WithProjBranchPredictor(BTBParams(nRAS = 0, bhtParams = None)) ++
  new BaselineConfig)

/** BTB + RAS: adds return prediction, still no direction predictor. */
class BPBtbRasConfig extends Config(
  new WithProjBranchPredictor(BTBParams(bhtParams = None)) ++
  new BaselineConfig)

/** BTB + RAS + BHT with Rocket's default parameters. */
class BPFullConfig extends Config(
  new WithProjBranchPredictor(BTBParams()) ++
  new BaselineConfig)

// ---------------------------------------------------------------------------
// E2: parameter sweep examples - copy and change one field at a time
// ---------------------------------------------------------------------------

/** Default predictor, 2-bit saturating counters instead of 1-bit. */
class BPFull2bitConfig extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(counterLength = 2)))) ++
  new BaselineConfig)

/** Small BTB (8 entries) to find where target prediction saturates. */
class BPBtb8Config extends Config(
  new WithProjBranchPredictor(BTBParams(nEntries = 8)) ++
  new BaselineConfig)

/** Large BTB (64 entries). */
class BPBtb64Config extends Config(
  new WithProjBranchPredictor(BTBParams(nEntries = 64)) ++
  new BaselineConfig)

/** Small BHT (64 counters). */
class BPBht64Config extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(nEntries = 64)))) ++
  new BaselineConfig)

/** Large BHT (2048 counters). */
class BPBht2048Config extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(nEntries = 2048)))) ++
  new BaselineConfig)

/** (Almost) no global history: 1 history bit in the index. */
class BPHist1Config extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(historyLength = 1, historyBits = 1)))) ++
  new BaselineConfig)

/** More history in the index: 8 history bits hashed into 6 index bits. */
class BPHist6Config extends Config(
  new WithProjBranchPredictor(BTBParams(
    bhtParams = Some(BHTParams(historyBits = 6)))) ++
  new BaselineConfig)
