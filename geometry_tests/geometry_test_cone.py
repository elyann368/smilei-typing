"""Minimal cone-target namelist for geometry visualization tests."""
import math
import numpy as np


cell_length_x = 0.05
cell_length_y = 0.05
grid_length_x = 18.0
grid_length_y = 12.0
y_center = grid_length_y / 2.0
dt = 0.7 / np.sqrt(1.0 / cell_length_x**2 + 1.0 / cell_length_y**2)

x_start = 4.0
L_scale = 0.35
Au_thickness = 0.45
Au_thickness1 = 0.25
Au_L0 = 3.2
Au_theta_rad = math.radians(14.0)
Au_L1 = 10.0
H_thickness = 0.18


def au_density(x, y):
    y_loc = y - y_center
    tan_theta = np.tan(Au_theta_rad)
    wall_width_y = Au_thickness1 / np.cos(Au_theta_rad)

    front = (
        (x >= x_start)
        & (x < x_start + Au_thickness)
        & (np.abs(y_loc) <= Au_L0 / 2.0 + (x - x_start) * tan_theta)
    )

    cone_x = (x >= x_start + Au_thickness) & (x <= x_start + Au_L1)
    centerline = Au_L0 / 2.0 - (wall_width_y - Au_thickness * tan_theta) + (x - x_start - Au_thickness) * tan_theta
    upper_wall = (y_loc >= centerline) & (y_loc <= centerline + wall_width_y)
    lower_wall = (y_loc <= -centerline) & (y_loc >= -centerline - wall_width_y)
    cone = cone_x & (upper_wall | lower_wall)

    pre = (x < x_start) & (x > x_start - 4.0 * L_scale) & (np.abs(y_loc) <= Au_L0 / 2.0)
    pre_density = 2.0 * np.exp((x - x_start) / L_scale)
    return np.where(front | cone, 2.0, np.where(pre, pre_density, 0.0))


def h_density(x, y):
    y_loc = y - y_center
    x0 = x_start + Au_thickness
    inner_radius = Au_L0 / 2.0 + Au_thickness * np.tan(Au_theta_rad) - Au_thickness1 / np.cos(Au_theta_rad)
    layer = (x > x0) & (x <= x0 + H_thickness) & (np.abs(y_loc) <= inner_radius)
    return np.where(layer, 30.0, 0.0)


Main(
    geometry="2Dcartesian",
    cell_length=[cell_length_x, cell_length_y],
    grid_length=[grid_length_x, grid_length_y],
    number_of_patches=[8, 16],
    cluster_width=15,
    timestep=dt,
    simulation_time=5.0,
)

Species(name="Au_target", mass=197.0 * 1836.0, charge=25.0, number_density=au_density)
Species(name="Hydrogen", mass=1836.0, charge=1.0, number_density=h_density)
