# ProctorProcessing 🏗️

App Streamlit para aprender y procesar los datos de la prueba de compactación de suelos (Proctor).

## Instalación

```bash
cd proctor_app
pip install -r requirements.txt
```

## Ejecutar

```bash
streamlit run app.py
```

## Estructura

```
proctor_app/
├── app.py              # Aplicación principal
├── utils/
│   ├── calculos.py     # Funciones de cálculo
│   └── graficos.py     # Funciones de gráficos
├── data/
│   └── ejemplos/       # Archivos de ejemplo
└── requirements.txt    # Dependencias
```

## Funcionalidades

1. **Aprender**: Teoría interactiva sobre la prueba de compactación
2. **Calcular**: Entrada manual o desde archivo Excel/CSV
3. **Graficar**: Curva de compactación con curvas de saturación teórica