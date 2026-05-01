"""Funciones de cálculo para la prueba de compactación dinámica"""

import pandas as pd
import numpy as np


def masa_vol_humeda(wi, wt, v):
    """Calcula la masa volumétrica del material húmedo (kg/m³)
    
    Args:
        wi: Masa del cilindro con material húmedo (g)
        wt: Masa del cilindro vacío (g)
        v: Volumen del cilindro (cm³)
    
    Returns:
        Masa volumétrica húmeda en kg/m³
    """
    return (wi - wt) * 1000 / v


def masa_vol_seca(gamma_m, omega):
    """Calcula la masa volumétrica seca del material (kg/m³)
    
    Args:
        gamma_m: Masa volumétrica húmeda (kg/m³)
        omega: Contenido de agua (%)
    
    Returns:
        Masa volumétrica seca en kg/m³
    """
    return gamma_m / (1 + omega / 100)


def calcular_resultados(data):
    """Calcula los resultados de la prueba de compactación
    
    Args:
        data: DataFrame con columnas: peso_molde_muestra, peso_molde_vacio, volumen_molde, contenido_agua
    
    Returns:
        DataFrame con columnas adicionales: gamma_m, gamma_d
    """
    df = data.copy()
    
    df['gamma_m'] = df.apply(
        lambda row: masa_vol_humeda(row['peso_molde_muestra'], 
                                     row['peso_molde_vacio'], 
                                     row['volumen_molde']), 
        axis=1
    )
    
    df['gamma_d'] = df.apply(
        lambda row: masa_vol_seca(row['gamma_m'], row['contenido_agua']),
        axis=1
    )
    
    return df


def ajustar_curva(gamma_d, contenido_agua):
    """Ajusta un polinomio a los datos de compactación
    
    Args:
        gamma_d: Lista de masas volumétricas secas
        contenido_agua: Lista de contenidos de agua
    
    Returns:
        Coeficientes del polinomio y función de ajuste
    """
    if len(gamma_d) < 3:
        return None, None
    
    coeffs = np.polyfit(contenido_agua, gamma_d, 2)
    poly = np.poly1d(coeffs)
    return coeffs, poly


def encontrar_maximo(coeffs, contenido_agua):
    """Encuentra el máximo de la curva de compactación
    
    Args:
        coeffs: Coeficientes del polinomio
        contenido_agua: Rango de contenidos de agua
    
    Returns:
        gamma_dmax, omega_optimo
    """
    if coeffs is None:
        return None, None
    
    x_max = -coeffs[1] / (2 * coeffs[0])
    y_max = np.polyval(coeffs, x_max)
    
    return round(y_max, 2), round(x_max, 2)


def curva_saturacion(gamma_d_values, ds):
    """Calcula la curva de saturación teórica
    
    Args:
        gamma_d_values: Lista de masas volumétricas secas
        ds: Densidad relativa de sólidos
    
    Returns:
        Lista de contenidos de agua de saturación
    """
    omega_sat = []
    for gd in gamma_d_values:
        ws = ((1000 / ds) - (1 / gd)) * 100
        omega_sat.append(ws)
    return omega_sat


def corregir_gamma_dmax(gamma_dmax, pp, pr, ds):
    """Corrige la masa volumétrica seca máxima por material retenido
    
    Args:
        gamma_dmax: Masa volumétrica seca máxima sin corregir (kg/m³)
        pp: Porcentaje que pasa la malla (%)
        pr: Porcentaje retenido en la malla (%)
        ds: Densidad relativa del material retenido
    
    Returns:
        gamma_dmax_corregida
    """
    termino1 = (pp / 100) * gamma_dmax
    termino2 = (pr / 100) * ds * 1000
    
    return termino1 + termino2


def corregir_omega(omega_o, gamma_dmax, pp, pr, ds):
    """Corrige el contenido de agua óptimo
    
    Args:
        omega_o: Contenido de agua óptimo sin corregir (%)
        gamma_dmax: Masa volumétrica seca máxima sin corregir (kg/m³)
        pp: Porcentaje que pasa la malla (%)
        pr: Porcentaje retenido en la malla (%)
        ds: Densidad relativa del material retenido
    
    Returns:
        omega_optimo_corregido
    """
    gamma_dmax_corr = corregir_gamma_dmax(gamma_dmax, pp, pr, ds)
    omega_corr = omega_o * (1 - pr / 100) + (pr / 100) * ((1000 / ds - 1 / gamma_dmax_corr) * 100)
    return omega_corr


def get_parametros_variante(variante):
    """Retorna los parámetros de cada variante de prueba
    
    Args:
        variante: Letra de la variante (A, B, C, D)
    
    Returns:
        Diccionario con parámetros
    """
    parametros = {
        'A': {
            'nombre': 'Variante A',
            'descripcion': 'Material que pasa malla N°4 (4.75mm) en molde de 101.6mm',
            'molde_diametro': 101.6,
            'volumen': 944000,  # cm3 para molde estándar
            'golpes_capa': 25,
            'capas': 3,
            'tipo_prueba': 'Estándar'
        },
        'B': {
            'nombre': 'Variante B',
            'descripcion': 'Material que pasa malla N°4 (4.75mm) en molde de 152.4mm',
            'molde_diametro': 152.4,
            'volumen': 2124000,
            'golpes_capa': 56,
            'capas': 3,
            'tipo_prueba': 'Estándar'
        },
        'C': {
            'nombre': 'Variante C',
            'descripcion': 'Material que pasa malla 3/4" (19mm) en molde de 101.6mm',
            'molde_diametro': 101.6,
            'volumen': 944000,
            'golpes_capa': 25,
            'capas': 5,
            'tipo_prueba': 'Modificada'
        },
        'D': {
            'nombre': 'Variante D',
            'descripcion': 'Material que pasa malla 3/4" (19mm) en molde de 152.4mm',
            'molde_diametro': 152.4,
            'volumen': 2124000,
            'golpes_capa': 56,
            'capas': 5,
            'tipo_prueba': 'Modificada'
        }
    }
    return parametros.get(variante, parametros['A'])