% =========================================================================
% PLOT_ADAPTIVE_PERFORMANCE.M
% Generates Slide 15: Adaptive Controller Performance in Pure White or Dark Theme
% Shows: (a) Modulation Order vs Loss, (b) BER vs SNR with HD-FEC Limit,
%        (c) 4-Channel Aggregate Throughput (100–400 Gb/s vs Outage)
% =========================================================================
function plot_adaptive_performance(theme)
    if nargin < 1 || isempty(theme)
        theme = 'white'; % 100% Pure White Theme by default
    end

    curr = fileparts(mfilename('fullpath'));
    if ~isempty(curr), addpath(curr); end

    if strcmpi(theme, 'dark')
        bg_col = [0.07 0.09 0.12]; ax_col = [0.11 0.14 0.19]; txt_col = [0.95 0.96 0.98];
        grd_col = [0.25 0.30 0.38]; s1_col = [0.00 0.90 1.00];
    else
        bg_col = [1.00 1.00 1.00]; ax_col = [1.00 1.00 1.00]; txt_col = [0.08 0.15 0.25];
        grd_col = [0.82 0.85 0.90]; s1_col = [0.00 0.45 0.74];
    end

    f = figure('Name', sprintf('Slide 15: Adaptive Controller Performance (%s Theme)', upper(theme)), ...
               'Color', bg_col, 'Position', [140, 180, 1180, 390]);
    att_vals = [1.0, 2.0, 3.0];
    selected_M = [64, 16, 4];
    throughput_adaptive = [400, 266.7, 133.3];
    throughput_fixed64  = [400, 0, 0];

    % Panel (a): Modulation Adaptation
    subplot(1, 3, 1); hold on; box on; grid on;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 10, 'LineWidth', 1.2);
    stairs([1, 2, 3, 3.5], [64, 16, 4, 4], 'Color', s1_col, 'LineWidth', 2.3);
    plot(att_vals, selected_M, 's', 'MarkerSize', 9, 'MarkerFaceColor', [0.85 0.33 0.1], ...
         'MarkerEdgeColor', txt_col, 'LineWidth', 1.5);
    set(gca, 'YScale', 'log', 'YTick', [4, 16, 64], 'YTickLabel', {'QPSK (M=4)', '16-QAM (M=16)', '64-QAM (M=64)'});
    xlabel('Pointing Attenuation (dB/hop)', 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Selected Modulation Order (M)', 'FontWeight', 'bold', 'Color', txt_col);
    title('(a) Modulation Adaptation', 'FontSize', 11, 'FontWeight', 'bold', 'Color', txt_col);
    xlim([0.8 3.5]); ylim([2 100]);

    % Panel (b): SNR vs BER Tracking
    subplot(1, 3, 2); hold on; box on; grid on;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 10, 'LineWidth', 1.2);
    snr_axis = linspace(6, 26, 100);
    ber_qpsk  = 0.5 * erfc(sqrt(10.^(snr_axis/10) / 2));
    ber_16qam = 0.5 * (1 - 1/sqrt(16)) * erfc(sqrt(3 * 10.^(snr_axis/10) / (2 * (16 - 1))));
    ber_64qam = 0.5 * (1 - 1/sqrt(64)) * erfc(sqrt(3 * 10.^(snr_axis/10) / (2 * (64 - 1))));

    h1 = semilogy(snr_axis, ber_qpsk, 'Color', [0.13 0.55 0.13], 'LineWidth', 1.8, 'DisplayName', 'QPSK Theory');
    h2 = semilogy(snr_axis, ber_16qam, 'Color', s1_col, 'LineWidth', 1.8, 'DisplayName', '16-QAM Theory');
    h3 = semilogy(snr_axis, ber_64qam, 'Color', [0.49 0.18 0.56], 'LineWidth', 1.8, 'DisplayName', '64-QAM Theory');

    p1 = plot(10.8, 4.5e-4, 'p', 'MarkerSize', 11, 'MarkerFaceColor', [0.13 0.55 0.13], 'MarkerEdgeColor', txt_col, 'DisplayName', 'Oper: QPSK (3dB)');
    p2 = plot(16.5, 2.1e-3, 'o', 'MarkerSize', 9,  'MarkerFaceColor', s1_col, 'MarkerEdgeColor', txt_col, 'DisplayName', 'Oper: 16-QAM (2dB)');
    p3 = plot(22.4, 1.8e-3, 'd', 'MarkerSize', 9,  'MarkerFaceColor', [0.49 0.18 0.56], 'MarkerEdgeColor', txt_col, 'DisplayName', 'Oper: 64-QAM (1dB)');

    yline(3.8e-3, '--r', 'LineWidth', 1.8, 'Label', '7% HD-FEC Limit (3.8\times10^{-3})', ...
          'LabelVerticalAlignment', 'bottom', 'FontSize', 8.5, 'FontWeight', 'bold', ...
          'Color', [0.85 0.1 0.1], 'HandleVisibility', 'off');
    set(gca, 'YScale', 'log'); xlim([6 26]); ylim([1e-6 0.2]);
    xlabel('Electrical SNR (dB)', 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Bit Error Rate (BER)', 'FontWeight', 'bold', 'Color', txt_col);
    title('(b) BER vs SNR Tracking', 'FontSize', 11, 'FontWeight', 'bold', 'Color', txt_col);
    
    lgd2 = legend([h1, h2, h3, p1, p2, p3], 'Location', 'southwest', 'FontSize', 7.5);
    set(lgd2, 'Color', ax_col, 'TextColor', txt_col, 'EdgeColor', grd_col);

    % Panel (c): 4-Ch Aggregate Throughput
    subplot(1, 3, 3); hold on; box on; grid on;
    set(gca, 'Color', ax_col, 'XColor', txt_col, 'YColor', txt_col, 'GridColor', grd_col, ...
             'FontName', 'Helvetica', 'FontSize', 10, 'LineWidth', 1.2);
    b1 = bar(att_vals - 0.15, throughput_adaptive, 0.3, 'FaceColor', s1_col, 'EdgeColor', 'none', 'DisplayName', 'Proposed Adaptive');
    b2 = bar(att_vals + 0.15, throughput_fixed64,  0.3, 'FaceColor', [0.85 0.33 0.1], 'EdgeColor', 'none', 'DisplayName', 'Fixed 64-QAM (Outage)');
    text(1.0 - 0.15, 415, '400G', 'HorizontalAlignment', 'center', 'FontSize', 8.5, 'FontWeight', 'bold', 'Color', txt_col);
    text(2.0 - 0.15, 280, '267G', 'HorizontalAlignment', 'center', 'FontSize', 8.5, 'FontWeight', 'bold', 'Color', txt_col);
    text(3.0 - 0.15, 145, '133G', 'HorizontalAlignment', 'center', 'FontSize', 8.5, 'FontWeight', 'bold', 'Color', txt_col);
    text(2.0 + 0.15, 20,  'FAIL', 'HorizontalAlignment', 'center', 'FontSize', 8.5, 'FontWeight', 'bold', 'Color', [0.85 0.1 0.1]);
    text(3.0 + 0.15, 20,  'FAIL', 'HorizontalAlignment', 'center', 'FontSize', 8.5, 'FontWeight', 'bold', 'Color', [0.85 0.1 0.1]);
    xlabel('Pointing Attenuation (dB/hop)', 'FontWeight', 'bold', 'Color', txt_col);
    ylabel('Aggregate Capacity (Gb/s)', 'FontWeight', 'bold', 'Color', txt_col);
    title('(c) 4-Ch Aggregate Throughput', 'FontSize', 11, 'FontWeight', 'bold', 'Color', txt_col);
    xlim([0.5 3.5]); ylim([0 480]);
    
    lgd3 = legend([b1, b2], 'Location', 'northeast', 'FontSize', 8.5);
    set(lgd3, 'Color', ax_col, 'TextColor', txt_col, 'EdgeColor', grd_col);

    fprintf('Displayed Slide 15 Adaptive Performance figure in %s Theme.\n', upper(theme));
end
