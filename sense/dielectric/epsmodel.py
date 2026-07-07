
from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass
class EpsModel:
    """Generic model for dielectric mixing models."""

    clay: Optional[float] = None # clay content as fractional volume
    sand: Optional[float] = None # sand content as fractional volume
    mv: Optional[float | np.ndarray] = None # volumetric soil moisture content [cm**3/cm**3] = [g/cm**3]
    freq: Optional[float | np.ndarray] = None # frequency [GHz]
    bulk: float = 1.65 # bulk density [g/cm**3]; default: 1.65
    temp: float = 23.0 # temperature [°C]; default 23°C
    debye: Optional[str] = None # Debye model type: 'single_debye', 'single_debye_conductivity', or 'double_debye'
    
    # double debye parameters (for water types: bound, tightly bound, and unbound)
    eps_0L: Optional[float] = None
    eps_0H: Optional[float] = None
    tau_L: Optional[float] = None
    tau_H: Optional[float] = None

    def _calc_sigma(self) -> float:
        """Calculate effective soil conductivity based on texture and bulk density."""
        if self.bulk is not None and self.sand is not None and self.clay is not None:
            return -1.645 + 1.939 * self.bulk - 2.256 * self.sand + 1.594 * self.clay
        return 0.0

    def __post_init__(self):
        """Universal physical validation and shared property calculations."""
        # Validate only what is globally true for all soil models        
        
        if self.mv is not None:
            mv_arr = np.asanyarray(self.mv)
            assert np.all((mv_arr >= 0.0) & (mv_arr <= 1.0)), (
                "Volumetric moisture must be between 0.0 and 1.0"
            )

        if self.bulk is not None:
            assert 0.1 <= self.bulk <= 3.0, f"Physically unrealistic bulk density: {self.bulk} g/cm³"

        # Validate and compute frequency properties if a frequency is provided
        if self.freq is not None:
            if isinstance(self.freq, np.ndarray):
                assert np.all(self.freq > 0.0), "All frequency values must be > 0"
            else:
                assert self.freq > 0.0, "Frequency must be > 0"
            
            self.f = self.freq * 10**9 
            self.omega = 2 * np.pi * self.f

        # High-frequency permittivity limit of water determined by Lane and Saxton 1952 (E.4.15)
        self.eps_inf = 4.9

        # Safe initialization: Compute sigma if this specific type is requested early
        if self.debye == 'single_debye_conductivity':
            self.sigma = self._calc_sigma()

    def _single_debye(self):
        """single Debye model calculation.

        1) single Debye dielectric model for pure water. Eqs. 4.14
        2) single Debye model with conductivity term for e2. Eqs. 4.67.
        """

        ew_0 = (
            88.045
            - 0.4147 * self.temp
            + 6.295e-4 * self.temp**2
            + 1.075e-5 * self.temp**3
        )
        tau_w = (
            (1.1109e-10
            - 3.824e-12 * self.temp
            + 6.938e-14 * self.temp**2
            - 5.096e-16 * self.temp**3)
            / (2. * np.pi)
        )
        e1 = self.eps_inf + (ew_0 - self.eps_inf) / (1 + (self.omega * tau_w)**2)

        if self.debye == 'single_debye':
            # single Debye dielectric model for pure water. Eqs. 4.14
            e2 = self.omega * tau_w * (ew_0 - self.eps_inf) / (1 + (self.omega * tau_w)**2)
        elif self.debye == 'single_debye_conductivity':
            # Debye model with conductivity term for e2. Eqs. 4.67
            e2 = (
                self.omega * tau_w * (ew_0 - self.eps_inf)
                / (1 + (self.omega * tau_w)**2)
                + (2.65 - self.bulk) / 2.65 / self.mv
                * self.sigma / (self.omega * 8.854e-12)
            )
        return e1 + 1.j *e2

    def _double_debye(self):
        """Double Debye relaxation model for complex liquids.
        
        Accounts for both low-frequency ionic and high-frequency dipole relaxations.
        Handles both scalar and array frequencies.
        """
        
        # Real part calculation
        term1_real = (self.eps_0L - self.eps_0H) / (1 + (self.omega * self.tau_L)**2)
        term2_real = (self.eps_0H - self.eps_inf) / (1 + (self.omega * self.tau_H)**2)
        e1 = term1_real + term2_real + self.eps_inf

        # Imaginary part calculation from bias currents
        term1_imag = (
            ((self.omega * self.tau_L) * (self.eps_0L - self.eps_0H)) 
            / (1 + (self.omega * self.tau_L)**2)
        )
        term2_imag = (
            ((self.omega * self.tau_H) * (self.eps_0H - self.eps_inf)) 
            / (1 + (self.omega * self.tau_H)**2)
        )
        e2 = term1_imag + term2_imag

        return e1 + 1.j * e2