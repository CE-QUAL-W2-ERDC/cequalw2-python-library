Quick Start Guide
=================

This guide will help you get started with the CE-QUAL-W2 Python Tools.

Reading Data
------------

Read a CE-QUAL-W2 time series file:

.. code-block:: python

   import cequalw2 as w2

   # Read a CSV file
   df = w2.read('inflow.csv', 2024, ['Flow', 'Temperature'])

   # Read a fixed-width file (.npt or .opt)
   df = w2.read_npt_opt('qin_br1.npt', ['QIN'], skiprows=3)

   # Read meteorological data
   df = w2.read_met('met.npt', 2024)

The universal ``read()`` function auto-detects file format based on extension
and content.

Plotting Data
-------------

Create visualizations of your data:

.. code-block:: python

   import cequalw2 as w2

   # Simple plot of a single variable
   fig = w2.simple_plot(df['Temperature'], ylabel='Temperature (C)')

   # Multi-variable plot
   fig = w2.plot(df, ylabel='Value')

   # Subplots for each variable
   fig = w2.multi_plot(df, ylabels=['Flow (m3/s)', 'Temp (C)'])

Interactive plots using holoviews/bokeh:

.. code-block:: python

   # Interactive plot (requires holoviews and bokeh)
   plot = w2.hv_plot(df, ylabel='Value')

   # Interactive multi-plot dashboard
   plot = w2.hv_multi_plot(df)

Date/Time Conversion
--------------------

Convert CE-QUAL-W2 day-of-year to datetime:

.. code-block:: python

   from cequalw2 import w2_datetime

   # Convert day-of-year list to datetime
   datetimes = w2_datetime.day_of_year_to_datetime(2024, [1.0, 1.5, 2.0])

   # Round datetime to nearest interval
   rounded = w2_datetime.round_time(my_datetime, round_to=3600)

Writing Data
------------

Export data in various formats:

.. code-block:: python

   import cequalw2 as w2

   # Write to HDF5
   w2.write_hdf('output.h5', df)

   # Write to CSV with Julian day column
   w2.write_csv('output.csv', df, 2024)

Report Generation
-----------------

Generate reports from model results:

.. code-block:: python

   from cequalw2 import w2_reports

   # Generate markdown report with plots
   w2_reports.generate_plots_report(plot_control_df, output_dir='reports/')
