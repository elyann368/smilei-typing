"""Minimal flat-target namelist for geometry visualization tests."""
import numpy as np


cell_length_x = 0.05
cell_length_y = 0.05
grid_length_x = 12.0
grid_length_y = 8.0
y_center = grid_length_y / 2.0
dt = 0.7 / np.sqrt(1.0 / cell_length_x**2 + 1.0 / cell_length_y**2)

x_start = 4.0
L_scale = 0.35
Au_thickness = 0.6
Au_thickness1 = 0.0
Au_L0 = 4.0
Au_theta_rad = 0.0
Au_L1 = Au_thickness
H_thickness = 0.18


def au_density(x, y):
    y_loc = y - y_center
    solid = (x >= x_start) & (x <= x_start + Au_thickness) & (np.abs(y_loc) <= Au_L0 / 2.0)
    pre = (x < x_start) & (x > x_start - 4.0 * L_scale) & (np.abs(y_loc) <= Au_L0 / 2.0)
    pre_density = 2.0 * np.exp((x - x_start) / L_scale)
    return np.where(solid, 2.0, np.where(pre, pre_density, 0.0))


def h_density(x, y):
    y_loc = y - y_center
    layer = (
        (x > x_start + Au_thickness)
        & (x <= x_start + Au_thickness + H_thickness)
        & (np.abs(y_loc) <= Au_L0 / 2.0)
    )
    return np.where(layer, 30.0, 0.0)


Main(
    geometry="2Dcartesian",
    cell_length=[cell_length_x, cell_length_y],
    grid_length=[grid_length_x, grid_length_y],
    number_of_patches=[16, 16],
    cluster_width=15,
    timestep=dt,
    simulation_time=5.0,
)

Species(name="Au_target", mass=197.0 * 1836.0, charge=25.0, number_density=au_density)
Species(name="Hydrogen", mass=1836.0, charge=1.0, number_density=h_density)
