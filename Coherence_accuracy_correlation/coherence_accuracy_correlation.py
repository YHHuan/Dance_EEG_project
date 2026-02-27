import scipy.io
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

# Function to check if an array is constant
def is_constant(arr):
    return np.all(arr == arr[0])

# Load the .mat file
mat_file_path = r'C:\Users\micha\Downloads\my_research\dance\Coherence_accuracy_correlation\reshaped_FFT_Coh_result_correct.mat'
mat_data = scipy.io.loadmat(mat_file_path)

# Load the .xlsx file
excel_file_path = r'C:\Users\micha\Downloads\my_research\dance\Coherence_accuracy_correlation\Dance_accuracy_median.xlsx'
excel_data = pd.read_excel(excel_file_path)

# Extract the reshaped_data from the .mat file
reshaped_data = mat_data['reshaped_data']

# Convert the list structure of the nested arrays into a numpy array for easy manipulation
reshaped_data = np.array([reshaped_data[0][i] for i in range(reshaped_data.shape[1])])

# Calculate the post-pre differences for photos and videos
post_pre_photo = reshaped_data[1] - reshaped_data[0]  # Post - Pre for photos
post_pre_video = reshaped_data[3] - reshaped_data[2]  # Post - Pre for videos

# Prepare the performance data from the Excel file
performance_data = excel_data.iloc[:, 1:].values.T.reshape(3, 2, reshaped_data.shape[-1])  # Adjust dimensions

# Initialize arrays to store the correlation results with the updated shape (3, 5, 32, 32, 2)
# (evaluations, bands, EEG channels, EEG channels, conditions (photo and video))
r_values_corrected = np.zeros((3, 5, 32, 32, 2))  
p_values_corrected = np.zeros((3, 5, 32, 32, 2))

# Band names
band_names = ['theta', 'delta', 'alpha', 'beta', 'gamma']

# Evaluations (adjusted to the Excel columns)
evaluations = ['Recognized', 'Accuracy', 'Correct_RT']

# Number of permutations
num_permutations = 1000  # Adjust this number based on your computational resources

# Loop through evaluations, bands, and conditions (Post-Pre differences for Photos and Videos)
for eval_idx, eval_name in enumerate(evaluations):
    for band_idx in range(5):  # Iterate through brainwave bands (theta, delta, etc.)
        for cond_idx, (cond_data, performance) in enumerate(zip([post_pre_photo, post_pre_video], performance_data[eval_idx])):
            perf_data = performance
            if np.isnan(perf_data).any():  # Skip if performance data has NaNs
                continue

            # Reshape EEG data to (channel_pairs, subjects)
            eeg_data = cond_data[band_idx].reshape(-1, cond_data.shape[-1])  # Shape: (32*32, subjects)
            num_channel_pairs = eeg_data.shape[0]

            # Check for constant EEG data across subjects
            constant_eeg_indices = np.apply_along_axis(is_constant, 1, eeg_data)

            # Initialize arrays to store observed correlations and p-values
            observed_corrs = np.zeros(num_channel_pairs)
            p_values = np.ones(num_channel_pairs)

            # Compute observed Spearman correlations
            for idx in range(num_channel_pairs):
                if not constant_eeg_indices[idx]:
                    observed_corrs[idx], _ = spearmanr(eeg_data[idx], perf_data)
                else:
                    observed_corrs[idx] = np.nan

            # Generate permutations of performance data
            permuted_perf_data = np.random.permutation(perf_data)

            # Perform permutation tests
            permuted_corrs = np.zeros((num_channel_pairs, num_permutations))
            for n in range(num_permutations):
                permuted_perf_data = np.random.permutation(perf_data)
                for idx in range(num_channel_pairs):
                    if not constant_eeg_indices[idx]:
                        permuted_corrs[idx, n], _ = spearmanr(eeg_data[idx], permuted_perf_data)

            # Calculate p-values
            counts = np.sum(np.abs(permuted_corrs) >= np.abs(observed_corrs[:, np.newaxis]), axis=1)
            p_values = (counts + 1) / (num_permutations + 1)

            # Set non-significant correlations to zero
            observed_corrs[p_values > 0.01] = 0

            # Reshape observed correlations and p-values back to (32, 32)
            r_matrix = observed_corrs.reshape(32, 32)
            p_matrix = p_values.reshape(32, 32)

            # Store results
            r_values_corrected[eval_idx, band_idx, :, :, cond_idx] = r_matrix
            p_values_corrected[eval_idx, band_idx, :, :, cond_idx] = p_matrix

print("Permutation tests completed.")

# Save the corrected results to .mat format
output_corrected_mat_file_path = r'C:\Users\micha\Downloads\my_research\dance\Coherence_accuracy_correlation\correlation_permutation_results_corrected.mat'
scipy.io.savemat(output_corrected_mat_file_path, {'r_values_corrected': r_values_corrected, 'p_values_corrected': p_values_corrected})

print("Post-Pre comparison and permutation test correlation with p-value check saved successfully.")
