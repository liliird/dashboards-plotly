# Dashboards y Plotly: ¿Qué tan bueno es el café de México?

## Integrantes

| Nombre | Matrícula |
|---|---|
| Lilian Rodríguez Uribe | A01711949 |
| Maria Jose Socci Daniells | A01276650 |

## Dataset

[Coffee Quality database from CQI (Kaggle)](https://www.kaggle.com/datasets/volpatto/coffee-quality-database-from-cqi), archivo `arabica_data_cleaned.csv`: 1,311 cafés arábica evaluados por catadores del Coffee Quality Institute, con país, región, variedad, proceso, altitud y puntajes de sabor.

## Archivos

- `Dashboards_Plotly_Cafe.ipynb`: análisis exploratorio, esquemas de color y 10 gráficas con Plotly, cada una con su explicación.
- `app.py`: dashboard en Dash. Un Dropdown elige la gráfica y se actualizan la gráfica, su título y la descripción en markdown.
- `arabica_data_cleaned.csv`: el dataset.
- `requirements.txt`: librerías necesarias.

## Cómo correr el dashboard

```bash
pip install -r requirements.txt
python app.py
```

Después abrir http://127.0.0.1:8050 en el navegador.
