import scipy.io
import numpy as np
import matplotlib.pyplot as plt
import os

# Load the .mat file
mat_file_path = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\PRE_Coherence_accuracy_correlation\\correlation_permutation_results_corrected.mat'
mat_data = scipy.io.loadmat(mat_file_path)

# Extract the r and p values
r_values = mat_data['r_values_corrected']
p_values = mat_data['p_values_corrected']

# EEG channel locations
channel_locations = [
    (0.38957451388390607, 0.854488053383081), (0.4943316352156131, 0.7296405252206357),
    (0.34652364210375264, 0.736815670517328), (0.20876085240726125, 0.765516251704097),
    (0.04947262682069317, 0.6664992466097438), (0.21163091052593816, 0.6177082585922364),
    (0.3852694267058908, 0.5918777355241444), (0.28194733443352227, 0.4756403817177298),
    (0.07243309177010834, 0.4770754107770683), (0.05234268493937003, 0.2819114587070388),
    (0.1771902131018153, 0.3393126210805769), (0.39387960106192144, 0.3737533185046997),
    (0.4943316352156131, 0.2503408194015929), (0.3379134677477219, 0.23025041257085457),
    (0.20589079428858434, 0.1929396570280548), (0.3823993685872139, 0.09966276817105549),
    (0.49720169333429, 0.08244241945899405), (0.6019588146659969, 0.09679271005237858),
    (0.6363995120901197, 0.23312047068953148), (0.7856425342613187, 0.20441988950276244),
    (0.9305804692545022, 0.27186625529166963), (0.80286288297338, 0.33500753390256155),
    (0.6005237856066584, 0.3737533185046997), (0.48859151897825925, 0.4770754107770683),
    (0.7124560522350577, 0.4727703235990529), (0.9147951496017793, 0.4756403817177298),
    (0.939190643610533, 0.6693693047284207), (0.7555069240152112, 0.6205783167109133),
    (0.59908875654732, 0.5976178517614982), (0.6478797445648273, 0.736815670517328),
    (0.7827724761426418, 0.7626461935854201), (0.5976537274879815, 0.854488053383081)
]

# Define channel pairs by band and task
channel_pairs = {
    'theta': {
        'Photo': [('FC1', 'F4')],
        'Video': [('F4', 'FC1'), ('FC1', 'TP9'), ('FT9', 'T7'), ('FT9', 'CP5'), ('F4', 'FT10'), ('Cz', 'P3')],
        'EC': [('FC1', 'F4'), ('T7', 'F7'), ('T7', 'FT9'), ('Cz', 'FT10')]
    },
    'alpha': {
        'Photo': [('F7', 'Fp1'), ('F3', 'CP2'), ('CP2', 'O2'), ('TP10', 'O2'), ('TP9', 'O1')],
        'Video': [('FC1', 'F4'), ('F7', 'TP9'), ('FC5', 'FT10'), ('F4', 'FT10'), ('TP9', 'T8'), ('TP9', 'P4')],
        'EC': [('T7', 'F7'), ('FT10', 'CP2')]
    },
    'beta': {
        'Photo': [('CP1', 'F4'), ('C3', 'CP2'), ('CP2', 'Oz'), ('CP2', 'O2'), ('O2', 'TP10')],
        'Video': [('FC1', 'TP9'), ('C3', 'FC6'), ('T7', 'CP1'), ('P7', 'TP10')],
        'EC': [('F7', 'FP1'), ('FP1', 'F8'), ('CP1', 'P7')]
    },
    'gamma': {
        'Photo': [('CP5', 'F4'), ('FT5', 'T7')],
        'Video': [('CP5', 'F4'), ('CP5', 'FC4'), ('CP1', 'T7'), ('CP1', 'FC1'), ('Pz', 'T8'), ('CP5', 'O1')],
        'EC': [('FT10', 'C4')]
    }
}

# Function to plot coherence with filtering
def plot_coherence(r_values, channels, background, title, filename, band, condition, filter_on):
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(background, extent=[0, 1, 0, 1], aspect='equal')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    pairs = channel_pairs.get(band, {}).get(condition, [])

    for i in range(32):
        for j in range(32):
            if i != j:
                channel_i = f'Channel{i+1}'  # Replace with actual channel names if needed
                channel_j = f'Channel{j+1}'

                if filter_on and (channel_i, channel_j) not in pairs and (channel_j, channel_i) not in pairs:
                    continue  # Skip if filter is on and the pair is not in the list

                x1, y1 = channels[i]
                x2, y2 = channels[j]
                r_value = r_values[i, j]
                if not np.isnan(r_value) and r_value != 0:
                    color = 'red' if r_value > 0 else 'blue'
                    ax.plot([x1, x2], [y1, y2], color=color, alpha=0.6)

    ax.set_title(title, fontsize=12)
    plt.savefig(filename)
    plt.close()

# Load background image
background_img = plt.imread('C:\\Users\\micha\\Downloads\\my_research\\dance\\PRE_Coherence_accuracy_correlation\\EEG_head.png')

# Define parameters
filter_on = True  # Switch filter on/off here

# Generate plots
for evaluation in ['Recognized', 'Accuracy', 'Correct_RT']:
    for band in ['theta', 'alpha', 'beta', 'gamma']:
        for condition in ['Photo', 'Video']:
            r_band_values = r_values[0, 0]  # Adjust indexing as needed
            title = f"{band.capitalize()} Band Coherence: {evaluation}, {condition}"
            filename = f"plot_{band}_{evaluation}_{condition}.png"

            plot_coherence(r_band_values, channel_locations, background_img, title, filename, band, condition, filter_on)
