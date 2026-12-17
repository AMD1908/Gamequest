import numpy as np
import matplotlib.pyplot as plt

# Коэффициент A из условия нормировки
A = 18

# Плотность f(x)
def f(x):
    x = np.asarray(x)
    y = np.zeros_like(x, dtype=float)
    mask = (x > 0) & (x <= 1/3)
    y[mask] = A * x[mask]
    return y

# Функция распределения F(x)
def F(x):
    x = np.asarray(x)
    y = np.zeros_like(x, dtype=float)
    mask_mid = (x > 0) & (x <= 1/3)
    y[mask_mid] = 9 * x[mask_mid]**2
    y[x > 1/3] = 1.0
    return y

# Сетка по x
x = np.linspace(-0.2, 0.6, 1000)

# 1) График плотности
plt.figure(figsize=(8, 5))
plt.axhline(0, linewidth=1)
plt.axvline(0, linewidth=1)
plt.plot(x, f(x), linewidth=2)
plt.scatter([0, 1/3], [0, A*(1/3)], s=60)
plt.title("Плотность распределения f(x)")
plt.xlabel("x")
plt.ylabel("f(x)")
plt.grid(True)
plt.show()

# 2) График функции распределения
plt.figure(figsize=(8, 5))
plt.axhline(0, linewidth=1)
plt.axvline(0, linewidth=1)
plt.plot(x, F(x), linewidth=2)
plt.scatter([0, 1/3], [0, 1], s=60)
plt.title("Функция распределения F(x)")
plt.xlabel("x")
plt.ylabel("F(x)")
plt.ylim(-0.05, 1.05)
plt.grid(True)
plt.show()