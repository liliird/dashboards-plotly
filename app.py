# Dashboard: ¿Qué tan bueno es el café de México?
# Integrantes: Lilian Rodríguez Uribe y Maria Jose Socci Daniells
# Dataset: https://www.kaggle.com/datasets/volpatto/coffee-quality-database-from-cqi


from dash import Dash, dcc, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
import colorsys

px.defaults.template = 'plotly_white'

# 1. Datos (la misma limpieza que en el notebook)
df = pd.read_csv('arabica_data_cleaned.csv')

df = df.rename(columns={'Country.of.Origin': 'Pais', 'Region': 'Region', 'Variety': 'Variedad',
                        'Processing.Method': 'Proceso', 'Flavor': 'Sabor', 'Aftertaste': 'Retrogusto',
                        'Acidity': 'Acidez', 'Body': 'Cuerpo', 'Total.Cup.Points': 'Puntaje',
                        'Moisture': 'Humedad', 'Category.Two.Defects': 'Defectos',
                        'altitude_mean_meters': 'Altitud', 'Harvest.Year': 'Cosecha'})
df = df[['Pais', 'Region', 'Variedad', 'Proceso', 'Aroma', 'Sabor', 'Retrogusto', 'Acidez',
         'Cuerpo', 'Balance', 'Puntaje', 'Humedad', 'Defectos', 'Altitud', 'Cosecha']]

# quitamos el café con puntaje 0 (es un error de captura)
df = df[df['Puntaje'] > 0]

# altitudes imposibles (por ejemplo 190,164 m) se vuelven NaN
df.loc[(df['Altitud'] < 100) | (df['Altitud'] > 3000), 'Altitud'] = None

# el año de cosecha viene como "2012", "2013/2014", etc.; nos quedamos con los primeros 4 dígitos
df['Año'] = pd.to_numeric(df['Cosecha'].astype(str).str[:4], errors='coerce')

# procesos en español
df['Proceso'] = df['Proceso'].replace({'Washed / Wet': 'Lavado', 'Natural / Dry': 'Natural',
                                       'Semi-washed / Semi-pulped': 'Semilavado',
                                       'Pulped natural / honey': 'Honey', 'Other': 'Otro'})

# nombres de país que el mapa no reconoce
df['Pais'] = df['Pais'].replace({'Tanzania, United Republic Of': 'Tanzania',
                                 'United States (Hawaii)': 'United States'})

# columna para resaltar a México
df['Grupo'] = 'Otros países'
df.loc[df['Pais'] == 'Mexico', 'Grupo'] = 'México'

atributos = ['Aroma', 'Sabor', 'Retrogusto', 'Acidez', 'Cuerpo', 'Balance']

etiquetas = {'Pais': 'País', 'Region': 'Región', 'Variedad': 'Variedad', 'Proceso': 'Proceso',
             'Puntaje': 'Puntaje total (0-100)', 'Altitud': 'Altitud (m)', 'Humedad': 'Humedad',
             'Defectos': 'Defectos', 'Año': 'Año de cosecha', 'Grupo': 'Grupo'}


# 2. Esquemas de color
cafe = '#6F4E37'   # color café (base)

def hex_a_hsv(color):
    r = int(color[1:3], 16) / 255
    g = int(color[3:5], 16) / 255
    b = int(color[5:7], 16) / 255
    return colorsys.rgb_to_hsv(r, g, b)

def hsv_a_hex(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))

def rotar_tono(color, grados):
    h, s, v = hex_a_hsv(color)
    h = (h + grados / 360) % 1
    return hsv_a_hex(h, s, v)

def cambiar_sv(color, s, v):
    h, _, _ = hex_a_hsv(color)
    return hsv_a_hex(h, s, v)

monocromatica = [cambiar_sv(cafe, 0.20, 0.92), cambiar_sv(cafe, 0.40, 0.75),
                 cafe, cambiar_sv(cafe, 0.55, 0.25)]
analoga = [rotar_tono(cambiar_sv(cafe, 0.60, 0.70), g) for g in [-40, -20, 0, 20, 40]]
complementaria = [cafe, rotar_tono(cafe, 180)]
triadica = [cafe, rotar_tono(cafe, 120), rotar_tono(cafe, 240)]

# escalas continuas
escala_mono = [monocromatica[0], cafe, monocromatica[3]]
escala_divergente = [complementaria[1], '#ffffff', cafe]


# 3. Las 10 gráficas y sus descripciones
opciones = ['1. Puntaje promedio por país',
            '2. Distribución del puntaje (con rug)',
            '3. Puntaje según el proceso',
            '4. Altitud vs puntaje',
            '5. Puntaje por año de cosecha',
            '6. Perfil de sabor: México vs Etiopía',
            '7. Puntaje por variedad (violín)',
            '8. Mapa: puntaje por país',
            '9. Correlación entre atributos',
            '10. Muestras por país y proceso']

descripciones = {
    opciones[0]: '**Qué muestra:** el puntaje promedio de los países con al menos 10 cafés evaluados, ordenados de menor a mayor. Como todos los promedios están entre 80 y 86, empezamos el eje en 78 para que se noten las diferencias (por eso usamos `text_auto` y se puede leer el valor exacto).\n\n**Conclusión:** México es el país con más cafés en el dataset (236), pero su promedio (80.9) es el tercero más bajo, solo arriba de Nicaragua y Honduras. Etiopía (85.5), Kenia y Uganda, todos de África del Este, están hasta arriba.\n\n **Color:** esquema **complementario**: todos los países en café y México en el color opuesto (azul) para que resalte de inmediato.',
    opciones[1]: '**Qué muestra:** cuántos cafés caen en cada rango de puntaje. Arriba está el **rug**: cada rayita es un café y al pasar el cursor se ve su país, región y variedad. La línea marca los 80 puntos, que es el mínimo para que un café se considere "de especialidad".\n\n**Conclusión:** la mayoría de los cafés está entre 80 y 85 puntos y el 86% pasa la línea de especialidad. En el rug se ven unos pocos cafés muy abajo (menos de 70) y muy pocos arriba de 88, o sea que llegar a un puntaje muy alto es raro.\n\n **Color:** barras en el café base (monocromático) y la línea de los 80 puntos en el color complementario.',
    opciones[2]: '**Qué muestra:** la caja tiene la mediana y los cuartiles del puntaje para cada método de proceso, y con `points=\'all\'` se ve cada café. Las ordenamos por mediana.\n\n**Conclusión:** el proceso natural tiene la mediana más alta (82.8) y el lavado, que es el más común con 812 cafés, queda en 82.4. Las cajas se enciman mucho, así que el proceso influye poco: hay cafés buenos y malos con cualquier método. El lavado tiene más puntos aislados abajo, pero también es el que tiene muchas más muestras.\n\n **Color:** esquema **análogo** (tonos vecinos del café), porque los procesos son categorías sin orden.',
    opciones[3]: '**Qué muestra:** cada punto es un café, con la altitud a la que se cultivó y su puntaje. Quitamos las altitudes imposibles (errores de captura). La anotación señala el café con el puntaje más alto de todo el dataset.\n\n**Conclusión:** hay una relación positiva pero débil (r = 0.23): los cafés de altura tienden a calificar un poco mejor, pero la altitud sola no lo explica todo. El mejor café (90.6 puntos) es de Etiopía y se cultivó a unos 2,075 m. Los cafés mexicanos se concentran entre 1,000 y 1,500 m, en la zona media.\n\n **Color:** complementario otra vez para separar a México del resto, y borde blanco en los puntos para que no se pierdan.',
    opciones[4]: '**Qué muestra:** el puntaje promedio por año de cosecha de México, Colombia y Guatemala. Solo usamos de 2012 a 2017 porque antes casi no hay datos. El año lo sacamos de la columna `Harvest.Year`, que venía con formatos distintos ("2013/2014", "2017 / 2018").\n\n**Conclusión:** Colombia está arriba de 83 puntos casi todos los años. México está por debajo en la mayoría de los años, con su mejor punto en 2015 (82.9). Hay que tener cuidado: 182 de los cafés mexicanos son de 2012 y en 2016 y 2017 hay muy pocos, así que esos años son menos confiables.\n\n **Color:** esquema **triádico**, porque son tres países y necesitamos que las líneas se distingan muy bien.',
    opciones[5]: '**Qué muestra:** el promedio de cada atributo de sabor (cada uno se califica de 0 a 10) para México y Etiopía. Usamos `melt` para pasar la tabla a formato largo, que es lo que pide `line_polar`. El radio empieza en 7 para que se vea la diferencia.\n\n**Conclusión:** la forma de Etiopía envuelve completamente a la de México: es mejor en todo. La diferencia más grande es el retrogusto (7.89 contra 7.23) y el sabor (8.01 contra 7.38). El aroma es donde México está más cerca.\n\n **Color:** complementario: café para Etiopía y el opuesto para México, igual que en las otras gráficas, para que México siempre tenga el mismo color.',
    opciones[6]: '**Qué muestra:** la forma de la distribución del puntaje en las 5 variedades más comunes, con su caja (`box=True`) y cada café como punto.\n\n**Conclusión:** Caturra tiene la mediana más alta (83.2) y Typica la más baja (81.5). Typica y Bourbon tienen colas largas hacia abajo, con algunos cafés de menos de 75 puntos. Como muchos cafés mexicanos son Typica y Bourbon, esto puede ser parte de por qué México sale más bajo.\n\n **Color:** esquema **análogo**, porque las variedades son categorías sin orden.',
    opciones[7]: '**Qué muestra:** cada país productor pintado según su puntaje promedio. En el tooltip se ve también cuántas muestras tiene, porque un país con 1 o 2 cafés puede salir muy alto o muy bajo por casualidad.\n\n**Conclusión:** los tonos más oscuros están en África del Este (Etiopía, Kenia, Uganda). América Latina, que es la que más café aporta al dataset, queda en tonos medios. Todo el café está en la franja tropical, que es donde se puede cultivar.\n\n **Color:** escala **monocromática** de café claro a café oscuro, porque es un valor que va de menos a más.',
    opciones[8]: '**Qué muestra:** la correlación entre los atributos de sabor, el puntaje total, la altitud, la humedad y los defectos, con el valor escrito en cada celda.\n\n**Conclusión:** el sabor (0.83) y el retrogusto (0.82) son lo que más se relaciona con el puntaje total. Los defectos tienen correlación negativa (-0.29): entre más granos defectuosos, menos puntos. La altitud y la humedad casi no influyen. Esto explica la gráfica 6: México pierde puntos justo en sabor y retrogusto.\n\n **Color:** escala **divergente** hecha con los complementarios: café = correlación positiva, azul = negativa y blanco = 0. Fijamos `zmin=-1` y `zmax=1` para que el blanco quede en el centro.',
    opciones[9]: '**Qué muestra:** el anillo de adentro son los 6 países con más muestras y el de afuera el proceso que usan. El tamaño de cada parte es el número de cafés y el color el puntaje promedio. Al hacer clic en un país se hace zoom.\n\n**Conclusión:** México es la rebanada más grande y casi todo su café es lavado, igual que Colombia y Guatemala. Brasil es distinto: usa mucho el proceso natural. Colombia tiene el tono más oscuro entre los países grandes, lo que coincide con la gráfica 1.\n\n **Color:** escala **monocromática** de café para el puntaje promedio.'
}


def crear_grafica(opcion):
    if opcion == opciones[0]:
        conteo = df['Pais'].value_counts()
        paises = conteo[conteo >= 10].index   # solo países con al menos 10 muestras
        prom_pais = df[df['Pais'].isin(paises)].groupby(['Pais', 'Grupo'], as_index=False)['Puntaje'].mean()
        prom_pais = prom_pais.sort_values('Puntaje')

        fig = px.bar(prom_pais, x='Puntaje', y='Pais', orientation='h', color='Grupo', text_auto='.1f',
                     color_discrete_map={'Otros países': complementaria[0], 'México': complementaria[1]},
                     range_x=[78, 86.5], labels=etiquetas,
                     title='México tiene más muestras que nadie, pero uno de los promedios más bajos')
        fig.update_layout(height=600)
    elif opcion == opciones[1]:
        pct = round(100 * (df['Puntaje'] >= 80).mean())

        fig = px.histogram(df, x='Puntaje', nbins=40, marginal='rug', hover_name='Pais',
                           hover_data=['Region', 'Variedad'], color_discrete_sequence=[cafe], labels=etiquetas,
                           title='El ' + str(pct) + '% de los cafés llega a 80 puntos o más (café de especialidad)')
        fig.add_vline(x=80, line_dash='dash', line_color=complementaria[1],
                      annotation_text='80 puntos: especialidad')
        fig.update_layout(yaxis_title='Número de cafés')
    elif opcion == opciones[2]:
        d = df.dropna(subset=['Proceso'])
        orden = d.groupby('Proceso')['Puntaje'].median().sort_values().index.tolist()

        fig = px.box(d, x='Proceso', y='Puntaje', color='Proceso', points='all',
                     hover_name='Pais', hover_data=['Region'],
                     category_orders={'Proceso': orden}, color_discrete_sequence=analoga, labels=etiquetas,
                     title='El proceso natural tiene la mediana más alta, pero las diferencias son pequeñas')
        fig.update_layout(showlegend=False)
    elif opcion == opciones[3]:
        d = df.dropna(subset=['Altitud'])
        r = d['Altitud'].corr(d['Puntaje'])
        mejor = df.loc[df['Puntaje'].idxmax()]

        fig = px.scatter(d, x='Altitud', y='Puntaje', color='Grupo', opacity=0.7,
                         hover_name='Pais', hover_data=['Region', 'Variedad'],
                         color_discrete_map={'Otros países': complementaria[0], 'México': complementaria[1]},
                         labels=etiquetas,
                         title='A mayor altitud, el puntaje sube un poco (r = ' + str(round(r, 2)) + ')')
        fig.update_traces(marker=dict(size=8, line=dict(width=1, color='white')))
        fig.add_annotation(x=mejor['Altitud'], y=mejor['Puntaje'],
                           text='Mejor café: ' + mejor['Pais'] + ' (' + str(mejor['Puntaje']) + ')',
                           showarrow=True, arrowhead=2, ax=-110, ay=0)
    elif opcion == opciones[4]:
        tres = ['Mexico', 'Colombia', 'Guatemala']
        d = df[df['Pais'].isin(tres) & (df['Año'] >= 2012) & (df['Año'] <= 2017)]
        prom_año = d.groupby(['Año', 'Pais'], as_index=False)['Puntaje'].mean()

        fig = px.line(prom_año, x='Año', y='Puntaje', color='Pais', markers=True,
                      color_discrete_sequence=triadica, labels=etiquetas,
                      title='Colombia se mantiene arriba todos los años; México sube y baja')
        fig.update_traces(line=dict(width=3), marker=dict(size=10))
    elif opcion == opciones[5]:
        perfil = df[df['Pais'].isin(['Mexico', 'Ethiopia'])].groupby('Pais')[atributos].mean().reset_index()
        perfil = perfil.melt(id_vars='Pais', var_name='Atributo', value_name='Calificación')

        fig = px.line_polar(perfil, r='Calificación', theta='Atributo', color='Pais', line_close=True,
                            color_discrete_map={'Ethiopia': complementaria[0], 'Mexico': complementaria[1]},
                            range_r=[7, 8.2], markers=True, labels=etiquetas,
                            title='Etiopía supera a México en los 6 atributos; la mayor diferencia es el retrogusto')
        fig.update_traces(fill='toself', opacity=0.6)
    elif opcion == opciones[6]:
        top_var = df['Variedad'].value_counts().head(5).index
        d = df[df['Variedad'].isin(top_var)]
        orden = d.groupby('Variedad')['Puntaje'].median().sort_values().index.tolist()

        fig = px.violin(d, x='Variedad', y='Puntaje', color='Variedad', box=True, points='all',
                        hover_name='Pais', hover_data=['Region'],
                        category_orders={'Variedad': orden}, color_discrete_sequence=analoga, labels=etiquetas,
                        title='Caturra tiene la mediana más alta; Typica la más baja')
        fig.update_layout(showlegend=False)
    elif opcion == opciones[7]:
        prom_mapa = df.groupby('Pais', as_index=False).agg(Puntaje=('Puntaje', 'mean'), Muestras=('Puntaje', 'count'))

        fig = px.choropleth(prom_mapa, locations='Pais', locationmode='country names', color='Puntaje',
                            hover_name='Pais', hover_data={'Muestras': True, 'Puntaje': ':.2f'},
                            color_continuous_scale=escala_mono, labels=etiquetas,
                            title='África del Este (Etiopía, Kenia) tiene los cafés mejor calificados')
        fig.update_geos(projection_type='natural earth')
    elif opcion == opciones[8]:
        columnas = atributos + ['Puntaje', 'Altitud', 'Humedad', 'Defectos']
        corr = df[columnas].corr()

        fig = px.imshow(corr, text_auto='.2f', color_continuous_scale=escala_divergente, zmin=-1, zmax=1,
                        labels=dict(color='Correlación'),
                        title='El sabor es lo que más se relaciona con el puntaje (r = ' + str(round(corr.loc['Sabor', 'Puntaje'], 2)) + ')')
        fig.update_layout(height=600)
    elif opcion == opciones[9]:
        top6 = df['Pais'].value_counts().head(6).index
        d = df[df['Pais'].isin(top6)].dropna(subset=['Proceso'])

        fig = px.sunburst(d, path=['Pais', 'Proceso'], color='Puntaje', color_continuous_scale=escala_mono,
                          labels=etiquetas,
                          title='México aporta más muestras que nadie, casi todas de café lavado')
        fig.update_layout(height=600)

    return fig


# 4. Dash: componentes, layout y callback
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])

mytitle = dcc.Markdown(children='# Dashboard: ¿Qué tan bueno es el café de México?')
nombres = dcc.Markdown(children='**Integrantes:** Lilian Rodríguez Uribe y Maria Jose Socci Daniells\n\n'
                                'Dataset: [Coffee Quality database from CQI (Kaggle)]'
                                '(https://www.kaggle.com/datasets/volpatto/coffee-quality-database-from-cqi)')
dropdown = dcc.Dropdown(options=opciones, value=opciones[0], clearable=False)
titulo_grafica = dcc.Markdown(children='')
mygraph = dcc.Graph(figure={})
descripcion = dcc.Markdown(children='')

app.layout = dbc.Container([mytitle, nombres, dropdown, titulo_grafica, mygraph, descripcion])


@app.callback(
    Output(mygraph, component_property='figure'),
    Output(titulo_grafica, component_property='children'),
    Output(descripcion, component_property='children'),
    Input(dropdown, component_property='value')
)
def update_graph(user_input):
    fig = crear_grafica(user_input)
    titulo = '### ' + user_input
    return fig, titulo, descripciones[user_input]


if __name__ == '__main__':
    app.run(debug=True)
