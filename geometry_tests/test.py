import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from smilei_typing import Main

# 错误的 geometry → 立即报错
try:
    Main(geometry="4Dcartesian")
except Exception as e:
    print("[Expected error] geometry:", e)

# cluster_width 不整除 patch 单元格数 → 立即报错
try:
    Main(
        geometry="1Dcartesian",
        grid_length=[16.],
        cell_length=[0.01],
        number_of_patches=[64],
        cluster_width=3,  # 25 cells/patch, 3 不能整除 25
    )
    print("[BUG] cluster_width=3 should have failed!")
except Exception as e:
    print("[Expected error] cluster_width:", e)

# number_of_patches 不能整除 number_of_cells → 立即报错
try:
    Main(
        geometry="2Dcartesian",
        grid_length=[10., 20.],
        cell_length=[0.1, 0.1],  # 100 x 200 cells
        number_of_patches=[64, 64],  # 200 / 64 = 3.125, not integer
    )
    print("[BUG] number_of_patches should divide cells!")
except Exception as e:
    print("[Expected error] patches_divide_cells:", e)

# timestep 超过 CFL 限制 → 立即报错
try:
    Main(
        geometry="2Dcartesian",
        grid_length=[10., 20.],
        cell_length=[0.1, 0.1],
        number_of_patches=[4, 8],
        timestep=0.08,  # 2D CFL = 0.07071...
    )
    print("[BUG] timestep should satisfy CFL!")
except Exception as e:
    print("[Expected error] CFL:", e)

main = Main(
    geometry="2Dcartesian",
    grid_length=[10., 20.],
    cell_length=[0.1, 0.1],
    number_of_patches=[4, 8],
    timestep=0.05,
)

from smilei_typing import get_patch_grid_summary

patch_summary = get_patch_grid_summary(main)
assert patch_summary["cells_per_patch"] == [25, 25]


from smilei_typing import Species, ExternalField, Antenna, constant, gaussian, cosine, tgaussian

Species(
    name="electrons",
    charge=constant(-3., xvacuum=0.1),
    number_density=gaussian(10., xfwhm=0.3, xcenter=0.8),
    mean_velocity=[cosine(0.05, xnumber=2), 0., 0.],
    temperature=[1e-5, 2e-5, 2e-5],
)

ExternalField(field="Bx", profile=constant(0.1))

Antenna(
    field="Jz",
    space_profile=cosine(1.0, xnumber=2),
    time_profile=tgaussian(start=0., duration=10.),
)

print("All tests passed")
