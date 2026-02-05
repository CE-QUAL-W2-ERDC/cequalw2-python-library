# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys
from unittest.mock import MagicMock

# -- Path setup --------------------------------------------------------------
# Add the src directory to sys.path so autodoc can find the cequalw2 package
sys.path.insert(0, os.path.abspath('../src'))


# -- Custom mock for matplotlib ----------------------------------------------
# matplotlib.pyplot.rcParams needs to support item assignment
class MockRcParams(dict):
    """Mock rcParams that supports item assignment."""
    def __getitem__(self, key):
        return None

    def __setitem__(self, key, value):
        pass

    def update(self, *args, **kwargs):
        pass


class MockPyplot(MagicMock):
    """Mock pyplot module with working rcParams."""
    rcParams = MockRcParams()


class MockMatplotlib(MagicMock):
    """Mock matplotlib module."""
    pyplot = MockPyplot()


# Install the mock before any imports
sys.modules['matplotlib'] = MockMatplotlib()
sys.modules['matplotlib.pyplot'] = MockPyplot()

# -- Project information -----------------------------------------------------
project = 'CE-QUAL-W2 Python Tools'
copyright = '2024, U.S. Army Engineer Research and Development Center'
author = 'Todd E. Steissberg, PhD, PE - Environmental Modeling Team, ERDC'
release = '1.0'
version = '1.0'

# -- General configuration ---------------------------------------------------
extensions = [
    'sphinx.ext.autodoc',           # Core autodoc functionality
    'sphinx.ext.napoleon',          # Support for Google and NumPy style docstrings
    'sphinx.ext.viewcode',          # Add links to source code
    'sphinx.ext.intersphinx',       # Link to other project's documentation
    'sphinx.ext.autosummary',       # Generate autodoc summaries
    'sphinx.ext.githubpages',       # Create .nojekyll file for GitHub Pages
]

# Templates path
templates_path = ['_templates']

# Patterns to exclude when looking for source files
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# The suffix of source filenames
source_suffix = '.rst'

# The master toctree document
master_doc = 'index'

# -- Options for HTML output -------------------------------------------------
html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']

# Theme options
html_theme_options = {
    'navigation_depth': 4,
    'collapse_navigation': False,
    'sticky_navigation': True,
    'includehidden': True,
    'titles_only': False,
}

# -- Autodoc configuration ---------------------------------------------------
# Document classes and functions in the order they appear in source
autodoc_member_order = 'bysource'

# Include both class docstring and __init__ docstring
autoclass_content = 'both'

# Default options for autodoc directives
autodoc_default_options = {
    'members': True,
    'member-order': 'bysource',
    'special-members': '__init__',
    'undoc-members': True,
    'exclude-members': '__weakref__',
    'show-inheritance': True,
}

# Mock imports for packages that may not be installed during doc build
# Note: matplotlib is manually mocked above to handle rcParams assignment
autodoc_mock_imports = [
    'pandas',
    'numpy',
    'seaborn',
    'h5py',
    'yaml',
    'holoviews',
    'hvplot',
    'bokeh',
    'panel',
    'openpyxl',
    'statsmodels',
]

# Type hints configuration
autodoc_typehints = 'both'
autodoc_typehints_format = 'short'

# -- Napoleon configuration --------------------------------------------------
# Napoleon is needed to support the mixed Google-style docstrings
napoleon_google_docstring = True
napoleon_numpy_docstring = True
napoleon_include_init_with_doc = True
napoleon_include_private_with_doc = False
napoleon_include_special_with_doc = True
napoleon_use_admonition_for_examples = True
napoleon_use_admonition_for_notes = True
napoleon_use_admonition_for_references = True
napoleon_use_ivar = False
napoleon_use_param = True
napoleon_use_rtype = True
napoleon_use_keyword = True
napoleon_attr_annotations = True

# -- Intersphinx configuration -----------------------------------------------
# Links to external documentation
intersphinx_mapping = {
    'python': ('https://docs.python.org/3', None),
    'pandas': ('https://pandas.pydata.org/docs/', None),
    'numpy': ('https://numpy.org/doc/stable/', None),
    'matplotlib': ('https://matplotlib.org/stable/', None),
}

# -- Autosummary configuration -----------------------------------------------
autosummary_generate = True
