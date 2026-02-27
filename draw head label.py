import numpy as np
import matplotlib.pyplot as plt

# Example channel list
channels = [
    'C4', 'T8','FC2','FC6','FT10','F4','F8','FP2','FZ','Fp1','F7','F3',
    'FT9','FC5','FC1','T7','C3','TP9','CP5','CP1','P7','P3','Pz','O1',
    'Oz','O2','Cz','P4','P8','CP2','CP6','TP10'
]
num_ch = len(channels)
angles = np.linspace(0, 2*np.pi, num_ch, endpoint=False)

fig = plt.figure(figsize=(6,6))
ax = plt.subplot(111, polar=True)

# Make the figure background transparent
fig.patch.set_facecolor("none")
ax.set_facecolor("none")

# Remove default polar decorations
ax.grid(False)
ax.set_xticks([])
ax.set_yticks([])
ax.spines['polar'].set_visible(False)

# Radius for label placement
r_label = 1.1

def tangential_angle(angle_deg):
    """
    Returns a rotation (in degrees) so text is tangent to the circle,
    with an optional flip to keep text upright/outward.
    """
    # Start with baseline tangential:
    rotation = angle_deg - 90

    # Flip if angle in [90, 270], so text isn't upside-down:
    if  180 <= angle_deg < 360:
        rotation += 180

    # Keep it in [0, 360] just for cleanliness:
    return rotation % 360

for i, ch in enumerate(channels):
    angle_deg = np.degrees(angles[i])
    rot = tangential_angle(angle_deg)
    
    ax.text(
        angles[i], r_label, ch,
        ha='center',       # horizontal alignment
        va='center',       # try 'baseline' if you prefer the baseline on the circle
        rotation=rot,
        rotation_mode='anchor',
        fontsize=14,
        fontweight='bold'
    )

plt.savefig("circular_labels.png", transparent=True, dpi=300)
plt.show()
