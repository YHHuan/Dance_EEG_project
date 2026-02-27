% eeg_coherence_compute.m
%
% Social Dance Intervention — EEG Coherence Computation (MATLAB)
% ==============================================================
% Computes magnitude-squared coherence (MSC) for all subjects, conditions
% (Eyes-Closed, Photo-cue, Video-cue), and frequency bands.
% The output .mat files are loaded by the Python pipeline
% (eeg_analysis_pipeline.py) for statistical analysis.
%
% PREREQUISITES
%   - EEGLAB installed and its root folder on the MATLAB path
%   - EEG .set files already preprocessed in EEGLab:
%       * Re-referenced to average of left+right mastoids
%       * Downsampled to 500 Hz
%       * Band-pass filtered 1–50 Hz
%       * ASR artifact removal + ICA
%       * Segmented: 40 epochs × 6 seconds (= 3000 samples) per subject
%
% DATA FOLDER STRUCTURE (edit DATA_ROOT below to match your layout)
%   DATA_ROOT/
%     EC/pre/       .set files for eyes-closed pre-intervention
%     EC/post/      .set files for eyes-closed post-intervention
%     Photo/pre/    .set files for photo-cue memory task, pre
%     Photo/post/   .set files for photo-cue memory task, post
%     Video/pre/    .set files for video-cue memory task, pre
%     Video/post/   .set files for video-cue memory task, post
%
% FILENAME CONVENTION
%   Expected pattern (used for subject-number extraction):
%       XX_S###_YYYYMMDD.set
%   where XX is a 2-char condition code (e.g. "EC", "Ph", "Vi") and
%   ### is the zero-padded 3-digit subject number (e.g. 001).
%   If your filenames differ, update the subject-number parsing block
%   (search for "PARSE SUBJECT NUMBER").
%
% OUTPUT FILES  (written to OUTPUT_DIR)
%   FFT_Coh_result_EC.mat
%       Cxy_pre_all  {15×1 cell}  — pre-intervention EC coherence
%       Cxy_post_all {15×1 cell}  — post-intervention EC coherence
%
%   FFT_Coh_result_Photo_video.mat
%       Cxy_pre_all  {15×2 cell}  — col 1 = Photo, col 2 = Video (pre)
%       Cxy_post_all {15×2 cell}  — col 1 = Photo, col 2 = Video (post)
%
%   Cell structure (same for every output cell):
%       Cxy_pre_all{subj_no, cond_col}          → {1×5 cell}  (5 bands)
%       Cxy_pre_all{subj_no, cond_col}{1, band} → {32×32 cell} (ch pairs)
%       Cxy_pre_all{...}{1,band}{cha, chb}      → [1×40 double] (epochs)
%
% NOTE ON FREQUENCY BANDS
%   The original code (coherence_20220522.m) used:
%       delta  1–4 Hz | theta  4–8 Hz | alpha  8–13 Hz | beta 13–30 Hz | gamma 30–50 Hz
%   The methodology document specifies theta 4–7 Hz and alpha 7–13 Hz.
%   Band boundaries are preserved here to match the already-published data.
%   To use the methodology-specified boundaries, change BAND_EDGES to:
%       BAND_EDGES = [1, 4, 7, 13, 30, 50];
%
% USAGE
%   1. Edit the CONFIGURATION section below.
%   2. From the MATLAB command window:
%         run('eeg_coherence_compute.m')
%      or open and press F5 / Run.
%
% Author note: cleaned-up replacement for
%   Old_bad_code(code_for_FFT_and_coherence)/main_code_for_coheremce.m
%   Old_bad_code(code_for_FFT_and_coherence)/coherence_20220522.m

clear; close all; clc;


%% ===================================================================
%  CONFIGURATION — edit these three paths and nothing else (usually)
%  ===================================================================

% Full path to your EEGLAB installation folder
EEGLAB_PATH = 'C:\path\to\eeglab';             % <-- CHANGE THIS

% Root folder containing condition subfolders (EC, Photo, Video)
DATA_ROOT   = 'C:\Users\micha\Downloads\lab data\data_for_Coherence'; % <-- CHANGE THIS

% Where to write the two output .mat files
OUTPUT_DIR  = 'C:\Users\micha\Downloads\研究\dance\Coherence_accuracy_correlation'; % <-- CHANGE THIS


%% ===================================================================
%  PARAMETERS  (match the values used in the original computation)
%  ===================================================================

FS        = 500;      % Sampling rate [Hz], after downsampling
N_FFT     = 64;       % Welch window length [samples]
                      %   frequency resolution = FS/N_FFT = 500/64 ≈ 7.8 Hz
N_OVERLAP = 32;       % 50 % overlap = N_FFT / 2
FREQ_VEC  = 1:50;     % Frequencies [Hz] at which coherence is evaluated
                      %   must be a vector of integers 1…50 for band indexing
                      %   to work correctly below.

% Frequency band boundary values [Hz]
% Band b spans BAND_EDGES(b) : BAND_EDGES(b+1)  (inclusive at both ends)
BAND_EDGES = [1, 4, 8, 13, 30, 50];   % see NOTE above
BAND_NAMES = {'delta','theta','alpha','beta','gamma'};
N_BANDS    = numel(BAND_NAMES);

N_CHAN   = 32;   % EEG channels per epoch
N_EPOCHS = 40;   % epochs per subject per condition

% Subject numbers that are VALID (1-indexed, matching the MATLAB cell rows)
% Subjects 5, 6, 8 excluded due to bad EEG quality
VALID_SUBJ = [1, 2, 3, 4, 7, 9, 10, 11, 12, 13, 14, 15];   % N = 12


%% ===================================================================
%  SETUP
%  ===================================================================

addpath(EEGLAB_PATH);
eeglab('nogui');   % initialise EEGLab without opening the GUI

if ~exist(OUTPUT_DIR, 'dir')
    mkdir(OUTPUT_DIR);
    fprintf('Created output directory: %s\n', OUTPUT_DIR);
end

% Pre-allocate output cell arrays (15 rows = max subject number)
Cxy_pre_EC  = cell(15, 1);
Cxy_post_EC = cell(15, 1);
Cxy_pre_PV  = cell(15, 2);   % col 1 = Photo, col 2 = Video
Cxy_post_PV = cell(15, 2);


%% ===================================================================
%  CONDITION LOOP
%  ===================================================================

% Each row: { condition_name, pre_dir,           post_dir,           cell_col }
cond_table = {
    'EC',    fullfile(DATA_ROOT,'EC',   'pre'), fullfile(DATA_ROOT,'EC',   'post'), 1;
    'Photo', fullfile(DATA_ROOT,'Photo','pre'), fullfile(DATA_ROOT,'Photo','post'), 1;
    'Video', fullfile(DATA_ROOT,'Video','pre'), fullfile(DATA_ROOT,'Video','post'), 2;
};

for c = 1:size(cond_table, 1)

    cond_name = cond_table{c, 1};
    pre_dir   = cond_table{c, 2};
    post_dir  = cond_table{c, 3};
    col_idx   = cond_table{c, 4};

    fprintf('\n==============================\n');
    fprintf('Condition: %s\n', cond_name);
    fprintf('  pre  : %s\n', pre_dir);
    fprintf('  post : %s\n', post_dir);
    fprintf('==============================\n');

    pre_files  = dir(fullfile(pre_dir,  '*.set'));
    post_files = dir(fullfile(post_dir, '*.set'));

    if isempty(pre_files)
        warning('No .set files found in: %s — skipping %s.', pre_dir, cond_name);
        continue;
    end
    if numel(pre_files) ~= numel(post_files)
        error('File count mismatch: %d pre vs %d post .set files for %s.', ...
              numel(pre_files), numel(post_files), cond_name);
    end

    for i = 1:numel(pre_files)

        name_pre  = pre_files(i).name;
        name_post = post_files(i).name;

        % ------------------------------------------------------------------
        %  PARSE SUBJECT NUMBER
        %  Default: filename format  XX_S###_YYYYMMDD.set
        %           chars 4–7 = "S###",  chars 5–7 = "###"
        %  If your filenames differ, replace this block.
        % ------------------------------------------------------------------
        tokens = regexp(name_post, 'S(\d+)', 'tokens');
        if isempty(tokens)
            warning('Cannot parse subject number from filename: %s — skipping.', name_post);
            continue;
        end
        subj_no = str2double(tokens{1}{1});
        % ------------------------------------------------------------------

        if ~ismember(subj_no, VALID_SUBJ)
            fprintf('  [skip] Subject %03d not in valid list.\n', subj_no);
            continue;
        end

        fprintf('  Subject %03d  |  pre: %s  |  post: %s\n', ...
                subj_no, name_pre, name_post);

        % Compute coherence for this subject/condition
        [Cxy_pre_subj, Cxy_post_subj] = compute_coherence_per_subject( ...
            pre_dir, post_dir, name_pre, name_post, ...
            N_FFT, N_OVERLAP, FREQ_VEC, BAND_EDGES, N_BANDS, N_CHAN, N_EPOCHS, FS);

        % Store in the appropriate output cell array
        switch cond_name
            case 'EC'
                Cxy_pre_EC{subj_no,  1} = Cxy_pre_subj;
                Cxy_post_EC{subj_no, 1} = Cxy_post_subj;
            case 'Photo'
                Cxy_pre_PV{subj_no,  1} = Cxy_pre_subj;
                Cxy_post_PV{subj_no, 1} = Cxy_post_subj;
            case 'Video'
                Cxy_pre_PV{subj_no,  2} = Cxy_pre_subj;
                Cxy_post_PV{subj_no, 2} = Cxy_post_subj;
        end

    end   % subject loop

end   % condition loop


%% ===================================================================
%  SAVE OUTPUT FILES
%  ===================================================================

out_ec = fullfile(OUTPUT_DIR, 'FFT_Coh_result_EC.mat');
Cxy_pre_all  = Cxy_pre_EC;
Cxy_post_all = Cxy_post_EC;
save(out_ec, 'Cxy_pre_all', 'Cxy_post_all');
fprintf('\nSaved: %s\n', out_ec);

out_pv = fullfile(OUTPUT_DIR, 'FFT_Coh_result_Photo_video.mat');
Cxy_pre_all  = Cxy_pre_PV;
Cxy_post_all = Cxy_post_PV;
save(out_pv, 'Cxy_pre_all', 'Cxy_post_all');
fprintf('Saved: %s\n', out_pv);

fprintf('\nAll done.\n');


%% ===================================================================
%  LOCAL FUNCTION
%  (requires MATLAB R2016b or later; otherwise move to a separate .m file)
%  ===================================================================

function [Cxy_pre, Cxy_post] = compute_coherence_per_subject( ...
        pre_dir, post_dir, name_pre, name_post, ...
        nfft, noverlap, freq_vec, band_edges, n_bands, n_chan, n_epochs, fs)
%COMPUTE_COHERENCE_PER_SUBJECT
%   Loads one subject's pre and post EEGLab .set files and computes
%   magnitude-squared coherence (MSC) for every channel pair, epoch, and
%   frequency band using Welch's averaged periodogram method.
%
%   INPUTS
%     pre_dir / post_dir   directories containing the .set files
%     name_pre / name_post filenames (with .set extension)
%     nfft                 Welch window length [samples]
%     noverlap             overlap [samples]
%     freq_vec             1-D vector of Hz values for coherence output
%                          (must be integers; used as direct indices below)
%     band_edges           band boundary [Hz] vector, length n_bands+1
%     n_bands, n_chan, n_epochs, fs   dimensions and sampling rate
%
%   OUTPUTS
%     Cxy_pre, Cxy_post    {1 × n_bands} cell arrays
%       Cxy_pre{1,b}{cha,chb}(1,epo) = mean MSC in band b for that epoch

    EEG_pre  = pop_loadset('filename', name_pre,  'filepath', pre_dir);
    EEG_post = pop_loadset('filename', name_post, 'filepath', post_dir);

    % Pre-allocate: {1 × n_bands} cell, each element a {n_chan × n_chan}
    % cell of [1 × n_epochs] vectors
    Cxy_pre  = cell(1, n_bands);
    Cxy_post = cell(1, n_bands);
    for b = 1:n_bands
        Cxy_pre{1,b}  = cell(n_chan, n_chan);
        Cxy_post{1,b} = cell(n_chan, n_chan);
        for cha = 1:n_chan
            for chb = 1:n_chan
                Cxy_pre{1,b}{cha,chb}  = zeros(1, n_epochs);
                Cxy_post{1,b}{cha,chb} = zeros(1, n_epochs);
            end
        end
    end

    win = hamming(nfft);   % Hamming window vector, reused for all pairs

    for cha = 1:n_chan
        for chb = 1:n_chan
            for epo = 1:n_epochs

                % Extract 1-D epoch signals (squeeze removes singleton dims)
                x_pre  = squeeze(EEG_pre.data( cha, :, epo));
                y_pre  = squeeze(EEG_pre.data( chb, :, epo));
                x_post = squeeze(EEG_post.data(cha, :, epo));
                y_post = squeeze(EEG_post.data(chb, :, epo));

                % mscohere with freq_vec as the 5th argument: MATLAB
                % evaluates coherence at those specific frequencies [Hz]
                % using the Goertzel algorithm.  Output length = numel(freq_vec).
                Cxy_pr = mscohere(x_pre,  y_pre,  win, noverlap, freq_vec, fs);
                Cxy_po = mscohere(x_post, y_post, win, noverlap, freq_vec, fs);

                for b = 1:n_bands
                    % Frequencies [Hz] belonging to this band (inclusive
                    % at both edges, matching the original code's behaviour)
                    band_hz  = band_edges(b) : band_edges(b+1);

                    % Map Hz values to indices in freq_vec
                    % (freq_vec = 1:50, so index == Hz value when freq_vec(1)=1)
                    band_idx = band_hz - freq_vec(1) + 1;
                    band_idx = band_idx(band_idx >= 1 & band_idx <= numel(freq_vec));

                    Cxy_pre{1,b}{cha,chb}(1,epo)  = mean(Cxy_pr(band_idx));
                    Cxy_post{1,b}{cha,chb}(1,epo) = mean(Cxy_po(band_idx));
                end

            end   % epoch
        end   % chb
        fprintf('    cha %02d / %02d\n', cha, n_chan);
    end   % cha

end   % function
