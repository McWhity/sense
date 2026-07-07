"""
Fig 1 from Mironov et al 2013
check of Mironov2013 model

Shape of the graphs looks fine
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import sys
sys.path.append(os.path.abspath(os.path.dirname(__file__)) + os.sep + '..')
from sense.dielectric import Mironov2013

# 1. Experimental data points from Table 1 (Moisture vs. Dry Bulk Density)
figure_curves = {
    1: {"M": 0.021, "bulk": 1.413},
    2: {"M": 0.168, "bulk": 1.123},
    3: {"M": 0.190, "bulk": 1.389},
    4: {"M": 0.248, "bulk": 1.499},
    5: {"M": 0.292, "bulk": 1.555},
    6: {"M": 0.335, "bulk": 1.408}
}

# 2. Define the frequency range exactly from 0.2 GHz to 14.8 GHz
freq_ghz_range = np.logspace(np.log10(0.2), np.log10(14.8), 200)

# Setup a side-by-side subplot layout
fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(13, 6))

# Colors chosen to distinguish the 6 moisture curves
colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]

for curve_num, data in figure_curves.items():
    eps_prime_list = []
    eps_double_prime_list = []
    
    # Sweep through frequencies for the current fixed moisture level
    for f_ghz in freq_ghz_range:
        # Instantiate the Mironov model
        model = Mironov2013(
            sand=0.3, 
            clay=0.3, 
            bulk=data["bulk"], 
            freq=f_ghz,  # Adjusted to f_ghz * 1e9 if your base class expects Hz
            mv=data["M"]
        )
        
        eps_complex = model.eps
        eps_prime_list.append(np.real(eps_complex))
        eps_double_prime_list.append(np.imag(eps_complex))
        
    # --- Plot Panel a: Real Component ---
    ax_a.plot(freq_ghz_range, eps_prime_list, color=colors[curve_num-1], lw=2, label=f"{curve_num} ($M$={data['M']})")
    
    # --- Plot Panel b: Imaginary Component ---
    ax_b.plot(freq_ghz_range, eps_double_prime_list, color=colors[curve_num-1], lw=2)

# --- Styling Panel a (Real Component \varepsilon') ---
ax_a.set_title("a", fontsize=14, fontweight="bold", loc="center", pad=10)
ax_a.set_xlabel("f, GHz", fontsize=11)
ax_a.set_ylabel(r"$\varepsilon'$", fontsize=14, rotation=0, labelpad=15)

# X-Axis Logarithmic Configuration & Tick Formatting
ax_a.set_xscale("log")
ax_a.set_xlim(0.1, 20.0)
ax_a.set_xticks([0.1, 1, 10])
ax_a.get_xaxis().set_major_formatter(plt.ScalarFormatter()) # Keeps tick labels clean (e.g. "1" instead of "10^0")

ax_a.set_ylim(0, 45)
ax_a.grid(True, which="both", linestyle=":", alpha=0.5)
ax_a.legend(loc="upper right", title="Moisture Levels")

# --- Styling Panel b (Imaginary Component \varepsilon'') ---
ax_b.set_title("b", fontsize=14, fontweight="bold", loc="center", pad=10)
ax_b.set_xlabel("f, GHz", fontsize=11)
ax_b.set_ylabel(r"$\varepsilon''$", fontsize=14, rotation=0, labelpad=15)

# X-Axis Logarithmic Configuration & Tick Formatting
ax_b.set_xscale("log")
ax_b.set_xlim(0.1, 20.0)
ax_b.set_xticks([0.1, 1, 10])
ax_b.get_xaxis().set_major_formatter(plt.ScalarFormatter())

ax_b.set_ylim(0, 35)
ax_b.grid(True, which="both", linestyle=":", alpha=0.5)

# Global Figure Title
fig.suptitle("Fig. 1. Recreated Complex Dielectric Permittivity (CDP) Spectra", fontsize=12, fontweight="bold", y=0.98)

plt.tight_layout()
plt.show()