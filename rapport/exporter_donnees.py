"""Exporte en .dat (pour pgfplots) les données déjà produites par lorenz.py et video/preparer.py."""
import numpy as np

tw = np.load("../twin_trajectories.npz")
t, a, b = tw["t"], tw["a"], tw["b"]
k = t <= 25
np.savetxt("donnees/attracteur.dat", np.c_[a[k][::4, 0], a[k][::4, 2]], header="x z", comments="", fmt="%.3f")
k2 = (t >= 10.5) & (t <= 13.5)                       # autour de la séparation
np.savetxt("donnees/separation.dat", np.c_[a[k2][::2, 0], a[k2][::2, 2], b[k2][::2, 0], b[k2][::2, 2]],
           header="xa za xb zb", comments="", fmt="%.3f")
k3 = t <= 25
np.savetxt("donnees/xt.dat", np.c_[t[k3][::4], a[k3][::4, 0], b[k3][::4, 0]], header="t xa xb", comments="", fmt="%.3f")
dv = np.load("../video/divergence_moyenne.npz")
np.savetxt("donnees/divergence.dat", np.c_[dv["t"], 10 ** dv["log10_d"]], header="t d", comments="", fmt="%.4e")
print(len(t), float(tw["t_cross"]))
