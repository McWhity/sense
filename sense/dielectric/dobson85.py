
from dataclasses import dataclass

import numpy as np

from .epsmodel import EpsModel


@dataclass
class Dobson85(EpsModel):
    """Dielectric mixing model for soils After Dobson et al. (1985).

    Coding after Ulaby (2014), Chapter 4
    """

    def __post_init__(self):
        super().__post_init__()

        # Dobson-specific requirement validations
        assert self.clay is not None, "Dobson model requires clay content!"
        assert self.sand is not None, "Dobson model requires sand content!"
        assert self.freq is not None, "Dobson model is frequency-dependent!"
        assert self.mv is not None, "Dobson model requires volumetric moisture!"
        assert 0.0 <= self.clay <= 1.0, "Clay fraction must be between 0 and 1"
        assert 0.0 <= self.sand <= 1.0, "Sand fraction must be between 0 and 1"
        assert self.bulk is not None, "Dobson model requires bulk density!"

        self._init_model_parameters()
        self.ew = self._calc_ew()
        self.eps = self._calc_eps()

    def _calc_ew(self):
        """Calculate dielectric permittivity of free water.

        Using either the Debye model or a more simplistic approach.
        """
        if self.debye == 'single_debye' or self.debye == 'single_debye_conductivity':
            # single Debye dielectric model for pure water. Eqs. 4.14
            # or Debye model with conductivity term for e2. Eqs. 4.67
            return self._single_debye()
        else:
            # default setting
            # simplistic approach using Eq. 4.69
            return self._simple_ew()

    def _simple_ew(self):
        """Simplistic approach with T=23°C, bulk density = 1.7 g/cm3.

        Eq. 4.69. (Ulaby et al., 2014)
        """
        f0 = 18.64   # relaxation frequency [GHz]
        hlp = self.freq/f0
        e1 = 4.9 + (74.1)/(1.+hlp**2.)
        e2 =(74.1*hlp)/(1.+hlp**2.) + 6.46 * self.sigma/self.freq
        return e1 + 1.j * e2

    def _init_model_parameters(self):
        """Model parameters, eq. 4.68, Ulaby (2014)."""
        self.alpha = 0.65
        self.beta1 = 1.27-0.519*self.sand - 0.152*self.clay
        self.beta2 = 2.06 - 0.928*self.sand -0.255*self.clay
        self.sigma = self._calc_sigma()

    def _calc_eps(self):
        """Calculate dielectric permittivity. Eq. 4.66 (Ulaby et al., 2014)."""
        e1 = (1. + 0.66 * self.bulk
            + self.mv**self.beta1 * np.real(self.ew)**self.alpha - self.mv
        ) ** (1. / self.alpha)
        e2 = np.imag(self.ew)*self.mv**self.beta2
        return e1 + 1.j*e2

