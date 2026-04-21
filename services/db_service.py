import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Any

import mysql.connector
from decouple import config


def get_connection() -> mysql.connector.MySQLConnection:
    """
    Resumo:
        Cria e retorna uma conexão com o banco de dados MySQL.

    Parâmetros:
        Nenhum.

    Retorno:
        Retorna um objeto de conexão MySQL.
    """
    connection = mysql.connector.connect(
        host=config("DB_HOST", default="127.0.0.1"),
        port=config("DB_PORT", cast=int, default=3306),
        database=config("DB_NAME", default="automation_registry"),
        user=config("DB_USER", default="root"),
        password=config("DB_PASSWORD", default=""),
    )
    return connection


def initialize_storage(base_dir: Path) -> None:
    """
    Resumo:
        Garante a criação das pastas locais necessárias para os relatórios.

    Parâmetros:
        base_dir: diretório base do projeto.

    Retorno:
        Nenhum.
    """
    data_dir = base_dir / config("DATA_DIR", default="data")
    report_dir = base_dir / config("REPORT_DIR", default="data/reports")

    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)


def format_datetime_value(value: Any) -> str:
    """
    Resumo:
        Converte valores datetime para o formato DD/MM/AAAA HH:MM:SS.

    Parâmetros:
        value: valor recebido do banco.

    Retorno:
        Retorna a data formatada em texto.
    """
    if isinstance(value, datetime):
        return value.strftime("%d/%m/%Y %H:%M:%S")

    if isinstance(value, str):
        try:
            parsed_value = datetime.fromisoformat(value)
            return parsed_value.strftime("%d/%m/%Y %H:%M:%S")
        except ValueError:
            return value

    return ""


def format_date_value(value: Any) -> str:
    """
    Resumo:
        Converte valores date para o formato YYYY-MM-DD.

    Parâmetros:
        value: valor recebido do banco.

    Retorno:
        Retorna a data formatada em texto.
    """
    if isinstance(value, date):
        return value.strftime("%Y-%m-%d")

    if isinstance(value, str):
        return value

    return ""


def serialize_project_row(project_row: dict[str, Any]) -> dict[str, Any]:
    """
    Resumo:
        Ajusta os valores vindos do banco para o formato esperado pela aplicação.

    Parâmetros:
        project_row: dicionário bruto retornado pela consulta SQL.

    Retorno:
        Retorna um dicionário pronto para uso na aplicação.
    """
    serialized_row = dict(project_row)

    serialized_row["production_start_date"] = format_date_value(
        serialized_row.get("production_start_date")
    )
    serialized_row["registered_at"] = format_datetime_value(
        serialized_row.get("registered_at")
    )

    return serialized_row


def build_version_row(
    project_db_id: int,
    payload: dict[str, Any],
    registered_by: str,
    registered_at: datetime,
    action_type: str,
) -> tuple[Any, ...]:
    """
    Resumo:
        Monta a tupla de valores para inserção de uma nova versão do projeto.

    Parâmetros:
        project_db_id: identificador interno do projeto no banco.
        payload: dicionário com os dados de negócio do projeto.
        registered_by: nome da pessoa responsável pela ação.
        registered_at: data e hora da ação.
        action_type: tipo da ação executada.

    Retorno:
        Retorna uma tupla com os valores da versão.
    """
    return (
        project_db_id,
        payload["project_name"],
        payload["client_name"],
        payload["technologies"],
        payload["status"],
        float(payload["hours_before"]),
        float(payload["hours_now"]),
        int(payload["people_count"]),
        int(payload["monthly_frequency"]),
        payload["production_start_date"],
        float(payload["hours_before_total"]),
        float(payload["hours_now_total"]),
        float(payload["saved_hours_total"]),
        float(payload["saved_hours_percentage"]),
        registered_by,
        registered_at,
        action_type,
    )


def create_project(payload: dict[str, Any], registered_by: str) -> str:
    """
    Resumo:
        Cria um novo projeto e sua primeira versão no banco de dados.

    Parâmetros:
        payload: dados de negócio do projeto.
        registered_by: nome da pessoa responsável pelo cadastro.

    Retorno:
        Retorna o UUID lógico do projeto criado.
    """
    connection = get_connection()
    cursor = connection.cursor()

    project_uuid = str(uuid.uuid4())
    registered_at = datetime.now()

    insert_project_query = """
        INSERT INTO projects (
            project_uuid,
            created_at
        )
        VALUES (%s, %s)
    """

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

    try:
        cursor.execute(insert_project_query, (project_uuid, registered_at))
        project_db_id = cursor.lastrowid

        version_row = build_version_row(
            project_db_id=project_db_id,
            payload=payload,
            registered_by=registered_by,
            registered_at=registered_at,
            action_type="created",
        )

        cursor.execute(insert_version_query, version_row)
        connection.commit()
        return project_uuid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def update_project(
    project_id: str,
    payload: dict[str, Any],
    registered_by: str,
    action_type: str,
) -> None:
    """
    Resumo:
        Registra uma nova versão de um projeto existente mantendo o mesmo UUID lógico.

    Parâmetros:
        project_id: UUID lógico do projeto.
        payload: dados atualizados do projeto.
        registered_by: nome da pessoa responsável pela alteração.
        action_type: tipo da ação executada.

    Retorno:
        Nenhum.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    registered_at = datetime.now()

    get_project_query = """
        SELECT id
        FROM projects
        WHERE project_uuid = %s
        LIMIT 1
    """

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

    try:
        cursor.execute(get_project_query, (project_id,))
        project_row = cursor.fetchone()

        if not project_row:
            raise ValueError(f"Projeto não encontrado para o UUID: {project_id}")

        version_row = build_version_row(
            project_db_id=int(project_row["id"]),
            payload=payload,
            registered_by=registered_by,
            registered_at=registered_at,
            action_type=action_type,
        )

        cursor.execute(insert_version_query, version_row)
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_current_projects() -> list[dict[str, Any]]:
    """
    Resumo:
        Retorna apenas a última versão registrada de cada projeto.

    Parâmetros:
        Nenhum.

    Retorno:
        Retorna uma lista de dicionários com a visão atual dos projetos.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.project_uuid AS project_id,
            pv.project_name,
            pv.client_name,
            pv.technologies,
            pv.status,
            pv.hours_before,
            pv.hours_now,
            pv.people_count,
            pv.monthly_frequency,
            pv.production_start_date,
            pv.hours_before_total,
            pv.hours_now_total,
            pv.saved_hours_total,
            pv.saved_hours_percentage,
            pv.registered_by,
            pv.registered_at,
            pv.action_type
        FROM (
            SELECT
                id,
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
                action_type,
                ROW_NUMBER() OVER (
                    PARTITION BY project_id
                    ORDER BY registered_at DESC, id DESC
                ) AS row_num
            FROM project_versions
        ) pv
        INNER JOIN projects p
            ON p.id = pv.project_id
        WHERE pv.row_num = 1
        ORDER BY pv.project_name
    """

    try:
        cursor.execute(query)
        projects = cursor.fetchall()
        return [serialize_project_row(project) for project in projects]

    finally:
        cursor.close()
        connection.close()


def get_project_by_id(project_id: str) -> dict[str, Any]:
    """
    Resumo:
        Retorna a última versão de um projeto específico pelo UUID lógico.

    Parâmetros:
        project_id: UUID lógico do projeto.

    Retorno:
        Retorna um dicionário com os dados atuais do projeto.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.project_uuid AS project_id,
            pv.project_name,
            pv.client_name,
            pv.technologies,
            pv.status,
            pv.hours_before,
            pv.hours_now,
            pv.people_count,
            pv.monthly_frequency,
            pv.production_start_date,
            pv.hours_before_total,
            pv.hours_now_total,
            pv.saved_hours_total,
            pv.saved_hours_percentage,
            pv.registered_by,
            pv.registered_at,
            pv.action_type
        FROM project_versions pv
        INNER JOIN projects p
            ON p.id = pv.project_id
        WHERE p.project_uuid = %s
        ORDER BY pv.registered_at DESC, pv.id DESC
        LIMIT 1
    """

    try:
        cursor.execute(query, (project_id,))
        project = cursor.fetchone()
        return serialize_project_row(project) if project else {}

    finally:
        cursor.close()
        connection.close()