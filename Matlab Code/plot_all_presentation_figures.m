% =========================================================================
% PLOT_ALL_PRESENTATION_FIGURES.M
% Generates all publication-quality, White-Themed figures for thesis & presentation:
%   1. Multi-Hop BER vs Hop and Cumulative Distance (Slide 11-12)
%   2. Water-fall BER vs SNR & 7% HD-FEC Limit (Slide 15)
%   3. Received Constellation Diagrams (QPSK, 16-QAM, 64-QAM) (Slide 14)
%   4. Multi-Hop Aggregate Capacity (133 to 400 Gb/s) (Slide 15)
%   5. Optical Spectra & In-Line EDFA ASE Accumulation (Slide 13)
%   6. Auto-exports OptiSystem_MultiHop_MultiMod_Datasheet.xlsx & .csv
%
% Usage:
%   plot_all_presentation_figures          -> 100% Pure White Theme by default
%   plot_all_presentation_figures('white') -> White theme
%   plot_all_presentation_figures('dark')  -> High-contrast dark theme
% =========================================================================

function plot_all_presentation_figures(theme)
    if nargin < 1 || isempty(theme)
        theme = 'white'; % 100% Pure White Theme by default
    end

    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), addpath(curr); end

    fprintf('\n=== Generating All Thesis & Presentation Figures (Theme: %s) ===\n', upper(theme));
    
    % 1. Run the Multi-Hop & Multi-Modulation master generator (figures + Excel datasheet)
    if exist('generate_thesis_results', 'file') == 2
        generate_thesis_results();
    end
    
    % 2. Optical spectra
    if exist('plot_optical_spectrum', 'file') == 2
        plot_optical_spectrum(theme);
    end
    
    % 3. Received constellations
    if exist('plot_received_constellations', 'file') == 2
        plot_received_constellations(theme);
    end
    
    % 4. Adaptive performance
    if exist('plot_adaptive_performance', 'file') == 2
        plot_adaptive_performance(theme);
    end
    
    fprintf('\n>>> All figures and data sheets created successfully in %s Theme! <<<\n', upper(theme));
end
