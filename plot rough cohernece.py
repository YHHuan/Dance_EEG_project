'''
import networkx as nx
import matplotlib.pyplot as plt

# Fixed coordinates so each graph looks the same:
#  F at top, T on right, P on left, O at bottom
pos = {
    "F": (0, 1),
    "T": (1, 0),
    "P": (-1, 0),
    "O": (0, -1),
}

# Edge data (Node1, Node2, Count)
photo_edges = [
    ("F","P",5), ("F","O",0), ("F","T",4),
    ("P","T",3), ("P","O",3), ("O","T",3)
]
video_edges = [
    ("F","P",7), ("F","O",0), ("F","T",13),
    ("P","T",9), ("P","O",2), ("O","T",0)
]
resting_edges = [
    ("F","P",1), ("F","O",2), ("F","T",6),
    ("P","T",5), ("P","O",0), ("O","T",1)
]

# Put them all in one iterable so we can loop through easily
conditions = [
    ("Photo", photo_edges),
    ("Video", video_edges),
    ("Resting", resting_edges),
]

# Make a 1 row x 3 columns figure (one subplot per condition)
fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)

# Scale factor for edge thickness
scale_factor = 0.3

for ax, (cond_title, edges) in zip(axes, conditions):
    # Create a new, empty Graph
    G = nx.Graph()
    
    # Add edges only if count > 0 (so zero won't draw anything)
    for (node1, node2, count) in edges:
        if count > 0:
            G.add_edge(node1, node2, weight=count)
    
    # Draw the nodes and labels separately to customize
    nx.draw_networkx_nodes(G, pos=pos, ax=ax, node_size=2000)
    nx.draw_networkx_labels(G, pos=pos, ax=ax, font_size=12)
    
    # Create a list of widths for each edge, scaled by 'scale_factor'
    widths = [scale_factor * G[u][v]['weight'] for u,v in G.edges()]
    # Draw edges with these widths
    nx.draw_networkx_edges(G, pos=pos, ax=ax, width=widths)
    
    # Draw edge labels (the 'weight' attribute is our count)
    edge_labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, pos=pos, edge_labels=edge_labels, ax=ax, font_size=12)
    
    # Title the subplot with the condition name
    ax.set_title(cond_title, fontsize=14)
    # Hide axis ticks for a cleaner look
    ax.set_axis_off()

plt.tight_layout()
plt.show()

'''

import networkx as nx
import matplotlib.pyplot as plt
import numpy as np

def arc_points_offset(p1, p2, rad=0.5, n=50):
    """
    Generate an arc (as an n x 2 array of points) from p1 to p2 with a parabolic offset.
    
    Parameters:
      - p1, p2: Endpoints as (x, y) tuples.
      - rad: Controls the curvature.
             A positive value bows the arc to one side; a negative value bows it to the other.
      - n: Number of points in the arc.
      
    Returns:
      - An n x 2 NumPy array with the arc coordinates.
    """
    p1 = np.array(p1)
    p2 = np.array(p2)
    d = p2 - p1
    length = np.linalg.norm(d)
    if length == 0:
        return np.array([p1])
    
    # Unit vector perpendicular to p1->p2
    perp = np.array([-d[1], d[0]]) / length

    # Parametric positions along the chord from p1 to p2
    ts = np.linspace(0, 1, n)
    arc = []
    for t in ts:
        # Parabolic offset: zero at t=0 and t=1, maximal at t=0.5.
        offset = rad * (4 * t * (1 - t))
        point = p1 + t * d + offset * perp
        arc.append(point)
    return np.array(arc)

# Define fixed positions for nodes
pos = {
    "F": (0, 1),
    "T": (1, 0),
    "P": (-1, 0),
    "O": (0, -1)
}

##############################################
# Data definitions for three conditions.
# Each condition provides two lists:
#  - Post > Pre (red channel)
#  - Post < Pre (blue channel)
#
# Each tuple is (node1, node2, count). A count of 0 is skipped.
##############################################

# Photo condition
photo_post_greater = [
    ("F", "P", 0), ("F", "O", 0), ("F", "T", 1),
    ("P", "T", 1), ("P", "O", 0), ("O", "T", 0)
]
photo_post_less = [
    ("F", "P", 5), ("F", "O", 0), ("F", "T", 3),
    ("P", "T", 2), ("P", "O", 3), ("O", "T", 3)
]

# Video condition
video_post_greater = [
    ("F", "P", 4), ("F", "O", 0), ("F", "T", 9),
    ("P", "T", 7), ("P", "O", 2), ("O", "T", 0)
]
video_post_less = [
    ("F", "P", 3), ("F", "O", 0), ("F", "T", 4),
    ("P", "T", 2), ("P", "O", 0), ("O", "T", 0)
]

# Resting condition
resting_post_greater = [
    ("F", "P", 0), ("F", "O", 0), ("F", "T", 5),
    ("P", "T", 3), ("P", "O", 0), ("O", "T", 0)
]
resting_post_less = [
    ("F", "P", 1), ("F", "O", 2), ("F", "T", 1),
    ("P", "T", 2), ("P", "O", 0), ("O", "T", 1)
]

conditions = [
    ("Photo", photo_post_greater, photo_post_less),
    ("Video", video_post_greater, video_post_less),
    ("Resting", resting_post_greater, resting_post_less)
]

##############################################
# Plotting: Draw two parallel arcs with node labels.
##############################################

fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)

# Scale factor for line widths (so thickness reflects count)
scale_factor = 1.0

# Curvature for red and blue arcs (opposite signs yield parallel curves)
rad_red = 0.5
rad_blue = -0.5

for ax, (cond_title, red_data, blue_data) in zip(axes, conditions):
    
    # Create a small graph with nodes F, T, P, O to label the starting points.
    G_nodes = nx.Graph()
    G_nodes.add_nodes_from(pos.keys())
    nx.draw_networkx_nodes(G_nodes, pos=pos, ax=ax, node_size=2000)
    nx.draw_networkx_labels(G_nodes, pos=pos, ax=ax, font_size=12)
    
    # Combine channels keyed by an unordered pair of nodes.
    edges = {}
    for (u, v, cnt) in red_data:
        if cnt > 0:
            key = frozenset((u, v))
            edges.setdefault(key, {})['red'] = cnt
            edges[key]['nodes'] = (u, v)
    for (u, v, cnt) in blue_data:
        if cnt > 0:
            key = frozenset((u, v))
            edges.setdefault(key, {})['blue'] = cnt
            edges[key]['nodes'] = (u, v)
    
    # Draw each edge.
    for key, info in edges.items():
        u, v = info['nodes']
        p1 = pos[u]
        p2 = pos[v]
        
        red_count = info.get('red', 0)
        blue_count = info.get('blue', 0)
        
        if red_count > 0:
            red_arc = arc_points_offset(p1, p2, rad=rad_red, n=60)
        if blue_count > 0:
            blue_arc = arc_points_offset(p1, p2, rad=rad_blue, n=60)
        
        if red_count > 0 and blue_count > 0:
            # Both channels exist: draw two parallel curves.
            ax.plot(red_arc[:, 0], red_arc[:, 1],
                    color='red',
                    linewidth=scale_factor * red_count)
            ax.plot(blue_arc[:, 0], blue_arc[:, 1],
                    color='blue',
                    linewidth=scale_factor * blue_count)
            # Place labels at the midpoint of each arc.
            red_mid = red_arc[len(red_arc) // 2]
            blue_mid = blue_arc[len(blue_arc) // 2]
            ax.text(red_mid[0], red_mid[1], str(red_count),
                    color='black', fontsize=10,
                    ha='center', va='center')
            ax.text(blue_mid[0], blue_mid[1], str(blue_count),
                    color='black', fontsize=10,
                    ha='center', va='center')
        elif red_count > 0:
            # Only red channel exists.
            ax.plot(red_arc[:, 0], red_arc[:, 1],
                    color='red',
                    linewidth=scale_factor * red_count)
            red_mid = red_arc[len(red_arc) // 2]
            ax.text(red_mid[0], red_mid[1], str(red_count),
                    color='black', fontsize=10,
                    ha='center', va='center')
        elif blue_count > 0:
            # Only blue channel exists.
            ax.plot(blue_arc[:, 0], blue_arc[:, 1],
                    color='blue',
                    linewidth=scale_factor * blue_count)
            blue_mid = blue_arc[len(blue_arc) // 2]
            ax.text(blue_mid[0], blue_mid[1], str(blue_count),
                    color='black', fontsize=10,
                    ha='center', va='center')
    
    ax.set_title(cond_title, fontsize=16)
    ax.set_axis_off()

plt.tight_layout()
plt.show()
