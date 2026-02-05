# CE-QUAL-W2 Python Tools

A Python library for reading, analyzing, and visualizing CE-QUAL-W2 water quality model data.

**Developed by:**
Todd E. Steissberg, PhD, PE
Environmental Modeling Team
U.S. Army Engineer Research and Development Center

---

## Overview

CE-QUAL-W2 is a two-dimensional hydrodynamic and water quality model widely used for simulating lakes, reservoirs, and estuaries. This Python library provides tools to:

- **Read** CE-QUAL-W2 input and output files (fixed-width, CSV, TSR formats)
- **Convert** day-of-year timestamps to Python datetime objects
- **Visualize** time series data with static and interactive plots
- **Validate** model results against observed data with statistical metrics
- **Export** processed data back to CE-QUAL-W2 compatible formats

## Features

### Data I/O

- Universal file reader with automatic format detection
- Support for fixed-width (.npt, .opt), CSV, Excel, and HDF5 formats
- Meteorological data reader with formatted column names
- Automatic Julian day to datetime conversion

### Visualization

- Simple and multi-panel time series plots
- Dual y-axis plots for variables with different units
- Interactive plots with HoloViews (pan, zoom, hover)
- Monitoring dashboards for multiple variables

### Model Validation

- Scatter comparison plots (observed vs. modeled with 1:1 line)
- Time series overlays with statistical annotations
- Residual analysis with histograms
- Comprehensive 4-panel validation dashboards
- Automatic handling of sparse observed data

### Statistical Analysis

- Root Mean Square Error (RMSE)
- Nash-Sutcliffe Efficiency (NSE)
- Kling-Gupta Efficiency (KGE)
- Percent Bias (PBIAS)
- Coefficient of Determination (R²)
- Mean Absolute Error (MAE)

## Installation

### Using Conda (Recommended)

```bash
conda env create -f src/clearwater_20240801.yml
conda activate clearwater
```

### From Source

```bash
git clone https://github.com/ERDC/cequalw2-dev.git
cd cequalw2-dev
pip install -e .
```

## Quick Start

```python
import cequalw2 as w2

# Read a CE-QUAL-W2 output file
df = w2.read('tsr_1_seg37.csv', 2006, ['T2(C)', 'DO', 'CHLA'])

# Create a simple time series plot
fig = w2.simple_plot(df['T2(C)'], ylabel='Temperature (°C)')

# Compare model to observations
fig = w2.scatter_comparison(
    observed_temp, df['T2(C)'],
    title='Temperature Validation',
    show_metrics=True
)

# Calculate performance metrics
from cequalw2 import w2_statistics
metrics = w2_statistics.compare(observed, modeled)
print(f"NSE: {metrics.nse:.3f}, RMSE: {metrics.rmse:.3f}")
```

## Documentation

- **[User's Manual](docs/users_manual.md)** - Comprehensive guide with examples
- **[Demo Notebook](docs/cequalw2_demo.ipynb)** - Interactive Jupyter notebook demonstration
- **[API Reference](docs/_build/html/index.html)** - Generated from docstrings (run Sphinx to build)

## Project Structure

```
cequalw2-dev/
├── src/cequalw2/           # Main library package
│   ├── w2_io.py            # File I/O functions
│   ├── w2_datetime.py      # Date/time utilities
│   ├── w2_visualization.py # Plotting functions
│   ├── w2_statistics.py    # Statistical metrics
│   └── w2_reports.py       # Report generation
├── docs/                   # Documentation
│   ├── users_manual.md     # User's manual (Markdown)
│   ├── users_manual.docx   # User's manual (Word)
│   └── cequalw2_demo.ipynb # Demo notebook
├── tests/                  # Unit tests
└── test/data/              # Sample data files
```

## Key Functions

| Function | Description |
|----------|-------------|
| `read()` | Universal file reader with format detection |
| `read_met()` | Read meteorological input files |
| `simple_plot()` | Single-variable time series plot |
| `plot()` | Multi-variable overlay plot |
| `hv_plot()` | Interactive HoloViews plot |
| `scatter_comparison()` | Observed vs. modeled scatter with metrics |
| `plot_comparison()` | Time series overlay with annotations |
| `comparison_dashboard()` | 4-panel validation summary |
| `compare()` | Calculate all statistical metrics |

## Requirements

- Python 3.9+
- pandas
- numpy
- matplotlib
- seaborn
- holoviews
- bokeh
- h5py
- PyYAML

## Testing

```bash
pytest tests/ -v
```

## Applications

The library includes two GUI applications for interactive data analysis:

- **ClearView (PyQt5)**: Desktop application - `python src/ClearView_pyqt5.py`
- **ClearView (Panel)**: Web application - `panel serve src/ClearView_holoviews_only.py`

## License

This software was developed by the U.S. Army Engineer Research and Development Center (ERDC).

## Citation

If you use this software in your research, please cite:

```
Steissberg, Todd E. (2026). CE-QUAL-W2 Python Tools. U.S. Army Engineer
Research and Development Center, Vicksburg, MS.
```
