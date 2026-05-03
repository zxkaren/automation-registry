import logging
from typing import Any, Tuple

from decouple import config
from flask import Blueprint, Response, request

from api.auth import require_api_token
from api.filters import apply_project_filters
from api.pagination import get_pagination_params, paginate_items
from api.responses import error_response, success_response
from api.schemas import validate_project_payload, validate_project_partial_payload
from services.db_service import (
    create_project,
    get_current_projects,
    get_project_by_id,
    update_project,
)
from utils.calculation import build_project_payload


api_blueprint = Blueprint("api", __name__, url_prefix="/api/v1")


def merge_project_data(
    current_project: dict[str, Any],
    partial_payload: dict[str, Any],
) -> dict[str, Any]:
    """
    Resumo:
        Mescla os dados atuais do projeto com os campos recebidos para atualização parcial.

    Parâmetros:
        current_project (dict[str, Any]): Dados atuais do projeto salvo no banco.
        partial_payload (dict[str, Any]): Campos enviados na requisição PATCH.

    Retorno:
        dict[str, Any]: Dados consolidados para recálculo e atualização do projeto.
    """
    merged_project = {
        "project_name": current_project.get("project_name", ""),
        "client_name": current_project.get("client_name", ""),
        "technologies": current_project.get("technologies", ""),
        "status": current_project.get("status", ""),
        "hours_before": current_project.get("hours_before", 0),
        "hours_now": current_project.get("hours_now", 0),
        "people_count": current_project.get("people_count", 0),
        "monthly_frequency": current_project.get("monthly_frequency", 0),
        "production_start_date": current_project.get("production_start_date", ""),
    }

    for field_name, field_value in partial_payload.items():
        if field_name == "registered_by":
            continue

        merged_project[field_name] = field_value

    return merged_project


def build_inactive_project_payload(current_project: dict[str, Any]) -> dict[str, Any]:
    """
    Resumo:
        Monta o payload necessário para inativar logicamente um projeto.

    Parâmetros:
        current_project (dict[str, Any]): Dados atuais do projeto salvo no banco.

    Retorno:
        dict[str, Any]: Payload consolidado com status inativo.
    """
    inactive_status = config("DEFAULT_STATUS_INACTIVE", default="inativo")

    return {
        "project_name": current_project.get("project_name", ""),
        "client_name": current_project.get("client_name", ""),
        "technologies": current_project.get("technologies", ""),
        "status": inactive_status,
        "hours_before": current_project.get("hours_before", 0),
        "hours_now": current_project.get("hours_now", 0),
        "people_count": current_project.get("people_count", 0),
        "monthly_frequency": current_project.get("monthly_frequency", 0),
        "production_start_date": current_project.get("production_start_date", ""),
        "hours_before_total": current_project.get("hours_before_total", 0),
        "hours_now_total": current_project.get("hours_now_total", 0),
        "saved_hours_total": current_project.get("saved_hours_total", 0),
        "saved_hours_percentage": current_project.get("saved_hours_percentage", 0),
    }


@api_blueprint.get("/health")
def health_check() -> Tuple[Response, int]:
    """
    Resumo:
        Verifica se a API está disponível e respondendo corretamente.

    Parâmetros:
        Nenhum.

    Retorno:
        Tuple[Response, int]: Resposta JSON informando que a API está ativa.
    """
    logging.info("API health check")

    return success_response(
        message="API ativa.",
        data={
            "service": "automation-registry-api",
            "status": "healthy",
        },
        status_code=200,
    )


@api_blueprint.get("/projects")
@require_api_token
def list_projects() -> Tuple[Response, int]:
    """
    Resumo:
        Lista os projetos cadastrados no Automation Registry com suporte a filtros e paginação.

    Parâmetros:
        Nenhum diretamente. Os filtros status, client_name e technology, além de page e limit,
        são recebidos pela query string.

    Retorno:
        Tuple[Response, int]: Resposta JSON com a lista filtrada e paginada de projetos cadastrados.
    """
    projects: list[dict[str, Any]] = get_current_projects()
    filtered_projects = apply_project_filters(
        projects=projects,
        query_args=request.args,
    )

    page, limit = get_pagination_params(query_args=request.args)
    paginated_projects, pagination = paginate_items(
        items=filtered_projects,
        page=page,
        limit=limit,
    )

    logging.info("API projects listed")

    return success_response(
        message="Projetos consultados com sucesso.",
        data=paginated_projects,
        status_code=200,
        pagination=pagination,
    )

@api_blueprint.get("/projects/<project_id>")
@require_api_token
def get_project(project_id: str) -> Tuple[Response, int]:
    """
    Resumo:
        Consulta um projeto específico pelo identificador lógico.

    Parâmetros:
        project_id (str): Identificador lógico do projeto.

    Retorno:
        Tuple[Response, int]: Resposta JSON com os dados do projeto consultado.
    """
    project = get_project_by_id(project_id=project_id)

    if not project:
        logging.info("API project not found")
        return error_response(
            message="Projeto não encontrado.",
            status_code=404,
        )

    logging.info("API project retrieved")

    return success_response(
        message="Projeto consultado com sucesso.",
        data=project,
        status_code=200,
    )

@api_blueprint.post("/projects")
@require_api_token
def create_project_by_api() -> Tuple[Response, int]:
    """
    Resumo:
        Cria um novo projeto no Automation Registry a partir de uma requisição JSON.

    Parâmetros:
        Nenhum diretamente. Os dados são recebidos no corpo da requisição em JSON.

    Retorno:
        Tuple[Response, int]: Resposta JSON com o resultado da criação do projeto.
    """
    request_payload = request.get_json(silent=True)

    if not isinstance(request_payload, dict):
        logging.info("API invalid project payload")
        return error_response(
            message="O corpo da requisicao deve ser um JSON valido.",
            status_code=400,
        )

    is_valid_payload, validation_errors, normalized_payload = validate_project_payload(
        payload=request_payload
    )

    if not is_valid_payload:
        logging.info("API project validation failed")
        return error_response(
            message="Nao foi possível criar o projeto. Verifique os dados enviados.",
            status_code=400,
            errors=validation_errors,
        )

    registered_by = normalized_payload.get("registered_by", "")
    project_payload = build_project_payload(form_data=normalized_payload)

    create_project(
        payload=project_payload,
        registered_by=registered_by,
    )

    logging.info("API project created")

    return success_response(
        message="Projeto criado com sucesso.",
        data=project_payload,
        status_code=201,
    )


@api_blueprint.patch("/projects/<project_id>")
@require_api_token
def update_project_by_api(project_id: str) -> Tuple[Response, int]:
    """
    Resumo:
        Atualiza parcialmente um projeto existente no Automation Registry.

    Parâmetros:
        project_id (str): Identificador lógico do projeto.

    Retorno:
        Tuple[Response, int]: Resposta JSON com os dados atualizados do projeto.
    """
    current_project = get_project_by_id(project_id=project_id)

    if not current_project:
        logging.info("API project not found")
        return error_response(
            message="Projeto não encontrado.",
            status_code=404,
        )

    request_payload = request.get_json(silent=True)

    if not isinstance(request_payload, dict):
        logging.info("API invalid project update payload")
        return error_response(
            message="O corpo da requisicao deve ser um JSON valido.",
            status_code=400,
        )

    is_valid_payload, validation_errors, normalized_payload = validate_project_partial_payload(
        payload=request_payload
    )

    if not is_valid_payload:
        logging.info("API project update validation failed")
        return error_response(
            message="Nao foi possível atualizar o projeto. Verifique os dados enviados.",
            status_code=400,
            errors=validation_errors,
        )

    registered_by = normalized_payload.get("registered_by", "")
    merged_project = merge_project_data(
        current_project=current_project,
        partial_payload=normalized_payload,
    )
    project_payload = build_project_payload(form_data=merged_project)

    update_project(
        project_id=project_id,
        payload=project_payload,
        registered_by=registered_by,
        action_type="updated",
    )

    updated_project = get_project_by_id(project_id=project_id)

    logging.info("API project updated")

    return success_response(
        message="Projeto atualizado com sucesso.",
        data=updated_project,
        status_code=200,
    )


@api_blueprint.delete("/projects/<project_id>")
@require_api_token
def delete_project_by_api(project_id: str) -> Tuple[Response, int]:
    """
    Resumo:
        Inativa logicamente um projeto existente no Automation Registry.

    Parâmetros:
        project_id (str): Identificador lógico do projeto.

    Retorno:
        Tuple[Response, int]: Resposta JSON com os dados do projeto inativado.
    """
    current_project = get_project_by_id(project_id=project_id)

    if not current_project:
        logging.info("API project not found")
        return error_response(
            message="Projeto não encontrado.",
            status_code=404,
        )

    request_payload = request.get_json(silent=True) or {}

    if not isinstance(request_payload, dict):
        logging.info("API invalid project delete payload")
        return error_response(
            message="O corpo da requisicao deve ser um JSON valido.",
            status_code=400,
        )

    registered_by = str(request_payload.get("registered_by", "")).strip()

    if not registered_by:
        logging.info("API project delete validation failed")
        return error_response(
            message="Nao foi possível inativar o projeto. Verifique os dados enviados.",
            status_code=400,
            errors=["O campo registered_by é obrigatório para inativação."],
        )

    project_payload = build_inactive_project_payload(current_project=current_project)

    update_project(
        project_id=project_id,
        payload=project_payload,
        registered_by=registered_by,
        action_type="inactivated",
    )

    inactive_project = get_project_by_id(project_id=project_id)

    logging.info("API project inactivated")

    return success_response(
        message="Projeto inativado com sucesso.",
        data=inactive_project,
        status_code=200,
    )