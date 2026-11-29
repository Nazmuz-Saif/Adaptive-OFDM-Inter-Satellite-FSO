% =========================================================================
% RUN_DISTANCE_SWEEP.M - SINGLE RUN COMMAND FOR 100-1000 KM SWEEP
% =========================================================================
function run_distance_sweep()
    clc;
    fprintf('====================================================================\n');
    fprintf('   RUNNING SINGLE SWEEP: 100 km to 1000 km Distance Sweep           \n');
    fprintf('====================================================================\n\n');
    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), cd(curr); addpath(curr); end
    system('python run_case.py --sweep');
end
