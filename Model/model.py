#!/usr/bin/env python3
"""
build_model.py  -  builds the 4-channel / 3-hop adaptive-modulation WDM-OFDM
inter-satellite model in OptiSystem through OptiSystem's COM automation API.

Version 3 - fixes from the second real run (exact parameter names read from component_dump.txt):
  * 'Bits per symbol (b/sym)', 'Number of FFT points', OFDM subcarrier position (centred), QDEMOD cutoff, MZM is
    normalised (no voltages), Satellite FSO geometry (heights, pointing error 0, beam waist), BER via NRZ converter,
    visualizer inputs chosen by NAME, optional constellation chain (Fork + M-ary Pulse Generator), Matlab ports set,
    --calibrate sets the pre-amp gains from the measured hop loss.
Version 2 - changes after the first real run on OptiSystem 23.1:
  * The model is rebuilt from scratch every run (canvas is cleared first), so repeated
    runs no longer pile up copies of the same circuit.
  * Names fixed from the log / Optiwave documentation: 'Gaussian Optical Filter',
    'Electrical Constellation Visualizer', 'RF Spectrum Analyzer', and the FSO channel is
    now 'Satellite FSO Channel' (new in 23.1) with 'Universal FSO Channel' / 'FSO Channel' as fallbacks.
  * The Free Space Optics library is not in Optiwave's old library list, so its CLSID is
    searched in (a) the Windows registry and (b) the GUIDs stored in your saved .osd.
    If that fails, place the three FSO channels by hand and run   python build_model.py --wire
  * --wire mode: no components are created; existing components (found by NAME) get their
    parameters and are connected. Use it for anything the script could not create.
  * Monitors (BER, eye, constellation) are attached by signal-type handshake, with diagnostics.
  * The Matlab component has no output port by default, so it is parked beside each hop
    (not in the signal path) unless you ask for  --matlab-inline  after setting its ports.
  * component_dump.txt lists every created component's ports and parameter names, so
    remaining name mismatches can be fixed exactly (send it to me).
  * OptiSystem is closed at the end (use --keep-open to leave it running).

Verified: the COM calls come from Optiwave's Visual Basic Reference and MATLAB co-simulation samples,
and the first real run confirmed Open/CreateComponent/SetParameterValue/Connect/ConnectVisualizer/Save work.
Not verified: some parameter names for OptiSystem 23.1 (the script reports each one it could not set).

Usage (Windows, 64-bit Python, `pip install pywin32`):
  python build_model.py                     rebuild + save (QPSK layout)
  python build_model.py --mode 64qam        layout for qpsk | 16qam | 64qam
  python build_model.py --run               rebuild, then calculate
  python build_model.py --run-all           run QPSK, 16-QAM, 64-QAM, write results for MATLAB
  python build_model.py --wire              keep placed components, set parameters and connect by name
  python build_model.py --calibrate         after building, run once and set the pre-amp gains from the measured loss
  python build_model.py --no-inline         keep the Matlab components out of the signal path
  python build_model.py --const-all         constellation branch on all 4 receivers (default: receiver 1)
  python build_model.py --inspect H1_FSO    print ports and parameters of one component in the layout
  python build_model.py --dump "OFDM Modulator"  create a temporary component and print its parameters
  python build_model.py --selftest          test the script logic without OptiSystem
"""
import argparse, math, os, re, sys, time

ROOT = r"E:\Research Paper\Adaptive Modulation-Based OFDM"
MODEL_DIR = os.path.join(ROOT, "Model")
OSD_NAME = "Adaptive_OFDM_4ch_3hop.osd"
MATLAB_DIR = os.path.join(ROOT, "Matlab Code")

LIBS = {   # Optiwave Visual Basic Reference (OptiSystem 7); newer libraries are discovered at run time
    "Transmitters": "{6DA31CEE-058F-11D4-93BD-0050DAB7C5D6}",
    "Amplifiers": "{255EDC8F-37E4-11D4-93EC-0050DAB7C5D6}",
    "Visualizers": "{F11D0C25-3C7D-11D4-93F0-0050DAB7C5D6}",
    "Receivers": "{0B8011BF-3C6B-11D4-93EF-0050DAB7C5D6}",
    "Filters": "{161B94D1-3BA4-11D4-93EE-0050DAB7C5D6}",
    "WDM Multiplexers": "{1747A24E-52A0-11D4-9403-0050DAB7C5D6}",
    "Electrical Components": "{1CCD3D1F-8E82-4a3e-92B9-1C9C20572BB1}",
    "Optical Components": "{A5BEC796-4CC4-4a8c-9F1B-345D023EE5CA}",
    "MATLAB": "{6412335E-679E-4fc6-A4CE-216F51442F45}",
    "Passives": "{F11D0C07-3C7D-11D4-93F0-0050DAB7C5D6}",
    "Tools": "{E138711F-3E0D-11D4-93F3-0050DAB7C5D6}",
    "Optical Fibers": "{416EC6F1-529F-11D4-9403-0050DAB7C5D6}",
    "Binary Components": "{498E720E-4E63-48ca-BF47-0A19891A9A5F}",
    "WDM Systems": "{2A9D9567-99DE-4c83-8F05-720F1480B57E}",
    "Network": "{F11D0C16-3C7D-11D4-93F0-0050DAB7C5D6}",
    "Optiwave Software": "{33B1D7C9-2EE1-40c1-B640-96F158649FF0}",
    "Dispersion Compensation": "{DA6309D8-71BD-441f-BC04-A3908C37686C}",
    "Waveguide Amplifier": "{00094873-B580-40c3-B2BA-0A66656F4C68}",
    "Raman Amplifiers": "{10A4FE75-E0B3-11d4-948D-0050DAB7C5D6}",
    "SOA": "{3083FC6C-F741-4dd8-A1A9-B5851670A418}",
    "CATV": "{4462750B-F858-42bb-A415-994DFE4D44BD}",
    "Multimode Fibers": "{24797318-DD42-4f59-8B7A-D12D3BFC9B1B}",
}
EXTRA_LIBS = {}          # discovered at run time: name -> clsid

# ----------------------------------------------------------------------------
# Design parameters (same as the MATLAB model and the Word blueprint)
# ----------------------------------------------------------------------------
N_CH, N_HOP = 4, 3
F0_THZ, DF_GHZ = 193.1, 100.0
FC_GHZ = 15.0
BOOST_DB, NF_DB = 14.0, 4.5
RANGE_KM, DTX_CM, DRX_CM, DIV_MRAD, ADD_LOSS_DB = 300.0, 20.0, 40.0, 0.01, 3.0
GEO_LOSS_DB = 20 * math.log10((DTX_CM / 100 + DIV_MRAD * 1e-3 * RANGE_KM * 1e3) / (DRX_CM / 100))
HOP_LOSS_DB = GEO_LOSS_DB + ADD_LOSS_DB
PRE_DB = round(HOP_LOSS_DB - BOOST_DB, 2)
SEQ = 8192
NSUB, NFFT, NCP = 128, 256, 16
# Optiwave OFDM note: bits at the end of the sequence are lost to the cyclic prefix and must be ignored in the BER
IGNORE_BITS = 512
MODES = {
    "qpsk":  dict(bps=2, bit_rate=25e9, seq=SEQ, spb=32),
    "16qam": dict(bps=4, bit_rate=50e9, seq=SEQ, spb=16),
    "64qam": dict(bps=6, bit_rate=75e9, seq=SEQ, spb=8),
}

LOG, FAILS, NOTES, DUMPED = [], [], [], set()
FOUND = {}               # spec key -> (type, clsid) that worked once


def log(msg):
    print(msg)
    LOG.append(msg)


def warn(msg):
    FAILS.append(msg)
    log("  [!] " + msg)


def note(msg):
    NOTES.append(msg)
    log("  [i] " + msg)


# ----------------------------------------------------------------------------
# Component specifications
# param = (aliases, value, unit, optional)       script = ("script", aliases, expression)
# ----------------------------------------------------------------------------
def P(aliases, value, unit=None, optional=False):
    return (aliases, value, unit, optional)

BITS_SCRIPT = ("script", ["Bits per symbol (b/sym)", "Bits per symbol", "Number of bits per symbol", "Bit per symbol", "Bits/symbol"], "Bit rate / 12.5e9")


def CH(aliases, options, optional=True):
    return ("choice", aliases, options, optional)


def spec(types, libs, params=(), size=(46, 40)):
    return dict(types=types, libs=libs, params=list(params), size=size)


SPECS = {
    "PRBS": spec(["Pseudo-Random Bit Sequence Generator"], ["Transmitters"], [P(["Order", "PRBS order"], 12, None, True)]),
    "QAM": spec(["QAM Sequence Generator"], ["Transmitters", "CATV"], [BITS_SCRIPT]),
    "OFDM": spec(["OFDM Modulator", "OFDM Modulation"], ["Transmitters", "Electrical Components"],
                 [P(["Number of FFT points", "Number of IFFT points", "IFFT points"], NFFT), P(["Number of subcarriers"], NSUB),
                  P(["User defined position"], True, None, True), P(["Position array"], "65", None, True),
                  P(["Number of prefix points", "Prefix points"], NCP)]),
    "QMOD": spec(["Quadrature Modulator", "IQ Modulator"], ["Transmitters", "Electrical Components", "CATV"],
                 [P(["Frequency"], FC_GHZ, "GHz"), P(["Bias"], 0.5, None, True), P(["Gain"], 0.1, None, True)]),
    "AMP": spec(["Electrical Amplifier"], ["Electrical Components", "Transmitters", "Amplifiers"], [P(["Gain"], 0.0, "dB", True)]),
    "LASER": spec(["CW Laser"], ["Transmitters"], [P(["Power"], 10.0, "dBm"), P(["Linewidth"], 0.1, "MHz", True)]),
    "MZM": spec(["Mach-Zehnder Modulator"], ["Transmitters"],
                [P(["Extinction ratio"], 30.0, "dB", True)]),
    "MUX": spec(["WDM Mux 4x1", "WDM Mux", "Ideal Mux"], ["WDM Multiplexers"],
                [P(["Number of input ports"], N_CH, None, True), P(["Bandwidth"], 60.0, "GHz"), P(["Insertion loss"], 3.0, "dB")], size=(50, 140)),
    "DEMUX": spec(["WDM Demux 1x4", "WDM Demux", "Ideal Demux"], ["WDM Multiplexers"],
                  [P(["Number of output ports"], N_CH, None, True), P(["Bandwidth"], 60.0, "GHz"), P(["Insertion loss"], 3.0, "dB")], size=(50, 140)),
    "BOOST": spec(["Optical Amplifier"], ["Amplifiers", "Optical Components"], [P(["Gain"], BOOST_DB, "dB"), P(["Noise figure"], NF_DB, "dB")]),
    "FSO": spec(["Satellite FSO Channel", "Universal FSO Channel", "FSO Channel", "OWC Channel"],
                ["Free Space Optics", "Optical Components", "Passives", "Optical Fibers"],
                [CH(["SAT role"], ["SAT-Tx to SAT-Rx", "SAT-Tx to SAT-Rx (ISL)", "Inter-satellite", "SAT to SAT", "SAT-Tx to SAT-Rx link"]),
                 P(["Transmitter height"], 500.0, "km", True), P(["Receiver height"], 800.0, "km", True),
                 P(["Range", "Link distance", "Distance"], RANGE_KM, "km"), P(["Attenuation"], 0.0, "dB/km", True),
                 P(["Transmitter pointing error angle"], 0.0, "urad", True), P(["Receiver pointing error angle"], 0.0, "urad", True),
                 P(["Beam waist"], 9.87, "cm", True),
                 P(["Beam divergence", "Transmitter beam divergence", "Divergence angle"], DIV_MRAD, "mrad"),
                 P(["Transmitter aperture diameter", "Tx aperture diameter", "Aperture diameter Tx"], DTX_CM, "cm"),
                 P(["Receiver aperture diameter", "Rx aperture diameter", "Aperture diameter Rx"], DRX_CM, "cm"),
                 P(["Additional losses", "Additional loss"], ADD_LOSS_DB, "dB")], size=(60, 40)),
    "PRE": spec(["Optical Amplifier"], ["Amplifiers", "Optical Components"], [P(["Gain"], PRE_DB, "dB"), P(["Noise figure"], NF_DB, "dB")]),
    "FILT": spec(["Gaussian Optical Filter", "Optical Gaussian Filter"], ["Filters"],
                 [P(["Frequency", "Center frequency"], F0_THZ + DF_GHZ * 1e-3 * (N_CH - 1) / 2, "THz"), P(["Bandwidth"], 450.0, "GHz"),
                  P(["Order", "Filter order"], 2, None, True)]),
    "MATLAB": spec(["Matlab Component", "Matlab", "MATLAB Component", "MATLAB"], ["MATLAB"],
                   [P(["Run command"], "hop_monitor1"), P(["Matlab search path", "MATLAB search path", "Search path"], MATLAB_DIR),
                    P(["Sampled signal domain", "Sampled Signal Domain"], "Time", None, True),
                    P(["Reference wavelength"], 1551.3, "nm", True),
                    P(["Number of input ports"], 1, None, True), P(["Number of output ports"], 1, None, True)]),
    "PIN": spec(["Photodetector PIN", "PIN Photodetector"], ["Receivers"], [P(["Responsivity"], 1.0, "A/W"), P(["Dark current"], 10.0, "nA", True)]),
    "LPF_RF": spec(["Low Pass Bessel Filter"], ["Receivers", "Filters", "Electrical Components"], [P(["Cutoff frequency"], 34.0, "GHz"), P(["Order"], 4, None, True)]),
    "QDEMOD": spec(["Quadrature Demodulator", "IQ Demodulator"], ["Receivers", "Electrical Components", "CATV"],
                   [P(["Frequency"], FC_GHZ, "GHz"), P(["Cutoff frequency"], 9.0, "GHz")]),
    "LPF_I": spec(["Low Pass Bessel Filter"], ["Receivers", "Filters", "Electrical Components"], [P(["Cutoff frequency"], 16.0, "GHz"), P(["Order"], 4, None, True)]),
    "LPF_Q": spec(["Low Pass Bessel Filter"], ["Receivers", "Filters", "Electrical Components"], [P(["Cutoff frequency"], 16.0, "GHz"), P(["Order"], 4, None, True)]),
    "OFDMD": spec(["OFDM Demodulator", "OFDM Demodulation"], ["Receivers", "Transmitters", "Electrical Components"],
                  [P(["Number of FFT points", "Number of IFFT points", "IFFT points"], NFFT), P(["Number of subcarriers"], NSUB),
                   P(["User defined position"], True, None, True), P(["Position array"], "65", None, True),
                   P(["Number of prefix points", "Prefix points"], NCP)]),
    "QAMDEC": spec(["QAM Sequence Decoder"], ["Receivers", "Transmitters", "CATV"], [BITS_SCRIPT]),
    "BER": spec(["BER Analyzer"], ["Visualizers"],
                [P(["Ignore start bits"], IGNORE_BITS, None, True),
                 P(["Ignore end bits"], IGNORE_BITS, None, True),
                 P(["Eye must be open"], False, None, True),
                 P(["Delay compensation"], "On", None, True),
                 CH(["Algorithm"], ["Counting", "Error counting", "Direct counting", "Count"])], size=(46, 46)),
    "NRZ": spec(["NRZ Pulse Generator"], ["Transmitters"], size=(46, 40)),
    "FORK": spec(["Fork 1x2", "Electrical Fork 1x2", "Fork"], ["Tools", "Passives", "Binary Components", "Electrical Components", "Transmitters"], size=(36, 36)),
    "MPG": spec(["M-ary Pulse Generator"], ["Transmitters", "Electrical Components"], size=(40, 36)),
    "CONST": spec(["Electrical Constellation Visualizer", "Constellation Visualizer"], ["Visualizers"], size=(46, 46)),
    "EYE": spec(["Eye Diagram Analyzer"], ["Visualizers"],
                [P(["Ignore start bits"], IGNORE_BITS, None, True),
                 P(["Ignore end bits"], IGNORE_BITS, None, True),
                 P(["Eye must be open"], False, None, True),
                 P(["Delay compensation"], "On", None, True)], size=(46, 46)),
    "RFSA": spec(["RF Spectrum Analyzer", "Electrical Spectrum Analyzer"], ["Visualizers"], size=(46, 46)),
    "PM": spec(["Optical Power Meter Visualizer", "Optical Power Meter"], ["Visualizers"], size=(40, 38)),
    "WDMA": spec(["WDM Analyzer"], ["Visualizers"], size=(46, 46)),
    "OSA": spec(["Optical Spectrum Analyzer"], ["Visualizers"], size=(46, 38)),
}


# ----------------------------------------------------------------------------
# Library discovery (registry + GUIDs stored in the saved .osd)
# ----------------------------------------------------------------------------
GUID_RE = re.compile(r"\{[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\}")


def harvest_guids(path):
    out = []
    try:
        data = open(path, "rb").read()
    except Exception:
        return out
    for text in (data.decode("latin-1", "ignore"), data.decode("utf-16le", "ignore")):
        for g in GUID_RE.findall(text):
            g = g.upper()
            if g not in out:
                out.append(g)
    return out


def registry_clsids():
    try:
        import winreg
    except ImportError:
        return []
    found = []
    for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
        try:
            root = winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "CLSID", 0, winreg.KEY_READ | view)
        except OSError:
            continue
        i = 0
        while True:
            try:
                sub = winreg.EnumKey(root, i)
            except OSError:
                break
            i += 1
            path = None
            for srv in ("InprocServer32", "LocalServer32"):
                try:
                    k = winreg.OpenKey(root, sub + "\\" + srv, 0, winreg.KEY_READ | view)
                    path = winreg.QueryValueEx(k, "")[0]
                    break
                except OSError:
                    continue
            if path and any(t in str(path).lower() for t in ("optiwave", "optisystem")):
                try:
                    name = winreg.QueryValue(root, sub)
                except OSError:
                    name = ""
                if (name, sub.upper()) not in found:
                    found.append((name, sub.upper()))
    return found


def discover_libraries(osd, outdir):
    known = {v.upper() for v in LIBS.values()}
    cands = []
    for name, clsid in registry_clsids():
        if clsid not in known:
            cands.append((f"reg:{name or clsid}", clsid))
    for g in harvest_guids(osd):
        if g not in known and all(g != c for _, c in cands):
            cands.append((f"osd:{g}", g))
    for n, c in cands[:500]:
        EXTRA_LIBS[n] = c
    try:
        with open(os.path.join(outdir, "optisystem_clsids.txt"), "w") as f:
            f.write("Extra CLSIDs found (registry + .osd). Send this file if the Free Space Optics channel cannot be created.\n")
            for n, c in cands:
                f.write(f"{c}\t{n}\n")
    except Exception:
        pass
    log(f"library discovery: {len(cands)} extra CLSID candidates (kept in optisystem_clsids.txt)")


# ----------------------------------------------------------------------------
# Low-level helpers
# ----------------------------------------------------------------------------
def n_ports(comp, kind):
    getter = comp.GetInputPort if kind == "in" else comp.GetOutputPort
    n = 0
    for i in range(1, 17):
        try:
            p = getter(i)
        except Exception:
            break
        if p is None:
            break
        n = i
    return n


def sig(port):
    try:
        return str(port.GetSignalType())
    except Exception:
        return "?"


def delete_component(canvas, comp):
    try:
        canvas.DeleteObjectBySID(comp.GetSID())
        return True
    except Exception:
        return False


def candidates(key):
    s = SPECS[key]
    names = list(s["libs"]) + [l for l in LIBS if l not in s["libs"]]
    out = []
    for t in s["types"]:
        if key in FOUND and FOUND[key][0] == t:
            out.append((t, FOUND[key][1], "cached"))
        for lib in names:
            if lib in LIBS:
                out.append((t, LIBS[lib], lib))
    for t in s["types"]:
        for n, c in EXTRA_LIBS.items():
            out.append((t, c, n))
    seen, res = set(), []
    for t, c, n in out:
        if (t, c) not in seen:
            seen.add((t, c))
            res.append((t, c, n))
    return res


def create_component(canvas, key, name, x, y):
    s = SPECS[key]
    w, h = s["size"]
    for t, clsid, lib in candidates(key):
        try:
            comp = canvas.CreateComponent(t, clsid, int(x), int(y), int(w), int(h), 0)
        except Exception:
            continue
        if comp is None:
            continue
        try:
            comp.Name = name
        except Exception:
            note(f"{name}: created as '{t}' but could not be renamed")
        FOUND[key] = (t, clsid)
        log(f"  + {name:<14} <- '{t}'  [{lib}]")
        return comp
    warn(f"{name}: could not create any of {s['types']}. Place it by hand (Component Library search), name it '{name}', then run: python build_model.py --wire")
    return None


def get_component(canvas, key, name, x, y, wire):
    if wire:
        try:
            c = canvas.GetComponentByName(name)
            if c is not None:
                return c
        except Exception:
            pass
        warn(f"{name}: not found in the layout (wire mode); place it and name it exactly '{name}'")
        return None
    return create_component(canvas, key, name, x, y)


def try_set(comp, alias, value, unit):
    variants = [value]
    if isinstance(value, bool):
        variants = [value, "YES" if value else "NO", "True" if value else "False"]
    elif isinstance(value, int):
        variants += [float(value), str(value)]
    elif isinstance(value, float):
        variants += [str(value)]
    for v in variants:
        try:
            if unit:
                try:
                    comp.SetParameterUnit(alias, unit)
                except Exception:
                    pass
            comp.SetParameterValue(alias, v)
            return True
        except Exception:
            continue
    return False


def set_param(comp, cname, aliases, value, unit=None, optional=False):
    for a in aliases:
        if try_set(comp, a, value, unit):
            return True
    msg = f"{cname}: parameter {aliases[0]!r} = {value} {unit or ''} not set"
    (note if optional else warn)(msg + ("  (optional, default kept)" if optional else "; set it by hand"))
    return False


def set_script(comp, cname, aliases, expr):
    for a in aliases:
        try:
            comp.SetParameterMode(a, 3)
            comp.SetParameterScript(a, expr)
            return True
        except Exception:
            continue
    warn(f"{cname}: could not put {aliases[0]!r} in Script mode ({expr}); set Mode = Script, Value = {expr} by hand")
    return False


def set_choice(comp, cname, aliases, options, optional=True):
    for a in aliases:
        for o in options:
            try:
                comp.SetParameterValue(a, o)
                return True
            except Exception:
                continue
    (note if optional else warn)(f"{cname}: choice parameter {aliases[0]!r} could not be set to any of {options}; set it by hand")
    return False


def apply_params(comp, cname, key):
    for p in SPECS[key]["params"]:
        if p[0] == "script":
            set_script(comp, cname, p[1], p[2])
        elif p[0] == "choice":
            set_choice(comp, cname, p[1], p[2], p[3])
        else:
            set_param(comp, cname, *p)


def dump_component(comp, label, outfile):
    lines = [f"### {label}"]
    for kind in ("in", "out"):
        n = n_ports(comp, kind)
        for i in range(1, n + 1):
            p = comp.GetInputPort(i) if kind == "in" else comp.GetOutputPort(i)
            nm = ""
            try:
                nm = str(p.Name)
            except Exception:
                pass
            lines.append(f"  port {kind}{i}: name={nm!r} signal={sig(p)}")
        if n == 0:
            lines.append(f"  no {kind} ports")
    try:
        pm = comp.GetParameterMgr()
        misses = 0
        for i in range(0, 400):
            try:
                o = pm.GetObject(i)
                nm = str(o.Name)
            except Exception:
                misses += 1
                if misses > 60:
                    break
                continue
            misses = 0
            extra = []
            for what, fn in (("type", lambda: o.GetType()), ("unit", lambda: o.GetUnit()), ("value", lambda: o.GetValueString(1))):
                try:
                    extra.append(f"{what}={fn()}")
                except Exception:
                    pass
            lines.append(f"  param[{i}] {nm!r}  " + "  ".join(extra))
    except Exception as e:
        lines.append(f"  (parameter list not available: {type(e).__name__})")
    try:
        with open(outfile, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n\n")
    except Exception:
        pass


def connect(src, dst, label):
    n_o, n_i = n_ports(src, "out"), n_ports(dst, "in")
    used, count = set(), 0
    for o in range(1, n_o + 1):
        po = src.GetOutputPort(o)
        for i in range(1, n_i + 1):
            if i in used:
                continue
            pi = dst.GetInputPort(i)
            try:
                if pi.IsConnected():
                    continue
                if not po.Handshake(pi):
                    continue
                po.Connect(pi)
                used.add(i)
                count += 1
                break
            except Exception:
                continue
    if count == 0:
        warn(f"connection {label}: nothing connected (outputs={n_o}, inputs={n_i}); connect by hand")
    elif count < n_o:
        warn(f"connection {label}: only {count} of {n_o} outputs connected; check by hand")
    else:
        log(f"  - {label}  ({count} port{'s' if count > 1 else ''})")
    return count


def attach_vis(src, out_idx, vis, label, port_name=None):
    """Attach a visualizer to an output port through a monitor; input chosen by signal-type handshake."""
    try:
        po = src.GetOutputPort(out_idx)
    except Exception:
        warn(f"monitor {label}: source has no output {out_idx}")
        return False
    try:
        if not po.HasMonitor():
            po.CreateMonitor()
    except Exception:
        try:
            po.CreateMonitor()
        except Exception:
            pass
    last, n_i = None, n_ports(vis, "in")
    for i in range(1, n_i + 1):
        pi = vis.GetInputPort(i)
        if port_name is not None:
            try:
                if port_name.lower() not in str(pi.Name).lower():
                    continue
            except Exception:
                pass
        try:
            if pi.IsConnected():
                continue
        except Exception:
            pass
        try:
            if not po.Handshake(pi):
                continue
        except Exception:
            pass
        try:
            po.ConnectVisualizer(pi)
            log(f"  ~ {label}  (visualizer input {i})")
            return True
        except Exception as e:
            last = e
    types = ", ".join(sig(vis.GetInputPort(i)) for i in range(1, n_i + 1))
    warn(f"monitor {label}: not attached ({type(last).__name__ if last else 'no compatible free input'}; source signal {sig(po)}; visualizer inputs: {types or 'none'}); attach by hand")
    return False


# ----------------------------------------------------------------------------
# Model construction
# ----------------------------------------------------------------------------
def write_mode_file(mode):
    try:
        d = os.path.join(MATLAB_DIR, "optisystem_data")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "current_mode.txt"), "w") as f:
            f.write(str(MODES[mode]["bps"]))
    except Exception:
        pass


def set_layout(lay, mode):
    m = MODES[mode]
    write_mode_file(mode)
    log(f"== Layout parameters ({mode}) ==")
    try:
        lay.SetParameterValue("Reference wavelength", 1551.3)
        log("  layout Reference wavelength = 1551.3 nm")
    except Exception:
        note("layout 'Reference wavelength' not set; set 1551.3 nm in Layout > Parameters if you want the 4 channels centred")
    for name, val in (("Simulation window", "Set bit rate"), ("Bit rate", m["bit_rate"]),
                      ("Sequence length", m["seq"]), ("Samples per bit", m["spb"]), ("Iterations", 1)):
        try:
            lay.SetParameterValue(name, val)
            log(f"  layout {name} = {val}")
        except Exception as e:
            warn(f"layout parameter {name!r} not set ({type(e).__name__}); set it in Layout > Parameters")


def clear_layout(doc, canvas):
    try:
        doc.RemoveAll(False)
        log("canvas cleared (Document.RemoveAll)")
        return
    except Exception:
        pass
    try:
        canvas.RemoveAll()
        log("canvas cleared (Canvas.RemoveAll)")
    except Exception as e:
        warn(f"could not clear the layout first ({type(e).__name__}); delete all components by hand or you will get duplicates")


def build(doc, mode, with_matlab=True, wire=False, matlab_inline=True, dumpfile=None, const_set=tuple(range(1, N_CH + 1))):
    lm = doc.GetLayoutMgr()
    lay = lm.GetCurrentLayout()
    canvas = lay.GetCurrentCanvas()
    if not wire:
        clear_layout(doc, canvas)
        try:
            canvas.Width, canvas.Height = 3800, 1700
        except Exception:
            pass
    set_layout(lay, mode)
    C = {}
    X0, DX, DYC = 40, 100, 150

    def make(key, name, x, y):
        c = get_component(canvas, key, name, x, y, wire)
        C[name] = c
        if c is not None:
            apply_params(c, name, key)
            if dumpfile and key not in DUMPED:
                DUMPED.add(key)
                dump_component(c, f"{key}  ({name})", dumpfile)
        return c

    log("\n== Transmitters ==")
    for n in range(1, N_CH + 1):
        y = 80 + (n - 1) * DYC
        for s_, key in enumerate(["PRBS", "QAM", "OFDM", "QMOD", "AMP", "MZM"]):
            make(key, f"TX{n}_{key}", X0 + s_ * DX, y)
        make("FORK", f"TX{n}_FORK", X0 + 0.5 * DX - 20, y - 40)
        make("NRZ", f"TX{n}_NRZ", X0 + 0.5 * DX + 25, y - 40)
        las = make("LASER", f"TX{n}_LASER", X0 + 5 * DX, y - 60)
        if las is not None:
            set_param(las, f"TX{n}_LASER", ["Frequency"], round(F0_THZ + (n - 1) * DF_GHZ * 1e-3, 4), "THz")
            set_param(las, f"TX{n}_LASER", ["Random seed index"], n, None, True)
        if C.get(f"TX{n}_PRBS") is not None:
            set_param(C[f"TX{n}_PRBS"], f"TX{n}_PRBS", ["Random seed index"], n, None, True)

    xm = X0 + 6 * DX + 40
    make("MUX", "MUX", xm, 80 + 1.5 * DYC - 40)

    log("\n== Hops ==")
    x, prev = xm + 110, "MUX"
    for k in range(1, N_HOP + 1):
        ym = 80 + 1.5 * DYC
        for key, dx in (("BOOST", 0), ("FSO", 90), ("PRE", 190), ("FILT", 280)):
            make(key, f"H{k}_{key}", x + dx, ym)
        if with_matlab:
            make("MATLAB", f"H{k}_MATLAB", x + 280, ym + 200)
            if C.get(f"H{k}_MATLAB") is not None:
                set_param(C[f"H{k}_MATLAB"], f"H{k}_MATLAB", ["Run command"], f"hop_monitor{k}")
                if dumpfile and "MATLAB_AFTER" not in DUMPED:
                    DUMPED.add("MATLAB_AFTER")
                    dump_component(C[f"H{k}_MATLAB"], f"MATLAB after setting the port counts (H{k}_MATLAB)", dumpfile)
        for idx, (nm, key) in enumerate((("PM_A", "PM"), ("PM_B", "PM"), ("PM_C", "PM"), ("WDM", "WDMA"), ("OSA", "OSA"))):
            make(key, f"H{k}_{nm}", x + 40 + idx * 70, ym + 120)
        x += 400
        chain = [f"H{k}_BOOST", f"H{k}_FSO", f"H{k}_PRE", f"H{k}_FILT"]
        for a, b in [(prev, chain[0])] + list(zip(chain[:-1], chain[1:])):
            if C.get(a) is not None and C.get(b) is not None:
                connect(C[a], C[b], f"{a} -> {b}")
            else:
                log(f"  . {a} -> {b}: skipped (component missing)")
        for out_name, vis in ((f"H{k}_BOOST", f"H{k}_PM_A"), (f"H{k}_FSO", f"H{k}_PM_B"), (f"H{k}_FILT", f"H{k}_PM_C"),
                              (f"H{k}_FILT", f"H{k}_WDM"), (f"H{k}_FILT", f"H{k}_OSA")):
            if C.get(out_name) is not None and C.get(vis) is not None:
                attach_vis(C[out_name], 1, C[vis], f"{out_name} -> {vis}")
        prev = chain[-1]

    log("\n== Receivers ==")
    dm = make("DEMUX", "DEMUX", x, 80 + 1.5 * DYC - 40)
    if dm is not None:
        for i in range(N_CH):
            f = round(F0_THZ + i * DF_GHZ * 1e-3, 4)
            ok = False
            for pat in ("Frequency[{i}]", "Frequency {i}", "Frequency{i}", "Frequency ({i})", "Frequency[{j}]", "Frequency {j}"):
                if try_set(dm, pat.format(i=i, j=i + 1), f, "THz"):
                    ok = True
                    break
            if not ok:
                warn(f"DEMUX: port {i + 1} centre frequency {f} THz not set; open DEMUX and set the port frequencies 193.1 .. 193.4 THz")
    if C.get(prev) is not None and dm is not None:
        connect(C[prev], dm, f"{prev} -> DEMUX")

    xr = x + 110
    for n in range(1, N_CH + 1):
        y = 80 + (n - 1) * DYC
        for s_, key in enumerate(["PIN", "LPF_RF", "QDEMOD", "LPF_I", "OFDMD", "QAMDEC"]):
            make(key, f"RX{n}_{key}", xr + s_ * DX, y)
        make("LPF_Q", f"RX{n}_LPF_Q", xr + 3 * DX, y + 60)
        for j, key in enumerate(["BER", "CONST", "EYE", "RFSA"]):
            make(key, f"RX{n}_{key}", xr + (6 + j) * DX, y)
        make("NRZ", f"RX{n}_NRZ", xr + 6 * DX, y + 70)
        use_const = n in const_set
        if use_const:
            for nm_, key_, dx_, dy_ in (("FORK_I", "FORK", 4.5, 70), ("FORK_Q", "FORK", 4.5, 110),
                                        ("MPG_I", "MPG", 5.5, 80), ("MPG_Q", "MPG", 5.5, 120)):
                make(key_, f"RX{n}_{nm_}", xr + dx_ * DX, y + dy_)
        link = lambda a, b: (C.get(a) is not None and C.get(b) is not None) and connect(C[a], C[b], f"{a} -> {b}")
        if dm is not None and C.get(f"RX{n}_PIN") is not None:
            try:
                dm.GetOutputPort(n).Connect(C[f"RX{n}_PIN"].GetInputPort(1))
                log(f"  - DEMUX out {n} -> RX{n}_PIN")
            except Exception:
                warn(f"DEMUX output {n} -> RX{n}_PIN not connected; connect by hand")
        link(f"RX{n}_PIN", f"RX{n}_LPF_RF")
        link(f"RX{n}_LPF_RF", f"RX{n}_QDEMOD")
        qd, od = C.get(f"RX{n}_QDEMOD"), C.get(f"RX{n}_OFDMD")
        for oi, lp in ((1, f"RX{n}_LPF_I"), (2, f"RX{n}_LPF_Q")):
            if qd is not None and C.get(lp) is not None:
                try:
                    qd.GetOutputPort(oi).Connect(C[lp].GetInputPort(1))
                    log(f"  - RX{n}_QDEMOD out {oi} -> {lp}")
                except Exception:
                    warn(f"RX{n}_QDEMOD output {oi} -> {lp} not connected; connect by hand")
        for ii, lp in ((1, f"RX{n}_LPF_I"), (2, f"RX{n}_LPF_Q")):
            if od is not None and C.get(lp) is not None:
                try:
                    C[lp].GetOutputPort(1).Connect(od.GetInputPort(ii))
                    log(f"  - {lp} -> RX{n}_OFDMD in {ii}")
                except Exception:
                    warn(f"{lp} -> RX{n}_OFDMD input {ii} not connected; connect by hand")
        dec = C.get(f"RX{n}_QAMDEC")
        # --- OFDM demodulator -> decoder (through forks when the constellation branch is wanted)
        forks_ok = use_const and all(C.get(f"RX{n}_{k_}") is not None for k_ in ("FORK_I", "FORK_Q", "MPG_I", "MPG_Q")) \
            and od is not None and dec is not None and n_ports(C[f"RX{n}_FORK_I"], "out") >= 2
        if forks_ok:
            try:
                for oi, (fk, mp, ci) in enumerate((("FORK_I", "MPG_I", 1), ("FORK_Q", "MPG_Q", 2)), start=1):
                    od.GetOutputPort(oi).Connect(C[f"RX{n}_{fk}"].GetInputPort(1))
                    C[f"RX{n}_{fk}"].GetOutputPort(1).Connect(dec.GetInputPort(oi))
                    C[f"RX{n}_{fk}"].GetOutputPort(2).Connect(C[f"RX{n}_{mp}"].GetInputPort(1))
                    if C.get(f"RX{n}_CONST") is not None:
                        attach_vis(C[f"RX{n}_{mp}"], 1, C[f"RX{n}_CONST"], f"RX{n}_{mp} -> RX{n}_CONST",
                                   port_name="- I" if ci == 1 else "- Q")
                log(f"  - RX{n}_OFDMD -> forks -> RX{n}_QAMDEC and constellation branch")
            except Exception as e:
                warn(f"RX{n}: constellation branch wiring failed ({type(e).__name__}); connect OFDMD -> QAMDEC directly by hand")
        else:
            if use_const:
                note(f"RX{n}: constellation branch needs 'Fork 1x2' and 'M-ary Pulse Generator' (not all were created); OFDMD wired straight to the decoder. The M-ary output cannot feed the electrical constellation visualizer directly.")
            link(f"RX{n}_OFDMD", f"RX{n}_QAMDEC")
        # --- BER Analyzer: 3-port complete matching (Port 1: Bit Sequence, Port 2: Reference, Port 3: Input)
        ber = C.get(f"RX{n}_BER")
        if ber is not None:
            if C.get(f"TX{n}_PRBS") is not None:
                attach_vis(C[f"TX{n}_PRBS"], 1, ber, f"TX{n}_PRBS -> RX{n}_BER (Bit Sequence)", port_name="Bit Sequence")
            if C.get(f"TX{n}_NRZ") is not None:
                attach_vis(C[f"TX{n}_NRZ"], 1, ber, f"TX{n}_NRZ -> RX{n}_BER (Reference)", port_name="Reference")
            if dec is not None and C.get(f"RX{n}_NRZ") is not None:
                if connect(dec, C[f"RX{n}_NRZ"], f"RX{n}_QAMDEC -> RX{n}_NRZ"):
                    attach_vis(C[f"RX{n}_NRZ"], 1, ber, f"RX{n}_NRZ -> RX{n}_BER (Input)", port_name="Input")

        # --- Eye Diagram Analyzer: 3-port complete matching (Port 1: Bit Sequence, Port 2: Reference, Port 3: Input)
        eye = C.get(f"RX{n}_EYE")
        if eye is not None:
            if C.get(f"TX{n}_PRBS") is not None:
                attach_vis(C[f"TX{n}_PRBS"], 1, eye, f"TX{n}_PRBS -> RX{n}_EYE (Bit Sequence)", port_name="Bit Sequence")
            if C.get(f"TX{n}_NRZ") is not None:
                attach_vis(C[f"TX{n}_NRZ"], 1, eye, f"TX{n}_NRZ -> RX{n}_EYE (Reference)", port_name="Reference")
            if C.get(f"RX{n}_NRZ") is not None:
                attach_vis(C[f"RX{n}_NRZ"], 1, eye, f"RX{n}_NRZ -> RX{n}_EYE (Input)", port_name="Input")
        if C.get(f"RX{n}_RFSA") is not None and C.get(f"RX{n}_PIN") is not None:
            attach_vis(C[f"RX{n}_PIN"], 1, C[f"RX{n}_RFSA"], f"RX{n}_PIN -> RX{n}_RFSA")

    log("\n== Transmitter wiring ==")
    for n in range(1, N_CH + 1):
        t = lambda a, b: (C.get(a) is not None and C.get(b) is not None) and connect(C[a], C[b], f"{a} -> {b}")
        if C.get(f"TX{n}_FORK") is not None and C.get(f"TX{n}_NRZ") is not None:
            connect(C[f"TX{n}_PRBS"], C[f"TX{n}_FORK"], f"TX{n}_PRBS -> TX{n}_FORK")
            try:
                C[f"TX{n}_FORK"].GetOutputPort(1).Connect(C[f"TX{n}_QAM"].GetInputPort(1))
                C[f"TX{n}_FORK"].GetOutputPort(2).Connect(C[f"TX{n}_NRZ"].GetInputPort(1))
            except Exception:
                t(f"TX{n}_PRBS", f"TX{n}_QAM")
        else:
            t(f"TX{n}_PRBS", f"TX{n}_QAM")
        t(f"TX{n}_QAM", f"TX{n}_OFDM")
        t(f"TX{n}_OFDM", f"TX{n}_QMOD")
        t(f"TX{n}_QMOD", f"TX{n}_AMP")
        t(f"TX{n}_AMP", f"TX{n}_MZM")
        t(f"TX{n}_LASER", f"TX{n}_MZM")
        if C.get(f"TX{n}_MZM") is not None and C.get("MUX") is not None:
            try:
                C[f"TX{n}_MZM"].GetOutputPort(1).Connect(C["MUX"].GetInputPort(n))
                log(f"  - TX{n}_MZM -> MUX in {n}")
            except Exception:
                warn(f"TX{n}_MZM -> MUX input {n} not connected; connect by hand")

    if with_matlab:
        log("\n== Matlab components ==")
        for k in range(1, N_HOP + 1):
            m = C.get(f"H{k}_MATLAB")
            if m is None:
                continue
            ni, no = n_ports(m, "in"), n_ports(m, "out")
            fl = C.get(f"H{k}_FILT")
            if matlab_inline and ni >= 1 and no >= 1 and fl is not None:
                try:
                    po = fl.GetOutputPort(1)
                    if not po.Handshake(m.GetInputPort(1)):
                        raise RuntimeError("signal types differ: set the Matlab input/output port type to Optical")
                    dst = None
                    try:
                        dst = po.GetConnection()
                    except Exception:
                        pass
                    try:
                        po.Disconnect()
                    except Exception:
                        pass
                    po.Connect(m.GetInputPort(1))
                    if dst is not None:
                        m.GetOutputPort(1).Connect(dst)
                    log(f"  - H{k}_MATLAB inserted after H{k}_FILT")
                except Exception as e:
                    warn(f"H{k}_MATLAB could not be inserted in the signal path ({e}); open it, Inputs and Outputs tab = 1 optical in / 1 optical out, then run: python build_model.py --wire")
                    try:   # restore the direct link if we cut it
                        nb = C.get(f"H{k + 1}_BOOST") or C.get("DEMUX")
                        if nb is not None and not fl.GetOutputPort(1).IsConnected():
                            connect(fl, nb, f"H{k}_FILT -> next (restored)")
                    except Exception:
                        pass
            else:
                note(f"H{k}_MATLAB not in the signal path (inputs={ni}, outputs={no}). Open it, Inputs and Outputs tab = 1 optical input + 1 optical output, then run: python build_model.py --wire")
    try:
        canvas.UpdateAll()
    except Exception:
        pass
    return C


# ----------------------------------------------------------------------------
# Running + exporting results for MATLAB
# ----------------------------------------------------------------------------
def result(doc, comp_name, names):
    for n in names:
        try:
            v = doc.GetComponentResultValue("", 1, comp_name, n)
            if v is not None:
                return float(v)
        except Exception:
            continue
    return None


def run_and_collect(doc, lay, mode, rows):
    set_layout(lay, mode)
    log(f"\n== Calculating ({mode}) ==")
    try:
        doc.CalculateProject(False, True)
    except Exception as e:
        warn(f"calculation failed ({type(e).__name__}): {e}")
        return
    bps = MODES[mode]["bps"]
    for k in range(1, N_HOP + 1):
        tot = result(doc, f"H{k}_PM_C", ["Total Power (W)"])
        pch = 10 * math.log10(tot * 1e3 / N_CH) if tot and tot > 0 else float("nan")
        osnr = result(doc, f"H{k}_WDM", ["Max. OSNR (dB)", "Min. OSNR (dB)"])
        rows.append([bps, k, 0, pch, osnr if osnr is not None else float("nan"), float("nan"), float("nan"), float("nan")])
    for n in range(1, N_CH + 1):
        ber = result(doc, f"RX{n}_BER", ["Min. BER", "BER", "Max. Log of BER"])
        evm = result(doc, f"RX{n}_CONST", ["EVM (%)", "EVM", "Min. EVM (%)"])
        rows.append([bps, N_HOP, n, float("nan"), float("nan"), float("nan"),
                     evm if evm is not None else float("nan"), ber if ber is not None else float("nan")])


def calibrate(doc, lay, C):
    """Measure hop 1 loss with the power meters and set every pre-amp gain so the hop output returns to the hop input power."""
    set_layout(lay, "qpsk")
    log("\n== Calibration run (QPSK) ==")
    try:
        doc.CalculateProject(False, True)
    except Exception as e:
        warn(f"calibration run failed ({type(e).__name__}); skipped")
        return
    a = result(doc, "H1_PM_A", ["Total Power (W)"])
    b = result(doc, "H1_PM_B", ["Total Power (W)"])
    if not a or not b or a <= 0 or b <= 0:
        warn("calibration: could not read the power meters (names of results differ); set the pre-amp gain by hand = hop loss - booster gain")
        return
    loss = 10 * math.log10(a / b)
    gain = round(loss - BOOST_DB, 2)
    log(f"  measured hop loss {loss:.2f} dB (design {HOP_LOSS_DB:.2f} dB) -> pre-amp gain {gain} dB")
    for k in range(1, N_HOP + 1):
        if C.get(f"H{k}_PRE") is not None:
            set_param(C[f"H{k}_PRE"], f"H{k}_PRE", ["Gain"], gain, "dB")


def export_rows(rows, outdir):
    os.makedirs(outdir, exist_ok=True)
    fn = os.path.join(outdir, "optisystem_results.csv")
    with open(fn, "w") as f:
        f.write("BitsPerSym,Hop,Channel,Pout_dBm,OSNR_dB,SNR_dB,EVM_pct,BER\n")
        for r in rows:
            f.write(",".join("NaN" if (isinstance(v, float) and math.isnan(v)) else str(v) for v in r) + "\n")
    log(f"results written to {fn} (run_all.m overlays them; NaN = value could not be read automatically)")


# ----------------------------------------------------------------------------
def connect_optisystem(osd):
    try:
        import win32com.client as wc
    except ImportError:
        sys.exit("pywin32 is missing: run  pip install pywin32  (64-bit Python on Windows)")
    app, last = None, None
    for attempt in range(12):
        try:
            app = wc.Dispatch("optisystem.application")
            break
        except Exception as e:
            last = e
            time.sleep(3)
    if app is None:
        sys.exit(f"Could not start OptiSystem through COM ({last}). Start OptiSystem once as administrator, close it, and retry.")
    doc = None
    for attempt in range(15):
        try:
            if os.path.exists(osd):
                try:
                    app.Open(osd)
                except AttributeError:
                    pass          # OptiSystem still starting, or the document is already open
            doc = app.GetActiveDocument()
            if doc is not None:
                break
        except Exception as e:
            last = e
        if attempt == 5:
            try:
                app = wc.gencache.EnsureDispatch("optisystem.application")
            except Exception:
                pass
        time.sleep(3)
    if doc is None:
        if not os.path.exists(osd):
            sys.exit(f"Create an empty project in OptiSystem (File > New) and save it as\n  {osd}\nthen run this script again.")
        sys.exit(f"Could not open the project ({last}). Close every OptiSystem window and run the script again.")
    return app, doc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--osd", default=os.path.join(MODEL_DIR, OSD_NAME))
    ap.add_argument("--mode", choices=list(MODES), default="qpsk")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--run-all", action="store_true")
    ap.add_argument("--wire", action="store_true", help="do not create components; set parameters and connect existing ones by name")
    ap.add_argument("--no-inline", action="store_true", help="leave the Matlab components outside the signal path")
    ap.add_argument("--calibrate", action="store_true", help="after building, run once and set the pre-amp gains from the measured hop loss")
    ap.add_argument("--const-all", action="store_true", help="constellation branch for all 4 receivers (default: receiver 1 only)")
    ap.add_argument("--matlab-inline", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--no-matlab", action="store_true")
    ap.add_argument("--inspect", metavar="NAME")
    ap.add_argument("--dump", metavar="TYPE")
    ap.add_argument("--keep-open", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        import mock_optisystem
        sys.exit(mock_optisystem.selftest(sys.modules[__name__]))

    outdir = os.path.dirname(os.path.abspath(a.osd))
    dumpfile = os.path.join(outdir, "component_dump.txt")
    app, doc = connect_optisystem(a.osd)
    lay = doc.GetLayoutMgr().GetCurrentLayout()
    canvas = lay.GetCurrentCanvas()

    if a.inspect:
        c = canvas.GetComponentByName(a.inspect)
        open(dumpfile, "w").close()
        dump_component(c, a.inspect, dumpfile)
        print(open(dumpfile, encoding="utf-8").read())
        return
    if a.dump:
        discover_libraries(a.osd, outdir)
        SPECS["_dump"] = spec([a.dump], [])
        c = create_component(canvas, "_dump", "DUMP_TMP", 20, 20)
        if c is not None:
            dump_component(c, a.dump, dumpfile)
            print(open(dumpfile, encoding="utf-8").read())
        return

    discover_libraries(a.osd, outdir)
    open(dumpfile, "w").close()
    C = build(doc, a.mode, with_matlab=not a.no_matlab, wire=a.wire, matlab_inline=not a.no_inline, dumpfile=dumpfile,
              const_set=tuple(range(1, N_CH + 1)))
    if a.calibrate:
        calibrate(doc, lay, C)
    try:
        doc.Save(a.osd)
        log(f"\nsaved {a.osd}")
    except Exception as e:
        warn(f"could not save ({type(e).__name__}); use File > Save As in OptiSystem")

    rows = []
    if a.run:
        run_and_collect(doc, lay, a.mode, rows)
    if a.run_all:
        for m in ("qpsk", "16qam", "64qam"):
            run_and_collect(doc, lay, m, rows)
    if rows:
        export_rows(rows, os.path.join(MATLAB_DIR, "optisystem_data"))

    with open(os.path.join(outdir, "build_log.txt"), "w") as f:
        f.write("\n".join(LOG))
        f.write(f"\n\n{len(FAILS)} items need attention:\n" + "\n".join(" - " + x for x in FAILS) + "\n")
        f.write(f"\n{len(NOTES)} notes:\n" + "\n".join(" - " + x for x in NOTES) + "\n")
    print(f"\nDone. {len(FAILS)} item(s) need attention (listed above and in build_log.txt); component_dump.txt lists parameter names.")
    if not a.keep_open:
        try:
            doc.Save(a.osd)
            app.Quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()
