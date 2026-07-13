from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.utils.task_group import TaskGroup
from airflow.utils.dates import days_ago
from airflow.operators.python import PythonOperator
import datetime
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from etl import *
from test_ml import *


def failed_task():
    raise Exception('This task did not work!')

with DAG(
    dag_id='exam_airflow_pl',
    description='My DAG that will try but fail',
    tags=['exaù', 'datascientest'],
    schedule_interval=None,
    default_args={
        'owner': 'airflow',
        'start_date': days_ago(0, minute=1),
    },
    catchup=False
) as my_dag:

    start = EmptyOperator(task_id="start")

    with TaskGroup("group_1") as group_1:

        extract = PythonOperator(
            task_id="extract_weather_data",
            python_callable=extract_weather_data,
    op_args=[
        ['paris', 'london', 'new york'],
        datetime.now()
    ]
)

    with TaskGroup("group_2") as group_2:

        transform = PythonOperator(
            task_id="transform_weather_data",
            python_callable=transform_data_into_csv
        )

    with TaskGroup("group_3") as group_3:

        transorm_full_data = PythonOperator(
            task_id="transform_full_data",
            python_callable=transform_data_into_csv_full_data
        )
    with TaskGroup("group_4_branch") as group_4:
         
        lr_score = PythonOperator(
            task_id="compute_lr_score",
            python_callable=compute_model_score,
            op_args=[LinearRegression()]
            )
         
        dt_score = PythonOperator(
            task_id="compute_dt_score",
            python_callable=compute_model_score,
            op_args=[DecisionTreeRegressor()]
        )
        train_model_task = PythonOperator(
            task_id="train_and_save_model",
            python_callable=train_and_save_model,
            op_args=[LinearRegression(), BEST_MODEL_PATH]       
        )

        # 3. préparation data
        prepare = PythonOperator(
            task_id="prepare_data",
            python_callable=prepare_data,
            op_args=["/opt/airflow_datascientest/app/clean_data/fulldata.csv"]
        
        )        
        
    with TaskGroup("group_5") as group_5:

        end = EmptyOperator(task_id="end")

    start >> group_1
    group_1 >> group_2
    group_1 >> group_3
    group_3 >> group_4
    group_4 >> group_5
    group_2 >> group_5