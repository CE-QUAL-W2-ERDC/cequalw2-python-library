"""
ClearView - CE-QUAL-W2 Data Visualization Application

A PyQt6 desktop application for reading, visualizing, and analyzing
CE-QUAL-W2 model input and output files.

Developed by:
Todd E. Steissberg, PhD, PE
Environmental Modeling Team
U.S. Army Engineer Research and Development Center
"""

import os
import sys
import csv
import glob
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
import PyQt6.QtCore as qtc
import PyQt6.QtWidgets as qtw
import PyQt6.QtGui as qtg
sys.path.append('.')
import cequalw2 as w2


class MyTableWidget(qtw.QTableWidget):
    """
    Custom QTableWidget subclass that provides special key press handling.

    This class extends the QTableWidget class and overrides the keyPressEvent method
    to handle the Enter/Return key press event in a specific way. When the Enter/Return
    key is pressed, the current cell is moved to the next cell in a wrapping fashion,
    moving to the next row or wrapping to the top of the next column.
    """

    def __init__(self, parent):
        super().__init__(parent)

    def keyPressEvent(self, event):
        """
        Override the key press event handling.

        If the Enter/Return key is pressed, move the current cell to the next cell
        in a wrapping fashion, moving to the next row or wrapping to the top of
        the next column. Otherwise, pass the event to the base class for default
        key press handling.

        :param event: The key press event.
        :type event: QKeyEvent
        """
        if event.key() == qtc.Qt.Key.Key_Enter or event.key() == qtc.Qt.Key.Key_Return:
            current_row = self.currentRow()
            current_column = self.currentColumn()

            if current_row == self.rowCount() - 1 and current_column == self.columnCount() - 1:
                # Wrap around to the top of the next column
                self.setCurrentCell(0, 0)
            elif current_row < self.rowCount() - 1:
                # Move to the next cell down
                self.setCurrentCell(current_row + 1, current_column)
            else:
                # Move to the top of the next column
                self.setCurrentCell(0, current_column + 1)
        else:
            super().keyPressEvent(event)


class ClearView(qtw.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('ClearView')
        self.setGeometry(0, 0, 1500, 900)
        self.PLOT_TYPE = 'plot'

        self.file_path = ''
        self.data = None
        self.DEFAULT_YEAR = 2023
        self.year = self.DEFAULT_YEAR
        self.data_database_path = None
        self.stats_database_path = None
        self.table_name = 'data'
        self.default_fig_width = 12
        self.default_fig_height = 4

        # Create a menu bar
        menubar = self.menuBar()

        # Create menus
        file_menu = menubar.addMenu('File')
        edit_menu = menubar.addMenu('Edit')
        save_menu = menubar.addMenu('Save')
        plot_menu = menubar.addMenu('Plot')

        # Create an app toolbar
        self.app_toolbar = self.addToolBar('Toolbar')
        self.app_toolbar.setToolButtonStyle(qtc.Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.app_toolbar.setMovable(False)
        self.app_toolbar.setIconSize(qtc.QSize(24, 24))

        # Create app toolbar icons
        open_icon       = qtg.QIcon('icons/fugue-icons-3.5.6-src/bonus/icons-shadowless-24/folder-horizontal-open.png')
        save_data_icon  = qtg.QIcon('icons/fugue-icons-3.5.6-src/bonus/icons-shadowless-24/disk-black.png')
        save_stats_icon = qtg.QIcon('icons/fugue-icons-3.5.6-src/bonus/icons-shadowless-24/disk.png')
        copy_icon       = qtg.QIcon('icons/fugue-icons-3.5.6-src/bonus/icons-24/document-text-image.png')
        paste_icon      = qtg.QIcon('icons/fugue-icons-3.5.6-src/bonus/icons-24/photo-album.png')
        plot_icon       = qtg.QIcon('icons/w2_veiwer_single_plot_icon.png')
        multi_plot_icon = qtg.QIcon('icons/w2_veiwer_multi_plot_icon.png')

        # Create Open action
        open_action = qtg.QAction(open_icon, 'Open File', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.browse_file)

        # Create Copy action for the stats and data tables
        copy_action = qtg.QAction(copy_icon, 'Copy Data', self)
        copy_action.setShortcut('Ctrl+C')
        copy_action.triggered.connect(self.copy_data)

        # Create Paste action for the stats and data tables
        paste_action = qtg.QAction(paste_icon, 'Paste Data', self)
        paste_action.setShortcut('Ctrl+V')
        paste_action.triggered.connect(self.paste_data)

        # Add a save data button icon to the toolbar
        save_data_action = qtg.QAction(save_data_icon, 'Save Data', self)
        save_data_action.setShortcut('Ctrl+S')
        save_data_action.triggered.connect(self.save_data)

        # Add a save stats button icon to the toolbar
        save_stats_action = qtg.QAction(save_stats_icon, 'Save Stats', self)
        save_stats_action.setShortcut('Ctrl+Shift+S')
        save_stats_action.triggered.connect(self.save_stats)

        # Add a plot button icon to the toolbar
        plot_action = qtg.QAction(plot_icon, 'Single Plot', self)
        plot_action.setShortcut('Ctrl+P')
        plot_action.triggered.connect(self.plot)

        # Add a multi-plot button icon to the toolbar
        multi_plot_action = qtg.QAction(multi_plot_icon, 'Multi-Plot', self)
        multi_plot_action.setShortcut('Ctrl+Shift+P')
        multi_plot_action.triggered.connect(self.multi_plot)

        # Add the toolbar to the main window
        self.addToolBar(self.app_toolbar)

        # Create a scroll area to contain the plot
        self.plot_scroll_area = qtw.QScrollArea(self)
        self.plot_scroll_area.setWidgetResizable(False)
        self.plot_scroll_area.setAlignment(qtc.Qt.AlignmentFlag.AlignCenter)

        # Create the start year label and text input field
        self.start_year_label = qtw.QLabel('Start Year:', self)
        self.start_year_label.setFixedWidth(75)
        self.start_year_input = qtw.QLineEdit(self)
        self.start_year_input.setAlignment(qtc.Qt.AlignmentFlag.AlignCenter)
        self.start_year_input.setFixedWidth(55)
        self.start_year_input.setReadOnly(False)
        self.start_year_input.setText(str(self.DEFAULT_YEAR))
        self.start_year_input.textChanged.connect(self.update_year)

        # Create the input filename label and text input field
        self.filename_label = qtw.QLabel('Filename:')
        self.filename_label.setFixedWidth(75)
        self.filename_input = qtw.QLineEdit(self)
        self.filename_input.setFixedWidth(400)
        self.filename_input.setReadOnly(True)
        self.filename_input.textChanged.connect(self.update_filename)

        # Create a layout for the start year and filename widgets
        self.start_year_and_filename_layout = qtw.QHBoxLayout()
        self.start_year_and_filename_layout.setAlignment(qtc.Qt.AlignmentFlag.AlignLeft)
        self.start_year_and_filename_layout.addWidget(self.start_year_label)
        self.start_year_and_filename_layout.addWidget(self.start_year_input)
        self.start_year_and_filename_layout.addWidget(self.filename_label)
        self.start_year_and_filename_layout.addWidget(self.filename_input)

        # Create the statistics table
        self.stats_table = MyTableWidget(self)
        self.stats_table.setEditTriggers(qtw.QTableWidget.EditTrigger.NoEditTriggers)
        self.stats_table.setMinimumHeight(200)

        # Create empty canvas and add a matplotlib navigation toolbar
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)

        # Create and customize the matplotlib navigation toolbar
        self.navigation_toolbar = NavigationToolbar(self.canvas, self)
        self.navigation_toolbar.setMaximumHeight(25)
        self.navigation_toolbar_background_color = '#eeffee'
        self.navigation_toolbar.setStyleSheet(f'background-color: {self.navigation_toolbar_background_color}; font-size: 14px; color: black;')

        # Create tabs
        self.tab_widget = qtw.QTabWidget()
        self.plot_tab = qtw.QWidget()
        self.statistics_tab = qtw.QWidget()
        self.tab_widget.addTab(self.plot_tab, "Plot")
        self.tab_widget.addTab(self.statistics_tab, "Statistics")

        # Set layout for the Plot Tab
        self.plot_tab_layout = qtw.QVBoxLayout()
        self.plot_tab_layout.addWidget(self.navigation_toolbar)
        self.plot_tab_layout.addWidget(self.plot_scroll_area)
        self.plot_scroll_area.setWidget(self.canvas)
        self.plot_tab_layout.addLayout(self.start_year_and_filename_layout)
        self.plot_tab.setLayout(self.plot_tab_layout)

        # Set layout for the Statistics Tab
        self.statistics_tab_layout = qtw.QVBoxLayout()
        self.statistics_tab_layout.addWidget(self.stats_table)
        self.statistics_tab.setLayout(self.statistics_tab_layout)

        # Create the Data Tab
        self.data_tab = qtw.QWidget()
        self.data_table = MyTableWidget(self.data_tab)
        self.data_table.itemChanged.connect(self.table_cell_changed)
        self.tab_widget.addTab(self.data_tab, "Data")

        # Set layout for the Data Tab
        self.data_tab_layout = qtw.QVBoxLayout()
        self.data_tab_layout.addWidget(self.data_table)
        self.data_tab.setLayout(self.data_tab_layout)

        # Add actions to the menus
        file_menu.addAction(open_action)
        file_menu.addAction(save_data_action)
        file_menu.addAction(save_stats_action)
        edit_menu.addAction(copy_action)
        edit_menu.addAction(paste_action)
        plot_menu.addAction(plot_action)
        plot_menu.addAction(multi_plot_action)

        # Add actions to the app toolbar
        self.app_toolbar.addAction(open_action)
        self.app_toolbar.addAction(save_data_action)
        self.app_toolbar.addAction(save_stats_action)
        self.app_toolbar.addAction(copy_action)
        self.app_toolbar.addAction(paste_action)
        self.app_toolbar.addAction(plot_action)
        self.app_toolbar.addAction(multi_plot_action)

        # Add a system tray icon
        self.tray_icon = qtw.QSystemTrayIcon(self)
        self.tray_icon.setIcon(qtg.QIcon('icons/fugue-icons-3.5.6-src/bonus/icons-shadowless-24/map.png'))
        self.tray_icon.setToolTip('ClearView')
        self.tray_icon.setVisible(True)
        self.tray_icon.show()

        # Fill the QTableWidget with data
        self.update_data_table()

        # Set tabs as central widget
        self.setCentralWidget(self.tab_widget)

        # Add a recent files list to the file menu
        self.recent_files_menu = file_menu.addMenu('Recent Files')
        self.recent_files_menu.aboutToShow.connect(self.update_recent_files_menu)

    def open_recent_file(self, file_path):
        """
        Opens a recent file from the recent files menu.

        Args:
            file_path (str): The path to the file to open.
        """
        self.file_path = file_path
        self.directory, self.filename = os.path.split(self.file_path)
        self.filename_input.setText(self.filename)
        basefilename, extension = os.path.splitext(self.filename)

        if extension.lower() in ['.npt', '.opt']:
            self.data_columns = w2.get_data_columns_fixed_width(self.file_path)
            FILE_TYPE = 'ASCII'
        elif extension.lower() == '.csv':
            self.data_columns = w2.get_data_columns_csv(self.file_path)
            FILE_TYPE = 'ASCII'
        elif extension.lower() == '.db':
            FILE_TYPE = 'SQLITE'
        elif extension.lower() in ['.xlsx', '.xls']:
            FILE_TYPE = 'EXCEL'
        else:
            self.show_warning_dialog('Only *.csv, *.npt, *.opt, and *.db files are supported.')
            return

        self.get_model_year()

        try:
            if FILE_TYPE == 'ASCII':
                self.data = w2.read(self.file_path, self.year, self.data_columns)
            elif FILE_TYPE == 'SQLITE':
                self.data = w2.read_sqlite(self.file_path)
            elif FILE_TYPE == 'EXCEL':
                self.data = w2.read_excel(self.file_path)
        except IOError:
            self.show_warning_dialog(f'An error occurred while opening {self.filename}')
            return

        self.update_data_table()
        self.update_stats_table()

    def update_recent_files_menu(self):
        """
        Updates the recent files menu with the most recent files.
        """
        self.recent_files_menu.clear()
        self.recent_files_menu.addAction('Clear Menu', self.clear_recent_files_menu)
        self.recent_files_menu.addSeparator()
        recent_files = self.get_recent_files()
        for file in recent_files:
            self.recent_files_menu.addAction(file, lambda checked, file=file: self.open_recent_file(file))

    def clear_recent_files_menu(self):
        """
        Clears the recent files menu.
        """
        self.set_recent_files([])
        self.update_recent_files_menu()

    def get_recent_files(self):
        """
        Retrieves the recent files from the settings.

        Returns:
            A list of recent files.
        """
        settings = qtc.QSettings('ERDC', 'ClearView')
        recent_files = settings.value('recent_files', [])
        if recent_files is None:
            recent_files = []
        return recent_files

    def set_recent_files(self, recent_files):
        """
        Sets the recent files in the settings.

        Args:
            recent_files (list): A list of recent files.
        """
        settings = qtc.QSettings('ERDC', 'ClearView')
        settings.setValue('recent_files', recent_files)

    def add_to_recent_files(self, file_path):
        """
        Adds a file to the recent files list.

        Args:
            file_path (str): The path to add.
        """
        recent_files = self.get_recent_files()
        if file_path in recent_files:
            recent_files.remove(file_path)
        recent_files.insert(0, file_path)
        # Keep only the 10 most recent files
        recent_files = recent_files[:10]
        self.set_recent_files(recent_files)

    def update_stats_table(self):
        """
        Updates the statistics table based on the available data.

        This method computes descriptive statistics for the data stored in the `data` attribute
        and populates the statistics table (`self.stats_table`) with the results.
        """
        if self.data is None:
            return

        self.stats = self.data.describe().reset_index()
        self.stats_table.setRowCount(len(self.stats))
        self.stats_table.setColumnCount(len(self.data.columns) + 1)

        header = ['']
        for col in self.data.columns:
            header.append(col)
        self.stats_table.setHorizontalHeaderLabels(header)

        # Define alignment flag
        alignment = qtc.Qt.AlignmentFlag.AlignCenter | qtc.Qt.AlignmentFlag.AlignVCenter

        for row in range(len(self.stats)):
            for col in range(len(self.data.columns) + 1):
                value = self.stats.iloc[row, col]
                try:
                    if col == 0:
                        value_text = str(value)
                    elif row == 0:
                        value_text = f'{int(value):d}'
                    else:
                        value_text = f'{value:.2f}'
                except ValueError:
                    value_text = str(value)
                item = qtw.QTableWidgetItem(value_text)
                item.setTextAlignment(alignment)
                self.stats_table.setItem(row, col, item)

        # Autofit the column widths
        self.stats_table.resizeColumnsToContents()

    def update_data_table(self):
        """
        Updates the data table with the current data.

        This method takes the current data stored in the `data` attribute and
        updates the `data_table` widget accordingly.
        """
        if self.data is not None:
            array_data = self.data.values

            # Handle both DatetimeIndex and numeric index (Julian days)
            if isinstance(self.data.index, pd.DatetimeIndex):
                datetime_index = self.data.index.to_series().dt.strftime('%m/%d/%Y %H:%M')
                index_strings = datetime_index.tolist()
                header = ['Date']
            else:
                # Numeric index (e.g., Julian days)
                index_strings = [f'{val:.4f}' for val in self.data.index]
                header = ['JDAY']

            for col in self.data.columns:
                header.append(col)

            number_rows, number_columns = array_data.shape
            self.data_table.setRowCount(number_rows)
            self.data_table.setColumnCount(number_columns + 1)
            self.data_table.setHorizontalHeaderLabels(header)

            # Define alignment flag
            alignment = qtc.Qt.AlignmentFlag.AlignCenter | qtc.Qt.AlignmentFlag.AlignVCenter

            for row in range(number_rows):
                for column in range(number_columns + 1):
                    if column == 0:
                        item = qtw.QTableWidgetItem(index_strings[row])
                        item.setTextAlignment(alignment)
                    else:
                        value = array_data[row, column - 1]
                        value_text = f'{value:.4f}'
                        item = qtw.QTableWidgetItem(value_text)
                        item.setTextAlignment(alignment)
                    self.data_table.setItem(row, column, item)
        # Autofit the column widths
        self.data_table.resizeColumnsToContents()

    def parse_year_csv(self, w2_control_file_path):
        """
        Parses the year from a CSV file and sets it as the year attribute.

        Args:
            w2_control_file_path (str): The file path to the CSV file.
        """
        rows = []
        with open(w2_control_file_path, 'r') as f:
            csv_reader = csv.reader(f)
            for row in csv_reader:
                rows.append(row)
        for i, row in enumerate(rows):
            if row[0].upper() == 'TMSTRT':
                self.year = int(rows[i + 1][2])
                self.start_year_input.setText(str(self.year))

    def parse_year_npt(self, w2_control_file_path):
        """
        Parses the year from an NPT file and sets it as the year attribute.

        Args:
            w2_control_file_path (str): The file path to the NPT file.
        """
        with open(w2_control_file_path, 'r') as f:
            lines = f.readlines()
        for i, line in enumerate(lines):
            line = line.strip().upper()
            if line.startswith('TMSTR') or line.startswith('TIME'):
                data_line = lines[i + 1]
                year_str = data_line[24:].strip()
                self.year = int(year_str)
                self.start_year_input.setText(str(self.year))

    def get_model_year(self):
        """
        Retrieves the model year from the CE-QUAL-W2 control file.
        """
        control_file_paths = [
            os.path.join(self.directory, 'w2_con.csv'),
            os.path.join(self.directory, '../w2_con.csv'),
            os.path.join(self.directory, 'w2_con.npt'),
            os.path.join(self.directory, '../w2_con.npt')
        ]

        w2_control_file_path = None
        w2_file_type = None

        for path in control_file_paths:
            if glob.glob(path):
                w2_control_file_path = path
                _, extension = os.path.splitext(path)
                w2_file_type = extension[1:].upper()
                break

        if w2_control_file_path is None:
            print('No control file found!')
            return

        print("w2_control_file_path =", w2_control_file_path)

        if w2_file_type == "CSV":
            self.parse_year_csv(w2_control_file_path)
        elif w2_file_type == "NPT":
            self.parse_year_npt(w2_control_file_path)

    def update_year(self, text):
        """
        Updates the year attribute based on the provided text.

        Args:
            text (str): The text representing the new year value.
        """
        try:
            self.year = int(text)
        except ValueError:
            self.year = self.DEFAULT_YEAR

    def update_filename(self, text):
        """
        Updates the filename attribute with the provided text.

        Args:
            text (str): The new filename text.
        """
        self.filename = text

    def browse_file(self):
        """
        Browse and process a selected file.

        This method opens a file dialog to allow the user to browse and select a file.
        """
        file_dialog = qtw.QFileDialog(self)
        file_dialog.setFileMode(qtw.QFileDialog.FileMode.ExistingFile)
        file_dialog.setNameFilters(['All Files (*.*)', 'CSV Files (*.csv)', 'NPT Files (*.npt)',
            'OPT Files (*.opt)', 'Excel Files (*.xlsx *.xls)', 'SQLite Files (*.db)'])
        if file_dialog.exec():
            self.file_path = file_dialog.selectedFiles()[0]
            self.directory, self.filename = os.path.split(self.file_path)
            self.filename_input.setText(self.filename)
            basefilename, extension = os.path.splitext(self.filename)

            # Add to recent files
            self.add_to_recent_files(self.file_path)

            if extension.lower() in ['.npt', '.opt']:
                self.data_columns = w2.get_data_columns_fixed_width(self.file_path)
                FILE_TYPE = 'ASCII'
            elif extension.lower() == '.csv':
                self.data_columns = w2.get_data_columns_csv(self.file_path)
                FILE_TYPE = 'ASCII'
            elif extension.lower() == '.db':
                FILE_TYPE = 'SQLITE'
            elif extension.lower() in ['.xlsx', '.xls']:
                FILE_TYPE = 'EXCEL'
            else:
                file_dialog.close()
                self.show_warning_dialog('Only *.csv, *.npt, *.opt, and *.db files are supported.')
                return

            self.get_model_year()

            try:
                if FILE_TYPE == 'ASCII':
                    self.data = w2.read(self.file_path, self.year, self.data_columns)
                elif FILE_TYPE == 'SQLITE':
                    self.data = w2.read_sqlite(self.file_path)
                elif FILE_TYPE == 'EXCEL':
                    self.data = w2.read_excel(self.file_path)
            except IOError:
                self.show_warning_dialog(f'An error occurred while opening {self.filename}')
                file_dialog.close()

        self.update_data_table()
        self.update_stats_table()

    def resize_canvas(self, fig_width, fig_height):
        """
        Resize canvas, converting figure width and height in inches to pixels.

        :param fig_width: Width of the figure in inches.
        :param fig_height: Height of the figure in inches.
        """
        default_dpi = mpl.rcParams['figure.dpi']
        canvas_width = int(default_dpi * fig_width)
        canvas_height = int(default_dpi * fig_height)
        self.canvas.resize(canvas_width, canvas_height)

    def clear_figure_and_canvas(self):
        self.canvas.figure.clear()
        self.figure.clear()
        self.figure.clf()

    def plot(self):
        # Check if data is available
        if self.data is None:
            return

        # Create the figure and canvas
        self.clear_figure_and_canvas()
        plot_scale_factor = 1.5
        canvas_height = plot_scale_factor * self.default_fig_height
        w2.plot(self.data, fig=self.figure, figsize=(self.default_fig_width, self.default_fig_height))
        self.resize_canvas(self.default_fig_width, canvas_height)

        # Draw the canvas and create or update the statistics table
        self.canvas.draw()
        self.update_stats_table()

    def multi_plot(self):
        # Check if data is available
        if self.data is None:
            return

        # Create the figure and canvas
        self.clear_figure_and_canvas()
        subplot_scale_factor = 2.0
        num_subplots = len(self.data.columns)
        multi_plot_fig_height = max(num_subplots * subplot_scale_factor, self.default_fig_height)
        w2.multi_plot(self.data, fig=self.figure, figsize=(self.default_fig_width, multi_plot_fig_height))
        self.resize_canvas(self.default_fig_width, multi_plot_fig_height)

        # Draw the canvas and create or update the statistics table
        self.canvas.draw()
        self.update_stats_table()

    def show_warning_dialog(self, message):
        """
        Displays a warning dialog with the given message.

        Args:
            message (str): The warning message to be displayed.
        """
        message_box = qtw.QMessageBox()
        message_box.setIcon(qtw.QMessageBox.Icon.Critical)
        message_box.setWindowTitle('Error')
        message_box.setText(message)
        message_box.exec()

    def table_cell_changed(self, item):
        """
        Handles the change in a table cell value.
        """
        if self.data is not None:
            row = item.row()
            col = item.column()
            value = item.text()

            try:
                if col == 0:
                    # Handle both datetime and numeric index types
                    if isinstance(self.data.index, pd.DatetimeIndex):
                        # Parse as datetime
                        new_index = pd.to_datetime(value, format='%m/%d/%Y %H:%M')
                    else:
                        # Parse as float (Julian day)
                        new_index = float(value)
                    # Note: Modifying the index in-place is complex;
                    # for now, just update data values
                else:
                    self.data.iloc[row, col - 1] = float(value)
            except ValueError:
                print('ValueError:', row, col, value)
            except IndexError:
                print('IndexError:', row, col, value)

    def save_to_sqlite(self, df: pd.DataFrame, database_path: str):
        """
        Saves the data to an SQLite database.
        """
        self.table_name, _ = os.path.splitext(self.filename)
        con = sqlite3.connect(database_path)
        df.to_sql(self.table_name, con, if_exists="replace", index=True)
        con.close()

    def save_data(self):
        """
        Saves the data to a selected file as an SQLite database.
        """
        default_filename = self.file_path + '.db'
        returned_path, _ = qtw.QFileDialog.getSaveFileName(
            self, "Save As", default_filename,
            "SQLite Files (*.db);; All Files (*)"
        )
        if not returned_path:
            return

        self.data_database_path = returned_path

        if self.data_database_path and self.data is not None:
            self.save_to_sqlite(self.data, self.data_database_path)
            self.update_stats_table()

    def save_stats(self):
        """
        Saves statistics to an SQLite database file.
        """
        default_filename = self.file_path + '_stats.db'
        returned_path, _ = qtw.QFileDialog.getSaveFileName(
            self, "Save As", default_filename,
            "SQLite Files (*.db);; All Files (*)"
        )
        if not returned_path:
            return

        self.stats_database_path = returned_path

        if self.stats_database_path and self.stats is not None:
            self.save_to_sqlite(self.stats, self.stats_database_path)
            self.update_stats_table()

    def parse_2x2_array(self, string):
        """
        Parse a 2D array from a string.

        :param string: The string representation of the array.
        :return: The NumPy array.
        """
        rows = string.split('\n')
        array = [row.split('\t') for row in rows]
        return np.array(array)

    def copy_data(self):
        """
        Copy the selected data from the current tab's table widget to the clipboard.
        """
        if self.tab_widget.currentIndex() == 1:
            table_widget = self.stats_table
        elif self.tab_widget.currentIndex() == 2:
            table_widget = self.data_table
        else:
            return

        selected = table_widget.selectedRanges()
        if selected:
            s = ''
            for row in range(selected[0].topRow(), selected[0].bottomRow() + 1):
                for col in range(selected[0].leftColumn(), selected[0].rightColumn() + 1):
                    s += str(table_widget.item(row, col).text()) + '\t'
                s = s.strip() + '\n'
            s = s.strip()
            qtw.QApplication.clipboard().setText(s)

    def paste_data(self):
        """
        Paste data from the clipboard into the selected cells of the current tab's table widget.
        """
        if self.tab_widget.currentIndex() == 1:
            table_widget = self.stats_table
        elif self.tab_widget.currentIndex() == 2:
            table_widget = self.data_table
        else:
            return

        selected = table_widget.selectedRanges()
        if selected:
            s = qtw.QApplication.clipboard().text()
            values = self.parse_2x2_array(s)
            nrows, ncols = values.shape
            maxcol = table_widget.columnCount()
            maxrow = table_widget.rowCount()

            top_row = selected[0].topRow()
            left_col = selected[0].leftColumn()

            for i, row in enumerate(range(nrows)):
                row = top_row + i
                for j, col in enumerate(range(ncols)):
                    col = left_col + j
                    if row < maxrow and col < maxcol:
                        table_widget.setItem(row, col, qtw.QTableWidgetItem(values[i][j]))


def main():
    """Main entry point for the ClearView application."""
    app = qtw.QApplication(sys.argv)
    app.setOrganizationName('ERDC')
    app.setApplicationName('ClearView')
    window = ClearView()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
