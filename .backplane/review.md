# Design review

issues · scope save · 2 must change, 1 should, 27 notes

## Must change

- **J2 (HTT-BM0924-0408-G01) is out of stock: 1 needed** (bom: J2) Checked 1796313773. Fix: Choose an alternative in stock (pcbparts jlc_find_alternatives) and update the MPN.
- **U6 (CST816S) is out of stock: 1 needed** (bom: U6) Checked 1795961089. Fix: Choose an alternative in stock (pcbparts jlc_find_alternatives) and update the MPN.

## Should

- **The fab's limits are not in the project's DRC rules** (fab: boards/wifi-uart/wifi-uart.kicad_dru) DRC does not check the board against the fab: tracks, holes, rings and clearances the fab cannot make pass unseen. Fix: Call fab_profile with action "drc" (the Fab panel's Write): it writes the fab's section and keeps every rule of the project's own.

## Notes

- **Board setup minimum min_clearance is 0.0 mm, the fab's is 0.09 mm** (fab) Source: https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-03. The fab's section in the DRC rules already checks it; raising the board setup's own minimum keeps it if the section is ever removed. Fix: The person applies it from the Fab panel (Apply); an agent names it, never changes the board setup itself.
- **Board setup minimum min_text_height is 0.8 mm, the fab's is 1.0 mm** (fab) Source: https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-03. The fab's section in the DRC rules already checks it; raising the board setup's own minimum keeps it if the section is ever removed. Fix: The person applies it from the Fab panel (Apply); an agent names it, never changes the board setup itself.
- **Board setup minimum min_text_thickness is 0.08 mm, the fab's is 0.15 mm** (fab) Source: https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-03. The fab's section in the DRC rules already checks it; raising the board setup's own minimum keeps it if the section is ever removed. Fix: The person applies it from the Fab panel (Apply); an agent names it, never changes the board setup itself.
- **No Gerber and drill files in mfg/ yet** (outputs) A buy thread exports them when it orders; nothing to check before. Fix: Export Gerbers and drill files into mfg/<date>/ (kicad-cli pcb export gerbers / drill).
- **BT1 (PH2.0-2P-LT) is an extended part of the fab's stock** (bom: BT1) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **C1, C2, C18, C20 (CL10A226MO7JZNC) is an extended part of the fab's stock** (bom: C1, C2, C18, C20) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **C5, C7, C22 (CL10B105KA8NNNC) is an extended part of the fab's stock** (bom: C5, C7, C22) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **C27, C28 (CC0603JRNPO9BN102) is an extended part of the fab's stock** (bom: C27, C28) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **D4, D5, D6, D7 (19-213/R6C-AP1Q2B/5T) is an extended part of the fab's stock** (bom: D4, D5, D6, D7) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **D8, D9 (BAT54S) is an extended part of the fab's stock** (bom: D8, D9) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **J1 (KH-TYPE-C-16P) is an extended part of the fab's stock** (bom: J1) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **J2 (HTT-BM0924-0408-G01) is an extended part of the fab's stock** (bom: J2) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **J4 (TF-123-ARP9H17) is an extended part of the fab's stock** (bom: J4) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **J5 (PH2.0-4PWT) is an extended part of the fab's stock** (bom: J5) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **L2 (CY43-4.7UH) is an extended part of the fab's stock** (bom: L2) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **Q2, Q4 (SI2305) is an extended part of the fab's stock** (bom: Q2, Q4) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **Q3 (AO3401A) is an extended part of the fab's stock** (bom: Q3) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **SW1 (SH-3x4x2.5BA-2.5N) is an extended part of the fab's stock** (bom: SW1) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **SW2 (SH-3x4x2.5BA-2.5N) is an extended part of the fab's stock** (bom: SW2) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **SW3 (SH-3x4x2.5BA-2.5N) is an extended part of the fab's stock** (bom: SW3) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **SW4 (SH-3x4x2.5BA-2.5N) is an extended part of the fab's stock** (bom: SW4) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **SW5 (SH-3x4x2.5BA-2.5N) is an extended part of the fab's stock** (bom: SW5) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **U1 (ESPC5-32-H4) is an extended part of the fab's stock** (bom: U1) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **U3 (RT9013-33GB-MS) is an extended part of the fab's stock** (bom: U3) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **U4 (SX1308) is an extended part of the fab's stock** (bom: U4) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **U5 (RCLAMP0522P) is an extended part of the fab's stock** (bom: U5) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).
- **U6 (CST816S) is an extended part of the fab's stock** (bom: U6) The fab charges a loading fee per extended part. Fix: A basic or preferred equivalent saves the fee (pcbparts jlc_find_alternatives).

## Not checked

- Fab options and board size: the board has no fab file (<name>.fab.json) to check
- BOM stock: 5 lines not checked (no lookup key or no answer)
- DRC and ERC: run beside the design (the Checks panel); a full review waits for them fresh
- Agent-judged checks (datasheets against footprints): on demand and before an order
