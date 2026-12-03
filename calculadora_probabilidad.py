#!/usr/bin/env python3
"""
Calculadora de probabilidad - Parcial 1 de Probabilidad y Estadística (MOCA, UAEM)

Alumno: Lic. Gerardo Manuel Bustos Preciado
Profesora: Dra. Elizabeth Santiago del Ángel

Temas:
  Módulo 1: conteo, probabilidad clásica, regla de la suma, multiplicación,
            probabilidad conjunta, condicional, total y Bayes.
  Módulo 2: distribución discreta general (E, V, σ, F), uniforme discreta,
            binomial e hipergeométrica.
"""

from math import comb, sqrt, prod, exp, factorial, erf, pi, ceil, floor
from collections import Counter


# ----------------------------------------------------------------------
# Utilidades de entrada
# ----------------------------------------------------------------------
def leer_numero(mensaje, minimo=None, maximo=None):
    """Lee un número; acepta decimales (0.25) o fracciones (1/4)."""
    while True:
        texto = input(mensaje).strip().replace(",", ".")
        try:
            if "/" in texto:
                num, den = texto.split("/")
                valor = float(num) / float(den)
            else:
                valor = float(texto)
        except (ValueError, ZeroDivisionError):
            print("  ✗ Entrada inválida. Intenta de nuevo.")
            continue
        if minimo is not None and valor < minimo:
            print(f"  ✗ El valor debe ser ≥ {minimo}.")
            continue
        if maximo is not None and valor > maximo:
            print(f"  ✗ El valor debe ser ≤ {maximo}.")
            continue
        return valor


def leer_probabilidad(mensaje):
    return leer_numero(mensaje, 0, 1)


def leer_entero(mensaje, minimo=None, maximo=None):
    while True:
        texto = input(mensaje).strip()
        try:
            valor = int(texto)
        except ValueError:
            print("  ✗ Debes ingresar un número entero.")
            continue
        if minimo is not None and valor < minimo:
            print(f"  ✗ El valor debe ser ≥ {minimo}.")
            continue
        if maximo is not None and valor > maximo:
            print(f"  ✗ El valor debe ser ≤ {maximo}.")
            continue
        return valor


def leer_lista(mensaje, cantidad=None):
    """Lee una lista de números separados por comas o espacios."""
    while True:
        texto = input(mensaje).strip().replace(",", " ")
        try:
            valores = []
            for t in texto.split():
                if "/" in t:
                    a, b = t.split("/")
                    valores.append(float(a) / float(b))
                else:
                    valores.append(float(t))
        except (ValueError, ZeroDivisionError):
            print("  ✗ Entrada inválida. Usa números separados por comas.")
            continue
        if not valores:
            print("  ✗ Debes ingresar al menos un valor.")
            continue
        if cantidad is not None and len(valores) != cantidad:
            print(f"  ✗ Se esperaban {cantidad} valores y se recibieron {len(valores)}.")
            continue
        return valores


def leer_opcion(mensaje, opciones):
    while True:
        r = input(mensaje).strip()
        if r in opciones:
            return r
        print(f"  ✗ Opción inválida. Elige entre: {', '.join(opciones)}")


def mostrar(titulo, valor, decimales=4):
    print(f"\n  ➜ {titulo} = {valor:.{decimales}f}")


# ----------------------------------------------------------------------
# MÓDULO 1
# ----------------------------------------------------------------------
def conteo_multiplicacion():
    print("\n--- Regla de multiplicación (conteo) ---")
    k = leer_entero("¿Cuántos conjuntos (k)? ", 1)
    tamanos = [leer_entero(f"  Número de elementos del conjunto {i + 1}: ", 1)
               for i in range(k)]
    total = prod(tamanos)
    print(f"\n  ➜ {' × '.join(map(str, tamanos))} = {total} formas distintas")


def probabilidad_clasica():
    print("\n--- Probabilidad clásica P(A) = n / N ---")
    N = leer_entero("N (elementos del espacio muestral): ", 1)
    n = leer_entero("n (elementos del evento A): ", 0, N)
    mostrar("P(A)", n / N)


def regla_suma():
    print("\n--- Regla de la suma (unión) ---")
    print("1) Eventos NO mutuamente exclusivos: P(A o B) = P(A) + P(B) - P(A y B)")
    print("2) Eventos mutuamente exclusivos:    P(A o B) = P(A) + P(B)")
    op = leer_opcion("Elige (1/2): ", ["1", "2"])
    pa = leer_probabilidad("P(A): ")
    pb = leer_probabilidad("P(B): ")
    if op == "1":
        pab = leer_probabilidad("P(A y B): ")
        if pab > min(pa, pb):
            print("  ✗ P(A y B) no puede ser mayor que P(A) ni P(B).")
            return
        mostrar("P(A o B)", pa + pb - pab)
    else:
        if pa + pb > 1:
            print("  ✗ En eventos mutuamente exclusivos P(A)+P(B) no puede superar 1.")
            return
        mostrar("P(A o B)", pa + pb)


def probabilidad_conjunta():
    print("\n--- Probabilidad conjunta P(A ∩ B) ---")
    print("1) Eventos independientes: P(A) × P(B)")
    print("2) Eventos dependientes:   P(A) × P(B|A)")
    op = leer_opcion("Elige (1/2): ", ["1", "2"])
    pa = leer_probabilidad("P(A): ")
    if op == "1":
        pb = leer_probabilidad("P(B): ")
        mostrar("P(A ∩ B)", pa * pb)
    else:
        pba = leer_probabilidad("P(B|A): ")
        mostrar("P(A ∩ B)", pa * pba)


def probabilidad_condicional():
    print("\n--- Probabilidad condicional P(B|A) = P(A ∩ B) / P(A) ---")
    pab = leer_probabilidad("P(A ∩ B): ")
    pa = leer_probabilidad("P(A) (debe ser > 0): ")
    if pa == 0:
        print("  ✗ P(A) debe ser mayor que 0.")
        return
    if pab > pa:
        print("  ✗ P(A ∩ B) no puede ser mayor que P(A).")
        return
    mostrar("P(B|A)", pab / pa)


def _leer_particion(k):
    """Lee las probabilidades previas P(Ai) y las verosimilitudes P(B|Ai)."""
    while True:
        previas = leer_lista(f"P(A1..A{k}) separadas por coma: ", k)
        if any(p < 0 or p > 1 for p in previas):
            print("  ✗ Cada probabilidad debe estar entre 0 y 1.")
            continue
        if abs(sum(previas) - 1) > 1e-6:
            print(f"  ✗ Las probabilidades deben sumar 1 (suman {sum(previas):.4f}).")
            continue
        break
    while True:
        cond = leer_lista(f"P(B|A1..A{k}) separadas por coma: ", k)
        if any(p < 0 or p > 1 for p in cond):
            print("  ✗ Cada probabilidad debe estar entre 0 y 1.")
            continue
        break
    return previas, cond


def probabilidad_total():
    print("\n--- Teorema de la probabilidad total ---")
    print("P(B) = Σ P(Ai) · P(B|Ai)")
    k = leer_entero("¿Cuántos eventos Ai (mutuamente exclusivos y exhaustivos)? ", 2)
    previas, cond = _leer_particion(k)
    mostrar("P(B)", sum(p * c for p, c in zip(previas, cond)), 6)


def teorema_bayes():
    print("\n--- Teorema de Bayes ---")
    print("P(Aj|B) = P(B|Aj)·P(Aj) / Σ P(B|Ai)·P(Ai)")
    k = leer_entero("¿Cuántos eventos Ai (mutuamente exclusivos y exhaustivos)? ", 2)
    previas, cond = _leer_particion(k)
    j = leer_entero(f"¿Para cuál Aj quieres la probabilidad posterior? (1-{k}): ", 1, k)
    pb = sum(p * c for p, c in zip(previas, cond))
    if pb == 0:
        print("  ✗ P(B) = 0, no se puede aplicar Bayes.")
        return
    print(f"\n  P(B) = {pb:.6f}")
    mostrar(f"P(A{j}|B)", previas[j - 1] * cond[j - 1] / pb, 6)


# ----------------------------------------------------------------------
# MÓDULO 2
# ----------------------------------------------------------------------
def distribucion_discreta():
    print("\n--- Distribución de probabilidad discreta (tabla x, p(x)) ---")
    while True:
        xs = leer_lista("Valores de x (separados por coma): ")
        ps = leer_lista("Probabilidades p(x) (separadas por coma): ", len(xs))
        if any(p < 0 for p in ps):
            print("  ✗ Las probabilidades no pueden ser negativas.")
            continue
        if abs(sum(ps) - 1) > 1e-6:
            print(f"  ✗ Las probabilidades deben sumar 1 (suman {sum(ps):.4f}).")
            continue
        break

    pares = sorted(zip(xs, ps))
    media = sum(x * p for x, p in pares)
    varianza = sum((x - media) ** 2 * p for x, p in pares)
    print(f"\n  E(X)  = {media:.4f}")
    print(f"  V(X)  = {varianza:.4f}")
    print(f"  σ     = {sqrt(varianza):.4f}")

    print("\n  Función de distribución acumulada F(x):")
    acum = 0
    for x, p in pares:
        acum += p
        print(f"    F({x:g}) = {acum:.4f}")

    print("\n¿Qué probabilidad quieres calcular?")
    print("1) P(X = a)   2) P(X ≤ a)   3) P(X ≥ a)   4) P(a ≤ X ≤ b)   0) Ninguna")
    op = leer_opcion("Elige: ", ["0", "1", "2", "3", "4"])
    if op == "0":
        return
    a = leer_numero("a: ")
    if op == "1":
        mostrar(f"P(X = {a:g})", sum(p for x, p in pares if x == a))
    elif op == "2":
        mostrar(f"P(X ≤ {a:g})", sum(p for x, p in pares if x <= a))
    elif op == "3":
        mostrar(f"P(X ≥ {a:g})", sum(p for x, p in pares if x >= a))
    else:
        b = leer_numero("b: ")
        if b < a:
            print("  ✗ Debe cumplirse a ≤ b.")
            return
        mostrar(f"P({a:g} ≤ X ≤ {b:g})", sum(p for x, p in pares if a <= x <= b))


def uniforme_discreta():
    print("\n--- Distribución uniforme discreta ---")
    print("1) Valores consecutivos {a, a+1, ..., b}")
    print("2) Lista de valores propia")
    op = leer_opcion("Elige (1/2): ", ["1", "2"])
    if op == "1":
        a = leer_entero("a (mínimo): ")
        b = leer_entero("b (máximo): ", a)
        valores = list(range(a, b + 1))
    else:
        valores = leer_lista("Valores posibles (separados por coma): ")
    n = len(valores)
    media = sum(valores) / n
    varianza = sum((x - media) ** 2 for x in valores) / n
    print(f"\n  n = {n}  →  f(k) = 1/n = {1 / n:.4f}")
    print(f"  E(X) = {media:.4f}")
    print(f"  V(X) = {varianza:.4f}")
    print(f"  σ    = {sqrt(varianza):.4f}")


def binomial():
    print("\n--- Distribución binomial X ~ Bin(n, p) ---")
    n = leer_entero("n (número de ensayos): ", 1)
    p = leer_probabilidad("p (probabilidad de éxito): ")
    q = 1 - p

    def pmf(k):
        return comb(n, k) * p ** k * q ** (n - k)

    print(f"\n  μ = np = {n * p:.4f}")
    print(f"  σ² = npq = {n * p * q:.4f}")
    print(f"  σ = √(npq) = {sqrt(n * p * q):.4f}")

    print("\n1) P(X = k)   2) P(X ≤ k)   3) P(X ≥ k)   4) P(a ≤ X ≤ b)")
    op = leer_opcion("Elige: ", ["1", "2", "3", "4"])
    if op == "1":
        k = leer_entero(f"k (0-{n}): ", 0, n)
        mostrar(f"P(X = {k})", pmf(k))
    elif op == "2":
        k = leer_entero(f"k (0-{n}): ", 0, n)
        mostrar(f"P(X ≤ {k})", sum(pmf(i) for i in range(0, k + 1)))
    elif op == "3":
        k = leer_entero(f"k (0-{n}): ", 0, n)
        mostrar(f"P(X ≥ {k})", sum(pmf(i) for i in range(k, n + 1)))
    else:
        a = leer_entero(f"a (0-{n}): ", 0, n)
        b = leer_entero(f"b ({a}-{n}): ", a, n)
        mostrar(f"P({a} ≤ X ≤ {b})", sum(pmf(i) for i in range(a, b + 1)))


def hipergeometrica():
    print("\n--- Distribución hipergeométrica h(x; n, M, N) ---")
    N = leer_entero("N (tamaño de la población): ", 1)
    M = leer_entero("M (éxitos en la población): ", 0, N)
    n = leer_entero("n (tamaño de la muestra, sin reemplazo): ", 1, N)

    x_min = max(0, n - (N - M))
    x_max = min(n, M)

    def pmf(x):
        if x < x_min or x > x_max:
            return 0.0
        return comb(M, x) * comb(N - M, n - x) / comb(N, n)

    p = M / N
    media = n * p
    varianza = ((N - n) / (N - 1)) * n * p * (1 - p) if N > 1 else 0.0
    print(f"\n  x toma valores entre {x_min} y {x_max}")
    print(f"  E(X) = n·M/N = {media:.4f}")
    print(f"  V(X) = {varianza:.4f}")
    print(f"  σ    = {sqrt(varianza):.4f}")

    print("\n1) P(X = x)   2) P(X ≤ x)   3) P(X ≥ x)   4) P(a ≤ X ≤ b)")
    op = leer_opcion("Elige: ", ["1", "2", "3", "4"])
    if op == "1":
        x = leer_entero("x: ", 0)
        mostrar(f"P(X = {x})", pmf(x))
    elif op == "2":
        x = leer_entero("x: ", 0)
        mostrar(f"P(X ≤ {x})", sum(pmf(i) for i in range(x_min, min(x, x_max) + 1)))
    elif op == "3":
        x = leer_entero("x: ", 0)
        mostrar(f"P(X ≥ {x})", sum(pmf(i) for i in range(max(x, x_min), x_max + 1)))
    else:
        a = leer_entero("a: ", 0)
        b = leer_entero("b: ", a)
        mostrar(f"P({a} ≤ X ≤ {b})", sum(pmf(i) for i in range(a, b + 1)))


# ----------------------------------------------------------------------
# Distribuciones adicionales del segundo parcial
# ----------------------------------------------------------------------
def _mostrar_discreta(nombre, minimo, maximo, pmf, media, varianza):
    print(f"\n--- {nombre} ---")
    print(f"  E(X) = {media:.4f}\n  V(X) = {varianza:.4f}\n  σ = {sqrt(max(0, varianza)):.4f}")
    print("1) P(X = k)   2) P(X ≤ k)   3) P(X ≥ k)   4) P(a ≤ X ≤ b)")
    op = leer_opcion("Elige: ", ["1", "2", "3", "4"])
    kmin = minimo
    kmax = maximo
    if op in ("1", "2", "3"):
        k = leer_entero("k: ", 0)
        if op == "1": mostrar(f"P(X = {k})", pmf(k))
        elif op == "2": mostrar(f"P(X ≤ {k})", sum(pmf(i) for i in range(kmin, min(k, kmax) + 1)))
        else: mostrar(f"P(X ≥ {k})", sum(pmf(i) for i in range(max(k, kmin), kmax + 1)))
    else:
        a = leer_entero("a: ", 0); b = leer_entero("b: ", a)
        mostrar(f"P({a} ≤ X ≤ {b})", sum(pmf(i) for i in range(max(a, kmin), min(b, kmax) + 1)))


def binomial_negativa():
    print("\n--- Binomial negativa: X = fracasos antes del r-ésimo éxito ---")
    r = leer_entero("r (éxitos requeridos): ", 1); p = leer_probabilidad("p (probabilidad de éxito): ")
    if p == 0: print("  ✗ p debe ser mayor que 0."); return
    def pmf(k): return comb(k+r-1, r-1)*p**r*(1-p)**k
    _mostrar_discreta("Binomial negativa", 0, 10000, pmf, r*(1-p)/p, r*(1-p)/p**2)


def geometrica():
    print("\n--- Geométrica: X = ensayos hasta el primer éxito ---")
    p = leer_probabilidad("p (probabilidad de éxito): ")
    if p == 0: print("  ✗ p debe ser mayor que 0."); return
    def pmf(k): return p*(1-p)**(k-1) if k >= 1 else 0
    print("Convención: X cuenta el ensayo del primer éxito.")
    _mostrar_discreta("Geométrica", 1, 10000, pmf, 1/p, (1-p)/p**2)


def poisson():
    print("\n--- Poisson X ~ Pois(λ) ---")
    lam = leer_numero("λ (media/número esperado): ", 0)
    def pmf(k): return exp(-lam)*lam**k/factorial(k) if k >= 0 else 0
    maxk = max(100, int(lam + 12*sqrt(lam+1)))
    _mostrar_discreta("Poisson", 0, maxk, pmf, lam, lam)


def uniforme_continua():
    print("\n--- Uniforme continua U(a,b) ---")
    a=leer_numero("a (límite inferior): "); b=leer_numero("b (límite superior): ", a)
    if a == b: print("  ✗ b debe ser mayor que a."); return
    ancho=b-a
    print(f"  E(X) = {(a+b)/2:.4f}\n  V(X) = {ancho**2/12:.4f}\n  σ = {ancho/sqrt(12):.4f}")
    print(f"  f(x)=1/{ancho:g} para a≤x≤b; F(x)=0 (x<a), (x-a)/(b-a) (a≤x≤b), 1 (x>b)")
    _prob_intervalo_continuo(lambda x: max(0,min(1,(x-a)/ancho)), a, b)


def exponencial():
    print("\n--- Exponencial con tasa λ ---")
    lam=leer_numero("λ (tasa): ", 0)
    if lam == 0: print("  ✗ λ debe ser mayor que 0."); return
    print(f"  E(X)=1/λ = {1/lam:.4f}\n  V(X)=1/λ² = {1/lam**2:.4f}\n  σ=1/λ = {1/lam:.4f}")
    print("  f(x)=λe^(−λx), x≥0; F(x)=1−e^(−λx), x≥0")
    _prob_intervalo_continuo(lambda x: 0 if x<=0 else 1-exp(-lam*x), 0, None)


def normal():
    print("\n--- Normal X ~ N(μ, σ²) ---")
    mu=leer_numero("μ (media): "); sigma=leer_numero("σ (desviación estándar): ", 0)
    if sigma == 0: print("  ✗ σ debe ser mayor que 0."); return
    cdf=lambda x: (1+erf((x-mu)/(sigma*sqrt(2))))/2
    print(f"  E(X)=μ = {mu:.4f}\n  V(X)=σ² = {sigma**2:.4f}\n  σ = {sigma:.4f}")
    print("  f(x)=exp(−(x−μ)²/(2σ²))/(σ√(2π)); F(x)=Φ((x−μ)/σ)")
    print("1) P(X≤x)  2) P(X≥x)  3) P(a≤X≤b)  4) Percentil z")
    op=leer_opcion("Elige: ",["1","2","3","4"])
    if op=="1":
        x=leer_numero("x: "); mostrar(f"P(X≤{x:g})",cdf(x)); mostrar("z",(x-mu)/sigma)
    elif op=="2":
        x=leer_numero("x: "); mostrar(f"P(X≥{x:g})",1-cdf(x)); mostrar("z",(x-mu)/sigma)
    elif op=="3":
        a=leer_numero("a: "); b=leer_numero("b: ",a); mostrar(f"P({a:g}≤X≤{b:g})",cdf(b)-cdf(a))
    else:
        q=leer_probabilidad("Probabilidad acumulada (0 a 1): ")
        lo,hi=mu-12*sigma,mu+12*sigma
        for _ in range(100):
            mid=(lo+hi)/2
            if cdf(mid)<q: lo=mid
            else: hi=mid
        mostrar("Cuantil x",(lo+hi)/2); mostrar("z",((lo+hi)/2-mu)/sigma)


def _prob_intervalo_continuo(cdf, minimo, maximo):
    print("1) F(x)=P(X≤x)   2) P(X≥x)   3) P(a≤X≤b)")
    op=leer_opcion("Elige: ",["1","2","3"])
    if op in ("1","2"):
        x=leer_numero("x: "); f=cdf(x); mostrar(f"F({x:g})",f)
        if op=="2": mostrar(f"P(X≥{x:g})",1-f)
    else:
        a=leer_numero("a: "); b=leer_numero("b: ",a); mostrar(f"P({a:g}≤X≤{b:g})",cdf(b)-cdf(a))


def aproximacion_normal_binomial():
    print("\n--- Aproximación normal a la binomial (corrección de continuidad) ---")
    n=leer_entero("n: ",1); p=leer_probabilidad("p: "); q=1-p
    mu=n*p; sigma=sqrt(n*p*q)
    if sigma==0: print("  ✗ Se requiere 0<p<1."); return
    print(f"  μ=np={mu:.4f}, σ=√(npq)={sigma:.4f}; aproximación usual si np y nq son suficientemente grandes.")
    cdf=lambda x:(1+erf((x-mu)/(sigma*sqrt(2))))/2
    print("1) P(X≤k) 2) P(X≥k) 3) P(a≤X≤b)")
    op=leer_opcion("Elige: ",["1","2","3"])
    if op=="1": k=leer_entero("k: "); val=cdf(k+0.5)
    elif op=="2": k=leer_entero("k: "); val=1-cdf(k-0.5)
    else:
        a=leer_entero("a: "); b=leer_entero("b: ",a); val=cdf(b+0.5)-cdf(a-0.5)
    mostrar("Probabilidad aproximada",val)


def proceso_poisson_exponencial():
    print("\n--- Proceso Poisson y tiempos entre eventos ---")
    lam=leer_numero("λ (eventos por unidad de tiempo): ",0)
    if lam==0: print("  ✗ λ debe ser mayor que 0."); return
    t=leer_numero("t (intervalo de tiempo): ",0)
    print(f"  N(t)~Pois(λt): media=varianza={lam*t:.4f}, σ={sqrt(lam*t):.4f}")
    k=leer_entero("Calcular P(N(t)=k), k: ",0)
    mostrar(f"P(N({t:g})={k})",exp(-lam*t)*(lam*t)**k/factorial(k))
    print(f"  Tiempo entre eventos T~Exp(λ): media={1/lam:.4f}, varianza={1/lam**2:.4f}; P(T>t)=e^(−λt)={exp(-lam*t):.6f}")


def densidad_continua_tabular():
    print("\n--- Densidad continua general (aproximación por tabla) ---")
    print("Ingresa al menos 3 puntos x igualmente espaciados y sus f(x)≥0; se usa regla trapezoidal.")
    while True:
        xs=leer_lista("x (ordenados, separados por coma): ")
        fs=leer_lista("f(x) en esos puntos: ",len(xs))
        if len(xs)<3 or any(y<0 for y in fs) or any(xs[i]>=xs[i+1] for i in range(len(xs)-1)):
            print("  ✗ Se requieren al menos 3 x crecientes y densidades no negativas."); continue
        dx=xs[1]-xs[0]
        if any(abs((xs[i+1]-xs[i])-dx)>1e-6 for i in range(len(xs)-1)):
            print("  ✗ Los puntos deben estar igualmente espaciados."); continue
        break
    norm=dx*(sum(fs)-(fs[0]+fs[-1])/2)
    if norm<=0: print("  ✗ El área aproximada debe ser positiva."); return
    ps=[y/norm for y in fs]
    integ=lambda vals: dx*(sum(vals)-(vals[0]+vals[-1])/2)
    media=integ([x*y for x,y in zip(xs,ps)])
    var=integ([(x-media)**2*y for x,y in zip(xs,ps)])
    print(f"  Área original ≈ {norm:.6f} (densidad normalizada automáticamente)")
    print(f"  E(X)≈{media:.4f}, V(X)≈{var:.4f}, σ≈{sqrt(max(0,var)):.4f}")
    areas=[0.0]
    for i in range(len(xs)-1): areas.append(areas[-1]+dx*(ps[i]+ps[i+1])/2)
    print("  CDF tabulada (interpolación lineal entre puntos):")
    for x,f in zip(xs,areas): print(f"    F({x:g})≈{f:.4f}")
    def cdf(x):
        if x<=xs[0]: return 0.0
        if x>=xs[-1]: return 1.0
        i=min(len(xs)-2,int((x-xs[0])/dx)); u=(x-xs[i])/dx
        # Integral of linearly interpolated density over the partial cell.
        return areas[i]+dx*(ps[i]*u+(ps[i+1]-ps[i])*u*u/2)
    _prob_intervalo_continuo(cdf,xs[0],xs[-1])


def descriptiva_y_cuantiles():
    print("\n--- Medidas de tendencia central, asimetría, curtosis y cuantiles ---")
    xs=leer_lista("Datos (separados por coma o espacio): ")
    xs.sort(); n=len(xs); mean=sum(xs)/n
    med=xs[n//2] if n%2 else (xs[n//2-1]+xs[n//2])/2
    frec={x:xs.count(x) for x in set(xs)}; mayor=max(frec.values()); modos=sorted(x for x,c in frec.items() if c==mayor)
    var=sum((x-mean)**2 for x in xs)/n; sd=sqrt(var)
    skew=sum((x-mean)**3 for x in xs)/n/(sd**3) if sd else 0
    kurt=sum((x-mean)**4 for x in xs)/n/(sd**4)-3 if sd else 0
    print(f"  n={n}; media={mean:.4f}; mediana={med:.4f}; moda={', '.join(map(str,modos))}")
    print(f"  Varianza poblacional={var:.4f}; desviación estándar={sd:.4f}")
    print(f"  Asimetría (momento)= {skew:.4f}; curtosis en exceso= {kurt:.4f}")
    print("Cuantil por interpolación lineal (posición p·(n−1)): ")
    while True:
        p=leer_probabilidad("p (0 a 1; Enter no disponible, escribe 0 para terminar): ")
        if p==0: break
        pos=p*(n-1); i=int(pos); q=xs[i]+(pos-i)*(xs[min(i+1,n-1)]-xs[i])
        mostrar(f"Cuantil {p:g}",q)
    print("Deciles: "+", ".join(f"D{k}={xs[int(k*(n-1)/10)]:g}" for k in range(1,10)))
    print("Cuartiles: "+", ".join(f"Q{k}={xs[int(k*(n-1)/4)]:g}" for k in range(1,4)))


def calcular_distribucion_web(tipo, params):
    """Cálculos puros compartidos con la interfaz web. Devuelve datos para tabla y gráfica."""
    def num(key, default=None):
        value = params.get(key, default)
        if value is None: raise ValueError(f"Falta el parámetro {key}.")
        value = float(value)
        if not (float('-inf') < value < float('inf')): raise ValueError(f"{key} debe ser finito.")
        return value
    def entero(key, default=None):
        value=num(key,default)
        if not value.is_integer(): raise ValueError(f"{key} debe ser entero.")
        return int(value)
    def lista(key):
        raw=str(params.get(key, "")).replace(",", " ").split()
        try: values=[float(v) for v in raw]
        except ValueError: raise ValueError(f"{key}: usa números separados por comas.")
        if not values or any(not (-float('inf') < v < float('inf')) for v in values):
            raise ValueError(f"{key} debe contener valores finitos.")
        return values
    def salida(nombre, xs, ys, cdf, media, var, pdf_label="P(X=x)"):
        return {"name":nombre,"x":xs,"y":ys,"cdf":cdf,"mean":media,"variance":var,
                "sd":sqrt(max(0,var)),"densityLabel":pdf_label}
    if tipo == "binomial":
        n=entero("n"); p=num("p")
        if n<1 or n>500 or not 0<=p<=1: raise ValueError("Usa 1≤n≤500 y 0≤p≤1.")
        xs=list(range(n+1)); ys=[comb(n,k)*p**k*(1-p)**(n-k) for k in xs]
        return salida("Binomial",xs,ys,[sum(ys[:k+1]) for k in xs],n*p,n*p*(1-p))
    if tipo in ("geometrica","binomial_negativa"):
        p=num("p"); r=entero("r",1)
        if not 0<p<=1 or r<1: raise ValueError("Se requiere 0<p≤1 y r≥1.")
        top=min(1000,max(80,int(7/p))) if tipo=="geometrica" else min(1000,max(80,int(r*(1-p)/p+7*sqrt(r*(1-p))/p)))
        xs=list(range(1,top+1)) if tipo=="geometrica" else list(range(top+1))
        if tipo=="geometrica": ys=[p*(1-p)**(k-1) for k in xs]; mean=1/p; var=(1-p)/p**2; name="Geométrica"
        else: ys=[comb(k+r-1,r-1)*p**r*(1-p)**k for k in xs]; mean=r*(1-p)/p; var=r*(1-p)/p**2; name="Binomial negativa"
        acc=0; cdf=[]
        for y in ys: acc+=y; cdf.append(acc)
        return salida(name,xs,ys,cdf,mean,var)
    if tipo=="poisson":
        lam=num("lam")
        if lam<0 or lam>500: raise ValueError("Usa 0≤λ≤500.")
        top=max(12,int(lam+6*sqrt(lam+1))); xs=list(range(top+1)); y=exp(-lam); ys=[y]
        for k in range(1,top+1): ys.append(ys[-1]*lam/k)
        acc=0; cdf=[]
        for v in ys: acc+=v; cdf.append(acc)
        return salida("Poisson",xs,ys,cdf,lam,lam)
    if tipo=="uniforme_discreta":
        a=entero("a"); b=entero("b")
        if b<a or b-a>500: raise ValueError("Se requiere a≤b y no más de 501 valores.")
        xs=list(range(a,b+1)); ys=[1/len(xs)]*len(xs); acc=0; cdf=[]
        for v in ys: acc+=v; cdf.append(acc)
        mean=(a+b)/2; var=((b-a+1)**2-1)/12
        return salida("Uniforme discreta",xs,ys,cdf,mean,var)
    if tipo=="uniforme":
        a=num("a"); b=num("b")
        if b<=a: raise ValueError("b debe ser mayor que a.")
        xs=[a+(b-a)*i/100 for i in range(101)]; y=[1/(b-a)]*len(xs); cdf=[(x-a)/(b-a) for x in xs]
        return salida("Uniforme continua",xs,y,cdf,(a+b)/2,(b-a)**2/12,"f(x)")
    if tipo=="exponencial":
        lam=num("lam")
        if lam<=0: raise ValueError("λ debe ser mayor que 0.")
        top=8/lam; xs=[top*i/200 for i in range(201)]; ys=[lam*exp(-lam*x) for x in xs]; cdf=[1-exp(-lam*x) for x in xs]
        return salida("Exponencial",xs,ys,cdf,1/lam,1/lam**2,"f(x)")
    if tipo=="normal":
        mu=num("mu"); sigma=num("sigma")
        if sigma<=0: raise ValueError("σ debe ser mayor que 0.")
        xs=[mu-4*sigma+8*sigma*i/240 for i in range(241)]
        ys=[exp(-0.5*((x-mu)/sigma)**2)/(sigma*sqrt(2*pi)) for x in xs]
        cdf=[(1+erf((x-mu)/(sigma*sqrt(2))))/2 for x in xs]
        return salida("Normal",xs,ys,cdf,mu,sigma**2,"f(x)")
    if tipo=="hipergeometrica":
        N=entero("N"); M=entero("M"); n=entero("n")
        if N<1 or N>500 or not 0<=M<=N or not 1<=n<=N: raise ValueError("Se requiere N≥1, 0≤M≤N y 1≤n≤N (N≤500).")
        lo=max(0,n-(N-M)); hi=min(n,M); xs=list(range(lo,hi+1)); den=comb(N,n)
        ys=[comb(M,k)*comb(N-M,n-k)/den for k in xs]; acc=0; cdf=[]
        for v in ys: acc+=v; cdf.append(acc)
        mean=n*M/N; var=((N-n)/(N-1))*n*(M/N)*(1-M/N) if N>1 else 0
        return salida("Hipergeométrica",xs,ys,cdf,mean,var)
    if tipo=="discreta_general":
        xs=lista("xs"); ys=lista("ps")
        if len(xs)!=len(ys) or len(xs)>1000 or any(y<0 for y in ys) or abs(sum(ys)-1)>1e-6:
            raise ValueError("Ingresa la misma cantidad de x y p(x), con probabilidades no negativas que sumen 1.")
        pares=sorted(zip(xs,ys)); xs=[x for x,_ in pares]; ys=[y for _,y in pares]
        mean=sum(x*y for x,y in zip(xs,ys)); var=sum((x-mean)**2*y for x,y in zip(xs,ys))
        acc=0; cdf=[]
        for y in ys: acc+=y; cdf.append(acc)
        out=salida("Distribución discreta general",xs,ys,cdf,mean,var)
        sd=sqrt(var); out["skewness"]=sum((x-mean)**3*y for x,y in zip(xs,ys))/sd**3 if sd else 0
        out["kurtosis"]=sum((x-mean)**4*y for x,y in zip(xs,ys))/sd**4-3 if sd else 0
        return out
    if tipo=="continua_general":
        xs=lista("xs"); fs=lista("fs")
        if len(xs)!=len(fs) or len(xs)<3 or len(xs)>2000 or any(y<0 for y in fs) or any(xs[i]>=xs[i+1] for i in range(len(xs)-1)):
            raise ValueError("Ingresa al menos 3 pares x, f(x), con x crecientes y densidad no negativa.")
        dx=xs[1]-xs[0]
        if any(abs((xs[i+1]-xs[i])-dx)>1e-6 for i in range(len(xs)-1)):
            raise ValueError("Los valores x deben estar igualmente espaciados.")
        area=dx*(sum(fs)-(fs[0]+fs[-1])/2)
        if area<=0: raise ValueError("El área bajo la densidad debe ser positiva.")
        ys=[y/area for y in fs]
        integrate=lambda vals: dx*(sum(vals)-(vals[0]+vals[-1])/2)
        mean=integrate([x*y for x,y in zip(xs,ys)]); var=integrate([(x-mean)**2*y for x,y in zip(xs,ys)])
        cdf=[0.0]
        for i in range(len(xs)-1): cdf.append(cdf[-1]+dx*(ys[i]+ys[i+1])/2)
        cdf[-1]=1.0
        out=salida("Densidad continua tabulada",xs,ys,cdf,mean,var,"f(x)")
        out["areaOriginal"]=area
        return out
    if tipo=="aproximacion_binomial":
        n=entero("n"); p=num("p")
        if n<1 or n>5000 or not 0<p<1: raise ValueError("Usa 1≤n≤5000 y 0<p<1.")
        mean=n*p; var=n*p*(1-p); sd=sqrt(var)
        xs=[-0.5+(n+1)*i/400 for i in range(401)]
        ys=[exp(-0.5*((x-mean)/sd)**2)/(sd*sqrt(2*pi)) for x in xs]
        cdf=[(1+erf((x-mean)/(sd*sqrt(2))))/2 for x in xs]
        out=salida("Aproximación normal a la binomial",xs,ys,cdf,mean,var,"f(x) aproximada")
        out["approximation"]=True
        return out
    if tipo=="proceso_poisson":
        lam=num("lam"); t=num("t")
        if lam<=0 or t<0 or lam*t>500: raise ValueError("Usa λ>0, t≥0 y λt≤500.")
        out=calcular_distribucion_web("poisson",{"lam":lam*t})
        out["name"]="Proceso Poisson: N(t)"
        out["related"]=calcular_distribucion_web("exponencial",{"lam":lam})
        out["relation"]={"rate":lam,"time":t,"expectedEvents":lam*t,"probNoEvents":exp(-lam*t)}
        return out
    raise ValueError("Distribución no reconocida.")


def calcular_descriptiva_web(params):
    """Estadística descriptiva muestral y distribución empírica para la gráfica."""
    raw=str(params.get("datos", "")).replace(",", " ").split()
    try: xs=[float(v) for v in raw]
    except ValueError: raise ValueError("Ingresa datos numéricos separados por comas.")
    if not xs or len(xs)>10000 or any(not (-float('inf') < x < float('inf')) for x in xs):
        raise ValueError("Ingresa entre 1 y 10000 datos finitos.")
    ordered=sorted(xs); n=len(ordered); mean=sum(ordered)/n
    var=sum((x-mean)**2 for x in ordered)/n; sd=sqrt(var)
    median=ordered[n//2] if n%2 else (ordered[n//2-1]+ordered[n//2])/2
    counts=Counter(ordered); highest=max(counts.values())
    modes=sorted(x for x,count in counts.items() if count==highest)
    skew=sum((x-mean)**3 for x in ordered)/n/sd**3 if sd else 0
    kurt=sum((x-mean)**4 for x in ordered)/n/sd**4-3 if sd else 0
    def quantile(p):
        pos=p*(n-1); i=int(pos); return ordered[i]+(pos-i)*(ordered[min(i+1,n-1)]-ordered[i])
    unique=sorted(counts); probs=[counts[x]/n for x in unique]; acc=0; cdf=[]
    for p in probs: acc+=p; cdf.append(acc)
    requested_p=float(params.get("p",.9))
    if not 0<=requested_p<=1: raise ValueError("El percentil p debe estar entre 0 y 1.")
    return {"name":"Estadística descriptiva","x":unique,"y":probs,"cdf":cdf,"mean":mean,
            "variance":var,"sd":sd,"densityLabel":"Frecuencia relativa","descriptive":True,
            "median":median,"modes":modes,"skewness":skew,"kurtosis":kurt,
            "quartiles":[quantile(p) for p in (.25,.5,.75)],"deciles":[quantile(k/10) for k in range(1,10)],
            "customQuantile":quantile(requested_p),"customP":requested_p,"n":n}


def probabilidad_web(datos, evento, a, b=None, tipo=None, params=None):
    """Calcula una probabilidad solicitada con las masas/CDF devueltas arriba."""
    xs, ys, cdf = datos["x"], datos["y"], datos["cdf"]
    discreta = datos["densityLabel"] == "P(X=x)"
    params = params or {}
    if abs(a)>100000 or (b is not None and abs(b)>100000):
        raise ValueError("El valor consultado debe estar entre −100000 y 100000.")
    if tipo in ("normal", "uniforme", "exponencial"):
        def exact_cdf(x):
            if tipo=="normal":
                mu=float(params["mu"]); sigma=float(params["sigma"])
                return (1+erf((x-mu)/(sigma*sqrt(2))))/2
            if tipo=="uniforme":
                lo=float(params["a"]); hi=float(params["b"])
                return max(0.0,min(1.0,(x-lo)/(hi-lo)))
            lam=float(params["lam"])
            return 0.0 if x<=0 else 1-exp(-lam*x)
        if tipo=="normal" and evento=="tipificar": return (a-float(params["mu"]))/float(params["sigma"])
        if tipo=="normal" and evento=="percentil":
            if not 0<a<1: raise ValueError("Para percentiles normales, p debe estar estrictamente entre 0 y 1.")
            mu=float(params["mu"]); sigma=float(params["sigma"]); lo=mu-12*sigma; hi=mu+12*sigma
            for _ in range(100):
                mid=(lo+hi)/2
                if exact_cdf(mid)<a: lo=mid
                else: hi=mid
            return (lo+hi)/2
        if evento=="menor": return exact_cdf(a)
        if evento=="mayor": return 1-exact_cdf(a)
        if evento=="intervalo":
            if b is None or b<a: raise ValueError("El intervalo requiere a≤b.")
            return exact_cdf(b)-exact_cdf(a)
        if evento=="igual": return 0.0
    if tipo=="continua_general":
        def table_cdf(x):
            if x<=xs[0]: return 0.0
            if x>=xs[-1]: return cdf[-1]
            for i in range(len(xs)-1):
                if xs[i]<=x<=xs[i+1]:
                    dx=xs[i+1]-xs[i]; u=(x-xs[i])/dx
                    return cdf[i]+dx*(ys[i]*u+(ys[i+1]-ys[i])*u*u/2)
            return 0.0
        if evento=="menor": return table_cdf(a)
        if evento=="mayor": return 1-table_cdf(a)
        if evento=="intervalo":
            if b is None or b<a: raise ValueError("El intervalo requiere a≤b.")
            return table_cdf(b)-table_cdf(a)
    if tipo=="aproximacion_binomial":
        n=int(params["n"]); p=float(params["p"]); mean=n*p; sd=sqrt(n*p*(1-p))
        cdf=lambda x:(1+erf((x-mean)/(sd*sqrt(2))))/2
        if evento=="igual": return cdf(a+0.5)-cdf(a-0.5)
        if evento=="menor": return cdf(a+0.5)
        if evento=="mayor": return 1-cdf(a-0.5)
        if evento=="intervalo":
            if b is None or b<a: raise ValueError("El intervalo requiere a≤b.")
            return cdf(b+0.5)-cdf(a-0.5)
    if tipo in ("geometrica", "binomial_negativa"):
        p=float(params["p"]); r=int(params.get("r",1))
        def mass(k):
            if tipo=="geometrica": return p*(1-p)**(k-1) if k>=1 else 0.0
            return comb(k+r-1,r-1)*p**r*(1-p)**k if k>=0 else 0.0
        def cdf_exact(k): return sum(mass(i) for i in range(1 if tipo=="geometrica" else 0,k+1)) if k>=0 else 0.0
        if evento=="igual": return mass(int(a)) if float(a).is_integer() else 0.0
        if evento=="menor": return cdf_exact(int(a))
        if evento=="mayor": return 1-cdf_exact(ceil(a)-1)
        if evento=="intervalo":
            if b is None or b<a: raise ValueError("El intervalo requiere a≤b.")
            return sum(mass(i) for i in range(max(1 if tipo=="geometrica" else 0,ceil(a)),floor(b)+1))
    if evento == "igual": return sum(y for x,y in zip(xs,ys) if abs(x-a)<1e-9) if discreta else 0.0
    if evento == "menor":
        if discreta: return sum(y for x,y in zip(xs,ys) if x<=a)
        return _interpolar_cdf(xs,cdf,a)
    if evento == "mayor":
        if discreta: return sum(y for x,y in zip(xs,ys) if x>=a)
        return 1-_interpolar_cdf(xs,cdf,a)
    if evento == "intervalo":
        if b is None or b<a: raise ValueError("El intervalo requiere a≤b.")
        if discreta: return sum(y for x,y in zip(xs,ys) if a<=x<=b)
        return _interpolar_cdf(xs,cdf,b)-_interpolar_cdf(xs,cdf,a)
    raise ValueError("Elige una operación de probabilidad válida.")


def _interpolar_cdf(xs, cdf, valor):
    if valor<=xs[0]: return 0.0
    if valor>=xs[-1]: return cdf[-1]
    for i in range(len(xs)-1):
        if xs[i]<=valor<=xs[i+1]:
            t=(valor-xs[i])/(xs[i+1]-xs[i])
            return cdf[i]+t*(cdf[i+1]-cdf[i])
    return 0.0


# ----------------------------------------------------------------------
# MENÚ PRINCIPAL
# ----------------------------------------------------------------------
MENU = {
    "1": ("Regla de multiplicación (conteo)", conteo_multiplicacion),
    "2": ("Probabilidad clásica P(A) = n/N", probabilidad_clasica),
    "3": ("Regla de la suma (unión)", regla_suma),
    "4": ("Probabilidad conjunta (independientes / dependientes)", probabilidad_conjunta),
    "5": ("Probabilidad condicional", probabilidad_condicional),
    "6": ("Teorema de la probabilidad total", probabilidad_total),
    "7": ("Teorema de Bayes", teorema_bayes),
    "8": ("Distribución discreta general (E, V, σ, F(x))", distribucion_discreta),
    "9": ("Distribución uniforme discreta", uniforme_discreta),
    "10": ("Distribución binomial", binomial),
    "11": ("Distribución hipergeométrica", hipergeometrica),
    "12": ("Binomial negativa", binomial_negativa),
    "13": ("Geométrica", geometrica),
    "14": ("Poisson", poisson),
    "15": ("Uniforme continua", uniforme_continua),
    "16": ("Normal (tipificación y percentiles)", normal),
    "17": ("Aproximación normal a la binomial", aproximacion_normal_binomial),
    "18": ("Exponencial", exponencial),
    "19": ("Densidad continua general (tabla numérica)", densidad_continua_tabular),
    "20": ("Proceso Poisson y distribución exponencial", proceso_poisson_exponencial),
    "21": ("Tendencia central, asimetría, curtosis y cuantiles", descriptiva_y_cuantiles),
}


def main():
    print("=" * 60)
    print("   CALCULADORA DE PROBABILIDAD - MOCA / UAEM")
    print("=" * 60)
    while True:
        print("\nMÓDULO 1: Introducción a la probabilidad")
        for k in ["1", "2", "3", "4", "5", "6", "7"]:
            print(f"  {k:>2}) {MENU[k][0]}")
        print("MÓDULO 2: Distribuciones de probabilidad")
        for k in ["8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20"]:
            print(f"  {k:>2}) {MENU[k][0]}")
        print("MÓDULO 3: Estadística descriptiva")
        print(f"  21) {MENU['21'][0]}")
        print("   0) Salir")

        op = input("\nSelecciona una opción: ").strip()
        if op == "0":
            print("¡Hasta luego!")
            break
        if op not in MENU:
            print("  ✗ Opción inválida.")
            continue
        try:
            MENU[op][1]()
        except (KeyboardInterrupt, EOFError):
            print("\n  (Operación cancelada)")
        input("\nPresiona Enter para volver al menú...")


if __name__ == "__main__":
    main()
