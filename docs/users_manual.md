# CE-QUAL-W2 Python Tools User's Manual

**Version 1.0**

Todd E. Steissberg, PhD, PE
Research Environmental Engineer
Lead, Environmental Modeling Team
Water Quality and Contaminant Modeling Branch
Environmental Laboratory
U.S. Army Engineer Research and Development Center
3909 Halls Ferry Road
Vicksburg MS 39180-6199

---

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Reading Data](#reading-data)
5. [Date/Time Handling](#datetime-handling)
6. [Visualization](#visualization)
7. [Statistical Analysis](#statistical-analysis)
8. [Model Validation Plots](#model-validation-plots)
9. [Report Generation](#report-generation)
10. [Exporting Data](#exporting-data)
11. [ClearView Application](#clearview-application)
12. [API Reference](#api-reference)

---

## Introduction

### About CE-QUAL-W2

CE-QUAL-W2 is a two-dimensional (longitudinal/vertical), laterally averaged, hydrodynamic and water quality model developed by the U.S. Army Corps of Engineers. It is one of the most widely used models for simulating water quality in stratified water bodies such as lakes, reservoirs, estuaries, and rivers. The model simulates water surface elevations, velocities, temperatures, and a comprehensive suite of water quality constituents including nutrients, algae, dissolved oxygen, and organic matter.

### The Challenge of Working with CE-QUAL-W2 Data

While CE-QUAL-W2 is a powerful modeling tool, working with its input and output files presents several challenges:

1. **Unique Time Format**: CE-QUAL-W2 uses day-of-year (Julian day) format rather than standard date/time formats. A value like `45.5` represents noon on February 14th, which is not immediately intuitive.

2. **Fixed-Width File Format**: Many CE-QUAL-W2 files use a legacy fixed-width format with 8-character columns, requiring specialized parsing routines.

3. **Large Output Files**: Time Series Results (TSR) files can contain 50+ variables with thousands of time steps, making manual analysis impractical.

4. **Visualization Needs**: Modelers need to quickly visualize results, compare scenarios, and create publication-quality figures.

5. **Model Calibration**: Comparing modeled results to observed data requires calculating standard performance metrics.

### How This Library Helps

The CE-QUAL-W2 Python Tools library addresses these challenges by providing:

- **Seamless Data Import**: Read CE-QUAL-W2 files directly into pandas DataFrames with automatic format detection and date/time conversion.

- **Intuitive Visualization**: Create professional plots with minimal code, from simple time series to complex multi-panel dashboards.

- **Statistical Analysis**: Calculate industry-standard model performance metrics (NSE, RMSE, KGE, etc.) with a single function call.

- **Interactive Exploration**: Use HoloViews-based interactive plots to pan, zoom, and explore your data.

- **Data Export**: Export processed data back to CE-QUAL-W2 compatible formats or modern formats like HDF5.

By bridging the gap between CE-QUAL-W2's native file formats and Python's data science ecosystem, this library enables modelers to focus on understanding their results rather than wrestling with file parsing and data manipulation.

---

## Installation

### Prerequisites

Before installing the CE-QUAL-W2 Python Tools, ensure you have:

- **Python 3.9 or higher**: The library uses modern Python features and type hints.
- **A scientific Python distribution**: We recommend Anaconda or Miniconda for managing dependencies.

### Core Dependencies

The library relies on several well-established Python packages:

| Package | Purpose |
|---------|---------|
| pandas | Data manipulation and analysis |
| numpy | Numerical computations |
| matplotlib | Static plotting |
| seaborn | Statistical visualization |
| holoviews | Interactive plotting |
| bokeh | Web-based interactive graphics |
| h5py | HDF5 file support |
| PyYAML | Configuration file parsing |

### Installation Methods

#### Using Conda (Recommended)

The easiest way to install all dependencies is using the provided conda environment file:

```bash
conda env create -f src/clearwater_20240801.yml
conda activate clearwater
```

This creates an isolated environment with all required packages at compatible versions.

#### From Source

For development or to get the latest features:

```bash
git clone https://github.com/ERDC/cequalw2-dev.git
cd cequalw2-dev
pip install -e .
```

The `-e` flag installs in "editable" mode, allowing you to modify the source code without reinstalling.

### Verifying Your Installation

After installation, verify everything works correctly:

```python
import cequalw2 as w2
print(w2.__doc__)
```

If you see the library documentation without errors, you're ready to go.

---

## Quick Start

This section demonstrates the essential workflow for analyzing CE-QUAL-W2 results.

### Basic Workflow

Most analysis tasks follow this pattern:

1. **Read** your data file into a pandas DataFrame
2. **Visualize** the results to understand patterns
3. **Analyze** model performance against observations
4. **Export** processed results as needed

Here's a minimal example:

```python
import cequalw2 as w2

# Step 1: Read a CE-QUAL-W2 output file
# The 'year' parameter is required for converting day-of-year to dates
df = w2.read('temperature.csv', 2006, ['Temp'])

# Step 2: Create a quick visualization
fig = w2.simple_plot(df['Temp'], ylabel='Temperature (°C)')

# Step 3: Compare to observations (if available)
from cequalw2 import w2_statistics
metrics = w2_statistics.compare(observed, modeled)
print(f"NSE: {metrics.nse:.3f}")
print(f"RMSE: {metrics.rmse:.3f}")
```

The following sections explain each capability in detail.

---

## Reading Data

One of the most valuable features of this library is its ability to seamlessly read CE-QUAL-W2's various file formats into pandas DataFrames. Once your data is in a DataFrame, you have access to the full power of Python's data science ecosystem.

### Understanding CE-QUAL-W2 File Formats

CE-QUAL-W2 uses several file formats, each with its own characteristics:

| Format | Extension | Description | Use Case |
|--------|-----------|-------------|----------|
| Fixed-width | .npt, .opt | 8-character columns, space-padded | Most input/output files |
| CSV | .csv | Comma-separated values | TSR output, some processed data |
| Excel | .xlsx | Spreadsheet format | Observation data, reports |

All CE-QUAL-W2 time series files share a common structure: the first column contains the day-of-year (JDAY), and subsequent columns contain data values. Header rows (typically 3) contain metadata and column labels.

### The Universal Reader

For most use cases, the `read()` function is all you need. It automatically:

- Detects the file format from the extension
- Parses the appropriate structure (fixed-width or CSV)
- Converts day-of-year to Python datetime objects
- Sets up a proper datetime index for time series analysis

```python
import cequalw2 as w2

# Read any supported format with automatic detection
df = w2.read(
    'model_output.csv',    # File path
    2006,                   # Start year for datetime conversion
    ['T', 'DO', 'pH']       # Names for your data columns
)

# The result is a pandas DataFrame with a datetime index
print(df.head())
#                            T      DO     pH
# Date
# 2006-01-01 00:00:00    5.2   11.3   7.8
# 2006-01-01 01:00:00    5.1   11.4   7.8
# ...
```

**Why specify the year?** CE-QUAL-W2 uses day-of-year format (e.g., 45.5 = February 14 at noon), which doesn't include the year. You must provide the simulation start year so the library can create proper datetime objects.

**Why specify column names?** While the library can auto-detect column names from file headers, explicitly naming columns ensures consistency and makes your code self-documenting.

### Working with TSR Output Files

Time Series Results (TSR) files are CE-QUAL-W2's most comprehensive output format, containing 50+ variables at each output time step. These files are invaluable for understanding model behavior but can be overwhelming due to their size.

The TSR file includes variables across multiple categories:

| Category | Example Variables | What They Tell You |
|----------|-------------------|-------------------|
| **Hydrodynamics** | ELWS, U, Q, DEPTH | Water movement and levels |
| **Temperature** | T2, Tvolavg | Thermal structure |
| **Radiation** | SRON, NetRad | Energy balance |
| **Nutrients** | PO4, NH4, NO3 | Nutrient cycling |
| **Algae** | BG, DIAT, CHLA | Biological response |
| **Dissolved Oxygen** | DO | Aquatic habitat quality |

To work with TSR files efficiently:

```python
import cequalw2 as w2

# First, discover what variables are available
tsr_file = 'tsr_1_seg37.csv'
columns = w2.get_data_columns_csv(tsr_file)
print(f"Found {len(columns)} variables")

# Read all variables (or select specific ones)
df_tsr = w2.read(tsr_file, 2006, columns)

# Now you can access any variable
print(df_tsr['T2(C)'].describe())  # Temperature statistics
print(df_tsr['DO'].min())           # Minimum dissolved oxygen
```

**Tip**: TSR files can be large. If you only need a few variables, consider reading just those columns to save memory.

### Fixed-Width Files

CE-QUAL-W2's traditional file format uses fixed-width columns, typically 8 characters each. This format dates back to Fortran conventions and requires specialized parsing.

**Example fixed-width file structure:**
```
$ Branch 1 Inflow              ← Comment line (starts with $)
$ JDAY      QIN                ← Column labels
$                              ← Blank comment line
    1.000   15.200             ← Data begins
    1.042   15.300
    1.083   15.250
```

The library handles this format automatically:

```python
# Read with explicit column names
df = w2.read_npt_opt(
    'qin_br1.npt',
    data_columns=['QIN'],
    skiprows=3              # Skip the 3 header lines
)

# Or auto-detect column names from the header
columns = w2.get_data_columns_fixed_width('qin_br1.npt')
df = w2.read_npt_opt('qin_br1.npt', columns)
```

### Meteorological Data

Meteorological input files drive CE-QUAL-W2's heat budget calculations. These files have a standardized structure with six variables:

1. **Air Temperature** - Controls surface heat exchange
2. **Dew Point Temperature** - Determines evaporative cooling
3. **Wind Speed** - Affects mixing and evaporation
4. **Wind Direction** - Used for wind setup calculations
5. **Cloud Cover** - Modifies solar radiation
6. **Solar Radiation** - Primary energy input

The `read_met()` function is optimized for this specific format:

```python
import cequalw2 as w2

# Read meteorological data
df_met = w2.read_met('met.npt', 2006)

# Column names include units in LaTeX format for plotting
print(df_met.columns.tolist())
# ['Air Temperature ($^oC$)', 'Dew Point Temperature ($^oC$)', ...]
```

**Why LaTeX-formatted column names?** The column names are formatted for direct use in matplotlib labels, producing properly formatted units (e.g., °C, W/m²) in plots.

![Meteorological Data](figures/meteorology.png)
*Figure 4: Meteorological input data showing air temperature, wind speed, solar radiation, and cloud cover.*

### Other Formats

The library also supports modern file formats for interoperability:

```python
# Excel files - common for observation data
df = w2.read_excel('observations.xlsx', skiprows=3)

# HDF5 files - efficient for large datasets
df = w2.read_hdf('data.h5', group='/timeseries', variables=['Temp', 'DO'])

# SQLite databases - useful for organized storage
df = w2.read_sqlite('results.db')
```

---

## Date/Time Handling

Understanding CE-QUAL-W2's time convention is essential for interpreting results correctly.

### The Day-of-Year Format

CE-QUAL-W2 represents time as fractional days since the start of the year:

| JDAY Value | Meaning |
|------------|---------|
| 1.0 | January 1, 00:00 (midnight) |
| 1.5 | January 1, 12:00 (noon) |
| 32.0 | February 1, 00:00 |
| 182.5 | July 1, 12:00 (approximately) |

This format is compact and works well for numerical calculations, but it's not intuitive for human interpretation. The library provides utilities to convert between formats.

### Converting to Python Datetime

The most common operation is converting day-of-year values to Python datetime objects:

```python
from cequalw2 import w2_datetime

# Convert individual values
days = [1.0, 1.5, 32.0, 182.5]
datetimes = w2_datetime.day_of_year_to_datetime(2006, days)

# Results:
# 2006-01-01 00:00:00
# 2006-01-01 12:00:00
# 2006-02-01 00:00:00
# 2006-07-01 12:00:00
```

**Note on leap years**: The library correctly handles leap years. In 2006 (not a leap year), day 60 is March 1. In 2008 (a leap year), day 60 is February 29.

### Handling Multi-Year Simulations

CE-QUAL-W2 simulations can span multiple years. When JDAY exceeds 365 (or 366 in leap years), it rolls over to the next year. The library handles this automatically when you read data files.

### Rounding Times

Model output times don't always align with nice round numbers. You might want to round times for comparison with hourly observations:

```python
from cequalw2 import w2_datetime
import datetime

dt = datetime.datetime(2006, 3, 15, 14, 37, 22)

# Round to the nearest hour
rounded = w2_datetime.round_time(dt, round_to=3600)
# Result: 2006-03-15 15:00:00

# Round to the nearest 15 minutes
rounded = w2_datetime.round_time(dt, round_to=900)
# Result: 2006-03-15 14:45:00
```

---

## Visualization

Effective visualization is crucial for understanding model behavior, identifying problems, and communicating results. This library provides tools ranging from quick diagnostic plots to publication-quality figures.

### Philosophy of Visualization

When working with CE-QUAL-W2 output, you'll typically need different visualizations at different stages:

1. **Exploration**: Quick plots to understand data patterns and identify issues
2. **Analysis**: Comparative plots showing relationships between variables
3. **Presentation**: Polished figures for reports and publications
4. **Monitoring**: Dashboards showing multiple variables simultaneously

The library supports all these use cases with consistent, easy-to-use functions.

### Simple Time Series Plots

For a quick look at a single variable, use `simple_plot()`:

```python
import cequalw2 as w2

# Basic plot - just pass the data
fig = w2.simple_plot(df['Temperature'])

# Customized plot for presentations
fig = w2.simple_plot(
    df['Temperature'],
    title='Water Temperature at Dam',
    ylabel='Temperature (°C)',
    figsize=(12, 6),
    palette='colorblind'  # Accessible color scheme
)
```

This function handles all the matplotlib boilerplate—setting up the figure, formatting the date axis, adding gridlines—so you can focus on the data.

![Simple Time Series Plot](figures/simple_plot.png)
*Figure 1: A simple time series plot showing water temperature over time.*

### Dual Y-Axis Plots

Water quality variables often have different units and scales. Temperature might range from 0-30°C while dissolved oxygen ranges from 0-15 mg/L. Plotting them together requires dual y-axes.

**When to use dual y-axes:**
- Comparing related variables with different units (temperature vs. DO)
- Showing cause-and-effect relationships (flow vs. water level)
- Correlating model inputs with outputs

```python
import matplotlib.pyplot as plt

fig, ax1 = plt.subplots(figsize=(12, 5))

# First variable on left axis
color1 = 'tab:red'
ax1.set_ylabel('Temperature (°C)', color=color1)
ax1.plot(df.index, df['T2(C)'], color=color1)
ax1.tick_params(axis='y', labelcolor=color1)

# Second variable on right axis
ax2 = ax1.twinx()
color2 = 'tab:blue'
ax2.set_ylabel('Dissolved Oxygen (mg/L)', color=color2)
ax2.plot(df.index, df['DO'], color=color2)
ax2.tick_params(axis='y', labelcolor=color2)

plt.title('Temperature and Dissolved Oxygen')
plt.tight_layout()
```

**Caution**: Dual y-axis plots can be misleading if the scales are chosen to artificially suggest correlation. Always consider whether this visualization serves your analytical purpose.

![Dual Y-Axis Plot](figures/dual_axis.png)
*Figure 2: Dual y-axis plot showing temperature and dissolved oxygen on separate scales.*

### Grouped Subplots by Category

When you need to show many related variables, organize them into logical groups:

```python
# Radiation budget components
radiation_vars = ['SRON(Wm-2)', 'NetRad(Wm-2)', 'SWSolar(Wm-2)', 'LWRad(Wm-2)']
radiation_labels = ['Solar Radiation', 'Net Radiation', 'SW Solar', 'LW Radiation']

fig, axes = plt.subplots(2, 2, figsize=(14, 8))
for ax, var, label in zip(axes.flat, radiation_vars, radiation_labels):
    ax.plot(df.index, df[var])
    ax.set_ylabel('W/m²')
    ax.set_title(label)
    ax.grid(True, alpha=0.3)

plt.suptitle('Radiation Components', fontsize=14)
plt.tight_layout()
```

**Why group by category?** Grouping related variables helps viewers understand relationships. For example, seeing all radiation components together reveals how incoming solar radiation is partitioned into different heat fluxes.

![Grouped Subplots](figures/grouped_subplots.png)
*Figure 3: Grouped subplots showing nutrient concentrations in a consistent layout.*

### Input vs. Output Comparison

A fundamental validation step is comparing model inputs to outputs. This helps verify that boundary conditions are being applied correctly and that the model is responding as expected.

```python
# Read input (tributary temperature)
df_input = w2.read('tributary_temp.npt', 2006, ['T_trib'])

# Compare with output (model temperature at a downstream segment)
fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(df_input.index, df_input['T_trib'],
        'b-', linewidth=2, label='Tributary Input')
ax.plot(df_output.index, df_output['T2(C)'],
        'r--', alpha=0.7, label='Model Output (Segment 37)')

ax.set_ylabel('Temperature (°C)')
ax.set_title('Temperature: Input vs Output')
ax.legend()
ax.grid(True, alpha=0.3)
```

**What to look for:**
- Output should generally follow input patterns
- Time lags indicate transport time through the system
- Dampened variability suggests mixing processes
- Anomalies may indicate data or model issues

### Interactive Plots with HoloViews

Static plots are great for reports, but interactive plots are invaluable during analysis. The library provides HoloViews integration for interactive exploration:

```python
import holoviews as hv
import cequalw2 as w2

hv.extension('bokeh')

# Create interactive plots
curves, tooltips = w2.hv_plot(
    df[['T2(C)', 'DO']],
    width=900,
    height=400
)

# Display in a Jupyter notebook
curves['T2(C)']
```

**Interactive features:**
- **Pan**: Click and drag to move through time
- **Zoom**: Scroll to zoom in on interesting periods
- **Hover**: See exact values at any point
- **Reset**: Double-click to reset the view

These plots are especially useful when exploring large datasets or identifying specific events.

### Monitoring Dashboards

For operational monitoring or comprehensive result review, create multi-panel dashboards that show many variables at once:

```python
# Define what to monitor
dashboard_vars = [
    ('T2(C)', 'Temperature', '°C', 'tab:red'),
    ('DO', 'Dissolved Oxygen', 'mg/L', 'tab:blue'),
    ('CHLA', 'Chlorophyll-a', 'µg/L', 'tab:green'),
    ('TDS', 'Total Dissolved Solids', 'mg/L', 'tab:purple'),
    ('NH4', 'Ammonia', 'mg/L', 'tab:orange'),
    ('NO3', 'Nitrate', 'mg/L', 'tab:brown'),
    ('PO4', 'Phosphate', 'mg/L', 'tab:pink'),
    ('Q(m3s-1)', 'Flow', 'm³/s', 'darkblue'),
    ('ELWS(m)', 'Water Level', 'm', 'teal'),
]

# Create the dashboard
fig, axes = plt.subplots(3, 3, figsize=(14, 10))

for ax, (var, label, unit, color) in zip(axes.flat, dashboard_vars):
    ax.plot(df.index, df[var], color=color, linewidth=1)
    ax.set_title(label, fontsize=11, fontweight='bold')
    ax.set_ylabel(unit, fontsize=9)

    # Add current value annotation
    current_val = df[var].iloc[-1]
    ax.axhline(y=current_val, color='gray', linestyle='--', alpha=0.5)
    ax.text(0.98, 0.95, f'Current: {current_val:.2f}',
            transform=ax.transAxes, fontsize=8,
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    ax.grid(True, alpha=0.3)

plt.suptitle('Water Quality Monitoring Dashboard', fontsize=16, fontweight='bold')
plt.tight_layout()
```

**Dashboard design tips:**
- Group related variables spatially
- Use consistent color coding across projects
- Include current values or statistics
- Consider your audience—technical vs. management

![Monitoring Dashboard](figures/monitoring_dashboard.png)
*Figure 9: Water quality monitoring dashboard showing nine key variables in a grid layout.*

---

## Statistical Analysis

Model calibration and validation require quantitative assessment of model performance. Simply stating that a model "looks good" is insufficient; we need objective metrics that can be compared across studies and reported in publications.

### Why Statistical Metrics Matter

Performance metrics serve several purposes:

1. **Objectivity**: Replace subjective judgments with quantifiable measures
2. **Comparison**: Enable comparison between model versions or scenarios
3. **Communication**: Provide standard language for reporting results
4. **Guidelines**: Published thresholds help assess model adequacy

### Understanding Key Metrics

The library implements the most widely used hydrological model performance metrics:

#### Root Mean Square Error (RMSE)

RMSE measures the average magnitude of errors in the same units as your data:

$$RMSE = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(O_i - M_i)^2}$$

**Interpretation**: RMSE = 1.5°C means the model is typically within 1.5°C of observations. Lower is better. RMSE is sensitive to large errors, which may or may not be desirable depending on your application.

#### Nash-Sutcliffe Efficiency (NSE)

NSE compares model predictions to simply using the observed mean:

$$NSE = 1 - \frac{\sum(O_i - M_i)^2}{\sum(O_i - \bar{O})^2}$$

**Interpretation**:
- NSE = 1: Perfect model
- NSE = 0: Model is no better than using the mean
- NSE < 0: Model is worse than using the mean

NSE is the most commonly reported metric in hydrology. However, it can be overly sensitive to peak values and may not reflect performance during low-flow periods.

#### Kling-Gupta Efficiency (KGE)

KGE addresses some limitations of NSE by decomposing error into correlation, bias, and variability components:

$$KGE = 1 - \sqrt{(r-1)^2 + (\beta-1)^2 + (\gamma-1)^2}$$

where r is correlation, β is bias ratio, and γ is variability ratio.

**Interpretation**: Like NSE, KGE = 1 is perfect and higher is better. KGE provides a more balanced assessment of model performance.

#### Percent Bias (PBIAS)

PBIAS indicates systematic over- or under-prediction:

$$PBIAS = 100 \times \frac{\sum(M_i - O_i)}{\sum O_i}$$

**Interpretation**:
- PBIAS = 0: No systematic bias
- PBIAS > 0: Model over-predicts
- PBIAS < 0: Model under-predicts

### Using the Statistics Module

Calculate individual metrics:

```python
from cequalw2 import w2_statistics
import numpy as np

observed = np.array([10.0, 12.0, 14.0, 16.0, 18.0])
modeled = np.array([10.5, 11.8, 14.2, 15.5, 18.3])

rmse = w2_statistics.rmse(observed, modeled)
nse = w2_statistics.nse(observed, modeled)
kge = w2_statistics.kge(observed, modeled)
pbias = w2_statistics.pbias(observed, modeled)

print(f"RMSE: {rmse:.3f}")
print(f"NSE: {nse:.3f}")
print(f"KGE: {kge:.3f}")
print(f"PBIAS: {pbias:.1f}%")
```

Or calculate all metrics at once:

```python
metrics = w2_statistics.compare(observed, modeled)

print(f"Number of samples: {metrics.n_samples}")
print(f"RMSE: {metrics.rmse:.3f}")
print(f"NSE: {metrics.nse:.3f}")
print(f"PBIAS: {metrics.pbias:.2f}%")
print(f"R²: {metrics.r_squared:.3f}")
print(f"KGE: {metrics.kge:.3f}")
```

### Performance Guidelines

Use published guidelines to interpret your metrics:

| Metric | Excellent | Good | Satisfactory | Unsatisfactory |
|--------|-----------|------|--------------|----------------|
| NSE | > 0.75 | 0.65–0.75 | 0.50–0.65 | < 0.50 |
| PBIAS (%) | < ±10 | ±10–15 | ±15–25 | > ±25 |
| RSR | < 0.50 | 0.50–0.60 | 0.60–0.70 | > 0.70 |

*Based on Moriasi et al. (2007)*

**Important**: These guidelines were developed for watershed models. Water quality models may need different thresholds depending on the variable and application.

### Comparing Multiple Variables

When comparing DataFrames with multiple variables:

```python
results = w2_statistics.compare_dataframes(observed_df, modeled_df)

for column, metrics in results.items():
    print(f"{column}: NSE={metrics.nse:.3f}, RMSE={metrics.rmse:.3f}")
```

---

## Model Validation Plots

While statistical metrics provide numerical assessment of model performance, visualizations are essential for understanding *how* and *where* the model performs well or poorly. The library provides specialized plotting functions for model validation that combine statistical metrics with intuitive graphics.

### Handling Sparse Observed Data

Field measurements are typically much sparser than model output. A model might produce hourly output over six months (4,000+ timesteps), while field sampling might occur weekly or monthly (20-50 samples). The validation plotting functions automatically handle this mismatch:

- **Time series plots** show the full model output as a continuous line with observed data as distinct markers
- **Scatter plots and metrics** use nearest-neighbor matching to align observed timestamps with the closest model output
- **No manual alignment required** - just pass your observed and modeled Series directly

```python
# Observed data can have far fewer points than modeled
# The functions handle alignment automatically
fig = w2.scatter_comparison(
    observed_sparse,  # e.g., 50 field samples
    modeled_full,     # e.g., 4000 model timesteps
    title='Model Validation'
)
```

### Scatter Comparison Plot

The `scatter_comparison()` function creates a scatter plot with observed values on the x-axis and modeled values on the y-axis. A 1:1 reference line shows perfect agreement.

```python
import cequalw2 as w2

# Create scatter comparison
fig = w2.scatter_comparison(
    observed_temp, modeled_temp,
    title='Water Temperature: Model vs. Observed',
    xlabel='Observed Temperature (°C)',
    ylabel='Modeled Temperature (°C)',
    show_metrics=True
)
```

**Interpreting scatter plots:**
- **Points on the 1:1 line**: Perfect agreement between model and observations
- **Points above the line**: Model over-predicts (positive bias)
- **Points below the line**: Model under-predicts (negative bias)
- **Tight clustering**: Low scatter, high R² value
- **Wide spread**: High uncertainty, low R² value

**Options:**
- `show_metrics=True`: Display R², RMSE, and NSE in a text box
- `show_regression=True`: Add a regression line with equation
- `alpha`: Adjust point transparency for dense datasets

![Scatter Comparison Plot](figures/scatter_comparison.png)
*Figure 5: Scatter comparison plot showing observed vs. modeled temperature with 1:1 line, regression line, and statistical metrics.*

### Time Series Comparison

The `plot_comparison()` function overlays observed and modeled time series, making it easy to identify periods of good or poor model performance.

```python
fig = w2.plot_comparison(
    observed_temp, modeled_temp,
    title='Temperature Time Series Comparison',
    ylabel='Temperature (°C)',
    observed_label='Field Measurements',
    modeled_label='CE-QUAL-W2 Output'
)
```

**What to look for:**
- **Seasonal patterns**: Does the model capture warming and cooling cycles?
- **Event response**: How well does the model track rapid changes?
- **Systematic bias**: Is the model consistently high or low?
- **Phase errors**: Is the model leading or lagging observations?

**Customization options:**
- `observed_color` / `modeled_color`: Set colors for each series
- `observed_marker`: Change marker style for observed data
- `modeled_linewidth`: Adjust line thickness

![Time Series Comparison](figures/plot_comparison.png)
*Figure 6: Time series comparison showing sparse field measurements overlaid on continuous model output.*

### Residual Analysis

Residual plots help identify systematic biases or patterns in model errors. The `residual_plot()` function shows the difference between modeled and observed values over time.

```python
fig = w2.residual_plot(
    observed_temp, modeled_temp,
    title='Temperature Residuals',
    show_histogram=True
)
```

**Interpreting residual plots:**
- **Random scatter around zero**: No systematic bias—this is ideal
- **Trend in residuals**: Time-varying bias, model may need recalibration
- **Seasonal pattern**: Model may be missing a process
- **Increasing spread over time**: Growing uncertainty or model drift

The optional histogram shows the distribution of residuals:
- **Centered at zero**: No mean bias
- **Symmetric**: Errors are balanced
- **Wide distribution**: High variability in model performance

![Residual Plot](figures/residual_plot.png)
*Figure 7: Residual analysis plot showing error distribution over time with a histogram of residual values.*

### Comprehensive Validation Dashboard

For a complete validation summary, use `comparison_dashboard()` to create a 4-panel figure:

```python
fig = w2.comparison_dashboard(
    observed_temp, modeled_temp,
    title='Temperature Model Validation',
    ylabel='Temperature (°C)'
)
fig.savefig('validation_report.png', dpi=150)
```

**Dashboard panels:**
1. **Time series overlay** (top left): Shows temporal patterns and fit
2. **Scatter plot** (top right): Shows overall correlation and bias
3. **Residual plot** (bottom left): Shows error patterns over time
4. **Metrics table** (bottom right): Summarizes all key statistics

This single figure provides everything needed for a model validation report section.

![Comparison Dashboard](figures/comparison_dashboard.png)
*Figure 8: Comprehensive validation dashboard combining time series, scatter plot, residual analysis, and statistical metrics in a single figure.*

### Practical Workflow

A typical validation workflow might look like:

```python
import cequalw2 as w2
import pandas as pd

# Load observed data (from field measurements)
observed = pd.read_csv('field_data.csv', index_col=0, parse_dates=True)['Temperature']

# Load modeled data (from CE-QUAL-W2 output)
df_model = w2.read('tsr_1_seg37.csv', 2006, columns)
modeled = df_model['T2(C)']

# Step 1: Quick visual check
fig = w2.plot_comparison(observed, modeled, ylabel='Temperature (°C)')

# Step 2: Quantitative assessment
fig = w2.scatter_comparison(observed, modeled, show_metrics=True)

# Step 3: Identify problem periods
fig = w2.residual_plot(observed, modeled, show_histogram=True)

# Step 4: Generate report figure
fig = w2.comparison_dashboard(
    observed, modeled,
    title='Temperature Calibration - Segment 37'
)
fig.savefig('figures/temp_validation.png', dpi=150, bbox_inches='tight')
```

---

## Report Generation

After analyzing your model results, you'll need to document your findings. The library includes utilities for generating reports with embedded plots.

### Markdown Reports

Generate structured reports in markdown format:

```python
from cequalw2 import w2_reports

w2_reports.generate_plots_report(
    control_df,               # DataFrame defining plots to include
    model_path='./results/',  # Where to find data files
    outfile='report.md',      # Output file
    title='Model Calibration Report',
    subtitle='Berlin-Milton Reservoir 2006',
    file_type='png'           # Image format: png, pdf, or svg
)
```

The generated markdown can be converted to HTML, PDF, or Word using pandoc or similar tools.

### Database Queries

For projects using SQLite databases to store results:

```python
from cequalw2 import w2_reports

# Custom query
df = w2_reports.sql_query(
    'results.db',
    'SELECT * FROM temperature WHERE segment = 37'
)

# Read entire table
df = w2_reports.read_sql('results.db', 'observations')
```

---

## Exporting Data

After processing and analyzing your data, you may need to export it for use in other tools or for archival purposes.

### CE-QUAL-W2 Compatible Format

Export DataFrames back to CE-QUAL-W2's day-of-year format:

```python
from cequalw2 import w2_reports

w2_reports.write_csv(
    df,
    'processed_output.csv',
    year=2006,
    header='$ Processed Model Output',
    float_format='%.3f'
)
```

This produces a file that CE-QUAL-W2 or W2 Animator can read directly:

```
$ Processed Model Output
JDAY,Temperature,DO
1.000,10.500,8.500
1.042,10.600,8.450
```

### HDF5 Format

For large datasets or when you need efficient storage and access:

```python
import cequalw2 as w2

# Write to HDF5
w2.write_hdf(df, group='/timeseries/temperature', outfile='data.h5')

# Read back
df = w2.read_hdf('/timeseries/temperature', 'data.h5', ['Temp', 'DO'])
```

HDF5 files offer:
- Compression (smaller file sizes)
- Fast random access
- Hierarchical organization
- Metadata support

---

## ClearView Application

ClearView is a graphical application for interactive data analysis, built on this library. It provides a user-friendly interface for common tasks without writing code.

### Available Versions

**Desktop Application (PyQt5)**:
```bash
python src/ClearView_pyqt5.py
```

**Web Application (Panel/HoloViews)**:
```bash
panel serve src/ClearView_holoviews_only.py
```

### Features

- **File Browser**: Load data from CSV, Excel, fixed-width, SQLite, and HDF5 files
- **Data Table**: View and navigate tabular data
- **Statistics Tab**: Calculate summary statistics and aggregations
- **Plots Tab**: Interactive time series visualization
- **Methods Tab**: Apply data processing operations

### Data Processing Operations

| Operation | Description |
|-----------|-------------|
| Hourly Mean | Average values by hour |
| Daily Mean/Max/Min | Daily statistics |
| Weekly Mean | 7-day rolling averages |
| Monthly Mean | Calendar month averages |
| Annual Mean | Yearly averages |
| Cumulative | Running totals |

---

## API Reference

### Building Documentation

For complete API documentation with all function signatures and docstrings:

```bash
pip install -r docs/requirements.txt
sphinx-build -M html docs docs/_build
open docs/_build/html/index.html
```

### Module Summary

| Module | Purpose |
|--------|---------|
| `cequalw2.w2_io` | File input/output operations |
| `cequalw2.w2_datetime` | Date/time conversion utilities |
| `cequalw2.w2_visualization` | Plotting and visualization functions |
| `cequalw2.w2_statistics` | Statistical analysis and metrics |
| `cequalw2.w2_reports` | Report generation utilities |

### Key Functions Quick Reference

| Function | Description |
|----------|-------------|
| `read()` | Universal file reader with format detection |
| `read_npt_opt()` | Read fixed-width CE-QUAL-W2 files |
| `read_csv()` | Read CSV files |
| `read_met()` | Read meteorological data files |
| `get_data_columns_csv()` | Auto-detect column names from CSV header |
| `simple_plot()` | Create single-variable time series plot |
| `plot()` | Plot multiple variables on same axes |
| `multi_plot()` | Create subplots for multiple variables |
| `hv_plot()` | Create interactive plot with pan/zoom/hover |
| `scatter_comparison()` | Scatter plot of observed vs. modeled with 1:1 line |
| `plot_comparison()` | Time series overlay with metrics annotation |
| `residual_plot()` | Residual analysis with histogram |
| `comparison_dashboard()` | 4-panel model validation summary |
| `compare()` | Calculate all statistical metrics |
| `write_csv()` | Export with Julian day format |

---

## References

1. Cole, T.M. and Wells, S.A. (2019). CE-QUAL-W2: A Two-Dimensional, Laterally Averaged, Hydrodynamic and Water Quality Model, Version 4.2. Department of Civil and Environmental Engineering, Portland State University.

2. Moriasi, D.N., Arnold, J.G., Van Liew, M.W., Bingner, R.L., Harmel, R.D., and Veith, T.L. (2007). Model evaluation guidelines for systematic quantification of accuracy in watershed simulations. Transactions of the ASABE, 50(3), 885-900.

3. Gupta, H.V., Kling, H., Yilmaz, K.K., and Martinez, G.F. (2009). Decomposition of the mean squared error and NSE performance criteria: Implications for improving hydrological modelling. Journal of Hydrology, 377(1-2), 80-91.

---

*CE-QUAL-W2 Python Tools - Developed by the Environmental Modeling Team, U.S. Army Engineer Research and Development Center*
