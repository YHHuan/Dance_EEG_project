import numpy as np
import pandas as pd
import os
import scipy.io
from scipy.stats import spearmanr

script_dir = os.path.dirname(os.path.abspath(__file__))       # *.py 所在資料夾

# Function to check if an array is constant
def is_constant(arr):
    return np.all(arr == arr[0])

# Function to perform permutation test of Spearman correlation
def permutation_correlation_test(x, y, num_permutations=1000):
    observed_corr, _ = spearmanr(x, y)
    if np.isnan(observed_corr):
        return np.nan, np.nan
    permuted_corrs = np.zeros(num_permutations)
    for i in range(num_permutations):
        y_permuted = np.random.permutation(y)
        permuted_corrs[i], _ = spearmanr(x, y_permuted)
    p_value = (np.sum(np.abs(permuted_corrs) >= np.abs(observed_corr)) + 1) / (num_permutations + 1)
    return observed_corr, p_value

# Load the CSV file
csv_file_path = os.path.join(script_dir, 'Dance_accuracy_median.xlsx')
csv_data = pd.read_excel(csv_file_path)

# Load the .mat file
mat_file_path = os.path.join(script_dir, 'Reshaped_All_msentropy.mat')
mat_data = scipy.io.loadmat(mat_file_path)

# Extract the data under key 'a'
data = mat_data['reshaped_data']

# Reshape the data without excluding any participants
reshaped_data = np.array([data[0, i] for i in range(6)])

# Function to average every 5 MSE scales
def average_mse_scales(data):
    averaged_data = data.reshape(data.shape[0], 20, 5, data.shape[2]).mean(axis=2)
    return averaged_data

# Apply the averaging function to each sub-dataset 
averaged_data = [average_mse_scales(md) for md in reshaped_data]

# Extract relevant data from the CSV file for photos and videos
conditions_photo = csv_data[['Post_Photo_Recognized (Recognized/All)', 
                             'Post_Photo_Accuracy (Correct/Recognized)', 
                             'Post_Photo_CorrectRT (ms)']].values.T
conditions_video = csv_data[['Post_Video_Recognized (Recognized/All)', 
                             'Post_Video_Accuracy (Correct/Recognized)', 
                             'Post_Video_CorrectRT (ms)']].values.T

# Pre and post data for photos and videos
pre_photo_conditions = [averaged_data[0]]  # Photo-related pre-data
post_photo_conditions = [averaged_data[1]]  # Photo-related post-data

pre_video_conditions = [averaged_data[2]]  # Video-related pre-data
post_video_conditions = [averaged_data[3]]  # Video-related post-data

# Calculate Post - Pre data for photos and videos
photo_diff_conditions = [post_photo_conditions[0]- pre_photo_conditions[0]]
video_diff_conditions = [post_video_conditions[0]- pre_video_conditions[0]]

# Initialize arrays to store the final results with the updated shape (20, 32, 3)
final_results_photo_diff = np.zeros((20, 32, 3))  # For photo data
final_results_video_diff = np.zeros((20, 32, 3))  # For video data

final_p_photo_diff = np.zeros((20, 32, 3))  # For photo data
final_p_video_diff = np.zeros((20, 32, 3))  # For video data

# Number of permutations
num_permutations = 1000  # Adjust this number based on computational resources

# Perform permutation test for Post - Pre differences for photos
for idx, diff_data in enumerate(photo_diff_conditions):
    for condition_idx, condition_photo in enumerate(conditions_photo):
        # Reshape diff_data to (subjects, features)
        num_subjects = diff_data.shape[0]
        num_features = diff_data.shape[1] * diff_data.shape[2]
        reshaped_diff_data = diff_data.reshape(num_subjects, num_features)
        
        # Initialize arrays to store r and p values
        r_values_diff = np.zeros(num_features)
        p_values_diff = np.ones(num_features)
        
        # Check for NaNs or constant data
        valid_indices = []
        for i in range(num_features):
            x = reshaped_diff_data[:, i]
            if not is_constant(x) and not np.isnan(x).any() and not np.isnan(condition_photo).any():
                valid_indices.append(i)
        
        # Perform permutation tests only on valid indices
        if len(valid_indices) > 0:
            x_data = reshaped_diff_data[:, valid_indices]
            y_data = condition_photo
            
            # Compute observed correlations
            observed_corrs = np.array([spearmanr(x_data[:, i], y_data)[0] for i in range(x_data.shape[1])])
            
            # Perform permutations
            permuted_corrs = np.zeros((num_permutations, x_data.shape[1]))
            for n in range(num_permutations):
                y_permuted = np.random.permutation(y_data)
                permuted_corrs[n, :] = [spearmanr(x_data[:, i], y_permuted)[0] for i in range(x_data.shape[1])]
            
            # Calculate p-values
            counts = np.sum(np.abs(permuted_corrs) >= np.abs(observed_corrs), axis=0)
            p_values = (counts + 1) / (num_permutations + 1)
            
            # Set non-significant correlations to zero
            observed_corrs[p_values > 0.05] = 0
            
            # Store the results
            r_values_diff[valid_indices] = observed_corrs
            p_values_diff[valid_indices] = p_values
        
        # Reshape r_values_diff back to (20, 32)
        r_values_matrix = r_values_diff.reshape(20, 32)
        p_values_matrix = p_values_diff.reshape(20, 32)
        
        # Store in the final results array
        final_results_photo_diff[:, :, condition_idx] = r_values_matrix
        final_p_photo_diff[:, :, condition_idx] = p_values_matrix

# Perform permutation test for Post - Pre differences for videos
for idx, diff_data in enumerate(video_diff_conditions):
    for condition_idx, condition_video in enumerate(conditions_video):
        # Reshape diff_data to (subjects, features)
        num_subjects = diff_data.shape[0]
        num_features = diff_data.shape[1] * diff_data.shape[2]
        reshaped_diff_data = diff_data.reshape(num_subjects, num_features)
        
        # Initialize arrays to store r and p values
        r_values_diff = np.zeros(num_features)
        p_values_diff = np.ones(num_features)
        
        # Check for NaNs or constant data
        valid_indices = []
        for i in range(num_features):
            x = reshaped_diff_data[:, i]
            if not is_constant(x) and not np.isnan(x).any() and not np.isnan(condition_video).any():
                valid_indices.append(i)
        
        # Perform permutation tests only on valid indices
        if len(valid_indices) > 0:
            x_data = reshaped_diff_data[:, valid_indices]
            y_data = condition_video
            
            # Compute observed correlations
            observed_corrs = np.array([spearmanr(x_data[:, i], y_data)[0] for i in range(x_data.shape[1])])
            
            # Perform permutations
            permuted_corrs = np.zeros((num_permutations, x_data.shape[1]))
            for n in range(num_permutations):
                y_permuted = np.random.permutation(y_data)
                permuted_corrs[n, :] = [spearmanr(x_data[:, i], y_permuted)[0] for i in range(x_data.shape[1])]
            
            # Calculate p-values
            counts = np.sum(np.abs(permuted_corrs) >= np.abs(observed_corrs), axis=0)
            p_values = (counts + 1) / (num_permutations + 1)
            
            # Set non-significant correlations to zero
            observed_corrs[p_values > 0.05] = 0
            
            # Store the results
            r_values_diff[valid_indices] = observed_corrs
            p_values_diff[valid_indices] = p_values
        
        # Reshape r_values_diff back to (20, 32)
        r_values_matrix = r_values_diff.reshape(20, 32)
        p_values_matrix = p_values_diff.reshape(20, 32)
        
        # Store in the final results array
        final_results_video_diff[:, :, condition_idx] = r_values_matrix
        final_p_video_diff[:, :, condition_idx] = p_values_matrix

# Define output file paths for photo and video results
output_file_photo_diff = os.path.join(script_dir, 'correlation_photo_diff_permutation_baseline.mat')
output_file_video_diff = os.path.join(script_dir, 'correlation_video_diff_permutation_baseline.mat')

# Save the results into .mat files
scipy.io.savemat(output_file_photo_diff, {'correlation_photo_diff': final_results_photo_diff, 'p_value_photo_diff': final_p_photo_diff})
scipy.io.savemat(output_file_video_diff, {'correlation_video_diff': final_results_video_diff, 'p_value_video_diff': final_p_video_diff})

print("Files saved successfully!")
