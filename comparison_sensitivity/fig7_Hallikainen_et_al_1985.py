"""
Fig 7 from Hallikainen et al 1985
check of Hallikainen85 model

Shape of the graphs looks fine
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import sys
sys.path.append(os.path.abspath(os.path.dirname(__file__)) + os.sep + '..')
from sense.dielectric import Hallikainen85

# 1. Soil Textures from Table I of Hallikainen et al. (1985)
selected_soils = {
    "Field 1: Sandy Loam": {"sand": 0.5151, "clay": 0.1343, "bulk": 1.64},
    "Field 3: Silt Loam":  {"sand": 0.3063, "clay": 0.1348, "bulk": 1.57},
    "Field 5: Silty Clay": {"sand": 0.0502, "clay": 0.4738, "bulk": 1.47}
}

# Volumetric moisture sweep up to 0.55 cm³/cm³ to match the paper's axes
mv_range = np.linspace(0.0, 0.55, 100)
frequencies = [4.0, 10.0, 18.0]

# Mapped colors for frequencies instead of soil types
freq_colors = {4.0: "#1f77b4", 10.0: "#ff7f0e", 18.0: "#2ca02c"}

# 2. Iterate through each soil type to create an independent plot
for soil_name, properties in selected_soils.items():
    fig, ax = plt.subplots(figsize=(7, 6))
    
    real_handles = []
    
    for freq in frequencies:
        current_mv = np.copy(mv_range)
        
        # Instantiate your custom class
        model = Hallikainen85(
            sand=properties["sand"],
            clay=properties["clay"],
            bulk=properties["bulk"],
            freq=freq,
            mv=current_mv
        )
        
        eps_complex = model.eps
        eps_prime = np.real(eps_complex)       
        eps_double_prime = np.imag(eps_complex) 
        
        # Plot Real component (\varepsilon') as SOLID lines
        line_r, = ax.plot(
            mv_range, eps_prime, 
            color=freq_colors[freq], lw=2.5, 
            label=f"{freq} GHz"
        )
        real_handles.append(line_r)
        
        # Plot Imaginary component (\varepsilon'') as DOTTED lines
        ax.plot(
            mv_range, eps_double_prime, 
            color=freq_colors[freq], lw=2.0, 
            linestyle=":"
        )

    # --- Graph Styling ---
    ax.set_title(f"Dielectric Properties for {soil_name} ($T = 23^\\circ$C)", fontsize=12, fontweight="bold", pad=15)
    ax.set_xlabel(r"Volumetric Moisture $m_v$ [$\text{cm}^3/\text{cm}^3$]", fontsize=11)
    ax.set_ylabel(r"Permittivity Components ($\varepsilon'$ and $\varepsilon''$)", fontsize=11)
    
    ax.set_xlim(0.0, 0.5)
    ax.set_ylim(0, 30)
    ax.grid(True, linestyle=":", alpha=0.6)
    
    # FIX: Added 'r' raw-string prefix here to handle \varepsilon parsing correctly
    legend_freqs = ax.legend(handles=real_handles, loc="upper left", title=r"Frequencies (Solid = $\varepsilon'$)")
    ax.add_artist(legend_freqs)
    
    # Secondary style helper legend for line types
    mock_line = plt.Line2D([0], [0], color='gray', linestyle=':', lw=2)
    ax.legend([mock_line], [r"Dotted Lines = $\varepsilon''$ (Loss)"], loc='center left', bbox_to_anchor=(0.01, 0.65))
    
    plt.tight_layout()

# Display all three separate figures
plt.show()