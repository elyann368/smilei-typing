from __future__ import annotations

import unittest

from smilei_typing import DiagFields, DiagScalar, LoadBalancing, Main, Species, Vectorization
from smilei_typing.registry import clear_registry, get_blocks
from smilei_typing.validators import ValidationError


class TimeSelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        clear_registry()

    def test_all_official_list_forms_are_accepted(self) -> None:
        selections = [
            [10],
            [5, 10],
            [5, 100, 10],
            [5, 100, 10, 3],
            [5, 100, 10, 3, 2.5],
        ]
        for selection in selections:
            DiagScalar(every=selection)
            DiagFields(every=selection, flush_every=selection)

    def test_time_lists_are_supported_outside_diagnostics(self) -> None:
        LoadBalancing(every=[0, 500, 50])
        Vectorization(mode="adaptive", reconfigure_every=[10, 100, 20])
        Species(name="e", merge_every=[0, 100, 10])

    def test_invalid_length_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            DiagScalar(every=[])
        with self.assertRaises(ValidationError):
            DiagScalar(every=[0, 1, 2, 3, 4, 5])

    def test_repeat_must_be_an_integer(self) -> None:
        with self.assertRaises(ValidationError):
            DiagScalar(every=[0, 100, 10, 2.5])

    def test_negative_and_boolean_values_are_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            DiagScalar(every=[-1, 10])
        with self.assertRaises(ValidationError):
            DiagScalar(every=True)

    def test_cross_validation_failure_does_not_leave_a_ghost_block(self) -> None:
        with self.assertRaises(ValidationError):
            Main(
                geometry="2Dcartesian",
                grid_length=[10.0, 20.0],
                cell_length=[0.1, 0.1],
                number_of_patches=[64, 64],
            )
        Main(
            geometry="2Dcartesian",
            grid_length=[10.0, 20.0],
            cell_length=[0.1, 0.1],
            number_of_patches=[4, 8],
        )
        self.assertEqual(len(get_blocks("Main")), 1)


if __name__ == "__main__":
    unittest.main()
