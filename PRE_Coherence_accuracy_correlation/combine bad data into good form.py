import numpy as np
import scipy.io as sio

# Load the .mat files
file_ec = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\FFT_Coh_result_EC.mat'
file_photo_video = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\FFT_Coh_result_Photo_video.mat'

data_ec = sio.loadmat(file_ec)
data_photo_video = sio.loadmat(file_photo_video)

# Extract the data from the original structures
Cxy_pre_all_ec = data_ec['Cxy_pre_all']
Cxy_post_all_ec = data_ec['Cxy_post_all']
Cxy_pre_all_photo_video = data_photo_video['Cxy_pre_all']
Cxy_post_all_photo_video = data_photo_video['Cxy_post_all']

# Initialize new arrays with the required shape
Cxy_pre_all_combined = np.zeros((15, 3), dtype=object)
Cxy_post_all_combined = np.zeros((15, 3), dtype=object)

# Fill the combined arrays with the original data
for i in range(15):
    for j in range(2):
        Cxy_pre_all_combined[i, j] = Cxy_pre_all_photo_video[i, j]
        Cxy_post_all_combined[i, j] = Cxy_post_all_photo_video[i, j]
    Cxy_pre_all_combined[i, 2] = Cxy_pre_all_ec[i, 0]
    Cxy_post_all_combined[i, 2] = Cxy_post_all_ec[i, 0]

# Initialize new arrays with the required shape
Cxy_combined = np.zeros((15, 6), dtype=object)

# Fill the combined arrays with the original data
for i in range(15):
    Cxy_combined[i, 0] = Cxy_pre_all_photo_video[i, 0]
    Cxy_combined[i, 1] = Cxy_post_all_photo_video[i, 0]
    Cxy_combined[i, 2] = Cxy_pre_all_photo_video[i, 1]
    Cxy_combined[i, 3] = Cxy_post_all_photo_video[i, 1]
    Cxy_combined[i, 4] = Cxy_pre_all_ec[i, 0]
    Cxy_combined[i, 5] = Cxy_post_all_ec[i, 0]

# Function to average the epochs within the nested structure
def average_nested_epochs(data):
    averaged_data = np.zeros((1, 5), dtype=object)
    if data.size > 0 and data[0].size > 0:
        for band in range(5):
            nested_data = data[0, band]
            averaged_band = np.zeros((32, 32))
            for i in range(32):
                for j in range(32):
                    if isinstance(nested_data[i, j], np.ndarray):
                        averaged_band[i, j] = np.mean(nested_data[i, j])
                    else:
                        averaged_band[i, j] = nested_data[i, j]
            averaged_data[0, band] = averaged_band
    return averaged_data

# Apply the averaging function to each element in the combined array
for i in range(15):
    for j in range(6):
        Cxy_combined[i, j] = average_nested_epochs(Cxy_combined[i, j])

# Remove participants 5, 6, and 8 (0-indexed, so 4, 5, and 7)
participants_to_remove = [4, 5, 7]
Cxy_combined_filtered = np.delete(Cxy_combined, participants_to_remove, axis=0)

# Function to reshape the data correctly
def reshape_data(data):
    reshaped_data = np.zeros((1, 6), dtype=object)
    for j in range(6):
        reshaped_bands = np.zeros((5, 32, 32, 12), dtype=np.float32)
        for band in range(5):
            for i in range(12):
                reshaped_bands[band, :, :, i] = data[i, j][0, band]
        reshaped_data[0, j] = reshaped_bands
    return reshaped_data

# Reshape the data
reshaped_data_correct = reshape_data(Cxy_combined_filtered)

# Save the reshaped data to a .mat file
output_file_path_correct = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\reshaped_FFT_Coh_result_correct.mat'
sio.savemat(output_file_path_correct, {'reshaped_data': reshaped_data_correct})

print(f'Reshaped data saved to {output_file_path_correct}')
