from dataclasses import dataclass

from .epsmodel import EpsModel

@dataclass
class Topp80(EpsModel):
    """Dielectric mixing model for soils after Topp et al. (1980)."""

    def __post_init__(self):
        super().__post_init__()
        
        assert self.mv is not None, "Topp model requires volumetric moisture (mv)"
        
        self.eps = self._calc_eps()

    def _calc_eps(self):
        e1 = 3.03 + 9.3 * self.mv + 146.0 * (self.mv**2) - 76.7 * (self.mv**3)
        
        # It has no imaginary part, so we append 0.j to keep type consistency
        return e1 + 0.j
    