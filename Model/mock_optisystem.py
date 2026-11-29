"""Tiny fake of the OptiSystem COM objects, used only by  build_model.py --selftest.
It reproduces what the real component_dump.txt of OptiSystem 23.1 showed (port names, parameter names)."""


class Port:
    def __init__(self, name, sig, owner):
        self.Name, self.sig, self.peer, self.monitor, self.owner = name, sig, None, False, owner

    def GetSignalType(self):
        return self.sig

    def Handshake(self, other):
        return self.sig == other.sig or "any" in (self.sig, other.sig)

    def Connect(self, other):
        if self.peer is not None or other.peer is not None:
            raise RuntimeError("already connected")
        if not self.Handshake(other):
            raise RuntimeError("incompatible")
        self.peer, other.peer = other, self

    def Disconnect(self):
        if self.peer is not None:
            self.peer.peer = None
            self.peer = None

    def GetConnection(self):
        return self.peer

    def IsConnected(self):
        return self.peer is not None

    def HasMonitor(self):
        return self.monitor

    def CreateMonitor(self):
        self.monitor = True

    def ConnectVisualizer(self, vport):
        if not self.monitor:
            raise RuntimeError("monitor missing")
        if not self.Handshake(vport):
            raise RuntimeError("incompatible")
        vport.peer = self


def ins(*names):
    return [(n.split(":")[0], n.split(":")[1]) for n in names]


PORTS = {   # type -> (inputs [(name, signal)], outputs)
    "Pseudo-Random Bit Sequence Generator": ([], ins("Bit Sequence:bin")),
    "QAM Sequence Generator": (ins("Bit Sequence:bin"), ins("Output - I:mary", "Output - Q:mary")),
    "OFDM Modulator": (ins("Input - I 1:mary", "Input - Q 1:mary"), ins("Output - I:el", "Output - Q:el")),
    "Quadrature Modulator": (ins("Input - I:el", "Input - Q:el"), ins("Output:el")),
    "Electrical Amplifier": (ins("Input:el"), ins("Output:el")),
    "CW Laser": ([], ins("Output:opt")),
    "Mach-Zehnder Modulator": (ins("Modulation:el", "Carrier:opt"), ins("Output:opt")),
    "WDM Mux 4x1": (ins("Input 1:opt", "Input 2:opt", "Input 3:opt", "Input 4:opt"), ins("Output:opt")),
    "Optical Amplifier": (ins("Input:opt"), ins("Output:opt")),
    "Satellite FSO Channel": (ins("Input:opt"), ins("Output:opt")),
    "Gaussian Optical Filter": (ins("Input:opt"), ins("Output:opt")),
    "Matlab Component": ([], []),
    "WDM Demux 1x4": (ins("Input:opt"), ins("Output 1:opt", "Output 2:opt", "Output 3:opt", "Output 4:opt")),
    "Photodetector PIN": (ins("Input:opt"), ins("Output:el")),
    "Low Pass Bessel Filter": (ins("Input:el"), ins("Output:el")),
    "Quadrature Demodulator": (ins("Input:el"), ins("Output - I:el", "Output - Q:el")),
    "OFDM Demodulator": (ins("Input - I:el", "Input - Q:el"), ins("Output - I 1:mary", "Output - Q 1:mary")),
    "QAM Sequence Decoder": (ins("Input - I:mary", "Input - Q:mary"), ins("Bit Sequence:bin")),
    "BER Analyzer": (ins("Bit Sequence:bin", "Reference:el", "Input:el"), []),
    "Electrical Constellation Visualizer": (ins("Electrical - I:el", "Electrical - Q:el"), []),
    "Eye Diagram Analyzer": (ins("Bit Sequence:bin", "Reference:el", "Input:el"), []),
    "RF Spectrum Analyzer": (ins("Electrical:el"), []),
    "Optical Power Meter Visualizer": (ins("Input:opt"), []),
    "WDM Analyzer": (ins("Input:opt"), []),
    "Optical Spectrum Analyzer": (ins("Input:opt"), []),
    "NRZ Pulse Generator": (ins("Bit Sequence:bin"), ins("Output:el")),
    "Fork 1x2": (ins("Input:any"), ins("Output 1:any", "Output 2:any")),
    "M-ary Pulse Generator": (ins("Input:mary"), ins("Output:el")),
}
FSO_CLSID = "{AAAAAAAA-0000-0000-0000-000000000001}"
KNOWN_PARAMS = {   # parameter names that really exist in 23.1 (from the real dump); everything else raises
    "Bits per symbol (b/sym)", "Number of FFT points", "Number of subcarriers", "User defined position", "Position array",
    "Number of prefix points", "Frequency", "Gain", "Bias", "Power", "Linewidth", "Extinction ratio", "Bandwidth", "Insertion loss",
    "Noise figure", "Range", "Attenuation", "Additional losses", "Beam divergence", "Beam waist", "Transmitter aperture diameter",
    "Receiver aperture diameter", "Transmitter height", "Receiver height", "Transmitter pointing error angle",
    "Receiver pointing error angle", "SAT role", "Order", "Responsivity", "Dark current", "Cutoff frequency", "Ignore end bits",
    "Eye must be open", "Algorithm", "Run command", "Matlab search path", "Sampled signal domain", "Reference wavelength",
    "Number of input ports", "Number of output ports", "Random seed index", "Frequency[0]", "Frequency[1]", "Frequency[2]", "Frequency[3]",
}
INT_ONLY = {"Number of FFT points"}      # accepts float/str but not Python int (simulated type quirk)


class ParamMgr:
    def __init__(self, comp):
        self.c = comp

    def GetObject(self, i):
        names = sorted(self.c.params)
        if i < 1 or i > len(names):
            raise IndexError
        o = type("P", (), {})()
        o.Name = names[i - 1]
        o.GetType = lambda: 2
        o.GetUnit = lambda: ""
        o.GetValueString = lambda it: str(self.c.params.get(names[i - 1], ""))
        return o


class Comp:
    def __init__(self, t, canvas):
        self.t, self.Name, self.params, self.modes, self.canvas = t, "", {}, {}, canvas
        ins_, outs_ = PORTS[t]
        self.ins = [Port(n, s, self) for n, s in ins_]
        self.outs = [Port(n, s, self) for n, s in outs_]
        self.sid = id(self)

    def GetSID(self):
        return self.sid

    def GetParameterMgr(self):
        return ParamMgr(self)

    def GetInputPort(self, i):
        if not 1 <= i <= len(self.ins):
            raise IndexError("no such port")
        return self.ins[i - 1]

    def GetOutputPort(self, i):
        if not 1 <= i <= len(self.outs):
            raise IndexError("no such port")
        return self.outs[i - 1]

    def SetParameterValue(self, n, v):
        if n not in KNOWN_PARAMS:
            raise KeyError(n)
        if n in INT_ONLY and isinstance(v, int) and not isinstance(v, bool):
            raise TypeError("needs double")
        if n == "SAT role" and v != "SAT-Tx to SAT-Rx":
            raise ValueError(v)
        if n == "Algorithm" and v != "Counting":
            raise ValueError(v)
        if self.t == "Matlab Component" and n == "Number of input ports" and not self.ins:
            self.ins = [Port("Input 1", "opt", self)]
        if self.t == "Matlab Component" and n == "Number of output ports" and not self.outs:
            self.outs = [Port("Output 1", "opt", self)]
        self.params[n] = v

    def SetParameterUnit(self, n, u):
        pass

    def SetParameterMode(self, n, m):
        if n not in KNOWN_PARAMS:
            raise KeyError(n)
        self.modes[n] = m

    def SetParameterScript(self, n, s):
        if self.modes.get(n) != 3:
            raise RuntimeError("mode")
        self.params[n] = s


class Canvas:
    def __init__(self):
        self.comps, self.Width, self.Height = [], 0, 0

    def CreateComponent(self, t, clsid, x, y, w, h, upd):
        if t not in PORTS:
            raise RuntimeError("unknown type")
        if t == "Matlab Component" and clsid != "{6412335E-679E-4fc6-A4CE-216F51442F45}":
            raise RuntimeError("wrong library")
        if t == "Satellite FSO Channel" and clsid != FSO_CLSID:
            raise RuntimeError("wrong library")
        c = Comp(t, self)
        self.comps.append(c)
        return c

    def GetComponentByName(self, name):
        for c in self.comps:
            if c.Name == name:
                return c
        raise KeyError(name)

    def DeleteObjectBySID(self, sid):
        self.comps = [c for c in self.comps if c.sid != sid]

    def RemoveAll(self):
        self.comps = []

    def UpdateAll(self):
        pass


class Layout:
    def __init__(self):
        self.canvas, self.p = Canvas(), {}

    def GetCurrentCanvas(self):
        return self.canvas

    def SetParameterValue(self, n, v):
        self.p[n] = v


class Doc:
    def __init__(self):
        self.layout, self.saved = Layout(), None

    def GetLayoutMgr(self):
        return self

    def GetCurrentLayout(self):
        return self.layout

    def RemoveAll(self, msg):
        self.layout.canvas.RemoveAll()

    def Save(self, p):
        self.saved = p

    def CalculateProject(self, a, b):
        pass

    def GetComponentResultValue(self, lay, it, comp, name):
        if name == "Total Power (W)":
            return {"H1_PM_A": 1e-1, "H1_PM_B": 1e-1 / 10 ** 2.106}.get(comp, 4e-3)
        if name == "Max. OSNR (dB)":
            return 40.0
        raise KeyError(name)


def selftest(bm):
    import os, tempfile
    ok = True

    def chk(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("SELFTEST FAIL:", msg)

    tmp = tempfile.mkdtemp()
    bm.MATLAB_DIR = tmp
    osd = os.path.join(tmp, "x.osd")
    open(osd, "wb").write(b"junk " + FSO_CLSID.encode() + b" more junk")
    bm.discover_libraries(osd, tmp)
    chk(FSO_CLSID in bm.EXTRA_LIBS.values(), "CLSID harvested from .osd")

    doc = Doc()
    for run in (1, 2):                                   # rebuilding must not duplicate
        bm.LOG.clear(); bm.FAILS.clear(); bm.NOTES.clear(); bm.DUMPED.clear()
        C = bm.build(doc, "qpsk", with_matlab=True, dumpfile=os.path.join(tmp, "dump.txt"))
        n_comps = len(doc.layout.canvas.comps)
        chk(n_comps == len([v for v in C.values() if v is not None]), f"run {run}: component count {n_comps}")
    made = sum(1 for v in C.values() if v is not None)
    chk(made == len(C), f"{len(C) - made} components not created")
    chk(all(C[f"TX{n}_MZM"].outs[0].peer is C["MUX"].ins[n - 1] for n in range(1, 5)), "MZM -> MUX")
    chk(C["TX2_MZM"].ins[0].peer is C["TX2_QMOD"].outs[0] or C["TX2_MZM"].ins[0].peer is C["TX2_AMP"].outs[0], "MZM modulation input")
    chk(C["TX2_MZM"].ins[1].peer is C["TX2_LASER"].outs[0], "MZM carrier input")
    chk(C["H1_FSO"].ins[0].peer is C["H1_BOOST"].outs[0] and C["H1_PRE"].ins[0].peer is C["H1_FSO"].outs[0], "BOOST -> FSO -> PRE")
    chk(C["H1_FILT"].outs[0].peer is C["H1_MATLAB"].ins[0] and C["H1_MATLAB"].outs[0].peer is C["H2_BOOST"].ins[0], "Matlab inline after hop 1")
    chk(C["H3_MATLAB"].outs[0].peer is C["DEMUX"].ins[0], "Matlab -> DEMUX")
    chk(C["RX1_PIN"].ins[0].peer is C["DEMUX"].outs[0] and C["RX4_PIN"].ins[0].peer is C["DEMUX"].outs[3], "DEMUX -> RX")
    chk(C["RX3_OFDMD"].ins[0].peer is C["RX3_LPF_I"].outs[0] and C["RX3_OFDMD"].ins[1].peer is C["RX3_LPF_Q"].outs[0], "OFDM demod I/Q")
    b = C["RX1_BER"]
    chk(b.ins[0].peer is not None and b.ins[2].peer is not None and b.ins[1].peer is None, "BER: bit sequence + NRZ input attached, reference free")
    chk(C["RX1_NRZ"].ins[0].peer is C["RX1_QAMDEC"].outs[0], "decoder -> NRZ")
    chk(C["RX1_EYE"].ins[2].peer is not None and C["RX1_EYE"].ins[1].peer is None, "eye analyzer uses the 'Input' port")
    chk(C["RX1_CONST"].ins[0].peer is not None and C["RX1_CONST"].ins[1].peer is not None, "constellation inputs attached (RX1)")
    chk(C["RX1_QAMDEC"].ins[0].peer is C["RX1_FORK_I"].outs[0] and C["RX1_MPG_I"].ins[0].peer is C["RX1_FORK_I"].outs[1], "forks on RX1")
    chk(C["RX2_QAMDEC"].ins[0].peer is C["RX2_OFDMD"].outs[0], "RX2 direct OFDMD -> decoder")
    chk("RX2_FORK_I" not in C, "no constellation branch on RX2 by default")
    chk(C["TX1_OFDM"].params.get("Number of FFT points") in (256.0, "256"), "FFT points via float/str fallback")
    chk(C["TX1_OFDM"].params.get("Position array") == "65", "subcarrier position")
    chk(C["TX1_QAM"].modes.get("Bits per symbol (b/sym)") == 3, "QAM script mode on the real parameter name")
    chk(C["H1_FSO"].params.get("SAT role") == "SAT-Tx to SAT-Rx", "SAT role choice")
    chk(abs(C["TX3_LASER"].params["Frequency"] - 193.3) < 1e-9, "laser frequency")
    chk(abs(C["H1_PRE"].params["Gain"] - bm.PRE_DB) < 1e-9, "pre-amp gain")
    chk(C["H2_MATLAB"].params.get("Run command") == "hop_monitor2", "Matlab run command per hop")
    chk(os.path.getsize(os.path.join(tmp, "dump.txt")) > 0, "component_dump.txt written")
    chk(os.path.exists(os.path.join(tmp, "optisystem_data", "current_mode.txt")), "current_mode.txt written")
    chk(not bm.FAILS, f"unexpected warnings: {bm.FAILS}")

    bm.calibrate(doc, doc.layout, C)
    chk(abs(C["H2_PRE"].params["Gain"] - round(bm.HOP_LOSS_DB - bm.BOOST_DB, 2)) < 0.02, "calibration sets the pre-amp gain")

    bm.LOG.clear(); bm.FAILS.clear(); bm.NOTES.clear()
    doc.layout.canvas.GetComponentByName("H2_FSO").outs[0].Disconnect()
    C2 = bm.build(doc, "qpsk", with_matlab=False, wire=True)
    chk(C2["H2_FSO"].outs[0].peer is not None, "wire mode reconnects")

    bm.EXTRA_LIBS.clear(); bm.FOUND.clear()
    doc3 = Doc(); bm.LOG.clear(); bm.FAILS.clear()
    bm.build(doc3, "qpsk", with_matlab=False)
    chk(any("H1_FSO" in f and "--wire" in f for f in bm.FAILS), "clear instruction when FSO cannot be created")

    rows = []
    bm.run_and_collect(doc, doc.layout, "16qam", rows)
    chk(len(rows) == bm.N_HOP + bm.N_CH, "result rows")
    print(f"selftest done: {made} components, geometric loss {bm.GEO_LOSS_DB:.2f} dB, pre-amp {bm.PRE_DB} dB")
    print("SELFTEST", "PASSED" if ok else "FAILED")
    return 0 if ok else 1
