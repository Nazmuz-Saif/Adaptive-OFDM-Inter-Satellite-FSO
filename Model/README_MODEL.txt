OPTISYSTEM MODEL BUILDER (Python) - version 3
Folder: E:\Research Paper\Adaptive Modulation-Based OFDM\Model

NORMAL USE (you already did steps 1-2)
 1. pip install pywin32
 2. OptiSystem: File > New, Save As ...\Model\Adaptive_OFDM_4ch_3hop.osd, close OptiSystem.
 3. python build_model.py --calibrate
      - clears the layout and rebuilds everything (no duplicates)
      - sets parameters with the real 23.1 names, wires TX / MUX / 3 hops / DEMUX / 4 RX, monitors, Matlab components
      - --calibrate runs once and sets the three pre-amp gains from the measured hop loss
      - closes OptiSystem at the end; open the .osd yourself
 4. Read the [!] lines (also in build_log.txt) and the notes [i].

OTHER COMMANDS
 python build_model.py --mode 16qam | 64qam     layout for the other modulations
 python build_model.py --run | --run-all        calculate; results for MATLAB go to ..\Matlab Code\optisystem_data
 python build_model.py --wire                   keep placed components, set parameters, connect by NAME
 python build_model.py --no-inline              keep the Matlab components out of the signal path
 python build_model.py --const-all              constellation branch on all 4 receivers (default: receiver 1)
 python build_model.py --inspect H1_FSO         ports + parameter names of one placed component
 python build_model.py --keep-open | --selftest

WHAT THE RECEIVER LOOKS LIKE IN 23.1 (from your component_dump.txt)
 BER Analyzer has 3 inputs: Bit Sequence (binary), Reference, Input (electrical). The decoder output is binary, so it goes
 through an NRZ Pulse Generator into the "Input" port; TXn_PRBS goes to "Bit Sequence". Ignore end bits = 512.
 The Electrical Constellation Visualizer needs electrical I/Q, but the OFDM demodulator outputs M-ary symbols. Receiver 1 gets a
 branch: OFDMD -> Fork 1x2 -> (decoder, M-ary Pulse Generator -> constellation). If Fork 1x2 / M-ary Pulse Generator do not exist
 under those names the script says so and wires OFDMD straight to the decoder.
 The Quadrature Modulator sets bias and drive for the (normalised) Mach-Zehnder: Bias 0.5, Gain 0.1 are starting values.
 Tune the QMOD Gain until the constellation EVM is lowest.

FILES WRITTEN HERE: build_log.txt, component_dump.txt, optisystem_clsids.txt
Send build_log.txt + component_dump.txt if a [!] line remains.
