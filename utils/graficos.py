"""Funciones de graficación para la prueba de compactación"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import io


def graficar_curva_compactacion(contenido_agua, gamma_d, gamma_dmax=None, omega_o=None, 
                                  curva_ajustada=None, curvas_saturacion=None, 
                                  mostrar_saturacion=True):
    """Genera el gráfico de la curva de compactación
    
    Args:
        contenido_agua: Lista de contenidos de agua
        gamma_d: Lista de masas volumétricas secas
        gamma_dmax: Masa volumétrica máxima (opcional)
        omega_o: Contenido de agua óptimo (opcional)
        curva_ajustada: Polinomio ajustado (opcional)
        curvas_saturacion: Dict con curvas de saturación {ds: [omega_sat]}
        mostrar_saturacion: Si mostrar curvas de saturación
    
    Returns:
        Figura de matplotlib
    """
    fig, ax = plt.subplots(figsize=(10, 7))
    
    ax.scatter(contenido_agua, gamma_d, s=100, c='#2E86AB', zorder=5, 
               label='Datos experimentales', edgecolors='white', linewidth=1.5)
    
    if curva_ajustada is not None:
        x_range = np.linspace(min(contenido_agua) - 2, max(contenido_agua) + 2, 100)
        y_range = curva_ajustada(x_range)
        ax.plot(x_range, y_range, 'b-', linewidth=2, alpha=0.7, 
                label='Curva de ajuste')
    
    if gamma_dmax is not None and omega_o is not None:
        ax.scatter([omega_o], [gamma_dmax], s=200, c='#E94F37', marker='*', 
                  zorder=6, label=f'Máximo: γd={gamma_dmax} kg/m³, ω={omega_o}%')
        ax.axvline(x=omega_o, color='gray', linestyle='--', alpha=0.5)
        ax.axhline(y=gamma_dmax, color='gray', linestyle='--', alpha=0.5)
    
    if mostrar_saturacion and curvas_saturacion is not None:
        colores = ['#27AE60', '#F39C12', '#E74C3C', '#8E44AD', '#1ABC9C']
        ds_values = sorted(curvas_saturacion.keys())
        
        x_range = np.linspace(0, 40, 100)
        
        for i, ds in enumerate(ds_values):
            omega_sat = curvas_saturacion[ds]
            gamma_d_sat = [(1000 / ds) / (1 + ws / 1000) for ws in np.linspace(0, 40, 100)]
            ax.plot(np.linspace(0, 40, 100), gamma_d_sat, 
                   color=colores[i % len(colores)], linestyle='--', alpha=0.5,
                   label=f'Saturación ds={ds}')
    
    ax.set_xlabel('Contenido de Agua (%)', fontsize=12)
    ax.set_ylabel('Masa Volumétrica Seca (kg/m³)', fontsize=12)
    ax.set_title('Curva de Compactación - Prueba Proctor', fontsize=14, fontweight='bold')
    ax.legend(loc='lower right', fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, max(contenido_agua) + 5 if contenido_agua else 40)
    ax.set_ylim(min(gamma_d) - 50 if gamma_d else 1000, 
                max(gamma_d) + 100 if gamma_d else 2200)
    
    plt.tight_layout()
    return fig


def obtener_figura_png(fig):
    """Convierte figura a imagen PNG en bytes"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    return buf.getvalue()


def crear_tabla_parametros(variante):
    """Crea una tabla visual de parámetros de la variante"""
    from utils.calculos import get_parametros_variante
    
    params = get_parametros_variante(variante)
    
    texto = f"""
### Parámetros de la Variante {variante}

| Parámetro | Valor |
|-----------|-------|
| Tipo de prueba | {params['tipo_prueba']} |
| Diámetro del molde | {params['molde_diametro']} mm |
| Golpes por capa | {params['golpes_capa']} |
| Número de capas | {params['capas']} |
| Descripción | {params['descripcion']} |
"""
    return texto