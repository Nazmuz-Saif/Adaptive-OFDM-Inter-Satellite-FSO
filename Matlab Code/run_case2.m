% =========================================================================
% RUN_CASE2.M - SINGLE RUN COMMAND FOR CASE 2 (Hop 2 / 2000 km / 16-QAM)
% =========================================================================
function run_case2()
    clc;
    fprintf('====================================================================\n');
    fprintf('   RUNNING SINGLE CASE: Case 2 (Hop 2 / 2000 km / 16-QAM / 267G)    \n');
    fprintf('====================================================================\n\n');
    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), cd(curr); addpath(curr); end
    system('python run_case.py --case 2');
end
