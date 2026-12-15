import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler

from src.config import PROCESSED_DATA_DIR, RANDOM_STATE, TARGET, TEST_SIZE
from src.data_loader import load_data

COLS_GASTO = ["RoomService", "FoodCourt", "ShoppingMall", "Spa", "VRDeck"]
COLS_CATEGORICAS = ["HomePlanet", "Destination", "Deck", "Side"]


def limpiar_y_crear_variables(df):
    datos = df.copy()

    # Extraer grupo desde PassengerId (GGGG_PP) para ver si viaja solo o acompañado
    datos["GroupId"] = datos["PassengerId"].str.split("_").str[0]
    conteo_grupo = datos["GroupId"].value_counts()
    datos["GroupSize"] = datos["GroupId"].map(conteo_grupo)
    datos["IsAlone"] = (datos["GroupSize"] == 1).astype(int)

    # Si falta HomePlanet pero alguien del mismo grupo lo tiene, se completa con ese valor
    planeta_por_grupo = (
        datos.dropna(subset=["HomePlanet"])
        .groupby("GroupId")["HomePlanet"]
        .first()
    )
    datos["HomePlanet"] = datos["HomePlanet"].fillna(datos["GroupId"].map(planeta_por_grupo))

    # Consistencia entre CryoSleep y gastos a bordo
    gasto_parcial = datos[COLS_GASTO].sum(axis=1, min_count=1)
    datos.loc[datos["CryoSleep"].isna() & (gasto_parcial > 0), "CryoSleep"] = False
    datos.loc[datos["CryoSleep"].isna() & (gasto_parcial == 0), "CryoSleep"] = True

    for col in COLS_GASTO:
        datos.loc[datos["CryoSleep"] == True, col] = datos.loc[datos["CryoSleep"] == True, col].fillna(0.0)

    # Variables nuevas de gasto
    datos["TotalSpend"] = datos[COLS_GASTO].fillna(0.0).sum(axis=1)
    datos["HasSpent"] = (datos["TotalSpend"] > 0).astype(int)

    # Separar Cabin en cubierta, numero y lado de la nave
    cabina = datos["Cabin"].str.split("/", expand=True)
    datos["Deck"] = cabina[0]
    datos["CabinNum"] = pd.to_numeric(cabina[1], errors="coerce")
    datos["Side"] = cabina[2]

    # Pasar booleanos a 0 y 1
    for col in ["CryoSleep", "VIP"]:
        datos[col] = datos[col].fillna(False).astype(int)

    # Quitar columnas de texto libre o identificadores que no generalizan
    datos = datos.drop(columns=["PassengerId", "Name", "Cabin", "GroupId"])

    return datos


def preparar_datos(guardar=True):
    df_train, df_test, _ = load_data()

    test_ids = df_test[["PassengerId"]].copy()
    y = df_train[TARGET].astype(int)
    X = df_train.drop(columns=[TARGET])

    X = limpiar_y_crear_variables(X)
    X_test = limpiar_y_crear_variables(df_test)

    # Suavizar la asimetria de los gastos con log(1 + x)
    cols_log = COLS_GASTO + ["TotalSpend"]
    for col in cols_log:
        X[col] = np.log1p(X[col])
        X_test[col] = np.log1p(X_test[col])

    # Dividir antes de imputar medianas o escalar para no filtrar informacion de validacion
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    cols_numericas = [c for c in X_train.columns if c not in COLS_CATEGORICAS]

    # Imputacion calculada solo sobre train
    for col in cols_numericas:
        mediana = X_train[col].median()
        X_train[col] = X_train[col].fillna(mediana)
        X_val[col] = X_val[col].fillna(mediana)
        X_test[col] = X_test[col].fillna(mediana)

    for col in COLS_CATEGORICAS:
        moda = X_train[col].mode()[0]
        X_train[col] = X_train[col].fillna(moda)
        X_val[col] = X_val[col].fillna(moda)
        X_test[col] = X_test[col].fillna(moda)

    # One-hot encoding manteniendo nombres de columnas legibles
    X_train = pd.get_dummies(X_train, columns=COLS_CATEGORICAS, dtype=int)
    X_val = pd.get_dummies(X_val, columns=COLS_CATEGORICAS, dtype=int)
    X_test = pd.get_dummies(X_test, columns=COLS_CATEGORICAS, dtype=int)

    # Asegurar exactamente las mismas columnas en los tres conjuntos
    X_val = X_val.reindex(columns=X_train.columns, fill_value=0)
    X_test = X_test.reindex(columns=X_train.columns, fill_value=0)

    # Escalar variables numericas (importante para Regresion Logistica y KNN)
    escalador = RobustScaler()
    X_train[cols_numericas] = escalador.fit_transform(X_train[cols_numericas])
    X_val[cols_numericas] = escalador.transform(X_val[cols_numericas])
    X_test[cols_numericas] = escalador.transform(X_test[cols_numericas])

    if guardar:
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
        X_train.to_csv(PROCESSED_DATA_DIR / "X_train.csv", index=False)
        X_val.to_csv(PROCESSED_DATA_DIR / "X_val.csv", index=False)
        y_train.to_frame(name=TARGET).to_csv(PROCESSED_DATA_DIR / "y_train.csv", index=False)
        y_val.to_frame(name=TARGET).to_csv(PROCESSED_DATA_DIR / "y_val.csv", index=False)
        X_test.to_csv(PROCESSED_DATA_DIR / "X_test.csv", index=False)
        test_ids.to_csv(PROCESSED_DATA_DIR / "test_ids.csv", index=False)

    return X_train, X_val, y_train, y_val, X_test, test_ids


def cargar_datos_procesados():
    X_train = pd.read_csv(PROCESSED_DATA_DIR / "X_train.csv")
    X_val = pd.read_csv(PROCESSED_DATA_DIR / "X_val.csv")
    y_train = pd.read_csv(PROCESSED_DATA_DIR / "y_train.csv")[TARGET]
    y_val = pd.read_csv(PROCESSED_DATA_DIR / "y_val.csv")[TARGET]
    X_test = pd.read_csv(PROCESSED_DATA_DIR / "X_test.csv")
    test_ids = pd.read_csv(PROCESSED_DATA_DIR / "test_ids.csv")
    return X_train, X_val, y_train, y_val, X_test, test_ids


if __name__ == "__main__":
    X_train, X_val, y_train, y_val, X_test, _ = preparar_datos(guardar=True)
    print(f"Listo -> X_train: {X_train.shape}, X_val: {X_val.shape}, X_test: {X_test.shape}")