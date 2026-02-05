.. CE-QUAL-W2 Python Tools documentation master file

CE-QUAL-W2 Python Tools Documentation
=====================================

Welcome to the CE-QUAL-W2 Python Tools documentation. This package provides
a comprehensive set of functions and utilities for working with CE-QUAL-W2
hydrodynamic and water quality model data.

Overview
--------

The CE-QUAL-W2 Python Tools are developed by the Environmental Modeling Team at ERDC
(Engineer Research and Development Center), U.S. Army Corps of Engineers.
CE-QUAL-W2 is a two-dimensional, longitudinal/vertical hydrodynamic and
water quality model.

This Python package provides tools for:

* **Reading and writing** CE-QUAL-W2 input and output files (CSV, fixed-width, HDF5, SQLite, Excel)
* **Visualizing** time series data with matplotlib, seaborn, and holoviews
* **Date/time conversion** between CE-QUAL-W2's day-of-year format and Python datetime objects
* **Report generation** for model results
* **Statistical analysis** of model outputs

Quick Start
-----------

.. code-block:: python

   import cequalw2 as w2

   # Read a CE-QUAL-W2 time series file
   df = w2.read('model_output.csv', 2024, ['Temperature', 'DO'])

   # Plot the data
   fig = w2.plot(df, ylabel='Value')

Contents
--------

.. toctree::
   :maxdepth: 2
   :caption: User Guide

   installation
   quickstart

.. toctree::
   :maxdepth: 2
   :caption: API Reference

   api/modules

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
