## Modelos avanzados y optimización

*Responsable: David Sobreviela Sánchez (Persona 4). Código: `notebooks/04_modelos_optimizados.ipynb`.*

### Objetivo y modelos elegidos

En la fase de modelos base vimos que los datos tienen patrones claros y que el listón a superar queda en el Árbol de Decisión con profundidad máxima 5 (accuracy de 0,783 en validación cruzada, 0,791 en validación y 0,875 de ROC-AUC). También vimos que muchos errores no coinciden entre modelos y que la mayoría de los fallos se concentran en pasajeros despiertos que han hecho algún gasto a bordo.

Para intentar captar mejor esas relaciones no lineales sin caer en el sobreajuste de un árbol sin límite, hemos trabajado con dos modelos de ensamble vistos en clase:

- **Random Forest (bagging con selección aleatoria de variables):** entrena muchos árboles independientes en paralelo usando muestras *bootstrap* y eligiendo solo un subconjunto de variables en cada corte. Al promediar sus predicciones baja bastante la varianza y se controla mucho mejor el sobreajuste que en un árbol suelto.
- **XGBoost (Gradient Boosted Trees):** construye los árboles de forma secuencial, de modo que cada árbol intenta corregir los errores que dejan los anteriores. Además incluye regularización (`gamma`, L1 y L2) y muestreo de filas y columnas, que ayudan a afinar la precisión en datos tabulares sin memorizar el entrenamiento.

Ambos modelos se han entrenado sobre exactamente los mismos conjuntos que salen del preprocesamiento (6.954 pasajeros en entrenamiento y 1.739 en validación, con 29 variables), para que la comparación con los modelos base sea totalmente justa.

### Cómo planteamos la validación y el ajuste de hiperparámetros

Hemos mantenido el mismo esquema de evaluación del notebook 03: **validación cruzada estratificada de 5 particiones sobre entrenamiento** (semilla 42) y **accuracy** como métrica principal. Todas las decisiones sobre hiperparámetros se han tomado mirando únicamente la validación cruzada, sin usar `X_val` para elegir nada. También hemos guardado en cada prueba la accuracy en entrenamiento para detectar rápido si había sobreajuste.

En lugar de lanzar una rejilla gigante desde el principio (que crece muy rápido en tiempo en cuanto mezclas varios hiperparámetros), hemos dividido la búsqueda en dos pasos:

1. **Búsqueda amplia con *Random Search*:** probamos 40 combinaciones aleatorias en Random Forest (profundidad máxima, muestras mínimas por corte y por hoja, variables por corte y número de árboles) y 50 en XGBoost (número de árboles, tasa de aprendizaje, profundidad, `min_child_weight`, `subsample`, `colsample_bytree`, `gamma`, L1 y L2).
2. **Ajuste fino con *Grid Search*:** montamos una rejilla pequeña alrededor de los mejores valores del paso anterior para afinar el equilibrio entre sesgo y varianza.

Antes de lanzar la búsqueda en Random Forest trazamos las curvas de `max_depth` y `n_estimators` (Figura X). En ellas se ve bastante claro que a partir de profundidad 10-15 la accuracy en CV se aplana, mientras que la de entrenamiento se va al 100 %. Con el número de árboles pasa algo parecido: a partir de 200-300 árboles la curva de CV ya apenas se mueve.

### Resultados de Random Forest y XGBoost

**Random Forest.** Solo con los parámetros por defecto el modelo ya supera al árbol base: pasa a 0,799 en CV y 0,805 en validación (ROC-AUC de 0,892). El problema es que, al no limitar la profundidad, memoriza casi por completo el entrenamiento (99,97 %), dejando una diferencia de 20,1 puntos entre entrenamiento y CV.

Después de ajustar los hiperparámetros (`300` árboles, `max_depth = 13`, `min_samples_leaf = 5`, `min_samples_split = 15` y `max_features = sqrt`), el resultado mejora por los dos lados: la accuracy en CV sube a **0,806 ± 0,006** (+2,4 puntos respecto al árbol base), en validación llega a **0,807** (ROC-AUC de **0,900**) y la brecha de sobreajuste baja de 20,1 puntos a **6,0 puntos**.

**XGBoost.** Con la configuración por defecto (`learning_rate = 0,3`, `max_depth = 6`) saca 0,799 en CV y 0,819 en validación, pero vuelve a sobreajustar bastante: 0,949 en entrenamiento frente a 0,799 en CV (15,0 puntos de diferencia).

Tras la búsqueda en dos pasos, el mejor conjunto de hiperparámetros resulta bastante más conservador (`200` árboles, `learning_rate = 0,035`, `max_depth = 6`, `min_child_weight = 10`, `subsample = 0,9`, `colsample_bytree = 0,6`, `gamma = 1,0` y regularización L1 y L2 en `1,0`). Con esto, **XGBoost optimizado alcanza la mejor accuracy en CV de todo el trabajo (0,812 ± 0,005)** y el **mejor ROC-AUC en validación (0,911)**, bajando la diferencia entre entrenamiento y CV de 15,0 puntos a solo **3,0 puntos**.

Aquí hay un detalle curioso que conviene comentar: en el conjunto único de validación, XGBoost sin ajustar obtuvo 0,819 frente al 0,809 del optimizado (unos 18 pasajeros de diferencia). Igual que ocurrió con KNN en los modelos base, una única partición de 1.739 casos tiene algo de ruido muestral; como el optimizado gana claramente en CV (+1,3 puntos), tiene mejor ROC-AUC y recorta el sobreajuste de 15 a 3 puntos, mantenemos la decisión tomada por validación cruzada.

**Tabla X.** Resultados de los modelos avanzados frente al mejor modelo base (CV: media de 5 particiones en entrenamiento; val.: conjunto de validación).

| Modelo | Accuracy train | Accuracy CV | Accuracy val. | Precisión | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Árbol base (`max_depth = 5`, ref.) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | 0,844 | 0,802 | 0,875 |
| Random Forest (base) | 1,000 | 0,799 ± 0,005 | 0,805 | 0,837 | 0,761 | 0,797 | 0,892 |
| **Random Forest (optimizado)** | 0,866 | **0,806 ± 0,006** | **0,807** | **0,811** | 0,805 | 0,808 | 0,900 |
| XGBoost (base) | 0,949 | 0,799 ± 0,003 | 0,819 | 0,824 | 0,815 | 0,820 | 0,909 |
| **XGBoost (optimizado)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | **0,809** | **0,810** | **0,911** |
| XGBoost + K-Means (`k = 4`) | 0,843 | 0,807 ± 0,006 | 0,811 | 0,813 | 0,811 | 0,812 | 0,911 |

### Prueba extra combinando aprendizaje no supervisado (K-Means)

Como el enunciado valora probar técnicas no supervisadas junto con modelos supervisados, hicimos una prueba sencilla: agrupar el patrón de consumo (`CryoSleep`, los cinco servicios y `TotalSpend`) con **K-Means (`k = 4`)** y pasar a XGBoost las distancias de cada pasajero a los cuatro centroides. Para no meter fuga de datos, metimos K-Means dentro de un `Pipeline` que ajusta los clústeres solo con el entrenamiento de cada *fold*.

En validación cruzada el resultado bajó de 0,812 a 0,807. Tiene bastante lógica: los árboles de XGBoost ya dividen bien las combinaciones de gasto por sí solos, así que añadir distancias euclídeas no aporta información nueva y añade algo de ruido. Por eso lo descartamos como variable del modelo y dejamos K-Means para analizar perfiles de error en la última fase.

### Variables más relevantes y resumen de la fase

Al revisar la importancia de variables (Figura X) se ve una diferencia interesante entre los dos ensambles. **Random Forest** reparte bastante el peso entre `TotalSpend`, `HasSpent`, `Spa`, `FoodCourt`, `VRDeck`, `CryoSleep`, `RoomService`, `CabinNum` y `ShoppingMall`. **XGBoost**, medido por ganancia relativa, sigue apoyándose mucho en `HasSpent` y `CryoSleep` para los cortes principales, y después utiliza el planeta de origen (`HomePlanet_Earth`, `HomePlanet_Europa`), las cubiertas (`Deck_G`, `Deck_E`) y los distintos gastos para afinar el resto de casos.

En conjunto, el salto a modelos avanzados merece la pena:

- **Ganancia clara respecto a los modelos base:** XGBoost optimizado mejora casi 3 puntos en CV respecto al árbol base (0,812 frente a 0,783) y sube el ROC-AUC de 0,875 a 0,911.
- **El ajuste de hiperparámetros controla el sobreajuste:** sin ajustar, ambos ensambles sobreajustan mucho (20,1 puntos en RF y 15,0 en XGBoost); tras la búsqueda en dos pasos esas diferencias bajan a 6,0 y 3,0 puntos (Figura X).
- **Errores mejor repartidos:** frente al árbol base (que tenía un recall alto de 0,844 a costa de mucha precisión perdida), tanto RF como XGBoost optimizados equilibran precisión y recall alrededor de 0,81.

*Figuras guardadas en `results/figures/` (prefijo `04_`): curvas de complejidad de Random Forest, comparación train vs. CV antes y después del tuning, importancia de variables en los dos ensambles, matrices de confusión y curvas ROC. Métricas e hiperparámetros en `results/metrics/04_metricas_modelos_avanzados.csv` y `results/metrics/04_mejores_hiperparametros.json`.*
