from __future__ import annotations

import unittest
from pathlib import Path

from smilei_typing.app_worker import check_namelist, configure_user_packages, visualize_namelist


NAMELIST = """
Main(
    geometry="2Dcartesian",
    grid_length=[10.0, 8.0],
    cell_length=[0.1, 0.1],
    timestep=0.05,
    simulation_time=10.0,
    number_of_patches=[4, 4],
    reference_angular_frequency_SI=2.0e15,
)

def slab(x, y):
    return 5.0 * ((x >= 3.0) & (x <= 4.0) & (y >= 2.0) & (y <= 6.0))

def coating(x, y):
    return 2.0 * ((x > 4.0) & (x <= 4.3) & (y >= 2.0) & (y <= 6.0))

Species(name="Au", number_density=slab)
Species(name="H", number_density=coating)
DiagFields(every=[0, 200, 20, 2, 1], flush_every=[100])
"""


class AppWorkerTests(unittest.TestCase):
    runtime = Path(__file__).resolve().parent / "runtime"

    @classmethod
    def setUpClass(cls) -> None:
        cls.runtime.mkdir(exist_ok=True)

    def test_check_and_visualize(self) -> None:
        root = self.runtime
        input_path = root / "input.py"
        input_path.write_text(NAMELIST, encoding="utf-8")

        checked = check_namelist(input_path)
        self.assertTrue(checked["ok"], checked)
        self.assertEqual(checked["geometry"], "2Dcartesian")
        self.assertEqual(checked["species"], ["Au", "H"])
        self.assertEqual(checked["grid_length"], [10.0, 8.0])
        self.assertEqual(checked["length_scales"]["normalized"], 1.0)
        self.assertIn("um", checked["length_scales"])
        species_locations = [item for item in checked["block_locations"] if item["type"] == "Species"]
        self.assertEqual([item["name"] for item in species_locations], ["Au", "H"])
        self.assertTrue(all(item["file"] == str(input_path.resolve()) for item in species_locations))
        self.assertTrue(all(isinstance(item["line"], int) for item in species_locations))
        checked_en = check_namelist(input_path, language="en")
        self.assertTrue(checked_en["summary"].startswith("Smilei Main diagnostics"))

        overlay = visualize_namelist(
            input_path,
            species=["Au", "H"],
            overlay=True,
            output_dir=root / "overlay",
            nx=100,
            ny=80,
        )
        self.assertTrue(overlay["ok"], overlay)
        self.assertEqual(len(overlay["images"]), 1)
        self.assertTrue(Path(overlay["images"][0]).is_file())

        separate = visualize_namelist(
            input_path,
            species=["Au", "H"],
            overlay=False,
            output_dir=root / "separate",
            length_unit="um",
            nx=100,
            ny=80,
        )
        self.assertTrue(separate["ok"], separate)
        self.assertEqual(len(separate["images"]), 2)

        custom_output = root / "custom" / "named-target.png"
        customized = visualize_namelist(
            input_path,
            species=["Au"],
            overlay=True,
            output_dir=root / "custom-temp",
            output_file=custom_output,
            length_unit="um",
            xlim=[0.4, 0.7],
            ylim=[0.25, 0.95],
            title="Custom target view",
            dpi=90,
            nx=80,
            ny=60,
        )
        self.assertTrue(customized["ok"], customized)
        self.assertEqual(customized["images"], [str(custom_output.resolve())])
        self.assertTrue(custom_output.is_file())
        self.assertEqual(customized["title"], "Custom target view")
        self.assertEqual(customized["dpi"], 90)
        self.assertEqual(customized["xlim"], [0.4, 0.7])
        self.assertEqual(customized["ylim"], [0.25, 0.95])

    def test_syntax_error_has_location(self) -> None:
        input_path = self.runtime / "broken.py"
        input_path.write_text("Main(geometry=\n", encoding="utf-8")
        result = check_namelist(input_path)
        self.assertFalse(result["ok"])
        self.assertEqual(result["error_type"], "SyntaxError")
        self.assertEqual(result["line"], 1)

    def test_smilei_runtime_variables_and_preprocess_are_supported(self) -> None:
        input_path = self.runtime / "preprocess.py"
        input_path.write_text(
            """
Main(geometry="2Dcartesian", grid_length=[4., 4.], cell_length=[0.1, 0.1],
     timestep=0.05, number_of_patches=[2, 2])
assert smilei_mpi_rank == 0
assert smilei_mpi_size == 1
assert smilei_omp_threads == 1
assert smilei_total_cores == 1
def preprocess():
    Species(name="created_in_preprocess", number_density=1.0)
""",
            encoding="utf-8",
        )
        result = check_namelist(input_path)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["species"], ["created_in_preprocess"])

    def test_user_package_directory_is_added_to_imports(self) -> None:
        package_root = self.runtime / "user-packages"
        package_root.mkdir(exist_ok=True)
        (package_root / "temporary_smilei_dependency.py").write_text("VALUE = 42\n", encoding="utf-8")
        import os

        os.environ["SMILEI_INSPECTOR_PACKAGES"] = str(package_root)
        self.assertEqual(configure_user_packages(), package_root.resolve())
        input_path = self.runtime / "external_import.py"
        input_path.write_text(
            """
from temporary_smilei_dependency import VALUE
assert VALUE == 42
Main(geometry="2Dcartesian", grid_length=[4., 4.], cell_length=[0.1, 0.1],
     timestep=0.05, number_of_patches=[2, 2])
""",
            encoding="utf-8",
        )
        result = check_namelist(input_path)
        self.assertTrue(result["ok"], result)

    def test_physical_unit_is_inferred_or_falls_back(self) -> None:
        with_wavelength = self.runtime / "wavelength.py"
        with_wavelength.write_text(
            NAMELIST.replace("reference_angular_frequency_SI=2.0e15,", "")
            + "\nwavelength_SI = 1.053e-6\n",
            encoding="utf-8",
        )
        inferred = visualize_namelist(
            with_wavelength,
            species=["Au"],
            overlay=True,
            output_dir=self.runtime / "inferred-unit",
            length_unit="um",
            nx=60,
            ny=40,
        )
        self.assertTrue(inferred["ok"], inferred)
        self.assertEqual(inferred["length_unit"], "um")
        self.assertTrue(inferred["warnings"])

        no_wavelength = self.runtime / "no-wavelength.py"
        no_wavelength.write_text(
            NAMELIST.replace("reference_angular_frequency_SI=2.0e15,", ""),
            encoding="utf-8",
        )
        fallback = visualize_namelist(
            no_wavelength,
            species=["Au"],
            overlay=True,
            output_dir=self.runtime / "fallback-unit",
            length_unit="um",
            nx=60,
            ny=40,
        )
        self.assertTrue(fallback["ok"], fallback)
        self.assertEqual(fallback["length_unit"], "normalized")


if __name__ == "__main__":
    unittest.main()
