
from dataclasses import dataclass

from .epsmodel import EpsModel


@dataclass
class Hallikainen85(EpsModel):
    """Dielectric mixing model for soils after Hallikainen et al. (1985).

    Uses empirical polynomial coefficients to calculate the real (e1) and 
    imaginary (e2) parts of soil permittivity across frequencies from 1.4 to 18 GHz.
    """

    def __post_init__(self):
        super().__post_init__()
        
        # Hallikainen-specific requirement validations
        assert self.clay is not None, "Hallikainen model requires clay content!"
        assert self.sand is not None, "Hallikainen model requires sand content!"
        assert self.freq is not None, "Hallikainen model is frequency-dependent!"
        assert self.mv is not None, "Hallikainen model requires volumetric moisture!"
        assert 0.0 <= self.clay <= 1.0, "Clay must be between 0 and 1"
        assert 0.0 <= self.sand <= 1.0, "Sand must be between 0 and 1"
        assert self.bulk is not None, "Hallikainen model requires bulk density!"

        self._init_coefficients()
        self.eps = self._calc_eps()

    def _init_coefficients(self):
        """Polynomial coefficients from Table II (Hallikainen et al., 1985).

        Structure: freq_GHz: {'real': [a0..c2], 'imag': [a0..c2]}
        Order of coefficients inside each list: [a0, a1, a2, b0, b1, b2, c0, c1, c2]
        """
        coeff_map = {
            1.4: {
                "real": [2.862, -0.012,  0.001,  3.803,  0.462, -0.341, 119.006, -0.500,  0.633],
                "imag": [0.356, -0.003, -0.008,  5.507,  0.044, -0.002,  17.753, -0.313,  0.206]
            },
            4.0: {
                "real": [2.927, -0.012, -0.001,  5.505,  0.371,  0.062, 114.826, -0.389, -0.547],
                "imag": [0.004,  0.001,  0.002,  0.951,  0.005, -0.010,  16.759,  0.192,  0.290]
            },
            6.0: {
                "real": [1.993,  0.002,  0.015, 38.086, -0.176, -0.633,  10.720,  1.256,  1.522],
                "imag": [-0.123, 0.002,  0.003,  7.502, -0.058, -0.116,   2.942,  0.452,  0.543]
            },
            8.0: {
                "real": [1.997,  0.002,  0.018, 25.579, -0.017, -0.412,  39.793,  0.723,  0.941],
                "imag": [-0.201, 0.003,  0.003, 11.266, -0.085, -0.155,   0.194,  0.584,  0.581]
            },
            10.0: {
                "real": [2.502, -0.003, -0.003, 10.101,  0.221, -0.004,  77.482, -0.061, -0.135],
                "imag": [-0.070, 0.000,  0.001,  6.620,  0.015, -0.081,  21.578,  0.293,  0.332]
            },
            12.0: {
                "real": [2.220, -0.001,  0.012, 26.473,  0.013, -0.523,  34.333,  0.284,  1.062],
                "imag": [-0.142, 0.001,  0.003, 11.868, -0.059, -0.225,   7.817,  0.570,  0.801]
            },
            14.0: {
                "real": [2.301,  0.001,  0.009, 17.918,  0.084, -0.282,  50.149,  0.012,  0.387],
                "imag": [-0.096, 0.001,  0.002,  8.583, -0.005, -0.153,  28.707,  0.297,  0.357]
            },
            16.0: {
                "real": [2.237,  0.002,  0.009, 15.505,  0.076, -0.217,  48.260,  0.168,  0.289],
                "imag": [-0.027, -0.001, 0.003,  6.179,  0.074, -0.086,  34.126,  0.143,  0.206]
            },
            18.0: {
                "real": [1.912,  0.007,  0.021, 29.123, -0.190, -0.545,   6.960,  0.822,  1.195],
                "imag": [-0.071, 0.000,  0.003,  6.938,  0.029, -0.128,  29.945,  0.275,  0.377]
            }
        }

        # Find the closest experimental frequency block
        available_freqs = list(coeff_map.keys())
        closest_freq = min(available_freqs, key=lambda x: abs(x - self.freq))

        if abs(self.freq - closest_freq) > 0.1:
            print(f"WARNING: Frequency {self.freq} GHz not explicitly matched. "
                  f"Using closest coefficients from {closest_freq} GHz.")

        self.c = coeff_map[closest_freq]

    def _poly_calc(self, coeffs):
        """Helper to run the polynomial formula."""
        S = self.sand * 100.0 if self.sand <= 1.0 else self.sand
        C = self.clay * 100.0 if self.clay <= 1.0 else self.clay
        mv = self.mv

        # e = (a0 + a1*S + a2*C) + (b0 + b1*S + b2*C)*mv + (c0 + c1*S + c2*C)*mv^2
        term1 = coeffs[0] + coeffs[1] * S + coeffs[2] * C
        term2 = (coeffs[3] + coeffs[4] * S + coeffs[5] * C) * mv
        term3 = (coeffs[6] + coeffs[7] * S + coeffs[8] * C) * (mv ** 2)

        return term1 + term2 + term3

    def _calc_eps(self):
        """Calculate complex dielectric permittivity."""
        e1 = self._poly_calc(self.c["real"])
        e2 = self._poly_calc(self.c["imag"])
        
        return e1 + 1.j * e2
    