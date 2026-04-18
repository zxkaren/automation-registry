import csv
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from decouple import config


CSV_COLUMNS = [
    "project_id",
    "project_name",
    "client_name",
    "technologies",
    "status",
    "hours_before",
    "hours_now",
    "people_count",
    "monthly_frequency",
    "production_start_date",
    "hours_before_total",
    "hours_now_total",
    "saved_hours_total",
    "saved_hours_percentage",
    "registered_by",
    "registered_at",
    "action_type",
]


def get_csv_path() -> Path:
    """
    Resumo:
        Monta o caminho absoluto do arquivo CSV principal com base nas configurações do projeto.

    Parâmetros:
        Nenhum.

    Retorno:
        Retorna o caminho do CSV principal.
    """
    base_dir = Path(config("BASE_DIR", default="."))
    data_dir = base_dir / config("DATA_DIR", default="data")
    csv_file_name = config("CSV_FILE_NAME", default="projects_history.csv")
    return data_dir / csv_file_name


def initialize_storage(base_dir: Path) -> None:
    """
    Resumo:
        Garante a criação das pastas necessárias e do arquivo CSV com cabeçalho.

    Parâmetros:
        base_dir: diretório base do projeto.

    Retorno:
        Nenhum.
    """
    data_dir = base_dir / config("DATA_DIR", default="data")
    report_dir = base_dir / config("REPORT_DIR", default="data/reports")
    csv_path = data_dir / config("CSV_FILE_NAME", default="projects_history.csv")

    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    if not csv_path.exists():
        with csv_path.open(mode="w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS, delimiter=",")
            writer.writeheader()


def append_row(row_data: dict[str, Any]) -> None:
    """
    Resumo:
        Adiciona uma nova linha ao CSV histórico.

    Parâmetros:
        row_data: dicionário com os dados da linha a ser persistida.

    Retorno:
        Nenhum.
    """
    csv_path = get_csv_path()

    with csv_path.open(mode="a", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS, delimiter=",")
        writer.writerow(row_data)


def create_project(payload: dict[str, Any], registered_by: str) -> str:
    """
    Resumo:
        Cria um novo projeto com ID único e registra a primeira versão no CSV.

    Parâmetros:
        payload: dados de negócio do projeto.
        registered_by: nome da pessoa que registrou a automação.

    Retorno:
        Retorna o ID do projeto criado.
    """
    project_id = str(uuid.uuid4())
    registered_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    row_data = {
        "project_id": project_id,
        "project_name": payload["project_name"],
        "client_name": payload["client_name"],
        "technologies": payload["technologies"],
        "status": payload["status"],
        "hours_before": payload["hours_before"],
        "hours_now": payload["hours_now"],
        "people_count": payload["people_count"],
        "monthly_frequency": payload["monthly_frequency"],
        "production_start_date": payload["production_start_date"],
        "hours_before_total": payload["hours_before_total"],
        "hours_now_total": payload["hours_now_total"],
        "saved_hours_total": payload["saved_hours_total"],
        "saved_hours_percentage": payload["saved_hours_percentage"],
        "registered_by": registered_by,
        "registered_at": registered_at,
        "action_type": "created",
    }

    append_row(row_data=row_data)
    return project_id


def update_project(
    project_id: str,
    payload: dict[str, Any],
    registered_by: str,
    action_type: str,
) -> None:
    """
    Resumo:
        Registra uma nova versão de um projeto existente mantendo o mesmo ID.

    Parâmetros:
        project_id: identificador único do projeto.
        payload: dados atualizados do projeto.
        registered_by: nome da pessoa responsável pela alteração.
        action_type: tipo da ação executada.

    Retorno:
        Nenhum.
    """
    registered_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    row_data = {
        "project_id": project_id,
        "project_name": payload["project_name"],
        "client_name": payload["client_name"],
        "technologies": payload["technologies"],
        "status": payload["status"],
        "hours_before": payload["hours_before"],
        "hours_now": payload["hours_now"],
        "people_count": payload["people_count"],
        "monthly_frequency": payload["monthly_frequency"],
        "production_start_date": payload["production_start_date"],
        "hours_before_total": payload["hours_before_total"],
        "hours_now_total": payload["hours_now_total"],
        "saved_hours_total": payload["saved_hours_total"],
        "saved_hours_percentage": payload["saved_hours_percentage"],
        "registered_by": registered_by,
        "registered_at": registered_at,
        "action_type": action_type,
    }

    append_row(row_data=row_data)


def load_history() -> pd.DataFrame:
    """
    Resumo:
        Carrega todo o histórico do CSV em um DataFrame pandas.

    Parâmetros:
        Nenhum.

    Retorno:
        Retorna um DataFrame com o histórico completo.
    """
    csv_path = get_csv_path()

    if not csv_path.exists():
        return pd.DataFrame(columns=CSV_COLUMNS)

    dataframe = pd.read_csv(csv_path, encoding="utf-8-sig")
    if dataframe.empty:
        return pd.DataFrame(columns=CSV_COLUMNS)

    dataframe["registered_at_sort"] = pd.to_datetime(
        dataframe["registered_at"],
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce",
    )
    return dataframe


def get_current_projects() -> list[dict[str, Any]]:
    """
    Resumo:
        Retorna apenas a última versão registrada de cada projeto.

    Parâmetros:
        Nenhum.

    Retorno:
        Retorna uma lista de projetos consolidados pela última versão do ID.
    """
    dataframe = load_history()

    if dataframe.empty:
        return []

    latest_dataframe = (
        dataframe.sort_values(by=["project_id", "registered_at_sort"])
        .groupby("project_id", as_index=False)
        .tail(1)
        .sort_values(by="project_name")
    )

    if "registered_at_sort" in latest_dataframe.columns:
        latest_dataframe = latest_dataframe.drop(columns=["registered_at_sort"])

    return latest_dataframe.to_dict(orient="records")


def get_project_by_id(project_id: str) -> dict[str, Any]:
    """
    Resumo:
        Retorna a última versão de um projeto específico pelo ID.

    Parâmetros:
        project_id: identificador único do projeto.

    Retorno:
        Retorna um dicionário com os dados do projeto.
    """
    projects = get_current_projects()

    for project in projects:
        if project["project_id"] == project_id:
            return project

    return {}