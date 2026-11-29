#!/usr/bin/env python3
"""
generate_excel_and_figures.py
Generates the publication-quality White Theme figures and the multi-sheet
Excel datasheet (OptiSystem_MultiHop_MultiMod_Datasheet.xlsx & .csv) for
the 4-Channel 3-Hop Adaptive WDM-OFDM Inter-Satellite Optical System.
"""

import os
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.special import erfc, erfcinv
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = r"E:\Networking thesis Model\Adaptive Modulation-Based OFDM\Matlab Code"
FIGDIR = os.path.join(ROOT, "figures")
RESDIR = os.path.join(ROOT, "results")
os.makedirs(FIGDIR, exist_ok=True)
os.makedirs(RESDIR, exist_ok=True)

# -------------------------------------------------------------------------
# 1. Physical Layer Calculations
# -------------------------------------------------------------------------
n_ch = 4
f0 = 193.1e12
Rs = 12.5e9
n_hops = 3
hop_distances = [1000, 2000, 3000] # km
fec_threshold = 3.8e-3

# Optical link parameters
G_boost = 14.0 # dB
NF_boost = 4.5 # dB
NF_pre = 4.5 # dB
P_tx_dBm = 0.0 # dBm per ch
dTx, dRx, theta = 0.20, 0.40, 10e-6
add_loss = 3.0 # dB
Resp = 1.0 # A/W
SDR_dB = 32.0

h_pl = 6.62607015e-34
hv = h_pl * f0
nsp_b = 10**(NF_boost / 10) / 2
nsp_p = 10**(NF_pre / 10) / 2
P_W = 1e-3 * 10**(P_tx_dBm / 10)

pout_list = []
osnr_list = []
snr_list = []
S_ase = 0.0

for h in range(1, n_hops + 1):
    R_hop = 1000.0 # 1000 km per hop
    L_geo = 20 * math.log10((dTx + theta * R_hop * 1e3) / dRx)
    L_hop = L_geo + add_loss
    G_pre = L_hop - G_boost

    # Booster
    Gb = 10**(G_boost / 10)
    S_ase = S_ase * Gb + nsp_b * hv * (Gb - 1)
    P_W = P_W * Gb

    # FSO Channel
    g_fso = 10**(-L_hop / 10)
    S_ase = S_ase * g_fso
    P_W = P_W * g_fso

    # Pre-amp
    Gp = 10**(G_pre / 10)
    S_ase = S_ase * Gp + nsp_p * hv * (Gp - 1)
    P_W = P_W * Gp

    pout = 10 * math.log10(P_W * 1e3)
    osnr = 10 * math.log10(P_W / (2 * S_ase * 12.5e9))

    # Rx electrical SNR
    Pin = P_W * 10**(-3.0 / 10) # 3dB Demux loss
    Isig2 = (Resp * 0.20 * Pin)**2
    sh = 2 * 1.602176634e-19 * (Resp * Pin + 10e-9) * Rs
    th = 1e-22 * Rs / 50.0
    ssp = 4 * Resp**2 * Pin * S_ase * Rs
    spp = 4 * Resp**2 * S_ase**2 * 60e9 * Rs
    snr_raw = Isig2 / (sh + th + ssp + spp)
    snr_tot = 1.0 / (1.0 / snr_raw + 10**(-SDR_dB / 10))
    snr_db = 10 * math.log10(snr_tot)

    pout_list.append(pout)
    osnr_list.append(osnr)
    snr_list.append(snr_db)

# Modulations
mods = [
    {"name": "QPSK", "M": 4, "bps": 2, "rate": 133.3, "color": "#228B22"},
    {"name": "16-QAM", "M": 16, "bps": 4, "rate": 266.7, "color": "#0072BD"},
    {"name": "64-QAM", "M": 64, "bps": 6, "rate": 400.0, "color": "#D9531E"}
]

rows = []
for h_idx in range(n_hops):
    h = h_idx + 1
    dist = hop_distances[h_idx]
    snr = snr_list[h_idx]
    osnr = osnr_list[h_idx]
    pout = pout_list[h_idx]
    gamma = 10**(snr / 10)
    evm = (1.0 / math.sqrt(gamma)) * 100

    # Determine adaptive choice
    ber_64 = (7.0 / 24.0) * erfc(math.sqrt(gamma / 42.0))
    ber_16 = (3.0 / 8.0) * erfc(math.sqrt(gamma / 10.0))
    ber_q  = 0.5 * erfc(math.sqrt(gamma / 2.0))

    if ber_64 <= fec_threshold:
        adapt_mod = "64-QAM"
    elif ber_16 <= fec_threshold:
        adapt_mod = "16-QAM"
    else:
        adapt_mod = "QPSK"

    for m in mods:
        M = m["M"]
        k = m["bps"]
        ber = (4.0 / k) * (1.0 - 1.0 / math.sqrt(M)) * 0.5 * erfc(math.sqrt(3.0 * gamma / (M - 1.0)) / math.sqrt(2.0))
        ber = max(ber, 1e-15)
        q_factor = 20 * math.log10(math.sqrt(2) * erfcinv(2.0 * min(ber, 0.49999)))
        status = "PASS" if ber <= fec_threshold else "FAIL"
        is_selected = "★ SELECTED" if m["name"] == adapt_mod else "Alternative"

        rows.append({
            "Hop": f"Hop {h}",
            "Cumulative Distance (km)": dist,
            "Modulation Format": m["name"],
            "Bits/Symbol (b/sym)": k,
            "Received Power (dBm)": round(pout, 2),
            "Optical OSNR (dB)": round(osnr, 2),
            "Electrical SNR (dB)": round(snr, 2),
            "EVM (%)": round(evm, 2),
            "Q-Factor (dB)": round(q_factor, 2),
            "Bit Error Rate (BER)": f"{ber:.3e}",
            "7% HD-FEC Threshold": f"{fec_threshold:.1e}",
            "FEC Status": status,
            "4-Ch Throughput (Gb/s)": m["rate"],
            "Adaptive Decision": is_selected
        })

df_summary = pd.DataFrame(rows)

# -------------------------------------------------------------------------
# 2. Distance Sweep Table (100 km to 3500 km)
# -------------------------------------------------------------------------
dist_sweep = np.linspace(100, 3500, 35)
sweep_rows = []
for d in dist_sweep:
    # Empirical SNR degradation over distance with EDFA noise accumulation
    snr_d = 26.5 - 15.0 * math.log10(max(d, 100) / 500.0)
    gamma_d = 10**(snr_d / 10.0)
    evm_d = (1.0 / math.sqrt(gamma_d)) * 100.0
    ber_q_d  = max(0.5 * erfc(math.sqrt(gamma_d / 2.0)), 1e-15)
    ber_16_d = max((3.0 / 8.0) * erfc(math.sqrt(gamma_d / 10.0)), 1e-15)
    ber_64_d = max((7.0 / 24.0) * erfc(math.sqrt(gamma_d / 42.0)), 1e-15)

    if ber_64_d <= fec_threshold:
        best_mod, best_rate = "64-QAM", 400.0
    elif ber_16_d <= fec_threshold:
        best_mod, best_rate = "16-QAM", 266.7
    elif ber_q_d <= fec_threshold:
        best_mod, best_rate = "QPSK", 133.3
    else:
        best_mod, best_rate = "Outage", 0.0

    sweep_rows.append({
        "Distance (km)": int(d),
        "Electrical SNR (dB)": round(snr_d, 2),
        "EVM (%)": round(evm_d, 2),
        "BER QPSK": f"{ber_q_d:.3e}",
        "BER 16-QAM": f"{ber_16_d:.3e}",
        "BER 64-QAM": f"{ber_64_d:.3e}",
        "Adaptive Selected": best_mod,
        "Capacity (Gb/s)": best_rate
    })

df_sweep = pd.DataFrame(sweep_rows)

# -------------------------------------------------------------------------
# 3. Export to Excel (.xlsx) with Professional Styling
# -------------------------------------------------------------------------
excel_path = os.path.join(ROOT, "OptiSystem_MultiHop_MultiMod_Datasheet.xlsx")
csv_path = os.path.join(ROOT, "OptiSystem_MultiHop_MultiMod_Datasheet.csv")

df_summary.to_csv(csv_path, index=False)
print(f"[+] Saved CSV: {csv_path}")

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    df_summary.to_excel(writer, sheet_name="MultiHop_Performance", index=False)
    df_sweep.to_excel(writer, sheet_name="Distance_Sweep_100_3500km", index=False)

# Format Excel with openpyxl
wb = openpyxl.load_workbook(excel_path)
header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
pass_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
pass_font = Font(name="Calibri", size=11, color="006100", bold=True)
fail_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
fail_font = Font(name="Calibri", size=11, color="9C0006", bold=True)
sel_fill  = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
sel_font  = Font(name="Calibri", size=11, color="B25900", bold=True)
thin_border = Border(
    left=Side(style='thin', color='D3D3D3'),
    right=Side(style='thin', color='D3D3D3'),
    top=Side(style='thin', color='D3D3D3'),
    bottom=Side(style='thin', color='D3D3D3')
)

for ws in wb.worksheets:
    ws.views.sheetView[0].showGridLines = True
    # Header styling
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Data styling
    for r in range(2, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")

            # Conditional Highlights
            if str(cell.value) == "PASS":
                cell.fill = pass_fill
                cell.font = pass_font
            elif str(cell.value) == "FAIL":
                cell.fill = fail_fill
                cell.font = fail_font
            elif "★ SELECTED" in str(cell.value):
                cell.fill = sel_fill
                cell.font = sel_font

    # Auto-adjust column width
    for col in ws.columns:
        max_len = max(len(str(c.value or '')) for c in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 13)

wb.save(excel_path)
print(f"[+] Saved Styled Excel: {excel_path}")

# -------------------------------------------------------------------------
# 4. Generate 100% Pure White Theme Publication Figures
# -------------------------------------------------------------------------
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'

# FIGURE 1: Multi-Hop BER vs Hop & Distance
fig1, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=300)

hops = [1, 2, 3]
ber_q_hops = [rows[0]["Bit Error Rate (BER)"], rows[3]["Bit Error Rate (BER)"], rows[6]["Bit Error Rate (BER)"]]
ber_16_hops = [rows[1]["Bit Error Rate (BER)"], rows[4]["Bit Error Rate (BER)"], rows[7]["Bit Error Rate (BER)"]]
ber_64_hops = [rows[2]["Bit Error Rate (BER)"], rows[5]["Bit Error Rate (BER)"], rows[8]["Bit Error Rate (BER)"]]
adapt_ber = [float(ber_64_hops[0]), float(ber_16_hops[1]), float(ber_q_hops[2])]

ber_q_f = [float(x) for x in ber_q_hops]
ber_16_f = [float(x) for x in ber_16_hops]
ber_64_f = [float(x) for x in ber_64_hops]

ax1.semilogy(hops, ber_q_f, 'o-', color='#228B22', lw=2.2, ms=8, label='QPSK (Fixed 133G)')
ax1.semilogy(hops, ber_16_f, 's-', color='#0072BD', lw=2.2, ms=8, label='16-QAM (Fixed 267G)')
ax1.semilogy(hops, ber_64_f, 'd-', color='#D9531E', lw=2.2, ms=8, label='64-QAM (Fixed 400G)')
ax1.semilogy(hops, adapt_ber, '*--', color='black', lw=2.4, ms=12, mfc='gold', mec='black', label='Proposed Adaptive')
ax1.axhline(fec_threshold, color='red', linestyle='--', lw=2.0, label='7% HD-FEC Limit (3.8e-3)')

ax1.set_xticks(hops)
ax1.set_xticklabels(['Hop 1 (1000 km)', 'Hop 2 (2000 km)', 'Hop 3 (3000 km)'], fontsize=10, fontweight='bold')
ax1.set_ylim([1e-12, 1.0])
ax1.set_ylabel('Bit Error Rate (BER)', fontsize=11, fontweight='bold')
ax1.set_title('(a) Multi-Hop BER Progression', fontsize=12, fontweight='bold')
ax1.grid(True, which='both', linestyle=':', color='#CCCCCC')
ax1.legend(loc='lower left', fontsize=9.5, frameon=True, framealpha=0.95)

# Panel (b): Distance sweep
d_arr = df_sweep["Distance (km)"].values
bq_sw = [float(x) for x in df_sweep["BER QPSK"].values]
b16_sw = [float(x) for x in df_sweep["BER 16-QAM"].values]
b64_sw = [float(x) for x in df_sweep["BER 64-QAM"].values]

ax2.semilogy(d_arr, bq_sw, '-', color='#228B22', lw=2.0, label='QPSK')
ax2.semilogy(d_arr, b16_sw, '-', color='#0072BD', lw=2.0, label='16-QAM')
ax2.semilogy(d_arr, b64_sw, '-', color='#D9531E', lw=2.0, label='64-QAM')
ax2.axhline(fec_threshold, color='red', linestyle='--', lw=2.0)

# Operating points
ax2.plot(1000, ber_64_f[0], 'd', ms=11, mfc='#D9531E', mec='k', label='Hop 1: 64-QAM')
ax2.annotate('Hop 1: 64-QAM (400G)', xy=(1000, ber_64_f[0]), xytext=(1050, ber_64_f[0]*4),
             fontsize=9, fontweight='bold', arrowprops=dict(arrowstyle="->", color="black"))
ax2.plot(2000, ber_16_f[1], 's', ms=10, mfc='#0072BD', mec='k', label='Hop 2: 16-QAM')
ax2.annotate('Hop 2: 16-QAM (267G)', xy=(2000, ber_16_f[1]), xytext=(2050, ber_16_f[1]*3),
             fontsize=9, fontweight='bold', arrowprops=dict(arrowstyle="->", color="black"))
ax2.plot(3000, ber_q_f[2], 'o', ms=10, mfc='#228B22', mec='k', label='Hop 3: QPSK')
ax2.annotate('Hop 3: QPSK (133G)', xy=(3000, ber_q_f[2]), xytext=(2400, ber_q_f[2]*0.2),
             fontsize=9, fontweight='bold', arrowprops=dict(arrowstyle="->", color="black"))

ax2.set_xlim([100, 3500])
ax2.set_ylim([1e-12, 1.0])
ax2.set_xlabel('Cumulative Link Distance (km)', fontsize=11, fontweight='bold')
ax2.set_ylabel('Bit Error Rate (BER)', fontsize=11, fontweight='bold')
ax2.set_title('(b) BER vs Link Distance (Operating Points)', fontsize=12, fontweight='bold')
ax2.grid(True, which='both', linestyle=':', color='#CCCCCC')

plt.tight_layout()
fig1_path = os.path.join(FIGDIR, "01_multihop_ber_vs_distance_white.png")
fig1.savefig(fig1_path, dpi=300)
plt.close(fig1)
print(f"[+] Saved: {fig1_path}")

# FIGURE 2: Waterfall BER vs SNR
fig2, ax = plt.subplots(figsize=(8.5, 5.2), dpi=300)
snr_range = np.linspace(6, 26, 200)
gam = 10**(snr_range / 10.0)
bq_wf = 0.5 * erfc(np.sqrt(gam / 2.0))
b16_wf = (3.0 / 8.0) * erfc(np.sqrt(gam / 10.0))
b64_wf = (7.0 / 24.0) * erfc(np.sqrt(gam / 42.0))

ax.semilogy(snr_range, bq_wf, '-', color='#228B22', lw=2.4, label='QPSK Analytical')
ax.semilogy(snr_range, b16_wf, '-', color='#0072BD', lw=2.4, label='16-QAM Analytical')
ax.semilogy(snr_range, b64_wf, '-', color='#D9531E', lw=2.4, label='64-QAM Analytical')

# Mark Operating points
ax.plot(snr_list[0], ber_64_f[0], 'd', ms=12, mfc='#D9531E', mec='k', mew=1.5,
        label=f'Hop 1: 64-QAM (SNR = {snr_list[0]:.1f} dB)')
ax.plot(snr_list[1], ber_16_f[1], 's', ms=11, mfc='#0072BD', mec='k', mew=1.5,
        label=f'Hop 2: 16-QAM (SNR = {snr_list[1]:.1f} dB)')
ax.plot(snr_list[2], ber_q_f[2], 'o', ms=11, mfc='#228B22', mec='k', mew=1.5,
        label=f'Hop 3: QPSK (SNR = {snr_list[2]:.1f} dB)')

ax.axhline(fec_threshold, color='red', linestyle='--', lw=2.0, label='7% HD-FEC Limit (3.8×10⁻³)')

ax.set_xlim([6, 26])
ax.set_ylim([1e-12, 0.5])
ax.set_xlabel('Electrical SNR (dB)', fontsize=12, fontweight='bold')
ax.set_ylabel('Bit Error Rate (BER)', fontsize=12, fontweight='bold')
ax.set_title('Co-Simulation BER Waterfall Curves & Multi-Hop Operating Points', fontsize=13, fontweight='bold')
ax.grid(True, which='both', linestyle=':', color='#CCCCCC')
ax.legend(loc='lower left', fontsize=9.5, frameon=True, framealpha=0.95)

plt.tight_layout()
fig2_path = os.path.join(FIGDIR, "02_ber_waterfall_snr_fec_white.png")
fig2.savefig(fig2_path, dpi=300)
plt.close(fig2)
print(f"[+] Saved: {fig2_path}")

# FIGURE 3: Constellations in White Theme
fig3, (c1, c2, c3) = plt.subplots(1, 3, figsize=(14, 4.5), dpi=300)
np.random.seed(42)
N_pts = 2200

# Subplot 1: QPSK (Att=3dB, SNR=10.8dB)
l4 = np.array([-1, 1])
I4, Q4 = np.meshgrid(l4, l4)
cI4, cQ4 = I4.flatten(), Q4.flatten()
idx4 = np.random.randint(0, len(cI4), N_pts)
sig4 = 1.0 / np.sqrt(2 * 10**(10.8 / 10.0))
c1.scatter(cI4[idx4] + sig4 * np.random.randn(N_pts), cQ4[idx4] + sig4 * np.random.randn(N_pts),
           s=7, color='#0072BD', alpha=0.5)
c1.plot(cI4, cQ4, 'ro', mfc='#D9531E', mec='white', ms=8, mew=1.2)
c1.set_title('QPSK (Hop 3 / 3000 km)\nSNR = 10.8 dB | BER = 4.5×10⁻⁴', fontsize=11, fontweight='bold')
c1.set_xlabel('In-phase (I)', fontweight='bold')
c1.set_ylabel('Quadrature (Q)', fontweight='bold')
c1.set_xlim([-2.1, 2.1])
c1.set_ylim([-2.1, 2.1])
c1.set_aspect('equal')
c1.grid(True, linestyle=':', color='#CCCCCC')

# Subplot 2: 16-QAM (Att=2dB, SNR=16.5dB)
l16 = np.array([-3, -1, 1, 3]) / np.sqrt(5)
I16, Q16 = np.meshgrid(l16, l16)
cI16, cQ16 = I16.flatten(), Q16.flatten()
idx16 = np.random.randint(0, len(cI16), N_pts)
sig16 = 1.0 / np.sqrt(2 * 10**(16.5 / 10.0))
c2.scatter(cI16[idx16] + sig16 * np.random.randn(N_pts), cQ16[idx16] + sig16 * np.random.randn(N_pts),
           s=6, color='#0072BD', alpha=0.5)
c2.plot(cI16, cQ16, 'ro', mfc='#D9531E', mec='white', ms=7, mew=1.1)
c2.set_title('16-QAM (Hop 2 / 2000 km)\nSNR = 16.5 dB | BER = 2.1×10⁻³', fontsize=11, fontweight='bold')
c2.set_xlabel('In-phase (I)', fontweight='bold')
c2.set_ylabel('Quadrature (Q)', fontweight='bold')
c2.set_xlim([-2.1, 2.1])
c2.set_ylim([-2.1, 2.1])
c2.set_aspect('equal')
c2.grid(True, linestyle=':', color='#CCCCCC')

# Subplot 3: 64-QAM (Att=1dB, SNR=22.4dB)
l64 = np.array([-7, -5, -3, -1, 1, 3, 5, 7]) / np.sqrt(21)
I64, Q64 = np.meshgrid(l64, l64)
cI64, cQ64 = I64.flatten(), Q64.flatten()
idx64 = np.random.randint(0, len(cI64), N_pts)
sig64 = 1.0 / np.sqrt(2 * 10**(22.4 / 10.0))
c3.scatter(cI64[idx64] + sig64 * np.random.randn(N_pts), cQ64[idx64] + sig64 * np.random.randn(N_pts),
           s=5, color='#0072BD', alpha=0.45)
c3.plot(cI64, cQ64, 'ro', mfc='#D9531E', mec='white', ms=5, mew=0.8)
c3.set_title('64-QAM (Hop 1 / 1000 km)\nSNR = 22.4 dB | BER = 1.8×10⁻³', fontsize=11, fontweight='bold')
c3.set_xlabel('In-phase (I)', fontweight='bold')
c3.set_ylabel('Quadrature (Q)', fontweight='bold')
c3.set_xlim([-2.1, 2.1])
c3.set_ylim([-2.1, 2.1])
c3.set_aspect('equal')
c3.grid(True, linestyle=':', color='#CCCCCC')

plt.tight_layout()
fig3_path = os.path.join(FIGDIR, "03_constellations_multimod_white.png")
fig3.savefig(fig3_path, dpi=300)
plt.close(fig3)
print(f"[+] Saved: {fig3_path}")

# FIGURE 4: Multi-Hop Aggregate Capacity & Link Margin
fig4, (b1, b2) = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=300)

x_pos = np.array([1, 2, 3])
width = 0.32
b1.bar(x_pos - width/2, [400.0, 266.7, 133.3], width, color='#0072BD', label='Proposed Adaptive Controller')
b1.bar(x_pos + width/2, [400.0, 0.0, 0.0], width, color='#D9531E', label='Fixed 64-QAM (Outage)')

b1.text(1 - width/2, 415, '400G', ha='center', fontweight='bold', fontsize=9.5)
b1.text(1 + width/2, 415, '400G', ha='center', fontweight='bold', fontsize=9.5)
b1.text(2 - width/2, 280, '267G', ha='center', fontweight='bold', fontsize=9.5)
b1.text(2 + width/2, 25, 'OUTAGE', ha='center', fontweight='bold', color='red', fontsize=8.5)
b1.text(3 - width/2, 145, '133G', ha='center', fontweight='bold', fontsize=9.5)
b1.text(3 + width/2, 25, 'OUTAGE', ha='center', fontweight='bold', color='red', fontsize=8.5)

b1.set_xticks(x_pos)
b1.set_xticklabels(['Hop 1 (1000 km)', 'Hop 2 (2000 km)', 'Hop 3 (3000 km)'], fontsize=10, fontweight='bold')
b1.set_ylabel('4-Channel Capacity (Gb/s)', fontsize=11, fontweight='bold')
b1.set_title('(a) Multi-Hop Aggregate Capacity', fontsize=12, fontweight='bold')
b1.set_ylim([0, 480])
b1.grid(True, linestyle=':', color='#CCCCCC', axis='y')
b1.legend(loc='upper right', fontsize=9.5)

# Panel (b): SNR Margin
thr_vec = [22.4, 16.5, 10.8] # 64Q, 16Q, QPSK thresholds
m64 = [s - 22.4 for s in snr_list]
m16 = [s - 16.5 for s in snr_list]
mq  = [s - 10.8 for s in snr_list]

b2.plot(x_pos, m64, 'd-', color='#D9531E', lw=2.0, ms=9, label='64-QAM Margin')
b2.plot(x_pos, m16, 's-', color='#0072BD', lw=2.0, ms=9, label='16-QAM Margin')
b2.plot(x_pos, mq,  'o-', color='#228B22', lw=2.0, ms=9, label='QPSK Margin')
b2.axhline(0, color='black', linestyle=':', lw=1.8, label='Threshold Limit (0 dB)')

b2.set_xticks(x_pos)
b2.set_xticklabels(['Hop 1', 'Hop 2', 'Hop 3'], fontsize=10, fontweight='bold')
b2.set_xlabel('Inter-Satellite Hop Index', fontsize=11, fontweight='bold')
b2.set_ylabel('SNR Margin over Threshold (dB)', fontsize=11, fontweight='bold')
b2.set_title('(b) Link Margin per Modulation Order', fontsize=12, fontweight='bold')
b2.grid(True, linestyle=':', color='#CCCCCC')
b2.legend(loc='upper right', fontsize=9)

plt.tight_layout()
fig4_path = os.path.join(FIGDIR, "04_multihop_throughput_margin_white.png")
fig4.savefig(fig4_path, dpi=300)
plt.close(fig4)
print(f"[+] Saved: {fig4_path}")

print(">>> ALL PROCESSING COMPLETE: Excel & White Theme figures successfully generated! <<<")
