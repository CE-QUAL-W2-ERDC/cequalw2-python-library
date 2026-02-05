import warnings
import os
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib import pyplot as plt
import matplotlib as mpl
import yaml
from typing import List
from collections import OrderedDict
import holoviews as hv
from bokeh.models import HoverTool, DatetimeTickFormatter
warnings.filterwarnings("ignore")

try:
    plt.style.use('seaborn-v0_8')
except OSError:
    pass  # Use default style if seaborn style not available
plt.rcParams['figure.figsize'] = (15, 9)
plt.rcParams['grid.color'] = '#E0E0E0'
plt.rcParams['lines.linewidth'] = 1
plt.rcParams['axes.facecolor'] = '#FBFBFB'
plt.rcParams["axes.edgecolor"] = '#222222'
plt.rcParams["axes.linewidth"] = 0.5
plt.rcParams['xtick.color'] = 'black'
plt.rcParams['ytick.color'] = 'black'
plt.rcParams['figure.subplot.hspace'] = 0.05  # Shrink the horizontal space

# Custom curve colors
# Using mountain and lake names for new color palettes
rainbow = ['#3366CC', '#0099C6', '#109618', '#FCE030', '#FF9900',
           '#DC3912']  # (blue, teal, green, yellow, orange, red)
everest = ['#3366CC', '#DC4020', '#10AA18', '#0099C6', '#FCE030',
           '#FF9900', ]  # (blue, red, green, teal, yellow, orange)

k2 = (
    sns.color_palette('husl', desat=0.8)[4],    # blue
    sns.color_palette('tab10')[3],              # red
    sns.color_palette('deep')[2],               # green
    sns.color_palette('tab10', desat=0.8)[1],   # purple
    sns.color_palette('deep', desat=0.8)[4],    # purple
    sns.color_palette('colorblind')[2],         # sea green
    sns.color_palette('colorblind')[0],         # deep blue
    sns.color_palette('husl')[0]                # light red
)

# Define string formatting constants, which work in string format statements
DEG_C_ALT = '\N{DEGREE SIGN}C'

# Define default line color
DEFAULT_COLOR = '#4488ee'

def get_colors(df: pd.DataFrame, palette: str, min_colors: int = 6) -> List[str]:
    """
    Get a list of colors from Seaborn's color palette.

    :param df: The DataFrame used to determine the number of colors.
    :type df: pd.DataFrame
    :param palette: The name of the color palette to use.
    :type palette: str
    :param min_colors: The minimum number of colors to select. (Default: 6)
    :type min_colors: int, optional

    :return: A list of colors selected from the color palette.
    :rtype: List[str]
    """

    num_colors = min(len(df), min_colors)
    colors = sns.color_palette(palette, num_colors)
    return colors


def simple_plot(series: pd.Series, **kwargs) -> plt.Figure:
    """
    This function creates a simple plot using Matplotlib and Pandas.

    :param series: A Pandas Series object containing the data to be plotted.
    :param **kwargs: Additional keyword arguments to customize the plot.
    :type **kwargs: keyword arguments

    :Keyword Arguments:
       - `title` (str) -- The title of the plot.
       - `ylabel` (str) -- The label for the y-axis.
       - `colors` (List[str]) -- A list of colors for the plot.
       - `figsize` (tuple) -- The figure size as a tuple of width and height.
       - `style` (str) -- The line style for the plot.
       - `palette` (str) -- The color palette to use.

    :returns: A Matplotlib Figure object representing the plot.
    """

    title: str = kwargs.get('title', None)
    ylabel: str = kwargs.get('ylabel', None)
    colors: List[str] = kwargs.get('colors', None)
    figsize: tuple = kwargs.get('figsize', (15, 9))
    style: str = kwargs.get('style', '-')
    palette: str = kwargs.get('palette', 'colorblind')

    fig, axes = plt.subplots(figsize=figsize)

    if not colors:
        colors = sns.color_palette(palette, 6)
        axes.set_prop_cycle("color", colors)

    series.plot(ax=axes, title=title, ylabel=ylabel, style=style)
    axis = plt.gca()
    axis.set_ylabel(ylabel)

    fig.tight_layout()  # This resolves a lot of layout issues
    return fig


def plot(df: pd.DataFrame, **kwargs) -> plt.Figure:
    """
    Plot a DataFrame using matplotlib.

    Args:
        df (pd.DataFrame): The DataFrame to be plotted.
        **kwargs: Additional keyword arguments for customizing the plot.

    Keyword Args:
        fig (plt.Figure): The figure object to use for the plot. If not provided, a new figure will be created.
        ax (plt.Axes): The axes object to use for the plot. If not provided, a new axes will be created.
        legend_values (List[str]): The legend labels for the plot.
        fig_size (tuple): The size of the figure in inches (width, height). Default is (15, 9).
        style (str): The line style of the plot. Default is '-'.
        colors: The colors to use for plotting.

    Returns:
        plt.Figure: The figure object containing the plot.

    """
    # Parse the keyword arguments and set the defaults
    fig = kwargs.get('fig', None)
    ax = kwargs.get('ax', None)
    legend_values: List[str] = kwargs.get('legend_values', None)
    if 'legend_values' in kwargs.keys():
        kwargs.pop('legend_values')
    figsize: tuple = kwargs.get('fig_size', (15, 9))
    style: str = kwargs.get('style', '-')
    colors = kwargs.get('colors', k2)
    ylabel = kwargs.get('ylabel', None)

    # Create the figure and axes
    if fig is None and ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        ax = fig.add_subplot(111)

    # Set the color cycle
    ax.set_prop_cycle("color", colors)

    # Set the keyword arguments for the plot
    kwargs['fig'] = fig
    kwargs['ax'] = ax
    kwargs['style'] = style
    kwargs['ylabel'] = ylabel
    kwargs['legend'] = False
    if 'colors' in kwargs.keys():
        kwargs.pop('colors')

    # Create the plot
    axes = df.plot(**kwargs)

    # Get a list of line objects
    lines = ax.get_lines()

    # Create the legend
    if not legend_values:
        legend_values = df.columns

    # Set the legend below the bottom axis
    num_legend_cols = 8  # Number of columns in the legend
    num_legend_entries = len(df.columns)
    num_legend_rows = (num_legend_entries + num_legend_cols - 1) // num_legend_cols
    # Adjust the height based on the number of rows
    legend_height = -0.025 * num_legend_rows - 0.1
    ax.legend(lines, legend_values, loc='upper center', bbox_to_anchor=(0.5, legend_height), ncol=num_legend_cols,
        fontsize=9)
    ax.set_height = 0.05 * num_legend_rows

    # Set tight layout. This resolves a lot of layout issues.
    fig.tight_layout()

    return fig

def multi_plot(df: pd.DataFrame, **kwargs) -> plt.Figure:
    """
    Plot a DataFrame using matplotlib separating the variables into multiple subplots.

    This function creates a subplot for each column of the provided DataFrame and plots the data using matplotlib.
    It supports various customization options such as specifying the figure and axes objects, figure size, title,
    x-label, y-labels, colors, line style, and color palette.

    Args:
        df (pd.DataFrame): The DataFrame containing the data to be plotted.

    Keyword Args:
        fig (plt.Figure, optional): The figure object to use for the plot. If not provided, a new figure will be created.
        ax (plt.Axes, optional): The axes object to use for the plot. If not provided, a new axes will be created.
        figsize (tuple, optional): The size of the figure in inches (width, height). Default is (15, 30).
        title (str, optional): The title of the plot.
        xlabel (str, optional): The label for the x-axis.
        ylabels (Union[str, List[str]], optional): The labels for the y-axes. If not provided, column names will be used.
        colors (Union[str, List[str]], optional): The colors to use for plotting. If not provided, a color palette will be used.
        style (str, optional): The line style of the plot. Default is '-'.
        palette (str, optional): The color palette to use. Default is 'colorblind'.

    Returns:
        plt.Figure: The figure object containing the subplots.

    Raises:
        None

    Example:
        # Create a DataFrame
        df = pd.DataFrame({'x': [1, 2, 3], 'y': [4, 5, 6], 'z': [7, 8, 9]})

        # Plot the DataFrame
        multi_plot(df, title='Multiple Columns Plot', ylabels=['Y1', 'Y2', 'Y3'])

    """
    # Set defaults
    subplots = True
    sharex = True

    # Parse keyword arguments
    fig = kwargs.get('fig', None)
    ax = kwargs.get('ax', None)
    figsize = kwargs.get('figsize', (15, 30))
    title = kwargs.get('title', None)
    xlabel = kwargs.get('xlabel', None)
    ylabels = kwargs.get('ylabels', None)
    colors = kwargs.get('colors', None)
    style = kwargs.get('style', '-')
    palette = kwargs.get('palette', 'colorblind')

    if fig is None and ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        ax = fig.add_subplot(111)

    # Save room for the plot title
    if title:
        plt.subplots_adjust(top=0.99)

    # Get the colors
    if not colors:
        colors = get_colors(df, palette, min_colors=6)

    # Set the color cycle
    ax.set_prop_cycle("color", colors)

    # Calculate the number subplots
    num_subplots = len(df.columns)

    # Set the keyword arguments for the plot
    pandas_kwargs = {}
    pandas_kwargs['fig'] = fig
    pandas_kwargs['ax'] = ax
    pandas_kwargs['subplots'] = subplots
    pandas_kwargs['sharex'] = sharex
    pandas_kwargs['xlabel'] = xlabel
    pandas_kwargs['figsize'] = figsize
    pandas_kwargs['style'] = style
    pandas_kwargs['legend'] = False

    # Create the plot
    axes = df.plot(**pandas_kwargs)

    # Set the title
    if title:
        ax.set_title(title)

    # Label the y-axes
    if not ylabels:
        ylabels = df.columns

    # Label each sub-plot's y-axis
    for subplot_axis, ylabel in zip(axes, ylabels):
        subplot_axis.set_ylabel(ylabel)

    # Set tight layout. This resolves a lot of layout issues.
    fig.tight_layout()

    return fig


# def plot_dataframe(*args) -> hv.core.overlay.Overlay:
#     """
#     This function creates a plot using Holoviews and Pandas DataFrame.

#     :param *args: Positional arguments required for the function.
#                   The arguments must be provided in the following order:
#         1. df (pd.DataFrame): The DataFrame containing the data to be plotted.
#         2. title (str): The title of the plot.
#         3. legend_values (list): The values for the legend.
#         4. xlabel (str): The label for the x-axis.
#         5. ylabel (str): The label for the y-axis.
#         6. figsize (tuple): The figure size as a tuple of width and height.
#         7. line_style (str): The line style for the plot.
#         8. color_palette (str): The color palette to use.

#     :type *args: variable arguments

#     :raises ValueError: If the number of arguments is not equal to 8.

#     :returns: A Holoviews Overlay object representing the plot.
#     """
#     import holoviews as hv
#     from holoviews import opts

#     # Assign positional arguments to variables
#     if len(args) != 8:
#         raise ValueError(
#             "The following eight arguments are required: df, title, legend_values, xlabel, "
#             "ylabel, figsize, line_style, color_palette")

#     df: pd.DataFrame
#     title: str
#     legend_values: list
#     xlabel: str
#     ylabel: str
#     figsize: tuple
#     line_style: str
#     color_palette: str

#     df, title, legend_values, xlabel, ylabel, figsize, line_style, color_palette = args

#     # Convert the dataframe to a Holoviews Dataset
#     dataset = hv.Dataset(df, kdims=[xlabel], vdims=list(df.columns))

#     # Define the style options
#     style_opts = opts.Curve(line_width=2, line_style=line_style)

#     # Generate the color palette
#     color_palette = hv.plotting.util.process_cmap(color_palette, categorical=True)
#     color_cycle = color_palette[0:len(df.columns)]

#     # Create the plot
#     myplot = dataset.to(hv.Curve, xlabel, list(df.columns), label=legend_values).opts(
#         opts.Curve(color=color_cycle, **style_opts), opts.Overlay(legend_position='right'),
#         opts.Curve(width=figsize[0], height=figsize[1]), title=title, xlabel=xlabel, ylabel=ylabel
#     )

#     return myplot


def plot_all_files(plot_control_yaml: str, model_path: str, year: int, filetype: str = 'png',
                   VERBOSE: bool = False):
    """
    Plot all files specified in the plot control YAML file.

    :param plot_control_yaml: Path to the plot control YAML file.
    :type plot_control_yaml: str
    :param model_path: Path to the model files directory.
    :type model_path: str
    :param year: Start year of the simulation.
    :type year: int
    :param filetype: Filetype for saving the plots (e.g., 'png', 'pdf', 'svg'). Defaults to 'png'.
    :type filetype: str
    :param VERBOSE: Flag indicating verbose output. Defaults to False.
    :type VERBOSE: bool
    """

    # Read the plot control file
    control_df = read_plot_control(plot_control_yaml)

    # Iterate over the data frame, plot each file, and save
    # an image file next to each data file in the model
    for row in control_df.iterrows():
        # Get the plotting parameters
        params = row[1]
        filename = params['Filename']
        columns = params['Columns']
        ylabels = params['Labels']
        plot_type = params['PlotType']

        # Open and read file
        inpath = os.path.join(model_path, filename)
        if VERBOSE:
            print(f'Reading {inpath}')
        df = read(inpath, year, columns)

        # Plot the data
        plots = []
        if plot_type == 'combined':
            ts_plot = plot(df, y_label=ylabels[0], colors=k2)
            ts_plot.plot_type = plot_type
            plots.append(ts_plot)
        elif plot_type == 'subplots':
            # ts_plot = multi_plot(df, ylabels=ylabels, colors=k2)
            ts_plot = multi_plot(df, ylabels=ylabels, palette='tab10')
            ts_plot.plot_type = plot_type
            plots.append(ts_plot)
        elif plot_type == 'separate':
            for i, col in enumerate(df.columns):
                ts_plot = simple_plot(df[col], ylabel=ylabels[i], colors=k2)
                ts_plot.plot_type = plot_type
                ts_plot.variable_name = col
                plots.append(ts_plot)
        else:
            print(f'Plot type not specified for {filename}')

        # Save the figure
        for ts_plot in plots:
            if isinstance(filetype, list):
                for ft in filetype:
                    if ts_plot.plot_type == 'separate':
                        outpath = f'{inpath}_{ts_plot.variable_name}.{ft}'
                        ts_plot.get_figure().savefig(outpath)
                    else:
                        outpath = f'{inpath}.{ft}'
                        ts_plot.get_figure().savefig(outpath)
            if isinstance(filetype, str):
                if ts_plot.plot_type == 'separate':
                    outpath = f'{inpath}_{ts_plot.variable_name}.{filetype}'
                    ts_plot.get_figure().savefig(outpath)
                else:
                    outpath = f'{inpath}_{ts_plot.variable_name}.{filetype}'
                    ts_plot.get_figure().savefig(outpath)

                    
@mpl.rc_context({'axes.labelsize': 3})
def tiny_plot(df, **kwargs):
    """
    Create a tiny plot for generating app icons.

    This function creates a tiny plot using the specified DataFrame and additional keyword arguments.
    The plot is customized to have a small size of 3x3 inches and a font size of 3 points.
    It utilizes the 'w2.plot' function for the actual plotting.

    Parameters:
        df (pandas.DataFrame): The DataFrame containing the data to be plotted.
        **kwargs: Additional keyword arguments to be passed to the 'w2.plot' function.

    Returns:
        None

    Example:
        >>> df = pd.DataFrame(...)
        >>> tiny_plot(df, title='My App Icon')
    """
    kwargs['figsize'] = (3, 3)
    kwargs['fontsize'] = 3
    fig = plot(df, **kwargs)
    return fig

@mpl.rc_context({'axes.labelsize': 3})
def tiny_multi_plot(df, **kwargs):
    """
    Create a tiny multi-plot for generating app icons.

    This function creates a tiny multi-plot using the specified DataFrame and additional keyword arguments.
    The plot is customized to have a small size of 3x3 inches and a font size of 3 points.
    It utilizes the 'w2.multi_plot' function for the actual plotting.

    Parameters:
        df (pandas.DataFrame): The DataFrame containing the data to be plotted.
        **kwargs: Additional keyword arguments to be passed to the 'w2.multi_plot' function.

    Returns:
        None

    Example:
        >>> df = pd.DataFrame(...)
        >>> tiny_multi_plot(df, title='My App Icon')
    """
    kwargs['figsize'] = (3, 3)
    kwargs['fontsize'] = 3
    fig = multi_plot(df, **kwargs)
    return fig


def hv_multi_plot(df: pd.DataFrame, **kwargs):
    """
    Create a multi-plot using Holoviews.

    This function creates a multi-plot using the specified DataFrame and additional keyword arguments.
    """

    import holoviews as hv
    import hvplot.pandas
    import panel as pn
    from holoviews import opts
    hv.extension('bokeh')

    # Parse keyword arguments
    plot_width = kwargs.get('plot_width', 1400)
    plot_height = kwargs.get('plot_height', 600)
    line_color = kwargs.get('line_color', 'blue')
    line_width = kwargs.get('line_width', 1)

    # Convert the dataframe to a Holoviews Dataset
    dataset = hv.Dataset(df, kdims=['Date'])

    # Create a subplot for each column
    subplots = []
    for column in df.columns:
        subplot = dataset.to(hv.Curve, 'index', column).opts(xlabel='Date', ylabel=column).opts(
            opts.Curve(width=plot_width, height=plot_height, line_color=line_color, line_width=line_width,
                tools=['hover'])
        )
        subplots.append(subplot)

    # Combine all subplots into a single column layout
    layout = hv.Layout(subplots).cols(1)

    # Create a tab with the Holoviews plot
    tab = pn.panel(layout, title='Water Quality Time Series')

    # Create a Panel with the tab
    panel = pn.Tabs(('Water Quality', tab))

    # Show the Panel
    panel.show()


# def hv_plot(df: pd.DataFrame, colors=None, plot_width=1400, plot_height=600, legend_position='bottom',
#     legend_offset=(0, -1)):
#     """
#     Plots multiple time series curves with customizable options using holoviews.
# 
#     Parameters:
#     - df (pandas DataFrame): A single DataFrame containing multiple columns of time series data.
#     - colors (list): A list of colors to be applied to each curve. If not provided, default colors will be used.
# 
#     Returns:
#     - holoviews.core.overlay.NdOverlay: The HoloViews NdOverlay object containing the plotted curves.
#     """
#     import holoviews as hv
#     from holoviews import opts
#     hv.extension('bokeh')
# 
#     curves = []
# 
#     # Generate default colors if not provided
#     if not colors:
#         colors = hv.plotting.util.generate_palette(len(df.columns) - 1)
# 
#     # # Convert the 'Date' column to datetime type
#     # df['Date'] = pd.to_datetime(df['Date'])
# 
#     for i, column in enumerate(df.columns):
#         # Create a HoloViews Curve plot for each column
#         curve = hv.Curve(df, kdims=['Date'], vdims=[column]).opts(
#             opts.Curve(width=plot_width, height=plot_height, line_color=colors[i], line_width=1, tools=['hover'])
#         )
# 
#         curves.append(curve)
# 
#     # Overlay curves using an NdOverlay
#     overlay = hv.NdOverlay({column: curve for column, curve in zip(df.columns, curves)}).opts(tools=['hover'])
#     overlay.opts(legend_position=legend_position, legend_offset=legend_offset)
# 
#     # Display the plot
#     return overlay

def color_cycle(colors: List[str], num_colors: int):
    """Cycle through a list of colors"""
    for i in range(num_colors):
        yield colors[i % len(colors)]

def hv_plot(df: pd.DataFrame, width=1200, height=600, bgcolor='lightgray', line_color='blue',
    fontsize={'xlabel': 11, 'ylabel': 11, 'xticks': 10, 'yticks': 10}):

    # Create a HoloViews Curve element for each data column
    curves = OrderedDict()
    tooltips = OrderedDict()

    # Specify format for the date axis

    for column in df.columns:
        # Create a HoloViews Curve element for each data column
        curve = hv.Curve(df, 'Date', column).opts(
            width=width,
            height=height,
            # bgcolor='black',
            line_color='dodgerblue',
            fontsize=fontsize
        )

        date_axis_formatter = DatetimeTickFormatter(
            minutes="%H:%M",
            hours="%H:%M",
            days="%d %b %Y",
            months="%d %b %Y",
            years="%d %b %Y"
        )

        curve.opts(
            show_grid=True,
            show_legend=True,
            xformatter=date_axis_formatter
        )

        # Create a HoverTool to display tooltips. Show the values of the Date column and the selected column
        hover_tool = HoverTool(
            tooltips=[('Date', '@Date{%d %b %Y %H:%M}'), (column, '$y')], formatters={"@Date": "datetime"}
        )

        # Add the curve and hover tool to the dictionaries
        curves[column] = curve
        tooltips[column] = hover_tool

    return curves, tooltips


# =============================================================================
# Statistical Comparison Plots
# =============================================================================

def scatter_comparison(observed, modeled, **kwargs) -> plt.Figure:
    """
    Create a scatter plot comparing observed vs. modeled values.

    This plot places observed values on the x-axis and modeled values on the
    y-axis. A 1:1 reference line shows perfect agreement. Points above the
    line indicate over-prediction; points below indicate under-prediction.

    Args:
        observed: Reference/observed values (array-like or pd.Series)
        modeled: Model predictions (array-like or pd.Series)
        **kwargs: Additional customization options

    Keyword Args:
        figsize (tuple): Figure size in inches. Default (8, 8).
        title (str): Plot title.
        xlabel (str): X-axis label. Default "Observed".
        ylabel (str): Y-axis label. Default "Modeled".
        show_metrics (bool): Annotate with R², RMSE, NSE. Default True.
        show_regression (bool): Show regression line. Default False.
        alpha (float): Point transparency. Default 0.6.
        color (str): Point color. Default '#4488ee'.
        marker (str): Marker style. Default 'o'.
        markersize (float): Marker size. Default 30.

    Returns:
        plt.Figure: Matplotlib figure with scatter plot and 1:1 line.

    Example:
        >>> fig = scatter_comparison(observed_temp, modeled_temp,
        ...                          title='Temperature Validation')
    """
    from . import w2_statistics

    # Handle Series with different indices (e.g., sparse observed data)
    if isinstance(observed, pd.Series) and isinstance(modeled, pd.Series):
        # Use merge_asof for nearest-neighbor matching (handles duplicates)
        obs_df = observed.dropna().reset_index()
        obs_df.columns = ['Date', 'obs']
        mod_df = modeled.dropna().reset_index()
        mod_df.columns = ['Date', 'mod']

        # Sort by date for merge_asof
        obs_df = obs_df.sort_values('Date')
        mod_df = mod_df.sort_values('Date')

        # Merge on nearest timestamp
        aligned = pd.merge_asof(obs_df, mod_df, on='Date', direction='nearest')
        aligned = aligned.dropna()
        obs = aligned['obs'].values
        mod = aligned['mod'].values
    else:
        # Convert to numpy arrays
        obs = np.asarray(observed, dtype=np.float64)
        mod = np.asarray(modeled, dtype=np.float64)
        # Filter NaN values
        mask = ~(np.isnan(obs) | np.isnan(mod))
        obs = obs[mask]
        mod = mod[mask]

    # Parse kwargs
    figsize = kwargs.get('figsize', (8, 8))
    title = kwargs.get('title', None)
    xlabel = kwargs.get('xlabel', 'Observed')
    ylabel = kwargs.get('ylabel', 'Modeled')
    show_metrics = kwargs.get('show_metrics', True)
    show_regression = kwargs.get('show_regression', False)
    alpha = kwargs.get('alpha', 0.6)
    color = kwargs.get('color', '#4488ee')
    marker = kwargs.get('marker', 'o')
    markersize = kwargs.get('markersize', 30)

    # Create figure
    fig, ax = plt.subplots(figsize=figsize)

    # Scatter plot
    ax.scatter(obs, mod, c=color, alpha=alpha, marker=marker, s=markersize, edgecolors='white', linewidths=0.5)

    # 1:1 reference line
    min_val = min(obs.min(), mod.min())
    max_val = max(obs.max(), mod.max())
    margin = (max_val - min_val) * 0.05
    line_range = [min_val - margin, max_val + margin]
    ax.plot(line_range, line_range, 'k--', linewidth=1, alpha=0.7, label='1:1 Line')

    # Optional regression line
    if show_regression and len(obs) > 1:
        slope, intercept = np.polyfit(obs, mod, 1)
        regression_line = slope * np.array(line_range) + intercept
        ax.plot(line_range, regression_line, 'r-', linewidth=1.5, alpha=0.8,
                label=f'y = {slope:.3f}x + {intercept:.3f}')
        ax.legend(loc='upper left')

    # Equal axis scaling
    ax.set_xlim(line_range)
    ax.set_ylim(line_range)
    ax.set_aspect('equal', adjustable='box')

    # Labels
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)

    # Metrics annotation
    if show_metrics:
        metrics = w2_statistics.compare(obs, mod)
        metrics_text = (
            f"n = {metrics.n_samples}\n"
            f"R² = {metrics.r_squared:.3f}\n"
            f"RMSE = {metrics.rmse:.3f}\n"
            f"NSE = {metrics.nse:.3f}"
        )
        ax.text(0.05, 0.95, metrics_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_comparison(observed: pd.Series, modeled: pd.Series, **kwargs) -> plt.Figure:
    """
    Overlay observed and modeled time series with statistical metrics.

    Creates a time series plot showing both observed data (typically as markers)
    and modeled data (typically as a line), with statistical metrics annotated.

    Args:
        observed: Observed time series with DatetimeIndex
        modeled: Modeled time series with DatetimeIndex
        **kwargs: Additional customization options

    Keyword Args:
        figsize (tuple): Figure size in inches. Default (12, 5).
        title (str): Plot title.
        ylabel (str): Y-axis label.
        show_metrics (bool): Annotate with metrics. Default True.
        observed_label (str): Legend label for observed. Default "Observed".
        modeled_label (str): Legend label for modeled. Default "Modeled".
        observed_color (str): Color for observed data. Default '#e74c3c'.
        modeled_color (str): Color for modeled data. Default '#3498db'.
        observed_marker (str): Marker for observed. Default 'o'.
        observed_markersize (float): Marker size for observed. Default 4.
        modeled_linewidth (float): Line width for modeled. Default 1.5.

    Returns:
        plt.Figure: Matplotlib figure with overlaid time series.

    Example:
        >>> fig = plot_comparison(observed_temp, modeled_temp,
        ...                       title='Temperature Comparison',
        ...                       ylabel='Temperature (°C)')
    """
    from . import w2_statistics

    # Align series on common index
    obs = observed.dropna()
    mod = modeled.dropna()

    # Parse kwargs
    figsize = kwargs.get('figsize', (12, 5))
    title = kwargs.get('title', None)
    ylabel = kwargs.get('ylabel', None)
    show_metrics = kwargs.get('show_metrics', True)
    observed_label = kwargs.get('observed_label', 'Observed')
    modeled_label = kwargs.get('modeled_label', 'Modeled')
    observed_color = kwargs.get('observed_color', '#e74c3c')
    modeled_color = kwargs.get('modeled_color', '#3498db')
    observed_marker = kwargs.get('observed_marker', 'o')
    observed_markersize = kwargs.get('observed_markersize', 4)
    modeled_linewidth = kwargs.get('modeled_linewidth', 1.5)

    # Create figure
    fig, ax = plt.subplots(figsize=figsize)

    # Plot modeled as line (first, so observed points are on top)
    ax.plot(mod.index, mod.values, color=modeled_color, linewidth=modeled_linewidth,
            label=modeled_label, zorder=1)

    # Plot observed as markers
    ax.scatter(obs.index, obs.values, color=observed_color, marker=observed_marker,
               s=observed_markersize**2, label=observed_label, zorder=2, edgecolors='white', linewidths=0.3)

    # Labels
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)

    ax.legend(loc='upper right')

    # Metrics annotation
    if show_metrics:
        # Align data for metrics calculation using merge_asof
        obs_df = obs.reset_index()
        obs_df.columns = ['Date', 'obs']
        mod_df = mod.reset_index()
        mod_df.columns = ['Date', 'mod']
        obs_df = obs_df.sort_values('Date')
        mod_df = mod_df.sort_values('Date')
        aligned = pd.merge_asof(obs_df, mod_df, on='Date', direction='nearest').dropna()

        if len(aligned) > 0:
            metrics = w2_statistics.compare(aligned['obs'].values, aligned['mod'].values)
            metrics_text = (
                f"RMSE = {metrics.rmse:.3f}\n"
                f"NSE = {metrics.nse:.3f}\n"
                f"PBIAS = {metrics.pbias:.1f}%\n"
                f"R² = {metrics.r_squared:.3f}"
            )
            ax.text(0.02, 0.98, metrics_text, transform=ax.transAxes, fontsize=9,
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig


def residual_plot(observed, modeled, **kwargs) -> plt.Figure:
    """
    Create a residual analysis plot (modeled - observed).

    Residual plots help identify systematic biases or patterns in model errors.
    Random scatter around zero indicates no systematic bias. Trends or patterns
    suggest time-varying model performance issues.

    Args:
        observed: Reference/observed values (array-like or pd.Series)
        modeled: Model predictions (array-like or pd.Series)
        **kwargs: Additional customization options

    Keyword Args:
        figsize (tuple): Figure size. Default (12, 4) or (12, 5) with histogram.
        title (str): Plot title.
        ylabel (str): Y-axis label. Default "Residual (Modeled - Observed)".
        show_zero_line (bool): Show zero reference line. Default True.
        show_histogram (bool): Show side histogram. Default True.
        color (str): Point color. Default '#4488ee'.
        alpha (float): Point transparency. Default 0.6.

    Returns:
        plt.Figure: Matplotlib figure with residual scatter and optional histogram.

    Example:
        >>> fig = residual_plot(observed_temp, modeled_temp,
        ...                     title='Temperature Residuals')
    """
    # Handle Series with index
    if isinstance(observed, pd.Series) and isinstance(modeled, pd.Series):
        # Use merge_asof for nearest-neighbor matching (handles duplicates and sparse data)
        obs_df = observed.dropna().reset_index()
        obs_df.columns = ['Date', 'obs']
        mod_df = modeled.dropna().reset_index()
        mod_df.columns = ['Date', 'mod']

        # Sort by date for merge_asof
        obs_df = obs_df.sort_values('Date')
        mod_df = mod_df.sort_values('Date')

        # Merge on nearest timestamp
        aligned = pd.merge_asof(obs_df, mod_df, on='Date', direction='nearest')
        aligned = aligned.dropna()
        obs_vals = aligned['obs'].values
        mod_vals = aligned['mod'].values
        x_vals = aligned['Date'].values
        has_datetime_index = True
    else:
        obs_vals = np.asarray(observed, dtype=np.float64)
        mod_vals = np.asarray(modeled, dtype=np.float64)
        # Filter NaN for non-series data
        mask = ~(np.isnan(obs_vals) | np.isnan(mod_vals))
        obs_vals = obs_vals[mask]
        mod_vals = mod_vals[mask]
        x_vals = np.arange(len(obs_vals))
        has_datetime_index = False

    # Calculate residuals
    residuals = mod_vals - obs_vals

    # Parse kwargs
    show_histogram = kwargs.get('show_histogram', True)
    figsize = kwargs.get('figsize', (12, 5) if show_histogram else (12, 4))
    title = kwargs.get('title', None)
    ylabel = kwargs.get('ylabel', 'Residual (Modeled - Observed)')
    show_zero_line = kwargs.get('show_zero_line', True)
    color = kwargs.get('color', '#4488ee')
    alpha = kwargs.get('alpha', 0.6)

    # Create figure
    if show_histogram:
        fig, (ax_main, ax_hist) = plt.subplots(1, 2, figsize=figsize,
                                                gridspec_kw={'width_ratios': [4, 1]})
    else:
        fig, ax_main = plt.subplots(figsize=figsize)
        ax_hist = None

    # Scatter plot of residuals
    ax_main.scatter(x_vals, residuals, c=color, alpha=alpha, s=20, edgecolors='white', linewidths=0.3)

    # Zero reference line
    if show_zero_line:
        ax_main.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.7)

    # Mean and std lines
    mean_res = np.mean(residuals)
    std_res = np.std(residuals)
    ax_main.axhline(y=mean_res, color='red', linestyle='-', linewidth=1, alpha=0.5, label=f'Mean = {mean_res:.3f}')
    ax_main.axhline(y=mean_res + std_res, color='red', linestyle=':', linewidth=1, alpha=0.5)
    ax_main.axhline(y=mean_res - std_res, color='red', linestyle=':', linewidth=1, alpha=0.5)

    ax_main.set_ylabel(ylabel)
    if title:
        ax_main.set_title(title)
    ax_main.grid(True, alpha=0.3)
    ax_main.legend(loc='upper right', fontsize=8)

    if has_datetime_index:
        fig.autofmt_xdate()

    # Histogram
    if show_histogram and ax_hist is not None:
        ax_hist.hist(residuals, bins=30, orientation='horizontal', color=color, alpha=0.7, edgecolor='white')
        ax_hist.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.7)
        ax_hist.axhline(y=mean_res, color='red', linestyle='-', linewidth=1, alpha=0.5)
        ax_hist.set_xlabel('Count')
        ax_hist.set_ylim(ax_main.get_ylim())
        ax_hist.yaxis.set_visible(False)

    fig.tight_layout()
    return fig


def comparison_dashboard(observed: pd.Series, modeled: pd.Series, **kwargs) -> plt.Figure:
    """
    Create a 4-panel comparison dashboard for model validation.

    This dashboard provides a comprehensive view of model performance with:
    1. Time series overlay (top left)
    2. Scatter plot with 1:1 line (top right)
    3. Residual plot (bottom left)
    4. Metrics summary table (bottom right)

    Args:
        observed: Observed time series with DatetimeIndex
        modeled: Modeled time series with DatetimeIndex
        **kwargs: Additional customization options

    Keyword Args:
        figsize (tuple): Figure size. Default (14, 10).
        title (str): Overall figure title.
        ylabel (str): Y-axis label for time series plots.
        observed_label (str): Legend label for observed. Default "Observed".
        modeled_label (str): Legend label for modeled. Default "Modeled".

    Returns:
        plt.Figure: Matplotlib figure with 2x2 dashboard layout.

    Example:
        >>> fig = comparison_dashboard(observed_temp, modeled_temp,
        ...                            title='Temperature Model Validation')
        >>> fig.savefig('validation_report.png', dpi=150)
    """
    from . import w2_statistics

    # Keep original series for full time series plot
    obs = observed.dropna()
    mod = modeled.dropna()

    # Align data for metrics calculation using merge_asof (handles duplicates)
    obs_df = obs.reset_index()
    obs_df.columns = ['Date', 'obs']
    mod_df = mod.reset_index()
    mod_df.columns = ['Date', 'mod']
    obs_df = obs_df.sort_values('Date')
    mod_df = mod_df.sort_values('Date')
    aligned = pd.merge_asof(obs_df, mod_df, on='Date', direction='nearest').dropna()
    obs_clean = aligned['obs'].values
    mod_clean = aligned['mod'].values

    # Parse kwargs
    figsize = kwargs.get('figsize', (14, 10))
    title = kwargs.get('title', 'Model Validation Dashboard')
    ylabel = kwargs.get('ylabel', 'Value')
    observed_label = kwargs.get('observed_label', 'Observed')
    modeled_label = kwargs.get('modeled_label', 'Modeled')

    # Create figure with GridSpec
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.25)

    # Panel 1: Time Series (top left) - show FULL model output with sparse observed
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(mod.index, mod.values, color='#3498db', linewidth=1.5,
             label=modeled_label, zorder=1)
    ax1.scatter(obs.index, obs.values, color='#e74c3c', marker='o',
                s=20, label=observed_label, zorder=2, edgecolors='white', linewidths=0.3)
    ax1.set_ylabel(ylabel)
    ax1.set_title('Time Series Comparison')
    ax1.legend(loc='upper right', fontsize=8)
    ax1.grid(True, alpha=0.3)
    for label in ax1.get_xticklabels():
        label.set_rotation(30)
        label.set_ha('right')

    # Panel 2: Scatter Plot (top right) - aligned data only
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.scatter(obs_clean, mod_clean, c='#4488ee', alpha=0.6, s=30, edgecolors='white', linewidths=0.5)
    min_val = min(obs_clean.min(), mod_clean.min())
    max_val = max(obs_clean.max(), mod_clean.max())
    margin = (max_val - min_val) * 0.05
    line_range = [min_val - margin, max_val + margin]
    ax2.plot(line_range, line_range, 'k--', linewidth=1, alpha=0.7)
    ax2.set_xlim(line_range)
    ax2.set_ylim(line_range)
    ax2.set_aspect('equal', adjustable='box')
    ax2.set_xlabel(observed_label)
    ax2.set_ylabel(modeled_label)
    ax2.set_title('Scatter Comparison')
    ax2.grid(True, alpha=0.3)

    # Panel 3: Residuals (bottom left) - at observed timestamps
    ax3 = fig.add_subplot(gs[1, 0])
    residuals = mod_clean - obs_clean
    ax3.scatter(aligned.index, residuals, c='#4488ee', alpha=0.6, s=20, edgecolors='white', linewidths=0.3)
    ax3.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.7)
    mean_res = np.mean(residuals)
    ax3.axhline(y=mean_res, color='red', linestyle='-', linewidth=1, alpha=0.5, label=f'Mean = {mean_res:.3f}')
    ax3.set_ylabel('Residual')
    ax3.set_title('Residual Analysis')
    ax3.legend(loc='upper right', fontsize=8)
    ax3.grid(True, alpha=0.3)
    for label in ax3.get_xticklabels():
        label.set_rotation(30)
        label.set_ha('right')

    # Panel 4: Metrics Table (bottom right)
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.axis('off')

    # Calculate metrics
    metrics = w2_statistics.compare(obs_clean, mod_clean)

    # Create metrics table
    table_data = [
        ['Metric', 'Value', 'Interpretation'],
        ['n', f'{metrics.n_samples}', 'Sample size'],
        ['RMSE', f'{metrics.rmse:.4f}', 'Lower is better'],
        ['MAE', f'{metrics.mae:.4f}', 'Lower is better'],
        ['NSE', f'{metrics.nse:.4f}', '1.0 = perfect'],
        ['R²', f'{metrics.r_squared:.4f}', '1.0 = perfect'],
        ['PBIAS', f'{metrics.pbias:.2f}%', '0% = no bias'],
        ['KGE', f'{metrics.kge:.4f}' if metrics.kge else 'N/A', '1.0 = perfect'],
    ]

    table = ax4.table(cellText=table_data[1:], colLabels=table_data[0],
                      loc='center', cellLoc='center',
                      colWidths=[0.25, 0.3, 0.45])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.5)

    # Style header row
    for j in range(3):
        table[(0, j)].set_facecolor('#4488ee')
        table[(0, j)].set_text_props(color='white', weight='bold')

    ax4.set_title('Statistical Metrics', pad=20)

    # Overall title
    fig.suptitle(title, fontsize=14, fontweight='bold', y=0.98)

    fig.tight_layout(rect=[0, 0, 1, 0.96])
    return fig