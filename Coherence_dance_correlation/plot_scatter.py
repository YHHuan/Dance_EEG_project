# photo_theta_difference = [-0.068, -0.124, -0.010, -0.183, -0.213, 0.004, -0.245, 0.082, -0.081, -0.077, -0.192]
# photo_alpha_difference = [-0.061, -0.121, -0.051, -0.032, -0.240, -0.066, -0.204, 0.026, 0.054, -0.106, -0.187]
# video_alpha_difference = [0.026, -0.172, -0.188, -0.247, -0.151, -0.237, -0.106, 0.051, -0.034, -0.034, -0.307]
# dance_move_order = [4.232804233, 15.87301587, 8.994708995, 18.51851852, 22.75132275, 16.4021164, 25.92592593, 0, 7.671957672, 8.73015873, 26.45502646]
# sense_of_rhythm = [1.851851852, 13.75661376, 10.05291005, 2.645502646, 12.96296296, 7.142857143, 20.10582011, 0.264550265, -3.174603175, 5.82010582, 24.07407407]
# timing = [1.058201058, 10.31746032, 2.36848E-15, -1.587301587, 9.523809524, 8.465608466, 3.439153439, 0.529100529, -4.232804233, -0.264550265, 8.73015873]


# Baseline (remove no.2)
# FC1-F4(7,30)
# Photo_theta  = [0.12783821,	0.24048834,	0.26232806,	0.29042321,	0.34094566,	0.10768013,	0.49765426,	0.057963800,	0.13180685,	0.16417304,	0.52943003]
# Video_theta = [0.15784976,	0.32111397,	0.37472919,	0.39354855,	0.34550270,	0.35050049	,0.51284105	,0.17178245,	0.15521064	,0.27719074	,0.48008305]

# Photo_alpha = [0.14188269,	0.20963702	,0.19364972	,0.23985414	,0.37803313	,0.17194575	,0.61888325	,0.14761701	,0.051193397	,0.18010671	,0.48429871]
# Video_alpha = [0.13188016	,0.27463549	,0.29630560	,0.39391309	,0.31588259	,0.33979887	,0.57696438,	0.079909474	,0.18429533	,0.20343611	,0.46080789]

# T7-CP1(9,12)
# photo_gamma = [0.045136631	,0.052988522	,0.047117066,	0.11787005,	0.044705424,	0.043957654,	0.043451495,	0.12358736,	0.053577423	,0.038151383,	0.052693337]
# Video_gamma = [0.084486447	,0.060524799	,0.045943461	,0.081316710,	0.050869726,	0.055597074,	0.048154484	,0.085049428,	0.074044324,	0.065547526,	0.048441492]

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Example input data (replace with user input)
data1_x = [-0.061, -0.121, -0.051, -0.032, -0.240, -0.066, -0.204, 0.026, 0.054, -0.106, -0.187]
data1_y = [1.058201058, 10.31746032, 2.36848E-15, -1.587301587, 9.523809524, 8.465608466, 3.439153439, 0.529100529, -4.232804233, -0.264550265, 8.73015873]

data2_x = [0.026, -0.172, -0.188, -0.247, -0.151, -0.237, -0.106, 0.051, -0.034, -0.034, -0.307]
data2_y = [1.058201058, 10.31746032, 2.36848E-15, -1.587301587, 9.523809524, 8.465608466, 3.439153439, 0.529100529, -4.232804233, -0.264550265, 8.73015873]

### for difference to be pre - post
data1_x = [-x for x in data1_x]
data2_x = [-x for x in data2_x]

# Function to create a scatter plot with regression lines for two sets of data
def scatter_with_regression(data1_x, data1_y, data2_x, data2_y, label1, label2, title, x_label, y_label, filename):
    plt.figure(figsize=(10, 6))

    # Plot the first data set with a regression line
    sns.regplot(x=data1_x, y=data1_y, color='blue', label=label1, scatter_kws={'s': 50}, line_kws={'linewidth': 2})
    
    # not-significant
    #sns.regplot(x=data1_x, y=data1_y, color='blue', label=label1,
    #           scatter_kws={'s': 50, 'facecolors': 'none', 'edgecolors': 'blue'}, ci=None,
    #           line_kws={'linewidth': 2, 'linestyle': '--'})

    # Plot the second data set with a regression line
    #sns.regplot(x=data2_x, y=data2_y, color='red', label=label2, scatter_kws={'s': 50}, line_kws={'linewidth': 2})

    #not-significant
    sns.regplot(x=data2_x, y=data2_y, color='red', label=label2,
               scatter_kws={'s': 50, 'facecolors': 'none', 'edgecolors': 'red'}, ci=None,
               line_kws={'linewidth': 2, 'linestyle': '--'})

    # Plot the first data set with a regression line
    #sns.regplot(x=data1_x, y=data1_y, color='blue', label=f"{label1} (p={p1}, r={r1})", scatter_kws={'s': 50}, line_kws={'linewidth': 2})

    # Plot the second data set with a regression line
    #sns.regplot(x=data2_x, y=data2_y, color='red', label=f"{label2} (p={p2}, r={r2})", scatter_kws={'s': 50}, line_kws={'linewidth': 2})

    # Set plot labels and title
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.legend()

    # Save the plot as a file
    plt.savefig(filename, dpi=300)

    # Display the plot
    plt.show()

# Call the function with input labels and title
scatter_with_regression(
    data1_x, data1_y, data2_x, data2_y, # FC1-F4, T7-CP1
    label1="Photo(alpha, FC1-F4)", label2="Video (alpha, FC1-F4)",
    title="Correlations between Alpha Coherence (Pre - Post) and time Score (W15-W4)",
    x_label="Coherence(Pre - Post) ", y_label="time (W15-W4) score",
    filename="Correlations Alpha Coherence (Pre - Post) and time (W15-W4).png"
    #p1 = , r1 =
    #p2 = , r2 = 
)