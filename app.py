"""
App Streamlit - Prueba de Compactación Dinámica (Proctor)
Aprende y procesa los datos de la prueba de compactación en suelos
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO

from utils.calculos import (
    calcular_resultados, ajustar_curva, encontrar_maximo,
    curva_saturacion, corregir_gamma_dmax, get_parametros_variante
)
from utils.graficos import graficar_curva_compactacion, obtener_figura_png


st.set_page_config(
    page_title="ProctorProcessing - Prueba de Compactación",
    page_icon="🏗️",
    layout="wide"
)


def pagina_aprender():
    st.title("📚 Aprende sobre la Prueba de Compactación")
    st.subheader("Version de prueba 0.1")

    st.markdown("""
    ## ¿Qué es la Prueba de Compactación Proctor?
    
    La prueba de compactación dinámica estándar y modificada permite determinar, 
    mediante la curva de compactación, la **masa volumétrica seca máxima** y el 
    **contenido de agua óptimo** de los materiales para terracerías.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔨 Tipos de Prueba")
        
        st.markdown("""
        ### Prueba Estándar (Proctor Standard)
        - **Pisón:** 2.5 kg
        - **Altura de caída:** 30.5 cm
        - **Capas:** 3
        - **Golpes por capa:** 25 o 56 según variante
        
        ### Prueba Modificada (Proctor Modified)
        - **Pisón:** 4.54 kg
        - **Altura de caída:** 45.7 cm
        - **Capas:** 3 o 5 según variante
        - **Golpes por capa:** 25 o 56 según variante
        """)
    
    with col2:
        st.subheader("📐 Variantes de Prueba")
        
        variante_sel = st.selectbox(
            "Selecciona una variante para ver sus parámetros:",
            ["A", "B", "C", "D"]
        )
        
        params = get_parametros_variante(variante_sel)
        
        st.markdown(f"""
        **Variante {variante_sel}: {params['nombre']}**
        
        - Tipo de prueba: **{params['tipo_prueba']}**
        - Diámetro del molde: **{params['molde_diametro']} mm**
        - Golpes por capa: **{params['golpes_capa']}**
        - Número de capas: **{params['capas']}**
        
        {params['descripcion']}
        """)
    
    st.markdown("---")
    st.subheader("📋 Fórmulas Principales")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Masa Volumétrica Húmeda**
        
        $$\\gamma_m = \\frac{W_i - W_t}{V} \\times 1000$$
        
        Donde:
        - $W_i$ = Masa cilindro + material (g)
        - $W_t$ = Masa cilindro vacío (g)
        - $V$ = Volumen del molde (cm³)
        """)
    
    with col2:
        st.markdown("""
        **Masa Volumétrica Seca**
        
        $$\\gamma_d = \\frac{\\gamma_m}{1 + \\frac{\\omega}{100}}$$
        
        Donde:
        - $\\gamma_m$ = Masa volumétrica húmeda
        - $\\omega$ = Contenido de agua (%)
        """)
    
    with col3:
        st.markdown("""
        **Curva de Saturación**
        
        $$\\omega_{sat} = \\left(\\frac{1000}{d_s} - \\frac{1}{\\gamma_d}\\right) \\times 100$$
        
        Donde:
        - $d_s$ = Densidad relativa de sólidos
        - $\\gamma_d$ = Masa volumétrica seca
        """)
    
    st.markdown("---")
    st.subheader("🔧 Corrección por Material Retenido")
    
    st.markdown("""
    Cuando el porcentaje de material retenido en la malla (N°4 o 3/4") es mayor al 5%, 
    se debe realizar una corrección:
    
    $$\\gamma'_{dmax} = \\frac{PP \\times \\gamma_{dmax} + PR \\times d_d \\times 1000}{100}$$
    
    Donde:
    - $PP$ = Porcentaje que pasa la malla (%)
    - $PR$ = Porcentaje retenido en la malla (%)
    - $\\gamma_{dmax}$ = Masa volumétrica máxima sin corregir
    - $d_d$ = Densidad relativa del material retenido
    """)


def pagina_calcular():
    st.title("🧮 Calculadora de Datos de Laboratorio")
    
    tab1, tab2 = st.tabs(["📝 Entrada Manual", "📂 Cargar Archivo"])
    
    with tab1:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Parámetros de la Prueba")
            
            variante = st.selectbox("Variante de prueba:", ["A", "B", "C", "D"])
            params = get_parametros_variante(variante)
            
            st.info(f"**{params['nombre']}** - {params['descripcion']}")
            
            st.subheader("Datos del Molde")
            peso_molde_vacio = st.number_input("Peso del molde vacío (g)", value=2750.0, step=0.1)
            volumen_molde = st.number_input("Volumen del molde (cm³)", value=2133.0, step=1000.0)
            
            st.subheader("Parámetros de Corrección (opcional)")
            pr = st.number_input("% Retenido en malla (PR > 5% para corregir)", value=0.0, min_value=0.0, max_value=100.0)
            ds = st.number_input("Densidad relativa de sólidos (ds)", value=2.65, min_value=0.0, step=0.01)
            
            aplicar_correccion = pr > 5
        
        with col2:
            st.subheader("Datos de los Especímenes")
            
            num_especimenes = st.number_input("Número de especímenes", min_value=3, max_value=10, value=5)
            
            data = []
            for i in range(int(num_especimenes)):
                cols = st.columns(4)
                with cols[0]:
                    wi = st.number_input(f"Espécimen {i+1}: Peso molde+muestra (g)", value=0.0, key=f"wi_{i}")
                with cols[1]:
                    omega = st.number_input(f"Contenido de agua (%)", value=0.0, key=f"omega_{i}")
                with cols[2]:
                    st.markdown(f"**γm:** {((wi - peso_molde_vacio) * 1000 / volumen_molde) if volumen_molde > 0 else 0:.2f} kg/m³")
                with cols[3]:
                    gm = (wi - peso_molde_vacio) * 1000 / volumen_molde if volumen_molde > 0 else 0
                    gd = gm / (1 + omega/100) if omega != -100 else 0
                    st.markdown(f"**γd:** {gd:.2f} kg/m³")
                
                data.append({
                    'peso_molde_muestra': wi,
                    'peso_molde_vacio': peso_molde_vacio,
                    'volumen_molde': volumen_molde,
                    'contenido_agua': omega
                })
            
            if st.button("Calcular Resultados", type="primary"):
                df = pd.DataFrame(data)
                df = calcular_resultados(df)
                
                st.session_state['resultados'] = df
                st.session_state['aplicar_correccion'] = aplicar_correccion
                st.session_state['pp'] = 100 - pr
                st.session_state['pr'] = pr
                st.session_state['ds'] = ds
    
    with tab2:
        st.subheader("Cargar datos desde Excel/CSV")
        
        archivo_ejemplo = st.checkbox("Mostrar formato de ejemplo")
        
        if archivo_ejemplo:
            st.markdown("""
            **Formato esperado del archivo:**
            
            | peso_molde_muestra | peso_molde_vacio | volumen_molde | contenido_agua |
            |-------------------|------------------|---------------|----------------|
            | 1850.5 | 650.0 | 944000 | 8.5 |
            | 1900.0 | 650.0 | 944000 | 10.2 |
            | ... | ... | ... | ... |
            """)
        
        uploaded_file = st.file_uploader("Seleccionar archivo Excel o CSV", type=['csv', 'xlsx'])
        
        if uploaded_file:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                st.write("Datos cargados:")
                st.dataframe(df)
                
                df = calcular_resultados(df)
                st.session_state['resultados'] = df
                st.success("Datos calculados correctamente")
            except Exception as e:
                st.error(f"Error al cargar el archivo: {e}")
    
    if 'resultados' in st.session_state:
        st.markdown("---")
        st.subheader("📊 Resultados")
        
        df = st.session_state['resultados']
        
        col1, col2, col3 = st.columns(3)
        
        contenido_agua = df['contenido_agua'].tolist()
        gamma_d = df['gamma_d'].tolist()
        
        coeffs, poly = ajustar_curva(gamma_d, contenido_agua)
        
        if coeffs is not None:
            gamma_dmax, omega_o = encontrar_maximo(coeffs, contenido_agua)
            
            with col1:
                st.metric("γdmáx (kg/m³)", f"{gamma_dmax:.2f}")
            with col2:
                st.metric("ωo (%)", f"{omega_o:.2f}")
            with col3:
                st.metric("N° especímenes", len(df))
            
            if 'aplicar_correccion' in st.session_state and st.session_state['aplicar_correccion']:
                pp = st.session_state['pp']
                pr = st.session_state['pr']
                ds = st.session_state['ds']
                
                gamma_dmax_corr = corregir_gamma_dmax(gamma_dmax, pp, pr, ds)
                
                st.warning(f"⚠️ Corrección aplicada (PR={pr}% > 5%)")
                
                col_corr1, col_corr2 = st.columns(2)
                with col_corr1:
                    st.metric("γdmáx Corregida (kg/m³)", f"{gamma_dmax_corr:.2f}")
                with col_corr2:
                    st.metric("ωo Original (%)", f"{omega_o:.2f}")
        
        st.dataframe(df.style.format({
            'gamma_m': '{:.2f}',
            'gamma_d': '{:.2f}'
        }))
        
        st.session_state['gamma_dmax'] = gamma_dmax if 'gamma_dmax' not in st.session_state else st.session_state.get('gamma_dmax')
        st.session_state['omega_o'] = omega_o if 'omega_o' not in st.session_state else st.session_state.get('omega_o')
        st.session_state['coeffs'] = coeffs
        st.session_state['poly'] = poly


def pagina_graficar():
    st.title("📈 Curva de Compactación")
    
    if 'resultados' not in st.session_state:
        st.warning("⚠️ No hay datos calculados. Ve a la sección 'Calcular' primero.")
        return
    
    df = st.session_state['resultados']
    contenido_agua = df['contenido_agua'].tolist()
    gamma_d = df['gamma_d'].tolist()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Configuración del Gráfico")
        
        mostrar_saturacion = st.checkbox("Mostrar curvas de saturación teórica", value=True)
        
        if mostrar_saturacion:
            ds_seleccionados = st.multiselect(
                "Densidades relativas a mostrar:",
                [2.4, 2.5, 2.6, 2.7, 2.8],
                default=[2.5, 2.6, 2.7]
            )
        else:
            ds_seleccionados = []
        
        tipo_curva = st.radio("Tipo de curva de ajuste:", ["Polinomio grado 2", "Polinomio grado 3", "Sin ajuste"])
        
        if tipo_curva == "Polinomio grado 2":
            grado = 2
        elif tipo_curva == "Polinomio grado 3":
            grado = 3
        else:
            grado = 0
        
        coeffs = np.polyfit(contenido_agua, gamma_d, grado) if grado > 0 else None
        poly = np.poly1d(coeffs) if coeffs is not None else None
        
        curvas_saturacion = {}
        for ds in ds_seleccionados:
            x_range = np.linspace(0, 40, 100)
            y_sat = [(1000/ds) / (1 + ws/1000) for ws in x_range]
            curvas_saturacion[ds] = y_sat
        
        fig = graficar_curva_compactacion(
            contenido_agua, gamma_d,
            gamma_dmax=st.session_state.get('gamma_dmax'),
            omega_o=st.session_state.get('omega_o'),
            curva_ajustada=poly,
            curvas_saturacion=curvas_saturacion if mostrar_saturacion else None,
            mostrar_saturacion=mostrar_saturacion
        )
        
        st.pyplot(fig)
        
        buf = BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        
        st.download_button(
            label="📥 Descargar gráfico como PNG",
            data=buf,
            file_name="curva_compactacion.png",
            mime="image/png"
        )
    
    with col2:
        st.subheader("Resultados")
        
        if 'coeffs' in st.session_state and st.session_state['coeffs'] is not None:
            gamma_dmax, omega_o = encontrar_maximo(st.session_state['coeffs'], contenido_agua)
            
            st.metric("Masa Volumétrica Seca Máxima", f"{gamma_dmax:.2f} kg/m³")
            st.metric("Contenido de Agua Óptimo", f"{omega_o:.2f}%")
            
            st.markdown("---")
            st.markdown("**Ecuación de ajuste:**")
            
            if grado == 2:
                st.latex(f"\\gamma_d = {coeffs[0]:.4f}\\omega^2 + {coeffs[1]:.4f}\\omega + {coeffs[2]:.4f}")
            elif grado == 3:
                st.latex(f"\\gamma_d = {coeffs[0]:.6f}\\omega^3 + {coeffs[1]:.4f}\\omega^2 + {coeffs[2]:.4f}\\omega + {coeffs[3]:.4f}")
        
        st.markdown("---")
        st.markdown("**Datos experimentales:**")
        
        datos_tabla = pd.DataFrame({
            'Espécimen': range(1, len(df)+1),
            'ω (%)': df['contenido_agua'],
            'γd (kg/m³)': df['gamma_d'].round(2)
        })
        st.dataframe(datos_tabla, hide_index=True)


def main():
    st.sidebar.title("🏗️ ProctorProcessing")
    st.sidebar.markdown("---")
    
    menu = st.sidebar.radio(
        "Navegación",
        ["📚 Aprender", "🧮 Calcular", "📈 Graficar"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info("""
    **Prueba de Compactación Dinámica**
    
    Basada en el manual SCT M·MMP·1·09/22
    """)
    
    if menu == "📚 Aprender":
        pagina_aprender()
    elif menu == "🧮 Calcular":
        pagina_calcular()
    elif menu == "📈 Graficar":
        pagina_graficar()


if __name__ == "__main__":
    main()