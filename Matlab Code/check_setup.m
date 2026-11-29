function check_setup
% CHECK_SETUP  Quick self-test of the MATLAB environment for run_all.
% Run it first:   >> check_setup
% It checks the MATLAB version, the functions run_all needs, the folder,
% creates one test figure and writes check_setup_report.txt next to this file.
here = fileparts(mfilename('fullpath'));
rep = {};
rep{end+1} = sprintf('Folder           : %s', here);
try, v = version; catch, v = 'unknown'; end
rep{end+1} = sprintf('MATLAB version   : %s', v);
need = {'erfc','erfcinv','bitget','bitxor','bitshift','ifft','fft','hist','bar','imagesc','semilogy','print','dlmread'};
for i = 1:numel(need)
    ok = exist(need{i},'file') > 0 || exist(need{i},'builtin') > 0;
    rep{end+1} = sprintf('function %-9s: %s', need{i}, tern(ok,'ok','MISSING')); %#ok<AGROW>
end
files = {'run_all.m','pick_modulation.m','hop_monitor.m'};
for i = 1:numel(files)
    rep{end+1} = sprintf('file %-18s: %s', files{i}, tern(exist(fullfile(here,files{i}),'file')==2,'found','NOT FOUND')); %#ok<AGROW>
end
try
    f = figure('Visible','off'); plot(1:3); print(f,'-dpng',fullfile(here,'check_setup_test.png')); close(f);
    delete(fullfile(here,'check_setup_test.png'));
    rep{end+1} = 'figure + print     : ok';
catch ME
    rep{end+1} = ['figure + print     : FAILED - ' ME.message];
end
try
    addpath(here); M = pick_modulation(22.7); rep{end+1} = sprintf('pick_modulation(22.7) = %d (expect 64)', M);
catch ME
    rep{end+1} = ['pick_modulation    : FAILED - ' ME.message];
end
fid = fopen(fullfile(here,'check_setup_report.txt'),'w'); fprintf(fid,'%s\n',rep{:}); fclose(fid);
fprintf('%s\n', rep{:});
fprintf('\nIf everything says ok, run:  run_all\nOtherwise send me check_setup_report.txt\n');
end
function s = tern(c,a,b)
if c, s = a; else, s = b; end
end
