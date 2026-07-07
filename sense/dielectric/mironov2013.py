
from dataclasses import dataclass

import numpy as np

from .epsmodel import EpsModel


@dataclass
class Mironov2013(EpsModel):
    """Generalized Multi-Relaxation Refractive Mixing Dielectric Model (GRMDM).
    
    Based on Mironov et al. (2013) for frequencies from 0.2 to 14.8 GHz.
    Considers dipole and ionic Maxwell-Wagner relaxations via double Debye behavior.
    """
    # Specific input configurations for the Mironov Model
    # Defaulting to the spectroscopic parameters for black clay soil at 20°C
    M_t1: float = 0.176  # Maximum bound water fraction
    M_t2: float = 0.310  # Maximum bound + tightly bound water fraction

    def __post_init__(self):
        super().__post_init__()
        
        # Mironov-specific requirement validations
        assert self.clay is not None, "Mironov model requires clay content!"
        assert self.sand is not None, "Mironov model requires sand content!"
        assert self.freq is not None, "Mironov model is frequency-dependent!"
        assert self.mv is not None, "Mironov model requires volumetric moisture!"
        assert 0.0 <= self.clay <= 1.0, "Clay must be between 0 and 1"
        assert 0.0 <= self.sand <= 1.0, "Sand must be between 0 and 1"
        assert self.bulk is not None, "Mironov model requires bulk density!"
    
        # Vacuum permittivity (F/m)
        self.eps_0 = 8.854e-12 
        
        # Initialize spectroscopic parameters from Table 1
        self._init_spectroscopic_parameters()
        
        # Calculate complex dielectric permittivity spectra
        self.eps = self._calc_eps()

    def _init_spectroscopic_parameters(self):
        """Load parameters for bound (b), tightly bound (t), and unbound (u) waters.
        
        Values Table 1 Mironov et al. (2013) for black clay soil.
        """
        # Relaxation times transformed to standard SI units (seconds)
        self.params = {
            "b": {
                "eps_0L": 750.0, "eps_0H": 40.0,
                "tau_L": 5.5e-9,  # 5.5 ns
                "tau_H": 12.5e-12, # 12.5 ps
                "sigma": 0.001    # S/m
            },
            "t": {
                "eps_0L": 150.0, "eps_0H": 140.0,
                "tau_L": 0.06e-9, # 0.06 ns
                "tau_H": 8.0e-12,  # 8.0 ps
                "sigma": 0.18     # S/m
            },
            "u": {
                "eps_0L": 100.0, "eps_0H": 100.0, # Single Debye variant (eps_0L = eps_0H)
                "tau_L": 10.6e-12, # Treat as dipole matching
                "tau_H": 10.6e-12, # 10.6 ps
                "sigma": 0.4      # S/m
            }
        }

    def _get_water_permittivity(self, p_key):
        """Fetch parameters for a specific water type and compute complex permittivity."""
        p = self.params[p_key]
        
        # Inject active parameters as instance attributes
        self.eps_0L = p["eps_0L"]
        self.eps_0H = p["eps_0H"]
        self.tau_L = p["tau_L"]
        self.tau_H = p["tau_H"]
        
        # Call the parent class's math logic explicitly
        return super()._double_debye()

    def _calc_eps(self):
        """Calculate total soil complex dielectric permittivity using Eqs. (1), (2), & (6)."""

        M = self.mv  # Weight moisture input
        
        # Evaluate the individual water types using Double Debye
        eps_b = self._get_water_permittivity("b")
        eps_t = self._get_water_permittivity("t")
        eps_u = self._get_water_permittivity("u")

        # Complex refractive indices (CRI) from Eq. (3)
        n_b, k_b = np.real(np.sqrt(eps_b)), np.imag(np.sqrt(eps_b))
        n_t, k_t = np.real(np.sqrt(eps_t)), np.imag(np.sqrt(eps_t))
        n_u, k_u = np.real(np.sqrt(eps_u)), np.imag(np.sqrt(eps_u))

        # Organo-mineral matrix CRI defaults (from text section 3)
        n_m_norm = 0.45
        k_m_norm = 0.001

        # Determine bounds and step integrations for Refractive Indexes (Eq 1 & 2)
        if M <= self.M_t1:
            n_s = 1 + n_m_norm * self.bulk + (n_b - 1) * M * self.bulk
            k_s = k_m_norm * self.bulk + k_b * M * self.bulk
            # Static Conductivity term (Eq. 6)
            sigma_sum = M * self.params["b"]["sigma"]

        elif self.M_t1 < M <= self.M_t2:
            n_s = (1 + n_m_norm * self.bulk + (n_b - 1) * self.M_t1 * self.bulk 
                   + (n_t - 1) * (M - self.M_t1) * self.bulk)
            k_s = (k_m_norm * self.bulk + k_b * self.M_t1 * self.bulk 
                   + k_t * (M - self.M_t1) * self.bulk)
            # Static Conductivity term (Eq. 6)
            sigma_sum = (self.M_t1 * self.params["b"]["sigma"] 
                         + (M - self.M_t1) * self.params["t"]["sigma"])

        else: # M > M_t2
            n_s = (1 + n_m_norm * self.bulk + (n_b - 1) * self.M_t1 * self.bulk 
                   + (n_t - 1) * (self.M_t2 - self.M_t1) * self.bulk 
                   + (n_u - 1) * (M - self.M_t2) * self.bulk)
            k_s = (k_m_norm * self.bulk + k_b * self.M_t1 * self.bulk 
                   + k_t * (self.M_t2 - self.M_t1) * self.bulk 
                   + k_u * (M - self.M_t2) * self.bulk)
            # Static Conductivity term (Eq. 6)
            sigma_sum = (self.M_t1 * self.params["b"]["sigma"] 
                         + (self.M_t2 - self.M_t1) * self.params["t"]["sigma"] 
                         + (M - self.M_t2) * self.params["u"]["sigma"])

        # Combine parts back to Complex Dielectric Permittivity (Eq. 5 and 6)
        e1_soil = n_s**2 - k_s**2
        
        # Imaginary component contains bias currents (2*ns*ks) + ohmic conductivity losses
        e2_soil = (2 * n_s * k_s) + (self.bulk * sigma_sum) / (self.omega * self.eps_0)

        return e1_soil + 1.j * e2_soil