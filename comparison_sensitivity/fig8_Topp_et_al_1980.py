"""
Fig 8 from Topp et al 1980
check of Topp80 model

Shape of the graphs looks fine
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import sys
sys.path.append(os.path.abspath(os.path.dirname(__file__)) + os.sep + '..')
from sense.dielectric import Topp80

mv = np.linspace(0.01, 0.45, 100)
Topp = Topp80(mv=mv)
fig = plt.figure(figsize=(5, 7))
plt.plot(mv, Topp.eps.real, color='blue', label='Topp80')
plt.xlim(0.0, 0.6)
plt.xlabel('Water Content')
plt.ylim(0.0, 50.0)
plt.ylabel('Dielectric Constant ($\epsilon^\prime$)')
plt.grid()
plt.title('Topp et al. 1980')

plt.show()