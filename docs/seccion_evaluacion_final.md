## Resultados finales, conclusiones y limitaciones

*Responsable: David Sobreviela (Persona 5). Código: `notebooks/05_evaluacion_final.ipynb`.*

### Comparación global de modelos y selección del ganador

En la fase de evaluación final se reunieron todos los modelos desarrollados a lo largo del proyecto —los tres modelos base ajustados y los dos modelos de ensamble optimizados— bajo exactamente la misma validación cruzada estratificada de 5 particiones (semilla 42) y el mismo conjunto de validación reservado (1.739 pasajeros). Además, se probó si combinar varios modelos mediante **votación suave (*Soft Voting*)** (promediando las probabilidades de XGBoost con Random Forest, y añadiendo también la Regresión Logística) mejoraba el rendimiento global.

**Tabla X.** Comparación final de todos los modelos evaluados (ordenados por accuracy media en validación cruzada).

| Modelo | Accuracy train | Accuracy CV | Accuracy val. | Precisión | Recall | F1 | ROC-AUC | Brier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **XGBoost (optimizado)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | 0,809 | **0,810** | **0,911** | **0,120** |
| Voting suave (XGB + RF) | 0,857 | 0,808 ± 0,004 | 0,807 | 0,809 | 0,808 | 0,809 | 0,908 | 0,123 |
| Random Forest (optimizado) | 0,866 | 0,806 ± 0,006 | 0,807 | 0,811 | 0,805 | 0,808 | 0,900 | 0,129 |
| Voting suave (XGB + RF + RL) | 0,833 | 0,803 ± 0,007 | 0,803 | 0,798 | 0,816 | 0,807 | 0,902 | 0,128 |
| Árbol (`max_depth = 5`) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | **0,844** | 0,802 | 0,875 | 0,139 |
| KNN (`k = 19`) | 0,801 | 0,781 ± 0,007 | 0,772 | 0,799 | 0,733 | 0,764 | 0,875 | 0,144 |
| Regresión Logística | 0,775 | 0,773 ± 0,006 | 0,776 | 0,773 | 0,787 | 0,780 | 0,860 | 0,152 |

La comparación muestra un ganador claro en todas las dimensiones relevantes (Figura X):

- **Modelo seleccionado: XGBoost (optimizado).** Lidera en accuracy en validación cruzada (**0,812**), accuracy en validación (**0,809**), F1 (**0,810**), ROC-AUC (**0,911**) y calibración probabilística (menor *Brier score*, **0,120**), manteniendo además una brecha muy reducida entre entrenamiento y CV (**3,0 puntos**, la mitad que Random Forest).
- **Por qué se descartan los ensambles *Soft Voting*:** promediar probabilidades con Random Forest o Regresión Logística reduce ligeramente la accuracy en CV (0,808 y 0,803 frente a 0,812) y el ROC-AUC, por lo que añadir un segundo nivel de ensamble complica el mantenimiento sin aportar mejora.
- **Validación estadística (test exacto de McNemar en validación):** la ventaja de XGBoost optimizado frente a los modelos base es estadísticamente significativa (`p = 0,022` frente al Árbol de profundidad 5, acertando 108 casos donde el árbol falla frente a 76 en sentido contrario; `p < 0,001` frente a Regresión Logística y KNN). Frente a Random Forest optimizado la diferencia en la partición de validación no alcanza significación individual (`p = 0,830`), pero XGBoost es consistentemente superior en CV, discriminación (ROC-AUC), calibración y control del sobreajuste.
- **Calibración y umbral de decisión:** las curvas ROC, Precision-Recall y de calibración (Figura X) confirman que las probabilidades estimadas por XGBoost se ajustan muy bien a las frecuencias reales. Una comprobación del punto de corte con probabilidades *out-of-fold* en entrenamiento no mostró mejora real frente al valor estándar (`0,50` obtiene 0,809 en validación frente a 0,809 con `0,490`), por lo que se mantiene el umbral `0,50`.

### Análisis de errores e interpretabilidad del modelo final

Sobre los 1.739 pasajeros del conjunto de validación, XGBoost optimizado acierta **1.407 casos** y falla **332**, con un reparto prácticamente simétrico entre **165 falsos positivos** y **167 falsos negativos** (corrigiendo el sesgo hacia falsos positivos que presentaba el Árbol de Decisión base, con 227).

Al desglosar los errores en detalle (Figuras X y X) aparecen cuatro hallazgos clave:

1. **Mejora directa donde fallaban los modelos base.** En el grupo mayoritario —pasajeros despiertos que han gastado a bordo (1.033 casos)— XGBoost reduce la tasa de error del **21,6 %** del Árbol base al **18,2 %**. Además, de los **204 pasajeros** que fallaban los tres modelos base simultáneamente, logra rescatar **25 (12,3 %)**; los 179 restantes constituyen el núcleo más difícil con las variables actuales.
2. **Fuerte concentración de errores en Tierra y en menores de 12 años.** Por planeta de origen, el error es muy bajo en **Europa (7,3 %)** y **Marte (11,8 %)**, pero se dispara hasta el **27,3 % en pasajeros procedentes de la Tierra**. Por edad, los **niños de 12 años o menos** alcanzan un **31,9 % de error** (frente al ~18–19 % de los adultos y el 6,8 % de los mayores de 60). Esto explica también por qué el grupo *Despiertos sin gasto* sigue presentando la tasa de error más alta (38,2 % sobre 89 casos): los menores a bordo no registran gastos, por lo que comparten `TotalSpend = 0` con los pasajeros en criosueño pese a comportarse de forma distinta.
3. **El modelo reconoce su propia incertidumbre.** El **59,0 % de todos los errores** (196 de 332) cae en la zona gris de probabilidades entre `0,35` y `0,65`, con una confianza media de `0,286` en los fallos frente a `0,669` en los aciertos. Los errores graves con alta confianza son minoritarios, señal de que el límite actual está más en la información disponible que en el algoritmo.
4. **Perfiles de error (K-Means) e importancia por permutación.** Al agrupar los 332 errores con K-Means (`k = 3`), se distinguen dos patrones claros: un clúster dominado por **falsos positivos (78,2 %)** compuesto por pasajeros con gasto cero (mayoritariamente en criosueño o menores), y dos clústeres dominados por **falsos negativos (~72–74 %)** de pasajeros despiertos con gasto mediano cercano a 870–900 unidades. Por su parte, la importancia por permutación en validación confirma que la capacidad predictiva real fuera de muestra se apoya sobre todo en el desglose del consumo (`FoodCourt`, `VRDeck`, `Spa`, `ShoppingMall`), la posición en la nave (`CabinNum`, `Side_P`, `Deck_C`) y `CryoSleep`.

### Generación y validación de predicciones para Kaggle

Una vez cerrado el modelo ganador sin utilizar el conjunto de validación para tomar decisiones de diseño, se reentrenó **XGBoost (optimizado)** con los mismos hiperparámetros sobre el **100 % de los datos etiquetados** (`X_train + X_val`, 8.693 pasajeros) para generar las predicciones finales en `results/predictions/submission.csv`.

El archivo superó todas las comprobaciones automáticas frente a `sample_submission.csv`: **4.277 filas exactas**, columnas `PassengerId` y `Transported`, orden idéntico de identificadores, cero valores nulos y valores estrictamente booleanos (`True`/`False`). La distribución predicha arroja **51,32 % de `True`** (2.195 pasajeros) frente a **48,68 % de `False`** (2.082), muy coherente con el 50,36 % observado en entrenamiento. *(Nota: si el equipo sube `results/predictions/submission.csv` a la competición activa de Kaggle, aquí se podrá añadir el score público obtenido en la tabla de clasificación).*

### Conclusiones globales del proyecto

- **Qué ha funcionado bien:** la metodología CRISP-DM con separación estricta entre exploración, preprocesamiento, modelos base y ensambles permitió avanzar de forma ordenada desde la referencia trivial (0,504) hasta **0,812 en CV y 0,911 de ROC-AUC** con XGBoost optimizado. La creación de variables derivadas de `Cabin`, `PassengerId` y los gastos, junto con la transformación logarítmica y la optimización en dos pasos (`Random Search` + `Grid Search`), aportaron mejoras medibles y reproducibles con semilla fija.
- **Qué no ha aportado mejora:** tanto añadir distancias a clústeres de K-Means como variables de entrada (`0,807` en CV) como combinar modelos mediante *Soft Voting* (`0,808` y `0,803`) quedaron por debajo de XGBoost optimizado solo, y ajustar el umbral fuera de `0,50` tampoco produjo ganancia fuera de muestra. Documentar y descartar estas pruebas con evidencia en CV evitó complicar la solución innecesariamente.

### Limitaciones del enfoque y líneas de mejora

A partir del análisis del pipeline completo y de los errores del modelo final, se identifican las siguientes limitaciones y próximos pasos recomendados:

1. **Dependencia entre pasajeros del mismo grupo en la validación:** como se advirtió en el EDA, los pasajeros con el mismo `GroupId` suelen viajar en familia o grupo. La partición estratificada aleatoria y la imputación de `HomePlanet` por grupo antes del *split* pueden introducir una dependencia leve entre entrenamiento y validación. En una iteración posterior convendría evaluar con `StratifiedGroupKFold` agrupando por `GroupId` e integrar toda la imputación por grupo dentro de un `Pipeline` ajustado por *fold*.
2. **Información todavía sin explotar en `Name`, `Cabin` y edad:** se descartó `Name` (del que se puede extraer el apellido para identificar familias) y no se aprovecharon las relaciones de grupo para imputar `Deck` y `Side` cuando faltan. Además, el análisis de errores señala que crear una variable específica para menores (`Age <= 12`) y separar gastos de ocio/lujo (`Spa`, `VRDeck`, `RoomService`) frente a consumo básico (`FoodCourt`, `ShoppingMall`) ayudaría a desambiguar los grupos con mayor error.
3. **Escalado aplicado a columnas binarias:** el `RobustScaler` del preprocesamiento se aplicó también sobre `HasSpent` e `IsAlone`. Aunque los modelos de árboles son invariantes a transformaciones monótonas y no se ven perjudicados, sería más limpio aislar las variables continuas mediante un `ColumnTransformer`.
4. **Nuevas familias de modelos:** una vez enriquecida la ingeniería de variables, resultaría natural comparar XGBoost con **LightGBM** y **CatBoost** (especialmente adecuados para variables categóricas de alta cardinalidad como cubierta o zona de cabina).

*Figuras disponibles en `results/figures/` (prefijo `05_`): comparación global de modelos, curvas ROC / Precision-Recall / calibración, matriz de confusión y confianza de probabilidades, análisis de errores por subgrupos e importancia por permutación. Tabla consolidada en `results/metrics/05_comparacion_final_modelos.csv` y predicciones en `results/predictions/submission.csv`.*
