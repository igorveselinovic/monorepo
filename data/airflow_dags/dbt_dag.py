from datetime import datetime, timedelta
import os

# Operators; we need this to operate!
from airflow.providers.standard.operators.bash import BashOperator

# The DAG object; we'll need this to instantiate a DAG
from airflow.sdk import DAG
with DAG(
    "dbt_dag",
    # These args will get passed on to each operator
    # You can override them on a per-task basis during operator initialization
    default_args={
        "depends_on_past": False,
        "retries": 0,
        "retry_delay": timedelta(minutes=5),
        # 'queue': 'bash_queue',
        # 'pool': 'backfill',
        # 'priority_weight': 10,
        # 'end_date': datetime(2016, 1, 1),
        # 'wait_for_downstream': False,
        # 'execution_timeout': timedelta(seconds=300),
        # 'on_failure_callback': some_function, # or list of functions
        # 'on_success_callback': some_other_function, # or list of functions
        # 'on_retry_callback': another_function, # or list of functions
        # 'sla_miss_callback': yet_another_function, # or list of functions
        # 'on_skipped_callback': another_function, #or list of functions
        # 'trigger_rule': 'all_success'
    },
    description="A DAG that runs dbt",
    schedule=timedelta(hours=1),
    start_date=datetime(2021, 1, 1),
    catchup=False,
    tags=["dbt"],
) as dag:

    project_dir = os.path.expanduser("~/airflow/dbt/android_app_usage_tracker")

    dbt_version_task = BashOperator(
        task_id="dbt_version",
        bash_command="dbt --version",
    )

    dbt_compile_task = BashOperator(
        task_id="dbt_compile",
        bash_command=f"dbt compile --project-dir {project_dir} --select tag:airflow",
    )

    dbt_run_task = BashOperator(
        task_id="dbt_run",
        bash_command=f"dbt run --project-dir {project_dir} --select tag:airflow",
    )

    dbt_test_task = BashOperator(
        task_id="dbt_test",
        bash_command=f"dbt test --project-dir {project_dir} --select tag:airflow",
    )

    dbt_version_task >> dbt_compile_task >> dbt_run_task >> dbt_test_task
