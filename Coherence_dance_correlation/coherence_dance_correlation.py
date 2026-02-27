import os
import scipy.io
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import time

# Function to check if an array is constant
def is_constant(arr):
    return np.all(arr == arr[0])

# Function to perform permutation test for Spearman correlation
def permutation_spearmanr(x, y, n_permutations=1000):
    # Remove NaNs
    idx = (~np.isnan(x)) & (~np.isnan(y))
    x = x[idx]
    y = y[idx]

    if len(x) < 2 or len(set(x)) < 2 or len(set(y)) < 2:
        return np.nan, np.nan

    # Observed Spearman correlation
    r_obs, _ = spearmanr(x, y)
    if np.isnan(r_obs):
        return np.nan, np.nan

    # Permutation test
    count = 0
    x_permuted = x.copy()
    for _ in range(n_permutations):
        np.random.shuffle(x_permuted)
        r_perm, _ = spearmanr(x_permuted, y)
        if abs(r_perm) >= abs(r_obs):
            count += 1
    # Compute p-value
    p_value = (count + 1) / (n_permutations + 1)  # Adding 1 for continuity correction
    return r_obs, p_value

# Define the main data directory
data_dir = r'C:\Users\micha\Downloads\dance\dance\Coherence_dance_correlation'

# Construct file paths
mat_file_path = os.path.join(data_dir, 'reshaped_FFT_Coh_result_correct.mat')
excel_file_path = os.path.join(data_dir, 'Dance_quality_median.xlsx')
output_corrected_mat_file_path = os.path.join(data_dir, 'coherence_results_corrected_permutation.mat')

# Load the .mat file
mat_data = scipy.io.loadmat(mat_file_path)

# Load the .xlsx file
excel_data = pd.read_excel(excel_file_path)

# Extract the reshaped_data from the .mat file
reshaped_data = mat_data['reshaped_data']

# Convert the list structure of the nested arrays into a numpy array to easily manipulate it
reshaped_data = np.array([reshaped_data[0][i] for i in range(reshaped_data.shape[1])])

# Remove the second participant from the last axis (index 1 in axis 4)
reshaped_data = np.delete(reshaped_data, 1, axis=4)

# Check the shape of the data
print("Reshaped data shape:", reshaped_data.shape)

# Calculate the new conditions
pre_photo = reshaped_data[0]
post_photo = reshaped_data[1]
pre_video = reshaped_data[2]
post_video = reshaped_data[3]
pre_ec = reshaped_data[4]
post_ec = reshaped_data[5]

post_pre_photo = post_photo - pre_photo
post_pre_video = post_video - pre_video
post_pre_ec = post_ec - pre_ec

# Combine all conditions into a new array
updated_data = np.array([
    pre_photo, post_photo, pre_video, post_video, pre_ec, post_ec,
    post_pre_photo, post_pre_video, post_pre_ec
])

# Prepare the data from the Excel file
performance_data_raw = excel_data.iloc[:, 1:].values

# Determine the correct shape for reshaping
num_evaluations = 5
num_conditions = 3
num_participants = performance_data_raw.shape[0]
expected_size = num_evaluations * num_conditions * num_participants
actual_size = performance_data_raw.shape[1] * performance_data_raw.shape[0]

# Check if the expected size matches the actual size
if expected_size != actual_size:
    print("Mismatch in expected and actual size for reshaping. Please check the data dimensions.")
    exit()

# Reshape performance data
performance_data = performance_data_raw.T.reshape(num_evaluations, num_conditions, num_participants)

# Initialize arrays to store the correlation results
r_values_corrected = np.full((5, 5, 32, 32, 3, 3), np.nan)
p_values_corrected = np.full((5, 5, 32, 32, 3, 3), np.nan)

# Define mappings for the conditions
condition_indices = {
    'pre': [0, 2, 4],
    'post': [1, 3, 5],
    'post-pre': [6, 7, 8]
}

# Define evaluation mappings
evaluations = ['Dance_move_order', 'sense_of_rhythm', 'gazing', 'Timing', 'Spacing']

# Define the correct mappings for the conditions
correct_condition_mappings = {
    0: 'pre',
    1: 'post',
    2: 'post-pre'
}

# Band names
band_names = ['theta', 'delta', 'alpha', 'beta', 'gamma']

# Start the loop to process all combinations
start_time = time.time()

for eval_idx in range(5):
    for band_idx in range(5):
        for performance_idx in range(3):
            for cond_idx in range(3):
                # Get the correct condition type using the performance index
                cond_type = correct_condition_mappings[performance_idx]
                cond_index = condition_indices[cond_type][cond_idx]
                
                # Extract EEG data for the specific condition, band, and channel pair
                eeg_data = updated_data[cond_index, band_idx, :, :, :]
                
                # Extract the performance data for the specific evaluation and condition
                perf_data = performance_data[eval_idx, performance_idx, :]

                # Initialize arrays for r and p values
                r_values = np.full((32, 32), np.nan)
                p_values = np.full((32, 32), np.nan)

                # Iterate through all pairs of channels
                for i in range(32):
                    for j in range(32):
                        x = eeg_data[i, j, :]
                        y = perf_data

                        # Check for NaNs and constant arrays before computing the correlation
                        if np.isnan(y).any() or is_constant(x):
                            continue
                        else:
                            # Perform the permutation-based Spearman correlation
                            r_value, p_value = permutation_spearmanr(x, y, n_permutations=1000)
                            
                            # Store the result if p-value is significant
                            if p_value <= 0.01:
                                r_values[i, j] = r_value
                                p_values[i, j] = p_value

                # Store the results
                r_values_corrected[eval_idx, band_idx, :, :, performance_idx, cond_idx] = r_values
                p_values_corrected[eval_idx, band_idx, :, :, performance_idx, cond_idx] = p_values

print(f"Processing time: {time.time() - start_time} seconds")

# Save the corrected results to .mat format
scipy.io.savemat(output_corrected_mat_file_path, {
    'r_values_corrected': r_values_corrected,
    'p_values_corrected': p_values_corrected
})

print("Permutation tests completed and results saved.")
