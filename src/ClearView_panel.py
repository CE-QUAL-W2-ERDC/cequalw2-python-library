"""
ClearView - CE-QUAL-W2 Data Visualization Web Application

A pure Panel/HoloViews web application for reading, visualizing, and analyzing
CE-QUAL-W2 model input and output files. Runs entirely in the browser with
no desktop GUI dependencies.

Run with:
    panel serve src/ClearView_panel.py --show

Developed by:
Todd E. Steissberg, PhD, PE
Environmental Modeling Team
U.S. Army Engineer Research and Development Center
"""

# Standard library
import csv
import datetime
import glob
import io
import os
import sqlite3
from collections import OrderedDict

# Third-party libraries
import holoviews as hv
import numpy as np
import pandas as pd
import panel as pn
from bokeh.models import NumberFormatter
from openpyxl import Workbook
from openpyxl.styles import Border, Side

# CE-QUAL-W2 library
import cequalw2 as w2

# Initialize HoloViews with Bokeh backend
hv.extension('bokeh')

# Custom CSS for styling
css = """
.bk.bk-tab.bk-active {
  background-color: #00aedb;
  color: black;
  font-size: 14px;
  width: 100px;
  text-align: center;
  padding: 5px;
  margin: 1px;
}

.bk.bk-tab:not(bk-active) {
  background-color: gold;
  color: black;
  font-size: 14px;
  width: 100px;
  text-align: center;
  padding: 5px;
  margin: 1px;
}

.clearview-header {
  color: dodgerblue;
  margin-bottom: 0;
}

.clearview-subheader {
  color: #7eab55;
  margin-top: 5px;
}
"""

pn.extension('tabulator', raw_css=[css])


def write_dataframe_to_excel_buffer(df, index=True, sheet_name='Sheet1'):
    """
    Write a DataFrame to an Excel buffer for download.

    Args:
        df: pandas DataFrame to write
        index: Whether to include the index
        sheet_name: Name of the worksheet

    Returns:
        io.BytesIO buffer containing the Excel file
    """
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=index, sheet_name=sheet_name)

        # Access the workbook and sheet for formatting
        workbook = writer.book
        worksheet = writer.sheets[sheet_name]

        # Remove default borders
        no_border = Border()
        for cell in worksheet['1']:
            cell.border = no_border
        for cell in worksheet['A']:
            cell.border = no_border

        # Auto-size column widths
        for column in worksheet.columns:
            max_length = 0
            column_cells = [cell for cell in column]
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            worksheet.column_dimensions[column_cells[0].column_letter].width = adjusted_width

    buffer.seek(0)
    return buffer


class ClearView:
    """
    ClearView Panel Application for CE-QUAL-W2 data visualization.

    A pure web application using Panel and HoloViews for interactive
    visualization of water quality model data.
    """

    def __init__(self):
        # App dimensions
        self.app_width = 1200
        self.app_height = 600

        # Default settings
        self.start_year = datetime.datetime.today().year
        self.skiprows = 3
        self.background_color = '#fafafa'

        # Data state
        self.df = None
        self.df_stats = None
        self.df_processed = None
        self.filename = None
        self.file_path = None
        self.curves = {}
        self.tooltips = {}

        # Bokeh themes
        self.bokeh_themes = ['default', 'caliber', 'dark_minimal', 'light_minimal', 'night_sky', 'contrast']
        self.selected_theme = 'night_sky'
        hv.renderer('bokeh').theme = self.selected_theme

        # Number formatter for tables
        self.float_format = NumberFormatter(format='0.00', text_align='right')

        # Initialize time series methods
        self.set_time_series_methods()

    def set_time_series_methods(self):
        """Define available time series resampling and analysis methods."""
        self.time_series_methods = OrderedDict()
        self.time_series_methods['Hourly Mean'] = lambda df: df.resample('h').mean().interpolate()
        self.time_series_methods['Hourly Max'] = lambda df: df.resample('h').max().interpolate()
        self.time_series_methods['Hourly Min'] = lambda df: df.resample('h').min().interpolate()
        self.time_series_methods['Daily Mean'] = lambda df: df.resample('D').mean().interpolate()
        self.time_series_methods['Daily Max'] = lambda df: df.resample('D').max().interpolate()
        self.time_series_methods['Daily Min'] = lambda df: df.resample('D').min().interpolate()
        self.time_series_methods['Weekly Mean'] = lambda df: df.resample('W').mean().interpolate()
        self.time_series_methods['Weekly Max'] = lambda df: df.resample('W').max().interpolate()
        self.time_series_methods['Weekly Min'] = lambda df: df.resample('W').min().interpolate()
        self.time_series_methods['Monthly Mean'] = lambda df: df.resample('ME').mean().interpolate()
        self.time_series_methods['Monthly Max'] = lambda df: df.resample('ME').max().interpolate()
        self.time_series_methods['Monthly Min'] = lambda df: df.resample('ME').min().interpolate()
        self.time_series_methods['Annual Mean'] = lambda df: df.resample('YE').mean().interpolate()
        self.time_series_methods['Annual Max'] = lambda df: df.resample('YE').max().interpolate()
        self.time_series_methods['Annual Min'] = lambda df: df.resample('YE').min().interpolate()
        self.time_series_methods['Cumulative Sum'] = lambda df: df.cumsum()
        self.time_series_methods['Cumulative Max'] = lambda df: df.cummax()
        self.time_series_methods['Cumulative Min'] = lambda df: df.cummin()

    def on_file_upload(self, event):
        """Handle file upload from browser."""
        if event.new is None:
            return

        self.filename = self.file_input.filename
        file_bytes = self.file_input.value

        # Determine file extension
        _, extension = os.path.splitext(self.filename)
        extension = extension.lower()

        try:
            if extension == '.csv':
                # Read CSV from bytes
                text = file_bytes.decode('utf-8')
                lines = text.strip().split('\n')

                # Detect header row and parse
                self.df = self._parse_csv_from_text(text)

            elif extension in ['.npt', '.opt']:
                # Read fixed-width format from bytes
                text = file_bytes.decode('utf-8')
                self.df = self._parse_fixed_width_from_text(text)

            elif extension in ['.xlsx', '.xls']:
                # Read Excel from bytes
                buffer = io.BytesIO(file_bytes)
                self.df = pd.read_excel(buffer, index_col=0, parse_dates=True)

            elif extension == '.db':
                # SQLite requires a file, write to temp
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
                    tmp.write(file_bytes)
                    tmp_path = tmp.name
                self.df = w2.read_sqlite(tmp_path)
                os.unlink(tmp_path)

            else:
                self.status_text.object = f"Unsupported file type: {extension}"
                return

            # Update UI with loaded data
            self._update_after_load()
            self.status_text.object = f"Loaded: {self.filename} ({len(self.df)} rows)"

        except Exception as e:
            self.status_text.object = f"Error loading file: {str(e)}"
            import traceback
            traceback.print_exc()

    def _parse_csv_from_text(self, text):
        """Parse CSV text into DataFrame with datetime index."""
        lines = text.strip().split('\n')

        # Find the header row by looking for 'JDAY' or similar
        # TSR files typically have 2 metadata rows, then headers
        header_row = 0
        for i, line in enumerate(lines[:5]):  # Check first 5 lines
            if 'JDAY' in line.upper() or line.strip().startswith('JDAY'):
                header_row = i
                break
            # Also check if line looks like a header (has commas and text)
            parts = line.split(',')
            if len(parts) > 1 and not parts[0].strip().startswith('$'):
                # Check if first part is NOT a number
                try:
                    float(parts[0].strip())
                except ValueError:
                    header_row = i
                    break

        # Read CSV with detected header row
        buffer = io.StringIO(text)
        df = pd.read_csv(buffer, header=header_row)

        # Clean up column names (remove trailing commas, whitespace)
        df.columns = [str(col).strip().rstrip(',') for col in df.columns]

        # Get first column name
        first_col = df.columns[0]

        # Check if it's a Julian day column
        if 'JDAY' in first_col.upper() or (df[first_col].dtype in [np.float64, np.int64]
                                            and df[first_col].min() >= 0
                                            and df[first_col].max() <= 400):
            # Convert Julian day to datetime
            start_year = int(self.start_year_input.value)
            base_date = pd.Timestamp(year=start_year, month=1, day=1)
            df.index = base_date + pd.to_timedelta(df[first_col] - 1, unit='D')
            df = df.drop(columns=[first_col])
        else:
            # Try to parse as datetime
            try:
                df[first_col] = pd.to_datetime(df[first_col])
                df.set_index(first_col, inplace=True)
            except:
                # If datetime parsing fails, just use numeric index
                pass

        # Remove any columns with 'Unnamed' or 'extra' or empty names
        df = df.loc[:, ~df.columns.str.contains('^Unnamed|^_extra|^$', na=False)]

        return df

    def _parse_fixed_width_from_text(self, text):
        """Parse fixed-width format text into DataFrame."""
        lines = text.strip().split('\n')

        # Skip header rows
        skiprows = self.skiprows
        data_lines = lines[skiprows:]

        # Parse header to get column names
        header_line = lines[skiprows - 1] if skiprows > 0 else lines[0]
        columns = header_line.split()

        # Parse data
        data = []
        for line in data_lines:
            if line.strip():
                values = line.split()
                data.append([float(v) for v in values])

        df = pd.DataFrame(data, columns=columns)

        # Convert Julian day to datetime
        first_col = df.columns[0]
        start_year = int(self.start_year_input.value)
        base_date = pd.Timestamp(year=start_year, month=1, day=1)
        df.index = base_date + pd.to_timedelta(df[first_col] - 1, unit='D')
        df = df.drop(columns=[first_col])

        return df

    def _update_after_load(self):
        """Update all UI components after loading data."""
        if self.df is None:
            return

        # Prepare data for hv_plot: needs 'Date' column, not DatetimeIndex
        df_for_plot = self.df.reset_index()
        df_for_plot.rename(columns={df_for_plot.columns[0]: 'Date'}, inplace=True)

        # Create plots
        self.curves, self.tooltips = w2.hv_plot(
            df_for_plot, width=self.app_width, height=self.app_height
        )

        # Update multiselect options (exclude 'Date' from options)
        plot_columns = [col for col in self.curves.keys() if col != 'Date']
        self.data_multiselect.options = plot_columns
        # Select first variable by default
        if plot_columns:
            self.data_multiselect.value = [plot_columns[0]]

        # Update data table
        self.data_table.value = self.df

        # Update stats
        self.df_stats = self.df.describe()
        self.df_stats.index.name = 'Statistic'
        self.stats_table.value = self.df_stats

        # Update processed data
        self._update_processed_data()

        # Update plot
        self._update_plot()

        # Update download buttons
        self._update_download_buttons()

    def _update_plot(self, event=None):
        """Update the plot when selection or plot mode changes."""
        if not self.curves:
            return

        selected_vars = self.data_multiselect.value
        if not selected_vars:
            # No variables selected - show empty plot
            self.plot_pane.object = hv.Curve([]).opts(
                title='Select variables to plot'
            )
            return

        plot_mode = self.plot_mode.value

        if plot_mode == 'Overlay':
            self.plot_pane.object = self._create_overlay_plot(selected_vars)
        else:  # Subplots
            self.plot_pane.object = self._create_subplots(selected_vars)

    def _create_overlay_plot(self, selected_vars):
        """Create overlay plot with multiple curves on single axes."""
        curves_list = []
        for var in selected_vars:
            if var in self.curves:
                curve = self.curves[var].clone()
                tip = self.tooltips.get(var)
                if tip:
                    curve.opts(tools=[tip])
                # Label each curve for the legend
                curve = curve.relabel(var)
                curves_list.append(curve)

        if curves_list:
            overlay = hv.Overlay(curves_list)
            overlay.opts(
                legend_position='top_right',
                height=self.app_height,
                width=self.app_width
            )
            return overlay
        return hv.Curve([])

    def _create_subplots(self, selected_vars):
        """Create vertically stacked subplots, one per variable."""
        curves_list = []
        for var in selected_vars:
            if var in self.curves:
                curve = self.curves[var].clone()
                tip = self.tooltips.get(var)
                if tip:
                    curve.opts(tools=[tip])
                # Set height for each subplot
                subplot_height = max(200, self.app_height // len(selected_vars))
                curve.opts(height=subplot_height, width=self.app_width)
                curves_list.append(curve)

        if curves_list:
            layout = hv.Layout(curves_list).cols(1)
            return layout
        return hv.Curve([])

    def _update_processed_data(self, event=None):
        """Update processed data based on selected analysis method."""
        if self.df is None:
            return

        selected_method = self.analysis_dropdown.value
        if selected_method and selected_method in self.time_series_methods:
            try:
                self.df_processed = self.time_series_methods[selected_method](self.df)
                self.processed_data_table.value = self.df_processed
            except Exception as e:
                self.status_text.object = f"Error processing data: {str(e)}"

    def _update_download_buttons(self):
        """Update download button filenames based on loaded file."""
        if self.filename:
            base = os.path.splitext(self.filename)[0]
            self.download_data_btn.filename = f"{base}_data.xlsx"
            self.download_stats_btn.filename = f"{base}_stats.xlsx"
            self.download_processed_btn.filename = f"{base}_processed.xlsx"

    def _generate_data_excel(self):
        """Generate Excel file for original data download."""
        if self.df is not None:
            return write_dataframe_to_excel_buffer(self.df, sheet_name='Original Data')
        return io.BytesIO()

    def _generate_stats_excel(self):
        """Generate Excel file for statistics download."""
        if self.df_stats is not None:
            return write_dataframe_to_excel_buffer(self.df_stats, sheet_name='Summary Stats')
        return io.BytesIO()

    def _generate_processed_excel(self):
        """Generate Excel file for processed data download."""
        if self.df_processed is not None:
            return write_dataframe_to_excel_buffer(self.df_processed, sheet_name='Processed Data')
        return io.BytesIO()

    def create_sidebar(self):
        """Create the sidebar with file input and settings."""
        # Header
        header = pn.pane.Markdown("""
## <span style="color: dodgerblue;">ClearView</span>
### <span style="color: #7eab55;">Environmental Visualization & Analysis</span>
---
        """, sizing_mode='stretch_width')

        # File input
        self.file_input = pn.widgets.FileInput(
            accept='.csv,.npt,.opt,.xlsx,.xls,.db',
            name='Upload File',
            sizing_mode='stretch_width'
        )
        self.file_input.param.watch(self.on_file_upload, 'value')

        # Start year input
        self.start_year_input = pn.widgets.TextInput(
            name='Start Year',
            value=str(self.start_year),
            width=100
        )

        # Skip rows input
        self.skiprows_input = pn.widgets.IntInput(
            name='Header Rows to Skip',
            value=self.skiprows,
            start=0,
            end=20,
            width=100
        )
        self.skiprows_input.param.watch(self._on_skiprows_change, 'value')

        # Status text
        self.status_text = pn.pane.Markdown(
            "_No file loaded_",
            sizing_mode='stretch_width'
        )

        # Settings panel
        settings_panel = pn.Column(
            pn.pane.Markdown("**CE-QUAL-W2 Settings:**"),
            self.start_year_input,
            self.skiprows_input,
            sizing_mode='stretch_width'
        )

        # File panel
        file_panel = pn.Column(
            pn.pane.Markdown("**Open File:**"),
            self.file_input,
            self.status_text,
            sizing_mode='stretch_width'
        )

        self.sidebar = pn.Column(
            header,
            settings_panel,
            pn.Spacer(height=20),
            file_panel,
            width=300
        )

    def _on_skiprows_change(self, event):
        """Handle skiprows value change."""
        self.skiprows = event.new

    def create_tabs(self):
        """Create the main tab interface."""
        # MultiSelect for selecting multiple variables to plot
        self.data_multiselect = pn.widgets.MultiSelect(
            name='Variables to Plot',
            options=[],
            size=6,  # Show 6 items at once
            width=200
        )
        self.data_multiselect.param.watch(self._update_plot, 'value')

        # Plot mode toggle (Overlay vs Subplots)
        self.plot_mode = pn.widgets.RadioButtonGroup(
            name='Plot Mode',
            options=['Overlay', 'Subplots'],
            value='Overlay',
            button_type='default'
        )
        self.plot_mode.param.watch(self._update_plot, 'value')

        # Analysis dropdown for processed data
        self.analysis_dropdown = pn.widgets.Select(
            name='Analysis Method',
            options=list(self.time_series_methods.keys()),
            value='Daily Mean',
            width=200
        )
        self.analysis_dropdown.param.watch(self._update_processed_data, 'value')

        # Plot pane - fixed height
        self.plot_pane = pn.pane.HoloViews(
            hv.Curve([]),
            sizing_mode='stretch_width',
            height=500
        )

        # Data table - fixed height with scrolling
        self.data_table = pn.widgets.Tabulator(
            pd.DataFrame(),
            sizing_mode='stretch_width',
            height=500,
            show_index=True
        )

        # Stats table - fixed height (smaller for summary stats)
        self.stats_table = pn.widgets.Tabulator(
            pd.DataFrame(),
            sizing_mode='stretch_width',
            height=300,
            show_index=True
        )

        # Processed data table - fixed height with scrolling
        self.processed_data_table = pn.widgets.Tabulator(
            pd.DataFrame(),
            sizing_mode='stretch_width',
            height=500,
            show_index=True
        )

        # Download buttons
        self.download_data_btn = pn.widgets.FileDownload(
            callback=self._generate_data_excel,
            filename='data.xlsx',
            label='Download Data',
            button_type='primary'
        )

        self.download_stats_btn = pn.widgets.FileDownload(
            callback=self._generate_stats_excel,
            filename='stats.xlsx',
            label='Download Stats',
            button_type='primary'
        )

        self.download_processed_btn = pn.widgets.FileDownload(
            callback=self._generate_processed_excel,
            filename='processed.xlsx',
            label='Download Processed',
            button_type='primary'
        )

        # Create tabs with fixed sizing
        data_tab = pn.Column(
            self.data_table,
            self.download_data_btn,
            sizing_mode='stretch_width'
        )

        stats_tab = pn.Column(
            self.stats_table,
            self.download_stats_btn,
            sizing_mode='stretch_width'
        )

        plot_tab = pn.Column(
            pn.Row(
                self.data_multiselect,
                pn.Column(
                    pn.pane.Markdown("**Plot Mode:**"),
                    self.plot_mode
                )
            ),
            self.plot_pane,
            sizing_mode='stretch_width'
        )

        methods_tab = pn.Column(
            self.analysis_dropdown,
            self.processed_data_table,
            self.download_processed_btn,
            sizing_mode='stretch_width'
        )

        about_text = """
## About ClearView

ClearView is a tool for viewing and analyzing water quality and environmental
time series data. Designed to work with model input and output data, sensor
data, and laboratory measurements.

### Features

- **Data Import**: Read CSV, NPT, OPT, Excel, and SQLite files
- **Interactive Plots**: Pan, zoom, and hover for data exploration
- **Statistics**: Automatic calculation of summary statistics
- **Time Series Analysis**: Resampling and aggregation methods
- **Export**: Download data as Excel files

---

**Author:** Todd E. Steissberg, PhD, PE
Research Environmental Engineer
U.S. Army Engineer Research and Development Center

**Version:** 2.0 (Panel Web App)
        """

        about_tab = pn.Column(
            pn.pane.Markdown(about_text, sizing_mode='stretch_width'),
            sizing_mode='stretch_both'
        )

        self.tabs = pn.Tabs(
            ('Data', data_tab),
            ('Stats', stats_tab),
            ('Plot', plot_tab),
            ('Methods', methods_tab),
            ('About', about_tab),
            sizing_mode='stretch_both'
        )

    def create_app(self):
        """Create and return the Panel application."""
        self.create_sidebar()
        self.create_tabs()

        # Use FastListTemplate for a polished look
        template = pn.template.FastListTemplate(
            title='ClearView',
            sidebar=[self.sidebar],
            main=[self.tabs],
            accent_base_color='#00aedb',
            header_background='#00aedb'
        )

        return template


def main():
    """Main entry point for the ClearView application."""
    app = ClearView()
    template = app.create_app()
    return template


# For panel serve
clearview_app = main()
clearview_app.servable()

# For direct execution with pn.serve
if __name__ == '__main__':
    pn.serve(main(), port=5006, show=True, title='ClearView')
