"""aclint behavior testbench generator."""
import json
import pathlib
import sys

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out.mkdir(parents=True, exist_ok=True)
cfg = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
label = cfg.get("label", "")
k = cfg.get("knobs", {})
harts = int(k.get("harts", 1))
profile = str(k.get("profile", "clint"))
ssip = bool(k.get("ssip", False))
mtime_pause = bool(k.get("mtimePause", False))

cap_val = harts | ((1 if ssip else 0) << 8) | ((1 if mtime_pause else 0) << 9) | ((1 if profile == "aclint" else 0) << 10)

CMP = 6
second = harts >= 2

if second:
    arr_setup = "      2: wr(16'h4008, 32'h00007777);"
    arr_check = """  rule checkArr (ph == CheckArr);
    let x <- d.regs.access(RegReq { addr: 16'h4000, write: False, wdata: 0, wstrb: 4'hF });
    if (x.rdata != 32'h00000006) begin
      $display("FAIL mtimecmp[0] is %08h, want 00000006 (the array aliases)", x.rdata);
      bad <= True;
    end
    ph <= WaitTip;
  endrule
"""
    msip_second = """      4: wr(16'h0004, 1);
      5: action
           Bool wrong = False;
           if ((msipSeen[1] & 2) == 0) begin
             $display("FAIL msip[1] did not reach the pin: %02h", msipSeen[1]);
             wrong = True;
           end
           if ((msipSeen[1] & 1) != 0) begin
             $display("FAIL msip[0] came back on its own: %02h", msipSeen[1]);
             wrong = True;
           end
           if (wrong) bad <= True;
         endaction
"""
else:
    arr_setup = "      2: noAction;"
    arr_check = """  rule checkArr (ph == CheckArr);
    ph <= WaitTip;
  endrule
"""
    msip_second = "      4: noAction;\n      5: noAction;\n"

if ssip:
    ssip_route = """     13: wr(16'hC004, 1);
     14: noAction;
     15: action
           if (ssipSeen[0] != 2) begin
             $display("FAIL setssip[1] landed on %02h, want 02", ssipSeen[0]);
             bad <= True;
           end
         endaction
""" if second else ""
    ssip_check = """      6: wr(16'hC000, 1);
      7: noAction;
      8: action
           if ((ssipSeen[0] & 1) == 0) begin
             $display("FAIL setssip[0] was written but no edge came out: %02h", ssipSeen[0]);
             bad <= True;
           end
           ssipSeen[0] <= 0;
         endaction
      9: action
           let x <- d.regs.access(RegReq { addr: 16'hC000, write: False, wdata: 0, wstrb: 4'hF });
           if (x.rdata != 0) begin
             $display("FAIL setssip reads %08h, the spec says it always reads 0", x.rdata);
             bad <= True;
           end
         endaction
     10: wr(16'hC000, 0);
     11: noAction;
     12: action
           if (ssipSeen[0] != 0) begin
             $display("FAIL an edge appeared without a one being written: %02h", ssipSeen[0]);
             bad <= True;
           end
         endaction
""" + ssip_route
else:
    ssip_check = """      6: wr(16'hC000, 1);
      7: action
           if (ssipSeen[0] != 0) begin
             $display("FAIL ssip is off but the pin went high: %02h", ssipSeen[0]);
             bad <= True;
           end
         endaction
"""

cmp0_check = """     16: wr(16'h4000, 0);
     17: wr(16'h4004, 0);
     18: action
           if ((mtipSeen[1] & 1) == 0) begin
             $display("FAIL mtimecmp is 0 and mtime has run, yet mtip is low: %02h", mtipSeen[1]);
             bad <= True;
           end
         endaction
"""

pause_rules = ("""
  Reg#(Bit#(8)) pStep <- mkReg(0);
  Reg#(Bit#(32)) snap1 <- mkReg(0);
  rule pauseTest (ph == PauseTest);
    case (pStep)
      0: wr(16'hC100, 1); // stop mtime
      1: action
           let x <- d.regs.access(RegReq { addr: 16'hBFF8, write: False, wdata: 0, wstrb: 4'hF });
           snap1 <= x.rdata;
         endaction
      20: action
           let x <- d.regs.access(RegReq { addr: 16'hBFF8, write: False, wdata: 0, wstrb: 4'hF });
           if (x.rdata != snap1) begin
             $display("FAIL mtime advanced while paused: %08h -> %08h", snap1, x.rdata);
             bad <= True;
           end
         endaction
      21: wr(16'hC100, 0); // resume mtime
      40: action
           let x <- d.regs.access(RegReq { addr: 16'hBFF8, write: False, wdata: 0, wstrb: 4'hF });
           if (x.rdata <= snap1) begin
             $display("FAIL mtime did not resume after unpause: %08h -> %08h", snap1, x.rdata);
             bad <= True;
           end
         endaction
      default: noAction;
    endcase
    if (pStep > 42) begin ph <= IdCheck; pStep <= 0; end
    else pStep <= pStep + 1;
  endrule
""" if mtime_pause else "")

after_torn = "PauseTest" if mtime_pause else "IdCheck"
pause_phase = "PauseTest, " if mtime_pause else ""

txt = f'''package Aclint{label}Tb;

import Vector::*;
import RegIf::*;
import Aclint::*;

typedef enum {{ Setup, CheckArr, WaitTip, Msip, Torn, CheckTorn, {pause_phase}IdCheck, Done }}
  Phase deriving (Bits, Eq);

(* synthesize *)
module mkAclint{label}Tb(Empty);
  AclintIfc#(16, 32, {harts}) d <- mkAclint(AclintCfg {{
      profile: "{profile}",
      ssip: {"True" if ssip else "False"},
      mtimePause: {"True" if mtime_pause else "False"} }});

  Reg#(Phase)    ph   <- mkReg(Setup);
  Reg#(Bit#(8))  s    <- mkReg(0);
  Reg#(Bit#(32)) cyc  <- mkReg(0);
  Reg#(Bool)     bad  <- mkReg(False);
  Reg#(Bit#(3))  tdiv <- mkReg(0);
  Reg#(Bit#(1))  tck  <- mkReg(0);
  Reg#(Bit#({harts})) mtipSeen[2] <- mkCReg(2, 0);
  Reg#(Bit#({harts})) msipSeen[2] <- mkCReg(2, 0);
  Reg#(Bit#({harts})) ssipSeen[2] <- mkCReg(2, 0);
  Reg#(Bit#(8))  t   <- mkReg(0);
  Reg#(Bit#(32)) lo1 <- mkReg(0);
  Reg#(Bit#(32)) hi1 <- mkReg(0);
  Reg#(Bit#(32)) lo2 <- mkReg(0);
  Reg#(Bit#(32)) hi2 <- mkReg(0);

  rule pins;
    if (tdiv == 3) begin tdiv <= 0; tck <= ~tck; end
    else tdiv <= tdiv + 1;
    d.pins.tick(tck);
    mtipSeen[0] <= d.mtip;
    msipSeen[0] <= d.msip;
  endrule

  rule sswi;
    ssipSeen[1] <= ssipSeen[1] | d.setssip;
  endrule

  rule tick_;
    cyc <= cyc + 1;
    if (cyc > 40000) begin
      $display("TIMEOUT in phase %0d", pack(ph));
      $finish(1);
    end
  endrule

  function Action wr(Bit#(16) a, Bit#(32) v) = action
    let _ <- d.regs.access(RegReq {{ addr: a, write: True, wdata: v, wstrb: 4'hF }});
  endaction;

  rule setup (ph == Setup);
    case (s)
      0: wr(16'h4000, {CMP});
      1: wr(16'h4004, 0);
{arr_setup}
      default: ph <= CheckArr;
    endcase
    if (s < 3) s <= s + 1; else s <= 0;
  endrule

{arr_check}
  rule waitTip (ph == WaitTip);
    if ((mtipSeen[1] & 1) == 1) ph <= Msip;
  endrule

  rule msip_ (ph == Msip);
    case (s)
      0: wr(16'h0000, 1);
      1: action
           if ((msipSeen[1] & 1) == 0) begin
             $display("FAIL msip[0] did not reach the pin: %02h", msipSeen[1]);
             bad <= True;
           end
         endaction
      2: wr(16'h0000, 0);
      3: action
           if ((msipSeen[1] & 1) != 0) begin
             $display("FAIL msip[0] stayed high after being cleared: %02h", msipSeen[1]);
             bad <= True;
           end
         endaction
{msip_second}{ssip_check}{cmp0_check}      default: ph <= Torn;
    endcase
    if (s < 25) s <= s + 1; else s <= 0;
  endrule

  rule torn (ph == Torn);
    case (t)
      0:  wr(16'hBFFC, 0);
      1:  wr(16'hBFF8, 32'hFFFFFFFD);
      2:  action
            let x <- d.regs.access(RegReq {{ addr: 16'hBFF8, write: False, wdata: 0, wstrb: 4'hF }});
            lo1 <= x.rdata;
          endaction
      50: action
            let x <- d.regs.access(RegReq {{ addr: 16'hBFFC, write: False, wdata: 0, wstrb: 4'hF }});
            hi1 <= x.rdata;
          endaction
      52: action
            let x <- d.regs.access(RegReq {{ addr: 16'hBFF8, write: False, wdata: 0, wstrb: 4'hF }});
            lo2 <= x.rdata;
          endaction
      54: action
            let x <- d.regs.access(RegReq {{ addr: 16'hBFFC, write: False, wdata: 0, wstrb: 4'hF }});
            hi2 <= x.rdata;
          endaction
      default: noAction;
    endcase
    if (t > 56) ph <= CheckTorn;
    else t <= t + 1;
  endrule

  rule checkTorn (ph == CheckTorn);
    Bool wrong = False;
    if (lo1 < 32'hFFFFFFFD) begin
      $display("FAIL the low word read back %08h, the counter never got near the edge", lo1);
      wrong = True;
    end
    if (hi1 != 0) begin
      $display("FAIL a 64 bit read tore: low %08h then high %08h, a moment that never was", lo1, hi1);
      wrong = True;
    end
    if (hi2 != 1) begin
      $display("FAIL the shadow never moved on: second pair reads %08h %08h", lo2, hi2);
      wrong = True;
    end
    if (wrong) bad <= True;
    ph <= {after_torn};
  endrule
{pause_rules}
  Reg#(Bit#(4)) idStep <- mkReg(0);
  rule idCheck (ph == IdCheck);
    case (idStep)
      0: begin
        let x <- d.regs.access(RegReq {{ addr: 16'hFFF4, write: False, wdata: 0, wstrb: 4'hF }});
        if (x.rdata != 32'h0600_0012) begin $display("FAIL arch_id %08h", x.rdata); bad <= True; end
      end
      1: begin
        let x <- d.regs.access(RegReq {{ addr: 16'hFFF8, write: False, wdata: 0, wstrb: 4'hF }});
        if (x.rdata != 32'h{cap_val:08X}) begin $display("FAIL cap %08h want {cap_val:08X}", x.rdata); bad <= True; end
      end
      2: begin
        let x <- d.regs.access(RegReq {{ addr: 16'hFFFC, write: False, wdata: 0, wstrb: 4'hF }});
        if (x.rdata != 32'h0001_0000) begin $display("FAIL version %08h", x.rdata); bad <= True; end
      end
      default: ph <= Done;
    endcase
    if (idStep < 3) idStep <= idStep + 1;
  endrule

  rule fin (ph == Done);
    if (bad) $display("FAILED");
    else $display("PASS aclint: harts={harts} ssip={ssip} mtimePause={mtime_pause}");
    $finish(bad ? 1 : 0);
  endrule
endmodule

endpackage
'''

(out / f"Aclint{label}Tb.bsv").write_text(txt, encoding="utf-8")
print(f"  aclint tb ready: harts={harts} ssip={ssip} mtimePause={mtime_pause}")
