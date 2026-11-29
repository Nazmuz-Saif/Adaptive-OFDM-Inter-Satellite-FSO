# Pre-Emphasis for 1.2 Tb/s DP-64QAM Transmission Simulated in OptiSystem

> Converted from the supplied 10-page PDF. The extracted source text, including headings, equations, captions, tables, references, publication metadata, and disclaimer, is preserved below without intentional omission. Original page layout is retained as text; graphical figures themselves are represented by their extracted captions.

```text
Article

Pre-Emphasis for 1.2 Tb/s DP-64QAM Transmission Simulated
in OptiSystem
Abdullah S. Karar 1, * , Ahmad Atieh 2                   and Xin Chen 3

                                         1   College of Computer and Systems Engineering, Abdullah Al Salem University, Khaldiya, Kuwait
                                         2   Optiwave Systems Inc., Ottawa, ON K2E 8A7, Canada; ahmad.atieh@optiwave.com
                                         3   Corning Incorporated, 1 Riverfront Plaza, Corning, NY 14831, USA; chenx2@corning.com
                                         *   Correspondence: abdullah.karar@aasu.edu.kw


                                         Abstract
                                         We investigate analog and digital pre-emphasis for ultra-high-bit-rate coherent dual-
                                         polarization 64-QAM (DP-64QAM) transmission using OptiSystem. Two representative
                                         single-wavelength configurations are studied: 64 Gbaud (600 Gb/s payload, 768 Gb/s
                                         line rate) and 100 Gbaud (1000 Gb/s payload, 1.2 Tb/s line rate). The transmitter em-
                                         ploys raised-cosine pulse shaping (roll-off 0.1) and a 9-bit DAC, while the receiver uses
                                         a 9-bit ADC; bandwidth-limiting Bessel/Gaussian filters emulate practical transmitter
                                         (Tx) and receiver (Rx) front-end constraints. Analog pre-emphasis (APE) is realized by
                                         uploading a measured analog filter response immediately after the DAC to compensate
                                         high-frequency roll-off. Digital pre-emphasis (DPE) is implemented before the DAC as a
                                         finite-impulse-response (FIR) pre-distortion stage, with taps obtained from the measured
                                         frequency response via spectrum mirroring, inverse FFT, Hamming-window smoothing,
                                         and normalization. We compare four cases: (i) ideal reference without bandwidth limits;
                                         (ii) bandwidth-limited without pre-emphasis; (iii) APE; and (iv) DPE. Bit-error-rate–versus–
                                         optical signal-to-noise ratio (OSNR) results show that both APE and DPE substantially
                                         mitigate bandwidth-induced penalties and approach the theoretical bound, reducing the
                                         OSNR gap to 5.8 dB at 64 Gbaud and 6.6 dB at 100 Gbaud, with operation near the forward
                                         error correction (FEC) threshold (BER = 10−2 ). While DPE offers full programmability,
                                         it increases peak-to-average power ratio (PAPR) and may require additional gain head-
                                         room. Overall, APE provides an effective rapid-prototyping step prior to DPE deployment,
                                         confirming the feasibility of 768 Gb/s and 1.2 Tb/s DP-64QAM links with commercially
Received: 29 October 2025                realistic components, including a 150 GSa/s DAC operating at 1.5 samples/symbol for
Revised: 15 November 2025
                                         100 Gbaud.
Accepted: 21 November 2025
Published: 24 November 2025
                                         Keywords: coherent optical communication; digital pre-emphasis; analog pre-emphasis;
Citation: Karar, A.S.; Atieh, A.;
                                         DP-64QAM; high-baud-rate transmission; bandwidth-limitation mitigation; FIR pre-distortion;
Chen, X. Pre-Emphasis for 1.2 Tb/s
                                         bit error rate; optical signal-to-noise ratio; DAC/ADC bandwidth; OptiSystem simulation
DP-64QAM Transmission Simulated
in OptiSystem. Photonics 2025, 12,
1152. https://doi.org/10.3390/
photonics12121152
                                         1. Introduction
Copyright: © 2025 by the authors.
Licensee MDPI, Basel, Switzerland.            Explosive traffic growth from cloud, AI/ML training, and immersive services con-
This article is an open access article   tinues to push single-wavelength capacities beyond 400 Gb/s and toward the 800 Gb/s
distributed under the terms and          class, forcing interfaces to operate at ever higher baud rates under strict cost and power
conditions of the Creative Commons
                                         constraints. In practice, closing this gap hinges on digital signal processing (DSP): on the
Attribution (CC BY) license
                                         receiver side, precise calibration and low-complexity pipelines (timing recovery, chromatic-
(https://creativecommons.org/
licenses/by/4.0/).
                                         dispersion compensation, polarization demultiplexing, carrier recovery) are needed to


Photonics 2025, 12, 1152                                                                                https://doi.org/10.3390/photonics12121152


---

Photonics 2025, 12, 1152                                                                                           2 of 10



                           cope with frequency-dependent impairments and phase noise; on the transmitter side,
                           pulse shaping and linear digital pre-emphasis (DPE) are used to flatten bandwidth roll-off,
                           linearize devices, and preserve constellation quality as symbol rates approach 100 Gbaud
                           and beyond [1–4]. Recent demonstrations underscore that thoughtfully engineered DSP
                           stacks—augmented by transmitter-side pre-emphasis—can unlock high-spectral-efficiency
                           formats at record baud rates with realistic analog front-ends [5,6].
                                 DSP offers two complementary levers to address these analog penalties. First, DPE
                           flattens the end-to-end Tx frequency response by shaping the digital waveform prior
                           to the DAC, enabling near-Nyquist spectra with reduced in-band ripple and improved
                           eye/constellation quality after the analog chain [3,7,8]. Second, nonlinear pre-distortion
                           can further mitigate quantization and device nonlinearity (e.g., Mach–Zehnder modulator
                           transfer) at high sample rates, increasingly via machine-learning models trading complexity
                           for additional SNR [4]. These transmitter-side techniques complement receiver equalization
                           and phase-tracking; in fact, recent coherent demonstrations at 96–128 Gbaud emphasize
                           careful Tx/Rx calibration of frequency-dependent impairments and skew to unlock the
                           full benefit of simplified equalizers [1] and to reduce the required OSNR at a target FEC
                           threshold [9].
                                 Designing effective DPE profiles involves balancing passband flatness, stopband
                           suppression, and peak-to-average power ratio (PAPR), which impacts DAC clipping and
                           modulator drive headroom. Prior system-level studies for 64 Gbaud coherent transceivers
                           established practical bandwidth/OSNR targets and showed that modest Tx-bandwidth
                           extensions via DPE can translate to dB-level OSNR savings for DP-64QAM [7,9]. Mean-
                           while, in related IM/DD links at similar symbol rates, DSP-enabled spectral shaping has
                           long been used to stretch component bandwidths—a perspective that continues to inform
                           coherent transmitter design [6].
                                 This work revisits transmit-side pre-emphasis in a coherent short-reach context and
                           studies profile shapes that are robust to realistic analog front-ends and Rx DSP constraints.
                           Building on earlier pulse-shaping and arbitrary-waveform-generation (AWG) approaches
                           at 112 Gb/s [3], we consider convex/concave/flat DPE spectra and quantify their im-
                           pact on back-to-back under component bandwidth limits. We motivate our choices with
                           system-level evidence from both classical DPE literature [7,8] and more recent high-baud-
                           rate demonstrations, where careful Tx/Rx calibration and low-complexity equalization
                           have enabled DP-64QAM beyond 400 Gb/s per carrier [1,5]. Finally, we discuss practical
                           trade-offs—PAPR versus ENOB budget, equalizer complexity versus transmitter shaping
                           depth—and outline receiver-side DSP stacks (chromatic-dispersion compensation, polar-
                           ization demultiplexing, and phase recovery) compatible with bandwidth-limited coherent
                           front-ends [2].
                                 This paper is a focused methods/tool contribution that (i) packages transmitter-side
                           pre-emphasis for coherent DP-64QAM as an OptiSystem module, (ii) specifies the eval-
                           uation protocol (component bandwidth masks, 9-bit DAC/ADC quantization, matched
                           filtering, OSNR loading, and direct error counting), and (iii) reports comparative results for
                           DPE (before the DAC) versus APE (after the DAC). The emphasis is on a reproducible tool
                           and workflow rather than an extensive laboratory campaign.
                                 Related work has demonstrated that OptiSystem-aided link modeling is widely used
                           across diverse optical platforms, including WDM-PON access networks, SCM/WDM
                           radio-over-fiber/XGPON fronthaul systems, and bidirectional coherent fiber links [10–12].
                           These studies support the suitability of the component-accurate OptiSystem modeling
                           chain adopted here and motivate our use of a controlled back-to-back testbed to isolate
                           transmitter-side pre-emphasis effects.


---

Photonics 2025, 12, 1152                                                                                            3 of 10



                           2. System Setup
                                Figure 1 illustrates the DP-64QAM transmitter subsystem, where an input bit sequence
                           is mapped onto 64QAM symbols with differential encoding and using a pulse generator
                           with raised-cosine filtering with a roll-off factor of 0.1. The signal is then converted
                           to the analog domain via a digital-to-analog converter (DAC) with 9-bit resolution and
                           passed through a sequence of filters to emulate the bandwidth limitations of the transmitter
                           components. The processed analog signal modulates a continuous-wave (CW) laser through
                           a Mach–Zehnder modulator (MZM), with both polarization components combined using
                           a polarization combiner (PC) to generate the DP-64QAM optical signal. Pre-emphasis
                           is applied at the transmitter as digital pre-emphasis (DPE) before the DAC and analog
                           pre-emphasis (APE) after the DAC.




                           Figure 1. DP-QAM Transmitter Subsystem.

                                The DP-64QAM signal is then amplified using an erbium-doped fiber amplifier (EDFA),
                           and its OSNR is controlled before being transmitted to the coherent receiver subsystem,
                           depicted in Figure 2. At the receiver, the signal is optically mixed with a CW local-oscillator
                           laser and detected using a coherent receiver. The detected signal is filtered, digitized
                           using an analog-to-digital converter (ADC) with 9-bit resolution, and processed via DSP to
                           compensate for impairments before QAM differential decoding and bit-error-rate (BER)
                           evaluation using direct error counting. For completeness, the exact OptiSystem schematic
                           used to generate all results is documented in Figures 3 and 4.




                           Figure 2. DP-QAM Receiver Subsystem.


---

Photonics 2025, 12, 1152                                                                                               4 of 10




                           Figure 3. Zoom on one arm of the Tx IQ–MZM chain showing where pre-emphasis is applied: DPE
                           (FIR pre-distortion) before the DAC and APE (measured filter) after the DAC. 3-dB bandwidths for
                           the 1.2 Tb/s case: DAC 42 GHz, driver 38 GHz, MZM 40 GHz.




                           Figure 4. Full OptiSystem DP-64QAM coherent back-to-back link at 100 Gbaud with matched filtering,
                           OSNR loading, BER tester (direct error counting), Rx DSP, and bandwidth-limiting Tx/Rx front-ends.

                                 Figure 3 shows a zoom on one arm of the transmitter IQ–MZM chain and highlights
                           the pre-emphasis insertion points: DPE (FIR pre-distortion) is applied befor ethe DAC,
                           while APE (measured-response filter) is applied after the DAC. For the 1.2 Tb/s case, the
                           3-dB bandwidths are DAC 42 GHz, driver 38 GHz, and MZM 40 GHz; the 64-Gbaud
                           configuration is analogous. Figure 4 shows the full back-to-back DP-64QAM coherent link
                           at 100 Gbaud, including matched filtering, OSNR loading, direct error counting (BER Test
                           Set), and bandwidth-limiting Tx/Rx front-ends that emulate practical constraints.
                                 The bandwidth specifications of the key transmitter and receiver modules for 768 Gb/s
                           (64 Gbaud) and 1.2 Tb/s (100 Gbaud) transmission scenarios are summarized in Table 1
                           and reflect realistic DAC/driver/MZM/ADC front-ends for investigating bandwidth lim-
                           itations and optimizing system performance. In particular, the 25–29 GHz (64 Gbaud)
                           and 38–42 GHz (100 Gbaud) front-end bandwidth ranges are chosen to match previ-
                           ously reported terabit-class DPE/DAC-requirements studies and representative high-speed
                           DAC/driver/MZM/ADC datasheets, so that Table 1 is directly traceable to established
                           hardware specifications rather than idealized filter models.


---

Photonics 2025, 12, 1152                                                                                                        5 of 10



                               Table 1. Bandwidth specification of different modules of the system. Here, “roll-off” denotes the
                               OptiSystem block parameter: Bessel entries indicate filter order (e.g., order 2), while Gaussian entries
                               indicate the shape parameter used by the Gaussian filter block.

 Parameter                      768-Gb/s, 64-Gbaud System                               1200-Gb/s, 100-Gbaud System
 Baud Rate                             64 Gbaud                                                100 Gbaud
 Payload Rate                           600 Gb/s                                               1000 Gb/s
 DAC                         25 GHz BW, Bessel filter, roll-off: 2                   42 GHz BW, Bessel filter, roll-off: 2
 Driver                      27 GHz BW, Bessel filter, roll-off: 4                   38 GHz BW, Bessel filter, roll-off: 4
 Modulator (MZ)            25 GHz BW, Gaussian filter, roll-off: 0.5               40 GHz BW, Gaussian filter, roll-off: 0.5
 Optical Front End           23 GHz BW, Bessel filter, roll-off: 4                   29 GHz BW, Bessel filter, roll-off: 4
 ADC                         21 GHz BW, Bessel filter, roll-off: 2                   27 GHz BW, Bessel filter, roll-off: 2


                                    This work evaluates pre-emphasis strategies (DPE vs. APE) in a controlled back-to-
                               back coherent link using OptiSystem, with component responses and quantization set to
                               the values in Table 1. The goal is to isolate algorithmic effects from environmental drift that
                               can dominate ultra-high-baud experiments. BER is obtained by direct error counting over
                               OSNR sweeps with matched filtering; no curve fitting or proxies are used. Experimental
                               hardware validation (e.g., temperature/aging sweeps and cabled fixtures) is outside the
                               present scope and will be reported separately.

                               3. Analog and Digital Pre-Emphasis
                                    APE is implemented, in the absence of DPE, immediately after the DAC, enhancing
                               high-frequency components before further analog processing. This technique serves as
                               a real-time framework to assess the pre-emphasis filter profile and performance before
                               transitioning to a DSP implementation. In this work, the modeled APE response, compen-
                               sating for Tx and Rx bandwidth limitations is illustrated in Figure 5a for the 64 Gbaud
                               768 Gb/s and 100 Gbaud 1.2 Tb/s systems. Additionally, the system allows for the direct
                               upload of measured analog filter responses, enabling flexible testing before finalizing the
                               digital implementation.




                               Figure 5. (a) APE profile for the 64 Gbaud 768 Gb/s and 100 Gbaud 1.2 Tb/s systems, modeled after
                               the pre-emphasis profile shape in [5,6]. (b) FIR filter coefficients for DPE obtained for the 64 Gbaud
                               system at T/2 spacing. (c) Resulting filter response visualized using MATLAB’s R2024b fvtool.

                                   DPE is implemented as a linear-phase FIR that inverts the measured/assumed front-
                               end magnitude response over the usable passband while regularizing weak-gain regions.


---

Photonics 2025, 12, 1152                                                                                                  6 of 10



                           Let Huc ( f ) denote the uncompensated (Tx chain) response and Hdes ( f ) the target response;
                           the DPE frequency response is

                                                                       Hdes ( f )
                                                       HDPE ( f ) =                 ,     ϵ ≥ 0,                             (1)
                                                                      Huc ( f ) + ϵ

                           where ϵ is a small noise-adjustment (regularization) term that limits excessive boost near
                           spectral nulls (default ϵ = 0.12). The complex FIR taps are obtained by sampling HDPE ( f )
                           on the simulation FFT grid ( f k = f 0 + k ∆ f , k = 0, . . . , N − 1) to obtain discrete-frequency
                           samples HDPE [k ] = HDPE ( f k ), applying an inverse FFT to the time domain to compute the
                           discrete-time impulse response h̃[n], recentring the impulse, truncating to N taps with a
                           taper ω [n] (Rectangular, Hamming, Hann, Blackman, or Gaussian; default Blackman), and
                           finally normalizing to unity DC gain:

                                                                            ω [n] h̃[n − n0 ]
                                  h̃[n] = F −1 { HDPE [k ]},   h[n] =     N −1
                                                                                                , n = 0, . . . , N − 1,
                                                                         ∑m=0 ω [m] h̃[m − n0 ]

                           where n indexes discrete-time samples, N is the FIR length, and n0 = ( N − 1)/2 denotes
                           the center (group-delay) tap of the symmetric linear-phase FIR.
                                The group delay from the linear-phase FIR is compensated by symbol-synchronous
                           alignment in DSP. Unless stated otherwise, we use the global sample rate for the FIR,
                           N = 128 taps (user-selectable 1 − 10,000), 12-bit tap quantization, and the default Blackman
                           truncation (Gaussian window also supported with tunable σ). These controls (filter family
                           and cutoff/order for Huc and Hdes , ϵ, N, window, tap resolution, and sample rate) are
                           exposed in the tool to reproduce or adapt the response.
                                From an implementation perspective, analog and digital pre-emphasis trade off analog
                           front-end complexity against DSP resource usage. APE is realized as a fixed analog filter or
                           equalizer in the RF path after the DAC and therefore does not consume additional high-
                           speed DSP operations once fabricated; its cost is mainly in the extra analog components,
                           bias control, and calibration required to maintain the desired response over process, voltage,
                           and temperature variations. In contrast, DPE is implemented as an N-tap complex FIR
                           at the DAC sample rate, requiring O( N ) complex multiply–accumulate operations per
                           transmitted sample (here N = 128). Such filters are routinely supported in modern
                           coherent-DSP ASICs and FPGAs using parallel or time-interleaved architectures, and
                           the DPE filter can be co-designed with the transmit pulse-shaping filter so that existing
                           multipliers and memory are reused. Consequently, the incremental DSP complexity of DPE
                           is modest compared with the receiver-side dispersion, polarization-demultiplexing, and
                           carrier-recovery blocks, while APE offers a DSP-free alternative at the expense of additional
                           analog front-end design effort.
                                Following analog evaluation, DPE is incorporated into the DSP chain, applying pro-
                           grammable pre-distortion before the DAC. This eliminates the need for physical filter
                           modifications, offering adaptability for evolving system requirements. DPE employs an
                           FIR filter designed to match the optimized analog response. The filter taps, derived using
                           an inverse Fourier transform technique, are computed from the system’s measured fre-
                           quency response. The MATLAB R2024b -based filter tap generation process begins once
                           the target filter response is determined. The response is first mirrored to create a symmetric
                           two-sided frequency response, ensuring proper phase alignment. A zero-phase assumption
                           is used to construct the full complex spectrum, which is then processed via an inverse fast
                           Fourier transform (IFFT) to generate the initial FIR filter taps. To enhance smoothness, a
                           Hamming window is applied to the taps, followed by normalization to maintain amplitude
                           consistency. The corresponding FIR filter coefficients for the 64 Gbaud system, assuming


---

Photonics 2025, 12, 1152                                                                                         7 of 10



                           two samples per symbol, are depicted in Figure 5b, while Figure 5c illustrates the resulting
                           filter magnitude response using MATLAB’s fvtool function.
                                 In this study, DPE and APE have been implemented using OptiSystem Version 23
                           commercial software, leveraging its flexible interface for validating and optimizing pre-
                           emphasis strategies. APE is achieved by uploading a measured filter response into the
                           measured filter component placed after the DAC, allowing real-time compensation for
                           bandwidth-induced distortions before optical modulation. The DPE is implemented using
                           the electronic equalizer component before the DAC, where the FIR filter taps are inserted
                           to apply programmable pre-distortion, mitigating system bandwidth limitations. The
                           ability to integrate both approaches within OptiSystem provides a powerful framework for
                           evaluating and fine-tuning pre-emphasis profiles before DSP implementation, ensuring
                           accurate compensation and optimized system performance.

                           4. Results and Discussion
                                 In this work, we analyzed the performance of the DP-64QAM transmission system
                           relative to the theoretical bound, evaluating four distinct scenarios to quantify the im-
                           pact of bandwidth limitations and pre-emphasis techniques. The first scenario assumes
                           no bandwidth limitations in the transmitter or receiver, serving as a reference point to
                           determine the DSP penalty introduced by differential coding, timing recovery, and car-
                           rier recovery. This scenario provides an idealized baseline for comparison. The second
                           scenario examines system performance without pre-emphasis, where the bandwidth con-
                           straints in the DAC, driver amplifier, modulator, optical front-end, and ADC introduce
                           distortions, degrading BER performance and increasing the OSNR requirement. In the
                           third scenario, APE is applied through a measured filter response immediately after the
                           DAC, compensating for high-frequency roll-off in the transmission chain. This approach
                           provides a hardware-based mitigation strategy for bandwidth-induced distortions. The
                           fourth scenario implements DPE via an FIR filter in the DSP stage before the DAC, applying
                           programmable pre-distortion to counteract bandwidth limitations. DPE provides greater
                           flexibility in optimizing the signal response but introduces a higher peak-to-average power
                           ratio (PAPR), requiring additional gain adjustments before optical modulation.
                                 The BER vs. OSNR performance for the 64 Gbaud (768 Gb/s) system is shown in
                           Figure 6a, while the BER performance for the 100 Gbaud (1.2 Tb/s) system is presented
                           in Figure 6b. These results illustrate the effectiveness of APE and DPE in mitigating
                           bandwidth-induced penalties.
                                 All results are obtained in a controlled back-to-back (B2B) coherent link to isolate
                           transmitter-side spectral shaping (DPE before the DAC vs. APE after the DAC) under
                           fixed front-end magnitude responses. OSNR is imposed and swept using an ASE source
                           (OptiSystem OSNR loading) and is defined at the receiver input in dB per 0.1 nm reference
                           bandwidth; BER is measured by direct error counting with matched filtering. The EDFA
                           serves only as a controlled ASE source for OSNR setting; absolute gain is immaterial once
                           OSNR is specified.
                                 To complement these BER/OSNR curves with a more intuitive visualization, Figure 7
                           shows eye-diagram and constellation comparisons for the 1.2 Tb/s (100 Gbaud) DP-64QAM
                           system. Panels (a) and (b) depict the in-phase eye diagrams of the X polarization at
                           the receiver after the complete transmitter and receiver front-end bandwidth limitations,
                           without pre-emphasis and with DPE at the transmitter, respectively. The eye diagrams are
                           plotted without added ASE noise so as to highlight the deterministic bandwidth-induced
                           intersymbol interference and its mitigation by the FIR-based DPE filter. Panels (c) and (d)
                           show the corresponding received DP-64QAM constellations after coherent DSP for the
                           same operating point, again without and with DPE. Without pre-emphasis, the eye is


---

Photonics 2025, 12, 1152                                                                                             8 of 10



                           strongly closed and the constellation points are heavily blurred, whereas DPE clearly
                           opens the eye and tightens the symbol clusters, visually confirming the mitigation of
                           bandwidth-induced distortions.




                           Figure 6. BER vs. OSNR performance for the DP-64QAM system: (a) 64 Gbaud (768 Gb/s) system,
                           and (b) 100 Gbaud (1.2 Tb/s) system. OSNR is expressed in dB per 0.1 nm reference bandwidth; BER
                           obtained via direct error counting.




                           Figure 7. Eye and constellation diagrams for the 1.2 Tb/s (100 Gbaud) DP-64QAM system without
                           and with digital pre-emphasis (DPE). (a,b) In-phase eye diagrams of the X polarization at the
                           receiver after the Tx/Rx front-end bandwidth limitations, plotted without added ASE noise to
                           highlight deterministic bandwidth-induced intersymbol interference and its mitigation by DPE.
                           (c,d) Corresponding received constellations after coherent DSP.

                                 The results clearly demonstrate that without pre-emphasis, the BER performance is sig-
                           nificantly worse, far exceeding the Forward Error Correction (FEC) threshold of BER = 10−2 ,
                           making error correction infeasible. In contrast, both APE and DPE techniques showed
                           substantial improvements, effectively compensating for bandwidth-induced distortions.
                           The OSNR penalty relative to the theoretical bound is 5.8 dB for the 64 Gbaud (768 Gb/s)
                           system and 6.6 dB for the 100 Gbaud (1.2 Tb/s) system, highlighting the increasing impact


---

Photonics 2025, 12, 1152                                                                                                             9 of 10



                                   of bandwidth constraints at higher symbol rates. The comparable performance of APE
                                   and DPE further validates the use of APE as a preliminary evaluation tool before full
                                   DSP-based implementation, ensuring optimized system performance while mitigating
                                   design complexities.

                                   5. Conclusions
                                        We demonstrated that both analog and digital pre-emphasis effectively mitigate
                                   bandwidth-induced distortions in high-baud coherent links. For DP-64QAM at 64 Gbaud
                                   (768 Gb/s) and 100 Gbaud (1.2 Tb/s), APE and DPE deliver substantial BER improve-
                                   ments and reduce the OSNR gap to the theoretical bound (5.8 dB and 6.6 dB, respectively).
                                   APE offers a convenient hardware-based path to validate compensation profiles, while
                                   DPE provides fully programmable correction at the expense of increased PAPR. Overall,
                                   pre-emphasis is a key enabler for practical high-bit-rate coherent transceivers using com-
                                   mercially realistic components when paired with a streamlined receiver DSP chain. Future
                                   work will extend this tool with benchtop validation under temperature/aging sweeps and
                                   cabled fixtures, as well as channel-impairment studies beyond back-to-back links.

                                   Author Contributions: Conceptualization, A.S.K., A.A. and X.C.; methodology, A.S.K. and A.A.;
                                   software, A.S.K. and A.A.; validation, A.S.K., A.A. and X.C.; formal analysis, A.S.K., A.A. and X.C.;
                                   investigation, A.S.K. and A.A.; resources, A.S.K., A.A. and X.C.; writing—original draft preparation,
                                   A.S.K. and A.A.; writing—review and editing, A.S.K., A.A. and X.C.; supervision A.S.K., A.A. and
                                   X.C. All authors have read and agreed to the published version of the manuscript.

                                   Funding: This research received no external funding.

                                   Data Availability Statement: Data are contained within the article as shown in the figures and
                                   associated descriptions.

                                   Conflicts of Interest: Author Ahmad Atieh was employed by the company Optiwave Systems Inc.
                                   and author Xin Chen was employed by the company Corning Incorporated. The remaining authors
                                   declare that the research was conducted in the absence of any commercial or financial relationships
                                   that could be construed as a potential conflict of interest.

References
1.    Dai, L.; Zhang, Z.; Cao, Z.; Yao, S.; Li, T.; Fu, Y.; Dai, J.; Wang, Y.; Luo, M.; Xiao, X.; et al. Frequency-dependent impairment
      calibration and estimation for a 96 GBaud coherent optical transceiver. Commun. Eng. 2024, 3, 5. [CrossRef]
2.    Fang, X.; Zhu, Y.; Cai, X.; Hu, W.; He, Z.; Yu, S.; Zhang, F. Overcoming laser phase noise for low-cost coherent optical
      communication. Nat. Commun. 2024, 15, 6339. [CrossRef] [PubMed]
3.    Cartledge, J.C.; Downie, J.D.; Hurley, J.E.; Karar, A.S.; Jiang, Y.; Roberts, K. Pulse shaping for 112 Gbit/s polarization multiplexed
      16-QAM signals using a 21 GSa/s DAC. Opt. Express 2011, 19, B628–B635. [CrossRef] [PubMed]
4.    Imtiaz, H.; Zheng, Z.; Nejad, R.H.; Rusch, L.A.; Zeng, M. Performance vs. complexity in NN pre-distortion for a nonlinear
      channel. Opt. Express 2023, 31, 38513–38528. [CrossRef] [PubMed]
5.    Sang, B.; Kong, M.; Zhou, W.; Long, J.; Zhao, L.; Ye, B.; Chen, W.; Xin, X.; Liu, B.; Yu, J. 420 Gb/s/Channel WDM PS-
      64QAM Transmission Over 4000 km ULAF Using Ring-Wise Neural Network Equalization. In Proceedings of the Optical
      Fiber Communication Conference (OFC) 2023, San Diego CA, USA, 5–9 March 2023 ; Paper Tu2G.6; Optica Publishing Group:
      Washington, DC, USA, 2023. [CrossRef]
6.    Sadot, D.; Dorman, G.; Gorshtein, A.; Sonkin, E.; Vidal, O. Single channel 112 Gbit/s PAM4 at 56 Gbaud with digital signal
      processing for data centers applications. Opt. Express 2015, 23, 991–997. [CrossRef] [PubMed]
7.    Rafique, D.; Eiselt, N.; Griesser, H.; Wohlfeil, B.; Eiselt, M.; Elbers, J.P. Digital Pre-Emphasis Based System Design Trade-Offs
      for 64 Gbaud Coherent Data Center Interconnects. In Proceedings of the 19th International Conference on Transparent Optical
      Networks (ICTON), Girona, Spain, 2–6 July 2017; Paper ID 8024798. [CrossRef]
8.    Napoli, A.; Calabrò, B.; Rafique, D.; Palmer, R.; Spinnler, B.; Bohn, M. Adaptive Digital Pre-Emphasis for High-Speed Digital-
      to-Analog Converters. In Proceedings of the Optical Fiber Communication Conference (OFC) 2016, Anaheim, CA, USA, 20–24
      March 2016; Paper Th2A.36; Optica Publishing Group: Washington, DC, USA, 2016. [CrossRef]


---

Photonics 2025, 12, 1152                                                                                                             10 of 10



9.    Rafique, D.; Griesser, H.; Elbers, J.P. Enabling 64 Gbaud Coherent Optical Transceivers. In Proceedings of the Optical Fiber
      Communication Conference (OFC) 2017, Los Angeles, CA, USA, 19–23 March 2017; Paper W2A.25; Optica Publishing Group:
      Washington, DC, USA, 2017. [CrossRef]
10.   Zumba, P.X.; Cabrera, P.T.; Coronel, E.J. Chromatic dispersion analysis in a WDM-PON network using FBG compensators. IEEE
      Lat. Am. Trans. 2016, 14, 2817–2822. [CrossRef]
11.   Hamza, B.J.; Saad, W.K.; Shayea, I.; Ahmad, N.; Mohamed, N.; Nandi, D.; Gholampour, G. Performance Enhancement of
      SCM/WDM-RoF-XGPON System for Bidirectional Transmission With Square Root Module. IEEE Access 2021, 9, 49487–49503.
      [CrossRef]
12.   Li, Y.; Wu, C.; He, P.; Li, W.; Yu, S.; Luo, M.; Feng, Z.; Mei, M.; Hu, Q.; Huang, L.; et al. Modeling of Nonlinear Interference in the
      Same-Wavelength Bidirectional Coherent Fiber Communication Systems. IEEE Photonics J. 2023, 15, 7202209. [CrossRef]

Disclaimer/Publisher’s Note: The statements, opinions and data contained in all publications are solely those of the individual
author(s) and contributor(s) and not of MDPI and/or the editor(s). MDPI and/or the editor(s) disclaim responsibility for any injury to
people or property resulting from any ideas, methods, instructions or products referred to in the content.


---
```
