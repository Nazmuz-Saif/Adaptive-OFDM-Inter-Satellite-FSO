#!/usr/bin/env python3
"""
run_case.py - Modular runner for single cases and single sweeps.
Usage:
    python run_case.py --case 1          (Runs Case 1: Hop 1 / 1000 km / 64-QAM)
    python run_case.py --case 2          (Runs Case 2: Hop 2 / 2000 km / 16-QAM)
    python run_case.py --case 3          (Runs Case 3: Hop 3 / 3000 km / QPSK)
    python run_case.py --sweep           (Runs 100-1000 km Distance Sweep)
    python run_case.py --excel           (Exports/Updates Excel sheet)
"""

import sys
import os
import argparse

ROOT = r"E:\Networking thesis Model\Adaptive Modulation-Based OFDM\Matlab Code"
sys.path.append(ROOT)

ap = argparse.ArgumentParser(description="Single-case runner")
ap.add_argument("--case", type=int, choices=[1, 2, 3], help="Run specific case (1, 2, or 3)")
ap.add_argument("--sweep", action="store_true", help="Run 100 km to 1000 km distance sweep")
ap.add_argument("--excel", action="store_true", help="Generate Excel datasheet")
args = ap.parse_args()

if args.case == 1:
    print("\n[+] Running SINGLE CASE: Case 1 (Hop 1 / 1000 km / 64-QAM / 400 Gb/s)...")
    import generate_all_case_figures
    fig_path = os.path.join(ROOT, "figures", "Case1_Hop1_64QAM", "Case 1_01_Received_Constellation_64-QAM.png")
    print(f"[+] Case 1 completed! Figure saved: {fig_path}")
    if sys.platform == "win32":
        os.system(f'start "" "{fig_path}"')

elif args.case == 2:
    print("\n[+] Running SINGLE CASE: Case 2 (Hop 2 / 2000 km / 16-QAM / 266.7 Gb/s)...")
    import generate_all_case_figures
    fig_path = os.path.join(ROOT, "figures", "Case2_Hop2_16QAM", "Case 2_01_Received_Constellation_16-QAM.png")
    print(f"[+] Case 2 completed! Figure saved: {fig_path}")
    if sys.platform == "win32":
        os.system(f'start "" "{fig_path}"')

elif args.case == 3:
    print("\n[+] Running SINGLE CASE: Case 3 (Hop 3 / 3000 km / QPSK / 133.3 Gb/s)...")
    import generate_all_case_figures
    fig_path = os.path.join(ROOT, "figures", "Case3_Hop3_QPSK", "Case 3_01_Received_Constellation_QPSK.png")
    print(f"[+] Case 3 completed! Figure saved: {fig_path}")
    if sys.platform == "win32":
        os.system(f'start "" "{fig_path}"')

elif args.sweep:
    print("\n[+] Running SINGLE SWEEP: 100 km to 1000 km Distance Sweep...")
    import generate_focused_dataset_and_graphs
    fig_path = os.path.join(ROOT, "figures", "01_distance_sweep_100_1000km_white.png")
    print(f"[+] Distance sweep completed! Figure saved: {fig_path}")
    if sys.platform == "win32":
        os.system(f'start "" "{fig_path}"')

elif args.excel:
    print("\n[+] Running EXCEL GENERATION ONLY...")
    import export_excel
    excel_path = os.path.join(ROOT, "OptiSystem_MultiHop_MultiMod_Datasheet.xlsx")
    print(f"[+] Excel generated: {excel_path}")
    if sys.platform == "win32":
        os.system(f'start "" "{excel_path}"')

else:
    ap.print_help()
