from typing import Any, Callable, Dict, List, Literal, Optional, Sequence, Tuple, Union

Profile = Union[float, Callable[..., Any], str]
TimeSelection = Union[int, Sequence[float]]

class SmileiBlock:
    def __init__(self, **kwargs: Any) -> None: ...
    def __getitem__(self, key: str) -> Any: ...
    def get(self, key: str, default: Any = ...) -> Any: ...

class Main(SmileiBlock):
    """Main simulation block / 主模拟参数块"""
    def __init__(self, *, geometry: Literal['1Dcartesian', '2Dcartesian', '3Dcartesian', 'AMcylindrical']='1Dcartesian', interpolation_order: Literal[1, 2, 4]=2, interpolator: Literal['momentum-conserving', 'wt']='momentum-conserving', grid_length: Optional[Sequence[float]]=None, number_of_cells: Optional[Sequence[int]]=None, cell_length: Optional[Sequence[float]]=None, simulation_time: Optional[float]=None, number_of_timesteps: Optional[int]=None, timestep: Optional[float]=None, timestep_over_CFL: Optional[float]=None, gpu_computing: bool=False, number_of_patches: Optional[Sequence[int]]=None, patch_arrangement: Literal['hilbertian', 'linearized_XY', 'linearized_XYZ', 'linearized_YX', 'linearized_ZYX']='hilbertian', cluster_width: Optional[int]=None, maxwell_solver: Literal['Yee', 'M4', 'Cowan', 'Grassi', 'Lehe', 'Bouchard', 'Terzani']='Yee', solve_poisson: bool=True, poisson_max_iteration: int=50000, poisson_max_error: float=1e-14, solve_relativistic_poisson: bool=False, relativistic_poisson_max_iteration: int=50000, relativistic_poisson_max_error: float=1e-22, EM_boundary_conditions: Optional[Sequence[Sequence[str]]]=None, EM_boundary_conditions_k: Optional[Sequence[Sequence[float]]]=None, number_of_pml_cells: Optional[Sequence[Sequence[int]]]=None, pml_sigma: Optional[Sequence[Profile]]=None, pml_kappa: Optional[Sequence[Profile]]=None, time_fields_frozen: float=0.0, reference_angular_frequency_SI: float=0.0, print_every: Optional[int]=None, print_expected_disk_usage: bool=True, random_seed: int=0, number_of_AM: int=2, number_of_AM_classical_Poisson_solver: int=1, number_of_AM_relativistic_field_initialization: int=1, use_BTIS3_interpolation: bool=False, custom_oversize: int=2) -> None: ...

class LoadBalancing(SmileiBlock):
    """Load balancing parameters / 负载均衡参数"""
    def __init__(self, *, initial_balance: bool=True, every: int=150, cell_load: float=1.0, frozen_particle_load: float=0.1) -> None: ...

class MultipleDecomposition(SmileiBlock):
    """Single-domain multiple decomposition (SDMD) / 单域多重分解(SDMD)"""
    def __init__(self, *, region_ghost_cells: int=2) -> None: ...

class Vectorization(SmileiBlock):
    """SIMD vectorization control / SIMD向量化控制"""
    def __init__(self, *, mode: Literal['off', 'on', 'adaptive']='off', reconfigure_every: int=20, initial_mode: Literal['off', 'on']='off') -> None: ...

class MovingWindow(SmileiBlock):
    """Moving window parameters / 移动窗口参数"""
    def __init__(self, *, time_start: float=0.0, velocity_x: float=1.0, number_of_additional_shifts: int=0, additional_shifts_time: float=0.0) -> None: ...

class CurrentFilter(SmileiBlock):
    """Current filtering parameters / 电流滤波参数"""
    def __init__(self, *, model: Literal['binomial', 'customFIR']='binomial', passes: Sequence[int]=(0,), kernelFIR: Sequence[float]=(0.25, 0.5, 0.25)) -> None: ...

class FieldFilter(SmileiBlock):
    """Field filtering parameters / 场滤波参数"""
    def __init__(self, *, model: Literal['Friedman']='Friedman', theta: float=0.0) -> None: ...

class Species(SmileiBlock):
    """Particle species definition / 粒子种类定义"""
    def __init__(self, *, name: str, position_initialization: str='random', regular_number: Optional[Sequence[int]]=None, momentum_initialization: Literal['maxwell-juettner', 'rectangular', 'cold']='maxwell-juettner', particles_per_cell: Profile=100, mass: float=1.0, atomic_number: int=0, maximum_charge_state: int=0, number_density: Optional[Profile]=None, charge_density: Optional[Profile]=None, charge: Profile=-1.0, mean_velocity: Optional[Sequence[Profile]]=None, mean_velocity_AM: Optional[Sequence[Profile]]=None, temperature: Optional[Sequence[Profile]]=None, boundary_conditions: Optional[Sequence[Sequence[str]]]=None, thermal_boundary_temperature: Optional[Sequence[Profile]]=None, thermal_boundary_velocity: Optional[Sequence[Profile]]=None, time_frozen: float=0.0, ionization_model: Literal['none', 'tunnel', 'tunnel_full_PPT', 'tunnel_envelope_averaged', 'from_rate']='none', bsi_model: Literal['none', 'Tong_Lin', 'KAG']='none', ionization_rate: Optional[Callable[..., Any]]=None, ionization_electrons: Optional[str]=None, is_test: bool=False, pusher: Literal['boris', 'borisnr', 'vay', 'higueracary', 'norm', 'ponderomotive_boris', 'borisBTIS3', 'ponderomotive_borisBTIS3']='boris', radiation_model: Literal['none', 'Landau-Lifshitz', 'll', 'corrected-Landau-Lifshitz', 'cll', 'Niel', 'Monte-Carlo', 'mc']='none', radiation_photon_species: Optional[str]=None, radiation_photon_sampling: int=1, radiation_max_emissions: int=10, radiation_photon_gamma_threshold: float=2.0, relativistic_field_initialization: bool=False, multiphoton_Breit_Wheeler: Optional[Sequence[str]]=None, multiphoton_Breit_Wheeler_sampling: Sequence[int]=(1, 1), keep_interpolated_fields: Sequence[str]=(), merging_method: Literal['none', 'vranic_cartesian', 'vranic_spherical']='none', merge_every: int=0, merge_min_particles_per_cell: int=4, merge_max_packet_size: int=4, merge_min_packet_size: int=4, merge_momentum_cell_size: Sequence[int]=(16, 16, 16), merge_discretization_scale: Literal['linear', 'log']='linear', merge_min_momentum: float=1e-05, merge_min_momentum_cell_length: Sequence[float]=(1e-10, 1e-10, 1e-10), merge_accumulation_correction: bool=True) -> None: ...

class ParticleInjector(SmileiBlock):
    """Particle injector definition / 粒子注入器定义"""
    def __init__(self, *, name: Optional[str]=None, species: str, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax']='xmin', time_envelope: Callable[..., Any]=lambda t: 1.0, position_initialization: str='species', momentum_initialization: str='species', mean_velocity: Optional[Sequence[Profile]]=None, temperature: Optional[Sequence[Profile]]=None, particles_per_cell: Optional[Profile]=None, number_density: Optional[Profile]=None, charge_density: Optional[Profile]=None, regular_number: Optional[Sequence[int]]=None) -> None: ...

class Laser(SmileiBlock):
    """Generic laser definition / 通用激光定义"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax']='xmin', space_time_profile: Optional[Sequence[Callable[..., Any]]]=None, space_time_profile_AM: Optional[Sequence[Callable[..., Any]]]=None, omega: float=1.0, chirp_profile: Callable[..., Any]=lambda t: 1.0, time_envelope: Callable[..., Any]=lambda t: 1.0, space_envelope: Sequence[Profile]=(1.0, 0.0), phase: Sequence[Profile]=(0.0, 0.0), delay_phase: Sequence[float]=(0.0, 0.0)) -> None: ...

class LaserPlanar1D(SmileiBlock):
    """1D planar laser / 一维平面激光"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax']='xmin', a0: float=1.0, omega: float=1.0, polarization_phi: float=0.0, ellipticity: float=0.0, time_envelope: Callable[..., Any]=lambda t: 1.0, phase_offset: float=0.0) -> None: ...

class LaserGaussian2D(SmileiBlock):
    """2D Gaussian laser / 二维高斯激光"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax']='xmin', a0: float=1.0, omega: float=1.0, focus: Sequence[float]=(50.0, 40.0), waist: float=3.0, incidence_angle: float=0.0, polarization_phi: float=0.0, ellipticity: float=0.0, time_envelope: Callable[..., Any]=lambda t: 1.0, phase_offset: float=0.0) -> None: ...

class LaserGaussian3D(SmileiBlock):
    """3D Gaussian laser / 三维高斯激光"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax']='xmin', a0: float=1.0, omega: float=1.0, focus: Sequence[float]=(50.0, 40.0, 40.0), waist: float=3.0, incidence_angle: Sequence[float]=(0.0, 0.0), polarization_phi: float=0.0, ellipticity: float=0.0, time_envelope: Callable[..., Any]=lambda t: 1.0, phase_offset: float=0.0) -> None: ...

class LaserGaussianAM(SmileiBlock):
    """Gaussian laser for AM cylindrical / AM圆柱高斯激光"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax']='xmin', a0: float=1.0, omega: float=1.0, focus: Sequence[float]=(50.0,), waist: float=3.0, polarization_phi: float=0.0, ellipticity: float=0.0, time_envelope: Callable[..., Any]=lambda t: 1.0) -> None: ...

class LaserSmoothing2D(SmileiBlock):
    """2D smoothed laser beam (random phase plate) / 二维平滑激光束（随机相位板）"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax']='xmin', a0: float=1.0, omega: float=1.0, focus: Optional[Sequence[float]]=None, incidence_angle: float=0.0, polarization_phi: float=0.0, ellipticity: float=0.0, phase_zero: float=0.0, Lf: float=3000000.0, fnumber: float=8.0, N: int=6, rpp_random_seed: Optional[int]=10, temporal_smoothing: Optional[str]=None, temporal_smoothing_random_seed: int=42, omega_m: float=0.0, modulation_depth: int=0, rpp_per_mode: bool=False, rpp_seed_per_mode: Sequence[int]=(42,), omega_m_trans: float=0.0, modulation_depth_trans: int=0, mode2generate_trans: Optional[int]=None, omega_m_longi: float=0.0, modulation_depth_longi: int=0, mode2generate_longi: Optional[int]=None, space_envelope: Callable[..., Any]=lambda y, z: 1.0, time_envelope: Callable[..., Any]=lambda t: 1.0, chirp_profile: Callable[..., Any]=lambda t: 1.0) -> None: ...

class LaserSmoothing3D(SmileiBlock):
    """3D smoothed laser beam / 三维平滑激光束"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax']='xmin', a0: float=1.0, omega: float=1.0, focus: Optional[Sequence[float]]=None, incidence_angle: float=0.0, polarization_phi: float=0.0, ellipticity: float=0.0, phase_zero: float=0.0, Lf: float=3000000.0, fnumber: float=8.0, N: Sequence[int]=(6, 6), rpp_random_seed: Optional[int]=10, temporal_smoothing: Optional[str]=None, temporal_smoothing_random_seed: int=42, omega_m: float=0.0, modulation_depth: int=0, rpp_per_mode: bool=False, rpp_seed_per_mode: Sequence[int]=(42,), omega_m_trans: float=0.0, modulation_depth_trans: int=0, mode2generate_trans: Optional[int]=None, omega_m_longi: float=0.0, modulation_depth_longi: int=0, mode2generate_longi: Optional[int]=None, direction: Literal['y', 'z']='y', space_envelope: Callable[..., Any]=lambda y, z: 1.0, time_envelope: Callable[..., Any]=lambda t: 1.0, chirp_profile: Callable[..., Any]=lambda t: 1.0) -> None: ...

class LaserSmoothingPeriodic2D(LaserSmoothing2D):
    """2D smoothed laser with periodic BC / 周期性边界条件的二维平滑激光"""
    ...

class LaserSmoothingPeriodic3D(LaserSmoothing3D):
    """3D smoothed laser with periodic BC / 周期性边界条件的三维平滑激光"""
    ...

class LaserOffset(SmileiBlock):
    """Laser defined at an offset plane (angular spectrum) / 偏移平面激光（角谱法）"""
    def __init__(self, *, box_side: Literal['xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax']='xmin', space_time_profile: Sequence[Callable[..., Any]], offset: float, extra_envelope: Callable[..., Any]=lambda *args: 1.0, keep_n_strongest_modes: int=100, angle: float=0.0, fft_time_window: Optional[float]=None, fft_time_step: Optional[float]=None, number_of_processes: Optional[int]=None, file: Optional[str]=None) -> None: ...

class LaserEnvelope(SmileiBlock):
    """Generic laser envelope / 通用激光包络"""
    def __init__(self, *, omega: float=1.0, envelope_solver: Literal['explicit', 'explicit_reduced_dispersion']='explicit', box_side: Literal['inside', 'xmin']='inside', envelope_profile: Optional[Callable[..., Any]]=None, Envelope_boundary_conditions: Sequence[Sequence[str]]=(('reflective',),), polarization_phi: float=0.0, ellipticity: Literal[0, 1, 0.0, 1.0]=0.0) -> None: ...

class LaserEnvelopePlanar1D(SmileiBlock):
    """1D planar laser envelope / 一维平面激光包络"""
    def __init__(self, *, a0: float=1.0, time_envelope: Callable[..., Any]=lambda t: 1.0, envelope_solver: Literal['explicit', 'explicit_reduced_dispersion']='explicit', Envelope_boundary_conditions: Sequence[Sequence[str]]=(('reflective',),), polarization_phi: float=0.0, ellipticity: Literal[0, 1, 0.0, 1.0]=0.0) -> None: ...

class LaserEnvelopeGaussian2D(SmileiBlock):
    """2D Gaussian laser envelope / 二维高斯激光包络"""
    def __init__(self, *, a0: float=1.0, focus: Sequence[float]=(150.0, 40.0), waist: float=30.0, time_envelope: Callable[..., Any]=lambda t: 1.0, envelope_solver: Literal['explicit', 'explicit_reduced_dispersion']='explicit', Envelope_boundary_conditions: Sequence[Sequence[str]]=(('reflective',),), polarization_phi: float=0.0, ellipticity: Literal[0, 1, 0.0, 1.0]=0.0) -> None: ...

class LaserEnvelopeGaussian3D(SmileiBlock):
    """3D Gaussian laser envelope / 三维高斯激光包络"""
    def __init__(self, *, a0: float=1.0, focus: Sequence[float]=(150.0, 40.0, 40.0), waist: float=30.0, time_envelope: Callable[..., Any]=lambda t: 1.0, envelope_solver: Literal['explicit', 'explicit_reduced_dispersion']='explicit', Envelope_boundary_conditions: Sequence[Sequence[str]]=(('reflective',),), polarization_phi: float=0.0, ellipticity: Literal[0, 1, 0.0, 1.0]=0.0) -> None: ...

class LaserEnvelopeGaussianAM(SmileiBlock):
    """Cylindrical Gaussian laser envelope / 圆柱高斯激光包络"""
    def __init__(self, *, a0: float=1.0, focus: Sequence[float]=(150.0,), waist: float=30.0, time_envelope: Callable[..., Any]=lambda t: 1.0, envelope_solver: Literal['explicit', 'explicit_reduced_dispersion']='explicit', Envelope_boundary_conditions: Sequence[Sequence[str]]=(('reflective',),), polarization_phi: float=0.0, ellipticity: Literal[0, 1, 0.0, 1.0]=0.0) -> None: ...

class ExternalField(SmileiBlock):
    """External field initialization / 外场初始化"""
    def __init__(self, *, field: str, profile: Profile) -> None: ...

class PrescribedField(SmileiBlock):
    """Prescribed (non-self-consistent) EM field / 预设（非自洽）电磁场"""
    def __init__(self, *, field: str, profile: Profile) -> None: ...

class Antenna(SmileiBlock):
    """Antenna current source / 天线电流源"""
    def __init__(self, *, field: Literal['Jx', 'Jy', 'Jz'], space_profile: Optional[Profile]=None, time_profile: Optional[Profile]=None, space_time_profile: Optional[Profile]=None) -> None: ...

class PartWall(SmileiBlock):
    """Particle wall / boundary / 粒子墙/边界"""
    def __init__(self, *, kind: Literal['reflective', 'stop', 'thermalize', 'remove'], x: Optional[float]=None, y: Optional[float]=None, z: Optional[float]=None) -> None: ...

class Collisions(SmileiBlock):
    """Binary collisions & reactions / 二元碰撞与反应"""
    def __init__(self, *, species1: Sequence[str], species2: Sequence[str], every: int=1, debug_every: int=0, time_frozen: float=0.0, coulomb_log: float=0.0, coulomb_log_factor: float=1.0, ionizing: Union[bool, str]=False, nuclear_reaction: Optional[Sequence[str]]=None, nuclear_reaction_multiplier: float=0.0) -> None: ...

class RadiationReaction(SmileiBlock):
    """Radiation reaction parameters / 辐射反作用参数"""
    def __init__(self, *, minimum_chi_continuous: float=0.001, minimum_chi_discontinuous: float=0.01, table_path: str='', Niel_computation_method: Literal['table', 'fit5', 'fit10', 'ridgers']='table') -> None: ...

class MultiphotonBreitWheeler(SmileiBlock):
    """Multiphoton Breit-Wheeler parameters / 多光子Breit-Wheeler参数"""
    def __init__(self, *, table_path: str='') -> None: ...

class DiagScalar(SmileiBlock):
    """Scalar diagnostic / 标量诊断"""
    def __init__(self, *, every: TimeSelection=10, vars: Sequence[str]=(), precision: int=10) -> None: ...

class DiagFields(SmileiBlock):
    """Fields diagnostic / 场诊断"""
    def __init__(self, *, name: Optional[str]=None, every: TimeSelection=10, flush_every: TimeSelection=1, time_average: int=1, fields: Sequence[str]=(), subgrid: Optional[Any]=None, datatype: Literal['double', 'float']='double') -> None: ...

class DiagProbe(SmileiBlock):
    """Probe diagnostic / 探针诊断"""
    def __init__(self, *, name: Optional[str]=None, every: TimeSelection=10, flush_every: TimeSelection=1, origin: Sequence[float], corners: Optional[Sequence[Sequence[float]]]=None, vectors: Optional[Sequence[Sequence[float]]]=None, number: Optional[Sequence[int]]=None, fields: Sequence[str]=(), time_integral: bool=False, datatype: Literal['double', 'float']='double') -> None: ...

class DiagParticleBinning(SmileiBlock):
    """Particle binning diagnostic / 粒子分箱诊断"""
    def __init__(self, *, name: Optional[str]=None, deposited_quantity: Union[str, Callable[..., Any]]='weight', every: TimeSelection=5, flush_every: TimeSelection=1, time_average: int=1, species: Sequence[str], axes: Sequence[Sequence[Any]]) -> None: ...

class DiagScreen(SmileiBlock):
    """Screen diagnostic / 屏诊断"""
    def __init__(self, *, name: Optional[str]=None, shape: Literal['plane', 'sphere', 'cylinder'], point: Sequence[float], vector: Sequence[float], direction: Literal['both', 'forward', 'backward', 'canceling']='both', deposited_quantity: Union[str, Callable[..., Any]]='weight', every: TimeSelection=10, flush_every: TimeSelection=1, species: Sequence[str], axes: Sequence[Sequence[Any]]) -> None: ...

class DiagRadiationSpectrum(SmileiBlock):
    """Radiation spectrum diagnostic / 辐射谱诊断"""
    def __init__(self, *, name: Optional[str]=None, every: TimeSelection=5, flush_every: TimeSelection=1, time_average: int=1, species: Sequence[str], photon_energy_axis: Sequence[Any], axes: Sequence[Sequence[Any]]=()) -> None: ...

class DiagTrackParticles(SmileiBlock):
    """Particle tracking diagnostic / 粒子跟踪诊断"""
    def __init__(self, *, species: str, every: TimeSelection=0, flush_every: TimeSelection=1, filter: Optional[Callable[..., Any]]=None, attributes: Sequence[str]=('x', 'y', 'z', 'px', 'py', 'pz', 'w')) -> None: ...

class DiagNewParticles(DiagTrackParticles):
    """New-particle diagnostic / 新粒子诊断"""
    ...

class DiagPerformances(SmileiBlock):
    """Performance diagnostic / 性能诊断"""
    def __init__(self, *, every: TimeSelection=0, flush_every: TimeSelection=1, patch_information: bool=False) -> None: ...

class Checkpoints(SmileiBlock):
    """Checkpoint / restart parameters / 检查点/重启参数"""
    def __init__(self, *, dump_step: int=0, dump_minutes: float=0.0, exit_after_dump: bool=True, keep_n_dumps: int=2, file_grouping: int=0, dump_deflate: Optional[int]=None, restart_dir: Optional[str]=None, restart_number: Optional[int]=None) -> None: ...
