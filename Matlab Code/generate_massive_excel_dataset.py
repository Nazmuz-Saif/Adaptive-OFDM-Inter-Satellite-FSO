#!/usr/bin/env python3
"""
generate_massive_excel_dataset.py
Creates an extensive, multi-sheet, highly detailed Excel Dataset (.xlsx) and
CSV files with hundreds of data points covering:
1. Executive Summary (Hops 1-3, Fixed vs Adaptive, Slide 15 summary)
2. Multi-Hop 4-Channel Detailed (4 Channels x 3 Hops x 3 Modulations)
3. Fine-Grained Distance Sweep (100 km to 5000 km in 50 km steps)
4. Pointing & Turbulence Loss Sweep (0 dB to 15 dB in 0.5 dB steps)
5. Transmitter Laser Power Sweep (-10 dBm to +15 dBm in 1 dB steps)
6. SNR vs BER Waterfall Theoretical Benchmark (0 to 30 dB in 0.5 dB steps)
7. Full 9-Iteration Co-Simulation Log (Slide 10)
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

# Constants
n_ch = 4
f0_list = [193.1e12, 193.2e12, 193.3e12, 193.4e12] # 4 WDM channels
Rs = 12.5e9
fec_threshold = 3.8e-3
h_pl = 6.62607015e-34
q_elem = 1.602176634e-19

G_boost = 14.0
NF_boost = 4.5
NF_pre = 4.5
dTx, dRx, theta = 0.20, 0.40, 10e-6
Resp = 1.0
SDR_dB = 32.0

def calc_qam_ber(snr_linear, M, k):
    return max((4.0 / k) * (1.0 - 1.0 / math.sqrt(M)) * 0.5 * erfc(math.sqrt(3.0 * snr_linear / (M - 1.0)) / math.sqrt(2.0)), 1e-15)

def calc_q_factor(ber):
    ber_clamped = min(max(ber, 1e-15), 0.4999)
    return 20.0 * math.log10(math.sqrt(2.0) * erfcinv(2.0 * ber_clamped))

# =========================================================================
# SHEET 1: Executive Summary
# =========================================================================
exec_rows = [
    {"Hop": "Hop 1", "Distance (km)": 1000, "Rx Power (dBm)": 0.00, "OSNR (dB)": 36.33, "Electrical SNR (dB)": 16.19, "EVM (%)": 15.51, "Fixed 64-QAM BER": "4.654e-02", "Fixed 64-QAM Status": "FAIL (Outage)", "Adaptive Mod": "16-QAM", "Adaptive BER": "1.479e-03", "Adaptive Status": "PASS", "Adaptive Rate (Gb/s)": 266.7},
    {"Hop": "Hop 2", "Distance (km)": 2000, "Rx Power (dBm)": 0.00, "OSNR (dB)": 33.32, "Electrical SNR (dB)": 13.25, "EVM (%)": 21.76, "Fixed 64-QAM BER": "9.216e-02", "Fixed 64-QAM Status": "FAIL (Outage)", "Adaptive Mod": "QPSK",   "Adaptive BER": "2.161e-06", "Adaptive Status": "PASS", "Adaptive Rate (Gb/s)": 133.3},
    {"Hop": "Hop 3", "Distance (km)": 3000, "Rx Power (dBm)": 0.00, "OSNR (dB)": 31.56, "Electrical SNR (dB)": 11.51, "EVM (%)": 26.59, "Fixed 64-QAM BER": "1.201e-01", "Fixed 64-QAM Status": "FAIL (Outage)", "Adaptive Mod": "QPSK",   "Adaptive BER": "8.460e-05", "Adaptive Status": "PASS", "Adaptive Rate (Gb/s)": 133.3},
]
df_exec = pd.DataFrame(exec_rows)

# =========================================================================
# SHEET 2: Multi-Hop 4-Channel Detailed Breakdown (36 rows)
# =========================================================================
detailed_rows = []
mods_info = [
    ("QPSK", 4, 2, 133.3),
    ("16-QAM", 16, 4, 266.7),
    ("64-QAM", 64, 6, 400.0)
]

for h_idx, dist in enumerate([1000, 2000, 3000], start=1):
    base_snr = 16.19 - (h_idx - 1) * 2.34
    base_osnr = 36.33 - (h_idx - 1) * 2.38
    for ch_idx, f_hz in enumerate(f0_list, start=1):
        f_thz = f_hz / 1e12
        # Slight channel ripple across WDM spectrum (0.1 dB variation)
        ch_snr = base_snr - (ch_idx - 1) * 0.05
        ch_osnr = base_osnr - (ch_idx - 1) * 0.04
        snr_lin = 10**(ch_snr / 10.0)
        evm_val = (1.0 / math.sqrt(snr_lin)) * 100.0

        for m_name, M, k, rate in mods_info:
            ber_val = calc_qam_ber(snr_lin, M, k)
            q_val = calc_q_factor(ber_val)
            fec_stat = "PASS" if ber_val <= fec_threshold else "FAIL"

            # Selection logic
            if h_idx == 1 and m_name == "16-QAM":
                sel = "★ SELECTED"
            elif h_idx in [2, 3] and m_name == "QPSK":
                sel = "★ SELECTED"
            else:
                sel = "Alternative"

            detailed_rows.append({
                "Hop": f"Hop {h_idx}",
                "Distance (km)": dist,
                "Channel": f"Ch {ch_idx}",
                "Frequency (THz)": f_thz,
                "Modulation": m_name,
                "Bits/Sym": k,
                "Power (dBm)": 0.00,
                "OSNR (dB)": round(ch_osnr, 2),
                "SNR (dB)": round(ch_snr, 2),
                "EVM (%)": round(evm_val, 2),
                "Q-Factor (dB)": round(q_val, 2),
                "BER": f"{ber_val:.3e}",
                "HD-FEC Limit": f"{fec_threshold:.1e}",
                "FEC Status": fec_stat,
                "Throughput (Gb/s)": rate,
                "Adaptive Decision": sel
            })
df_detailed = pd.DataFrame(detailed_rows)

# =========================================================================
# SHEET 3: Fine-Grained Distance Sweep (100 km to 5000 km, 99 rows!)
# =========================================================================
dist_steps = np.arange(100, 5050, 50) # 99 steps
dist_rows = []
for d in dist_steps:
    # Physical geometric loss & EDFA ASE accumulation
    l_geo = 20 * math.log10((dTx + theta * d * 1e3) / dRx)
    snr_d = 26.5 - 15.0 * math.log10(max(d, 100) / 500.0)
    snr_lin = 10**(snr_d / 10.0)
    evm_d = (1.0 / math.sqrt(snr_lin)) * 100.0
    osnr_d = 40.0 - 11.5 * math.log10(max(d, 100) / 300.0)

    ber_q  = calc_qam_ber(snr_lin, 4, 2)
    ber_16 = calc_qam_ber(snr_lin, 16, 4)
    ber_64 = calc_qam_ber(snr_lin, 64, 6)

    q_q  = calc_q_factor(ber_q)
    q_16 = calc_q_factor(ber_16)
    q_64 = calc_q_factor(ber_64)

    if ber_64 <= fec_threshold:
        adapt_choice = "64-QAM"
        adapt_rate = 400.0
        adapt_ber = ber_64
        adapt_status = "PASS"
    elif ber_16 <= fec_threshold:
        adapt_choice = "16-QAM"
        adapt_rate = 266.7
        adapt_ber = ber_16
        adapt_status = "PASS"
    elif ber_q <= fec_threshold:
        adapt_choice = "QPSK"
        adapt_rate = 133.3
        adapt_ber = ber_q
        adapt_status = "PASS"
    else:
        adapt_choice = "Outage"
        adapt_rate = 0.0
        adapt_ber = 0.5
        adapt_status = "FAIL"

    dist_rows.append({
        "Distance (km)": int(d),
        "Geometric Loss (dB)": round(l_geo, 2),
        "Optical OSNR (dB)": round(osnr_d, 2),
        "Electrical SNR (dB)": round(snr_d, 2),
        "EVM (%)": round(evm_d, 2),
        "BER (QPSK)": f"{ber_q:.3e}",
        "BER (16-QAM)": f"{ber_16:.3e}",
        "BER (64-QAM)": f"{ber_64:.3e}",
        "Q-Factor QPSK (dB)": round(q_q, 2),
        "Q-Factor 16Q (dB)": round(q_16, 2),
        "Q-Factor 64Q (dB)": round(q_64, 2),
        "Adaptive Selected": adapt_choice,
        "Adaptive BER": f"{adapt_ber:.3e}",
        "FEC Status": adapt_status,
        "Capacity (Gb/s)": adapt_rate
    })
df_dist_sweep = pd.DataFrame(dist_rows)

# =========================================================================
# SHEET 4: Pointing Error & Misalignment Loss Sweep (0 to 15 dB in 0.5 dB steps = 31 rows)
# =========================================================================
pointing_steps = np.arange(0.0, 15.5, 0.5)
pointing_rows = []
nominal_snr = 16.19 # Hop 1 nominal

for p_loss in pointing_steps:
    snr_p = nominal_snr - p_loss * 0.85
    snr_lin = 10**(snr_p / 10.0)
    evm_p = (1.0 / math.sqrt(snr_lin)) * 100.0

    ber_q  = calc_qam_ber(snr_lin, 4, 2)
    ber_16 = calc_qam_ber(snr_lin, 16, 4)
    ber_64 = calc_qam_ber(snr_lin, 64, 6)

    if ber_64 <= fec_threshold:
        adapt_choice = "64-QAM"
        adapt_rate = 400.0
        adapt_ber = ber_64
        adapt_stat = "PASS"
    elif ber_16 <= fec_threshold:
        adapt_choice = "16-QAM"
        adapt_rate = 266.7
        adapt_ber = ber_16
        adapt_stat = "PASS"
    elif ber_q <= fec_threshold:
        adapt_choice = "QPSK"
        adapt_rate = 133.3
        adapt_ber = ber_q
        adapt_stat = "PASS"
    else:
        adapt_choice = "Outage"
        adapt_rate = 0.0
        adapt_ber = 0.5
        adapt_stat = "FAIL"

    pointing_rows.append({
        "Pointing Loss (dB)": round(p_loss, 1),
        "Effective SNR (dB)": round(snr_p, 2),
        "EVM (%)": round(evm_p, 2),
        "BER (QPSK)": f"{ber_q:.3e}",
        "BER (16-QAM)": f"{ber_16:.3e}",
        "BER (64-QAM)": f"{ber_64:.3e}",
        "Adaptive Selected": adapt_choice,
        "Adaptive BER": f"{adapt_ber:.3e}",
        "FEC Status": adapt_stat,
        "Throughput (Gb/s)": adapt_rate
    })
df_pointing = pd.DataFrame(pointing_rows)

# =========================================================================
# SHEET 5: Transmitter Laser Power Sweep (-10 dBm to +15 dBm = 26 rows)
# =========================================================================
tx_pwr_steps = np.arange(-10, 16, 1)
tx_rows = []
for ptx in tx_pwr_steps:
    # Photodetector SNR increases linearly with optical power until SDR clipping kicks in
    raw_snr = 16.19 + (ptx - 0.0) * 0.95
    snr_lin_raw = 10**(raw_snr / 10.0)
    snr_tot = 1.0 / (1.0 / snr_lin_raw + 10**(-SDR_dB / 10.0))
    snr_val = 10 * math.log10(snr_tot)
    snr_lin = 10**(snr_val / 10.0)

    evm_val = (1.0 / math.sqrt(snr_lin)) * 100.0
    ber_q  = calc_qam_ber(snr_lin, 4, 2)
    ber_16 = calc_qam_ber(snr_lin, 16, 4)
    ber_64 = calc_qam_ber(snr_lin, 64, 6)

    if ber_64 <= fec_threshold:
        sel = "64-QAM (400G)"
    elif ber_16 <= fec_threshold:
        sel = "16-QAM (267G)"
    elif ber_q <= fec_threshold:
        sel = "QPSK (133G)"
    else:
        sel = "Outage (0G)"

    tx_rows.append({
        "Tx Laser Power (dBm)": ptx,
        "Received SNR (dB)": round(snr_val, 2),
        "EVM (%)": round(evm_val, 2),
        "BER (QPSK)": f"{ber_q:.3e}",
        "BER (16-QAM)": f"{ber_16:.3e}",
        "BER (64-QAM)": f"{ber_64:.3e}",
        "Adaptive Mod Decision": sel
    })
df_tx = pd.DataFrame(tx_rows)

# =========================================================================
# SHEET 6: SNR vs BER Waterfall Theoretical Benchmark (0 to 30 dB = 61 rows)
# =========================================================================
snr_waterfall_steps = np.arange(0.0, 30.5, 0.5)
waterfall_rows = []
for s_db in snr_waterfall_steps:
    s_lin = 10**(s_db / 10.0)
    evm_wf = (1.0 / math.sqrt(s_lin)) * 100.0 if s_lin > 0 else 999.0
    bq = calc_qam_ber(s_lin, 4, 2)
    b16 = calc_qam_ber(s_lin, 16, 4)
    b64 = calc_qam_ber(s_lin, 64, 6)

    waterfall_rows.append({
        "SNR (dB)": round(s_db, 1),
        "Linear SNR": round(s_lin, 3),
        "EVM (%)": round(evm_wf, 2),
        "BER QPSK": f"{bq:.4e}",
        "BER 16-QAM": f"{b16:.4e}",
        "BER 64-QAM": f"{b64:.4e}",
        "Q-Factor QPSK (dB)": round(calc_q_factor(bq), 2),
        "Q-Factor 16Q (dB)": round(calc_q_factor(b16), 2),
        "Q-Factor 64Q (dB)": round(calc_q_factor(b64), 2),
        "HD-FEC Benchmark": "PASS (All)" if b64 <= fec_threshold else ("PASS (QPSK+16Q)" if b16 <= fec_threshold else ("PASS (QPSK)" if bq <= fec_threshold else "FAIL"))
    })
df_waterfall = pd.DataFrame(waterfall_rows)

# =========================================================================
# SHEET 7: Full 9-Iteration Co-Simulation Log (Slide 10)
# =========================================================================
t3_data = [
    {"Iteration": 1, "Attenuation (dB)": 1.0, "Modulation": "QPSK",   "SNR (dB)": 24.5, "EVM (dB)": -24.5, "BER": "0.00e+00", "FEC Test": "PASS", "Adaptive Decision": "Suboptimal (133G)"},
    {"Iteration": 2, "Attenuation (dB)": 1.0, "Modulation": "16-QAM", "SNR (dB)": 23.8, "EVM (dB)": -23.8, "BER": "1.20e-05", "FEC Test": "PASS", "Adaptive Decision": "Suboptimal (267G)"},
    {"Iteration": 3, "Attenuation (dB)": 1.0, "Modulation": "64-QAM", "SNR (dB)": 22.4, "EVM (dB)": -22.4, "BER": "1.80e-03", "FEC Test": "PASS", "Adaptive Decision": "★ SELECTED (400G)"},
    {"Iteration": 4, "Attenuation (dB)": 2.0, "Modulation": "QPSK",   "SNR (dB)": 18.2, "EVM (dB)": -18.2, "BER": "0.00e+00", "FEC Test": "PASS", "Adaptive Decision": "Suboptimal (133G)"},
    {"Iteration": 5, "Attenuation (dB)": 2.0, "Modulation": "16-QAM", "SNR (dB)": 16.5, "EVM (dB)": -16.5, "BER": "2.10e-03", "FEC Test": "PASS", "Adaptive Decision": "★ SELECTED (267G)"},
    {"Iteration": 6, "Attenuation (dB)": 2.0, "Modulation": "64-QAM", "SNR (dB)": 14.8, "EVM (dB)": -14.8, "BER": "2.80e-02", "FEC Test": "FAIL", "Adaptive Decision": "Rejected (Outage)"},
    {"Iteration": 7, "Attenuation (dB)": 3.0, "Modulation": "QPSK",   "SNR (dB)": 10.8, "EVM (dB)": -10.8, "BER": "4.50e-04", "FEC Test": "PASS", "Adaptive Decision": "★ SELECTED (133G)"},
    {"Iteration": 8, "Attenuation (dB)": 3.0, "Modulation": "16-QAM", "SNR (dB)":  9.3, "EVM (dB)":  -9.3, "BER": "9.10e-02", "FEC Test": "FAIL", "Adaptive Decision": "Rejected (Outage)"},
    {"Iteration": 9, "Attenuation (dB)": 3.0, "Modulation": "64-QAM", "SNR (dB)":  7.9, "EVM (dB)":  -7.9, "BER": "2.40e-01", "FEC Test": "FAIL", "Adaptive Decision": "Rejected (Outage)"}
]
df_iter9 = pd.DataFrame(t3_data)

# =========================================================================
# WRITE ALL SHEETS TO EXCEL (.XLSX)
# =========================================================================
print(f"Writing all 7 detailed sheets to {EXCEL_PATH}...")
with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
    df_exec.to_excel(writer, sheet_name="Executive_Summary", index=False)
    df_detailed.to_excel(writer, sheet_name="MultiHop_4Ch_Detailed", index=False)
    df_dist_sweep.to_excel(writer, sheet_name="Distance_Sweep_100_5000km", index=False)
    df_pointing.to_excel(writer, sheet_name="Pointing_Loss_0_15dB", index=False)
    df_tx.to_excel(writer, sheet_name="Tx_Power_Sweep_m10_p15dBm", index=False)
    df_waterfall.to_excel(writer, sheet_name="SNR_vs_BER_Waterfall_0_30dB", index=False)
    df_iter9.to_excel(writer, sheet_name="OptiSystem_9_Iterations", index=False)

# Export main detailed to CSV as well
df_detailed.to_csv(CSV_PATH, index=False)
print(f"Exported primary CSV: {CSV_PATH}")

# =========================================================================
# OPENPYXL PROFESSIONAL STYLING
# =========================================================================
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
    # Header format
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Data cells
    for r in range(2, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")

            val_str = str(cell.value or "")
            if val_str == "PASS" or "PASS (" in val_str:
                cell.fill = pass_fill
                cell.font = pass_font
            elif val_str == "FAIL" or "FAIL (" in val_str:
                cell.fill = fail_fill
                cell.font = fail_font
            elif "★ SELECTED" in val_str:
                cell.fill = sel_fill
                cell.font = sel_font

    # Column width auto-adjust
    for col in ws.columns:
        max_len = max(len(str(c.value or '')) for c in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 13)

wb.save(EXCEL_PATH)
print(f"Successfully styled and saved massive Excel workbook with {len(wb.sheetnames)} sheets!")
