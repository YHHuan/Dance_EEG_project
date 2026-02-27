import numpy as np
import mne_connectivity
from mne_connectivity.viz import plot_connectivity_circle

# Sample data: creating a fake connectivity matrix for demonstration
n_channels = 5
ch_names = ['Fz', 'Cz', 'Pz', 'Oz', 'T7']  # Channel names
con = np.random.rand(n_channels, n_channels)  # Simulated coherence matrix

# Make the matrix symmetric for visualization
con = (con + con.T) / 2
np.fill_diagonal(con, 0)  # No self-connections

# Plotting the circular connectivity graph
plot_connectivity_circle(con, ch_names, n_lines=10, title='EEG Coherence Graph', 
                         node_colors=['blue', 'green', 'red', 'purple', 'orange'])
