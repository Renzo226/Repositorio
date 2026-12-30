import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
x=np.linspace(start=-3,stop=3,num=1000)
y=np.sin(x**2)*np.exp(x**2)

plt.plot(x,y)

plt.show()

