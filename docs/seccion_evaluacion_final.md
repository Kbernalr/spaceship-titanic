## Resultados finales, conclusiones y limitaciones

*Responsable: David Sobreviela Sánchez (Persona 5). Código: `notebooks/05_evaluacion_final.ipynb`.*

### Comparación final de modelos y elección del ganador

Para cerrar el modelado hemos reunido todos los modelos ajustados del proyecto (los tres modelos base del notebook 03 y los dos ensambles optimizados del notebook 04) bajo la misma validación cruzada de 5 particiones (semilla 42) y el mismo conjunto de validación (1.739 pasajeros). También probamos si combinar varios modelos con **votación suave (*Soft Voting*)**, promediando las probabilidades de XGBoost con Random Forest (y en una segunda prueba también con Regresión Logística), conseguía rascar algo más de accuracy.

**Tabla X.** Comparación final de todos los modelos evaluados, ordenados por accuracy en validación cruzada.

| Modelo | Accuracy train | Accuracy CV | Accuracy val. | Precisión | Recall | F1 | ROC-AUC | Brier score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **XGBoost (optimizado)** | 0,843 | **0,812 ± 0,005** | **0,809** | **0,811** | 0,809 | **0,810** | **0,911** | **0,120** |
| Voting suave (XGB + RF) | 0,857 | 0,808 ± 0,004 | 0,807 | 0,809 | 0,808 | 0,809 | 0,908 | 0,123 |
| Random Forest (optimizado) | 0,866 | 0,806 ± 0,006 | 0,807 | 0,811 | 0,805 | 0,808 | 0,900 | 0,129 |
| Voting suave (XGB + RF + RL) | 0,833 | 0,803 ± 0,007 | 0,803 | 0,798 | 0,816 | 0,807 | 0,902 | 0,128 |
| Árbol (`max_depth = 5`) | 0,796 | 0,783 ± 0,008 | 0,791 | 0,765 | **0,844** | 0,802 | 0,875 | 0,139 |
| KNN (`k = 19`) | 0,801 | 0,781 ± 0,007 | 0,772 | 0,799 | 0,733 | 0,764 | 0,875 | 0,144 |
| Regresión Logística | 0,775 | 0,773 ± 0,006 | 0,776 | 0,773 | 0,787 | 0,780 | 0,860 | 0,152 |

Con estos números, el modelo elegido es **XGBoost (optimizado)** (Figura X). Es el que queda primero en accuracy de CV (**0,812**), accuracy de validación (**0,809**), F1 (**0,810**), ROC-AUC (**0,911**) y calibración de probabilidades (*Brier score* de **0,120**), y además mantiene la brecha entre entrenamiento y CV en solo **3,0 puntos** (la mitad que Random Forest).

Los dos ensambles de *Soft Voting* se quedan por detrás (0,808 y 0,803 en CV). Al promediar probabilidades con modelos algo menos precisos se pierde un poco de señal, así que no merece la pena complicar la solución con un segundo ensamble.

Para comprobar si la mejora en validación era real o puro azar, aplicamos el **test exacto de McNemar**. XGBoost optimizado mejora de forma estadísticamente significativa a los tres modelos base: frente al Árbol de profundidad 5 acierta 108 casos donde el árbol falla frente a 76 al revés (`p = 0,022`), y frente a Regresión Logística y KNN la diferencia es aún mayor (`p < 0,001`). Frente a Random Forest optimizado la diferencia en validación es pequeña (`p = 0,830`), pero XGBoost gana de forma estable en CV, ROC-AUC, calibración y menor sobreajuste.

Por último, revisamos las curvas ROC, Precision-Recall y de calibración (Figura X) y comprobamos si mover el umbral de decisión respecto a `0,50` ayudaba. Usando probabilidades *out-of-fold* en entrenamiento, el umbral óptimo salía en `0,490` con una ganancia mínima (+0,001) que ni siquiera se mantuvo en validación (0,809 con `0,50` frente a 0,809 con `0,490`). Como las probabilidades ya están bien calibradas, dejamos el umbral estándar en `0,50`.

### Análisis de errores e interpretabilidad

En el conjunto de validación (1.739 pasajeros), XGBoost optimizado acierta **1.407** casos y falla **332**, muy repartidos entre **165 falsos positivos** y **167 falsos negativos**. Así se corrige el desequilibrio que tenía el árbol base, que generaba bastantes más falsos positivos (227).

Al revisar dónde se concentran esos 332 fallos (Figuras X y X) salen varias conclusiones prácticas:

- **Mejora justo en el grupo que peor llevaban los modelos base.** En los pasajeros despiertos que han gastado algo (el grupo más grande, con 1.033 casos), el error baja del **21,6 %** del árbol base al **18,2 %**. Además, de los **204 pasajeros** que fallaban los tres modelos base a la vez, XGBoost consigue recuperar **25 (12,3 %)**; los otros 179 siguen fallando porque con las variables actuales resultan muy ambiguos.
- **El error se dispara en pasajeros de la Tierra y en niños.** Mientras que en **Europa** el modelo solo falla un **7,3 %** y en **Marte** un **11,8 %**, en los pasajeros de la **Tierra** el error sube al **27,3 %**. Por tramos de edad pasa algo parecido: los **niños de 12 años o menos** tienen un **31,9 % de error**, frente al 18-19 % de los adultos y el 6,8 % de los mayores de 60. Esto encaja con que el grupo de *despiertos sin gasto* siga siendo el más difícil (38,2 % de error en 89 casos), ya que los niños no pueden gastar dinero en la nave y aparecen con gasto cero igual que alguien en criosueño.
- **La mayoría de fallos están en casos dudosos.** El **59,0 % de los errores** (196 de 332) tiene una probabilidad predicha entre `0,35` y `0,65` (confianza media de 0,286 en los errores frente a 0,669 en los aciertos). Es decir, el modelo suele equivocarse en casos donde él mismo asigna poca seguridad, lo que apunta a que el techo ya está más en las variables que en el algoritmo.
- **Perfiles de error con K-Means e importancia por permutación.** Al aplicar **K-Means (`k = 3`)** sobre los 332 casos fallados aparecen dos perfiles muy claros: un clúster formado sobre todo por **falsos positivos (78,2 %)** de pasajeros con gasto cero (criosueño o menores), y otros dos clústeres donde predominan los **falsos negativos (72-74 %)** de pasajeros despiertos con gastos medianos de unas 870-900 unidades. Además, la **importancia por permutación** sobre validación (Figura X) confirma que lo que más sostiene la accuracy fuera de entrenamiento son los gastos por servicio (`FoodCourt`, `VRDeck`, `Spa`, `ShoppingMall`), la ubicación de cabina (`CabinNum`, `Side_P`, `Deck_C`) y `CryoSleep`.

### Generación del archivo de predicciones para Kaggle

Con el modelo ganador ya decidido sin tocar validación para elegirlo, reentrenamos **XGBoost (optimizado)** con los mismos hiperparámetros usando el **100 % de los datos etiquetados** (`X_train + X_val`, 8.693 pasajeros) y generamos las predicciones sobre `X_test` en `results/predictions/submission.csv`.

Comprobamos el archivo frente a `sample_submission.csv` y cumple todos los requisitos: **4.277 filas**, columnas `PassengerId` y `Transported`, mismo orden de identificadores, cero nulos y valores booleanos `True`/`False`. La proporción predicha es **51,32 % `True`** (2.195) y **48,68 % `False`** (2.082), muy parecida al 50,36 % del conjunto de entrenamiento. *(Si el equipo sube el archivo a Kaggle antes de entregar el PDF final, se puede añadir aquí el score público obtenido).*

### Conclusiones generales

- **Qué ha funcionado:** seguir el flujo CRISP-DM paso a paso nos permitió pasar del 50,4 % de la clase mayoritaria al 78,3 % en CV con el mejor modelo base y al **81,2 % en CV (ROC-AUC 0,911)** con XGBoost optimizado. Extraer variables de `Cabin`, `PassengerId` y los gastos, aplicar logaritmo a los consumos y optimizar en dos etapas (*Random Search* + *Grid Search*) dieron mejoras claras y reproducibles con semilla fija.
- **Qué no ha funcionado:** añadir distancias a clústeres de K-Means como variables de entrada empeoró ligeramente la CV (0,807 frente a 0,812), los ensambles *Soft Voting* tampoco superaron a XGBoost solo (0,808 y 0,803) y mover el umbral de decisión fuera de 0,50 no aportó mejora en validación. Mantener el modelo más sencillo que da el mejor resultado en CV evita complejidad innecesaria.

### Limitaciones y posibles mejoras

Mirando todo el proceso y el análisis de errores, hay cuatro puntos claros que se podrían mejorar en una siguiente iteración:

1. **Tener en cuenta los grupos en la validación:** tal como ya se avisó en el EDA, los pasajeros con el mismo `GroupId` viajan juntos y no son totalmente independientes. En la versión actual se usó una partición estratificada aleatoria y se imputó `HomePlanet` por grupo antes del *split*. Como mejora, convendría validar con `StratifiedGroupKFold` por `GroupId` y hacer las imputaciones por grupo dentro de cada *fold*.
2. **Exprimir mejor `Name`, `Cabin` y la edad:** se eliminó `Name` (de donde se puede sacar el apellido para detectar familias) y no se usó el grupo de viaje para imputar `Deck` y `Side` cuando faltaban. También ayudaría mucho crear una bandera específica para menores (`Age <= 12`) y separar el gasto en ocio/lujo (`Spa`, `VRDeck`, `RoomService`) del gasto en `FoodCourt` y `ShoppingMall`.
3. **No escalar columnas binarias:** el `RobustScaler` del preprocesamiento también transformó `HasSpent` e `IsAlone`. A Random Forest y XGBoost no les afecta, pero en un pipeline más limpio conviene escalar solo las variables continuas con un `ColumnTransformer`.
4. **Probar otros modelos de boosting:** una vez añadidas esas variables nuevas, tendría sentido comparar XGBoost con **LightGBM** y **CatBoost**, que suelen rendir muy bien en datasets tabulares con varias variables categóricas.

*Figuras guardadas en `results/figures/` (prefijo `05_`): comparación global de modelos, curvas ROC / Precision-Recall / calibración, matriz de confusión y confianza de probabilidades, análisis de errores por subgrupos e importancia por permutación. Tabla consolidada en `results/metrics/05_comparacion_final_modelos.csv` y predicciones en `results/predictions/submission.csv`.*
