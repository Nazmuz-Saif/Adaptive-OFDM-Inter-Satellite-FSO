% hop_monitor.m  --  script for the OptiSystem "Matlab" component (pass-through hop monitor)
%
% OptiSystem component settings (one Matlab component per hop, placed in series
% between Hk_FILT and the next hop / DEMUX):
%   Main tab             : Run command         = hop_monitor
%                          Matlab search path  = E:\Research Paper\Adaptive Modulation-Based OFDM\Matlab Code
%                          Sampled signal domain = Time
%   Inputs and Outputs   : 1 input port (Optical), 1 output port (Optical)
%   Run command          : hop_monitor1 / hop_monitor2 / hop_monitor3 (one wrapper per hop, set by build_model.py);
%                          the hop number is also taken from Parameter0 when that user parameter exists.
%   Bits per symbol      : Parameter1 if defined, otherwise optisystem_data\current_mode.txt (written by build_model.py)
%
% What it does: passes the optical signal through unchanged, estimates the
% per-channel power, OSNR and electrical SNR at this point of the link from the
% optical signal + noise bins, picks the modulation with pick_modulation.m and
% appends one line to  results\hop_monitor_log.csv  (and results\adaptive_decision.txt).

if ~exist('InputPort1','var')
    disp('hop_monitor is a script for the OptiSystem Matlab component: OptiSystem supplies InputPort1 when a simulation runs.');
    disp('Nothing to do when it is started by hand. Use run_all for the stand-alone MATLAB analysis.');
    return
end
OutputPort1 = InputPort1;                 % pass-through (must stay first)

try
    codeDir = 'E:\Research Paper\Adaptive Modulation-Based OFDM\Matlab Code';   % edit if you move the folder
    if exist(codeDir,'dir') == 7, addpath(codeDir); resDir = fullfile(codeDir,'results'); else resDir = pwd; end
    if exist(resDir,'dir') ~= 7, mkdir(resDir); end

    % ---- design constants (same as run_all.m default_params) ----
    nCh = 4;  Rs = 12.5e9;  fLo = 193.0e12;  fHi = 193.5e12;
    Resp = 1.0; Idark = 10e-9; Sth = 1e-22; RL = 50; m_rms = 0.2; SDR_dB = 32;
    demuxIL_dB = 3; filtBW = 60e9; berTarget = 1e-3; q = 1.602176634e-19;

    if ~exist('hopIdx','var')
        if exist('Parameter0','var'), hopIdx = Parameter0; else, hopIdx = 0; end
    end
    bps = NaN;
    if exist('Parameter1','var')
        bps = Parameter1;
    else                                      % written by build_model.py for the current layout
        mf = fullfile(codeDir,'optisystem_data','current_mode.txt');
        if exist(mf,'file') == 2, fid0 = fopen(mf); bps = fscanf(fid0,'%d',1); fclose(fid0); if isempty(bps), bps = NaN; end, end
    end

    % ---- total optical power of all bands (W) ----
    Ptot = 0;
    for c = 1:size(InputPort1.Sampled, 2)
        sig  = InputPort1.Sampled(1, c).Signal;           % pol x samples, |E|^2 = power
        Ptot = Ptot + mean(sum(abs(sig).^2, 1));
    end
    Pch = Ptot / nCh;                                     % identical channels assumed

    % ---- ASE power spectral density per polarisation (W/Hz) from the noise bins ----
    S = NaN;
    if isfield(InputPort1, 'Noise') && ~isempty(InputPort1.Noise)
        Nz = InputPort1.Noise(1);
        P  = Nz.Power;  lo = Nz.LowerFrequency(:).';  up = Nz.UpperFrequency(:).';
        dens = P ./ repmat(up - lo, size(P,1), 1);
        ctr  = (lo + up) / 2;  sel = ctr >= fLo & ctr <= fHi;
        if ~any(sel), sel = true(size(ctr)); end
        S = mean(mean(dens(:, sel), 1));
    end

    % ---- OSNR (0.1 nm) and electrical SNR of an IM/DD receiver placed here ----
    if isnan(S) || S <= 0
        osnr_dB = NaN; snr_dB = NaN; Mrec = 0;
    else
        osnr_dB = 10*log10(Pch / (2*S*12.5e9));
        Pin = Pch * 10^(-demuxIL_dB/10);  Be = Rs;
        sig2 = (Resp*m_rms*Pin)^2;
        noise = 2*q*(Resp*Pin+Idark)*Be + Sth*Be/RL + 4*Resp^2*Pin*S*Be + 4*Resp^2*S^2*filtBW*Be;
        snr = 1 / (noise/sig2 + 10^(-SDR_dB/10));
        snr_dB = 10*log10(snr);
        Mrec = pick_modulation(snr_dB, berTarget);
    end

    % ---- log ----
    logFile = fullfile(resDir, 'hop_monitor_log.csv');
    newFile = exist(logFile, 'file') ~= 2;
    fid = fopen(logFile, 'a');
    if newFile, fprintf(fid, 'Hop,BitsPerSym,Ptotal_dBm,Pch_dBm,OSNR_dB,SNR_dB,Recommended_M\n'); end
    fprintf(fid, '%d,%d,%.3f,%.3f,%.3f,%.3f,%d\n', hopIdx, bps, 10*log10(Ptot*1e3), 10*log10(Pch*1e3), osnr_dB, snr_dB, Mrec);
    fclose(fid);

    decFile = fullfile(resDir, 'adaptive_decision.txt');
    if hopIdx == 1, fid = fopen(decFile, 'w'); else, fid = fopen(decFile, 'a'); end
    fprintf(fid, 'Hop %d: SNR %.2f dB -> recommended modulation %d-QAM (0 = outage)\n', hopIdx, snr_dB, Mrec);
    fclose(fid);
catch err
    % never stop the OptiSystem simulation because of a monitor error
    try
        fid = fopen(fullfile(pwd, 'hop_monitor_error.txt'), 'a'); fprintf(fid, '%s\n', err.message); fclose(fid);
    catch
    end
end
