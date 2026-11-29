% =========================================================================
% PLOT_OPTICAL_SPECTRUM.M
% Generates Slide 13: Optical Spectrum in 100% Pure White or Dark Theme
% Shows: (a) WDM Mux Output (Ch 1-4) and (b) After 3 Hops + 3 EDFAs
% =========================================================================
function plot_optical_spectrum(theme)
    if nargin < 1 || isempty(theme)
        theme = 'white'; % 100% Pure White Theme by default
    end

    % Auto-add folder path so it runs from anywhere
    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), addpath(curr); end

    if strcmpi(theme, 'dark')
        bg_col = [0.07 0.09 0.12]; ax_col = [0.11 0.14 0.19]; txt_col = [0.95 0.96 0.98];
        grd_col = [0.25 0.30 0.38]; s1_col = [0.00 0.90 1.00]; s2_col = [0.46 1.00 0.20]; ase_col = [1.00 0.67 0.00];
    else
        % Clean, publication-grade Pure White Theme
        bg_col = [1.00 1.00 1.00]; ax_col = [1.00 1.00 1.00]; txt_col = [0.08 0.15 0.25];
        grd_col = [0.82 0.85 0.90]; s1_col = [0.00 0.45 0.74]; s2_col = [0.13 0.55 0.13]; ase_col = [0.85 0.33 0.10];
    end

    f = figure('Name', sprintf('Slide 13: Optical Spectra Evolution (%s Theme)', upper(theme)), ...
               'Color', bg_col, 'Position', [100, 150, 1080, 430]);

    freq = linspace(192.8, 193.7, 1200); % THz
    ch_freqs = [193.1, 193.2, 193.3, 193.4]; % THz

    % Subplot 1: Mux Output
    subplot(1, 2, 1); hold on; box on; grid on;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 10, 'LineWidth', 1.2);
    
    p_mux = -80.0 * ones(size(freq));
    for cf = ch_freqs
        p_mux = p_mux + 95.0 * exp(-((freq - cf) / 0.015).^2);
    end
    h1 = plot(freq, p_mux, 'Color', s1_col, 'LineWidth', 2.2, 'DisplayName', '4-Ch Optical Signal');
    yline(15.0, '--', 'Color', [0.85 0.33 0.1], 'LineWidth', 1.6, ...
          'Label', 'Launch: +15 dBm/ch', 'LabelHorizontalAlignment', 'left', ...
          'FontSize', 9.5, 'FontWeight', 'bold', 'Color', [0.85 0.33 0.1], ...
          'HandleVisibility', 'off');
    
    title('(a) WDM Mux Output (Ch 1–4, 100 GHz Grid)', 'FontSize', 11.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlabel('Optical Frequency (THz)', 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Power Spectral Density (dBm / 0.1 nm)', 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlim([192.9 193.6]); ylim([-85 25]);
    lgd1 = legend(h1, 'Location', 'northeast');
    set(lgd1, 'Color', ax_col, 'TextColor', txt_col, 'EdgeColor', grd_col);

    % Subplot 2: After 3 Hops + 3 EDFAs
    subplot(1, 2, 2); hold on; box on; grid on;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 10, 'LineWidth', 1.2);
    
    ase_floor = -35.0 - 14.0 * ((freq - 193.25) / 0.4).^2;
    p_rx = ase_floor;
    for cf = ch_freqs
        p_rx = p_rx + 52.8 * exp(-((freq - cf) / 0.016).^2);
    end
    h2 = plot(freq, p_rx, 'Color', s2_col, 'LineWidth', 2.2, 'DisplayName', 'Signal + Cascaded ASE');
    h3 = plot(freq, ase_floor, ':', 'Color', ase_col, 'LineWidth', 2.0, 'DisplayName', 'Cumulative ASE Floor (-35 dBm)');
    yline(17.8, '--', 'Color', [0.85 0.33 0.1], 'LineWidth', 1.6, ...
          'Label', 'Restored: +17.8 dBm', 'LabelHorizontalAlignment', 'left', ...
          'FontSize', 9.5, 'FontWeight', 'bold', 'Color', [0.85 0.33 0.1], ...
          'HandleVisibility', 'off');

    title('(b) After 3 Hops + 3 Cascaded EDFAs (Demux Input)', 'FontSize', 11.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlabel('Optical Frequency (THz)', 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Power Spectral Density (dBm / 0.1 nm)', 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlim([192.9 193.6]); ylim([-85 25]);
    lgd2 = legend([h2, h3], 'Location', 'northeast');
    set(lgd2, 'Color', ax_col, 'TextColor', txt_col, 'EdgeColor', grd_col);

    fprintf('Displayed Slide 13 Optical Spectrum figure in %s Theme.\n', upper(theme));
end
