import numpy as np
import csv
from collections import defaultdict

def analizar_sistema_completo(data, threshold=2.2):
    data = np.sort(data)
    n = len(data)
    if n < 3:
        return None

    ratios = []
    posicion_ruptura = -1
    max_ratio = 0
    transiciones_totales = 0

    for i in range(n - 1):
        r = data[i+1] / data[i]
        ratios.append(r)
        if r > threshold:
            transiciones_totales += 1
        if r > max_ratio:
            max_ratio = r
            posicion_ruptura = i

    return {
        "n_planetas": n,
        "transiciones": transiciones_totales,
        "tiene_transicion": transiciones_totales >= 1,
        "pos_ruptura_max": posicion_ruptura if transiciones_totales >= 1 else None
    }

# 1. CARGAR DATASET OFICIAL DE LA NASA
sistemas = defaultdict(list)
try:
    with open("exoplanets.csv", newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                sistema = row["hostname"]
                a = float(row["pl_orbsmax"])
                if a not in sistemas[sistema]:
                    sistemas[sistema].append(a)
            except:
                pass
except FileNotFoundError:
    print("❌ Error: No se encontró 'exoplanets.csv'. Descárgalo primero.")
    exit()

# Contenedores para las métricas globales
conteo_transiciones = {"0": 0, "1": 0, "2+": 0}
tabla_probabilidad = defaultdict(lambda: {"total": 0, "con_t": 0})
mapa_posiciones = defaultdict(lambda: defaultdict(int))

# Procesar cada sistema
for sistema, órbitas in sistemas.items():
    res = analizar_sistema_completo(órbitas)
    if res is None:
        continue
    
    n = res["n_planetas"]
    t = res["transiciones"]
    
    # Métrica 1: Distribución Global
    if t == 0: conteo_transiciones["0"] += 1
    elif t == 1: conteo_transiciones["1"] += 1
    else: conteo_transiciones["2+"] += 1
    
    # Métrica 2: Probabilidad por N
    tabla_probabilidad[n]["total"] += 1
    if res["tiene_transicion"]:
        tabla_probabilidad[n]["con_t"] += 1
        # Métrica 3: Posición del corte
        mapa_posiciones[n][res["pos_ruptura_max"]] += 1

# 🔴 GENERACIÓN DEL REPORTE FINAL UNIFICADO MARCO GEO
total_sistemas_validos = sum(conteo_transiciones.values())
sistemas_coherentes = conteo_transiciones["0"] + conteo_transiciones["1"]
porcentaje_ley = (sistemas_coherentes / total_sistemas_validos) * 100

print("\n" + "="*75)
print("   MARCO GEO - INFORME UNIFICADO DE VALIDACIÓN ESTADÍSTICA (NASA DATA)")
print("="*75)
print(f" Sistemas Estelares Analizados (N >= 3): {total_sistemas_validos}")
print(f" Cumplimiento de Baja Complejidad (0 o 1 salto): {round(porcentaje_ley, 2)}%")
print("-" * 75)
print(" 📊 METRICAS I: DISTRIBUCIÓN DE REGÍMENES DE TRANSICIÓN")
print(f"  -> Sistemas con 0 transiciones (Coherencia Continua): {conteo_transiciones['0']}")
print(f"  -> Sistemas con 1 transición  (Coherencia Bifásica):  {conteo_transiciones['1']}")
print(f"  -> Sistemas con 2+ transiciones (Región Dispersa):    {conteo_transiciones['2+']}")
print("-" * 75)
print(" 📈 METRICAS II: UMBRAL CRÍTICO DE SATURACIÓN POR CANTIDAD DE CUERPOS")
print(f" {'N° Planetas':12} | {'Sistemas Totales':16} | {'Probabilidad de Salto %':22}")
print(" " + "-"*55)
for n in sorted(tabla_probabilidad.keys()):
    if tabla_probabilidad[n]["total"] < 5: continue # Omitir muestras nulas o ruidosas
    tot = tabla_probabilidad[n]["total"]
    con_t = tabla_probabilidad[n]["con_t"]
    prob = (con_t / tot) * 100
    print(f" {n:12d} | {tot:16d} | {round(prob, 2):19}%")
print("-" * 75)
print(" 🎯 METRICAS III: GEOMETRÍA NODAL DE LA FRACTURA (Sistemas Núcleo)")
for n in sorted(mapa_posiciones.keys()):
    if n not in [3, 4, 5, 6, 7]: continue
    total_saltos = sum(mapa_posiciones[n].values())
    print(f"  • En Sistemas de {n} Planetas (Total cortes: {total_saltos}):")
    for pos in sorted(mapa_posiciones[n].keys()):
        cant = mapa_posiciones[n][pos]
        pct = (cant / total_saltos) * 100
        print(f"    -> Fractura entre Nodo {pos+1} y {pos+2} : {round(pct, 1)}%")
print("="*75 + "\n")
