'''import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap

# ── 1.  Define the custom colormap  ────────────────────────────────────────────
#   • position 0.0 (−1) → green
#   • position 0.5 ( 0) → light-gray
#   • position 1.0 ( 1) → orange
cmap = LinearSegmentedColormap.from_list(
    'green→gray→orange',
    [(0.00, '#2ca02c'),   # green
     (0.50, '#d3d3d3'),   # light-gray
     (1.00, '#ff7f0e')],  # orange
    N=256
)

# Optional: set NaN cells to light-gray as well
cmap.set_bad('#d3d3d3')

# ── 2.  Create a standalone vertical color-bar ────────────────────────────────
fig, ax = plt.subplots(figsize=(1, 23))      # height > width ⇒ vertical bar
norm = mpl.colors.Normalize(vmin=-1, vmax=1)

cb = mpl.colorbar.ColorbarBase(
    ax,
    cmap=cmap,
    norm=norm,
    orientation='vertical'
)

cb.set_label('Correlation')                 # axis title (edit as needed)
cb.set_ticks([-1, -0.5, 0, 0.5, 1])         # tick positions
cb.set_ticklabels(['-1', '-0.5', '0', '0.5', '1'])

plt.show()

'''
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap

# ── channel dictionary you supplied (+ a matching green channel) ──────────────
cdict = {
    'red':  ((0.0, 0.1, 0.1),  (0.5, 0.9, 0.9),  (1.0, 1.0, 1.0)),
    'green':((0.0, 0.1, 0.1),  (0.5, 0.9, 0.9),  (1.0, 0.1, 0.1)),
    'blue': ((0.0, 1.0, 1.0),  (0.5, 0.9, 0.9),  (1.0, 0.1, 0.1))
}

# build the colormap
cmap = LinearSegmentedColormap('custom_rb', segmentdata=cdict, N=256)
cmap.set_bad('#ffffff')          # NaNs → white (optional)

# ── draw a stand-alone vertical colour-bar over −1 … 1 ───────────────────────
fig, ax = plt.subplots(figsize=(2, 6))
norm = mpl.colors.Normalize(vmin=-1, vmax=1)

cb = mpl.colorbar.ColorbarBase(
    ax,
    cmap=cmap,
    norm=norm,
    orientation='vertical'
)

cb.set_label('Correlation')
cb.set_ticks([-1, -0.5, 0, 0.5, 1])
cb.set_ticklabels(['-1', '-0.5', '0', '0.5', '1'])

plt.tight_layout()
plt.show()
