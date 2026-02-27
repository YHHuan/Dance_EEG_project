import scipy.io
import numpy as np

# --- Configuration ---
# Assuming the file "pure_MSE_correlation.amt" is in the same directory as this script.
mat_file_path = r"C:\Users\micha\Downloads\research\dance\pure_MSE_correlation\All_median_for_dance.mat"

# Load the MATLAB file.
data = scipy.io.loadmat(mat_file_path)

# Assuming that the variable of interest is stored under the key 'a'
if 'a' in data:
    a = data['a']
else:
    # If the file contains only one variable (other than __ keys), use it.
    keys = [k for k in data.keys() if not k.startswith('__')]
    if len(keys) == 1:
        a = data[keys[0]]
    else:
        raise ValueError("Unexpected file structure. Please ensure the variable is named 'a' or adjust the code accordingly.")

# The structure of 'a' is as follows:
# a has shape (1, 6) where the indices correspond to:
# 0: pre photo, 1: post photo, 2: pre video, 3: post video, 4: pre EC, 5: post EC.
# Each element is a numpy array of shape (12, 100, 32) (12 participants, 100 scale factors, 32 EEG channels).

# List of EEG channel names (in order) converted to lowercase for case-insensitive matching.
channels = ['fp1', 'fz', 'f3', 'f7', 'ft9', 'fc5', 'fc1', 'c3', 't7', 'tp9', 'cp5', 'cp1',
            'pz', 'p3', 'p7', 'o1', 'oz', 'o2', 'p4', 'p8', 'tp10', 'cp6', 'cp2', 'cz',
            'c4', 't8', 'ft10', 'fc6', 'fc2', 'f4', 'f8', 'fp2']

# Map stimulus types to their corresponding condition indices (pre and post)
stimulus_map = {
    'photo': (0, 1),
    'video': (2, 3),
    'ec': (4, 5)
}

print("Interactive EEG Median Calculator")
print("Type 'exit' at any prompt to quit.\n")

while True:
    # Choose stimulus type.
    stim_input = input("Enter stimulus type (photo, video, ec): ").strip().lower()
    if stim_input == 'exit':
        break
    if stim_input not in stimulus_map:
        print("Invalid stimulus type. Please enter 'photo', 'video', or 'ec'.\n")
        continue

    # Input EEG channel name.
    channel_input = input("Enter EEG channel name: ").strip().lower()
    if channel_input == 'exit':
        break
    if channel_input not in channels:
        print("Invalid channel name. Please enter one of:", channels, "\n")
        continue
    channel_index = channels.index(channel_input)

    # Input scale factor number.
    scale_input = input("Enter scale factor number (0-99): ").strip()
    if scale_input.lower() == 'exit':
        break
    try:
        scale_factor = int(scale_input)
    except ValueError:
        print("Invalid scale factor number. Please enter an integer.\n")
        continue
    if scale_factor < 0 or scale_factor >= 100:
        print("Scale factor number must be between 0 and 99.\n")
        continue

    # Extract condition indices for pre and post.
    pre_index, post_index = stimulus_map[stim_input]

    # Extract the corresponding condition arrays from 'a'.
    # Since a has shape (1, 6), we access the desired condition with a[0, index].
    pre_array = a[0, pre_index]   # shape: (12, 100, 32)
    post_array = a[0, post_index] # shape: (12, 100, 32)

    # Extract values for all 12 participants at the chosen scale factor and channel.
    pre_values = pre_array[:, scale_factor, channel_index]
    post_values = post_array[:, scale_factor, channel_index]

    # Compute the medians.
    pre_median = np.median(pre_values)
    post_median = np.median(post_values)

    print(f"\nStimulus: {stim_input.upper()}, Channel: {channel_input.upper()}, Scale factor: {scale_factor}")
    print(f"Pre median: {pre_median}")
    print(f"Post median: {post_median}\n")
