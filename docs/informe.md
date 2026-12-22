---
lang: es
documentclass: article
papersize: a4
fontsize: 11pt
geometry: margin=2.3cm
header-includes:
  - \usepackage{float}
  - \floatplacement{figure}{H}
  - \setlength{\parskip}{4pt}
  - \setlength{\intextsep}{8pt}
---

```{=latex}
\begin{titlepage}
\centering

\vspace*{1.5cm}

{\LARGE\textbf{UNIVERSIDAD EUROPEA}\par}

\vspace{1.8cm}

{\large\textbf{MACHINE LEARNING: APRENDIZAJE SUPERVISADO, NO SUPERVISADO Y REFORZADO}\par}

\vspace{2cm}

{\Huge\textbf{ML CHALLENGE}\par}

\vspace{0.5cm}

{\LARGE\textbf{Spaceship Titanic}\par}

\vspace{1cm}

{\large Informe técnico de actividad grupal\par}

\vfill

{\large\textbf{ESTUDIANTES}\par}

\vspace{0.8cm}

{\large
KAROL ESTEFAN BERNAL RODRIGUEZ\par
\vspace{0.3cm}
DAVID SOBREVIELA SÁNCHEZ\par
\vspace{0.3cm}
DAVID MARTÍNEZ SÁNCHEZ\par
\vspace{0.3cm}
JUAN DAVID RAMIREZ RODRIGUEZ\par
}

\vfill

{\large Diciembre de 2026\par}

\end{titlepage}

\setcounter{page}{1}
```

# 1. Introducción y comprensión del problema

La competición *Spaceship Titanic* de Kaggle plantea un problema de clasificación binaria: predecir si un pasajero fue transportado a otra dimensión durante un incidente espacial. La variable objetivo es `Transported` y los predictores describen características demográficas, condiciones del viaje y consumos a bordo.

El objetivo es desarrollar y comparar modelos de aprendizaje supervisado, utilizando *accuracy* como métrica principal de acuerdo con la competición. Se sigue la metodología CRISP-DM: comprensión del problema y los datos, preparación, modelado, evaluación y entrega de las predicciones.

# 2. Descripción del conjunto de datos

| Conjunto | Registros | Variables |
|:---|---:|---:|
| Entrenamiento | 8.693 | 14 |
| Prueba de Kaggle | 4.277 | 13 |
| Formato de entrega | 4.277 | 2 |

Los conjuntos de entrenamiento y prueba son consistentes en su estructura y tipos de datos. Se dispone de seis variables numéricas (edad y cinco consumos), cuatro categóricas (planeta de origen, destino, sueño criogénico y condición VIP) y tres campos identificativos o descriptivos (`PassengerId`, `Cabin` y `Name`). La variable objetivo solo está disponible en entrenamiento.

Existen valores faltantes en 12 variables (entre 2,06 % y 2,50 %), con mayor proporción en CryoSleep. No se encontraron filas ni identificadores duplicados, ni edades o gastos negativos.

# 3. Análisis exploratorio de datos (EDA)

La exploración inicial, descriptiva y univariada se realizó sobre el conjunto de entrenamiento completo. Para el análisis bivariado y posteriores se utilizó el 80 % de entrenamiento, mediante una partición estratificada con semilla 42. No se imputaron ni eliminaron observaciones durante el EDA.

## 3.1. Estadística descriptiva y distribución

La edad presenta una media de 28,83 años, mediana de 27 y asimetría positiva moderada (0,42). Los consumos tienen medianas iguales a cero y elevada asimetría (entre 6,33 y 12,63), especialmente ShoppingMall. Predominan los pasajeros de la Tierra, con destino TRAPPIST-1e, sin sueño criogénico y sin condición VIP.

La variable objetivo está equilibrada: 4.378 pasajeros transportados (50,36 %) y 4.315 no transportados (49,64 %). Por ello no se consideró necesario aplicar técnicas de balanceo.

![Distribución de las variables numéricas. Fuente: elaboración propia.](../results/figures/02_distribuciones_numericas.png){width=93%}

## 3.2. Análisis bivariado y multivariado

CryoSleep presenta la mayor diferencia en la proporción de pasajeros transportados: 81,86 % frente a 32,78 % entre quienes no estaban en sueño criogénico. También se observan diferencias por planeta de origen (Europa: 66,19 %; Marte: 51,97 %; Tierra: 42,50 %). Los no transportados presentan gastos medios superiores en RoomService, Spa y VRDeck, mientras que FoodCourt registra un gasto medio superior entre los transportados.

![Relación de las variables categóricas con Transported. Fuente: elaboración propia.](../results/figures/05_bivariado_categoricas.png){width=85%}

Se utilizó la correlación de Spearman por la asimetría y presencia de valores extremos. RoomService y Spa (-0,37), y VRDeck (-0,34), presentan las mayores asociaciones negativas con la variable objetivo. Age presenta una asociación débil (-0,08). Entre los consumos sobresalen las correlaciones de FoodCourt con VRDeck (0,51) y Spa (0,49).

![Matriz de correlación de Spearman. Fuente: elaboración propia.](../results/figures/07_spearman.png){width=65%}

## 3.3. Valores atípicos y pruebas estadísticas

Mediante el método del rango intercuartílico (1,5 veces el IQR), se identificaron entre 21,05 % y 21,94 % de valores atípicos en consumos y 0,90 % en edad. Esta proporción se relaciona con la concentración de gastos en cero, por lo que los valores extremos no se interpretaron automáticamente como errores.

Se aplicaron las pruebas chi-cuadrado de independencia y U de Mann-Whitney, complementadas con V de Cramér y correlación biserial de rangos, respectivamente. Con un nivel de significación del 5 % y corrección de Bonferroni para diez comparaciones, se rechazaron todas las hipótesis nulas bajo los supuestos de las pruebas.

| Variable | Medida de asociación | Efecto |
|:---|:---|---:|
| CryoSleep | V de Cramér | 0,471 |
| HomePlanet | V de Cramér | 0,196 |
| Destination | V de Cramér | 0,106 |
| VIP | V de Cramér | 0,041 |
| Spa | Biserial de rangos | -0,370 |
| RoomService | Biserial de rangos | -0,367 |
| VRDeck | Biserial de rangos | -0,339 |
| ShoppingMall | Biserial de rangos | -0,230 |
| FoodCourt | Biserial de rangos | -0,183 |
| Age | Biserial de rangos | -0,087 |

CryoSleep destaca entre las variables categóricas, y Spa, RoomService y VRDeck entre las numéricas. Age y VIP presentan efectos débiles pese a su significación. Las pruebas son exploratorias y la posible dependencia entre pasajeros de un mismo grupo limita su interpretación. Asociación estadística no implica causalidad ni garantiza capacidad predictiva.

## 3.4. Conclusiones del EDA

- Imputar los valores faltantes según el tipo de variable y las relaciones observadas en los datos.
- Conservar los valores atípicos y evaluar transformaciones logarítmicas y escalado robusto.
- Derivar variables de gasto total, ausencia de consumo, grupos de viaje y componentes del camarote.
- Mantener las clases originales y evaluar el rendimiento mediante una estrategia de validación común.
- Considerar la posible dependencia entre grupos de viaje y limitar el uso del conjunto de validación en las decisiones de modelado.

# 4. Limpieza y preprocesamiento

La preparación se implementó en `src/preprocessing.py` y se documentó en el notebook 02. El objetivo fue resolver valores faltantes, generar predictores útiles y obtener conjuntos comparables para los modelos. Se conservaron las observaciones de entrenamiento y prueba.

## 4.1. Imputación e ingeniería de variables

Los nulos se resolvieron inicialmente con reglas derivadas del problema: los consumos faltantes de pasajeros en criosueño se asignaron a cero; un gasto positivo permitió inferir que el pasajero no estaba en criosueño. También se emplearon heurísticas basadas en gastos nulos para completar información de CryoSleep, que pueden introducir errores. Cuando faltaba HomePlanet, se recuperó el planeta de otro integrante del mismo grupo.

Los identificadores originales se sustituyeron por predictores más informativos:

- **Cabin:** cubierta (Deck), número de cabina (CabinNum) y lado de la nave (Side).
- **PassengerId:** tamaño del grupo (GroupSize) e indicador de viaje individual (IsAlone).
- **Consumos:** gasto total (TotalSpend) e indicador de consumo (HasSpent).

![Tasa de transportados por cubierta y lado de la nave. Fuente: elaboración propia.](../results/figures/10_deck_side_transported.png){width=92%}

Las cubiertas B y C muestran tasas de transporte superiores, al igual que estribor respecto a babor. La cubierta T tiene pocos registros, por lo que su estimación presenta mayor incertidumbre. Tras la ingeniería de variables quedaron 17 predictores antes de la codificación.

## 4.2. Partición y transformación

- Aplicación de la transformación logarítmica $\log(1+x)$ a los cinco consumos y al gasto total, preservando los ceros.
- División estratificada 80/20 (semilla 42). Los parámetros estadísticos de imputación residual se estimaron sobre el conjunto de entrenamiento: mediana para variables numéricas y moda para nominales.
- Conversión de variables booleanas a binarias y codificación *one-hot* de HomePlanet, Destination, Deck y Side, alineando las columnas con entrenamiento.
- Escalado robusto de predictores numéricos mediante mediana e IQR, especialmente útil para los modelos sensibles a la escala.

| Conjunto procesado | Registros | Predictores | Clase positiva | Nulos |
|:---|---:|---:|---:|---:|
| Entrenamiento | 6.954 | 29 | 50,36 % | 0 |
| Validación | 1.739 | 29 | 50,37 % | 0 |
| Prueba | 4.277 | 29 | — | 0 |

Los conjuntos se exportaron en `data/processed/` y se utilizaron en las fases posteriores. Las limitaciones de la preparación previa a la validación cruzada se analizan en la sección 8.

# 5. Modelos base

Se seleccionaron tres modelos con supuestos distintos: **regresión logística**, como referencia lineal interpretable; **KNN**, basado en la proximidad entre observaciones; y **árbol de decisión**, capaz de capturar interacciones no lineales mediante reglas.

Los modelos se compararon mediante validación cruzada (CV) estratificada de cinco particiones sobre entrenamiento, con semilla 42. Se usó *accuracy* para seleccionar hiperparámetros y la partición de validación para evaluar el rendimiento. Se incluyó como referencia mínima un clasificador de clase mayoritaria (0,504).

La regresión logística con regularización L2 y C = 1 alcanzó una accuracy en CV de 0,773, sin evidencia importante de sobreajuste. Sus coeficientes son coherentes con las asociaciones exploratorias del criosueño, el origen y los consumos.

En KNN, aumentar el número de vecinos de 5 a 19 elevó la accuracy en CV de 0,757 a 0,781 y redujo la brecha de entrenamiento. En el árbol, limitar la profundidad a 5 redujo el sobreajuste observado en el modelo sin restricciones, con 29 niveles y 1.219 hojas.

![Curva de validación del árbol según profundidad máxima. Fuente: elaboración propia.](../results/figures/03_curva_arbol_profundidad.png){width=78%}

| Modelo | Train | CV | Val. | F1 | AUC |
|:--------------------|------:|------:|------:|------:|------:|
| Clase mayoritaria | 0,504 | 0,504 | 0,504 | 0,670 | 0,500 |
| Regresión logística | 0,775 | 0,773 | 0,776 | 0,780 | 0,860 |
| KNN (k = 5) | 0,836 | 0,757 | 0,777 | 0,773 | 0,850 |
| KNN (k = 19) | 0,801 | 0,781 | 0,772 | 0,764 | 0,874 |
| Árbol sin límite | 1,000 | 0,740 | 0,761 | 0,760 | 0,761 |
| **Árbol (prof. 5)** | 0,796 | **0,783** | **0,791** | **0,802** | **0,875** |

El árbol de profundidad 5 constituyó la mejor referencia base y obtuvo un recall de 0,844, aunque con 227 falsos positivos. HasSpent concentra más de la mitad de su importancia. KNN presentó mayor precisión (0,799) y menor recall (0,733). Además, 204 observaciones fueron mal clasificadas por los tres modelos, lo que motivó explorar modelos de ensamble.

# 6. Modelos avanzados y optimización

Se desarrollaron dos modelos de ensamble para capturar interacciones entre criosueño, consumos y componentes de cabina. **Random Forest** combina árboles entrenados en muestras y subconjuntos aleatorios para reducir la varianza. **XGBoost** construye árboles secuencialmente para corregir errores y aplica regularización para controlar la complejidad.

## 6.1. Estrategia de ajuste

Se mantuvieron las mismas particiones, métrica y semilla de los modelos base. Los hiperparámetros se seleccionaron por accuracy media en CV, monitorizando también la diferencia entre entrenamiento y CV.

1. **Random Search:** exploración de 40 configuraciones de Random Forest y 50 de XGBoost.
2. **Grid Search:** ajuste fino mediante una rejilla acotada alrededor de las regiones más prometedoras.

Random Forest se optimizó con 300 árboles, profundidad 13, mínimo de 5 muestras por hoja, mínimo de 15 por división y raíz cuadrada del número de variables por división. XGBoost se optimizó con 200 árboles, tasa de aprendizaje 0,035, profundidad 6, peso mínimo de hijo 10, submuestreo 0,9, proporción de columnas 0,6, gamma 1 y regularizaciones L1 y L2 iguales a 1.

## 6.2. Resultados del ajuste

| Modelo | Train | CV (media ± DE) | Val. | AUC |
|:---|---:|---:|---:|---:|
| Árbol base | 0,796 | 0,783 ± 0,008 | 0,791 | 0,875 |
| RF inicial | 1,000 | 0,799 ± 0,005 | 0,805 | 0,892 |
| RF optimizado | 0,866 | 0,806 ± 0,006 | 0,807 | 0,900 |
| XGB inicial | 0,949 | 0,799 ± 0,003 | 0,819 | 0,909 |
| XGB optimizado | 0,843 | **0,812 ± 0,005** | 0,809 | **0,911** |
| XGB + K-Means | 0,843 | 0,807 ± 0,006 | 0,811 | 0,911 |

![Efecto de la optimización en entrenamiento y CV. Fuente: elaboración propia.](../results/figures/04_comparacion_tuning_cv.png){width=90%}

La optimización redujo el sobreajuste de Random Forest de 20,1 a 6,0 puntos porcentuales y el de XGBoost de 15,0 a 3,0 puntos. Aunque XGBoost inicial obtuvo una mayor accuracy en la partición de validación (0,819 frente a 0,809), el optimizado se seleccionó por su mejor CV, ROC-AUC y menor brecha de generalización.

Como experimento adicional se incorporaron distancias a cuatro clústeres K-Means mediante un pipeline que ajusta los centroides en cada fold. La accuracy en CV disminuyó a 0,807, por lo que se descartó esta variante como predictor. La importancia de variables resaltó HasSpent, CryoSleep, planeta, cubierta y consumos a bordo.

# 7. Resultados y evaluación

## 7.1. Comparación global y selección final

Se consolidaron los modelos ajustados empleando las mismas particiones, con accuracy en CV y validación, precisión, recall, F1, ROC-AUC y Brier score (menor es mejor). También se compararon dos combinaciones mediante votación suave.

| Modelo | CV | Val. | Prec. | Rec. | F1 | AUC | Brier |
|:---------------------|------:|------:|------:|------:|------:|------:|------:|
| **XGBoost opt.** | **0,812** | 0,809 | 0,811 | 0,809 | 0,810 | 0,911 | 0,120 |
| Voting XGB + RF | 0,808 | 0,807 | 0,809 | 0,808 | 0,809 | 0,908 | 0,123 |
| Random Forest opt. | 0,806 | 0,807 | 0,811 | 0,805 | 0,808 | 0,900 | 0,129 |
| Voting XGB+RF+RL | 0,803 | 0,803 | 0,798 | 0,816 | 0,807 | 0,902 | 0,128 |
| Árbol (prof. 5) | 0,783 | 0,791 | 0,765 | 0,844 | 0,802 | 0,875 | 0,139 |
| KNN (k = 19) | 0,781 | 0,772 | 0,799 | 0,733 | 0,764 | 0,875 | 0,144 |
| Regresión logística | 0,773 | 0,776 | 0,773 | 0,787 | 0,780 | 0,860 | 0,152 |

*CV: accuracy media en validación cruzada; Val.: accuracy de la partición de validación. Las demás métricas corresponden a validación. RF: Random Forest; XGB: XGBoost; RL: regresión logística.*

XGBoost optimizado fue el modelo elegido: obtuvo la mayor accuracy media en CV (0,812), ROC-AUC de 0,911 y el menor Brier score (0,120) entre los modelos finales comparados. La votación suave no mejoró la CV.

El test exacto de McNemar mostró diferencias frente al árbol (p = 0,022) y frente a regresión logística y KNN (p < 0,001), consideradas de manera individual, sin corrección por comparaciones múltiples. Frente a Random Forest la diferencia no fue significativa (p = 0,830). Por tanto, la selección de XGBoost también se sustenta en la validación cruzada, la discriminación y el control del sobreajuste.

![Curvas ROC, precisión-recall y calibración en validación. Fuente: elaboración propia.](../results/figures/05_curvas_roc_pr_calibracion.png){width=100%}

El análisis del umbral mediante probabilidades *out-of-fold* identificó un valor de 0,49, sin mejora en accuracy de validación respecto a 0,50 (0,809 en ambos casos); se mantuvo el umbral estándar.

## 7.2. Análisis de errores e interpretabilidad

XGBoost optimizado clasificó correctamente 1.407 de 1.739 pasajeros de validación, con 332 errores: 165 falsos positivos y 167 falsos negativos. El 59,0 % de estos errores (196) corresponde a probabilidades de la clase positiva entre 0,35 y 0,65, intervalo próximo al umbral de decisión.

![Matriz de confusión y distribución de probabilidades de aciertos y errores. Fuente: elaboración propia.](../results/figures/05_errores_confusion_y_confianza.png){width=96%}

La tasa de error de los pasajeros despiertos con gasto disminuyó del 21,6 % con el árbol base al 18,2 % con XGBoost. El nuevo modelo también corrigió 25 de los 204 casos mal clasificados por los tres modelos base. Los subgrupos con mayor dificultad fueron los pasajeros de la Tierra (27,3 % de error, frente a 7,3 % en Europa y 11,8 % en Marte), menores de hasta 12 años (31,9 %) y pasajeros despiertos sin gasto (38,2 % sobre 89 casos).

![Tasas de error por criosueño, gasto, origen y edad. Fuente: elaboración propia.](../results/figures/05_analisis_errores_subgrupos.png){width=100%}

El análisis exploratorio mediante K-Means (k = 3) identificó un clúster predominantemente de falsos positivos con gasto nulo (78,2 %) y dos clústeres predominantemente de falsos negativos (72–74 %) con pasajeros despiertos y gastos intermedios. La importancia por permutación destacó los consumos, la ubicación física en la nave y CryoSleep como predictores relevantes. Estos resultados orientan las futuras mejoras en ingeniería de variables.

## 7.3. Predicciones finales para Kaggle

Se reentrenó XGBoost optimizado sobre los 8.693 registros etiquetados y se generó el archivo `results/predictions/submission.csv`. Contiene 4.277 filas, las columnas PassengerId y Transported, identificadores en el orden de la plantilla, sin valores nulos y con predicciones booleanas: 2.188 True (51,16 %) y 2.089 False. El conjunto de prueba no dispone de etiquetas; su resultado en Kaggle no debe confundirse con la accuracy de validación interna.

# 8. Conclusiones y limitaciones

El proyecto avanzó desde una accuracy de referencia del 50,4 % hasta el 78,3 % en CV con el árbol base y el 81,2 % con XGBoost optimizado (80,9 % en validación y ROC-AUC de 0,911). La ingeniería de variables y la optimización de hiperparámetros contribuyeron a mejorar la generalización. Las pruebas de K-Means como predictor, votación suave y ajuste del umbral no ofrecieron mejoras por el criterio de selección utilizado.

El análisis exploratorio y la evaluación coinciden en la importancia del criosueño, los consumos y la ubicación en la nave. Los errores se concentran en determinados perfiles, especialmente menores y pasajeros sin consumo que no estaban en criosueño.

**Limitaciones y mejoras futuras:**

- Los pasajeros de un mismo grupo pueden presentar dependencia. La ingeniería e imputación por grupo se realizaron antes de dividir los datos. Una validación mediante StratifiedGroupKFold y transformaciones ajustadas dentro de cada fold reduciría el riesgo de fuga de información. La exploración descriptiva inicial sobre todo el conjunto etiquetado también limita la independencia estricta del holdout.
- El preprocesamiento estadístico se ajustó antes de la CV interna; convendría integrarlo en un pipeline completo para estimar su rendimiento con mayor rigor y restringir el escalado a predictores continuos.
- Existen posibles mejoras con apellidos, imputación de camarote por grupo y variables específicas para menores o tipos de consumo.
- Se propone evaluar LightGBM y CatBoost bajo el mismo protocolo y comprobar su rendimiento en la competición.

# 9. Distribución del trabajo

| Integrante | Responsabilidad |
|:---|:---|
| Karol Estefan Bernal Rodriguez | Comprensión del problema, EDA, estadística descriptiva, pruebas estadísticas y visualizaciones. Integración inicial del repositorio e informe. |
| Juan David Ramirez Rodriguez | Limpieza, preprocesamiento e ingeniería de variables. |
| David Martínez Sánchez | Regresión logística, KNN y árbol de decisión; evaluación de modelos base. |
| David Sobreviela Sánchez | Random Forest, XGBoost, optimización, comparación final, análisis de errores y generación de predicciones para Kaggle. |

# 10. Referencias y reproducibilidad

- Kaggle. *Spaceship Titanic*. <https://www.kaggle.com/competitions/spaceship-titanic/data>.
- Repositorio del proyecto: <https://github.com/Kbernalr/spaceship-titanic>. Incluye los datos, notebooks 01 a 05, módulos de preprocesamiento, resultados e instrucciones de ejecución en el README.

## Declaración de uso de inteligencia artificial

Se utilizaron herramientas de inteligencia artificial generativa como apoyo en la redacción y revisión del informe y en la sugerencia o ajuste de algunas funciones de código. La validación de los resultados, las decisiones metodológicas, su interpretación y las conclusiones son responsabilidad de cada uno.
