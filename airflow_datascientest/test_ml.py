import pandas as pd
from sklearn.model_selection import cross_val_score
from joblib import dump
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BEST_MODEL_PATH = os.path.join(BASE_DIR, 'app/clean_data', 'best_model.pickle')

FEATURES_PATH = "/opt/airflow_datascientest/app/clean_data/features.csv"
TARGET_PATH = "/opt/airflow_datascientest/app/clean_data/target.csv"
PATH_TO_DATA= os.path.join(BASE_DIR, 'app/clean_data/fulldata.csv')


def load_data():
    X = pd.read_csv(FEATURES_PATH)
    y = pd.read_csv(TARGET_PATH).squeeze()
    return X, y


def compute_model_score(model):
    X, y = load_data()

    cross_validation = cross_val_score(
        model,
        X,
        y,
        cv=3,
        scoring='neg_mean_squared_error'
    )

    return cross_validation.mean()


def train_and_save_model(model, path_to_model):
    X, y = load_data()

    model.fit(X, y)


    print(str(model), 'saved at', path_to_model)
    dump(model, path_to_model)

def prepare_data(path_to_data= PATH_TO_DATA):
    # reading data
    df = pd.read_csv(path_to_data)
    # ordering data according to city and date
    df = df.sort_values(['city', 'date'], ascending=True)

    dfs = []

    for c in df['city'].unique():
        df_temp = df[df['city'] == c]

        # creating target
        df_temp.loc[:, 'target'] = df_temp['temperature'].shift(1)

        # creating features
        for i in range(1, 10):
            df_temp.loc[:, 'temp_m-{}'.format(i)
                        ] = df_temp['temperature'].shift(-i)

        # deleting null values
        df_temp = df_temp.dropna()

        dfs.append(df_temp)

    # concatenating datasets
    df_final = pd.concat(
        dfs,
        axis=0,
        ignore_index=False
    )

    # deleting date variable
    df_final = df_final.drop(['date'], axis=1)

    # creating dummies for city variable
    df_final = pd.get_dummies(df_final)

    features = df_final.drop(['target'], axis=1)
    target = df_final['target']

    #return features, target
    features.to_csv("/opt/airflow_datascientest/app/clean_data/features.csv", index=False)
    target.to_csv("/opt/airflow_datascientest/app/clean_data/target.csv", index=False)

    return "/opt/airflow_datascientest/app/clean_data/features.csv"