import pandas as pd
import pandas as pd

from src.config import TRAIN_PATH, TEST_PATH, SUBMISSION_PATH


def load_data():
    df_train = pd.read_csv(TRAIN_PATH)
    df_test = pd.read_csv(TEST_PATH)
    df_submission= pd.read_csv(SUBMISSION_PATH)

    return df_train, df_test, df_submission