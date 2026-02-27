import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Define the EEG networks with their respective channels
networks = {
    'Salience Network (ventral attention network)': ['Fp1', 'Fz', 'F3','FC1', 'Cz', 'FC2', 'F4', 'Fp2', 'Fz'],
    'Somatosensory Network': ['T7','C3', 'C4', 'T8', 'P4', 'CP2', 'CP1', 'P3', 'T7'],
    'Default Mode Network': ['Fp1', 'F3', 'P3', 'Pz', 'P4', 'F4', 'Fp2', 'Fp1'],
    'Dorsal Attention Network': ['F7', 'F8', 'P8', 'P7', 'F7'],
    'Executive Control Network': ['F3', 'Fz', 'F4', 'FC6', 'FC1', 'FC2', 'FC5','F3'],
    # 'Mirror Network': ['C3', 'Cz', 'C4', 'T7', 'T8']
}

# Assign colors to each network
network_colors = {
    'Salience Network (ventral attention network)': 'red',
    'Somatosensory Network': 'blue',
    'Default Mode Network': 'green',
    'Dorsal Attention Network': 'purple',
    'Executive Control Network': 'orange',
    # 'Mirror Network': 'brown'
}

# Channel locations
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

# Channel names
channels = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1', 'Pz', 'P3', 'P7', 'O1', 
            'Oz','O2','P4','P8','TP10','CP6','CP2','Cz','C4','T8','FT10','FC6','FC2','F4','F8','Fp2']

# Load the background image
background_img = plt.imread(r'C:\Users\micha\Downloads\my_research\dance\coherence\EEG_head.png')

# Plotting the EEG networks
fig, ax = plt.subplots(figsize=(10, 10))
ax.imshow(background_img, extent=[0, 1, 0, 1])

added_labels = set()

# Plot each network with its assigned color and connect the dots
for network, color in network_colors.items():
    involved_channels = networks[network]
    x_coords = []
    y_coords = []
    for channel in involved_channels:
        if channel in channels:
            idx = channels.index(channel)
            x, y = channel_locations[idx]
            x_coords.append(x)
            y_coords.append(y)
            ax.plot(x, y, 'o', color=color)
    # Connect the dots for the network
    ax.plot(x_coords, y_coords, color=color)



# Create a legend
handles = [mpatches.Patch(color=color, label=network) for network, color in network_colors.items()]
ax.legend(handles=handles, loc='center left', bbox_to_anchor=(1, 0.5))

ax.set_title('EEG Networks')
ax.set_axis_off()

plt.savefig('EEG_networks_plot.png', bbox_inches='tight')
plt.show()

