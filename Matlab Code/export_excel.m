% =========================================================================
% EXPORT_EXCEL.M - STANDALONE MATLAB COMMAND TO GENERATE THE EXCEL DATASHEET
% =========================================================================
% Usage in MATLAB Command Window:
%   >> export_excel
%
% Generates & updates:
%   'OptiSystem_MultiHop_MultiMod_Datasheet.xlsx'
% with all 3 Cases, all 4 WDM channels, and the 100-1000 km Distance Sweep.
% =========================================================================

function export_excel()
    clc;
    fprintf('===================================================================================\n');
    fprintf('   GENERATING EXCEL DATASHEET: 3 OPERATIONAL CASES & 100-1000 km SWEEP             \n');
    fprintf('===================================================================================\n\n');

    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), cd(curr); addpath(curr); end

    cmd = 'python export_excel.py';
    fprintf('[*] Running: %s ...\n', cmd);
    status = system(cmd);

    if status == 0
        excel_fn = fullfile(curr, 'OptiSystem_MultiHop_MultiMod_Datasheet.xlsx');
        fprintf('\n[+] Excel file updated successfully: %s\n', excel_fn);
        try
            if ispc
                winopen(excel_fn);
            end
        catch
        end
    else
        fprintf('[!] Python call failed. Using native MATLAB fallback...\n');
        generate_thesis_results();
    end
end
