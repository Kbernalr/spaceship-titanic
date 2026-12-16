## Modelos avanzados y optimización

*Responsable: David Sobreviela (Persona 4). Código: `notebooks/04_modelos_optimizados.ipynb`.*

### Objetivo y modelos elegidos

Los modelos base mostraron que existen patrones claros en los datos y dejaron como listón el Árbol de Decisión con profundidad máxima 5 (accuracy de 0,783 en validación cruzada y 0,791 en validación, con un ROC-AUC de 0,875). Además, el análisis de errores de la fase anterior reveló que muchos fallos no coinciden entre modelos y que el mayor margen de mejora se concentraba en los pasajeros despiertos que habían realizado gastos a bordo.

Para aprovechar esas interacciones no lineales sin caer en el sobreajuste de un árbol individual sin límite, se seleccionaron dos modelos de ensamble basados en árboles:

- **Random Forest (Bagging con selección aleatoria de variables).** Entrena varios árboles de decisión en paralelo sobre muestras *bootstrap* distintas y limita las variables candidatas en cada corte. Al promediar las predicciones de árboles diversos, reduce notablemente la varianza y el sobreajuste, manteniendo además una estimación directa de la importancia de cada variable.
- **XGBoost (Gradient Boosted Trees).** A diferencia de Random Forest, construye los árboles de manera secuencial: cada nuevo árbol se entrena para corregir los errores residuales del conjunto acumulado hasta ese paso. Incorpora mecanismos explícitos de regularización (penalizaciones L1 y L2, ganancia mínima por división y muestreo aleatorio de filas y columnas), lo que suele aportar mayor precisión en datos tabulares cuando se ajusta correctamente.

Ambos modelos se entrenaron sobre exactamente los mismos conjuntos procesados (6.954 registros de entrenamiento y 1.739 de validación, con 29 variables), con el objetivo de garantizar una comparación justa con los modelos base.

### Estrategia de validación y optimización de hiperparámetros

Se mantuvo sin cambios el protocolo de evaluación establecido en la fase anterior: **validación cruzada estratificada de 5 particiones sobre el conjunto de entrenamiento** (semilla 42) tomando la **accuracy** como métrica principal. Todas las decisiones de búsqueda y selección de hiperparámetros se tomaron exclusivamente a partir de la validación cruzada, reservando el conjunto de validación para la evaluación final sin fuga de información. Al igual que en los modelos base, se registró siempre la accuracy en entrenamiento junto a la de CV para vigilar la brecha de sobreajuste.

En lugar de probar una rejilla exhaustiva desde el principio —costosa por el crecimiento combinatorio del número de hiperparámetros—, se aplicó una **optimización en dos etapas**:

1. **Exploración amplia mediante *Random Search*:** 40 configuraciones aleatorias en Random Forest (profundidad máxima, muestras mínimas por división y por hoja, fracción de variables por corte y número de árboles) y 50 en XGBoost (número de árboles, tasa de aprendizaje, profundidad, peso mínimo por hoja, muestreo de filas y columnas, `gamma` y regularización L1/L2).
2. **Ajuste fino mediante *Grid Search*:** búsqueda acotada alrededor de la mejor región identificada en la primera etapa para afinar el equilibrio entre sesgo y varianza.

Antes de la búsqueda en Random Forest se trazaron curvas de complejidad de `max_depth` y `n_estimators` (Figura X), que confirmaron que la accuracy en CV se estabiliza entre profundidades de 10 y 15 y a partir de unos 200–300 árboles, mientras que seguir profundizando solo hace crecer el rendimiento en entrenamiento hasta memorizar los datos.

### Resultados de Random Forest y XGBoost

**Random Forest.** Con los valores por defecto, el bosque ya mejora claramente al árbol individual: sube a 0,799 en CV y 0,805 en validación (ROC-AUC de 0,892). No obstante, al dejar crecer los árboles sin límite alcanza un 99,97 % en entrenamiento, lo que supone una brecha de **20,1 puntos de sobreajuste**.

Tras la optimización (`300` árboles, `max_depth = 13`, `min_samples_leaf = 5`, `min_samples_split = 15` y `max_features = sqrt`), el modelo logra dos mejoras a la vez: la accuracy en CV sube hasta **0,806 ± 0,006** (+2,4 puntos sobre el mejor modelo base), la accuracy en validación pasa a **0,807** con un ROC-AUC de **0,901**, y la brecha entre entrenamiento y CV se reduce a menos de un tercio (**6,0 puntos**).

**XGBoost.** Con la configuración por defecto (`learning_rate = 0,3`, `max_depth = 6`), XGBoost logra 0,799 en CV y 0,819 en validación, pero acusa de nuevo un sobreajuste acusado: 0,949 en entrenamiento frente a 0,799 en CV (**15,0 puntos de diferencia**).

La búsqueda en dos etapas seleccionó un modelo mucho más regularizado (`200` árboles, `learning_rate = 0,035`, `max_depth = 6`, `min_child_weight = 10`, `subsample = 0,9`, `colsample_bytree = 0,6`, `gamma = 1,0`, regularización L1 y L2 igual a `1,0`). Con esta configuración, **XGBoost optimizado alcanza la mejor accuracy en validación cruzada de todo el proyecto (0,812 ± 0,005)** y el **mayor ROC-AUC en validación (0,911)**, reduciendo la brecha entre entrenamiento y CV de 15,0 a tan solo **3,0 puntos**.

Conviene señalar que en la partición única de validación, XGBoost base puntuó ligeramente por encima del optimizado (0,819 frente a 0,809, unos 18 pasajeros de diferencia). Al tratarse de un único subconjunto de 1.739 observaciones —donde pequeñas fluctuaciones entran dentro del ruido muestral— y existir una diferencia tan clara tanto en validación cruzada (+1,3 puntos) como en control del sobreajuste (3,0 frente a 15,0 puntos), se mantiene el criterio metodológico de elegir el modelo optimizado por CV.

**Tabla X.** Resultados de los modelos avanzados frente al mejor modelo base (CV: media de 5 particiones sobre entrenamiento; val.: conjunto de validación).

| Modelo | Accuracy train | Accuracy CV | Accuracy val. | Precisión | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Árbol base (`max_depth = 5`, ref.) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | 0,844 | 0,802 | 0,875 |
| Random Forest (base) | 1,000 | 0,799 ± 0,005 | 0,805 | 0,837 | 0,761 | 0,797 | 0,892 |
| **Random Forest (optimizado)** | 0,866 | **0,806 ± 0,006** | **0,807** | **0,811** | 0,805 | 0,808 | 0,900 |
| XGBoost (base) | 0,949 | 0,799 ± 0,003 | 0,819 | 0,824 | 0,815 | 0,820 | 0,909 |
| **XGBoost (optimizado)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | **0,809** | **0,810** | **0,911** |
| XGBoost + K-Means (`k = 4`) | 0,843 | 0,807 ± 0,006 | 0,811 | 0,813 | 0,811 | 0,812 | 0,911 |

### Prueba complementaria con aprendizaje no supervisado (K-Means)

Para explorar si la combinación de técnicas supervisadas y no supervisadas aportaba señal adicional, se probó a añadir como variables las distancias de cada pasajero a cuatro clústeres de comportamiento de consumo obtenidos con **K-Means** sobre `CryoSleep`, los cinco gastos parciales y `TotalSpend`. Para evitar cualquier fuga de datos, el clustering se integró dentro de un *pipeline* que ajusta los centroides exclusivamente en cada partición de entrenamiento durante la validación cruzada.

El resultado fue negativo en CV (0,807 frente a 0,812 de XGBoost optimizado solo). Esto resulta coherente con el funcionamiento de los árboles de gradiente, que ya particionan el espacio de gastos de manera no lineal sin necesidad de distancias euclídeas auxiliares. Por tanto, se descartó añadir estas variables al modelo predictivo y se reservó K-Means para caracterizar perfiles de error en la evaluación final.

### Importancia de variables y conclusiones de la fase

Frente al árbol individual de profundidad 5 —que concentraba más de la mitad de su peso en `HasSpent`—, tanto Random Forest como XGBoost reparten mejor la capacidad predictiva entre múltiples factores (Figura X). En Random Forest destacan `TotalSpend`, `CryoSleep`, `HasSpent`, `Spa`, `VRDeck`, `RoomService`, `FoodCourt` y `CabinNum`; en XGBoost cobran aún más protagonismo los indicadores de gasto concreto (`Spa`, `VRDeck`, `RoomService`, `FoodCourt`, `ShoppingMall`), `CryoSleep`, el planeta de origen (`HomePlanet_Earth`, `HomePlanet_Europa`) y la cubierta (`Deck_E`, `Deck_G`, `Deck_C`).

En resumen, el paso a modelos de ensamble optimizados queda plenamente justificado:

- **Mejora real sobre los modelos base:** XGBoost optimizado supera en casi 3 puntos de accuracy en CV al mejor modelo base (0,812 frente a 0,783) y eleva el ROC-AUC de 0,875 a 0,911.
- **Control efectivo del sobreajuste:** la optimización en dos pasos redujo la brecha `train - CV` de 20,1 a 6,0 puntos en Random Forest y de 15,0 a 3,0 puntos en XGBoost (Figura X).
- **Mayor equilibrio en los errores:** frente al sesgo hacia falsos positivos del árbol individual (recall 0,844 y precisión 0,765), ambos ensambles optimizados logran un balance prácticamente simétrico entre precisión y recall (~0,81 en ambos casos).

*Figuras disponibles en `results/figures/` (prefijo `04_`): curvas de complejidad de Random Forest, efecto del tuning en train vs. CV, importancia de variables en ambos ensambles, matrices de confusión y curvas ROC. Métricas e hiperparámetros guardados en `results/metrics/04_metricas_modelos_avanzados.csv` y `results/metrics/04_mejores_hiperparametros.json`.*
