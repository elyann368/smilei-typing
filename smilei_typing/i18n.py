"""Internationalisation support for smilei_typing."""
from __future__ import annotations

import typing
from typing import Dict, Callable, Any

_LANGUAGE: str = "en"
_DOC_REGISTRY: list[Callable[[str], None]] = []

_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    # Main
    "Main": {"en": "Main simulation block", "zh": "主模拟参数块"},
    "Main.geometry": {"en": "Simulation geometry", "zh": "模拟几何类型"},
    "Main.interpolation_order": {"en": "Particle interpolation order (1, 2 or 4)", "zh": "粒子插值阶数 (1, 2 或 4)"},
    "Main.interpolator": {"en": "Interpolation scheme", "zh": "插值方案"},
    "Main.grid_length": {"en": "Simulation box size per dimension", "zh": "每个维度的模拟盒尺寸"},
    "Main.number_of_cells": {"en": "Number of cells per dimension", "zh": "每个维度的网格数"},
    "Main.cell_length": {"en": "Cell size per dimension", "zh": "每个维度的单元格长度"},
    "Main.simulation_time": {"en": "Total simulation duration", "zh": "总模拟时长"},
    "Main.number_of_timesteps": {"en": "Total number of timesteps", "zh": "总时间步数"},
    "Main.timestep": {"en": "Duration of one timestep", "zh": "单个时间步长"},
    "Main.timestep_over_CFL": {"en": "Timestep in units of CFL time", "zh": "以CFL时间为单位的时间步长"},
    "Main.gpu_computing": {"en": "Enable GPU acceleration", "zh": "启用GPU加速"},
    "Main.number_of_patches": {"en": "Number of patches per dimension (power of 2)", "zh": "每个维度的patch数量（2的幂）"},
    "Main.patch_arrangement": {"en": "Patch ordering strategy", "zh": "Patch排序策略"},
    "Main.cluster_width": {"en": "Cluster width along X in cells (must divide patch cell count)", "zh": "X方向cluster宽度（以单元格计，必须整除patch单元格数）"},
    "Main.maxwell_solver": {"en": "Maxwell field solver", "zh": "Maxwell场求解器"},
    "Main.solve_poisson": {"en": "Apply initial Poisson correction", "zh": "施加初始Poisson修正"},
    "Main.poisson_max_iteration": {"en": "Max iterations for Poisson solver", "zh": "Poisson求解器最大迭代次数"},
    "Main.poisson_max_error": {"en": "Max error for Poisson solver", "zh": "Poisson求解器最大误差"},
    "Main.solve_relativistic_poisson": {"en": "Solve relativistic Poisson problem", "zh": "求解相对论Poisson问题"},
    "Main.relativistic_poisson_max_iteration": {"en": "Max iterations for relativistic Poisson solver", "zh": "相对论Poisson求解器最大迭代次数"},
    "Main.relativistic_poisson_max_error": {"en": "Max error for relativistic Poisson solver", "zh": "相对论Poisson求解器最大误差"},
    "Main.EM_boundary_conditions": {"en": "EM field boundary conditions", "zh": "电磁场边界条件"},
    "Main.EM_boundary_conditions_k": {"en": "Incident wave vector for silver-muller BCs", "zh": "silver-muller边界条件的入射波矢量"},
    "Main.number_of_pml_cells": {"en": "Number of PML cells", "zh": "PML层单元格数"},
    "Main.pml_sigma": {"en": "PML sigma profiles", "zh": "PML sigma剖面"},
    "Main.pml_kappa": {"en": "PML kappa profiles", "zh": "PML kappa剖面"},
    "Main.time_fields_frozen": {"en": "Time during which fields are frozen", "zh": "场保持冻结的时间"},
    "Main.reference_angular_frequency_SI": {"en": "Reference angular frequency in SI (needed for collisions, ionization, etc.)", "zh": "SI参考角频率（碰撞、电离等需要）"},
    "Main.print_every": {"en": "Timesteps between screen outputs", "zh": "屏幕输出间隔步数"},
    "Main.print_expected_disk_usage": {"en": "Print expected disk usage", "zh": "打印预期磁盘使用量"},
    "Main.random_seed": {"en": "Random seed", "zh": "随机种子"},
    "Main.number_of_AM": {"en": "Number of azimuthal modes (AMcylindrical)", "zh": "方位角模式数（AMcylindrical）"},
    "Main.number_of_AM_classical_Poisson_solver": {"en": "Azimuthal modes for classical Poisson solver", "zh": "经典Poisson求解器的方位角模式数"},
    "Main.number_of_AM_relativistic_field_initialization": {"en": "Azimuthal modes for relativistic field initialization", "zh": "相对论场初始化的方位角模式数"},
    "Main.use_BTIS3_interpolation": {"en": "Use B-TIS3 interpolation scheme", "zh": "使用B-TIS3插值方案"},
    "Main.custom_oversize": {"en": "Number of ghost cells per patch", "zh": "每个patch的幽灵单元格数"},
    # LoadBalancing
    "LoadBalancing": {"en": "Load balancing parameters", "zh": "负载均衡参数"},
    "LoadBalancing.initial_balance": {"en": "Balance load at initialization", "zh": "初始化时平衡负载"},
    "LoadBalancing.every": {"en": "Timesteps between load balancing", "zh": "负载均衡间隔步数"},
    "LoadBalancing.cell_load": {"en": "Computational load of one cell", "zh": "单个单元格的计算负载"},
    "LoadBalancing.frozen_particle_load": {"en": "Computational load of one frozen particle", "zh": "单个冻结粒子的计算负载"},
    # MultipleDecomposition
    "MultipleDecomposition": {"en": "Single-domain multiple decomposition (SDMD)", "zh": "单域多重分解(SDMD)"},
    "MultipleDecomposition.region_ghost_cells": {"en": "Ghost cells per region", "zh": "每个区域的幽灵单元格数"},
    # Vectorization
    "Vectorization": {"en": "SIMD vectorization control", "zh": "SIMD向量化控制"},
    "Vectorization.mode": {"en": "Vectorization mode", "zh": "向量化模式"},
    "Vectorization.reconfigure_every": {"en": "Timesteps between reconfiguration (adaptive mode)", "zh": "重新配置间隔步数（自适应模式）"},
    "Vectorization.initial_mode": {"en": "Default state when adaptive mode is activated", "zh": "自适应模式激活时的默认状态"},
    # MovingWindow
    "MovingWindow": {"en": "Moving window parameters", "zh": "移动窗口参数"},
    "MovingWindow.time_start": {"en": "Time when the window starts moving", "zh": "窗口开始移动的时间"},
    "MovingWindow.velocity_x": {"en": "Average velocity of moving window (0 to 1)", "zh": "移动窗口平均速度（0到1之间）"},
    "MovingWindow.number_of_additional_shifts": {"en": "Number of additional shifts", "zh": "额外偏移次数"},
    "MovingWindow.additional_shifts_time": {"en": "Time at which additional shifts occur", "zh": "额外偏移发生的时间"},
    # CurrentFilter
    "CurrentFilter": {"en": "Current filtering parameters", "zh": "电流滤波参数"},
    "CurrentFilter.model": {"en": "Current filtering model", "zh": "电流滤波模型"},
    "CurrentFilter.passes": {"en": "Number of filter passes per dimension", "zh": "每个维度的滤波次数"},
    "CurrentFilter.kernelFIR": {"en": "FIR kernel coefficients (customFIR model)", "zh": "FIR核系数（customFIR模型）"},
    # FieldFilter
    "FieldFilter": {"en": "Field filtering parameters", "zh": "场滤波参数"},
    "FieldFilter.model": {"en": "Field filtering model", "zh": "场滤波模型"},
    "FieldFilter.theta": {"en": "Friedman theta parameter (0 to 1)", "zh": "Friedman theta参数（0到1之间）"},
    # Species
    "Species": {"en": "Particle species definition", "zh": "粒子种类定义"},
    "Species.name": {"en": "Species name (must be >1 char, not start with 'm_')", "zh": "种类名称（必须多于1个字符，不能以m_开头）"},
    "Species.position_initialization": {"en": "Position initialization method", "zh": "位置初始化方法"},
    "Species.regular_number": {"en": "Number of regularly-spaced particles per cell per direction", "zh": "每个方向每个单元格的规则间隔粒子数"},
    "Species.momentum_initialization": {"en": "Momentum initialization method", "zh": "动量初始化方法"},
    "Species.particles_per_cell": {"en": "Number of particles per cell", "zh": "每个单元格的粒子数"},
    "Species.mass": {"en": "Particle mass in units of electron mass", "zh": "粒子质量（以电子质量为单位）"},
    "Species.atomic_number": {"en": "Atomic number (<101, for ionization & collisions)", "zh": "原子序数（<101，用于电离和碰撞）"},
    "Species.maximum_charge_state": {"en": "Maximum charge state (for from_rate ionization)", "zh": "最大电荷态（用于from_rate电离模型）"},
    "Species.number_density": {"en": "Number density in units of reference density", "zh": "数密度（以参考密度为单位）"},
    "Species.charge_density": {"en": "Charge density in units of reference density", "zh": "电荷密度（以参考密度为单位）"},
    "Species.charge": {"en": "Particle charge in units of elementary charge", "zh": "粒子电荷（以元电荷为单位）"},
    "Species.mean_velocity": {"en": "Initial drift velocity [vx,vy,vz] in units of c", "zh": "初始漂移速度[vx,vy,vz]（以光速c为单位）"},
    "Species.mean_velocity_AM": {"en": "Initial drift velocity in cylindrical coords (AM only)", "zh": "柱坐标系下的初始漂移速度（仅AM）"},
    "Species.temperature": {"en": "Initial temperature [Tx,Ty,Tz] in units of me*c^2", "zh": "初始温度[Tx,Ty,Tz]（以me*c^2为单位）"},
    "Species.boundary_conditions": {"en": "Particle boundary conditions", "zh": "粒子边界条件"},
    "Species.thermal_boundary_temperature": {"en": "Temperature of thermal boundaries", "zh": "热边界温度"},
    "Species.thermal_boundary_velocity": {"en": "Drift velocity after thermal boundaries", "zh": "热边界后的漂移速度"},
    "Species.time_frozen": {"en": "Time during which particles are frozen", "zh": "粒子冻结时间"},
    "Species.ionization_model": {"en": "Field ionization model", "zh": "场电离模型"},
    "Species.bsi_model": {"en": "Barrier Suppression Ionization correction model", "zh": "势垒抑制电离修正模型"},
    "Species.ionization_rate": {"en": "User-defined ionization rate function", "zh": "用户自定义电离速率函数"},
    "Species.ionization_electrons": {"en": "Name of electron species for ionization", "zh": "电离产生的电子种类名称"},
    "Species.is_test": {"en": "Flag for test particles", "zh": "测试粒子标志"},
    "Species.pusher": {"en": "Particle pusher type", "zh": "粒子推进器类型"},
    "Species.radiation_model": {"en": "Radiation reaction model", "zh": "辐射反作用模型"},
    "Species.radiation_photon_species": {"en": "Target photon species for Monte-Carlo radiation", "zh": "蒙特卡洛辐射的目标光子种类"},
    "Species.radiation_photon_sampling": {"en": "Macro-photons generated per emission event", "zh": "每次发射事件产生的宏光子数"},
    "Species.radiation_max_emissions": {"en": "Max Monte-Carlo emission events per timestep", "zh": "每时间步最大蒙特卡洛发射事件数"},
    "Species.radiation_photon_gamma_threshold": {"en": "Photon energy threshold for emission", "zh": "发射光子能量阈值"},
    "Species.relativistic_field_initialization": {"en": "Enable relativistic field initialization", "zh": "启用相对论场初始化"},
    "Species.multiphoton_Breit_Wheeler": {"en": "Electron & positron species for Breit-Wheeler", "zh": "Breit-Wheeler过程的电子和正电子种类"},
    "Species.multiphoton_Breit_Wheeler_sampling": {"en": "Sampling for Breit-Wheeler pair creation", "zh": "Breit-Wheeler对产生的采样数"},
    "Species.keep_interpolated_fields": {"en": "List of interpolated fields to keep in memory", "zh": "保留在内存中的插值场列表"},
    "Species.merging_method": {"en": "Particle merging method", "zh": "粒子合并方法"},
    "Species.merge_every": {"en": "Timesteps between merging events", "zh": "合并事件间隔步数"},
    "Species.merge_min_particles_per_cell": {"en": "Min particles per cell for merging", "zh": "合并所需的最小每单元格粒子数"},
    "Species.merge_max_packet_size": {"en": "Max particles per packet to merge", "zh": "每包最大合并粒子数"},
    "Species.merge_min_packet_size": {"en": "Min particles per packet to merge (>=4)", "zh": "每包最小合并粒子数（>=4）"},
    "Species.merge_momentum_cell_size": {"en": "Momentum-space discretization sub-groups", "zh": "动量空间离散化子组数"},
    "Species.merge_discretization_scale": {"en": "Momentum discretization scale", "zh": "动量离散化尺度"},
    "Species.merge_min_momentum": {"en": "Min momentum for log scale", "zh": "对数尺度的最小动量"},
    "Species.merge_min_momentum_cell_length": {"en": "Min sub-group length for momentum discretization", "zh": "动量离散化的最小子组长度"},
    "Species.merge_accumulation_correction": {"en": "Enable accumulation correction", "zh": "启用累积修正"},
    # ParticleInjector
    "ParticleInjector": {"en": "Particle injector definition", "zh": "粒子注入器定义"},
    "ParticleInjector.name": {"en": "Injector name", "zh": "注入器名称"},
    "ParticleInjector.species": {"en": "Target species name", "zh": "目标种类名称"},
    "ParticleInjector.box_side": {"en": "Injection boundary side", "zh": "注入边界侧"},
    "ParticleInjector.time_envelope": {"en": "Temporal envelope of injection", "zh": "注入的时间包络"},
    # Lasers (common)
    "Laser": {"en": "Generic laser definition", "zh": "通用激光定义"},
    "Laser.box_side": {"en": "Laser injection side", "zh": "激光注入侧"},
    "Laser.space_time_profile": {"en": "Full space-time magnetic field profiles", "zh": "完整时空磁场剖面"},
    "Laser.space_time_profile_AM": {"en": "Azimuthal Fourier modes for AM cylindrical", "zh": "AM圆柱几何的方位角傅里叶模式"},
    "Laser.omega": {"en": "Laser angular frequency", "zh": "激光角频率"},
    "Laser.chirp_profile": {"en": "Frequency chirp profile", "zh": "频率啁啾剖面"},
    "Laser.time_envelope": {"en": "Temporal envelope (field)", "zh": "时间包络（场）"},
    "Laser.space_envelope": {"en": "Spatial envelopes [Sy, Sz]", "zh": "空间包络[Sy, Sz]"},
    "Laser.phase": {"en": "Spatially-varying phases [phi_y, phi_z]", "zh": "空间变化相位[phi_y, phi_z]"},
    "Laser.delay_phase": {"en": "Extra phase delay for time envelopes", "zh": "时间包络的额外相位延迟"},
    # LaserPlanar1D
    "LaserPlanar1D": {"en": "1D planar laser", "zh": "一维平面激光"},
    "LaserPlanar1D.a0": {"en": "Normalized vector potential", "zh": "归一化矢量势"},
    "LaserPlanar1D.polarization_phi": {"en": "Polarization ellipse angle (rad)", "zh": "偏振椭圆角度（弧度）"},
    "LaserPlanar1D.ellipticity": {"en": "Polarization ellipticity (0 linear, ±1 circular)", "zh": "偏振椭圆率（0为线偏，±1为圆偏）"},
    "LaserPlanar1D.phase_offset": {"en": "Extra phase offset", "zh": "额外相位偏移"},
    # LaserGaussian2D
    "LaserGaussian2D": {"en": "2D Gaussian laser", "zh": "二维高斯激光"},
    "LaserGaussian2D.focus": {"en": "Focus position [X, Y]", "zh": "焦点位置[X, Y]"},
    "LaserGaussian2D.waist": {"en": "Beam waist", "zh": "光束腰斑"},
    "LaserGaussian2D.incidence_angle": {"en": "Incidence angle (rad)", "zh": "入射角（弧度）"},
    # LaserGaussian3D
    "LaserGaussian3D": {"en": "3D Gaussian laser", "zh": "三维高斯激光"},
    "LaserGaussian3D.focus": {"en": "Focus position [X, Y, Z]", "zh": "焦点位置[X, Y, Z]"},
    "LaserGaussian3D.incidence_angle": {"en": "Incidence angles [rot_y, rot_z] (rad)", "zh": "入射角[绕y, 绕z]（弧度）"},
    # LaserGaussianAM
    "LaserGaussianAM": {"en": "Gaussian laser for AM cylindrical", "zh": "AM圆柱高斯激光"},
    "LaserGaussianAM.focus": {"en": "Focus position [X]", "zh": "焦点位置[X]"},
    # LaserSmoothing2D
    "LaserSmoothing2D": {"en": "2D smoothed laser beam (random phase plate)", "zh": "二维平滑激光束（随机相位板）"},
    "LaserSmoothing2D.Lf": {"en": "Focal length", "zh": "焦距"},
    "LaserSmoothing2D.fnumber": {"en": "Focal length / aperture ratio", "zh": "焦距/孔径比"},
    "LaserSmoothing2D.N": {"en": "Number of phase plate elements", "zh": "相位板单元数"},
    "LaserSmoothing2D.rpp_random_seed": {"en": "Random seed for phase plate", "zh": "相位板随机种子"},
    "LaserSmoothing2D.temporal_smoothing": {"en": "Temporal smoothing type (None/Broadband/TSSD/LSSD)", "zh": "时间平滑类型"},
    "LaserSmoothing2D.temporal_smoothing_random_seed": {"en": "Random seed for temporal smoothing", "zh": "时间平滑随机种子"},
    "LaserSmoothing2D.omega_m": {"en": "Modulation frequency (fraction of omega)", "zh": "调制频率（omega的分数）"},
    "LaserSmoothing2D.modulation_depth": {"en": "Modulation depth m (bandwidth = 2m)", "zh": "调制深度m（带宽=2m）"},
    "LaserSmoothing2D.rpp_per_mode": {"en": "Change RPP for each mode", "zh": "为每种模式更换RPP"},
    "LaserSmoothing2D.rpp_seed_per_mode": {"en": "Seed list for each mode RPP", "zh": "每种模式RPP的种子列表"},
    # LaserSmoothing3D
    "LaserSmoothing3D": {"en": "3D smoothed laser beam", "zh": "三维平滑激光束"},
    "LaserSmoothing3D.N": {"en": "Number of phase plate elements [Ny, Nz]", "zh": "相位板单元数[Ny, Nz]"},
    "LaserSmoothing3D.direction": {"en": "TSSD transverse direction ('y' or 'z')", "zh": "TSSD横向方向（y或z）"},
    # LaserOffset
    "LaserOffset": {"en": "Laser defined at an offset plane (angular spectrum)", "zh": "偏移平面激光（角谱法）"},
    "LaserOffset.offset": {"en": "Distance from boundary to profile plane", "zh": "边界到剖面平面的距离"},
    "LaserOffset.extra_envelope": {"en": "Extra envelope at boundary", "zh": "边界处的额外包络"},
    "LaserOffset.keep_n_strongest_modes": {"en": "Number of Fourier modes to keep", "zh": "保留的傅里叶模式数"},
    "LaserOffset.angle": {"en": "Angle between boundary and profile plane", "zh": "边界与剖面平面之间的角度"},
    "LaserOffset.fft_time_window": {"en": "Sampling time for space_time_profile", "zh": "space_time_profile的采样时间"},
    "LaserOffset.fft_time_step": {"en": "Temporal step for sampling", "zh": "采样时间步长"},
    "LaserOffset.number_of_processes": {"en": "MPI processes for LaserOffset computation", "zh": "LaserOffset计算的MPI进程数"},
    "LaserOffset.file": {"en": "Path to precomputed LaserOffset h5 file", "zh": "预计算LaserOffset h5文件路径"},
    # LaserEnvelope
    "LaserEnvelope": {"en": "Generic laser envelope", "zh": "通用激光包络"},
    "LaserEnvelope.envelope_solver": {"en": "Envelope equation solver", "zh": "包络方程求解器"},
    "LaserEnvelope.envelope_profile": {"en": "Complex envelope profile", "zh": "复包络剖面"},
    "LaserEnvelope.Envelope_boundary_conditions": {"en": "Boundary conditions for envelope", "zh": "包络边界条件"},
    "LaserEnvelope.polarization_phi": {"en": "Polarization angle for ionization", "zh": "用于电离计算的偏振角"},
    "LaserEnvelope.ellipticity": {"en": "Polarization ellipticity (0 or 1)", "zh": "偏振椭圆率（0或1）"},
    # ExternalField
    "ExternalField": {"en": "External field initialization", "zh": "外场初始化"},
    "ExternalField.field": {"en": "Field name", "zh": "场名称"},
    "ExternalField.profile": {"en": "Spatial profile", "zh": "空间剖面"},
    # PrescribedField
    "PrescribedField": {"en": "Prescribed (non-self-consistent) EM field", "zh": "预设（非自洽）电磁场"},
    "PrescribedField.field": {"en": "Field name", "zh": "场名称"},
    "PrescribedField.profile": {"en": "Spatio-temporal profile", "zh": "时空剖面"},
    # Antenna
    "Antenna": {"en": "Antenna current source", "zh": "天线电流源"},
    "Antenna.field": {"en": "Current component name", "zh": "电流分量名称"},
    "Antenna.space_profile": {"en": "Spatial profile", "zh": "空间剖面"},
    "Antenna.time_profile": {"en": "Temporal profile", "zh": "时间剖面"},
    "Antenna.space_time_profile": {"en": "Space-time profile", "zh": "时空剖面"},
    # PartWall
    "PartWall": {"en": "Particle wall / boundary", "zh": "粒子墙/边界"},
    "PartWall.kind": {"en": "Wall type", "zh": "墙类型"},
    "PartWall.x": {"en": "Wall position in x", "zh": "x方向墙位置"},
    "PartWall.y": {"en": "Wall position in y", "zh": "y方向墙位置"},
    "PartWall.z": {"en": "Wall position in z", "zh": "z方向墙位置"},
    # Collisions
    "Collisions": {"en": "Binary collisions & reactions", "zh": "二元碰撞与反应"},
    "Collisions.species1": {"en": "First group of species names", "zh": "第一组种类名称"},
    "Collisions.species2": {"en": "Second group of species names", "zh": "第二组种类名称"},
    "Collisions.every": {"en": "Timesteps between collision computations", "zh": "碰撞计算间隔步数"},
    "Collisions.debug_every": {"en": "Timesteps between collision debug output", "zh": "碰撞调试输出间隔步数"},
    "Collisions.time_frozen": {"en": "Time during which collisions are disabled", "zh": "碰撞禁用时间"},
    "Collisions.coulomb_log": {"en": "Coulomb logarithm (0=auto, <0=off)", "zh": "库仑对数（0=自动，<0=关闭）"},
    "Collisions.coulomb_log_factor": {"en": "Factor multiplying Coulomb log", "zh": "库仑对数乘数因子"},
    "Collisions.ionizing": {"en": "Enable collisional ionization", "zh": "启用碰撞电离"},
    "Collisions.nuclear_reaction": {"en": "List of product species for nuclear reactions", "zh": "核反应产物种类列表"},
    "Collisions.nuclear_reaction_multiplier": {"en": "Rate multiplier for nuclear reactions", "zh": "核反应速率乘数"},
    # RadiationReaction
    "RadiationReaction": {"en": "Radiation reaction parameters", "zh": "辐射反作用参数"},
    "RadiationReaction.minimum_chi_continuous": {"en": "Threshold for continuous radiation", "zh": "连续辐射阈值"},
    "RadiationReaction.minimum_chi_discontinuous": {"en": "Threshold for discontinuous (MC) radiation", "zh": "不连续（MC）辐射阈值"},
    "RadiationReaction.table_path": {"en": "Path to external radiation tables", "zh": "外部辐射表路径"},
    "RadiationReaction.Niel_computation_method": {"en": "Method for Niel h-function", "zh": "Niel h函数计算方法"},
    # MultiphotonBreitWheeler
    "MultiphotonBreitWheeler": {"en": "Multiphoton Breit-Wheeler parameters", "zh": "多光子Breit-Wheeler参数"},
    "MultiphotonBreitWheeler.table_path": {"en": "Path to external Breit-Wheeler tables", "zh": "外部Breit-Wheeler表路径"},
    # DiagScalar
    "DiagScalar": {"en": "Scalar diagnostic", "zh": "标量诊断"},
    "DiagScalar.every": {"en": "Output period", "zh": "输出周期"},
    "DiagScalar.vars": {"en": "List of scalar variables to output", "zh": "输出标量变量列表"},
    "DiagScalar.precision": {"en": "Number of output digits", "zh": "输出位数"},
    # DiagFields
    "DiagFields": {"en": "Fields diagnostic", "zh": "场诊断"},
    "DiagFields.name": {"en": "Diagnostic name", "zh": "诊断名称"},
    "DiagFields.time_average": {"en": "Number of timesteps for averaging", "zh": "平均时间步数"},
    "DiagFields.fields": {"en": "List of field names", "zh": "场名称列表"},
    "DiagFields.subgrid": {"en": "Subgrid selection", "zh": "子网格选择"},
    "DiagFields.datatype": {"en": "HDF5 data type (double or float)", "zh": "HDF5数据类型（double或float）"},
    "DiagFields.flush_every": {"en": "Flush period", "zh": "刷新周期"},
    # DiagProbe
    "DiagProbe": {"en": "Probe diagnostic", "zh": "探针诊断"},
    "DiagProbe.origin": {"en": "Probe origin coordinates", "zh": "探针原点坐标"},
    "DiagProbe.corners": {"en": "Probe corner coordinates", "zh": "探针角点坐标"},
    "DiagProbe.vectors": {"en": "Probe vectors relative to origin", "zh": "相对于原点的探针矢量"},
    "DiagProbe.number": {"en": "Number of points per probe axis", "zh": "每个探针轴的点数"},
    "DiagProbe.time_integral": {"en": "Enable time integration", "zh": "启用时间积分"},
    # DiagParticleBinning
    "DiagParticleBinning": {"en": "Particle binning diagnostic", "zh": "粒子分箱诊断"},
    "DiagParticleBinning.deposited_quantity": {"en": "Quantity to deposit", "zh": "沉积量"},
    "DiagParticleBinning.species": {"en": "List of species names", "zh": "种类名称列表"},
    "DiagParticleBinning.axes": {"en": "List of binning axes", "zh": "分箱轴列表"},
    # DiagScreen
    "DiagScreen": {"en": "Screen diagnostic", "zh": "屏诊断"},
    "DiagScreen.shape": {"en": "Screen shape", "zh": "屏形状"},
    "DiagScreen.point": {"en": "Point defining screen", "zh": "定义屏的点"},
    "DiagScreen.vector": {"en": "Vector defining screen", "zh": "定义屏的矢量"},
    "DiagScreen.direction": {"en": "Counting direction", "zh": "计数方向"},
    # DiagRadiationSpectrum
    "DiagRadiationSpectrum": {"en": "Radiation spectrum diagnostic", "zh": "辐射谱诊断"},
    "DiagRadiationSpectrum.photon_energy_axis": {"en": "Photon energy axis", "zh": "光子能量轴"},
    # DiagTrackParticles
    "DiagTrackParticles": {"en": "Particle tracking diagnostic", "zh": "粒子跟踪诊断"},
    "DiagTrackParticles.filter": {"en": "Filter function for tracked particles", "zh": "跟踪粒子过滤函数"},
    "DiagTrackParticles.attributes": {"en": "List of attributes to record", "zh": "记录属性列表"},
    # DiagNewParticles
    "DiagNewParticles": {"en": "New-particle diagnostic", "zh": "新粒子诊断"},
    # DiagPerformances
    "DiagPerformances": {"en": "Performance diagnostic", "zh": "性能诊断"},
    "DiagPerformances.patch_information": {"en": "Enable patch-level info", "zh": "启用patch级信息"},
    # Checkpoints
    "Checkpoints": {"en": "Checkpoint / restart parameters", "zh": "检查点/重启参数"},
    "Checkpoints.dump_step": {"en": "Timesteps between dumps", "zh": "转储间隔步数"},
    "Checkpoints.dump_minutes": {"en": "Minutes between dumps", "zh": "转储间隔分钟数"},
    "Checkpoints.exit_after_dump": {"en": "Stop after first dump", "zh": "首次转储后停止"},
    "Checkpoints.keep_n_dumps": {"en": "Number of dumps to keep", "zh": "保留转储数"},
    "Checkpoints.file_grouping": {"en": "Max files per checkpoint directory", "zh": "每个检查点目录的最大文件数"},
    "Checkpoints.dump_deflate": {"en": "Compression level", "zh": "压缩级别"},
    "Checkpoints.restart_dir": {"en": "Directory of previous run to restart from", "zh": "重启来源的上次运行目录"},
    "Checkpoints.restart_number": {"en": "Dump number to restart from", "zh": "重启使用的转储编号"},
    # Common
    "every": {"en": "Number of timesteps between outputs (or time selection)", "zh": "输出间隔步数（或时间选择）"},
    "flush_every": {"en": "Timesteps between file flushes", "zh": "文件刷新间隔步数"},
    "name": {"en": "Name identifier", "zh": "名称标识符"},
    "time_average": {"en": "Number of timesteps for time averaging", "zh": "时间平均步数"},
}


def set_language(lang: str) -> None:
    """Set the documentation language ('en' or 'zh')."""
    global _LANGUAGE
    if lang not in ("en", "zh"):
        raise ValueError(f"Unsupported language: {lang!r}. Use 'en' or 'zh'.")
    _LANGUAGE = lang
    for updater in _DOC_REGISTRY:
        updater(lang)


def get_language() -> str:
    """Return the current documentation language."""
    return _LANGUAGE


def _(key: str, default: str = "") -> str:
    """Get translated text for the given key."""
    return _TRANSLATIONS.get(key, {}).get(_LANGUAGE, default)


def register_doc_updater(updater: Callable[[str], None]) -> None:
    """Register a callable that updates docstrings when language changes."""
    _DOC_REGISTRY.append(updater)
    updater(_LANGUAGE)


def _build_doc(class_name: str, param_docs: dict[str, str]) -> str:
    """Build a docstring from a class name and parameter docs."""
    lines = [_(class_name, class_name), ""]
    lang = get_language()
    if lang == "zh":
        lines.append("参数")
        lines.append("-" * 4)
    else:
        lines.append("Parameters")
        lines.append("-" * 10)
    for param, doc_key in param_docs.items():
        desc = _(doc_key, doc_key)
        lines.append(f"{param}: {desc}")
    return "\n".join(lines)
