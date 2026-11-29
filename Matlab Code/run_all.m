function run_all(varargin)
% RUN_ALL  Multi-hop adaptive-modulation WDM-OFDM inter-satellite FSO link.
%   Reproduces the OptiSystem model (4 WDM channels, 3 amplify-and-forward
%   hops) analytically + with an OFDM Monte-Carlo, and draws every graph:
%   power per stage, OSNR, SNR, EVM, Q-factor, BER (fixed vs adaptive),
%   constellations, eye / decision histograms, optical + RF spectra,
%   throughput, pointing-loss sweep and adaptive-decision map.
%
%   Usage (MATLAB, current folder = "Matlab Code"):
%       run_all                      % default design
%       run_all('show',false)        % save PNGs only, no windows
%       run_all('range_km',800)      % override any field of default_params
%
%   If you export OptiSystem results to  optisystem_data\optisystem_results.csv
%   (template is created automatically) they are overlaid on the plots.
%   Needs only base MATLAB (no toolboxes). Also runs in GNU Octave.

here    = fileparts(mfilename('fullpath'));
figdir  = fullfile(here,'figures');
resdir  = fullfile(here,'results');
datadir = fullfile(here,'optisystem_data');
for d = {figdir,resdir,datadir}
    if exist(d{1},'dir') ~= 7, mkdir(d{1}); end
end

P = default_params();
for i = 1:2:numel(varargin), P.(varargin{i}) = varargin{i+1}; end
if ~P.show, set(0,'DefaultFigureVisible','off'); end
rng_seed(P.seed);

cMod = {'QPSK','16-QAM','64-QAM'}; Ms = [4 16 64];
col  = struct('q',[0.33 0.51 0.21],'s',[0.75 0.56 0],'l',[0.75 0 0],'a',[0 0 0],'b',[0.12 0.31 0.47]);
cc   = [col.q; col.s; col.l];          % colours for QPSK / 16-QAM / 64-QAM
errs = {};                              % collected plotting errors

%% ---------------- 1. link chain (design hops) --------------------------
C   = chain(P, P.nHops, P.addLoss_dB, false);
Cx  = chain(P, P.nHopsExt, P.addLoss_dB, false);      % extension study
hops = 1:P.nHops; hopsX = 1:P.nHopsExt;
[~,thr] = pick_modulation(0, P.ber_target);

berF = zeros(3,P.nHops); for m=1:3, for h=hops, berF(m,h)=qam_ber(Ms(m),C.snr_dB(h)); end, end
Mad  = zeros(1,P.nHops); berA = zeros(1,P.nHops);
for h=hops
    Mad(h)=pick_modulation(C.snr_dB(h),P.ber_target);
    if Mad(h)==0, berA(h)=0.5; else, berA(h)=qam_ber(Mad(h),C.snr_dB(h)); end
end
rateF = 4*P.Rs*log2(Ms)'/1e9;                       % Gb/s fixed
rateA = 4*P.Rs*log2(max(Mad,1))/1e9; rateA(Mad==0)=0;

fprintf('\n=== DESIGN SUMMARY ===\n');
fprintf('Hop loss (geometric %.2f + additional %.1f + atm %.1f) = %.2f dB ; booster %.1f dB ; pre-amp %.2f dB\n',...
    C.Lgeo, P.addLoss_dB, P.atm_dB_per_km*P.range_km, C.Lhop, P.Gboost_dB, C.Gpre_dB);
fprintf('SNR thresholds for BER=%.0e : QPSK %.1f dB, 16-QAM %.1f dB, 64-QAM %.1f dB\n',P.ber_target,thr);
fprintf('%-5s %-9s %-9s %-9s %-10s %-10s %-10s %-9s %-9s\n','Hop','Pout dBm','OSNR dB','SNR dB','BER QPSK','BER 16Q','BER 64Q','Adaptive','Rate Gb/s');
for h=hops
    fprintf('%-5d %-9.2f %-9.2f %-9.2f %-10.1e %-10.1e %-10.1e %-9d %-9.0f\n',h,C.Pout_dBm(h),C.osnr_dB(h),C.snr_dB(h),berF(1,h),berF(2,h),berF(3,h),Mad(h),rateA(h));
end

if ~P.plots, return; end
%% ---------------- 2. OFDM Monte-Carlo (constellations, EVM, BER) --------
mc = cell(3,P.nHops); mcA = cell(1,P.nHops);
for h=hops
    for m=1:3, mc{m,h} = ofdm_mc(P,Ms(m),C.snr_dB(h),P.nOFDM); end
    Mh = max(Mad(h),4); mcA{h} = ofdm_mc(P,Mh,C.snr_dB(h),P.nOFDM);
end

%% ---------------- 3. OptiSystem overlay (optional) ----------------------
OS = load_optisystem(datadir,resdir);

%% ---------------- FIGURE 1 : power map --------------------------------
try

f=newfig(1200,520);
stg = C.stage_dBm; nS=numel(stg);
plot(0:nS-1,stg,'o-','Color',col.b,'LineWidth',1.6,'MarkerFaceColor',col.b); hold on; grid on;
set(gca,'XTick',0:nS-1,'XTickLabel',C.stage_name,'XTickLabelRotation',45);
ylabel('Optical power per channel (dBm)');
title('Power along the link: booster raises it, FSO loss drops it, pre-amp restores it every hop');
for k=1:nS, text(k-1,stg(k)+1.2,sprintf('%.1f',stg(k)),'HorizontalAlignment','center','FontSize',8); end
ylim([min(stg)-4 max(stg)+5]);
save_fig(f,figdir,'01_power_per_stage');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 1',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 1',ME.message);
end
%% ---------------- FIGURE 2 : OSNR / SNR / EVM / Q ----------------------
try

f=newfig(1250,720); 
subplot(2,2,1); plot(hops,C.osnr_dB,'o-','Color',col.b,'LineWidth',1.6); hold on; grid on;
ov(OS,'OSNR_dB',cell2mat_hops(OS)); xlabel('Hop'); ylabel('OSNR (dB, 0.1 nm)'); title('OSNR vs hop'); set(gca,'XTick',hops);
subplot(2,2,2); plot(hops,C.snr_dB,'o-','Color',col.b,'LineWidth',1.6); hold on; grid on;
for m=1:3, plot([1 P.nHops],[thr(m) thr(m)],'--','Color',cc(m,:)); text(P.nHops,thr(m)+0.4,[cMod{m} ' threshold'],'HorizontalAlignment','right','FontSize',8); end
ov(OS,'SNR_dB',cell2mat_hops(OS)); xlabel('Hop'); ylabel('Electrical SNR (dB)'); title('Electrical SNR vs hop'); set(gca,'XTick',hops);
subplot(2,2,3); hold on; grid on;
plot(hops,100*10.^(-C.snr_dB/20),'-','Color',col.b,'LineWidth',1.6); plot(hops,cellfun(@(s)s.evm,mc(3,:))*100,'ks','MarkerSize',7);
ov(OS,'EVM_pct',cell2mat_hops(OS)); xlabel('Hop'); ylabel('EVM (%)'); title('EVM vs hop (line: theory, squares: OFDM Monte-Carlo)'); set(gca,'XTick',hops);
subplot(2,2,4); hold on; grid on;
for m=1:3, plot(hops,qdb(max(berF(m,:),1e-15)),'o-','Color',cc(m,:),'LineWidth',1.4); end
plot(hops,qdb(max(berA,1e-15)),'k*--','LineWidth',1.4,'MarkerSize',9);
xlabel('Hop'); ylabel('Q-factor (dB)'); title('Q-factor vs hop'); legend([cMod {'Adaptive'}],'Location','best'); set(gca,'XTick',hops);
bigtitle(f,'Accumulated impairments over 3 inter-satellite hops'); save_fig(f,figdir,'02_osnr_snr_evm_q');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 2',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 2',ME.message);
end
%% ---------------- FIGURE 3 : BER vs hop (fixed vs adaptive) -------------
try

f=newfig(1250,520);
subplot(1,2,1); hold on; grid on; Hl=zeros(1,3);
for m=1:3
    Hl(m)=semilogy(hops,max(berF(m,:),1e-12),'o-','Color',cc(m,:),'LineWidth',1.5); set(gca,'YScale','log'); hold on;
    semilogy(hops,max(cellfun(@(s)s.ber,mc(m,:)),1e-12),'x','Color',cc(m,:),'MarkerSize',9);
end
Ha=semilogy(hops,max(berA,1e-12),'k*--','LineWidth',1.5,'MarkerSize',9);
plot([1 P.nHops],[P.ber_target P.ber_target],':','Color',[.4 .4 .4]);
ovb(OS); ylim([1e-12 1]); xlabel('Hop'); ylabel('BER'); set(gca,'XTick',hops);
title('BER vs hop (lines = theory, x = Monte-Carlo, dotted = target)'); legend([Hl Ha],[cMod {'Adaptive'}],'Location','southeast');
subplot(1,2,2); hold on; grid on;
for m=1:3, semilogy(hopsX,max(arrayfun(@(h)qam_ber(Ms(m),Cx.snr_dB(h)),hopsX),1e-12),'o-','Color',cc(m,:),'LineWidth',1.5); set(gca,'YScale','log'); hold on; end
bAx = arrayfun(@(h)adapt_ber(Cx.snr_dB(h),P.ber_target),hopsX);
semilogy(hopsX,max(bAx,1e-12),'k*--','LineWidth',1.5,'MarkerSize',9);
plot([1 P.nHopsExt],[P.ber_target P.ber_target],':','Color',[.4 .4 .4]); ylim([1e-12 1]);
xlabel('Hop'); ylabel('BER'); title(sprintf('Extension: same chain up to %d hops',P.nHopsExt)); legend([cMod {'Adaptive'}],'Location','southeast'); set(gca,'XTick',hopsX);
save_fig(f,figdir,'03_ber_vs_hop');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 3',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 3',ME.message);
end
%% ---------------- FIGURE 4 : constellations ----------------------------
try

f=newfig(1250,820);
for m=1:3
    for h=hops
        subplot(3,P.nHops,(m-1)*P.nHops+h); s=mc{m,h};
        plot(real(s.rx),imag(s.rx),'.','MarkerSize',3,'Color',[0.12 0.31 0.47]); hold on;
        plot(real(s.ref),imag(s.ref),'r+','MarkerSize',4); axis equal; grid on;
        lim=1.6*max(abs(s.ref)); axis([-lim lim -lim lim]); set(gca,'FontSize',7);
        title(sprintf('%s  hop %d  EVM %.1f%%  BER %.1e',cMod{m},h,100*s.evm,s.ber),'FontSize',8);
    end
end
bigtitle(f,'Received constellations after 1, 2, 3 hops (rows: fixed QPSK / 16-QAM / 64-QAM)'); save_fig(f,figdir,'04_constellations_fixed');
f=newfig(1250,420);
for h=hops
    subplot(1,P.nHops,h); s=mcA{h};
    plot(real(s.rx),imag(s.rx),'.','MarkerSize',3,'Color',[0.12 0.31 0.47]); hold on; plot(real(s.ref),imag(s.ref),'r+','MarkerSize',5);
    axis equal; grid on; lim=1.6*max(abs(s.ref)); axis([-lim lim -lim lim]);
    title(sprintf('Adaptive: %d-QAM  hop %d  EVM %.1f%%  BER %.1e',max(Mad(h),4),h,100*s.evm,s.ber),'FontSize',9);
end
save_fig(f,figdir,'05_constellations_adaptive');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 4',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 4',ME.message);
end
%% ---------------- FIGURE 6 : eye (OFDM waveform) + decision histogram ---
try

f=newfig(1250,720);
for h=hops
    subplot(2,P.nHops,h); [t,tr]=ofdm_eye(P,C.snr_dB(h)); plot(t,tr,'Color',[0.12 0.31 0.47 ]); grid on;
    title(sprintf('OFDM waveform eye, hop %d (SNR %.1f dB)',h,C.snr_dB(h)),'FontSize',8); xlabel('UI'); axis tight;
    subplot(2,P.nHops,P.nHops+h); s=mcA{h}; Mh=max(Mad(h),4); sc=sqrt(2*(Mh-1)/3);
    [n,x]=hist(real(s.rx)*sc,200); bar(x,n,1,'FaceColor',[0.12 0.31 0.47],'EdgeColor','none'); grid on;
    title(sprintf('Decision variable (I rail), %d-QAM: separated peaks = open eye',Mh),'FontSize',8); xlabel('Normalised amplitude');
end
bigtitle(f,'Eye diagrams: OFDM time waveform (always Gaussian-like) and the decision-variable histogram that shows the real eye opening');
save_fig(f,figdir,'06_eye_and_decision_histogram');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 6',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 6',ME.message);
end
%% ---------------- FIGURE 7 : optical spectra (OSA) ----------------------
try

f=newfig(1250,720); stages={'After MUX (Tx)','After hop 1','After hop 2','After hop 3'};
fax = linspace(-60,360,4000); chOff=0:100:300;
for k=1:4
    subplot(2,2,k); if k==1, Sase=0; Pch=C.P_tx_W; else, Sase=C.S_hop(k-1); Pch=C.P_hop_W(k-1); end
    % OSA trace in dBm per 0.1 nm: ASE floor + OFDM channel (width = Rs)
    floor_W = max(2*Sase*12.5e9,1e-16); y = floor_W*ones(size(fax));
    for c=1:P.nCh, y = y + Pch*min(1,12.5e9/P.Rs)*double(abs(fax-chOff(c))<=P.Rs/2e9); end
    plot(fax,10*log10(y*1e3),'Color',col.b,'LineWidth',1.1); grid on; ylim([-90 20]); xlabel(sprintf('Frequency offset from %.1f THz (GHz)',P.f0/1e12)); ylabel('dBm / 0.1 nm'); title(stages{k},'FontSize',9);
end
bigtitle(f,'Optical spectrum (what the OSA shows): 4 WDM channels on a growing ASE floor'); save_fig(f,figdir,'07_optical_spectrum');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 7',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 7',ME.message);
end
%% ---------------- FIGURE 8 : RF spectrum of the OFDM signal -------------
try

f=newfig(900,420); [fr,pd]=ofdm_psd(P); plot(fr/1e9,10*log10(pd+1e-12),'Color',col.b); grid on;
xlabel('Frequency (GHz)'); ylabel('PSD (dB, relative)'); title(sprintf('Electrical OFDM spectrum after quadrature modulator (fc = %.1f GHz, bandwidth = %.1f GHz)',P.fc/1e9,P.Rs/1e9),'FontSize',9);
save_fig(f,figdir,'08_rf_spectrum');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 8',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 8',ME.message);
end
%% ---------------- FIGURE 9 : throughput & margin ------------------------
try

f=newfig(1250,480);
subplot(1,2,1); hold on; grid on; bar(hops,[rateF(1)*ones(1,P.nHops); rateF(2)*ones(1,P.nHops); rateF(3)*ones(1,P.nHops); rateA]',1.0);
xlabel('Hop'); ylabel('Aggregate rate (Gb/s, 4 channels)'); title('Throughput: fixed vs adaptive'); legend([cMod {'Adaptive'}],'Location','northwest'); set(gca,'XTick',hops);
subplot(1,2,2); hold on; grid on; plot(hops,C.snr_dB-thr(3),'o-','Color',col.l,'LineWidth',1.5); plot(hops,C.snr_dB-thr(2),'o-','Color',col.s,'LineWidth',1.5); plot(hops,C.snr_dB-thr(1),'o-','Color',col.q,'LineWidth',1.5);
plot([1 P.nHops],[0 0],'k:'); xlabel('Hop'); ylabel('SNR margin over threshold (dB)'); title('Link margin per modulation (>0 means BER target met)'); legend({'64-QAM','16-QAM','QPSK'},'Location','best'); set(gca,'XTick',hops);
save_fig(f,figdir,'09_throughput_margin');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 9',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 9',ME.message);
end
%% ---------------- FIGURE 10 : pointing-loss sweep + decision map -------
try

ex = 0:1:P.maxExtra_dB; mapM=zeros(P.nHopsExt,numel(ex)); sw=zeros(3,numel(ex)); swA=zeros(1,numel(ex));
for i=1:numel(ex)
    Ci = chain(P,P.nHopsExt,P.addLoss_dB+ex(i),true);
    for h=1:P.nHopsExt, mapM(h,i)=pick_modulation(Ci.snr_dB(h),P.ber_target); end
    for m=1:3, sw(m,i)=qam_ber(Ms(m),Ci.snr_dB(P.nHops)); end
    swA(i)=adapt_ber(Ci.snr_dB(P.nHops),P.ber_target);
end
f=newfig(1250,520);
subplot(1,2,1); hold on; grid on;
for m=1:3, semilogy(ex,max(sw(m,:),1e-12),'o-','Color',cc(m,:),'LineWidth',1.4); set(gca,'YScale','log'); hold on; end
semilogy(ex,max(swA,1e-12),'k*--','LineWidth',1.4); plot([ex(1) ex(end)],[P.ber_target P.ber_target],':','Color',[.4 .4 .4]);
ylim([1e-12 1]); xlabel('Extra pointing loss per hop (dB)'); ylabel(sprintf('BER after hop %d',P.nHops)); title('Variable channel: BER vs pointing loss (pre-amp gain tracks loss)'); legend([cMod {'Adaptive'}],'Location','southeast');
subplot(1,2,2); lv=mapM; lv(lv==64)=3; lv(lv==16)=2; lv(lv==4)=1; imagesc(ex,1:P.nHopsExt,lv); axis xy; colormap([0.6 0.6 0.6; 0.33 0.51 0.21; 0.95 0.75 0.1; 0.75 0 0]); caxis([0 3]);
xlabel('Extra pointing loss per hop (dB)'); ylabel('Number of hops'); title('Adaptive decision map: grey=outage, green=QPSK, yellow=16-QAM, red=64-QAM','FontSize',8); set(gca,'YTick',1:P.nHopsExt);
save_fig(f,figdir,'10_pointing_sweep_decision_map');
catch ME
    errs{end+1}=sprintf('%s: %s','Figure 10',ME.message); fprintf(2,'[!] %s failed: %s\n','Figure 10',ME.message);
end
%% ---------------- export CSV -------------------------------------------
fid=fopen(fullfile(resdir,'analytic_per_hop.csv'),'w');
fprintf(fid,'Hop,Pout_dBm,OSNR_dB,SNR_dB,BER_QPSK,BER_16QAM,BER_64QAM,Adaptive_M,BER_Adaptive,Rate_Gbps\n');
for h=hops, fprintf(fid,'%d,%.3f,%.3f,%.3f,%.3e,%.3e,%.3e,%d,%.3e,%.1f\n',h,C.Pout_dBm(h),C.osnr_dB(h),C.snr_dB(h),berF(1,h),berF(2,h),berF(3,h),Mad(h),berA(h),rateA(h)); end
fclose(fid);
tpl=fullfile(datadir,'optisystem_results_TEMPLATE.csv');
if exist(tpl,'file')~=2
    fid=fopen(tpl,'w'); fprintf(fid,'BitsPerSym,Hop,Channel,Pout_dBm,OSNR_dB,SNR_dB,EVM_pct,BER\n');
    for b=[2 4 6], for h=1:3, for c=1:4, fprintf(fid,'%d,%d,%d,NaN,NaN,NaN,NaN,NaN\n',b,h,c); end, end, end
    fclose(fid);
end
fprintf('\nFigures  -> %s\nResults  -> %s\nOptiSystem overlay file: %s\n',figdir,resdir,fullfile(datadir,'optisystem_results.csv'));
if ~isempty(errs)
    fid=fopen(fullfile(resdir,'run_all_errors.txt'),'w'); fprintf(fid,'%s\n',errs{:}); fclose(fid);
    fprintf(2,'\n%d figure(s) failed. Details: %s\n',numel(errs),fullfile(resdir,'run_all_errors.txt'));
else
    fprintf('\nAll figures were created.\n');
end
end

% =====================================================================
%                              PARAMETERS
% =====================================================================
function P = default_params()
P.show=true; P.plots=true; P.seed=7;
P.nCh=4; P.f0=193.1e12; P.df=100e9;
P.Rs=12.5e9; P.Nsub=128; P.Nfft=256; P.Ncp=16; P.fc=15e9; P.nOFDM=200;
P.Pin_boost_dBm=0;            % per-channel power entering the booster (after MUX)
P.Gboost_dB=14; P.NFboost_dB=4.5; P.NFpre_dB=4.5; P.filtBW=60e9;
P.range_km=300; P.dTx=0.20; P.dRx=0.40; P.theta=10e-6;   % ISL geometry (m, rad)
P.addLoss_dB=3; P.atm_dB_per_km=0;
P.demuxIL_dB=3; P.Resp=1.0; P.Idark=10e-9; P.Sth=1e-22; P.RL=50; P.m_rms=0.2; P.SDR_dB=32;
P.ber_target=1e-3; P.nHops=3; P.nHopsExt=6; P.maxExtra_dB=15;
end

% =====================================================================
%                          LINK / NOISE MODEL
% =====================================================================
function C = chain(P, nHops, addLoss_dB, agc)
h_pl=6.62607015e-34; hv=h_pl*P.f0;                      % photon energy
nsp_b=10^(P.NFboost_dB/10)/2; nsp_p=10^(P.NFpre_dB/10)/2;
Lgeo = 20*log10((P.dTx+P.theta*P.range_km*1e3)/P.dRx);   % geometric loss
Lnom = Lgeo + P.addLoss_dB + P.atm_dB_per_km*P.range_km; % nominal hop loss
Lhop = Lgeo + addLoss_dB   + P.atm_dB_per_km*P.range_km; % actual hop loss
Gpre_nom = Lnom - P.Gboost_dB;                           % pre-amp gain set for nominal loss
Ptx = 1e-3*10^(P.Pin_boost_dBm/10);
P_W = Ptx; S=0;
nm={'Tx (MUX)'}; st=10*log10(P_W*1e3);
Pout=zeros(1,nHops); osnr=zeros(1,nHops); snr=zeros(1,nHops); Shop=zeros(1,nHops); Phop=zeros(1,nHops);
for k=1:nHops
    G=10^(P.Gboost_dB/10); S=S*G+nsp_b*hv*(G-1); P_W=P_W*G; nm{end+1}=sprintf('H%d booster',k); st(end+1)=10*log10(P_W*1e3); %#ok<AGROW>
    g=10^(-Lhop/10); S=S*g; P_W=P_W*g;                   nm{end+1}=sprintf('H%d FSO out',k);  st(end+1)=10*log10(P_W*1e3); %#ok<AGROW>
    if agc, Gp_dB=Lhop-P.Gboost_dB; else, Gp_dB=Gpre_nom; end
    Gp=10^(Gp_dB/10); S=S*Gp+nsp_p*hv*(Gp-1); P_W=P_W*Gp; nm{end+1}=sprintf('H%d pre-amp',k); st(end+1)=10*log10(P_W*1e3); %#ok<AGROW>
    Pout(k)=10*log10(P_W*1e3); osnr(k)=10*log10(P_W/(2*S*12.5e9)); Shop(k)=S; Phop(k)=P_W;
    snr(k)=pin_snr(P,P_W*10^(-P.demuxIL_dB/10),S);
end
C=struct('Lgeo',Lgeo,'Lhop',Lhop,'Gpre_dB',Lnom-P.Gboost_dB,'Pout_dBm',Pout,'osnr_dB',osnr,'snr_dB',snr,...
    'stage_dBm',st,'stage_name',{nm},'S_hop',Shop,'P_hop_W',Phop,'P_tx_W',Ptx);
end

function snr_dB = pin_snr(P, Pin_W, S)
q=1.602176634e-19; Be=P.Rs;                               % electrical bandwidth
Isig2=(P.Resp*P.m_rms*Pin_W)^2;                           % rms signal current^2
sh = 2*q*(P.Resp*Pin_W+P.Idark)*Be;                       % shot
th = P.Sth*Be/P.RL;                                       % thermal (OptiSystem power density into RL)
ssp= 4*P.Resp^2*Pin_W*S*Be;                               % signal-ASE beat
spp= 4*P.Resp^2*S^2*P.filtBW*Be;                          % ASE-ASE beat
snr = Isig2/(sh+th+ssp+spp);
snr = 1/(1/snr+10^(-P.SDR_dB/10));                        % MZM/clipping distortion
snr_dB=10*log10(snr);
end

function b = adapt_ber(snr_dB,target)
M=pick_modulation(snr_dB,target); if M==0, b=0.5; else, b=qam_ber(M,snr_dB); end
end

function b = qam_ber(M,snr_dB)
k=log2(M); s=10.^(snr_dB/10);
b=min(0.5,(4/k)*(1-1/sqrt(M))*0.5*erfc(sqrt(3*s/(M-1))/sqrt(2)));
end

function q = qdb(ber)
q = 20*log10(sqrt(2)*erfcinv(2*ber));
end

% =====================================================================
%                       OFDM MONTE-CARLO + WAVEFORMS
% =====================================================================
function out = ofdm_mc(P,M,snr_dB,nSym)
k=log2(M); nb=P.Nsub*k*nSym; bits=double(rand(nb,1)>0.5);
sym=qam_mod(bits,M);
X=reshape(sym,P.Nsub,nSym); Xf=zeros(P.Nfft,nSym); Xf(2:P.Nsub+1,:)=X;
x=ifft(Xf)*sqrt(P.Nfft); x=[x(end-P.Ncp+1:end,:); x];                  % add CP
sig2=10^(-snr_dB/10);
n=sqrt(sig2/2)*(randn(size(x))+1j*randn(size(x))); y=x+n;
y=y(P.Ncp+1:end,:); Y=fft(y)/sqrt(P.Nfft); Yr=Y(2:P.Nsub+1,:); rx=Yr(:);
bh=qam_demod(rx,M);
out.rx=rx(1:min(end,8000)); out.ref=unique(round(sym*1e6)/1e6);
out.ber=max(sum(bh~=bits)/nb,0); out.evm=sqrt(mean(abs(rx-sym).^2)/mean(abs(sym).^2));
end

function [t,tr] = ofdm_eye(P,snr_dB)
os=4; N=P.Nfft*os; nS=40; M=16; k=log2(M);
bits=double(rand(P.Nsub*k*nS,1)>0.5); X=reshape(qam_mod(bits,M),P.Nsub,nS);
Xf=zeros(N,nS); Xf(2:P.Nsub+1,:)=X+sqrt(10^(-snr_dB/10)/2)*(randn(P.Nsub,nS)+1j*randn(P.Nsub,nS));
x=real(ifft(Xf)*sqrt(N)); x=x(:); sps=N/P.Nsub*1;                        % samples per symbol period
len=2*round(sps)+1; nTr=min(400,floor(numel(x)/round(sps))-3); tr=zeros(len,nTr);
for i=1:nTr, s0=(i-1)*round(sps)+1; tr(:,i)=x(s0:s0+len-1); end
t=linspace(-1,1,len)';
end

function [f,pd] = ofdm_psd(P)
M=16; nS=200; k=log2(M); bits=double(rand(P.Nsub*k*nS,1)>0.5); X=reshape(qam_mod(bits,M),P.Nsub,nS);
N=P.Nfft*4; Xf=zeros(N,nS); Xf(2:P.Nsub+1,:)=X; x=ifft(Xf)*sqrt(N);
Z=mean(abs(fft(x)).^2,2); fs=P.Rs*N/P.Nsub; f=(0:N-1)'*fs/N; keep=f<fs/2; f=f(keep)+P.fc; pd=Z(keep)/max(Z);
end

function s = qam_mod(bits,M)
L=sqrt(M); kk=log2(L); B=reshape(bits,2*kk,[])'; w=2.^(kk-1:-1:0)';
gi=B(:,1:kk)*w; gq=B(:,kk+1:end)*w; inv=gray_inv(L);
s=((2*inv(gi+1)-(L-1))+1j*(2*inv(gq+1)-(L-1)))/sqrt(2*(M-1)/3);
end

function bits = qam_demod(y,M)
L=sqrt(M); kk=log2(L); sc=sqrt(2*(M-1)/3);
ni=min(max(round((real(y)*sc+(L-1))/2),0),L-1); nq=min(max(round((imag(y)*sc+(L-1))/2),0),L-1);
gi=bitxor(ni,bitshift(ni,-1)); gq=bitxor(nq,bitshift(nq,-1));
bi=bitget(repmat(gi(:),1,kk),repmat(kk:-1:1,numel(gi),1)); bq=bitget(repmat(gq(:),1,kk),repmat(kk:-1:1,numel(gq),1));
bits=reshape([bi bq]',[],1);
end

function inv = gray_inv(L)
n=0:L-1; g=bitxor(n,bitshift(n,-1)); inv=zeros(1,L); inv(g+1)=n; inv=inv(:);
end

% =====================================================================
%                              PLOT HELPERS
% =====================================================================
function f = newfig(w,h)
f=figure('Color','w','Position',[40 40 w h]);
end
function bigtitle(f,txt)
figure(f);
if exist('sgtitle','file') || exist('sgtitle','builtin')
    sgtitle(txt,'FontWeight','bold','FontSize',11);
else
    axes('Position',[0 0 1 1],'Visible','off'); text(0.5,0.985,txt,'HorizontalAlignment','center','FontWeight','bold','FontSize',11);
end
end
function save_fig(f,dirname,name)
set(f,'PaperPositionMode','auto'); print(f,'-dpng','-r110',fullfile(dirname,[name '.png']));
end
function rng_seed(s)
if exist('rng','file') || exist('rng','builtin'), rng(s); else, rand('seed',s); randn('seed',s); end %#ok<RAND>
end

% =====================================================================
%                      OPTISYSTEM RESULT OVERLAY
% =====================================================================
function OS = load_optisystem(datadir,resdir)
OS=[]; fn=fullfile(datadir,'optisystem_results.csv');
if exist(fn,'file')==2
    D=read_csv_num(fn); D=D(~isnan(D(:,1)),:); OS=D;   % BitsPerSym,Hop,Ch,Pout,OSNR,SNR,EVM,BER
    fprintf('Loaded %d OptiSystem rows from %s\n',size(D,1),fn);
end
fl=fullfile(resdir,'hop_monitor_log.csv');                  % written by hop_monitor.m inside OptiSystem
if exist(fl,'file')==2
    L=read_csv_num(fl); L=L(~isnan(L(:,1)),:);           % Hop,BitsPerSym,Ptot,Pch,OSNR,SNR,Mrec
    if ~isempty(L)
        R=[L(:,2) L(:,1) zeros(size(L,1),1) L(:,4) L(:,5) L(:,6) nan(size(L,1),2)];
        OS=[OS;R]; fprintf('Loaded %d rows from hop_monitor_log.csv (MATLAB component)\n',size(L,1));
    end
end
end
function H = cell2mat_hops(OS), H=OS; end
function ov(OS,name,~)
if isempty(OS), return; end
colIdx=struct('Pout_dBm',4,'OSNR_dB',5,'SNR_dB',6,'EVM_pct',7); c=colIdx.(name);
for hp=1:3, r=OS(OS(:,2)==hp & ~isnan(OS(:,c)),c); if ~isempty(r), plot(hp,mean(r),'ks','MarkerFaceColor','y','MarkerSize',8); end, end
end
function ovb(OS)
if isempty(OS), return; end
for hp=1:3, for bps=[2 4 6]
    r=OS(OS(:,2)==hp & OS(:,1)==bps & ~isnan(OS(:,8)),8); if ~isempty(r), semilogy(hp,max(mean(r),1e-12),'ks','MarkerFaceColor','y','MarkerSize',7); end
end, end
end

function D = read_csv_num(fn)
% numeric CSV with one header line (NaN allowed); works in MATLAB and Octave
if exist('readmatrix','file') == 2 || exist('readmatrix','builtin') == 5
    try, D = readmatrix(fn,'NumHeaderLines',1); return; catch, end
end
D = dlmread(fn,',',1,0);
end
