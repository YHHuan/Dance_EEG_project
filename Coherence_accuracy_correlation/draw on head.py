import scipy.io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
from matplotlib import cm

# Toggle this flag to turn the channel pair filter ON/OFF
use_filter = True  # Set to False to disable the filter

# Path to the significant channel pairs Excel file
significant_pairs_file = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\coherence\\Significant_Channel_Pairs.xlsx'
p_threshold = 0.01  # Set your desired p-value threshold

# Load the .mat file
mat_file_path = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_accuracy_correlation\\correlation_permutation_results_corrected.mat'
mat_data = scipy.io.loadmat(mat_file_path)

# Extract the r and p values
r_values = mat_data['r_values_corrected']
p_values = mat_data['p_values_corrected']

# EEG channel locations and names
channel_names = ['Fp1', 'Fp2', 'F7', 'F3', 'Fz', 'F4', 'F8', 'T7', 'C3', 'Cz',
                 'C4', 'T8', 'P7', 'P3', 'Pz', 'P4', 'P8', 'O1', 'Oz', 'O2',
                 'TP9', 'TP10', 'FC1', 'FC2', 'CP5', 'CP1', 'CP2', 'FC6',
                 'FT9', 'FT10', 'FPz']
channel_locations = [
    (0.389, 0.854), (0.494, 0.730), (0.347, 0.737), (0.209, 0.766),
    (0.049, 0.666), (0.212, 0.618), (0.385, 0.592), (0.282, 0.476),
    (0.072, 0.477), (0.052, 0.282), (0.177, 0.339), (0.394, 0.374),
    (0.494, 0.250), (0.338, 0.230), (0.206, 0.193), (0.382, 0.100),
    (0.497, 0.082), (0.602, 0.097), (0.636, 0.233), (0.786, 0.204),
    (0.931, 0.272), (0.803, 0.335), (0.601, 0.374), (0.489, 0.477),
    (0.712, 0.473), (0.915, 0.476), (0.939, 0.669), (0.756, 0.621),
    (0.599, 0.598), (0.648, 0.737), (0.783, 0.763), (0.598, 0.854)
]

# Load significant pairs from Excel
def load_significant_pairs(file_path, p_threshold):
    significant_pairs = pd.read_excel(file_path)
    filtered_pairs = significant_pairs[significant_pairs["p_value"] <= p_threshold]
    pairs_dict = {}
    for _, row in filtered_pairs.iterrows():
        condition = row["Condition"]
        band = row["Band"]
        ch1, ch2 = row["Channel_1"], row["Channel_2"]
        if band not in pairs_dict:
            pairs_dict[band] = {}
        if condition not in pairs_dict[band]:
            pairs_dict[band][condition] = []
        pairs_dict[band][condition].append((ch1, ch2))
    return pairs_dict

# Get valid pairs dynamically from the Excel file
valid_pairs = load_significant_pairs(significant_pairs_file, p_threshold)

# Load the background image
background_img = plt.imread('C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_accuracy_correlation\\EEG_head.png')

# Filter r values based on p-value threshold
def filter_r_values(r_values, p_values, threshold):
    return np.where(p_values > threshold, 0, r_values)

# Normalize absolute t-values to a specific range for linewidth
def normalize_linewidth(t_value, min_t=-3, max_t=3, min_width=1, max_width=5):
    abs_t = abs(t_value)
    return min_width + (abs_t - min_t) * (max_width - min_width) / (max_t - min_t)

# Filter r values based on valid channel pairs
def filter_channel_pairs(r_values, channel_names, band, condition):
    if not use_filter or band not in valid_pairs or condition not in valid_pairs[band]:
        return r_values  # Skip filtering if the filter is turned off or no pairs exist
    filtered_r = np.zeros_like(r_values)
    for i, name1 in enumerate(channel_names):
        for j, name2 in enumerate(channel_names):
            if (name1, name2) in valid_pairs[band][condition] or (name2, name1) in valid_pairs[band][condition]:
                filtered_r[i, j] = r_values[i, j]
    return filtered_r

# Plot the coherence with EEG head background
def plot_coherence(r_values, channels, background, title, filename):
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(background, extent=[0, 1, 0, 1], aspect='equal')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    for i in range(len(channel_names)):
        for j in range(len(channel_names)):
            if i != j:
                x1, y1 = channels[i]
                x2, y2 = channels[j]
                r_value = r_values[i, j]
                if not np.isnan(r_value) and r_value != 0:
                    # Change colormap to 'coolwarm'
                    color = cm.coolwarm(r_value)  # Use 'coolwarm' colormap
                    linewidth = normalize_linewidth(r_value)

                    ax.plot([x1, x2], [y1, y2], color=color, alpha=0.6, linewidth=linewidth)

    ax.set_title(title, fontsize=24)
    plt.tight_layout()
    plt.savefig(filename, bbox_inches='tight')
    plt.close()

# Set parameters
evaluations = ['Recognized', 'Accuracy', 'Correct_RT']
bands = ['theta', 'alpha', 'beta', 'gamma']
conditions = ['Photo', 'Video']
output_dir = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_accuracy_correlation\\plots'
os.makedirs(output_dir, exist_ok=True)
threshold = 0.01

# Collect significant pairs for Excel output
significant_pairs = []

# Generate plots
for evaluation in evaluations:
    for band in bands:
        for condition in conditions:
            eval_idx = evaluations.index(evaluation)
            band_idx = bands.index(band)
            cond_idx = conditions.index(condition)

            r_band_values = filter_r_values(
                r_values[eval_idx, band_idx, :, :, cond_idx],
                p_values[eval_idx, band_idx, :, :, cond_idx],
                threshold
            )

            r_band_values = filter_channel_pairs(
                r_band_values, channel_names, band, condition
            )

            # Collect significant pairs for Excel
            for i in range(len(channel_names)):
                for j in range(len(channel_names)):
                    if (
                        i != j and
                        r_band_values[i, j] != 0 and
                        not np.isnan(p_values[eval_idx, band_idx, i, j, cond_idx])
                    ):
                        significant_pairs.append({
                            'Evaluation': evaluation,
                            'Band': band,
                            'Condition': condition,
                            'Channel_Pair': f"{channel_names[i]}-{channel_names[j]}",
                            'p_value': p_values[eval_idx, band_idx, i, j, cond_idx],
                            'r_value': r_band_values[i, j]
                        })

            title = f"{band.capitalize()} Band Coherence: {evaluation}, {condition}"
            filename = os.path.join(output_dir, f"{band}_{evaluation}_{condition}.png")
            plot_coherence(r_band_values, channel_locations, background_img, title, filename)

# Save significant pairs to Excel
output_excel_path = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_accuracy_correlation\\Significant_Channel_Pairs_Output.xlsx'
significant_pairs_df = pd.DataFrame(significant_pairs)
significant_pairs_df.to_excel(output_excel_path, index=False)

print("Plots generated and saved successfully.")
print("Excel file with significant channel pairs created successfully.")
