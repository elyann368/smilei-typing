"""Smilei namelist block definitions with type hints and runtime validation."""
from __future__ import annotations

import inspect
from pathlib import Path
from typing import (
    Any,
    Callable,
    Dict,
    List,
    Literal,
    Optional,
    Sequence,
    Tuple,
    Union,
)

from . import i18n
from .validators import (
    ValidationError,
    in_range,
    is_callable,
    is_positive,
    is_power_of_2,
    is_profile,
    is_time_selection,
    is_type,
    list_of,
    one_of,
    optional,
    validate,
    validate_cfl_condition,
    validate_cluster_width,
    validate_patches_divide_cells,
    validate_patches_power_of_2,
)

# ---------------------------------------------------------------------------
# Base class
# ---------------------------------------------------------------------------

class SmileiBlock:
    """Base class for all Smilei namelist blocks."""

    def __init__(self, **kwargs: Any) -> None:
        self._params: Dict[str, Any] = kwargs
        self._source_file: Optional[str] = None
        self._source_line: Optional[int] = None
        package_root = Path(__file__).resolve().parent
        frame = inspect.currentframe()
        try:
            frame = frame.f_back if frame is not None else None
            while frame is not None:
                filename = Path(frame.f_code.co_filename).resolve()
                module_name = str(frame.f_globals.get("__name__", ""))
                is_internal_module = module_name == "smilei_typing" or module_name.startswith("smilei_typing.")
                if (
                    not is_internal_module
                    and filename != Path(__file__).resolve()
                    and package_root not in filename.parents
                ):
                    self._source_file = str(filename)
                    self._source_line = int(frame.f_lineno)
                    break
                frame = frame.f_back
        finally:
            del frame
        from .registry import register_block

        register_block(self)

    def __repr__(self) -> str:
        name = self.__class__.__name__
        args = ", ".join(f"{k}={v!r}" for k, v in self._params.items())
        return f"{name}({args})"

    def __getitem__(self, key: str) -> Any:
        return self._params[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self._params.get(key, default)


# ---------------------------------------------------------------------------
# Helper type aliases
# ---------------------------------------------------------------------------

Profile = Union[float, Callable[..., Any], str]
TimeSelection = Union[int, float, Sequence[Union[int, float]]]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

@validate(
    rules={
        "geometry": [is_type(str), one_of("1Dcartesian", "2Dcartesian", "3Dcartesian", "AMcylindrical")],
        "interpolation_order": [is_type(int), one_of(1, 2, 4)],
        "interpolator": [is_type(str), one_of("momentum-conserving", "wt")],
        "grid_length": [list_of(is_type(int, float), min_length=1, max_length=3)],
        "number_of_cells": [list_of(is_type(int), min_length=1, max_length=3)],
        "cell_length": [list_of(is_type(float, int), min_length=1, max_length=3)],
        "simulation_time": [is_type(float, int), is_positive()],
        "number_of_timesteps": [is_type(int), is_positive()],
        "timestep": [is_type(float, int), is_positive()],
        "timestep_over_CFL": [is_type(float, int), is_positive()],
        "gpu_computing": [is_type(bool)],
        "number_of_patches": [list_of(is_power_of_2(), min_length=1, max_length=3)],
        "patch_arrangement": [is_type(str), one_of("hilbertian", "linearized_XY", "linearized_XYZ", "linearized_YX", "linearized_ZYX")],
        "cluster_width": [is_type(int), is_positive()],
        "maxwell_solver": [is_type(str), one_of("Yee", "M4", "Cowan", "Grassi", "Lehe", "Bouchard", "Terzani")],
        "solve_poisson": [is_type(bool)],
        "poisson_max_iteration": [is_type(int), is_positive()],
        "poisson_max_error": [is_type(float, int), is_positive()],
        "solve_relativistic_poisson": [is_type(bool)],
        "relativistic_poisson_max_iteration": [is_type(int), is_positive()],
        "relativistic_poisson_max_error": [is_type(float, int), is_positive()],
        "time_fields_frozen": [is_type(float, int), is_positive(allow_zero=True)],
        "reference_angular_frequency_SI": [is_type(float, int), is_positive(allow_zero=True)],
        "print_every": [is_type(int), is_positive()],
        "print_expected_disk_usage": [is_type(bool)],
        "random_seed": [is_type(int)],
        "number_of_AM": [is_type(int), is_positive()],
        "number_of_AM_classical_Poisson_solver": [is_type(int), is_positive()],
        "number_of_AM_relativistic_field_initialization": [is_type(int), is_positive()],
        "use_BTIS3_interpolation": [is_type(bool)],
        "custom_oversize": [is_type(int), is_positive()],
    },
    cross=[validate_cfl_condition, validate_cluster_width, validate_patches_power_of_2, validate_patches_divide_cells],
)
class Main(SmileiBlock):
    """Main simulation block / 主模拟参数块"""

    def __init__(
        self,
        *,
        geometry: Literal["1Dcartesian", "2Dcartesian", "3Dcartesian", "AMcylindrical"] = "1Dcartesian",
        interpolation_order: Literal[1, 2, 4] = 2,
        interpolator: Literal["momentum-conserving", "wt"] = "momentum-conserving",
        grid_length: Optional[Sequence[float]] = None,
        number_of_cells: Optional[Sequence[int]] = None,
        cell_length: Optional[Sequence[float]] = None,
        simulation_time: Optional[float] = None,
        number_of_timesteps: Optional[int] = None,
        timestep: Optional[float] = None,
        timestep_over_CFL: Optional[float] = None,
        gpu_computing: bool = False,
        number_of_patches: Optional[Sequence[int]] = None,
        patch_arrangement: Literal["hilbertian", "linearized_XY", "linearized_XYZ", "linearized_YX", "linearized_ZYX"] = "hilbertian",
        cluster_width: Optional[int] = None,
        maxwell_solver: Literal["Yee", "M4", "Cowan", "Grassi", "Lehe", "Bouchard", "Terzani"] = "Yee",
        solve_poisson: bool = True,
        poisson_max_iteration: int = 50000,
        poisson_max_error: float = 1e-14,
        solve_relativistic_poisson: bool = False,
        relativistic_poisson_max_iteration: int = 50000,
        relativistic_poisson_max_error: float = 1e-22,
        EM_boundary_conditions: Optional[Sequence[Sequence[str]]] = None,
        EM_boundary_conditions_k: Optional[Sequence[Sequence[float]]] = None,
        number_of_pml_cells: Optional[Sequence[Sequence[int]]] = None,
        pml_sigma: Optional[Sequence[Profile]] = None,
        pml_kappa: Optional[Sequence[Profile]] = None,
        time_fields_frozen: float = 0.0,
        reference_angular_frequency_SI: float = 0.0,
        print_every: Optional[int] = None,
        print_expected_disk_usage: bool = True,
        random_seed: int = 0,
        number_of_AM: int = 2,
        number_of_AM_classical_Poisson_solver: int = 1,
        number_of_AM_relativistic_field_initialization: int = 1,
        use_BTIS3_interpolation: bool = False,
        custom_oversize: int = 2,
    ) -> None:
        super().__init__(
            geometry=geometry,
            interpolation_order=interpolation_order,
            interpolator=interpolator,
            grid_length=grid_length,
            number_of_cells=number_of_cells,
            cell_length=cell_length,
            simulation_time=simulation_time,
            number_of_timesteps=number_of_timesteps,
            timestep=timestep,
            timestep_over_CFL=timestep_over_CFL,
            gpu_computing=gpu_computing,
            number_of_patches=number_of_patches,
            patch_arrangement=patch_arrangement,
            cluster_width=cluster_width,
            maxwell_solver=maxwell_solver,
            solve_poisson=solve_poisson,
            poisson_max_iteration=poisson_max_iteration,
            poisson_max_error=poisson_max_error,
            solve_relativistic_poisson=solve_relativistic_poisson,
            relativistic_poisson_max_iteration=relativistic_poisson_max_iteration,
            relativistic_poisson_max_error=relativistic_poisson_max_error,
            EM_boundary_conditions=EM_boundary_conditions,
            EM_boundary_conditions_k=EM_boundary_conditions_k,
            number_of_pml_cells=number_of_pml_cells,
            pml_sigma=pml_sigma,
            pml_kappa=pml_kappa,
            time_fields_frozen=time_fields_frozen,
            reference_angular_frequency_SI=reference_angular_frequency_SI,
            print_every=print_every,
            print_expected_disk_usage=print_expected_disk_usage,
            random_seed=random_seed,
            number_of_AM=number_of_AM,
            number_of_AM_classical_Poisson_solver=number_of_AM_classical_Poisson_solver,
            number_of_AM_relativistic_field_initialization=number_of_AM_relativistic_field_initialization,
            use_BTIS3_interpolation=use_BTIS3_interpolation,
            custom_oversize=custom_oversize,
        )


# ---------------------------------------------------------------------------
# LoadBalancing
# ---------------------------------------------------------------------------

@validate(
    rules={
        "initial_balance": [is_type(bool)],
        "every": [is_time_selection()],
        "cell_load": [is_type(float, int), is_positive()],
        "frozen_particle_load": [is_type(float, int), is_positive(allow_zero=True)],
    },
)
class LoadBalancing(SmileiBlock):
    """Load balancing parameters / 负载均衡参数"""

    def __init__(
        self,
        *,
        initial_balance: bool = True,
        every: TimeSelection = 150,
        cell_load: float = 1.0,
        frozen_particle_load: float = 0.1,
    ) -> None:
        super().__init__(
            initial_balance=initial_balance,
            every=every,
            cell_load=cell_load,
            frozen_particle_load=frozen_particle_load,
        )


# ---------------------------------------------------------------------------
# MultipleDecomposition
# ---------------------------------------------------------------------------

@validate(
    rules={
        "region_ghost_cells": [is_type(int), is_positive()],
    },
)
class MultipleDecomposition(SmileiBlock):
    """Single-domain multiple decomposition (SDMD) / 单域多重分解(SDMD)"""

    def __init__(
        self,
        *,
        region_ghost_cells: int = 2,
    ) -> None:
        super().__init__(region_ghost_cells=region_ghost_cells)


# ---------------------------------------------------------------------------
# Vectorization
# ---------------------------------------------------------------------------

@validate(
    rules={
        "mode": [is_type(str), one_of("off", "on", "adaptive")],
        "reconfigure_every": [is_time_selection()],
        "initial_mode": [is_type(str), one_of("off", "on")],
    },
)
class Vectorization(SmileiBlock):
    """SIMD vectorization control / SIMD向量化控制"""

    def __init__(
        self,
        *,
        mode: Literal["off", "on", "adaptive"] = "off",
        reconfigure_every: TimeSelection = 20,
        initial_mode: Literal["off", "on"] = "off",
    ) -> None:
        super().__init__(
            mode=mode,
            reconfigure_every=reconfigure_every,
            initial_mode=initial_mode,
        )


# ---------------------------------------------------------------------------
# MovingWindow
# ---------------------------------------------------------------------------

@validate(
    rules={
        "time_start": [is_type(float, int), is_positive(allow_zero=True)],
        "velocity_x": [is_type(float, int), in_range(0.0, 1.0)],
        "number_of_additional_shifts": [is_type(int), is_positive(allow_zero=True)],
        "additional_shifts_time": [is_type(float, int), is_positive(allow_zero=True)],
    },
)
class MovingWindow(SmileiBlock):
    """Moving window parameters / 移动窗口参数"""

    def __init__(
        self,
        *,
        time_start: float = 0.0,
        velocity_x: float = 1.0,
        number_of_additional_shifts: int = 0,
        additional_shifts_time: float = 0.0,
    ) -> None:
        super().__init__(
            time_start=time_start,
            velocity_x=velocity_x,
            number_of_additional_shifts=number_of_additional_shifts,
            additional_shifts_time=additional_shifts_time,
        )


# ---------------------------------------------------------------------------
# CurrentFilter
# ---------------------------------------------------------------------------

@validate(
    rules={
        "model": [is_type(str), one_of("binomial", "customFIR")],
        "passes": [list_of(is_type(int))],
        "kernelFIR": [list_of(is_type(float, int))],
    },
)
class CurrentFilter(SmileiBlock):
    """Current filtering parameters / 电流滤波参数"""

    def __init__(
        self,
        *,
        model: Literal["binomial", "customFIR"] = "binomial",
        passes: Sequence[int] = (0,),
        kernelFIR: Sequence[float] = (0.25, 0.5, 0.25),
    ) -> None:
        super().__init__(
            model=model,
            passes=list(passes),
            kernelFIR=list(kernelFIR),
        )


# ---------------------------------------------------------------------------
# FieldFilter
# ---------------------------------------------------------------------------

@validate(
    rules={
        "model": [is_type(str), one_of("Friedman")],
        "theta": [is_type(float, int), in_range(0.0, 1.0)],
    },
)
class FieldFilter(SmileiBlock):
    """Field filtering parameters / 场滤波参数"""

    def __init__(
        self,
        *,
        model: Literal["Friedman"] = "Friedman",
        theta: float = 0.0,
    ) -> None:
        super().__init__(model=model, theta=theta)


# ---------------------------------------------------------------------------
# Species
# ---------------------------------------------------------------------------

@validate(
    rules={
        "name": [is_type(str)],
        "position_initialization": [is_type(str)],
        "regular_number": [optional(list_of(is_type(int)))],
        "momentum_initialization": [is_type(str), one_of("maxwell-juettner", "rectangular", "cold")],
        "particles_per_cell": [is_profile()],  # float or profile
        "mass": [is_type(float, int), is_positive(allow_zero=True)],
        "atomic_number": [is_type(int), in_range(0, 100, high_inclusive=True)],
        "maximum_charge_state": [is_type(int), is_positive(allow_zero=True)],
        "number_density": [optional(is_profile())],
        "charge_density": [optional(is_profile())],
        "charge": [is_profile()],
        "mean_velocity": [optional(list_of(is_type(float, int, Callable), min_length=1, max_length=3))],
        "mean_velocity_AM": [optional(list_of(is_type(float, int, Callable), min_length=1, max_length=3))],
        "temperature": [optional(list_of(is_type(float, int, Callable), min_length=1, max_length=3))],
        "boundary_conditions": [optional(list_of(list_of(is_type(str))))],
        "thermal_boundary_temperature": [optional(list_of(is_type(float, int, Callable)))],
        "thermal_boundary_velocity": [optional(list_of(is_type(float, int, Callable)))],
        "time_frozen": [is_type(float, int), is_positive(allow_zero=True)],
        "ionization_model": [is_type(str), one_of("none", "tunnel", "tunnel_full_PPT", "tunnel_envelope_averaged", "from_rate")],
        "bsi_model": [is_type(str), one_of("none", "Tong_Lin", "KAG")],
        "ionization_rate": [optional(is_callable())],
        "ionization_electrons": [optional(is_type(str))],
        "is_test": [is_type(bool)],
        "pusher": [is_type(str), one_of("boris", "borisnr", "vay", "higueracary", "norm", "ponderomotive_boris", "borisBTIS3", "ponderomotive_borisBTIS3")],
        "radiation_model": [is_type(str), one_of("none", "Landau-Lifshitz", "ll", "corrected-Landau-Lifshitz", "cll", "Niel", "Monte-Carlo", "mc")],
        "radiation_photon_species": [optional(is_type(str))],
        "radiation_photon_sampling": [is_type(int), is_positive()],
        "radiation_max_emissions": [is_type(int), is_positive()],
        "radiation_photon_gamma_threshold": [is_type(float, int), is_positive()],
        "relativistic_field_initialization": [is_type(bool)],
        "multiphoton_Breit_Wheeler": [optional(list_of(is_type(str)))],
        "multiphoton_Breit_Wheeler_sampling": [list_of(is_type(int), length=2)],
        "keep_interpolated_fields": [list_of(is_type(str))],
        "merging_method": [is_type(str), one_of("none", "vranic_cartesian", "vranic_spherical")],
        "merge_every": [is_time_selection()],
        "merge_min_particles_per_cell": [is_type(int), is_positive()],
        "merge_max_packet_size": [is_type(int), is_positive()],
        "merge_min_packet_size": [is_type(int), in_range(4, None)],
        "merge_momentum_cell_size": [list_of(is_type(int), length=3)],
        "merge_discretization_scale": [is_type(str), one_of("linear", "log")],
        "merge_min_momentum": [is_type(float, int), is_positive()],
        "merge_min_momentum_cell_length": [list_of(is_type(float, int), length=3)],
        "merge_accumulation_correction": [is_type(bool)],
    },
)
class Species(SmileiBlock):
    """Particle species definition / 粒子种类定义"""

    def __init__(
        self,
        *,
        name: str,
        position_initialization: str = "random",
        regular_number: Optional[Sequence[int]] = None,
        momentum_initialization: Literal["maxwell-juettner", "rectangular", "cold"] = "maxwell-juettner",
        particles_per_cell: Profile = 100,
        mass: float = 1.0,
        atomic_number: int = 0,
        maximum_charge_state: int = 0,
        number_density: Optional[Profile] = None,
        charge_density: Optional[Profile] = None,
        charge: Profile = -1.0,
        mean_velocity: Optional[Sequence[Profile]] = None,
        mean_velocity_AM: Optional[Sequence[Profile]] = None,
        temperature: Optional[Sequence[Profile]] = None,
        boundary_conditions: Optional[Sequence[Sequence[str]]] = None,
        thermal_boundary_temperature: Optional[Sequence[Profile]] = None,
        thermal_boundary_velocity: Optional[Sequence[Profile]] = None,
        time_frozen: float = 0.0,
        ionization_model: Literal["none", "tunnel", "tunnel_full_PPT", "tunnel_envelope_averaged", "from_rate"] = "none",
        bsi_model: Literal["none", "Tong_Lin", "KAG"] = "none",
        ionization_rate: Optional[Callable[..., Any]] = None,
        ionization_electrons: Optional[str] = None,
        is_test: bool = False,
        pusher: Literal["boris", "borisnr", "vay", "higueracary", "norm", "ponderomotive_boris", "borisBTIS3", "ponderomotive_borisBTIS3"] = "boris",
        radiation_model: Literal["none", "Landau-Lifshitz", "ll", "corrected-Landau-Lifshitz", "cll", "Niel", "Monte-Carlo", "mc"] = "none",
        radiation_photon_species: Optional[str] = None,
        radiation_photon_sampling: int = 1,
        radiation_max_emissions: int = 10,
        radiation_photon_gamma_threshold: float = 2.0,
        relativistic_field_initialization: bool = False,
        multiphoton_Breit_Wheeler: Optional[Sequence[str]] = None,
        multiphoton_Breit_Wheeler_sampling: Sequence[int] = (1, 1),
        keep_interpolated_fields: Sequence[str] = (),
        merging_method: Literal["none", "vranic_cartesian", "vranic_spherical"] = "none",
        merge_every: TimeSelection = 0,
        merge_min_particles_per_cell: int = 4,
        merge_max_packet_size: int = 4,
        merge_min_packet_size: int = 4,
        merge_momentum_cell_size: Sequence[int] = (16, 16, 16),
        merge_discretization_scale: Literal["linear", "log"] = "linear",
        merge_min_momentum: float = 1e-5,
        merge_min_momentum_cell_length: Sequence[float] = (1e-10, 1e-10, 1e-10),
        merge_accumulation_correction: bool = True,
    ) -> None:
        super().__init__(
            name=name,
            position_initialization=position_initialization,
            regular_number=regular_number,
            momentum_initialization=momentum_initialization,
            particles_per_cell=particles_per_cell,
            mass=mass,
            atomic_number=atomic_number,
            maximum_charge_state=maximum_charge_state,
            number_density=number_density,
            charge_density=charge_density,
            charge=charge,
            mean_velocity=mean_velocity,
            mean_velocity_AM=mean_velocity_AM,
            temperature=temperature,
            boundary_conditions=boundary_conditions,
            thermal_boundary_temperature=thermal_boundary_temperature,
            thermal_boundary_velocity=thermal_boundary_velocity,
            time_frozen=time_frozen,
            ionization_model=ionization_model,
            bsi_model=bsi_model,
            ionization_rate=ionization_rate,
            ionization_electrons=ionization_electrons,
            is_test=is_test,
            pusher=pusher,
            radiation_model=radiation_model,
            radiation_photon_species=radiation_photon_species,
            radiation_photon_sampling=radiation_photon_sampling,
            radiation_max_emissions=radiation_max_emissions,
            radiation_photon_gamma_threshold=radiation_photon_gamma_threshold,
            relativistic_field_initialization=relativistic_field_initialization,
            multiphoton_Breit_Wheeler=multiphoton_Breit_Wheeler,
            multiphoton_Breit_Wheeler_sampling=list(multiphoton_Breit_Wheeler_sampling),
            keep_interpolated_fields=list(keep_interpolated_fields),
            merging_method=merging_method,
            merge_every=merge_every,
            merge_min_particles_per_cell=merge_min_particles_per_cell,
            merge_max_packet_size=merge_max_packet_size,
            merge_min_packet_size=merge_min_packet_size,
            merge_momentum_cell_size=list(merge_momentum_cell_size),
            merge_discretization_scale=merge_discretization_scale,
            merge_min_momentum=merge_min_momentum,
            merge_min_momentum_cell_length=list(merge_min_momentum_cell_length),
            merge_accumulation_correction=merge_accumulation_correction,
        )


# ---------------------------------------------------------------------------
# ParticleInjector
# ---------------------------------------------------------------------------

@validate(
    rules={
        "name": [optional(is_type(str))],
        "species": [is_type(str)],
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")],
        "time_envelope": [is_callable()],
        "position_initialization": [is_type(str)],
        "momentum_initialization": [is_type(str)],
        "mean_velocity": [optional(list_of(is_type(float, int, Callable), min_length=1, max_length=3))],
        "temperature": [optional(list_of(is_type(float, int, Callable), min_length=1, max_length=3))],
        "particles_per_cell": [optional(is_profile())],
        "number_density": [optional(is_profile())],
        "charge_density": [optional(is_profile())],
        "regular_number": [optional(list_of(is_type(int)))],
    },
)
class ParticleInjector(SmileiBlock):
    """Particle injector definition / 粒子注入器定义"""

    def __init__(
        self,
        *,
        name: Optional[str] = None,
        species: str,
        box_side: Literal["xmin", "xmax", "ymin", "ymax", "zmin", "zmax"] = "xmin",
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        position_initialization: str = "species",
        momentum_initialization: str = "species",
        mean_velocity: Optional[Sequence[Profile]] = None,
        temperature: Optional[Sequence[Profile]] = None,
        particles_per_cell: Optional[Profile] = None,
        number_density: Optional[Profile] = None,
        charge_density: Optional[Profile] = None,
        regular_number: Optional[Sequence[int]] = None,
    ) -> None:
        super().__init__(
            name=name,
            species=species,
            box_side=box_side,
            time_envelope=time_envelope,
            position_initialization=position_initialization,
            momentum_initialization=momentum_initialization,
            mean_velocity=mean_velocity,
            temperature=temperature,
            particles_per_cell=particles_per_cell,
            number_density=number_density,
            charge_density=charge_density,
            regular_number=regular_number,
        )


# ---------------------------------------------------------------------------
# Lasers
# ---------------------------------------------------------------------------

@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")],
        "space_time_profile": [optional(list_of(is_callable(), length=2))],
        "space_time_profile_AM": [optional(list_of(is_callable()))],
        "omega": [is_type(float, int), is_positive()],
        "chirp_profile": [is_callable()],
        "time_envelope": [is_callable()],
        "space_envelope": [list_of(is_profile())],
        "phase": [list_of(is_profile())],
        "delay_phase": [list_of(is_type(float, int), length=2)],
    },
)
class Laser(SmileiBlock):
    """Generic laser definition / 通用激光定义"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax", "ymin", "ymax", "zmin", "zmax"] = "xmin",
        space_time_profile: Optional[Sequence[Callable[..., Any]]] = None,
        space_time_profile_AM: Optional[Sequence[Callable[..., Any]]] = None,
        omega: float = 1.0,
        chirp_profile: Callable[..., Any] = lambda t: 1.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        space_envelope: Sequence[Profile] = (1.0, 0.0),
        phase: Sequence[Profile] = (0.0, 0.0),
        delay_phase: Sequence[float] = (0.0, 0.0),
    ) -> None:
        super().__init__(
            box_side=box_side,
            space_time_profile=space_time_profile,
            space_time_profile_AM=space_time_profile_AM,
            omega=omega,
            chirp_profile=chirp_profile,
            time_envelope=time_envelope,
            space_envelope=list(space_envelope),
            phase=list(phase),
            delay_phase=list(delay_phase),
        )


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax")],
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "omega": [is_type(float, int), is_positive()],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), in_range(-1.0, 1.0)],
        "time_envelope": [is_callable()],
        "phase_offset": [is_type(float, int)],
    },
)
class LaserPlanar1D(SmileiBlock):
    """1D planar laser / 一维平面激光"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax"] = "xmin",
        a0: float = 1.0,
        omega: float = 1.0,
        polarization_phi: float = 0.0,
        ellipticity: float = 0.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        phase_offset: float = 0.0,
    ) -> None:
        super().__init__(
            box_side=box_side,
            a0=a0,
            omega=omega,
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
            time_envelope=time_envelope,
            phase_offset=phase_offset,
        )


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax")],
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "omega": [is_type(float, int), is_positive()],
        "focus": [list_of(is_type(float, int), length=2)],
        "waist": [is_type(float, int), is_positive()],
        "incidence_angle": [is_type(float, int)],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), in_range(-1.0, 1.0)],
        "time_envelope": [is_callable()],
        "phase_offset": [is_type(float, int)],
    },
)
class LaserGaussian2D(SmileiBlock):
    """2D Gaussian laser / 二维高斯激光"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax", "ymin", "ymax"] = "xmin",
        a0: float = 1.0,
        omega: float = 1.0,
        focus: Sequence[float] = (50.0, 40.0),
        waist: float = 3.0,
        incidence_angle: float = 0.0,
        polarization_phi: float = 0.0,
        ellipticity: float = 0.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        phase_offset: float = 0.0,
    ) -> None:
        super().__init__(
            box_side=box_side,
            a0=a0,
            omega=omega,
            focus=list(focus),
            waist=waist,
            incidence_angle=incidence_angle,
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
            time_envelope=time_envelope,
            phase_offset=phase_offset,
        )


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")],
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "omega": [is_type(float, int), is_positive()],
        "focus": [list_of(is_type(float, int), length=3)],
        "waist": [is_type(float, int), is_positive()],
        "incidence_angle": [list_of(is_type(float, int), length=2)],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), in_range(-1.0, 1.0)],
        "time_envelope": [is_callable()],
        "phase_offset": [is_type(float, int)],
    },
)
class LaserGaussian3D(SmileiBlock):
    """3D Gaussian laser / 三维高斯激光"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax", "ymin", "ymax", "zmin", "zmax"] = "xmin",
        a0: float = 1.0,
        omega: float = 1.0,
        focus: Sequence[float] = (50.0, 40.0, 40.0),
        waist: float = 3.0,
        incidence_angle: Sequence[float] = (0.0, 0.0),
        polarization_phi: float = 0.0,
        ellipticity: float = 0.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        phase_offset: float = 0.0,
    ) -> None:
        super().__init__(
            box_side=box_side,
            a0=a0,
            omega=omega,
            focus=list(focus),
            waist=waist,
            incidence_angle=list(incidence_angle),
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
            time_envelope=time_envelope,
            phase_offset=phase_offset,
        )


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax")],
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "omega": [is_type(float, int), is_positive()],
        "focus": [list_of(is_type(float, int), length=1)],
        "waist": [is_type(float, int), is_positive()],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), in_range(-1.0, 1.0)],
        "time_envelope": [is_callable()],
    },
)
class LaserGaussianAM(SmileiBlock):
    """Gaussian laser for AM cylindrical / AM圆柱高斯激光"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax"] = "xmin",
        a0: float = 1.0,
        omega: float = 1.0,
        focus: Sequence[float] = (50.0,),
        waist: float = 3.0,
        polarization_phi: float = 0.0,
        ellipticity: float = 0.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
    ) -> None:
        super().__init__(
            box_side=box_side,
            a0=a0,
            omega=omega,
            focus=list(focus),
            waist=waist,
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
            time_envelope=time_envelope,
        )


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax")],
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "omega": [is_type(float, int), is_positive()],
        "focus": [optional(list_of(is_type(float, int), length=2))],
        "incidence_angle": [is_type(float, int)],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int)],
        "phase_zero": [is_type(float, int)],
        "Lf": [is_type(float, int), is_positive()],
        "fnumber": [is_type(float, int), is_positive()],
        "N": [is_type(int), is_positive()],
        "rpp_random_seed": [optional(is_type(int))],
        "temporal_smoothing": [optional(is_type(str))],
        "temporal_smoothing_random_seed": [is_type(int)],
        "omega_m": [is_type(float, int), is_positive(allow_zero=True)],
        "modulation_depth": [is_type(int), is_positive(allow_zero=True)],
        "rpp_per_mode": [is_type(bool)],
        "rpp_seed_per_mode": [list_of(is_type(int))],
        "omega_m_trans": [is_type(float, int), is_positive(allow_zero=True)],
        "modulation_depth_trans": [is_type(int), is_positive(allow_zero=True)],
        "mode2generate_trans": [optional(is_type(int))],
        "omega_m_longi": [is_type(float, int), is_positive(allow_zero=True)],
        "modulation_depth_longi": [is_type(int), is_positive(allow_zero=True)],
        "mode2generate_longi": [optional(is_type(int))],
        "space_envelope": [is_callable()],
        "time_envelope": [is_callable()],
        "chirp_profile": [is_callable()],
    },
)
class LaserSmoothing2D(SmileiBlock):
    """2D smoothed laser beam (random phase plate) / 二维平滑激光束（随机相位板）"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax", "ymin", "ymax"] = "xmin",
        a0: float = 1.0,
        omega: float = 1.0,
        focus: Optional[Sequence[float]] = None,
        incidence_angle: float = 0.0,
        polarization_phi: float = 0.0,
        ellipticity: float = 0.0,
        phase_zero: float = 0.0,
        Lf: float = 3.0e6,
        fnumber: float = 8.0,
        N: int = 6,
        rpp_random_seed: Optional[int] = 10,
        temporal_smoothing: Optional[str] = None,
        temporal_smoothing_random_seed: int = 42,
        omega_m: float = 0.0,
        modulation_depth: int = 0,
        rpp_per_mode: bool = False,
        rpp_seed_per_mode: Sequence[int] = (42,),
        omega_m_trans: float = 0.0,
        modulation_depth_trans: int = 0,
        mode2generate_trans: Optional[int] = None,
        omega_m_longi: float = 0.0,
        modulation_depth_longi: int = 0,
        mode2generate_longi: Optional[int] = None,
        space_envelope: Callable[..., Any] = lambda y, z: 1.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        chirp_profile: Callable[..., Any] = lambda t: 1.0,
    ) -> None:
        super().__init__(
            box_side=box_side,
            a0=a0,
            omega=omega,
            focus=focus,
            incidence_angle=incidence_angle,
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
            phase_zero=phase_zero,
            Lf=Lf,
            fnumber=fnumber,
            N=N,
            rpp_random_seed=rpp_random_seed,
            temporal_smoothing=temporal_smoothing,
            temporal_smoothing_random_seed=temporal_smoothing_random_seed,
            omega_m=omega_m,
            modulation_depth=modulation_depth,
            rpp_per_mode=rpp_per_mode,
            rpp_seed_per_mode=list(rpp_seed_per_mode),
            omega_m_trans=omega_m_trans,
            modulation_depth_trans=modulation_depth_trans,
            mode2generate_trans=mode2generate_trans,
            omega_m_longi=omega_m_longi,
            modulation_depth_longi=modulation_depth_longi,
            mode2generate_longi=mode2generate_longi,
            space_envelope=space_envelope,
            time_envelope=time_envelope,
            chirp_profile=chirp_profile,
        )


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")],
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "omega": [is_type(float, int), is_positive()],
        "focus": [optional(list_of(is_type(float, int), length=3))],
        "incidence_angle": [is_type(float, int)],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int)],
        "phase_zero": [is_type(float, int)],
        "Lf": [is_type(float, int), is_positive()],
        "fnumber": [is_type(float, int), is_positive()],
        "N": [list_of(is_type(int), length=2)],
        "rpp_random_seed": [optional(is_type(int))],
        "temporal_smoothing": [optional(is_type(str))],
        "temporal_smoothing_random_seed": [is_type(int)],
        "omega_m": [is_type(float, int), is_positive(allow_zero=True)],
        "modulation_depth": [is_type(int), is_positive(allow_zero=True)],
        "rpp_per_mode": [is_type(bool)],
        "rpp_seed_per_mode": [list_of(is_type(int))],
        "omega_m_trans": [is_type(float, int), is_positive(allow_zero=True)],
        "modulation_depth_trans": [is_type(int), is_positive(allow_zero=True)],
        "mode2generate_trans": [optional(is_type(int))],
        "omega_m_longi": [is_type(float, int), is_positive(allow_zero=True)],
        "modulation_depth_longi": [is_type(int), is_positive(allow_zero=True)],
        "mode2generate_longi": [optional(is_type(int))],
        "direction": [is_type(str), one_of("y", "z")],
        "space_envelope": [is_callable()],
        "time_envelope": [is_callable()],
        "chirp_profile": [is_callable()],
    },
)
class LaserSmoothing3D(SmileiBlock):
    """3D smoothed laser beam / 三维平滑激光束"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax", "ymin", "ymax", "zmin", "zmax"] = "xmin",
        a0: float = 1.0,
        omega: float = 1.0,
        focus: Optional[Sequence[float]] = None,
        incidence_angle: float = 0.0,
        polarization_phi: float = 0.0,
        ellipticity: float = 0.0,
        phase_zero: float = 0.0,
        Lf: float = 3.0e6,
        fnumber: float = 8.0,
        N: Sequence[int] = (6, 6),
        rpp_random_seed: Optional[int] = 10,
        temporal_smoothing: Optional[str] = None,
        temporal_smoothing_random_seed: int = 42,
        omega_m: float = 0.0,
        modulation_depth: int = 0,
        rpp_per_mode: bool = False,
        rpp_seed_per_mode: Sequence[int] = (42,),
        omega_m_trans: float = 0.0,
        modulation_depth_trans: int = 0,
        mode2generate_trans: Optional[int] = None,
        omega_m_longi: float = 0.0,
        modulation_depth_longi: int = 0,
        mode2generate_longi: Optional[int] = None,
        direction: Literal["y", "z"] = "y",
        space_envelope: Callable[..., Any] = lambda y, z: 1.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        chirp_profile: Callable[..., Any] = lambda t: 1.0,
    ) -> None:
        super().__init__(
            box_side=box_side,
            a0=a0,
            omega=omega,
            focus=focus,
            incidence_angle=incidence_angle,
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
            phase_zero=phase_zero,
            Lf=Lf,
            fnumber=fnumber,
            N=list(N),
            rpp_random_seed=rpp_random_seed,
            temporal_smoothing=temporal_smoothing,
            temporal_smoothing_random_seed=temporal_smoothing_random_seed,
            omega_m=omega_m,
            modulation_depth=modulation_depth,
            rpp_per_mode=rpp_per_mode,
            rpp_seed_per_mode=list(rpp_seed_per_mode),
            omega_m_trans=omega_m_trans,
            modulation_depth_trans=modulation_depth_trans,
            mode2generate_trans=mode2generate_trans,
            omega_m_longi=omega_m_longi,
            modulation_depth_longi=modulation_depth_longi,
            mode2generate_longi=mode2generate_longi,
            direction=direction,
            space_envelope=space_envelope,
            time_envelope=time_envelope,
            chirp_profile=chirp_profile,
        )


class LaserSmoothingPeriodic2D(LaserSmoothing2D):
    """2D smoothed laser with periodic BC / 周期性边界条件的二维平滑激光"""
    pass


class LaserSmoothingPeriodic3D(LaserSmoothing3D):
    """3D smoothed laser with periodic BC / 周期性边界条件的三维平滑激光"""
    pass


@validate(
    rules={
        "box_side": [is_type(str), one_of("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")],
        "space_time_profile": [list_of(is_callable(), length=2)],
        "offset": [is_type(float, int), is_positive()],
        "extra_envelope": [is_callable()],
        "keep_n_strongest_modes": [is_type(int), is_positive()],
        "angle": [is_type(float, int)],
        "fft_time_window": [is_type(float, int), is_positive()],
        "fft_time_step": [is_type(float, int), is_positive()],
        "number_of_processes": [optional(is_type(int))],
        "file": [optional(is_type(str))],
    },
)
class LaserOffset(SmileiBlock):
    """Laser defined at an offset plane (angular spectrum) / 偏移平面激光（角谱法）"""

    def __init__(
        self,
        *,
        box_side: Literal["xmin", "xmax", "ymin", "ymax", "zmin", "zmax"] = "xmin",
        space_time_profile: Sequence[Callable[..., Any]],
        offset: float,
        extra_envelope: Callable[..., Any] = lambda *args: 1.0,
        keep_n_strongest_modes: int = 100,
        angle: float = 0.0,
        fft_time_window: Optional[float] = None,
        fft_time_step: Optional[float] = None,
        number_of_processes: Optional[int] = None,
        file: Optional[str] = None,
    ) -> None:
        super().__init__(
            box_side=box_side,
            space_time_profile=list(space_time_profile),
            offset=offset,
            extra_envelope=extra_envelope,
            keep_n_strongest_modes=keep_n_strongest_modes,
            angle=angle,
            fft_time_window=fft_time_window,
            fft_time_step=fft_time_step,
            number_of_processes=number_of_processes,
            file=file,
        )


# ---------------------------------------------------------------------------
# Laser Envelope
# ---------------------------------------------------------------------------

@validate(
    rules={
        "omega": [is_type(float, int), is_positive()],
        "envelope_solver": [is_type(str), one_of("explicit", "explicit_reduced_dispersion")],
        "box_side": [is_type(str), one_of("inside", "xmin")],
        "envelope_profile": [optional(is_callable())],
        "Envelope_boundary_conditions": [list_of(list_of(is_type(str)))],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), one_of(0, 1, 0.0, 1.0)],
    },
)
class LaserEnvelope(SmileiBlock):
    """Generic laser envelope / 通用激光包络"""

    def __init__(
        self,
        *,
        omega: float = 1.0,
        envelope_solver: Literal["explicit", "explicit_reduced_dispersion"] = "explicit",
        box_side: Literal["inside", "xmin"] = "inside",
        envelope_profile: Optional[Callable[..., Any]] = None,
        Envelope_boundary_conditions: Sequence[Sequence[str]] = (("reflective",),),
        polarization_phi: float = 0.0,
        ellipticity: Literal[0, 1, 0.0, 1.0] = 0.0,
    ) -> None:
        super().__init__(
            omega=omega,
            envelope_solver=envelope_solver,
            box_side=box_side,
            envelope_profile=envelope_profile,
            Envelope_boundary_conditions=list(Envelope_boundary_conditions),
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
        )


@validate(
    rules={
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "time_envelope": [is_callable()],
        "envelope_solver": [is_type(str), one_of("explicit", "explicit_reduced_dispersion")],
        "Envelope_boundary_conditions": [list_of(list_of(is_type(str)))],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), one_of(0, 1, 0.0, 1.0)],
    },
)
class LaserEnvelopePlanar1D(SmileiBlock):
    """1D planar laser envelope / 一维平面激光包络"""

    def __init__(
        self,
        *,
        a0: float = 1.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        envelope_solver: Literal["explicit", "explicit_reduced_dispersion"] = "explicit",
        Envelope_boundary_conditions: Sequence[Sequence[str]] = (("reflective",),),
        polarization_phi: float = 0.0,
        ellipticity: Literal[0, 1, 0.0, 1.0] = 0.0,
    ) -> None:
        super().__init__(
            a0=a0,
            time_envelope=time_envelope,
            envelope_solver=envelope_solver,
            Envelope_boundary_conditions=list(Envelope_boundary_conditions),
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
        )


@validate(
    rules={
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "focus": [list_of(is_type(float, int), length=2)],
        "waist": [is_type(float, int), is_positive()],
        "time_envelope": [is_callable()],
        "envelope_solver": [is_type(str), one_of("explicit", "explicit_reduced_dispersion")],
        "Envelope_boundary_conditions": [list_of(list_of(is_type(str)))],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), one_of(0, 1, 0.0, 1.0)],
    },
)
class LaserEnvelopeGaussian2D(SmileiBlock):
    """2D Gaussian laser envelope / 二维高斯激光包络"""

    def __init__(
        self,
        *,
        a0: float = 1.0,
        focus: Sequence[float] = (150.0, 40.0),
        waist: float = 30.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        envelope_solver: Literal["explicit", "explicit_reduced_dispersion"] = "explicit",
        Envelope_boundary_conditions: Sequence[Sequence[str]] = (("reflective",),),
        polarization_phi: float = 0.0,
        ellipticity: Literal[0, 1, 0.0, 1.0] = 0.0,
    ) -> None:
        super().__init__(
            a0=a0,
            focus=list(focus),
            waist=waist,
            time_envelope=time_envelope,
            envelope_solver=envelope_solver,
            Envelope_boundary_conditions=list(Envelope_boundary_conditions),
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
        )


@validate(
    rules={
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "focus": [list_of(is_type(float, int), length=3)],
        "waist": [is_type(float, int), is_positive()],
        "time_envelope": [is_callable()],
        "envelope_solver": [is_type(str), one_of("explicit", "explicit_reduced_dispersion")],
        "Envelope_boundary_conditions": [list_of(list_of(is_type(str)))],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), one_of(0, 1, 0.0, 1.0)],
    },
)
class LaserEnvelopeGaussian3D(SmileiBlock):
    """3D Gaussian laser envelope / 三维高斯激光包络"""

    def __init__(
        self,
        *,
        a0: float = 1.0,
        focus: Sequence[float] = (150.0, 40.0, 40.0),
        waist: float = 30.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        envelope_solver: Literal["explicit", "explicit_reduced_dispersion"] = "explicit",
        Envelope_boundary_conditions: Sequence[Sequence[str]] = (("reflective",),),
        polarization_phi: float = 0.0,
        ellipticity: Literal[0, 1, 0.0, 1.0] = 0.0,
    ) -> None:
        super().__init__(
            a0=a0,
            focus=list(focus),
            waist=waist,
            time_envelope=time_envelope,
            envelope_solver=envelope_solver,
            Envelope_boundary_conditions=list(Envelope_boundary_conditions),
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
        )


@validate(
    rules={
        "a0": [is_type(float, int), is_positive(allow_zero=True)],
        "focus": [list_of(is_type(float, int), length=1)],
        "waist": [is_type(float, int), is_positive()],
        "time_envelope": [is_callable()],
        "envelope_solver": [is_type(str), one_of("explicit", "explicit_reduced_dispersion")],
        "Envelope_boundary_conditions": [list_of(list_of(is_type(str)))],
        "polarization_phi": [is_type(float, int)],
        "ellipticity": [is_type(float, int), one_of(0, 1, 0.0, 1.0)],
    },
)
class LaserEnvelopeGaussianAM(SmileiBlock):
    """Cylindrical Gaussian laser envelope / 圆柱高斯激光包络"""

    def __init__(
        self,
        *,
        a0: float = 1.0,
        focus: Sequence[float] = (150.0,),
        waist: float = 30.0,
        time_envelope: Callable[..., Any] = lambda t: 1.0,
        envelope_solver: Literal["explicit", "explicit_reduced_dispersion"] = "explicit",
        Envelope_boundary_conditions: Sequence[Sequence[str]] = (("reflective",),),
        polarization_phi: float = 0.0,
        ellipticity: Literal[0, 1, 0.0, 1.0] = 0.0,
    ) -> None:
        super().__init__(
            a0=a0,
            focus=list(focus),
            waist=waist,
            time_envelope=time_envelope,
            envelope_solver=envelope_solver,
            Envelope_boundary_conditions=list(Envelope_boundary_conditions),
            polarization_phi=polarization_phi,
            ellipticity=ellipticity,
        )


# ---------------------------------------------------------------------------
# ExternalField, PrescribedField, Antenna
# ---------------------------------------------------------------------------

@validate(
    rules={
        "field": [is_type(str)],
        "profile": [is_profile()],
    },
)
class ExternalField(SmileiBlock):
    """External field initialization / 外场初始化"""

    def __init__(
        self,
        *,
        field: str,
        profile: Profile,
    ) -> None:
        super().__init__(field=field, profile=profile)


@validate(
    rules={
        "field": [is_type(str)],
        "profile": [is_profile()],
    },
)
class PrescribedField(SmileiBlock):
    """Prescribed (non-self-consistent) EM field / 预设（非自洽）电磁场"""

    def __init__(
        self,
        *,
        field: str,
        profile: Profile,
    ) -> None:
        super().__init__(field=field, profile=profile)


@validate(
    rules={
        "field": [is_type(str), one_of("Jx", "Jy", "Jz")],
        "space_profile": [optional(is_profile())],
        "time_profile": [optional(is_profile())],
        "space_time_profile": [optional(is_profile())],
    },
)
class Antenna(SmileiBlock):
    """Antenna current source / 天线电流源"""

    def __init__(
        self,
        *,
        field: Literal["Jx", "Jy", "Jz"],
        space_profile: Optional[Profile] = None,
        time_profile: Optional[Profile] = None,
        space_time_profile: Optional[Profile] = None,
    ) -> None:
        super().__init__(
            field=field,
            space_profile=space_profile,
            time_profile=time_profile,
            space_time_profile=space_time_profile,
        )


# ---------------------------------------------------------------------------
# PartWall
# ---------------------------------------------------------------------------

@validate(
    rules={
        "kind": [is_type(str), one_of("reflective", "stop", "thermalize", "remove")],
        "x": [optional(is_type(float, int))],
        "y": [optional(is_type(float, int))],
        "z": [optional(is_type(float, int))],
    },
)
class PartWall(SmileiBlock):
    """Particle wall / boundary / 粒子墙/边界"""

    def __init__(
        self,
        *,
        kind: Literal["reflective", "stop", "thermalize", "remove"],
        x: Optional[float] = None,
        y: Optional[float] = None,
        z: Optional[float] = None,
    ) -> None:
        super().__init__(kind=kind, x=x, y=y, z=z)


# ---------------------------------------------------------------------------
# Collisions
# ---------------------------------------------------------------------------

@validate(
    rules={
        "species1": [list_of(is_type(str), min_length=1)],
        "species2": [list_of(is_type(str), min_length=1)],
        "every": [is_type(int), is_positive()],
        "debug_every": [is_type(int), is_positive(allow_zero=True)],
        "time_frozen": [is_type(float, int), is_positive(allow_zero=True)],
        "coulomb_log": [is_type(float, int)],
        "coulomb_log_factor": [is_type(float, int), is_positive()],
        "ionizing": [is_type(bool, str)],
        "nuclear_reaction": [optional(list_of(is_type(str)))],
        "nuclear_reaction_multiplier": [is_type(float, int), is_positive(allow_zero=True)],
    },
)
class Collisions(SmileiBlock):
    """Binary collisions & reactions / 二元碰撞与反应"""

    def __init__(
        self,
        *,
        species1: Sequence[str],
        species2: Sequence[str],
        every: int = 1,
        debug_every: int = 0,
        time_frozen: float = 0.0,
        coulomb_log: float = 0.0,
        coulomb_log_factor: float = 1.0,
        ionizing: Union[bool, str] = False,
        nuclear_reaction: Optional[Sequence[str]] = None,
        nuclear_reaction_multiplier: float = 0.0,
    ) -> None:
        super().__init__(
            species1=list(species1),
            species2=list(species2),
            every=every,
            debug_every=debug_every,
            time_frozen=time_frozen,
            coulomb_log=coulomb_log,
            coulomb_log_factor=coulomb_log_factor,
            ionizing=ionizing,
            nuclear_reaction=nuclear_reaction,
            nuclear_reaction_multiplier=nuclear_reaction_multiplier,
        )


# ---------------------------------------------------------------------------
# RadiationReaction
# ---------------------------------------------------------------------------

@validate(
    rules={
        "minimum_chi_continuous": [is_type(float, int), is_positive()],
        "minimum_chi_discontinuous": [is_type(float, int), is_positive()],
        "table_path": [is_type(str)],
        "Niel_computation_method": [is_type(str), one_of("table", "fit5", "fit10", "ridgers")],
    },
)
class RadiationReaction(SmileiBlock):
    """Radiation reaction parameters / 辐射反作用参数"""

    def __init__(
        self,
        *,
        minimum_chi_continuous: float = 1e-3,
        minimum_chi_discontinuous: float = 1e-2,
        table_path: str = "",
        Niel_computation_method: Literal["table", "fit5", "fit10", "ridgers"] = "table",
    ) -> None:
        super().__init__(
            minimum_chi_continuous=minimum_chi_continuous,
            minimum_chi_discontinuous=minimum_chi_discontinuous,
            table_path=table_path,
            Niel_computation_method=Niel_computation_method,
        )


# ---------------------------------------------------------------------------
# MultiphotonBreitWheeler
# ---------------------------------------------------------------------------

@validate(
    rules={
        "table_path": [is_type(str)],
    },
)
class MultiphotonBreitWheeler(SmileiBlock):
    """Multiphoton Breit-Wheeler parameters / 多光子Breit-Wheeler参数"""

    def __init__(
        self,
        *,
        table_path: str = "",
    ) -> None:
        super().__init__(table_path=table_path)


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------

@validate(
    rules={
        "every": [is_time_selection()],
        "vars": [list_of(is_type(str))],
        "precision": [is_type(int), is_positive()],
    },
)
class DiagScalar(SmileiBlock):
    """Scalar diagnostic / 标量诊断"""

    def __init__(
        self,
        *,
        every: TimeSelection = 10,
        vars: Sequence[str] = (),
        precision: int = 10,
    ) -> None:
        super().__init__(every=every, vars=list(vars), precision=precision)


@validate(
    rules={
        "name": [optional(is_type(str))],
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "time_average": [is_type(int), is_positive()],
        "fields": [list_of(is_type(str))],
        "datatype": [is_type(str), one_of("double", "float")],
    },
)
class DiagFields(SmileiBlock):
    """Fields diagnostic / 场诊断"""

    def __init__(
        self,
        *,
        name: Optional[str] = None,
        every: TimeSelection = 10,
        flush_every: TimeSelection = 1,
        time_average: int = 1,
        fields: Sequence[str] = (),
        subgrid: Optional[Any] = None,
        datatype: Literal["double", "float"] = "double",
    ) -> None:
        super().__init__(
            name=name,
            every=every,
            flush_every=flush_every,
            time_average=time_average,
            fields=list(fields),
            subgrid=subgrid,
            datatype=datatype,
        )


@validate(
    rules={
        "name": [optional(is_type(str))],
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "origin": [list_of(is_type(float, int), min_length=1, max_length=3)],
        "corners": [optional(list_of(list_of(is_type(float, int))))],
        "vectors": [optional(list_of(list_of(is_type(float, int))))],
        "number": [optional(list_of(is_type(int)))],
        "fields": [list_of(is_type(str))],
        "time_integral": [is_type(bool)],
        "datatype": [is_type(str), one_of("double", "float")],
    },
)
class DiagProbe(SmileiBlock):
    """Probe diagnostic / 探针诊断"""

    def __init__(
        self,
        *,
        name: Optional[str] = None,
        every: TimeSelection = 10,
        flush_every: TimeSelection = 1,
        origin: Sequence[float],
        corners: Optional[Sequence[Sequence[float]]] = None,
        vectors: Optional[Sequence[Sequence[float]]] = None,
        number: Optional[Sequence[int]] = None,
        fields: Sequence[str] = (),
        time_integral: bool = False,
        datatype: Literal["double", "float"] = "double",
    ) -> None:
        super().__init__(
            name=name,
            every=every,
            flush_every=flush_every,
            origin=list(origin),
            corners=corners,
            vectors=vectors,
            number=number,
            fields=list(fields),
            time_integral=time_integral,
            datatype=datatype,
        )


@validate(
    rules={
        "name": [optional(is_type(str))],
        "deposited_quantity": [is_type(str, Callable)],
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "time_average": [is_type(int), is_positive()],
        "species": [list_of(is_type(str), min_length=1)],
        "axes": [list_of(list_of(is_type(str, int, float, Callable)))],
    },
)
class DiagParticleBinning(SmileiBlock):
    """Particle binning diagnostic / 粒子分箱诊断"""

    def __init__(
        self,
        *,
        name: Optional[str] = None,
        deposited_quantity: Union[str, Callable[..., Any]] = "weight",
        every: TimeSelection = 5,
        flush_every: TimeSelection = 1,
        time_average: int = 1,
        species: Sequence[str],
        axes: Sequence[Sequence[Any]],
    ) -> None:
        super().__init__(
            name=name,
            deposited_quantity=deposited_quantity,
            every=every,
            flush_every=flush_every,
            time_average=time_average,
            species=list(species),
            axes=[list(a) for a in axes],
        )


@validate(
    rules={
        "name": [optional(is_type(str))],
        "shape": [is_type(str), one_of("plane", "sphere", "cylinder")],
        "point": [list_of(is_type(float, int))],
        "vector": [list_of(is_type(float, int))],
        "direction": [is_type(str), one_of("both", "forward", "backward", "canceling")],
        "deposited_quantity": [is_type(str, Callable)],
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "species": [list_of(is_type(str), min_length=1)],
        "axes": [list_of(list_of(is_type(str, int, float, Callable)))],
    },
)
class DiagScreen(SmileiBlock):
    """Screen diagnostic / 屏诊断"""

    def __init__(
        self,
        *,
        name: Optional[str] = None,
        shape: Literal["plane", "sphere", "cylinder"],
        point: Sequence[float],
        vector: Sequence[float],
        direction: Literal["both", "forward", "backward", "canceling"] = "both",
        deposited_quantity: Union[str, Callable[..., Any]] = "weight",
        every: TimeSelection = 10,
        flush_every: TimeSelection = 1,
        species: Sequence[str],
        axes: Sequence[Sequence[Any]],
    ) -> None:
        super().__init__(
            name=name,
            shape=shape,
            point=list(point),
            vector=list(vector),
            direction=direction,
            deposited_quantity=deposited_quantity,
            every=every,
            flush_every=flush_every,
            species=list(species),
            axes=[list(a) for a in axes],
        )


@validate(
    rules={
        "name": [optional(is_type(str))],
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "time_average": [is_type(int), is_positive()],
        "species": [list_of(is_type(str), min_length=1)],
        "photon_energy_axis": [list_of(is_profile())],
        "axes": [list_of(list_of(is_type(str, int, float, Callable)))],
    },
)
class DiagRadiationSpectrum(SmileiBlock):
    """Radiation spectrum diagnostic / 辐射谱诊断"""

    def __init__(
        self,
        *,
        name: Optional[str] = None,
        every: TimeSelection = 5,
        flush_every: TimeSelection = 1,
        time_average: int = 1,
        species: Sequence[str],
        photon_energy_axis: Sequence[Any],
        axes: Sequence[Sequence[Any]] = (),
    ) -> None:
        super().__init__(
            name=name,
            every=every,
            flush_every=flush_every,
            time_average=time_average,
            species=list(species),
            photon_energy_axis=list(photon_energy_axis),
            axes=[list(a) for a in axes],
        )


@validate(
    rules={
        "species": [is_type(str)],
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "filter": [optional(is_callable())],
        "attributes": [list_of(is_type(str))],
    },
)
class DiagTrackParticles(SmileiBlock):
    """Particle tracking diagnostic / 粒子跟踪诊断"""

    def __init__(
        self,
        *,
        species: str,
        every: TimeSelection = 0,
        flush_every: TimeSelection = 1,
        filter: Optional[Callable[..., Any]] = None,
        attributes: Sequence[str] = ("x", "y", "z", "px", "py", "pz", "w"),
    ) -> None:
        super().__init__(
            species=species,
            every=every,
            flush_every=flush_every,
            filter=filter,
            attributes=list(attributes),
        )


class DiagNewParticles(DiagTrackParticles):
    """New-particle diagnostic / 新粒子诊断"""
    pass


@validate(
    rules={
        "every": [is_time_selection()],
        "flush_every": [is_time_selection()],
        "patch_information": [is_type(bool)],
    },
)
class DiagPerformances(SmileiBlock):
    """Performance diagnostic / 性能诊断"""

    def __init__(
        self,
        *,
        every: TimeSelection = 0,
        flush_every: TimeSelection = 1,
        patch_information: bool = False,
    ) -> None:
        super().__init__(
            every=every,
            flush_every=flush_every,
            patch_information=patch_information,
        )


# ---------------------------------------------------------------------------
# Checkpoints
# ---------------------------------------------------------------------------

@validate(
    rules={
        "dump_step": [is_type(int), is_positive(allow_zero=True)],
        "dump_minutes": [is_type(float, int), is_positive(allow_zero=True)],
        "exit_after_dump": [is_type(bool)],
        "keep_n_dumps": [is_type(int), is_positive()],
        "file_grouping": [is_type(int), is_positive(allow_zero=True)],
        "dump_deflate": [optional(is_type(int))],
        "restart_dir": [optional(is_type(str))],
        "restart_number": [optional(is_type(int))],
    },
)
class Checkpoints(SmileiBlock):
    """Checkpoint / restart parameters / 检查点/重启参数"""

    def __init__(
        self,
        *,
        dump_step: int = 0,
        dump_minutes: float = 0.0,
        exit_after_dump: bool = True,
        keep_n_dumps: int = 2,
        file_grouping: int = 0,
        dump_deflate: Optional[int] = None,
        restart_dir: Optional[str] = None,
        restart_number: Optional[int] = None,
    ) -> None:
        super().__init__(
            dump_step=dump_step,
            dump_minutes=dump_minutes,
            exit_after_dump=exit_after_dump,
            keep_n_dumps=keep_n_dumps,
            file_grouping=file_grouping,
            dump_deflate=dump_deflate,
            restart_dir=restart_dir,
            restart_number=restart_number,
        )
