import os
import pandas as pd
import numpy as np
from scipy.io import loadmat

# Define the base path for input and output files.
base_path = r"C:\Users\micha\Downloads\research\dance\pure_MSE_correlation"

# File paths.
photo_file = os.path.join(base_path, "Photo_results_with_direction.xlsx")
video_file = os.path.join(base_path, "Video_results_with_direction.xlsx")
ec_file    = os.path.join(base_path, "EC_results_with_direction.xlsx")
mat_file   = os.path.join(base_path, "Reshaped_All_msentropy.mat")
output_file = os.path.join(base_path, "Output_results.xlsx")

# List of channel names corresponding to the 32 channels (rows 0 to 31 after dropping extra row).
channels = ['FP1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
            'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
            'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2']

# Mapping for experiment names to file paths and reshaped_data indices.
# In reshaped_data, index 0: Pre Photo, 1: Post Photo, 2: Pre Video, 3: Post Video, 4: Pre EC, 5: Post EC.
experiment_info = {
    'Photo': {
        'file': photo_file,
        'pre_idx': 0,
        'post_idx': 1
    },
    'Video': {
        'file': video_file,
        'pre_idx': 2,
        'post_idx': 3
    },
    'EC': {
        'file': ec_file,
        'pre_idx': 4,
        'post_idx': 5
    }
}

# Load the .mat file containing the variable "reshaped_data".
mat_contents = loadmat(mat_file)
reshaped_data = mat_contents['reshaped_data'].squeeze()  
# After squeezing, reshaped_data is an array of 6 elements (each of shape (12, 100, 32)).

def compute_stats(data_array, scale_idx, channel_idx):
    """
    Given a data array of shape (12, 100, 32) (participants x scales x channels),
    compute the median, Q1, and Q3 for a specific scale and channel.
    """
    values = data_array[:, scale_idx, channel_idx]
    median_val = np.median(values)
    q1 = np.percentile(values, 25)
    q3 = np.percentile(values, 75)
    return median_val, q1, q3

# Dictionary to store output DataFrames per experiment.
output_dict = {}

# Process each experiment.
for exp_name, info in experiment_info.items():
    file_name = info['file']
    # Read the three sheets and drop the first row and first column.
    p_vals_df = pd.read_excel(file_name, sheet_name='p_vals', header=None).iloc[1:, 1:]
    h_vals_df = pd.read_excel(file_name, sheet_name='h_vals', header=None).iloc[1:, 1:]
    W_vals_df = pd.read_excel(file_name, sheet_name='W_vals_with_direction', header=None).iloc[1:, 1:]
    
    # Debug: Uncomment to print shapes after trimming.
    # print(f"{exp_name} shapes after trimming: p: {p_vals_df.shape}, h: {h_vals_df.shape}, W: {W_vals_df.shape}")
    
    rows_list = []
    
    # Loop over channels (0 to 31).
    for ch_idx in range(len(channels)):
        ch_name = channels[ch_idx]
        # Extract the row for the current channel.
        p_row = p_vals_df.iloc[ch_idx]  # length = 100 scales
        h_row = h_vals_df.iloc[ch_idx]
        W_row = W_vals_df.iloc[ch_idx]
        
        # Convert to numpy arrays of float.
        p_values = p_row.values.astype(float)
        h_values = h_row.values.astype(float)
        W_values = W_row.values.astype(float)
        
        # Identify significant scales where h_value == 1.
        sig_indices = np.where(h_values == 1)[0]
        if len(sig_indices) == 0:
            continue
        
        # Separate indices by sign of the W value.
        pos_indices = [i for i in sig_indices if W_values[i] > 0]
        neg_indices = [i for i in sig_indices if W_values[i] < 0]
        
        # Process each group: positive => "Post > Pre", negative => "Post < Pre".
        for sign, indices in zip(["Post > Pre", "Post < Pre"], [pos_indices, neg_indices]):
            if len(indices) == 0:
                continue
            
            # Sort scale indices in ascending order.
            sorted_indices = sorted(indices)
            # Convert 0-indexed scales to 1-indexed.
            mse_scales = ",".join([str(i + 1) for i in sorted_indices])
            
            # Get corresponding W values (each value output in order, comma-separated).
            w_list = []
            for i in sorted_indices:
                w_val = W_values[i]
                if np.isclose(w_val, round(w_val)):
                    w_list.append(str(int(round(w_val))))
                else:
                    w_list.append(f"{w_val:.3f}")
            W_str = ",".join(w_list)
            
            # Format p value: if one scale, output that value; if multiple, output as range "max_p-min_p".
            if len(sorted_indices) == 1:
                p_val_single = p_values[sorted_indices[0]]
                p_str = f"{p_val_single:.3f}"
            else:
                # Range: biggest to smallest.
                p_range_max = np.max(p_values[sorted_indices])
                p_range_min = np.min(p_values[sorted_indices])
                p_str = f"{p_range_min:.3f}-{p_range_max:.3f}"
            
            # Choose the scale with the smallest p value for computing medians.
            best_idx = min(sorted_indices, key=lambda i: p_values[i])
            
            # Retrieve pre and post data for the experiment.
            pre_data = reshaped_data[info['pre_idx']]   # shape: (12, 100, 32)
            post_data = reshaped_data[info['post_idx']]   # shape: (12, 100, 32)
            
            median_pre, q1_pre, q3_pre = compute_stats(pre_data, best_idx, ch_idx)
            median_post, q1_post, q3_post = compute_stats(post_data, best_idx, ch_idx)
            
            pre_str = f"{median_pre:.3f} [{q1_pre:.3f} - {q3_pre:.3f}]"
            post_str = f"{median_post:.3f} [{q1_post:.3f} - {q3_post:.3f}]"
            
            row = {
                "Electrode": ch_name,
                "MSE scale": mse_scales,
                "Significant differences": sign,
                "Pre (median [Q1-Q3])": pre_str,
                "Post (median [Q1-Q3])": post_str,
                "W value": W_str,
                "p value": p_str
            }
            rows_list.append(row)
    
    # Save the output for the experiment if any rows exist.
    if rows_list:
        df_out = pd.DataFrame(rows_list, columns=["Electrode", "MSE scale", "Significant differences",
                                                    "Pre (median [Q1-Q3])", "Post (median [Q1-Q3])",
                                                    "W value", "p value"])
        output_dict[exp_name] = df_out

# Write the results to a single Excel file with separate sheets.
with pd.ExcelWriter(output_file) as writer:
    for exp_name, df in output_dict.items():
        df.to_excel(writer, sheet_name=exp_name, index=False)

print(f"Output file created at: {output_file}")
