% =========================================================================
% RUN_CASE3.M - SINGLE RUN COMMAND FOR CASE 3 (Hop 3 / 3000 km / QPSK)
% =========================================================================
function run_case3()
    clc;
    fprintf('====================================================================\n');
    fprintf('   RUNNING SINGLE CASE: Case 3 (Hop 3 / 3000 km / QPSK / 133G)      \n');
    fprintf('====================================================================\n\n');
    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), cd(curr); addpath(curr); end
    system('python run_case.py --case 3');
end
