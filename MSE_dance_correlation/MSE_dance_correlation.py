import os
import numpy as np
import pandas as pd
import scipy.io
from scipy.stats import spearmanr

# Function to check if an array is constant
def is_constant(arr):
    return np.all(arr == arr[0])

# Function to average every 5 MSE scales
def average_mse_scales(data):
    averaged_data = data.reshape(data.shape[0], 20, 5, data.shape[2]).mean(axis=2)
    return averaged_data

# Function to perform permutation test for Spearman correlation
def run_permutation_test(mse_values, score_data, num_permutations=1000):
    observed_r, _ = spearmanr(mse_values, score_data)
    permuted_rs = []

    for _ in range(num_permutations):
        permuted_score = np.random.permutation(score_data)
        r, _ = spearmanr(mse_values, permuted_score)
        permuted_rs.append(r)

    permuted_rs = np.array(permuted_rs)
    p_value = (np.sum(np.abs(permuted_rs) >= np.abs(observed_r)) + 1) / (num_permutations + 1)
    
    return observed_r, p_value

# Modified function to run Spearman correlation with permutation testing
def run_spearman_correlation_with_permutation(mse_diff_data, dance_quality_differences, num_permutations=1000):
    num_scales = mse_diff_data.shape[1]
    num_features = mse_diff_data.shape[2]
    num_scores = dance_quality_differences.shape[1]

    # Initialize results storage
    correlation_results = np.zeros((num_scales, num_features, num_scores))
    p_value_results = np.ones((num_scales, num_features, num_scores))

    # Loop over each dance quality score
    for score_idx in range(num_scores):
        score_data = dance_quality_differences[:, score_idx]  # Shape: (11,)

        # Compute correlation for each scale and feature
        for scale_idx in range(num_scales):
            for feature_idx in range(num_features):
                mse_values = mse_diff_data[:, scale_idx, feature_idx]  # Shape: (11,)
                if not is_constant(mse_values) and not np.isnan(mse_values).any():
                    r, p = run_permutation_test(mse_values, score_data, num_permutations)
                    correlation_results[scale_idx, feature_idx, score_idx] = r
                    p_value_results[scale_idx, feature_idx, score_idx] = p

    return correlation_results, p_value_results

# Paths to your files
script_dir = os.path.dirname(os.path.abspath(__file__))       # *.py 所在資料夾
mat_file_path = os.path.join(script_dir, 'Reshaped_All_msentropy.mat')
excel_file_path = os.path.join(script_dir, 'Dance_quality_median.xlsx')

# Load the .mat file (MSE data)
mat_data = scipy.io.loadmat(mat_file_path)
a_data = mat_data['reshaped_data']

# Extract pre and post data for Photo, Video, and EC conditions
photo_pre = a_data[0, 0]  # Photo pre
photo_post = a_data[0, 1]  # Photo post
video_pre = a_data[0, 2]  # Video pre
video_post = a_data[0, 3]  # Video post
ec_pre = a_data[0, 4]  # EC pre
ec_post = a_data[0, 5]  # EC post

# Exclude the 2nd participant (index 1)
photo_pre = np.delete(photo_pre, 1, axis=0)
photo_post = np.delete(photo_post, 1, axis=0)
video_pre = np.delete(video_pre, 1, axis=0)
video_post = np.delete(video_post, 1, axis=0)
ec_pre = np.delete(ec_pre, 1, axis=0)
ec_post = np.delete(ec_post, 1, axis=0)

# Compute averaged Post-Pre differences for each condition
photo_diff = average_mse_scales(photo_pre)
video_diff =  average_mse_scales(video_pre)
ec_diff = average_mse_scales(ec_pre)

# Load the Excel file with dance quality data
dance_quality_data = pd.read_excel(excel_file_path)
difference_columns = ['A_w15-w4', 'B_w15-w4', 'C_w15-w4', 'D_w15-w4', 'E_w15-w4']
dance_quality_differences = dance_quality_data[difference_columns].values  # Shape: (11, 5)

# Run Spearman correlation with permutation testing for each condition
combined_diffs = [photo_diff, video_diff, ec_diff]
correlation_results_all = []
p_value_results_all = []

for diff_data in combined_diffs:
    corr_results, p_val_results = run_spearman_correlation_with_permutation(diff_data, dance_quality_differences, num_permutations=1000)
    correlation_results_all.append(corr_results)
    p_value_results_all.append(p_val_results)

# Save the results into a .mat file
output_mat_path = os.path.join(script_dir, 'MSE_dance_diff_permutation_baseline.mat')
# output_mat_path = os.path.join(data_dir, 'MSE_dance_diff_permutation.mat')
scipy.io.savemat(output_mat_path, {
    'correlation_dance_diff': np.array(correlation_results_all),
    'p_value_dance_diff': np.array(p_value_results_all)
})

print("Permutation-based correlation results and p-values saved to .mat file.")
