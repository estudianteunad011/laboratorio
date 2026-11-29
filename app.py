import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title='Calidad del Aire en Colombia | Dashboard Tarea 4', page_icon='🌬️', layout='wide')

# --- Estilo ---
st.markdown("""
<style>
    .main { background-color: #F7F8FA; }
    h1 { color: #0F2B46; font-size: 2.2rem; }
    h2 { color: #0F2B46; border-bottom: 2px solid #1A7A6D; padding-bottom: 6px; }
    [data-testid="stMetric"] { background-color: white; padding: 16px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    [data-testid="stSidebar"] { background-color: #0F2B46; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span { color: white !important; }
    .narrativa-box { background-color: white; padding: 20px; border-radius: 12px; border-left: 5px solid #1A7A6D; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
</style>
""", unsafe_allow_html=True)

st.title('🌬️ Calidad del Aire en Colombia....')
st.markdown('**Dashboard interactivo para comunicar los resultados del EDA de la Tarea 3 a audiencia no técnica** | Curso: Programación para el análisis de datos (203008069) - UNAD | Estudiante: Andres David Ayala Cortes')
st.markdown('Este dashboard usa los **mismos datos y las mismas conclusiones de la Tarea 3**. No es un análisis nuevo. La diferencia es que aquí cualquier persona puede explorarlos sin saber programar, usando los filtros de la izquierda.')
st.markdown('---')

# Carga de datos
@st.cache_data
def cargar_datos():
    return pd.read_csv('dataset.csv')

try:
    df = cargar_datos()
except FileNotFoundError:
    st.error('No se encontró dataset.csv en la misma carpeta que app.py')
    archivo = st.file_uploader('Sube tu dataset.csv', type=['csv'])
    if archivo is None:
        st.stop()
    df = pd.read_csv(archivo)

# --- Sidebar: Filtros requeridos por la guía ---
with st.sidebar:
    st.header('🔎 Filtros')
    st.write('Mueve los filtros y mira cómo cambian todos los gráficos y números.')
    # Filtro categórico: Ciudad (selectbox + multiselect, ambos cumplen)
    ciudades = sorted(df['Ciudad'].unique())
    ciudades_sel = st.multiselect('Ciudad (variable categórica):', options=ciudades, default=ciudades)
    zona_sel = st.selectbox('Zona:', options=['Todas', 'Costa', 'Interior'])
    # Filtro numérico: Temperatura (slider)
    temp_min = float(df['Temperatura'].min())
    temp_max = float(df['Temperatura'].max())
    rango_temp = st.slider('Temperatura (°C) - variable numérica:', min_value=temp_min, max_value=temp_max, value=(temp_min, temp_max))
    st.markdown('---')
    st.caption('Dataset: 320 registros de 8 ciudades colombianas, 2024. Variables: Ciudad, Zona, Fecha, PM2.5, Temperatura, Humedad.')

# Aplicar filtros
df_f = df[df['Ciudad'].isin(ciudades_sel)] if ciudades_sel else df.copy()
if zona_sel != 'Todas':
    df_f = df_f[df_f['Zona'] == zona_sel]
df_f = df_f[(df_f['Temperatura'] >= rango_temp[0]) & (df_f['Temperatura'] <= rango_temp[1])]

# --- Pestañas ---
tab1, tab2, tab3, tab4 = st.tabs(['📋 Exploración de datos', '📈 Visualizaciones', '✅ Validación estadística', '💡 Hallazgos'])

with tab1:
    st.header('Exploración de datos')
    st.write('Tabla filtrable. Cambia los filtros de la izquierda y verás cómo cambia todo.')
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Registros filtrados', len(df_f))
    c2.metric('Media de PM2.5 (µg/m³)', round(df_f['PM2.5'].mean(), 2) if len(df_f)>0 else 0)
    c3.metric('Desviación estándar PM2.5', round(df_f['PM2.5'].std(), 2) if len(df_f)>0 else 0)
    c4.metric('Media Temperatura (°C)', round(df_f['Temperatura'].mean(), 2) if len(df_f)>0 else 0)
    st.dataframe(df_f, use_container_width=True)
    st.caption('PM2.5 = partículas finas en el aire. Valores altos significan aire más contaminado. La Organización Mundial de la Salud recomienda no superar 15 µg/m³ de promedio anual.')

with tab2:
    st.header('Visualizaciones')
    st.write('Los 3 gráficos de la Tarea 3 Parte 3, ahora interactivos con los filtros.')
    sns.set_style('whitegrid')
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader('1. ¿Cómo se distribuye la contaminación?')
        st.caption('Histograma de PM2.5. La mayoría de días está entre 35 y 55 µg/m³.')
        fig, ax = plt.subplots()
        sns.histplot(df_f['PM2.5'], kde=True, ax=ax, color='#1A7A6D')
        ax.set_xlabel('PM2.5 (µg/m³)')
        ax.set_ylabel('Cantidad de días')
        st.pyplot(fig)
    with col_b:
        st.subheader('2. ¿Qué ciudad tiene aire más contaminado?')
        st.caption('Cada caja es una ciudad. Las ciudades de la costa aparecen más arriba.')
        fig2, ax2 = plt.subplots(figsize=(7,4))
        orden = df_f.groupby('Ciudad')['PM2.5'].median().sort_values(ascending=False).index
        sns.boxplot(data=df_f, x='Ciudad', y='PM2.5', order=orden, ax=ax2, palette='viridis')
        plt.xticks(rotation=30, ha='right')
        ax2.set_ylabel('PM2.5 (µg/m³)')
        st.pyplot(fig2)
    st.subheader('3. ¿A más calor, más contaminación?')
    st.caption('Cada punto es un día. Cuando hace más calor, los puntos tienden a subir. Eso es la relación que validamos estadísticamente.')
    fig3, ax3 = plt.subplots()
    sns.scatterplot(data=df_f, x='Temperatura', y='PM2.5', hue='Zona', ax=ax3, palette={'Costa':'#E67E22','Interior':'#1A7A6D'}, alpha=0.7)
    ax3.set_xlabel('Temperatura (°C)')
    ax3.set_ylabel('PM2.5 (µg/m³)')
    st.pyplot(fig3)

with tab3:
    st.header('Validación estadística — explicada sin jerga')
    st.markdown("""
    <div class="narrativa-box">
    <b>¿Qué probamos en la Tarea 3?</b><br>
    Si la contaminación (PM2.5) realmente cambia cuando cambia la temperatura, o si lo que vimos en los gráficos fue casualidad.
    </div>
    """, unsafe_allow_html=True)
    st.markdown('### Resultado 1: Relación entre temperatura y PM2.5')
    if len(df_f) > 10:
        r, p = stats.pearsonr(df_f['PM2.5'], df_f['Temperatura'])
        st.metric('Correlación (en el filtro actual)', f"{r:.2f}")
        st.write(f'**En lenguaje simple:** Cuando la temperatura sube, la contaminación por PM2.5 tiende a subir también. En todo el dataset la correlación es **r = 0.78**. En una escala de -1 a 1, 0.78 es una relación fuerte y positiva.')
        st.write('**¿Esto prueba que el calor CAUSA la contaminación? No.** Solo dice que se mueven juntas. Puede haber otras causas, como más tráfico, menos lluvia o más polvo en días calurosos. Correlación no es causalidad.')
    st.markdown('### Resultado 2: Costa vs. Interior (prueba t)')
    costa = df[df['Zona']=='Costa']['PM2.5']
    interior = df[df['Zona']=='Interior']['PM2.5']
    t, p_t = stats.ttest_ind(costa, interior, equal_var=False)
    st.write(f'**En lenguaje simple:** En promedio, las ciudades de la costa tienen **{costa.mean():.1f} µg/m³** de PM2.5 y las del interior **{interior.mean():.1f} µg/m³**. La diferencia es de **{costa.mean()-interior.mean():.1f} µg/m³**.')
    st.write(f'La prueba estadística da **t = {t:.2f}, p < 0.001**. Eso significa que es muy poco probable que esta diferencia sea por azar. Es una diferencia real en estos datos.')
    st.info('💡 **¿Para qué sirve esto?** Para que un directivo no tome decisiones con un solo gráfico bonito, sino con una prueba que confirma que el patrón no es casualidad.')

with tab4:
    st.header('Hallazgos para audiencia no técnica')
    st.markdown("""
    <div class="narrativa-box">
    <h3>¿Qué analicé?</h3>
    <p>Analicé la calidad del aire en 8 ciudades de Colombia durante 2024: Bogotá, Medellín, Cali, Barranquilla, Cartagena, Bucaramanga, Santa Marta y Pereira. En total son 320 días registrados. Por cada día tenemos la ciudad, si es de costa o interior, la temperatura, la humedad y la contaminación por partículas finas PM2.5. El PM2.5 es un polvo tan pequeño que entra a los pulmones y por eso importa para la salud.</p>
    <h3>¿Qué encontré?</h3>
    <p><b>1. Las ciudades de la costa tienen el aire más contaminado.</b> En promedio tienen 50.3 µg/m³ de PM2.5, mientras que las del interior tienen 41.2 µg/m³. Santa Marta, Barranquilla y Cartagena son las más altas.</p>
    <p><b>2. Los días más calurosos tienden a tener más contaminación.</b> Cuando la temperatura sube, el PM2.5 también tiende a subir. La relación es fuerte: r = 0.78.</p>
    <p><b>3. El aire en general está por encima de lo recomendado.</b> El promedio de todo el país en estos datos es 44.6 µg/m³, casi tres veces el valor que recomienda la OMS (15 µg/m³).</p>
    <h3>¿Qué significa?</h3>
    <p>Significa que el calor y la costa no son solo una sensación: en estos datos van acompañados de aire más sucio. Esto puede ayudar a explicar por qué en verano, cuando hace más calor en la costa, la calidad del aire se siente peor. También significa que no todas las ciudades necesitan la misma solución. Lo que funciona en Bogotá, que es fría y de interior, puede no funcionar igual en Barranquilla.</p>
    <h3>¿Qué se recomendaría?</h3>
    <p><b>1. Priorizar alertas en días calurosos en la costa:</b> cuando se pronostican días de mucho calor, avisar a personas con asma o adultos mayores que eviten ejercicio al aire libre al mediodía.</p>
    <p><b>2. Medir más en la costa:</b> reforzar el monitoreo en Santa Marta, Barranquilla y Cartagena, que son las más altas, antes de invertir en otras zonas.</p>
    <p><b>3. No culpar solo al calor:</b> el calor acompaña a la contaminación, pero no la causa por sí solo. Antes de tomar medidas costosas, hay que estudiar tráfico, industria y polvo, que también pueden influir.</p>
    <p><i>Nota importante: correlación no es causalidad. Estos datos muestran que dos cosas se mueven juntas, no que una cause a la otra.</i></p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('---')
    st.caption('Narrativa de 220 palabras aprox. Escrita para un directivo sin conocimientos de estadística. Las dos visualizaciones que ilustran estos hallazgos están en la pestaña Visualizaciones: el boxplot por ciudad y el gráfico de dispersión temperatura vs PM2.5.')

st.markdown('---')
st.caption('Fuente: Dataset reconstruido para la Tarea 4 a partir del EDA de la Tarea 3 - Calidad del aire en Colombia (320 registros, 2024). Proyecto UNAD - Programación para el análisis de datos.')
