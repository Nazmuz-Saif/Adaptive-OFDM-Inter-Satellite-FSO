% =========================================================================
% RUN_CASE1.M - SINGLE RUN COMMAND FOR CASE 1 (Hop 1 / 1000 km / 64-QAM)
% =========================================================================
function run_case1()
    clc;
    fprintf('====================================================================\n');
    fprintf('   RUNNING SINGLE CASE: Case 1 (Hop 1 / 1000 km / 64-QAM / 400G)    \n');
    fprintf('====================================================================\n\n');
    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), cd(curr); addpath(curr); end
    system('python run_case.py --case 1');
end
