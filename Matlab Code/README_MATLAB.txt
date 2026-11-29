MATLAB CODE  -  Adaptive modulation WDM-OFDM, 3-hop inter-satellite FSO link
Folder: E:\Research Paper\Adaptive Modulation-Based OFDM\Matlab Code

FILES
  run_all.m          main program: link model + OFDM Monte-Carlo, draws 10 figures, writes CSV
  pick_modulation.m  adaptive decision (QPSK / 16-QAM / 64-QAM) from an SNR in dB
  hop_monitor.m      script for the OptiSystem "Matlab" component (pass-through monitor, one per hop)
  check_setup.m      environment self-test (run this first)
  figures\           the 10 PNG graphs (the ones shipped here are previews made with GNU Octave;
                     run_all overwrites them with your MATLAB versions)
  results\           analytic_per_hop.csv, hop_monitor_log.csv, adaptive_decision.txt, run_all_errors.txt
  optisystem_data\   put optisystem_results.csv here (copy of optisystem_results_TEMPLATE.csv, or written by build_model.py)

HOW TO RUN (MATLAB)
  1. Set "Current Folder" to  E:\Research Paper\Adaptive Modulation-Based OFDM\Matlab Code
     (or:  cd 'E:\Research Paper\Adaptive Modulation-Based OFDM\Matlab Code')
  2. >> check_setup          (everything should say ok)
  3. >> run_all              (or run_all('show',false) to only save the PNGs)
  Any parameter can be overridden:  run_all('range_km',400,'m_rms',0.25)

IF run_all STOPS OR A FIGURE IS MISSING
  Each figure is protected: one failing figure does not stop the others. The message is printed in red and
  saved in results\run_all_errors.txt. Send me that file (or the first red error line).

WHAT WAS FIXED IN THIS VERSION
  * MATLAB does not allow indexing a bracketed matrix directly (e.g. [a;b;c](m,:)). That construct (accepted by
    Octave, rejected by MATLAB) was used for the plot colours and is now replaced by a variable.
  * Random seed uses rng(); figure titles use sgtitle when available; CSV reading uses readmatrix.
  * Per-figure error handling and the check_setup self-test were added.
  The code was run end-to-end in GNU Octave (10 figures, 2 CSV files). It could not be run in MATLAB R2026b here.
