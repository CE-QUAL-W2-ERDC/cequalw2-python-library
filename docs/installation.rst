Installation
============

Requirements
------------

* Python 3.9 or higher
* pip package manager

Dependencies
------------

The following packages are required:

* pandas
* numpy
* matplotlib
* seaborn
* h5py
* PyYAML

Optional dependencies for interactive visualization:

* holoviews
* hvplot
* bokeh
* panel

Install from Source
-------------------

Clone the repository and install in development mode:

.. code-block:: bash

   git clone https://github.com/CE-QUAL-W2/cequalw2-dev.git
   cd cequalw2-dev
   pip install -e .

Using Conda Environment
-----------------------

A conda environment file is provided:

.. code-block:: bash

   conda env create -f src/clearwater_20240801.yml
   conda activate clearwater

Verify Installation
-------------------

.. code-block:: python

   import cequalw2
   print(cequalw2.__doc__)
