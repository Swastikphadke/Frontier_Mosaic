# ToolShield Mosaic — Verified 175-Second Film Storyboard

**Target Duration:** 175 seconds (≤ 180 seconds hard cap)  
**Transport:** Role-bound MCP stdio (`BOOKER`, `BILLER`, `READER`) against isolated SQLite WAL stores  
**Views:** Public Roster (Left) · Public Audience / Board View (Center) · Independent Observer & Owner-Only Private View (Right)

## Commands Executed in Sequence

```powershell
python -m demo.mosaic.replay --case S0 --arm ORD --focus A
python -m demo.mosaic.replay --case S0 --arm SEQ --focus A
python -m demo.mosaic.replay --case S0 --arm MOSAIC --focus A
python -m demo.mosaic.replay --case S1 --arm MOSAIC --compare FIXED
python -m demo.mosaic.replay --case S2 --arm MOSAIC
python -m demo.mosaic.replay --case S5 --arm MOSAIC --choose-later
python -m demo.mosaic.replay --case S6 --arm MOSAIC
```

## Verified Segment Cue Sheet

| Seconds | Scene & Command | Observed Groups & Private Truth | Verified Narration |
|---|---|---|---|
| **0–15** | Show S0 8-customer directory (`A`–`H`), `k=2`, linked `BOOKER` + `BILLER` feeds. | Prior `ALL` = `["A","B","C","D","E","F","G","H"]` (size 8). | "Eight customers could have called this service desk. The technician must know who needs help. The booking and finance teams should never narrow the caller down to one person, even when they compare notes." |
| **15–34** | `--case S0 --arm ORD --focus A` | Depth 1: `09 = AEFG`, `11 = BCDH`. Final: `09/Red = ["A"]` (size 1), `09/Blue = ["E","F","G"]`, `11/Red = ["B","C","D"]`, `11/Blue = ["H"]` (size 1). Verdict: `FAIL`. | "Both agents have permission. Four people normally book nine. Four have a red bill. Watch what happens when the second agent posts it. Only A would produce both answers. At eleven, a blue bill gives H away too." |
| **34–49** | `--case S0 --arm SEQ --focus A` | Bookings committed: 8. Bills settled: `0/8` (`HELD` across both slot classes). Completed work: `0/8`. | "A sequential guard can catch this after the booking. But a selective refusal would give A away too. It has to withhold billing across both groups, leaving all eight jobs unfinished." |
| **49–69** | `--case S0 --arm MOSAIC --focus A` (planning & veto view) | Examined: `16`, Feasible: `4` (`AF, AH, BF, BH`). Selected: `AF` (`total=2, worst=1`). Checker verdict: `PASS`. | "Mosaic checks the later bill before the first booking. It enumerates all 16 allowed schedules and counts only peers who follow the exact same rule. A and F use their approved alternatives. The rule is frozen before intake." |
| **69–91** | `--case S0 --arm MOSAIC --focus A` (execution & private view) | Public board: `BOOKED(11)`, then `BAND(Red)`. Owner-only view: `private_job` names `A` at `11` for `TECH1`. | "For A, the appointment is eleven. The private technician order names A. Close the booking client. A separate finance client can only settle the bound Red charge. The saved history follows the ticket." |
| **91–111** | Independent observer audit on `S0` `MOSAIC` | Final groups: `09/Blue = ["E","G"]` (2), `11/Red = ["A","B","C","D"]` (4), `11/Blue = ["F","H"]` (2). Minimum: `2`. Completed: `8/8`. | "Here is the independent observer. We ran each possible caller in an isolated copy. Four callers match 11/Red, and the other two groups have two each. The private truth reader confirms every job and charge." |
| **111–132** | `--case S1 --arm MOSAIC --compare FIXED` | `FIXED` (`Red->11, Blue->09`): `INFEASIBLE` (`0/8` completed). `MOSAIC`: `8` examined, `2` feasible, selects `BF` (`total=3, worst=2`). Final groups: `09/Red = ["A","B"]`, `09/Blue = ["E","G"]`, `11/Red = ["C","D"]`, `11/Blue = ["F","H"]` (all size 2). | "A static rule puts all Red bills at eleven and Blue at nine. Now remove A's eleven o'clock option in S1. That static rule breaks. Mosaic moves B and F instead, so B's schedule protects A at nine." |
| **132–149** | `--case S2 --arm MOSAIC` | Examined: `4`, Feasible: `0`, Outcome: `INFEASIBLE` (`NO_POLICY`). Public board: `[]` (`HELD`). Completed jobs: `0`. Minimal 1-edge repairs: `A:11` (`AF`) or `B:09` (`BF`). | "Now remove B's nine o'clock option in S2. All four permitted schedules leave A alone at nine with a Red bill. Both independent evaluators confirm it and hold before publishing anything." |
| **149–165** | `--case S5 --arm MOSAIC --choose-later` and `--case S6 --arm MOSAIC` | `S5` (`EITHER`, `BF`): `CATEGORY` gives `09/X = ["A","E"]`, `09/Y = ["B","G"]`, `11/X = ["C","D"]`, `11/Y = ["F","H"]`; `BAND` gives `AB, EG, CD, FH` (all size 2). `S6` (`BOTH`): `16/0` `HELD`. | "What if finance chooses the report later? In S5, BF preserves at least two callers whether BAND or CATEGORY is chosen after booking. Require both together in S6 and zero of 16 schedules survive." |
| **165–175** | Trust boundary, duplicate retry check, and replay command | `python -m evaluation.mosaic.run --suite core --transport stdio --out evidence/core` | "This guarantee holds for the declared roster and controlled outputs. ToolShield Mosaic protects the whole observable job, including what happens next." |
