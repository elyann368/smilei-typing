"""Layered multi-species namelist for geometry visualization tests."""
import numpy as np


cell_length_x = 0.04
cell_length_y = 0.04
grid_length_x = 10.24
grid_length_y = 8.0
y_center = grid_length_y / 2.0
dt = 0.7 / np.sqrt(1.0 / cell_length_x**2 + 1.0 / cell_length_y**2)

x_start = 3.0
L_scale = 0.25
Au_thickness = 0.5
Au_thickness1 = 0.0
Au_L0 = 4.0
Au_theta_rad = 0.0
Au_L1 = Au_thickness
H_thickness = 0.15


def rectangle_density(x, y, x0, x1, half_height, value):
    y_loc = y - y_center
    inside = (x >= x0) & (x <= x1) & (np.abs(y_loc) <= half_height)
    return np.where(inside, value, 0.0)


def au_density(x, y):
    return rectangle_density(x, y, x_start, x_start + Au_thickness, Au_L0 / 2.0, 2.0)


def carbon_density(x, y):
    return rectangle_density(x, y, x_start + Au_thickness, x_start + Au_thickness + 0.25, Au_L0 / 2.0, 8.0)


def hydrogen_density(x, y):
    return rectangle_density(
        x,
        y,
        x_start + Au_thickness + 0.25,
        x_start + Au_thickness + 0.25 + H_thickness,
        Au_L0 / 2.0,
        30.0,
    )


def preplasma_electron_density(x, y):
    y_loc = y - y_center
    pre = (x < x_start) & (x > x_start - 4.0 * L_scale) & (np.abs(y_loc) <= Au_L0 / 2.0)
    return np.where(pre, 50.0 * np.exp((x - x_start) / L_scale), 0.0)


Main(
    geometry="2Dcartesian",
    cell_length=[cell_length_x, cell_length_y],
    grid_length=[grid_length_x, grid_length_y],
    number_of_patches=[16, 8],
    cluster_width=16,
    timestep=dt,
    simulation_time=5.0,
)

Species(name="Au_target", mass=197.0 * 1836.0, charge=25.0, number_density=au_density)
Species(name="Carbon_layer", mass=12.0 * 1836.0, charge=6.0, number_density=carbon_density)
Species(name="Hydrogen", mass=1836.0, charge=1.0, number_density=hydrogen_density)
Species(name="preplasma_electron", mass=1.0, charge=-1.0, number_density=preplasma_electron_density)
