## Modelos base y resultados

*Responsable: David Martínez Sánchez (Persona 3). Código: `notebooks/03_modelos_baseline.ipynb`.*

### Objetivo y modelos elegidos

Antes de pasar a los modelos de ensamble, se entrenaron tres modelos base sencillos que sirven como primera referencia de rendimiento y como listón para los modelos avanzados. Se eligieron tres enfoques distintos:

- **Regresión Logística.** Es el modelo de referencia natural para una clasificación binaria: estima directamente la probabilidad de que un pasajero sea transportado y sus coeficientes permiten interpretar el efecto de cada variable. Es un modelo lineal, por lo que no capta interacciones entre variables.
- **KNN (k vecinos más cercanos).** Clasifica a cada pasajero según los pasajeros más parecidos del entrenamiento. No supone ninguna forma para la frontera de decisión, aunque depende mucho de la escala de las variables y del número de vecinos.
- **Árbol de Decisión.** Genera reglas del tipo "si no ha gastado nada y no viene de la Tierra…", capta interacciones de forma natural y no necesita escalado. Es el más interpretable de los tres, pero tiende a sobreajustar si no se limita su crecimiento.

Los tres se entrenaron con los conjuntos que genera el preprocesamiento: 6.954 pasajeros para entrenamiento y 1.739 para validación, con 29 variables. Como las clases están equilibradas (50,4 % de transportados), la métrica principal es la **accuracy**, que es también la métrica oficial de la competición. Como apoyo se calcularon precisión, recall, F1 y ROC-AUC.

### Metodología de evaluación

Las decisiones se tomaron siempre con **validación cruzada estratificada de 5 particiones sobre el conjunto de entrenamiento** (semilla 42). El conjunto de validación se reservó para medir el rendimiento final de cada modelo y no se usó para elegir nada. Además de la accuracy de CV se registró la accuracy en entrenamiento, para detectar sobreajuste por la diferencia entre ambas. Como referencia mínima se usó un clasificador que siempre predice la clase mayoritaria (accuracy de 0,504).

La optimización a fondo de hiperparámetros corresponde a la sección de modelos avanzados. En los modelos base solo se ajustó el hiperparámetro que controla la complejidad de cada modelo, mediante curvas de validación:

- **Regresión Logística:** valores por defecto (regularización L2, C = 1).
- **KNN:** número de vecinos.
- **Árbol:** profundidad máxima.

### Resultados

**Regresión Logística.** Obtuvo una accuracy de 0,773 en CV y de 0,776 en validación. La accuracy en entrenamiento (0,775) es prácticamente igual a la de CV, por lo que no hay sobreajuste: si el modelo se queda corto es por su propia sencillez. Sus coeficientes (Figura X) confirman lo observado en el EDA:

- **Aumentan la probabilidad de ser transportado:** ir en criosueño, proceder de Europa y alojarse en las cubiertas B y C.
- **La reducen:** el gasto en Spa, VRDeck y RoomService, y proceder de la Tierra.

Algunas variables están muy relacionadas entre sí (por ejemplo, HasSpent y TotalSpend), así que sus coeficientes individuales deben interpretarse con cautela.

**KNN.** Con el valor por defecto (k = 5) el modelo sobreajusta: 0,836 en entrenamiento frente a 0,757 en CV. La curva de validación (Figura X) muestra el comportamiento esperado:

- **Con k = 1** el modelo memoriza el entrenamiento (0,9997) y generaliza mal (0,722).
- **Al aumentar k** la accuracy de CV sube hasta un máximo de **0,781 con k = 19**.
- **Entre k = 15 y k = 35** la curva queda prácticamente plana.

Con k = 19 la diferencia entre entrenamiento y CV baja a 2 puntos y el ROC-AUC en validación sube de 0,850 a 0,874. Su accuracy en validación (0,772) resultó ligeramente inferior a la de k = 5 (0,777). Es una diferencia de unos 8 pasajeros, dentro del ruido de un único conjunto de validación, por lo que se mantuvo la elección hecha con validación cruzada.

**Árbol de Decisión.** Sin restricciones, el árbol crece hasta 29 niveles y 1.219 hojas y acierta el 99,97 % del entrenamiento, pero solo el 74,0 % en CV: es el caso de sobreajuste más claro del estudio. La curva de profundidad (Figura X) muestra que hasta una profundidad de 5 las accuracies de entrenamiento y de CV suben juntas. A partir de ahí la de entrenamiento sigue subiendo y la de CV baja. Con **profundidad máxima 5** se obtiene la mejor accuracy de CV (0,783), con solo 1,4 puntos de diferencia frente al entrenamiento.

Los primeros niveles del árbol (Figura X) resumen bien el problema:

- **Pasajeros que no han gastado nada a bordo (el 42 % del total):** el 78,5 % fue transportado. Si además no vienen de la Tierra, la proporción sube al 92,8 %.
- **Pasajeros que sí han gastado:** solo el 29,7 % fue transportado.

La variable HasSpent concentra más de la mitad de la importancia del árbol, seguida del gasto en FoodCourt y del planeta de origen.

**Tabla X.** Resultados de los modelos base (CV: media de 5 particiones sobre entrenamiento; val.: conjunto de validación).

| Modelo | Accuracy train | Accuracy CV | Accuracy val. | Precisión | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Referencia (clase mayoritaria) | 0,504 | 0,504 | 0,504 | 0,504 | 1,000 | 0,670 | 0,500 |
| Regresión Logística | 0,775 | 0,773 ± 0,006 | 0,776 | 0,773 | 0,787 | 0,780 | 0,860 |
| KNN (k = 5) | 0,836 | 0,757 ± 0,005 | 0,777 | 0,792 | 0,756 | 0,773 | 0,850 |
| KNN (k = 19) | 0,801 | 0,781 ± 0,007 | 0,772 | 0,799 | 0,733 | 0,764 | 0,874 |
| Árbol (sin límite) | 1,000 | 0,740 ± 0,010 | 0,761 | 0,769 | 0,751 | 0,760 | 0,761 |
| **Árbol (profundidad 5)** | 0,796 | **0,783 ± 0,008** | **0,791** | 0,765 | **0,844** | **0,802** | **0,875** |

### Comparación y análisis de errores

Los tres modelos ajustados quedan muy próximos entre sí (0,773-0,783 en CV y 0,772-0,791 en validación) y todos superan ampliamente a la referencia. El **Árbol de Decisión con profundidad 5 es el mejor modelo base** en accuracy, F1 y ROC-AUC.

Las matrices de confusión (Figura X) muestran perfiles distintos:

- **Árbol de Decisión:** es el que más transportados detecta (recall 0,844), a cambio de más falsos positivos (227).
- **KNN:** es el más conservador (precisión 0,799, recall 0,733) y deja escapar 234 transportados.
- **Regresión Logística:** reparte los errores de forma más equilibrada entre las dos clases (202 falsos positivos y 187 falsos negativos).

En las curvas ROC (Figura X), el árbol y KNN alcanzan un AUC de 0,875 y 0,874, y la Regresión Logística, de 0,860.

En cuanto a los errores, 204 pasajeros de validación son clasificados mal por los tres modelos a la vez. Son casos difíciles con las variables disponibles. Los demás errores no coinciden entre modelos, lo que sugiere que combinar varios modelos, como hacen Random Forest y XGBoost, puede aportar mejoras. Por grupos, en la Regresión Logística:

- **Pasajeros en criosueño:** se clasifican bien (18,8 % de error).
- **Pasajeros despiertos que han gastado algo:** son el grupo más numeroso y concentran la mayoría de los errores (23,4 % de error).
- **Pasajeros despiertos sin ningún gasto:** son pocos (89), pero es el grupo con más error (34,8 %).

Las diferencias de 1-2 puntos entre modelos son pequeñas frente a la variabilidad de un único conjunto de validación, por lo que las conclusiones se apoyan sobre todo en la validación cruzada.

### Conclusiones de los modelos base

- **Los tres modelos base aprenden patrones reales.** Pasan del 50 % de acierto de la referencia a entre el 77 % y el 79 %.
- **Controlar la complejidad es imprescindible.** Sin ese control, KNN y el árbol sobreajustan, y el árbol sin límite llega a generalizar peor que la Regresión Logística. Las curvas de validación sobre el entrenamiento permitieron corregirlo sin usar el conjunto de validación.
- **Las variables más influyentes coinciden en los tres modelos:** el criosueño y el gasto a bordo, seguidos del planeta de origen y la cubierta.
- **El árbol con profundidad 5 (0,783 en CV, 0,791 en validación) es el listón** que deben superar los modelos avanzados para justificar su mayor complejidad.

*Figuras disponibles en `results/figures/` (prefijo `03_`): coeficientes de la Regresión Logística, curva de k de KNN, curva de profundidad del árbol, primeros niveles del árbol, matrices de confusión y curvas ROC. Métricas en `results/metrics/03_metricas_modelos_base.csv`.*
