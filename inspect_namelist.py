"""Run namelist checks and 2D target visualization.

This is a standalone check script. Keeping it separate from your actual
Smilei input file (e.g. input.py) avoids polluting the simulation namelist
with type-checking or visualization imports.

Usage:
    python inspect_namelist.py

If smilei_typing is not installed and is stored elsewhere, set PACKAGE_PARENT
to the folder that contains the smilei_typing/ package.
"""
import sys
from pathlib import Path


# If smilei_typing is not installed, set this to the parent folder of
# smilei_typing/. Example:
#   PACKAGE_PARENT = "/Users/xxx/smilei_pic/SmileiTyping"
PACKAGE_PARENT = None

if PACKAGE_PARENT is not None:
    sys.path.insert(0, str(Path(PACKAGE_PARENT).expanduser().resolve()))

import smilei_typing as sn


# ---------------------------------------------------------------------------
# Example 1: Check only (no plot)
# ---------------------------------------------------------------------------
sn.inspect_namelist("your_input.py", viz=False)


# ---------------------------------------------------------------------------
# Example 2: Check + plot with default settings
# ---------------------------------------------------------------------------
# sn.inspect_namelist("your_input.py", viz=True)


# ---------------------------------------------------------------------------
# Example 3: Check + plot with fine-grained control via viz tuple
#
# Tuple format: (species, nx, ny, output, length_unit, full_box)
# Pass None to keep the default for that slot.
# ---------------------------------------------------------------------------
# sn.inspect_namelist(
#     "your_input.py",
#     viz=(["Au_target", "Hydrogen"], None, None, "smilei_geometry_2d.png", "normalized", False),
# )


# ---------------------------------------------------------------------------
# Example 4: Physical units (um)
# ---------------------------------------------------------------------------
# sn.inspect_namelist(
#     "your_input.py",
#     viz=(["Au_target", "Hydrogen"], None, None, "smilei_geometry_2d_um.png", "um", False),
# )
