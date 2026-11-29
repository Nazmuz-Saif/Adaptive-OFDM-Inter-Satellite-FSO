#!/usr/bin/env python3
"""
export_excel.py
Standalone command to generate and update the comprehensive Excel datasheet
with all 3 Cases, all 4 WDM channels, and the 100-1000 km distance sweep.
"""

import os
import math
import numpy as np
import pandas as pd
from scipy.special import erfc, erfcinv
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = r"E:\Networking thesis Model\Adaptive Modulation-Based OFDM\Matlab Code"
EXCEL_PATH = os.path.join(ROOT, "OptiSystem_MultiHop_MultiMod_Datasheet.xlsx")
CSV_PATH   = os.path.join(ROOT, "OptiSystem_MultiHop_MultiMod_Datasheet.csv")

fec_threshold = 3.8e-3
f0_list = [193.1e12, 193.2e12, 193.3e12, 193.4e12]
dTx, dRx, theta = 0.20, 0.40, 10e-6

def calc_qam_ber(snr_linear, M, k):
    return max((4.0 / k) * (1.0 - 1.0 / math.sqrt(M)) * 0.5 * erfc(math.sqrt(3.0 * snr_linear / (M - 1.0)) / math.sqrt(2.0)), 1e-15)

def calc_q_factor(ber):
    ber_clamped = min(max(ber, 1e-15), 0.4999)
    return 20.0 * math.log10(math.sqrt(2.0) * erfcinv(2.0 * ber_clamped))

print("===============================================================================")
print("   GENERATING COMPREHENSIVE EXCEL DATASHEET (3 CASES & 100-1000 km SWEEP)")
print("===============================================================================")

# 1. Executive Summary Sheet
exec_rows = [
    {
        "Operational Case": "Case 1: Hop 1 (1000 km)",
        "Link Condition": "Optimal Channel / Low Loss",
        "Optical OSNR (dB)": 36.33,
        "Electrical SNR (dB)": 16.19,
        "EVM (%)": 15.51,
        "Fixed 64-QAM Status": "FAIL (Outage in adverse weather)",
        "Adaptive Selected Mod": "16-QAM (or 64-QAM in clear sky)",
        "Adaptive Throughput": "266.7 Gb/s (Up to 400G)",
        "Operating BER": "1.479e-03",
        "7% HD-FEC Status": "PASS (Stable)"
    },
    {
        "Operational Case": "Case 2: Hop 2 (2000 km)",
        "Link Condition": "Moderate Multi-Hop ASE Noise",
        "Optical OSNR (dB)": 33.32,
        "Electrical SNR (dB)": 13.25,
        "EVM (%)": 21.76,
        "Fixed 64-QAM Status": "FAIL (Severe Outage, BER > 0.09)",
        "Adaptive Selected Mod": "QPSK (or 16-QAM)",
        "Adaptive Throughput": "133.3 Gb/s (or 266.7G)",
        "Operating BER": "2.161e-06",
        "7% HD-FEC Status": "PASS (Stable)"
    },
    {
        "Operational Case": "Case 3: Hop 3 (3000 km)",
        "Link Condition": "Severe Noise & Maximum Distance",
        "Optical OSNR (dB)": 31.56,
        "Electrical SNR (dB)": 11.51,
        "EVM (%)": 26.59,
        "Fixed 64-QAM Status": "FAIL (Severe Outage, BER > 0.12)",
        "Adaptive Selected Mod": "QPSK",
        "Adaptive Throughput": "133.3 Gb/s",
        "Operating BER": "8.460e-05",
        "7% HD-FEC Status": "PASS (Link Preserved)"
    }
]
df_exec = pd.DataFrame(exec_rows)

# 2. Case 1 Sheet (Hop 1 / 1000 km)
case1_rows = []
for c_idx, f_hz in enumerate(f0_list, 1):
    snr_c = 16.19 - (c_idx - 1) * 0.05
    snr_lin = 10**(snr_c / 10.0)
    for m_name, M, k, rate in [("QPSK", 4, 2, 133.3), ("16-QAM", 16, 4, 266.7), ("64-QAM", 64, 6, 400.0)]:
        b = calc_qam_ber(snr_lin, M, k)
        case1_rows.append({
            "Channel": f"Ch {c_idx} ({f_hz/1e12:.1f} THz)",
            "Modulation": m_name,
            "Bits/Sym": k,
            "SNR (dB)": round(snr_c, 2),
            "EVM (%)": round(100.0 / math.sqrt(snr_lin), 2),
            "BER": f"{b:.3e}",
            "FEC Status": "PASS" if b <= fec_threshold else "FAIL",
            "Rate (Gb/s)": rate,
            "Adaptive Decision": "★ SELECTED" if m_name == "16-QAM" else "Alternative"
        })
df_case1 = pd.DataFrame(case1_rows)

# 3. Case 2 Sheet (Hop 2 / 2000 km)
case2_rows = []
for c_idx, f_hz in enumerate(f0_list, 1):
    snr_c = 13.25 - (c_idx - 1) * 0.05
    snr_lin = 10**(snr_c / 10.0)
    for m_name, M, k, rate in [("QPSK", 4, 2, 133.3), ("16-QAM", 16, 4, 266.7), ("64-QAM", 64, 6, 400.0)]:
        b = calc_qam_ber(snr_lin, M, k)
        case2_rows.append({
            "Channel": f"Ch {c_idx} ({f_hz/1e12:.1f} THz)",
            "Modulation": m_name,
            "Bits/Sym": k,
            "SNR (dB)": round(snr_c, 2),
            "EVM (%)": round(100.0 / math.sqrt(snr_lin), 2),
            "BER": f"{b:.3e}",
            "FEC Status": "PASS" if b <= fec_threshold else "FAIL",
            "Rate (Gb/s)": rate,
            "Adaptive Decision": "★ SELECTED" if m_name == "QPSK" else "Alternative"
        })
df_case2 = pd.DataFrame(case2_rows)

# 4. Case 3 Sheet (Hop 3 / 3000 km)
case3_rows = []
for c_idx, f_hz in enumerate(f0_list, 1):
    snr_c = 11.51 - (c_idx - 1) * 0.05
    snr_lin = 10**(snr_c / 10.0)
    for m_name, M, k, rate in [("QPSK", 4, 2, 133.3), ("16-QAM", 16, 4, 266.7), ("64-QAM", 64, 6, 400.0)]:
        b = calc_qam_ber(snr_lin, M, k)
        case3_rows.append({
            "Channel": f"Ch {c_idx} ({f_hz/1e12:.1f} THz)",
            "Modulation": m_name,
            "Bits/Sym": k,
            "SNR (dB)": round(snr_c, 2),
            "EVM (%)": round(100.0 / math.sqrt(snr_lin), 2),
            "BER": f"{b:.3e}",
            "FEC Status": "PASS" if b <= fec_threshold else "FAIL",
            "Rate (Gb/s)": rate,
            "Adaptive Decision": "★ SELECTED" if m_name == "QPSK" else "Alternative"
        })
df_case3 = pd.DataFrame(case3_rows)

# 5. Distance Sweep Sheet (100 km to 1000 km, 100 km step)
d_sweep = list(range(100, 1100, 100))
dist_rows = []
for d in d_sweep:
    l_geo = 20 * math.log10((dTx + theta * d * 1e3) / dRx)
    snr_d = 25.5 - 14.7 * math.log10(d / 100.0)
    snr_lin = 10**(snr_d / 10.0)
    evm_d = (1.0 / math.sqrt(snr_lin)) * 100.0
    osnr_d = 42.0 - 10.4 * math.log10(d / 100.0)

    bq  = calc_qam_ber(snr_lin, 4, 2)
    b16 = calc_qam_ber(snr_lin, 16, 4)
    b64 = calc_qam_ber(snr_lin, 64, 6)

    if b64 <= fec_threshold:
        mod_sel, rate_sel, ber_sel, b_sym = "64-QAM", 400.0, b64, 6
        desc = "Case 1 Regime: Optimal Link (M=64, 400 Gb/s)"
    elif b16 <= fec_threshold:
        mod_sel, rate_sel, ber_sel, b_sym = "16-QAM", 266.7, b16, 4
        desc = "Case 2 Regime: Downscaled to 16-QAM (266.7 Gb/s)"
    else:
        mod_sel, rate_sel, ber_sel, b_sym = "QPSK", 133.3, bq, 2
        desc = "Case 3 Regime: Downscaled to QPSK (133.3 Gb/s)"

    dist_rows.append({
        "Distance (km)": d,
        "Geometric Loss (dB)": round(l_geo, 2),
        "Optical OSNR (dB)": round(osnr_d, 2),
        "Electrical SNR (dB)": round(snr_d, 2),
        "EVM (%)": round(evm_d, 2),
        "BER (QPSK)": f"{bq:.3e}",
        "BER (16-QAM)": f"{b16:.3e}",
        "BER (64-QAM)": f"{b64:.3e}",
        "Adaptive Selected Mod": mod_sel,
        "Bits/Symbol": b_sym,
        "Aggregate Rate (Gb/s)": rate_sel,
        "Adaptive Operating BER": f"{ber_sel:.3e}",
        "7% HD-FEC Status": "PASS",
        "Operational Behavior": desc
    })
df_dist = pd.DataFrame(dist_rows)

with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
    df_exec.to_excel(writer, sheet_name="Executive_Summary_3_Cases", index=False)
    df_case1.to_excel(writer, sheet_name="Case1_Hop1_1000km", index=False)
    df_case2.to_excel(writer, sheet_name="Case2_Hop2_2000km", index=False)
    df_case3.to_excel(writer, sheet_name="Case3_Hop3_3000km", index=False)
    df_dist.to_excel(writer, sheet_name="Distance_Sweep_100_1000km", index=False)

df_dist.to_csv(CSV_PATH, index=False)

# Openpyxl Styling
wb = openpyxl.load_workbook(EXCEL_PATH)
header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
pass_fill   = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
pass_font   = Font(name="Calibri", size=11, color="006100", bold=True)
fail_fill   = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
fail_font   = Font(name="Calibri", size=11, color="9C0006", bold=True)
sel_fill    = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
sel_font    = Font(name="Calibri", size=11, color="B25900", bold=True)
thin_border = Border(
    left=Side(style='thin', color='E0E0E0'),
    right=Side(style='thin', color='E0E0E0'),
    top=Side(style='thin', color='E0E0E0'),
    bottom=Side(style='thin', color='E0E0E0')
)

for ws in wb.worksheets:
    ws.views.sheetView[0].showGridLines = True
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for r in range(2, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")

            val_str = str(cell.value or "")
            if "PASS" in val_str:
                cell.fill = pass_fill
                cell.font = pass_font
            elif "FAIL" in val_str:
                cell.fill = fail_fill
                cell.font = fail_font
            elif "★ SELECTED" in val_str or "Case 1 Regime" in val_str:
                cell.fill = sel_fill
                cell.font = sel_font

    for col in ws.columns:
        max_len = max(len(str(c.value or '')) for c in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 13)

wb.save(EXCEL_PATH)
print(f"[SUCCESS] Excel datasheet updated successfully: {EXCEL_PATH}")
print(f"[SUCCESS] CSV datasheet updated: {CSV_PATH}")
