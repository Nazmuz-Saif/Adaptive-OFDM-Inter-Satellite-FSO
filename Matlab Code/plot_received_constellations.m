% =========================================================================
% PLOT_RECEIVED_CONSTELLATIONS.M
% Generates Slide 14: Received Constellation Diagrams in Pure White Theme
% Shows: QPSK (Att=3dB), 16-QAM (Att=2dB), and 64-QAM (Att=1dB)
% =========================================================================
function plot_received_constellations(theme)
    if nargin < 1 || isempty(theme)
        theme = 'white'; % 100% Pure White Theme by default
    end

    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), addpath(curr); end

    if strcmpi(theme, 'dark')
        bg_col = [0.07 0.09 0.12]; ax_col = [0.11 0.14 0.19]; txt_col = [0.95 0.96 0.98];
        grd_col = [0.25 0.30 0.38]; pt_col = [0.16 0.47 1.00]; ctr_col = [1.00 0.10 0.25];
    else
        bg_col = [1.00 1.00 1.00]; ax_col = [1.00 1.00 1.00]; txt_col = [0.08 0.15 0.25];
        grd_col = [0.82 0.85 0.90]; pt_col = [0.00 0.45 0.74]; ctr_col = [0.85 0.10 0.10];
    end

    f = figure('Name', 'Slide 14: Received Constellation Diagrams (White Theme)', ...
               'Color', bg_col, 'Position', [120, 160, 1140, 390]);
    rng(42); N_pts = 2400;

    % Subplot 1: QPSK
    subplot(1, 3, 1); hold on; box on; grid on; axis equal;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 9.5, 'LineWidth', 1.1);
    lvl4 = [-1, 1]; [I4, Q4] = meshgrid(lvl4, lvl4); centers_I4 = I4(:); centers_Q4 = Q4(:);
    idx4 = randi(length(centers_I4), N_pts, 1);
    sig4 = 1.0 / sqrt(2 * 10^(10.8 / 10));
    scatter(centers_I4(idx4) + sig4 * randn(N_pts, 1), centers_Q4(idx4) + sig4 * randn(N_pts, 1), ...
            7, pt_col, 'filled', 'MarkerFaceAlpha', 0.5);
    plot(centers_I4, centers_Q4, 'ro', 'MarkerFaceColor', ctr_col, 'MarkerEdgeColor', 'w', 'MarkerSize', 7.5, 'LineWidth', 1.2);
    title({'QPSK (Att = 3 dB)', 'SNR = 10.8 dB | BER = 4.5\times10^{-4}'}, 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlabel('In-phase (I)', 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Quadrature (Q)', 'FontWeight', 'bold', 'Color', txt_col);
    xlim([-2.0 2.0]); ylim([-2.0 2.0]);

    % Subplot 2: 16-QAM
    subplot(1, 3, 2); hold on; box on; grid on; axis equal;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 9.5, 'LineWidth', 1.1);
    lvl16 = [-3, -1, 1, 3] / sqrt(5); [I16, Q16] = meshgrid(lvl16, lvl16); centers_I16 = I16(:); centers_Q16 = Q16(:);
    idx16 = randi(length(centers_I16), N_pts, 1);
    sig16 = 1.0 / sqrt(2 * 10^(16.5 / 10));
    scatter(centers_I16(idx16) + sig16 * randn(N_pts, 1), centers_Q16(idx16) + sig16 * randn(N_pts, 1), ...
            6, pt_col, 'filled', 'MarkerFaceAlpha', 0.5);
    plot(centers_I16, centers_Q16, 'ro', 'MarkerFaceColor', ctr_col, 'MarkerEdgeColor', 'w', 'MarkerSize', 6.5, 'LineWidth', 1.1);
    title({'16-QAM (Att = 2 dB)', 'SNR = 16.5 dB | BER = 2.1\times10^{-3}'}, 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlabel('In-phase (I)', 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Quadrature (Q)', 'FontWeight', 'bold', 'Color', txt_col);
    xlim([-2.0 2.0]); ylim([-2.0 2.0]);

    % Subplot 3: 64-QAM
    subplot(1, 3, 3); hold on; box on; grid on; axis equal;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 9.5, 'LineWidth', 1.1);
    lvl64 = [-7, -5, -3, -1, 1, 3, 5, 7] / sqrt(21); [I64, Q64] = meshgrid(lvl64, lvl64); centers_I64 = I64(:); centers_Q64 = Q64(:);
    idx64 = randi(length(centers_I64), N_pts, 1);
    sig64 = 1.0 / sqrt(2 * 10^(22.4 / 10));
    scatter(centers_I64(idx64) + sig64 * randn(N_pts, 1), centers_Q64(idx64) + sig64 * randn(N_pts, 1), ...
            5, pt_col, 'filled', 'MarkerFaceAlpha', 0.45);
    plot(centers_I64, centers_Q64, 'ro', 'MarkerFaceColor', ctr_col, 'MarkerEdgeColor', 'w', 'MarkerSize', 4.5, 'LineWidth', 0.8);
    title({'64-QAM (Att = 1 dB)', 'SNR = 22.4 dB | BER = 1.8\times10^{-3}'}, 'FontSize', 10.5, 'FontWeight', 'bold', 'Color', txt_col);
    xlabel('In-phase (I)', 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Quadrature (Q)', 'FontWeight', 'bold', 'Color', txt_col);
    xlim([-2.1 2.1]); ylim([-2.1 2.1]);
    fprintf('Displayed Slide 14 Constellations in White Theme.\n');
end
