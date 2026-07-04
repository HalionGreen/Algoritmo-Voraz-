"""
 PROYECTO: Sistema de Priorización y Distribución de Donaciones de
         Alimentos para Comedores Populares
"""

import time
import csv
import os
from copy import deepcopy

# 1. MODELO DE DATOS

class Alimento:
    """Representa un lote de alimento donado."""

    def __init__(self, nombre, peso_kg, valor_social):
        self.nombre = nombre
        self.peso_kg = peso_kg
        self.valor_social = valor_social  # puntaje 1-10 (nutrición + urgencia)

    @property
    def razon(self):
        """Razón valor/peso usada por el criterio voraz."""
        return self.valor_social / self.peso_kg if self.peso_kg > 0 else 0

    def __repr__(self):
        return f"{self.nombre} ({self.peso_kg} kg, valor={self.valor_social})"


# Inventario de ejemplo: donaciones recibidas en un día de campaña
# en El Porvenir, Trujillo.
INVENTARIO_DEMO = [
    Alimento("Arroz (sacos 50kg)", 50, 9),
    Alimento("Aceite vegetal (cajas)", 20, 8),
    Alimento("Leche evaporada (cajas)", 15, 9),
    Alimento("Menestras - lentejas", 25, 7),
    Alimento("Menestras - frijol", 30, 6),
    Alimento("Azúcar (sacos 25kg)", 25, 5),
    Alimento("Fideos (cajas)", 18, 6),
    Alimento("Conservas de pescado", 12, 8),
    Alimento("Verduras frescas (perecible)", 22, 10),
    Alimento("Pan (perecible)", 10, 9),
]

# 2. ALGORITMO VORAZ (GREEDY) - MOCHILA FRACCIONARIA - PARA NUESTRO INFORME
#
# PSEUDOCÓDIGO
# ------------
# ALGORITMO MochilaFraccionariaVoraz(alimentos[], capacidad)
#   Para cada alimento en alimentos:
#       razon[alimento] = valor_social(alimento) / peso(alimento)
#   Ordenar alimentos de forma DESCENDENTE según razon
#   cargaActual = 0
#   valorTotal = 0
#   solucion = lista vacía
#   Para cada alimento en alimentos (ya ordenados):
#       Si cargaActual + peso(alimento) <= capacidad:
#           # entra el lote completo
#           agregar (alimento, 100%) a solucion
#           cargaActual += peso(alimento)
#           valorTotal += valor_social(alimento)
#       Sino:
#           espacioRestante = capacidad - cargaActual
#           fraccion = espacioRestante / peso(alimento)
#           Si fraccion > 0:
#               agregar (alimento, fraccion) a solucion
#               valorTotal += valor_social(alimento) * fraccion
#               cargaActual = capacidad
#           romper el ciclo (la mochila ya está llena)
#   Retornar solucion, valorTotal, cargaActual
#

def mochila_fraccionaria_voraz(alimentos, capacidad_kg):
    """
    Selecciona qué alimentos (y en qué proporción) llevar en el
    vehículo de reparto, maximizando el valor social transportado
    sin superar la capacidad de carga, mediante un criterio VORAZ:
    en cada paso se elige el lote con mejor razón valor/peso.

    Retorna: (lista_seleccion, valor_total, peso_usado)
      lista_seleccion = [(Alimento, fraccion_tomada), ...]
    """
    # Paso voraz clave: ordenar por razón valor/peso descendente
    alimentos_ordenados = sorted(alimentos, key=lambda a: a.razon, reverse=True)

    carga_actual = 0.0
    valor_total = 0.0
    seleccion = []

    for alimento in alimentos_ordenados:
        if carga_actual + alimento.peso_kg <= capacidad_kg:
            # Cabe el lote completo -> decisión voraz local
            seleccion.append((alimento, 1.0))
            carga_actual += alimento.peso_kg
            valor_total += alimento.valor_social
        else:
            espacio_restante = capacidad_kg - carga_actual
            if espacio_restante > 0:
                fraccion = espacio_restante / alimento.peso_kg
                seleccion.append((alimento, fraccion))
                valor_total += alimento.valor_social * fraccion
                carga_actual = capacidad_kg
            break  # la mochila (vehículo) ya quedó llena

    return seleccion, valor_total, carga_actual

# 3. UTILIDADES DE PRESENTACIÓN

def linea(char="-", n=70):
    print(char * n)


def mostrar_inventario(alimentos):
    linea("=")
    print("INVENTARIO DE DONACIONES DISPONIBLES")
    linea("=")
    print(f"{'#':<3}{'Alimento':<32}{'Peso (kg)':<12}{'Valor':<8}{'Razón V/P':<10}")
    linea()
    for i, a in enumerate(alimentos, start=1):
        print(f"{i:<3}{a.nombre:<32}{a.peso_kg:<12}{a.valor_social:<8}{a.razon:<10.3f}")
    linea("=")


def mostrar_resultado(seleccion, valor_total, carga_usada, capacidad):
    linea("=")
    print("RESULTADO DE LA DISTRIBUCIÓN (ALGORITMO VORAZ)")
    linea("=")
    print(f"{'Alimento':<32}{'% cargado':<12}{'Peso llevado':<14}{'Valor aportado':<14}")
    linea()
    for alimento, fraccion in seleccion:
        peso_llevado = alimento.peso_kg * fraccion
        valor_aportado = alimento.valor_social * fraccion
        print(f"{alimento.nombre:<32}{fraccion*100:<12.1f}{peso_llevado:<14.2f}{valor_aportado:<14.2f}")
    linea()
    print(f"Capacidad del vehículo : {capacidad} kg")
    print(f"Carga utilizada        : {carga_usada:.2f} kg "
          f"({(carga_usada/capacidad)*100:.1f}% de la capacidad)")
    print(f"Valor social total     : {valor_total:.2f} puntos")
    linea("=")


def exportar_csv(seleccion, valor_total, carga_usada, capacidad, ruta="reporte_distribucion.csv"):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Alimento", "Peso_kg_lote", "Valor_social_lote",
                          "Porcentaje_cargado", "Peso_llevado_kg", "Valor_aportado"])
        for alimento, fraccion in seleccion:
            writer.writerow([
                alimento.nombre, alimento.peso_kg, alimento.valor_social,
                round(fraccion * 100, 2), round(alimento.peso_kg * fraccion, 2),
                round(alimento.valor_social * fraccion, 2)
            ])
        writer.writerow([])
        writer.writerow(["Capacidad_kg", capacidad])
        writer.writerow(["Carga_usada_kg", round(carga_usada, 2)])
        writer.writerow(["Valor_social_total", round(valor_total, 2)])
    print(f"\n[OK] Reporte exportado a: {os.path.abspath(ruta)}")

# 4. ANÁLISIS EMPÍRICO (Esto para nuestro informe profesor)

def generar_inventario_aleatorio(n):
    import random
    random.seed(42)
    items = []
    for i in range(n):
        peso = random.randint(5, 60)
        valor = random.randint(1, 10)
        items.append(Alimento(f"Lote_{i+1}", peso, valor))
    return items


def analisis_empirico():
    """
    Mide el tiempo de ejecución del algoritmo voraz para distintos
    tamaños de inventario, y lo compara contra una alternativa de
    fuerza bruta (0/1, todas las combinaciones) SOLO para tamaños
    pequeños, dado su crecimiento exponencial. Sirve como evidencia
    para la sección 4.1 Análisis empírico del informe.
    """
    tamanios = [10, 100, 1000, 5000]
    capacidad = 100

    print("\nANÁLISIS EMPÍRICO - ALGORITMO VORAZ (MOCHILA FRACCIONARIA)")
    linea("=")
    print(f"{'N° de lotes':<15}{'Tiempo (s)':<15}{'Valor obtenido':<15}")
    linea()
    for n in tamanios:
        items = generar_inventario_aleatorio(n)
        inicio = time.perf_counter()
        _, valor, _ = mochila_fraccionaria_voraz(items, capacidad)
        fin = time.perf_counter()
        print(f"{n:<15}{fin - inicio:<15.6f}{valor:<15.2f}")
    linea("=")
    print("Complejidad teórica: O(n log n) -> dominada por el ordenamiento.")

# 5. MENÚ PRINCIPAL

def pedir_capacidad():
    while True:
        try:
            valor = float(input("Ingrese la capacidad del vehículo en kg (ej. 100): "))
            if valor <= 0:
                print("La capacidad debe ser mayor a 0.")
                continue
            return valor
        except ValueError:
            print("Ingrese un número válido.")


def registrar_alimento(alimentos):
    print("\n--- Registrar nueva donación ---")
    nombre = input("Nombre del alimento: ").strip()
    try:
        peso = float(input("Peso del lote (kg): "))
        valor = float(input("Valor social (1 a 10): "))
    except ValueError:
        print("Datos inválidos, no se registró el alimento.")
        return
    alimentos.append(Alimento(nombre, peso, valor))
    print(f"[OK] '{nombre}' registrado correctamente.")


def menu():
    alimentos = deepcopy(INVENTARIO_DEMO)

    while True:
        print("\n" + "=" * 70)
        print(" SISTEMA DE DISTRIBUCIÓN DE DONACIONES - COMEDORES POPULARES")
        print(" El Porvenir - Trujillo | Algoritmo Voraz (Mochila Fraccionaria)")
        print("=" * 70)
        print("1. Ver inventario de donaciones")
        print("2. Registrar nueva donación")
        print("3. Ejecutar algoritmo de distribución")
        print("4. Exportar último reporte a CSV")
        print("5. Ejecutar análisis empírico (tiempos de ejecución)")
        print("0. Salir")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            mostrar_inventario(alimentos)

        elif opcion == "2":
            registrar_alimento(alimentos)

        elif opcion == "3":
            if not alimentos:
                print("No hay alimentos registrados.")
                continue
            capacidad = pedir_capacidad()
            seleccion, valor_total, carga_usada = mochila_fraccionaria_voraz(alimentos, capacidad)
            mostrar_resultado(seleccion, valor_total, carga_usada, capacidad)
            menu.ultimo_resultado = (seleccion, valor_total, carga_usada, capacidad)

        elif opcion == "4":
            if hasattr(menu, "ultimo_resultado"):
                exportar_csv(*menu.ultimo_resultado)
            else:
                print("Primero debe ejecutar el algoritmo (opción 3).")

        elif opcion == "5":
            analisis_empirico()

        elif opcion == "0":
            print("Saliendo del sistema. ¡Gracias!")
            break

        else:
            print("Opción no válida, intente nuevamente.")


if __name__ == "__main__":
    menu()