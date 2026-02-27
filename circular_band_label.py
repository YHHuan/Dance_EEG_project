import numpy as np
import matplotlib.pyplot as plt

# Example channel list
channels = ["δ","θ","α","β","γ"]*32


num_ch = len(channels)
angles = np.linspace(0, 2*np.pi, num_ch, endpoint=False)

# Create a figure with a polar subplot
fig = plt.figure(figsize=(15,15))
ax = plt.subplot(111, polar=True)

# Make the figure background transparent
fig.patch.set_facecolor("none")
ax.set_facecolor("none")

# Remove default polar decorations
ax.grid(False)
ax.set_xticks([])
ax.set_yticks([])
ax.spines['polar'].set_visible(False)

# Set radius for label placement
r_label = 1.5

for i, ch in enumerate(channels):
    angle = angles[i]
    angle_deg = np.degrees(angle)
    
    # Flip the text 180° on the "far side" to avoid upside-down labels
    if 90 < angle_deg < 270:
        rotation = angle_deg + 180
    else:
        rotation = angle_deg

    # Adjust font size via 'fontsize' here
    ax.text(angle, r_label, ch,
            ha='center', va='center',
            rotation=rotation, rotation_mode='anchor',
            fontsize=10,     # <-- Change this to your desired font size
            fontweight='bold')  # Example styling
    
# Adjust subplot parameters to prevent clipping of labels
plt.subplots_adjust(left=0.1, right=0.9, top=0.9, bottom=0.1)

# Save with transparency
plt.savefig("circular_band_labels.png", transparent=True, dpi=300, bbox_inches='tight')
plt.show()
