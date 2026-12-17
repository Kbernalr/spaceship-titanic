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


# 5. Modelos base


# 6. Modelos avanzados y optimización

Partiendo del listón fijado por los modelos base (Árbol de Decisión con profundidad máxima 5: accuracy de 0,783 en validación cruzada, 0,791 en validación y 0,875 de ROC-AUC), en esta fase trabajamos con dos modelos de ensamble basados en árboles para captar mejor las interacciones no lineales entre criosueño, consumos y ubicación de cabina sin caer en el sobreajuste de un árbol sin límite:

- **Random Forest (bagging con selección aleatoria de variables):** entrena muchos árboles independientes en paralelo sobre muestras *bootstrap* y elige solo un subconjunto de variables en cada corte, reduciendo la varianza respecto a un árbol individual.
- **XGBoost (Gradient Boosted Trees):** construye los árboles de forma secuencial para corregir los errores residuales de los anteriores e incorpora regularización (`gamma`, L1 y L2) y muestreo aleatorio de filas y columnas.

## 6.1. Estrategia de validación y optimización de hiperparámetros

Mantuvimos exactamente el mismo esquema de evaluación que en los modelos base: **validación cruzada estratificada de 5 particiones sobre entrenamiento** (6.954 registros, semilla 42) con *accuracy* como métrica principal. Todas las decisiones de búsqueda se tomaron únicamente con la validación cruzada, dejando el conjunto de validación (1.739 registros) reservado para la medición final. Además, registramos siempre la accuracy de entrenamiento frente a la de CV para controlar la brecha de sobreajuste.

Para evitar la explosión combinatoria de una rejilla completa desde el inicio, aplicamos una búsqueda en dos pasos: primero **Random Search** (40 combinaciones aleatorias en Random Forest y 50 en XGBoost) para localizar la mejor zona de hiperparámetros, y después **Grid Search** acotado alrededor de esa región para afinar el equilibrio entre sesgo y varianza. En Random Forest trazamos antes curvas de complejidad de `max_depth` y `n_estimators` (disponibles en el notebook `04_modelos_optimizados.ipynb`), comprobando que la accuracy en CV se estabiliza entre profundidades de 10 y 15 y a partir de 200-300 árboles.

## 6.2. Resultados de Random Forest, XGBoost y prueba con K-Means

Con valores por defecto, tanto Random Forest (0,799 en CV) como XGBoost (0,799 en CV) superan ya al árbol base, pero con un sobreajuste muy marcado: 20,1 puntos de diferencia entre entrenamiento y CV en Random Forest (99,97 % en train) y 15,0 puntos en XGBoost (94,89 % en train).

Tras la optimización en dos pasos, **Random Forest** (`300` árboles, `max_depth = 13`, `min_samples_leaf = 5`, `min_samples_split = 15`, `max_features = sqrt`) sube a **0,806 ± 0,006 en CV** (0,807 en validación, ROC-AUC de 0,900) y recorta la brecha de sobreajuste a **6,0 puntos**. Por su parte, **XGBoost optimizado** (`200` árboles, `learning_rate = 0,035`, `max_depth = 6`, `min_child_weight = 10`, `subsample = 0,9`, `colsample_bytree = 0,6`, `gamma = 1,0`, L1 y L2 en `1,0`) alcanza la mejor accuracy en CV de todo el proyecto (**0,812 ± 0,005**) y el mayor ROC-AUC en validación (**0,911**), bajando la brecha entre entrenamiento y CV a solo **3,0 puntos**.

En la partición única de validación, XGBoost base obtuvo 0,819 frente a 0,809 del optimizado (unos 18 pasajeros de diferencia, dentro de la variabilidad normal de un único holdout de 1.739 casos). Igual que en los modelos base, mantenemos el criterio tomado por validación cruzada, donde el modelo optimizado gana claramente (+1,3 puntos), mejora el ROC-AUC y reduce cinco veces el sobreajuste.

| Modelo | Train | CV (5-fold) | Val. | Prec. | Rec. | F1 | AUC |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Árbol base (`depth = 5`, ref.) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | 0,844 | 0,802 | 0,875 |
| Random Forest (base) | 1,000 | 0,799 ± 0,005 | 0,805 | 0,837 | 0,761 | 0,797 | 0,892 |
| **Random Forest (opt.)** | 0,866 | **0,806 ± 0,006** | **0,807** | **0,811** | 0,805 | 0,808 | 0,900 |
| XGBoost (base) | 0,949 | 0,799 ± 0,003 | 0,819 | 0,824 | 0,815 | 0,820 | 0,909 |
| **XGBoost (opt.)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | **0,809** | **0,810** | **0,911** |
| XGBoost + K-Means (`k = 4`) | 0,843 | 0,807 ± 0,006 | 0,811 | 0,813 | 0,811 | 0,812 | 0,911 |

![Efecto del ajuste de hiperparámetros en entrenamiento y CV frente al listón base. Fuente: elaboración propia.](../results/figures/04_comparacion_tuning_cv.png){width=86%}

Como prueba complementaria de aprendizaje no supervisado combinado con modelos supervisados, probamos añadir distancias a cuatro clústeres de consumo calculados con **K-Means** sobre `CryoSleep`, los cinco gastos parciales y `TotalSpend`, encapsulado dentro de un `Pipeline` para ajustar los centroides solo en cada *fold* de entrenamiento sin fuga de datos. Como la accuracy en CV bajó ligeramente (0,807 frente a 0,812), descartamos esas variables en el modelo predictivo (los árboles de gradiente ya segmentan de forma no lineal los consumos) y reservamos K-Means para perfilar los errores en la evaluación final.

En cuanto a importancia de variables, Random Forest reparte el peso entre `TotalSpend`, `HasSpent`, `Spa`, `FoodCourt`, `VRDeck`, `CryoSleep`, `RoomService`, `CabinNum` y `ShoppingMall`. En XGBoost (por ganancia relativa) siguen mandando `HasSpent` y `CryoSleep` en los cortes principales, apoyándose después en el planeta de origen (`HomePlanet_Earth`, `HomePlanet_Europa`), las cubiertas (`Deck_G`, `Deck_E`) y los consumos por servicio.

![Top 12 variables más relevantes en Random Forest y XGBoost optimizados. Fuente: elaboración propia.](../results/figures/04_importancia_variables_ensambles.png){width=96%}

# 7. Resultados y evaluación

## 7.1. Comparación global de modelos y selección final

Reunimos todos los modelos ajustados del proyecto bajo la misma validación cruzada (5 particiones, semilla 42) y el mismo conjunto de validación, añadiendo además dos pruebas de **votación suave (*Soft Voting*)** para comprobar si promediar probabilidades de varios modelos aportaba alguna mejora adicional.

| Modelo | Train | CV (5-fold) | Val. | Prec. | Rec. | F1 | AUC | Brier |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| **XGBoost (opt.)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | 0,809 | **0,810** | **0,911** | **0,120** |
| Voting (XGB + RF) | 0,857 | 0,808 ± 0,004 | 0,807 | 0,809 | 0,808 | 0,809 | 0,908 | 0,123 |
| Random Forest (opt.) | 0,866 | 0,806 ± 0,006 | 0,807 | 0,811 | 0,805 | 0,808 | 0,900 | 0,129 |
| Voting (XGB+RF+RL) | 0,833 | 0,803 ± 0,007 | 0,803 | 0,798 | 0,816 | 0,807 | 0,902 | 0,128 |
| Árbol (`depth = 5`) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | **0,844** | 0,802 | 0,875 | 0,139 |
| KNN (`k = 19`) | 0,801 | 0,781 ± 0,007 | 0,772 | 0,799 | 0,733 | 0,764 | 0,875 | 0,144 |
| Regresión Logística | 0,775 | 0,773 ± 0,006 | 0,776 | 0,773 | 0,787 | 0,780 | 0,860 | 0,152 |

![Comparación final de modelos en validación cruzada y conjunto de validación. Fuente: elaboración propia.](../results/figures/05_comparacion_final_modelos.png){width=86%}

El modelo ganador es **XGBoost (optimizado)**. Ocupa el primer puesto en accuracy de CV (0,812), accuracy de validación (0,809), F1 (0,810), ROC-AUC (0,911) y calibración probabilística (menor *Brier score*, 0,120), con la mitad de sobreajuste que Random Forest (3,0 frente a 6,0 puntos). Los ensambles de *Soft Voting* quedan ligeramente por debajo (0,808 y 0,803 en CV), por lo que no merece la pena añadir ese nivel extra de complejidad.

El **test exacto de McNemar** sobre validación confirma que la mejora de XGBoost optimizado frente a los modelos base es estadísticamente significativa: frente al Árbol de profundidad 5 acierta 108 casos donde el árbol falla frente a 76 al revés (`p = 0,022`), y frente a Regresión Logística y KNN la diferencia es aún mayor (`p < 0,001`). Frente a Random Forest optimizado la diferencia en validación no llega a ser significativa (`p = 0,830`), pero XGBoost gana de forma consistente en CV, ROC-AUC, calibración y control del sobreajuste.

![Curvas ROC, Precision-Recall y de calibración en validación. Fuente: elaboración propia.](../results/figures/05_curvas_roc_pr_calibracion.png){width=96%}

Las curvas de calibración muestran que las probabilidades de XGBoost siguen bien la diagonal ideal. Al comprobar si mover el umbral de decisión respecto a `0,50` ayudaba (usando probabilidades *out-of-fold* en entrenamiento para no tocar validación), el umbral óptimo salía en `0,490` con una ganancia mínima (+0,001) que no se trasladó a validación (0,809 en ambos casos), por lo que se mantiene el umbral estándar `0,50`.

## 7.2. Análisis de errores e interpretabilidad

En validación (1.739 pasajeros), XGBoost optimizado acierta **1.407** casos y falla **332**, con un reparto prácticamente simétrico entre **165 falsos positivos** y **167 falsos negativos** (corrigiendo el exceso de falsos positivos del árbol base, que cometía 227). El análisis detallado por grupos muestra cuatro hallazgos principales:

- **Mejora en el grupo mayoritario:** en los pasajeros despiertos que han gastado a bordo (1.033 casos), el error baja del **21,6 %** del árbol base al **18,2 %**. Además, de los **204 pasajeros** que fallaban los tres modelos base a la vez, XGBoost rescata **25 (12,3 %)**.
- **Concentración de fallos en Tierra y menores:** mientras que el error en **Europa** es del **7,3 %** y en **Marte** del **11,8 %**, en la **Tierra** sube al **27,3 %**. Por edad, los **niños de 12 años o menos** presentan un **31,9 % de error** (frente al 18-19 % en adultos y el 6,8 % en mayores de 60). Esto explica por qué el grupo *despiertos sin gasto* sigue siendo el más difícil (38,2 % de error en 89 casos): los menores no registran gastos a bordo y comparten gasto cero con los pasajeros en criosueño.
- **Errores en zona de incertidumbre:** el **59,0 % de los errores** (196 de 332) tiene una probabilidad predicha entre `0,35` y `0,65` (confianza media de 0,286 en errores frente a 0,669 en aciertos), lo que indica que el techo actual está más en la información disponible que en el algoritmo.
- **Perfiles de error con K-Means e importancia por permutación:** al agrupar los 332 errores con **K-Means (`k = 3`)**, un clúster reúne sobre todo **falsos positivos (78,2 %)** con gasto cero (criosueño o menores), mientras que los otros dos agrupan sobre todo **falsos negativos (72-74 %)** de pasajeros despiertos con gasto mediano alrededor de 870-900 unidades. La importancia por permutación en validación (en el notebook `05_evaluacion_final.ipynb`) confirma que el acierto fuera de muestra se apoya principalmente en los gastos por servicio (`FoodCourt`, `VRDeck`, `Spa`, `ShoppingMall`), la cabina (`CabinNum`, `Side_P`, `Deck_C`) y `CryoSleep`.

![Tasas de error de XGBoost optimizado por criosueño y gasto, planeta de origen y tramo de edad. Fuente: elaboración propia.](../results/figures/05_analisis_errores_subgrupos.png){width=96%}

## 7.3. Predicciones finales para Kaggle

Una vez seleccionado el modelo ganador sin usar validación para decidir nada, reentrenamos **XGBoost (optimizado)** con sus hiperparámetros finales sobre el **100 % de los datos etiquetados** (`X_train + X_val`, 8.693 registros) y generamos `results/predictions/submission.csv`. El archivo pasó todas las verificaciones frente a `sample_submission.csv`: **4.277 filas**, columnas `PassengerId` y `Transported`, mismo orden de identificadores, cero nulos y valores booleanos `True`/`False`, con un **51,32 % de `True`** (2.195) muy coherente con el 50,36 % observado en entrenamiento.

# 8. Conclusiones y limitaciones

## 8.1. Qué ha funcionado y qué no

Seguir el flujo CRISP-DM con validación cruzada fija y sin fuga de datos permitió avanzar de forma ordenada desde la referencia trivial (0,504) hasta 0,783 en CV con el mejor modelo base y **0,812 en CV (ROC-AUC 0,911)** con XGBoost optimizado. La creación de variables derivadas de `Cabin`, `PassengerId` y consumos, la transformación logarítmica de gastos y el ajuste en dos etapas (*Random Search* + *Grid Search*) aportaron mejoras claras y reproducibles con semilla fija.

En cambio, añadir distancias a clústeres de K-Means como variables de entrada empeoró ligeramente la CV (0,807 frente a 0,812), combinar modelos con *Soft Voting* no superó a XGBoost solo (0,808 y 0,803) y mover el umbral fuera de `0,50` no mejoró en validación. Descartar estas variantes con evidencia en CV mantuvo la solución más limpia y fácil de mantener.

## 8.2. Limitaciones del enfoque y posibles mejoras

1. **Dependencia entre grupos de viaje en la validación:** tal como se señaló en el EDA, los pasajeros con el mismo `GroupId` viajan juntos. La partición estratificada aleatoria y la imputación de `HomePlanet` por grupo previa al *split* pueden introducir dependencia leve entre entrenamiento y validación; en una siguiente iteración convendría validar con `StratifiedGroupKFold` por `GroupId` e integrar la imputación por grupo dentro de cada *fold*.
2. **Información aún sin aprovechar en `Name`, `Cabin` y edad:** descartar `Name` impide extraer apellidos/familias, y tampoco se imputaron `Deck` y `Side` a partir del grupo de viaje. Además, el análisis de errores sugiere crear una variable específica para menores (`Age <= 12`) y diferenciar el gasto en servicios de ocio (`Spa`, `VRDeck`, `RoomService`) del gasto en `FoodCourt` y `ShoppingMall`.
3. **Escalado sobre columnas binarias:** el `RobustScaler` del preprocesamiento también transformó `HasSpent` e `IsAlone`. Aunque a los modelos de árboles no les perjudica, sería más limpio escalar solo las variables continuas mediante un `ColumnTransformer`.
4. **Explorar otros modelos de boosting:** una vez incorporadas estas mejoras de ingeniería de variables, tendría sentido comparar XGBoost con **LightGBM** y **CatBoost**, especialmente competitivos en datos tabulares con variables categóricas.

# 9. Referencias y reproducibilidad

- Kaggle. *Spaceship Titanic*. <https://www.kaggle.com/competitions/spaceship-titanic/data>.
- Repositorio del proyecto: <https://github.com/Kbernalr/spaceship-titanic>.
- Notebook de análisis exploratorio: [01_eda.ipynb](../notebooks/01_eda.ipynb).
- Notebook de modelos avanzados y optimización: [04_modelos_optimizados.ipynb](../notebooks/04_modelos_optimizados.ipynb).
- Notebook de evaluación final y predicciones: [05_evaluacion_final.ipynb](../notebooks/05_evaluacion_final.ipynb).
