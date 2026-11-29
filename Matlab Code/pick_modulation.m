function [M, thr] = pick_modulation(snr_dB, ber_target)
% PICK_MODULATION  Adaptive modulation decision (QPSK / 16-QAM / 64-QAM).
%   M = pick_modulation(snr_dB)              -> 64, 16, 4 or 0 (outage)
%   M = pick_modulation(snr_dB, ber_target)  -> thresholds for that BER
% Thresholds are the Es/N0 (dB) at which Gray-coded square M-QAM reaches
% ber_target on an AWGN channel. Use the measured OptiSystem SNR/EVM as input.
if nargin < 2, ber_target = 1e-3; end
Ms  = [4 16 64];
thr = zeros(1,3);
for i = 1:3
    thr(i) = snr_threshold(Ms(i), ber_target);
end
if     snr_dB >= thr(3), M = 64;
elseif snr_dB >= thr(2), M = 16;
elseif snr_dB >= thr(1), M = 4;
else                     M = 0;     % outage: no modulation meets the target
end
end

function t = snr_threshold(M, target)
lo = -5; hi = 45;
for k = 1:60
    mid = (lo+hi)/2;
    if qam_ber(M, mid) > target, lo = mid; else, hi = mid; end
end
t = (lo+hi)/2;
end

function b = qam_ber(M, snr_dB)
k = log2(M); s = 10.^(snr_dB/10);
b = min(0.5, (4/k)*(1-1/sqrt(M)) * 0.5*erfc(sqrt(3*s/(M-1))/sqrt(2)));
end
