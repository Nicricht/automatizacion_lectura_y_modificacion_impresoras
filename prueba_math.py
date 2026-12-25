import math

v=0.3
objetivo = 0.1+0.2
print(v==objetivo)
iguales=math.isclose(v,objetivo,
	rel_tol=1e-12,
	abs_tol=1e-9
)
print(iguales)
