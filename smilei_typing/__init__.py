"""
Smilei Typing
=============

Provides type hints, auto-completion, and runtime validation for Smilei PIC
simulation namelists in VS Code (via Pylance).

Language support
----------------
Default language is English. Call ``set_language("zh")`` to switch docstrings
and validation messages to Chinese.

Example
-------
>>> from smilei_typing import Main, Species, Laser, set_language
>>> set_language("zh")   # optional
>>> Main(
...     geometry="2Dcartesian",
...     grid_length=[10., 20.],
...     cell_length=[0.01, 0.01],
...     timestep=0.005,
...     simulation_time=15.,
...     number_of_patches=[64, 64],
... )
"""

from .i18n import set_language, get_language
from .blocks import (
    # Core blocks
    Main,
    LoadBalancing,
    MultipleDecomposition,
    Vectorization,
    MovingWindow,
    CurrentFilter,
    FieldFilter,
    # Species & particles
    Species,
    ParticleInjector,
    # Lasers
    Laser,
    LaserPlanar1D,
    LaserGaussian2D,
    LaserGaussian3D,
    LaserGaussianAM,
    LaserSmoothing2D,
    LaserSmoothing3D,
    LaserSmoothingPeriodic2D,
    LaserSmoothingPeriodic3D,
    LaserOffset,
    # Laser envelope
    LaserEnvelope,
    LaserEnvelopePlanar1D,
    LaserEnvelopeGaussian2D,
    LaserEnvelopeGaussian3D,
    LaserEnvelopeGaussianAM,
    # Fields & antennas
    ExternalField,
    PrescribedField,
    Antenna,
    # Walls & collisions
    PartWall,
    Collisions,
    RadiationReaction,
    MultiphotonBreitWheeler,
    # Diagnostics
    DiagScalar,
    DiagFields,
    DiagProbe,
    DiagParticleBinning,
    DiagScreen,
    DiagRadiationSpectrum,
    DiagTrackParticles,
    DiagNewParticles,
    DiagPerformances,
    # Checkpoints
    Checkpoints,
    # Profiles (commonly used)
    Profile,
    TimeSelection,
)
from .profiles import (
    constant,
    trapezoidal,
    gaussian,
    polygonal,
    cosine,
    polynomial,
    tconstant,
    ttrapezoidal,
    tgaussian,
    tpolygonal,
    tcosine,
    tpolynomial,
    tsin2plateau,
)
from .diagnostics import (
    format_main_diagnostics,
    get_main_diagnostics,
    get_patch_grid_summary,
    infer_target_window,
    inspect_namelist,
    load_namelist,
    prepare_matplotlib_cache,
    print_main_diagnostics,
    print_validation_errors,
    visualize_species_density_images_2d,
    visualize_species_density_2d,
)
from .registry import clear_registry, clear_validation_errors, get_blocks, get_validation_errors, latest_block

__version__ = "0.2.0"
__all__ = [
    "set_language",
    "get_language",
    "Main",
    "LoadBalancing",
    "MultipleDecomposition",
    "Vectorization",
    "MovingWindow",
    "CurrentFilter",
    "FieldFilter",
    "Species",
    "ParticleInjector",
    "Laser",
    "LaserPlanar1D",
    "LaserGaussian2D",
    "LaserGaussian3D",
    "LaserGaussianAM",
    "LaserSmoothing2D",
    "LaserSmoothing3D",
    "LaserSmoothingPeriodic2D",
    "LaserSmoothingPeriodic3D",
    "LaserOffset",
    "LaserEnvelope",
    "LaserEnvelopePlanar1D",
    "LaserEnvelopeGaussian2D",
    "LaserEnvelopeGaussian3D",
    "LaserEnvelopeGaussianAM",
    "ExternalField",
    "PrescribedField",
    "Antenna",
    "PartWall",
    "Collisions",
    "RadiationReaction",
    "MultiphotonBreitWheeler",
    "DiagScalar",
    "DiagFields",
    "DiagProbe",
    "DiagParticleBinning",
    "DiagScreen",
    "DiagRadiationSpectrum",
    "DiagTrackParticles",
    "DiagNewParticles",
    "DiagPerformances",
    "Checkpoints",
    "Profile",
    "TimeSelection",
    # Spatial profiles
    "constant",
    "trapezoidal",
    "gaussian",
    "polygonal",
    "cosine",
    "polynomial",
    # Temporal profiles
    "tconstant",
    "ttrapezoidal",
    "tgaussian",
    "tpolygonal",
    "tcosine",
    "tpolynomial",
    "tsin2plateau",
    # Diagnostics helpers
    "format_main_diagnostics",
    "get_main_diagnostics",
    "get_patch_grid_summary",
    "infer_target_window",
    "inspect_namelist",
    "load_namelist",
    "prepare_matplotlib_cache",
    "print_main_diagnostics",
    "print_validation_errors",
    "visualize_species_density_images_2d",
    "visualize_species_density_2d",
    "clear_registry",
    "clear_validation_errors",
    "get_blocks",
    "get_validation_errors",
    "latest_block",
]
