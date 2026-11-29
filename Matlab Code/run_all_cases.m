% =========================================================================
% RUN_ALL_CASES.M  -  MASTER EXECUTION COMMAND FOR ALL 3 CASES & ALL FIGURES
% =========================================================================
% Evaluates 3 Operational Cases:
%   Case 1: Hop 1 (1000 km, Clear / Low Loss) -> 64-QAM / 16-QAM (266.7-400 Gb/s)
%   Case 2: Hop 2 (2000 km, Moderate ASE Noise) -> 16-QAM / QPSK (133.3-266.7 Gb/s)
%   Case 3: Hop 3 (3000 km, Severe Channel Noise) -> QPSK (133.3 Gb/s)
%
% Output:
%   1. Updates Excel: 'OptiSystem_MultiHop_MultiMod_Datasheet.xlsx' (5 sheets)
%   2. Generates & Displays ALL 11 Figures in Publication-Quality White Theme!
%
% Usage:
%   run_all_cases
% =========================================================================

function run_all_cases()
    clc;
    fprintf('===================================================================================\n');
    fprintf('   MASTER EXECUTION: 3 OPERATIONAL CASES & FULL 11-FIGURE PUBLICATION SUITE       \n');
    fprintf('   Project: 4-Channel 3-Hop Adaptive WDM-OFDM Inter-Satellite Optical Link         \n');
    fprintf('===================================================================================\n\n');

    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), cd(curr); addpath(curr); end

    % Run the Python master generator
    cmd = 'python run_all_cases.py';
    fprintf('[*] Executing: %s ...\n', cmd);
    status = system(cmd);
    
    if status == 0
        fprintf('\n[+] Simulation finished with Status 0 (SUCCESS)!\n');
        excel_fn = fullfile(curr, 'OptiSystem_MultiHop_MultiMod_Datasheet.xlsx');
        fprintf('[+] Excel Datasheet updated: %s\n', excel_fn);
        fprintf('[+] All 11 Figures generated in: %s\n\n', fullfile(curr, 'figures'));
        
        try
            if ispc
                winopen(excel_fn);
            end
        catch
        end
    else
        fprintf('[!] Fallback to native MATLAB plotting...\n');
        generate_thesis_results();
    end
end
