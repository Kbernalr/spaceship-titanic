---
lang: es
documentclass: article
papersize: a4
fontsize: 11pt
geometry: margin=2.5cm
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
La competición *Spaceship Titanic* de Kaggle plantea un problema de clasificación binaria cuyo objetivo es determinar si un pasajero fue transportado a otra dimensión durante un incidente espacial. La información disponible comprende características demográficas, condiciones del viaje y consumos asociados a los servicios de la nave.

El objetivo general es desarrollar y evaluar una solución de aprendizaje supervisado que permita predecir la variable `Transported`. Se establece *Accuracy* como métrica principal, complementada con otras métricas de clasificación. El análisis exploratorio busca identificar patrones, problemas de calidad y asociaciones que orienten las decisiones de preprocesamiento y modelado. Se adopta CRISP-DM como metodología, adaptando su fase final a la entrega académica de resultados.

# 2. Descripción del conjunto de datos

| Conjunto | Registros | Variables |
|:---|---:|---:|
| Entrenamiento | 8.693 | 14 |
| Prueba de Kaggle | 4.277 | 13 |
| Formato de entrega | 4.277 | 2 |

Los conjuntos de entrenamiento y prueba presentan consistencia en su estructura y tipos de datos. La variable objetivo solo está disponible en entrenamiento. Se identifican seis variables numéricas (edad y cinco consumos), cuatro categóricas (planeta de origen, destino, sueño criogénico y condición VIP), tres campos de identificación o descripción (`PassengerId`, `Cabin`, `Name`) y la variable objetivo booleana.

## 2.1. Calidad de los datos

Se identifican valores faltantes en 12 variables, con porcentajes entre 2,06 % y 2,50 %. CryoSleep presenta la mayor proporción de nulos. No se encontraron registros ni identificadores duplicados, ni edades o gastos negativos. Los valores máximos de consumo son elevados, por lo que requieren un análisis específico de valores atípicos.

![Valores faltantes por variable. Fuente: elaboración propia a partir del EDA.](../results/figures/01_valores_faltantes.png){width=74%}

# 3. Análisis exploratorio de datos (EDA)

La exploración estructural, descriptiva y univariada se realizó sobre el conjunto de entrenamiento completo. Antes del análisis bivariado se estableció una partición estratificada 80/20 con semilla 42; los análisis posteriores se realizaron sobre el 80 %. El conjunto de prueba de Kaggle se reservó para las predicciones finales. No se aplicaron imputaciones, escalado ni eliminación de observaciones durante esta fase.

## 3.1. Estadística descriptiva y análisis univariado

La edad presenta una media de 28,83 años, mediana de 27 y ligera asimetría positiva (0,42). Las variables de consumo tienen medianas iguales a cero y elevada asimetría positiva (entre 6,33 y 12,63), siendo ShoppingMall la variable con mayor asimetría y curtosis. Esto refleja una concentración de consumos bajos o nulos y una minoría de gastos elevados.

![Distribución de las variables numéricas. Fuente: elaboración propia.](../results/figures/02_distribuciones_numericas.png){width=96%}

Entre las variables categóricas predominan los pasajeros procedentes de la Tierra, con destino TRAPPIST-1e, sin sueño criogénico y sin condición VIP. La variable objetivo está equilibrada: 4.378 pasajeros transportados (50,36 %) y 4.315 no transportados (49,64 %). No se justifica inicialmente utilizar técnicas de balanceo de clases.

![Distribución de la variable objetivo. Fuente: elaboración propia.](../results/figures/04_variable_objetivo.png){width=49%}

## 3.2. Análisis bivariado

CryoSleep presenta la mayor diferencia en la proporción de pasajeros transportados: 81,86 % frente a 32,78 % entre quienes no estaban en sueño criogénico. También se observan diferencias por planeta de origen (Europa: 66,19 %; Marte: 51,97 %; Tierra: 42,50 %), destino y condición VIP.

![Relación de las variables categóricas con Transported. Fuente: elaboración propia.](../results/figures/05_bivariado_categoricas.png){width=90%}

Los pasajeros no transportados presentan mayores gastos medios en RoomService (399,66 frente a 63,45), Spa (561,87 frente a 58,68) y VRDeck (526,76 frente a 69,76). FoodCourt presenta un mayor gasto medio entre los transportados (531,40 frente a 373,07), mientras que edad y ShoppingMall muestran diferencias menos pronunciadas.

## 3.3. Análisis multivariado

Se utilizó la correlación de Spearman debido a la elevada asimetría y presencia de valores extremos. RoomService y Spa (-0,37) y VRDeck (-0,34) presentan las mayores asociaciones negativas con la variable objetivo entre las variables numéricas. Age presenta una asociación débil (-0,08). Entre los consumos destacan las asociaciones moderadas de FoodCourt con VRDeck (0,51) y Spa (0,49).

![Matriz de correlación de Spearman. Fuente: elaboración propia.](../results/figures/07_spearman.png){width=74%}

## 3.4. Detección de valores atípicos

Mediante el método del rango intercuartílico (IQR), utilizando límites de 1,5 veces el IQR, se identificaron entre 21,05 % y 21,94 % de valores atípicos en las variables de consumo y únicamente 0,90 % en Age. La elevada proporción se relaciona con la concentración de gastos en cero y la asimetría de las distribuciones. Los valores identificados no constituyen necesariamente errores de registro.

![Porcentaje de valores atípicos por variable. Fuente: elaboración propia.](../results/figures/09_porcentaje_outliers.png){width=74%}

## 3.5. Pruebas de hipótesis estadísticas

Se aplicaron las pruebas Chi-cuadrado de independencia y U de Mann-Whitney, complementadas con la V de Cramér y la correlación biserial de rangos, respectivamente. Con un nivel de significancia del 5 % y corrección de Bonferroni para diez comparaciones, se rechazaron las hipótesis nulas en todas las pruebas, bajo sus supuestos estadísticos.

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

CryoSleep destaca entre las variables categóricas, y Spa, RoomService y VRDeck entre las numéricas. Age y VIP presentan efectos muy débiles pese a su significancia. Las pruebas son exploratorias: los pasajeros de un mismo grupo podrían no ser independientes. La significancia estadística no implica causalidad ni garantiza capacidad predictiva.

## 3.6. Conclusiones del EDA y recomendaciones

- Evaluar la imputación de valores faltantes según el tipo de variable, ajustando las transformaciones exclusivamente con los datos de entrenamiento.
- Conservar inicialmente los valores atípicos y evaluar transformaciones logarítmicas o escalado robusto en modelos sensibles a la escala.
- Explorar variables derivadas de gasto total, ausencia de consumo, grupo de viaje y componentes del camarote.
- Considerar CryoSleep, Spa, RoomService y VRDeck como candidatos relevantes, sin descartar variables únicamente por asociaciones débiles.
- No aplicar inicialmente técnicas de balanceo de clases.
- Acordar una validación común y valorar la separación por grupos de viaje para reducir posibles fugas de información. La exploración inicial del conjunto completo es una limitación al interpretar la independencia del holdout.

# 4. Limpieza y preprocesamiento

Siguiendo las recomendaciones del análisis exploratorio, la preparación de los datos se implementó en `src/preprocessing.py` y se documentó en `notebooks/02_preprocesamiento.ipynb`. El objetivo fue resolver los valores faltantes y las inconsistencias detectadas, derivar variables a partir de campos compuestos y generar particiones listas para el modelado sin introducir fuga de datos.

## 4.1. Duplicados, nulos e inconsistencias

No se encontraron filas duplicadas en el conjunto de entrenamiento (`8.693` registros); aun así, se incluyó `drop_duplicates()` de forma preventiva antes de la partición. Sobre el conjunto de prueba de Kaggle (`4.277` registros) no se eliminaron observaciones para mantener intacto el formato de entrega.

Dado que las doce variables predictoras con nulos presentan alrededor de 200 registros faltantes cada una (entre 179 en `Age` y 217 en `CryoSleep`), descartar filas habría implicado una pérdida considerable de datos. Antes de recurrir a imputaciones estadísticas, se aplicaron dos reglas de consistencia propias del problema:

- **Relación entre `CryoSleep` y gastos:** En el conjunto de entrenamiento, el gasto total acumulado de los pasajeros con `CryoSleep = True` es exactamente `0,0`. Con base en esto, los consumos faltantes de quienes estaban en sueño criogénico se imputaron con `0`, y los registros con gasto mayor a cero pero `CryoSleep` nulo se asignaron a `False`.
- **Recuperación de `HomePlanet` por grupo:** El código `PassengerId` (`GGGG_PP`) agrupa a familias o acompañantes que viajan juntos. Cuando `HomePlanet` faltaba, se completó con el planeta registrado por otro integrante del mismo grupo.

## 4.2. Ingeniería y selección de variables

Las columnas `PassengerId`, `Name` y `Cabin` presentan demasiados valores únicos para utilizarse directamente, por lo que se descompusieron en variables más informativas antes de descartar los identificadores originales junto con `GroupId`:

- De `Cabin` (`Deck/Num/Side`) se obtuvieron la cubierta (`Deck`), el número de cabina (`CabinNum`) y el lado de la nave (`Side`). Como se observa en la figura, la proporción de pasajeros transportados varía según la ubicación física: las cubiertas `B` y `C` concentran las tasas más altas, mientras que `E` y `D` quedan por debajo del promedio. Asimismo, el lado de estribor (`S`) presenta una tasa mayor que babor (`P`). La cubierta `T` muestra un intervalo amplio por contar con pocos registros.
- De `PassengerId` se calcularon el tamaño del grupo (`GroupSize`) y una variable binaria para identificar a quienes viajan solos (`IsAlone`).
- A partir de los cinco servicios se crearon el gasto total acumulado (`TotalSpend`) y el indicador binario de consumo (`HasSpent`).

![Tasa de Transported por cubierta (Deck) y lado de la nave (Side). Fuente: elaboración propia.](../results/figures/10_deck_side_transported.png){width=92%}

Tras esta etapa quedaron 17 variables predictoras antes de la codificación categórica.

## 4.3. Partición, codificación y escalado

Para que los datos sean utilizables tanto en modelos lineales o basados en distancias como en modelos de árboles, se ejecutó la siguiente secuencia en `preparar_datos()`:

1. **Transformación logarítmica:** Se aplicó `log(1 + x)` (`np.log1p`) sobre las cinco variables de consumo y `TotalSpend` para reducir su asimetría positiva sin afectar los valores iguales a cero.
2. **Partición estratificada:** Se dividió entrenamiento en 80 % para entrenar y 20 % para validar (`RANDOM_STATE = 42`, estratificado por `Transported`) antes de calcular cualquier parámetro estadístico.
3. **Imputación residual:** Los nulos que no pudieron inferirse por reglas de negocio se completaron con la mediana en variables numéricas y la moda en categóricas, estimadas únicamente sobre entrenamiento.
4. **Codificación categórica:** `CryoSleep` y `VIP` se convirtieron a valores binarios (`0` y `1`). Las variables nominales (`HomePlanet`, `Destination`, `Deck` y `Side`) se codificaron mediante *One-Hot Encoding*, alineando las columnas de validación y prueba con entrenamiento.
5. **Escalado robusto:** Las variables numéricas se escalaron con `RobustScaler` (basado en mediana y rango intercuartílico) para limitar el efecto de los valores extremos en modelos sensibles a la escala.

## 4.4. Resumen de los conjuntos procesados

Los archivos finales se exportaron en `data/processed/` para ser consumidos directamente por las fases de modelado mediante `cargar_datos_procesados()`. No quedaron valores nulos en ninguno de los tres conjuntos y la proporción de la clase positiva se mantuvo equilibrada tras la partición.

| Conjunto | Registros | Variables | Proporción `Transported = 1` | Valores nulos |
|:---|---:|---:|---:|---:|
| `X_train` / `y_train` | 6.954 | 29 | 50,36 % | 0 |
| `X_val` / `y_val` | 1.739 | 29 | 50,37 % | 0 |
| `X_test` | 4.277 | 29 | — | 0 |

# 5. Modelos base

Con los conjuntos generados en el preprocesamiento se entrenaron tres modelos base sencillos e interpretables, que sirven como primera referencia de rendimiento y como punto de comparación para los modelos avanzados. El desarrollo se documentó en `notebooks/03_modelos_baseline.ipynb`.

## 5.1. Modelos seleccionados y estrategia de evaluación

Se eligieron tres enfoques con supuestos distintos: la **regresión logística**, modelo lineal cuyos coeficientes permiten interpretar el efecto de cada variable; **KNN**, que clasifica según los pasajeros más parecidos sin imponer una forma a la frontera de decisión, y el **árbol de decisión**, que capta interacciones mediante reglas interpretables pero tiende a sobreajustar si no se limita su crecimiento.

Todas las decisiones se tomaron con validación cruzada estratificada de 5 particiones sobre el conjunto de entrenamiento (semilla 42); el conjunto de validación se reservó para medir el rendimiento final. Se registró también la *accuracy* de entrenamiento para detectar sobreajuste y se incluyó como referencia mínima un clasificador que siempre predice la clase mayoritaria (0,504). La optimización de hiperparámetros corresponde a los modelos avanzados; en los modelos base solo se ajustó, mediante curvas de validación, el hiperparámetro que controla la complejidad: el número de vecinos en KNN y la profundidad máxima en el árbol. La regresión logística se entrenó con los valores por defecto (regularización L2, C = 1).

## 5.2. Resultados por modelo

**Regresión logística.** Obtuvo 0,773 en validación cruzada y 0,776 en validación, con una *accuracy* de entrenamiento casi idéntica (0,775), por lo que no se observa sobreajuste. Sus coeficientes confirman lo observado en el EDA: el sueño criogénico, proceder de Europa y las cubiertas B y C aumentan la probabilidad de ser transportado, mientras que el gasto en Spa, VRDeck y RoomService y proceder de la Tierra la reducen.

**KNN.** Con *k* = 5 el modelo sobreajusta (0,836 en entrenamiento frente a 0,757 en validación cruzada). La curva de validación alcanza su máximo con *k* = 19 (0,781), con un tramo casi plano entre *k* = 15 y *k* = 35; con este valor la diferencia entre entrenamiento y validación cruzada baja a 2 puntos y el ROC-AUC en validación sube de 0,850 a 0,874.

**Árbol de decisión.** Sin restricciones alcanzó 29 niveles y 1.219 hojas, con un 99,97 % de acierto en entrenamiento pero solo un 74,0 % en validación cruzada, el caso de sobreajuste más claro del estudio. Como muestra la figura, hasta una profundidad de 5 ambas *accuracies* crecen juntas y a partir de ahí la de validación cruzada disminuye. Con profundidad 5 se obtuvo la mejor *accuracy* de validación cruzada (0,783). Sus primeros niveles resumen bien el problema: entre los pasajeros sin gasto a bordo fue transportado el 78,5 % (92,8 % si además no procedían de la Tierra), frente al 29,7 % de los que sí gastaron; `HasSpent` concentra más de la mitad de la importancia del árbol.

![Accuracy de entrenamiento y de validación cruzada según la profundidad del árbol. Fuente: elaboración propia.](../results/figures/03_curva_arbol_profundidad.png){width=62%}

## 5.3. Comparación de los modelos base

| Modelo | Acc. train | Acc. CV | Acc. val. | F1 val. | AUC val. |
|:------------------------------|--------:|--------:|--------:|--------:|--------:|
| Clase mayoritaria (referencia) | 0,504 | 0,504 | 0,504 | 0,670 | 0,500 |
| Regresión logística | 0,775 | 0,773 | 0,776 | 0,780 | 0,860 |
| KNN (*k* = 5) | 0,836 | 0,757 | 0,777 | 0,773 | 0,850 |
| KNN (*k* = 19) | 0,801 | 0,781 | 0,772 | 0,764 | 0,874 |
| Árbol (sin límite) | 1,000 | 0,740 | 0,761 | 0,760 | 0,761 |
| **Árbol (profundidad 5)** | 0,796 | **0,783** | **0,791** | **0,802** | **0,875** |

Los tres modelos ajustados quedan muy próximos (entre 0,773 y 0,783 en validación cruzada) y superan ampliamente a la referencia. El árbol con profundidad 5 es el mejor modelo base y el que más transportados detecta (*recall* de 0,844), a costa de más falsos positivos (227); KNN es el más conservador (precisión de 0,799 y *recall* de 0,733), y la regresión logística reparte los errores de forma más equilibrada (202 falsos positivos y 187 falsos negativos). Además, 204 pasajeros de validación son mal clasificados por los tres modelos a la vez, mientras que el resto de errores no coincide, lo que sugiere que los métodos de ensamble pueden aportar mejoras. Por grupos, los pasajeros despiertos con gasto a bordo concentran la mayoría de los errores de la regresión logística (23,4 % de error, frente al 18,8 % de los pasajeros en sueño criogénico).

Las diferencias de 1 a 2 puntos entre modelos son pequeñas frente a la variabilidad de un único conjunto de validación, por lo que las conclusiones se apoyan sobre todo en la validación cruzada. Controlar la complejidad resultó imprescindible, y el árbol con profundidad 5 (0,783 en validación cruzada) constituye el listón que deben superar los modelos avanzados para justificar su mayor complejidad.

# 6. Modelos avanzados y optimización

Tomando como referencia el rendimiento de los modelos base (Árbol de Decisión con profundidad máxima 5: 0,783 en validación cruzada, 0,791 en validación y 0,875 de ROC-AUC), en esta fase se desarrollaron y optimizaron dos modelos de ensamble basados en árboles en `notebooks/04_modelos_optimizados.ipynb`. El paso de un árbol individual a bosques de árboles responde directamente a lo observado en la fase anterior: mientras un árbol sin restricciones tiende a memorizar el conjunto de entrenamiento, combinar múltiples árboles permite capturar interacciones no lineales entre criosueño, consumos y ubicación de cabina con mejor capacidad de generalización.

Se seleccionaron dos enfoques complementarios:

- **Random Forest (bagging con selección aleatoria de variables):** entrena múltiples árboles independientes en paralelo sobre muestras *bootstrap*, considerando solo un subconjunto aleatorio de variables en cada división. Al promediar sus predicciones, reduce de forma efectiva la varianza y el sobreajuste característico de un árbol individual.
- **XGBoost (Gradient Boosted Trees):** construye los árboles de forma secuencial, de modo que cada nuevo árbol intenta corregir los errores residuales acumulados por los anteriores para reducir el sesgo. Incorpora además regularización explícita (`gamma`, L1 y L2) y muestreo aleatorio de observaciones y columnas para controlar la complejidad.

Ambos modelos se entrenaron sobre exactamente los mismos conjuntos generados en el preprocesamiento (6.954 observaciones de entrenamiento y 1.739 de validación, con 29 variables), asegurando una comparación homogénea con los modelos base.

## 6.1. Validación y estrategia de ajuste de hiperparámetros

Se mantuvo el mismo protocolo de evaluación común: **validación cruzada estratificada de 5 particiones sobre entrenamiento** (semilla 42) tomando *accuracy* como métrica principal. Dado que los hiperparámetros regulan la complejidad del modelo y el equilibrio entre sesgo y varianza, todas las decisiones de búsqueda se basaron únicamente en la validación cruzada, reservando el conjunto de validación para la evaluación final sin introducir fuga de información. Asimismo, se registró la accuracy en entrenamiento junto a la de CV para controlar en todo momento la brecha de sobreajuste.

Para evitar el crecimiento combinatorio de una búsqueda exhaustiva desde el inicio, la optimización se estructuró en dos etapas:

1. **Exploración amplia con Random Search:** se evaluaron 40 configuraciones aleatorias en Random Forest (número de árboles, profundidad máxima, muestras mínimas por división y hoja, y proporción de variables por corte) y 50 en XGBoost (número de árboles, tasa de aprendizaje, profundidad, `min_child_weight`, `subsample`, `colsample_bytree`, `gamma`, L1 y L2).
2. **Ajuste fino con Grid Search:** se definió una rejilla acotada alrededor de la mejor región identificada en la primera etapa para afinar el equilibrio entre ajuste y generalización.

De forma previa en Random Forest se trazaron curvas de complejidad para `max_depth` y `n_estimators` (disponibles en `notebooks/04_modelos_optimizados.ipynb`), comprobando que la accuracy en CV se estabiliza entre profundidades de 10 y 15 y a partir de 200-300 árboles, mientras que seguir aumentando la profundidad solo incrementa el rendimiento en entrenamiento hasta alcanzar el 100 %.

## 6.2. Resultados de Random Forest, XGBoost y prueba con K-Means

Con sus valores por defecto, tanto Random Forest (0,799 en CV) como XGBoost (0,799 en CV) superan ya al mejor modelo base, pero presentan un sobreajuste elevado: Random Forest alcanza un 99,97 % en entrenamiento (20,1 puntos de diferencia frente a CV) y XGBoost llega al 94,89 % (15,0 puntos de brecha).

Tras la optimización en dos etapas, ambos modelos mejoran tanto en capacidad predictiva como en estabilidad:

- **Random Forest optimizado** (`300` árboles, `max_depth = 13`, `min_samples_leaf = 5`, `min_samples_split = 15`, `max_features = sqrt`) eleva la accuracy en CV hasta **0,806 ± 0,006** (+2,4 puntos respecto al árbol base), alcanza **0,807** en validación con un ROC-AUC de **0,900** y reduce la diferencia entre entrenamiento y CV de 20,1 a **6,0 puntos**.
- **XGBoost optimizado** (`200` árboles, `learning_rate = 0,035`, `max_depth = 6`, `min_child_weight = 10`, `subsample = 0,9`, `colsample_bytree = 0,6`, `gamma = 1,0`, L1 y L2 en `1,0`) obtiene la mayor accuracy en CV de todo el estudio (**0,812 ± 0,005**) y el mayor ROC-AUC en validación (**0,911**), recortando la brecha entre entrenamiento y CV de 15,0 a solo **3,0 puntos**.

En la partición única de validación, XGBoost sin ajustar obtuvo 0,819 frente a 0,809 del modelo optimizado (unos 18 pasajeros de diferencia). Al tratarse de un único subconjunto de 1.739 observaciones sujeto a variabilidad muestral, y dado que el modelo optimizado ofrece una ventaja clara en CV (+1,3 puntos), mejor ROC-AUC y cinco veces menos sobreajuste, se mantiene el criterio metodológico de seleccionar la configuración óptima mediante validación cruzada.

| Modelo | Train | CV (5-fold) | Val. | Prec. | Rec. | F1 | AUC |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Árbol base (`depth = 5`, ref.) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | 0,844 | 0,802 | 0,875 |
| Random Forest (base) | 1,000 | 0,799 ± 0,005 | 0,805 | 0,837 | 0,761 | 0,797 | 0,892 |
| **Random Forest (opt.)** | 0,866 | **0,806 ± 0,006** | **0,807** | **0,811** | 0,805 | 0,808 | 0,900 |
| XGBoost (base) | 0,949 | 0,799 ± 0,003 | 0,819 | 0,824 | 0,815 | 0,820 | 0,909 |
| **XGBoost (opt.)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | **0,809** | **0,810** | **0,911** |
| XGBoost + K-Means (`k = 4`) | 0,843 | 0,807 ± 0,006 | 0,811 | 0,813 | 0,811 | 0,812 | 0,911 |

![Efecto del ajuste de hiperparámetros en entrenamiento y CV frente al listón base. Fuente: elaboración propia.](../results/figures/04_comparacion_tuning_cv.png){width=82%}

Como experimento adicional de combinación entre aprendizaje supervisado y no supervisado, se evaluó incorporar como variables las distancias de cada pasajero a cuatro clústeres de comportamiento de consumo obtenidos mediante **K-Means** sobre `CryoSleep`, los cinco servicios y `TotalSpend`. Para evitar cualquier fuga de datos, el clustering se encapsuló dentro de un `Pipeline` que ajusta los centroides exclusivamente con el entrenamiento de cada *fold*. La accuracy en CV descendió ligeramente (0,807 frente a 0,812), resultado coherente con el funcionamiento de los árboles de gradiente, que ya particionan de forma no lineal las combinaciones de consumo. En consecuencia, se descartó añadir estas distancias al modelo predictivo y se reservó K-Means para caracterizar perfiles de error en la fase de evaluación.

En relación con la importancia de variables, **Random Forest** distribuye el peso de forma relativamente homogénea entre `TotalSpend`, `HasSpent`, `Spa`, `FoodCourt`, `VRDeck`, `CryoSleep`, `RoomService`, `CabinNum` y `ShoppingMall`. Por su parte, **XGBoost** (medido por ganancia relativa) concentra los cortes principales en `HasSpent` y `CryoSleep`, apoyándose posteriormente en el planeta de origen (`HomePlanet_Earth`, `HomePlanet_Europa`), las cubiertas (`Deck_G`, `Deck_E`) y los consumos específicos para refinar la clasificación.

![Top 12 variables más relevantes en Random Forest y XGBoost optimizados. Fuente: elaboración propia.](../results/figures/04_importancia_variables_ensambles.png){width=92%}

# 7. Resultados y evaluación

## 7.1. Comparación global de modelos y selección final

En `notebooks/05_evaluacion_final.ipynb` se consolidaron todos los modelos ajustados del proyecto bajo la misma validación cruzada estratificada (5 particiones, semilla 42) y el mismo conjunto de validación. Dado que la calidad de un clasificador no puede juzgarse con una métrica aislada, se evaluaron conjuntamente accuracy en CV y validación, precisión, recall, F1, ROC-AUC, calibración probabilística (*Brier score*) y diferencia entre entrenamiento y CV. Adicionalmente, se evaluaron dos ensambles mediante **votación suave (Soft Voting)** combinando las probabilidades de XGBoost con Random Forest y con Regresión Logística para comprobar si la combinación de familias distintas aportaba mejoras adicionales.

| Modelo | Train | CV (5-fold) | Val. | Prec. | Rec. | F1 | AUC | Brier |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| **XGBoost (opt.)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | 0,809 | **0,810** | **0,911** | **0,120** |
| Voting (XGB + RF) | 0,857 | 0,808 ± 0,004 | 0,807 | 0,809 | 0,808 | 0,809 | 0,908 | 0,123 |
| Random Forest (opt.) | 0,866 | 0,806 ± 0,006 | 0,807 | 0,811 | 0,805 | 0,808 | 0,900 | 0,129 |
| Voting (XGB+RF+RL) | 0,833 | 0,803 ± 0,007 | 0,803 | 0,798 | 0,816 | 0,807 | 0,902 | 0,128 |
| Árbol (`depth = 5`) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | **0,844** | 0,802 | 0,875 | 0,139 |
| KNN (`k = 19`) | 0,801 | 0,781 ± 0,007 | 0,772 | 0,799 | 0,733 | 0,764 | 0,875 | 0,144 |
| Regresión Logística | 0,775 | 0,773 ± 0,006 | 0,776 | 0,773 | 0,787 | 0,780 | 0,860 | 0,152 |

![Comparación final de modelos en validación cruzada y conjunto de validación. Fuente: elaboración propia.](../results/figures/05_comparacion_final_modelos.png){width=82%}

Con base en estos resultados, el modelo seleccionado es **XGBoost (optimizado)**. Ocupa el primer puesto en accuracy en CV (0,812), accuracy en validación (0,809), F1 (0,810), ROC-AUC (0,911) y calibración (*Brier score* de 0,120), manteniendo la mitad de sobreajuste que Random Forest (3,0 frente a 6,0 puntos). Los dos ensambles de *Soft Voting* quedan ligeramente por debajo (0,808 y 0,803 en CV), ya que promediar probabilidades con modelos menos discriminativos diluye parte de la señal y añade complejidad sin ganancia real.

Para verificar si la diferencia en validación es estadísticamente significativa se aplicó el **test exacto de McNemar**. XGBoost optimizado supera de forma significativa a los tres modelos base: frente al Árbol de profundidad 5 acierta 108 casos que el árbol falla frente a 76 en sentido inverso (`p = 0,022`), y frente a Regresión Logística y KNN la ventaja resulta aún más marcada (`p < 0,001`). Respecto a Random Forest optimizado la diferencia en la partición de validación no alcanza significación individual (`p = 0,830`), pero XGBoost es consistentemente superior en CV, ROC-AUC, calibración y control del sobreajuste.

![Curvas ROC, Precision-Recall y de calibración en validación. Fuente: elaboración propia.](../results/figures/05_curvas_roc_pr_calibracion.png){width=94%}

Las curvas ROC, Precision-Recall y de calibración confirman que las probabilidades estimadas por XGBoost se ajustan con fidelidad a las frecuencias reales. Se comprobó además si desplazar el umbral de decisión respecto a `0,50` mediante probabilidades *out-of-fold* en entrenamiento aportaba alguna mejora. El umbral óptimo en CV resultó ser `0,490` con una diferencia marginal (+0,001) que no se trasladó a validación (0,809 en ambos casos), por lo que se decidió mantener el umbral estándar `0,50`.

## 7.2. Análisis de errores e interpretabilidad

En el conjunto de validación (1.739 pasajeros), XGBoost optimizado clasifica correctamente **1.407** observaciones y comete **332** errores, repartidos de manera casi simétrica entre **165 falsos positivos** y **167 falsos negativos**, corrigiendo el sesgo hacia falsos positivos observado en el árbol base (227). Además, el **59,0 % de los errores** (196 de 332) se sitúa en la franja de mayor incertidumbre, con probabilidades predichas entre `0,35` y `0,65` (confianza media de 0,286 en los fallos frente a 0,669 en los aciertos). Esto indica que la mayoría de equivocaciones ocurren en casos fronterizos y que el límite actual reside principalmente en la información disponible en las variables.

![Matriz de confusión y distribución de probabilidades predichas en aciertos y errores. Fuente: elaboración propia.](../results/figures/05_errores_confusion_y_confianza.png){width=90%}

Al segmentar los errores por subgrupos se identifican patrones claros:

- **Reducción del error en el grupo mayoritario:** en los pasajeros despiertos con algún gasto a bordo (1.033 casos), el error desciende del **21,6 %** del árbol base al **18,2 %**. Asimismo, de los **204 pasajeros** que fallaban simultáneamente los tres modelos base, XGBoost logra clasificar correctamente **25 (12,3 %)**.
- **Concentración de errores en la Tierra y en menores de 12 años:** mientras en **Europa** la tasa de error es del **7,3 %** y en **Marte** del **11,8 %**, en los pasajeros procedentes de la **Tierra** asciende al **27,3 %**. Por tramos de edad, los **niños de 12 años o menos** presentan un **31,9 % de error**, frente al 18-19 % de los adultos y el 6,8 % de los mayores de 60. Este comportamiento explica también que el grupo *despiertos sin gasto* conserve la mayor tasa de error (38,2 % sobre 89 casos): los menores no registran gastos a bordo y comparten gasto cero con los pasajeros en criosueño.
- **Perfiles de error con K-Means e importancia por permutación:** al agrupar los 332 errores con **K-Means (`k = 3`)** emergen dos perfiles bien diferenciados: un clúster dominado por **falsos positivos (78,2 %)** con gasto nulo (criosueño o menores), y dos clústeres donde predominan los **falsos negativos (72-74 %)** de pasajeros despiertos con gasto mediano cercano a 870-900 unidades. Por último, la importancia por permutación sobre validación (disponible en `notebooks/05_evaluacion_final.ipynb`) confirma que la capacidad predictiva fuera de entrenamiento depende principalmente del desglose del consumo (`FoodCourt`, `VRDeck`, `Spa`, `ShoppingMall`), la localización en la nave (`CabinNum`, `Side_P`, `Deck_C`) y `CryoSleep`.

![Tasas de error de XGBoost optimizado por criosueño y gasto, planeta de origen y tramo de edad. Fuente: elaboración propia.](../results/figures/05_analisis_errores_subgrupos.png){width=94%}

## 7.3. Predicciones finales para Kaggle

Una vez seleccionado el modelo ganador sin utilizar el conjunto de validación para la toma de decisiones, se reentrenó **XGBoost (optimizado)** con sus hiperparámetros definitivos sobre el **100 % de los datos etiquetados** (`X_train + X_val`, 8.693 observaciones) antes de generar `results/predictions/submission.csv`. El archivo superó todas las comprobaciones de integridad frente a `sample_submission.csv`: **4.277 filas**, columnas `PassengerId` y `Transported`, mismo orden de identificadores, ausencia total de valores nulos y formato booleano `True`/`False`, con una proporción predicha del **51,32 % de `True`** (2.195), coherente con el 50,36 % observado en el conjunto de entrenamiento.

# 8. Conclusiones y limitaciones

## 8.1. Qué ha funcionado y qué no

Aplicar CRISP-DM con una partición común, semilla fija y control estricto frente a fugas de datos permitió progresar de forma ordenada desde el 50,4 % de la referencia trivial hasta el 78,3 % en CV con el mejor modelo base y el **81,2 % en CV (ROC-AUC de 0,911)** con XGBoost optimizado. La ingeniería de variables sobre `Cabin`, `PassengerId` y consumos, la transformación logarítmica de gastos y la optimización en dos etapas (*Random Search* + *Grid Search*) produjeron mejoras consistentes y reproducibles, reduciendo notablemente el sobreajuste.

Por el contrario, tres pruebas adicionales no aportaron mejora y se descartaron con base en validación cruzada: añadir distancias a clústeres de K-Means como variables predictoras (0,807 en CV), combinar modelos mediante *Soft Voting* (0,808 y 0,803) y ajustar el umbral fuera de `0,50`. Validar y descartar estas alternativas evitó introducir complejidad innecesaria sin beneficio en generalización.

## 8.2. Limitaciones del enfoque y posibles mejoras

A partir de la revisión del proceso completo y del análisis de errores se proponen cuatro líneas de mejora para iteraciones futuras:

1. **Separación por grupos en la validación:** tal como se señaló en el EDA (sección 3.6), los pasajeros que comparten `GroupId` viajan juntos y pueden presentar dependencia. En esta entrega se utilizó una partición estratificada aleatoria y se imputó `HomePlanet` por grupo antes de la división; como mejora, convendría emplear `StratifiedGroupKFold` por `GroupId` e integrar las imputaciones por grupo dentro de cada *fold*.
2. **Información todavía sin explotar en `Name`, `Cabin` y edad:** descartar `Name` impide extraer apellidos para identificar grupos familiares, y tampoco se aprovechó el grupo de viaje para imputar `Deck` y `Side` cuando faltan. Asimismo, el análisis de errores sugiere crear una variable indicadora para menores (`Age <= 12`) y diferenciar los servicios de ocio (`Spa`, `VRDeck`, `RoomService`) frente a `FoodCourt` y `ShoppingMall`.
3. **Escalado aplicado a columnas binarias:** el `RobustScaler` del preprocesamiento se aplicó también sobre `HasSpent` e `IsAlone`. Aunque a los modelos de árboles no les perjudica por ser invariantes a transformaciones monótonas, resultaría más limpio restringir el escalado únicamente a variables continuas mediante un `ColumnTransformer`.
4. **Evaluación de otras familias de gradient boosting:** una vez incorporadas las mejoras de ingeniería de variables, sería recomendable comparar XGBoost con **LightGBM** y **CatBoost**, especialmente competitivos en problemas tabulares con variables categóricas.

# 9. Referencias y reproducibilidad

- Kaggle. *Spaceship Titanic*. <https://www.kaggle.com/competitions/spaceship-titanic/data>.
- Repositorio del proyecto: <https://github.com/Kbernalr/spaceship-titanic>.
- Notebook de análisis exploratorio: [01_eda.ipynb](../notebooks/01_eda.ipynb).
- Notebook de preprocesamiento e ingeniería de variables: [02_preprocesamiento.ipynb](../notebooks/02_preprocesamiento.ipynb).
- Notebook de modelos base: [03_modelos_baseline.ipynb](../notebooks/03_modelos_baseline.ipynb).
- Notebook de modelos avanzados y optimización: [04_modelos_optimizados.ipynb](../notebooks/04_modelos_optimizados.ipynb).
- Notebook de evaluación final y predicciones: [05_evaluacion_final.ipynb](../notebooks/05_evaluacion_final.ipynb).
