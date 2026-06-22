from datetime import datetime
from pathlib import Path

import pandas as pd

from services.db_service import get_connection


def parse_registered_at(value: str) -> datetime:
    """
    Resumo:
        Converte o texto da data de registro para datetime.

    Parâmetros:
        value: data no formato DD/MM/AAAA HH:MM:SS.

    Retorno:
        Retorna um objeto datetime.
    """
    return datetime.strptime(value, "%d/%m/%Y %H:%M:%S")


def parse_production_start_date(value: str) -> datetime.date:
    """
    Resumo:
        Converte o texto da data de início em produção para date.

    Parâmetros:
        value: data no formato YYYY-MM-DD.

    Retorno:
        Retorna um objeto date.
    """
    return datetime.strptime(value, "%Y-%m-%d").date()


def migrate_csv_to_mysql() -> None:
    """
    Resumo:
        Migra os dados do arquivo CSV para as tabelas projects e project_versions no MySQL.

    Parâmetros:
        Nenhum.

    Retorno:
        Nenhum.
    """
    csv_path = Path("data/projects_history.csv")

    if not csv_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {csv_path}")

    dataframe = pd.read_csv(csv_path, encoding="utf-8-sig")

    if dataframe.empty:
        print("O CSV está vazio. Nenhum dado foi migrado.")
        return

    connection = get_connection()
    cursor = connection.cursor()

    try:
        print("Iniciando migração do CSV para o MySQL...")

        cursor.execute("DELETE FROM project_versions;")
        cursor.execute("DELETE FROM projects;")
        connection.commit()

        unique_projects = (
            dataframe[["project_id", "registered_at"]]
            .sort_values(by="registered_at")
            .drop_duplicates(subset=["project_id"], keep="first")
        )

        insert_project_query = """
            INSERT INTO projects (
                project_uuid,
                created_at
            )
            VALUES (%s, %s)
        """

        for _, row in unique_projects.iterrows():
            cursor.execute(
                insert_project_query,
                (
                    row["project_id"],
                    parse_registered_at(str(row["registered_at"])),
                ),
            )

        connection.commit()

        cursor.execute("SELECT id, project_uuid FROM projects;")
        project_rows = cursor.fetchall()

        project_mapping = {
            project_uuid: project_db_id
            for project_db_id, project_uuid in project_rows
        }

        insert_version_query = """
            INSERT INTO project_versions (
                project_id,
                project_name,
                client_name,
                technologies,
                status,
                hours_before,
                hours_now,
                people_count,
                monthly_frequency,
                production_start_date,
                hours_before_total,
                hours_now_total,
                saved_hours_total,
                saved_hours_percentage,
                registered_by,
                registered_at,
                action_type
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for _, row in dataframe.iterrows():
            project_uuid = row["project_id"]
            project_db_id = project_mapping[project_uuid]

            cursor.execute(
                insert_version_query,
                (
                    project_db_id,
                    row["project_name"],
                    row["client_name"],
                    row["technologies"],
                    row["status"],
                    float(row["hours_before"]),
                    float(row["hours_now"]),
                    int(row["people_count"]),
                    int(row["monthly_frequency"]),
                    parse_production_start_date(str(row["production_start_date"])),
                    float(row["hours_before_total"]),
                    float(row["hours_now_total"]),
                    float(row["saved_hours_total"]),
                    float(row["saved_hours_percentage"]),
                    row["registered_by"],
                    parse_registered_at(str(row["registered_at"])),
                    row["action_type"],
                ),
            )

        connection.commit()

        print("Migração concluída com sucesso.")
        print(f"Projetos únicos migrados: {len(unique_projects)}")
        print(f"Versões migradas: {len(dataframe)}")

    except Exception as error:
        connection.rollback()
        print("Erro durante a migração.")
        print(error)
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    migrate_csv_to_mysql()