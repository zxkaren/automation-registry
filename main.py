from datetime import datetime
from pathlib import Path
from typing import Any

from decouple import config
from flask import Flask, redirect, render_template, request, url_for
from api.routes import api_blueprint

from jobs import start_scheduler
from services.db_service import (
    create_project,
    get_current_projects,
    get_project_by_id,
    initialize_storage,
    update_project,
)
from utils.calculation import build_project_payload


app = Flask(__name__)
app.json.ensure_ascii = False
app.register_blueprint(api_blueprint)
app.secret_key = config("SECRET_KEY", default="automation-registry-secret-key")


def convert_to_float(value: Any) -> float:
    """
    Resumo:
        Converte valores diversos para float de forma segura.

    Parâmetros:
        value: valor recebido para conversão.

    Retorno:
        Retorna o valor convertido para float.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def parse_registered_at(registered_at: str) -> datetime:
    """
    Resumo:
        Converte a data de registro em texto para objeto datetime.

    Parâmetros:
        registered_at: data do registro no formato DD/MM/AAAA HH:MM:SS.

    Retorno:
        Retorna um objeto datetime.
    """
    try:
        return datetime.strptime(registered_at, "%d/%m/%Y %H:%M:%S")
    except (TypeError, ValueError):
        return datetime.min


def build_dashboard_metrics(projects: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Resumo:
        Monta os indicadores principais da tela inicial.

    Parâmetros:
        projects: lista de projetos consolidados.

    Retorno:
        Retorna um dicionário com as métricas do dashboard.
    """
    annual_hours_target = config("ANNUAL_HOURS_TARGET", cast=float, default=35000.0)

    total_registered = len(projects)
    total_active = sum(
        1 for project in projects
        if str(project.get("status", "")).lower() == "ativo"
    )

    total_saved_hours = sum(
        convert_to_float(project.get("saved_hours_total", 0))
        for project in projects
        if str(project.get("status", "")).lower() == "ativo"
    )

    remaining_hours_target = max(annual_hours_target - total_saved_hours, 0)

    return {
        "total_registered": total_registered,
        "total_active": total_active,
        "total_saved_hours": round(total_saved_hours, 2),
        "remaining_hours_target": round(remaining_hours_target, 2),
    }


def sort_projects(
    projects: list[dict[str, Any]],
    sort_by: str,
    order: str,
) -> list[dict[str, Any]]:
    """
    Resumo:
        Ordena os projetos conforme os filtros selecionados pelo usuário.

    Parâmetros:
        projects: lista de projetos consolidados.
        sort_by: campo escolhido para ordenação.
        order: direção da ordenação.

    Retorno:
        Retorna a lista ordenada.
    """
    reverse_order = order == "desc"

    text_fields = {"project_name", "client_name", "status"}
    numeric_fields = {"saved_hours_total"}
    date_fields = {"registered_at"}

    if sort_by in text_fields:
        return sorted(
            projects,
            key=lambda project: str(project.get(sort_by, "")).lower(),
            reverse=reverse_order,
        )

    if sort_by in numeric_fields:
        return sorted(
            projects,
            key=lambda project: convert_to_float(project.get(sort_by, 0)),
            reverse=reverse_order,
        )

    if sort_by in date_fields:
        return sorted(
            projects,
            key=lambda project: parse_registered_at(str(project.get("registered_at", ""))),
            reverse=reverse_order,
        )

    return sorted(
        projects,
        key=lambda project: parse_registered_at(str(project.get("registered_at", ""))),
        reverse=True,
    )


@app.route("/", methods=["GET"])
def index() -> str:
    """
    Resumo:
        Exibe a página inicial com dashboard, ordenação e listagem dos projetos.

    Parâmetros:
        Nenhum diretamente. Os filtros são recebidos por query string.

    Retorno:
        Retorna o HTML da página inicial.
    """
    projects = get_current_projects()

    sort_by = request.args.get("sort_by", "registered_at")
    order = request.args.get("order", "desc")

    dashboard_metrics = build_dashboard_metrics(projects=projects)
    sorted_projects = sort_projects(projects=projects, sort_by=sort_by, order=order)

    return render_template(
        "index.html",
        projects=sorted_projects,
        dashboard_metrics=dashboard_metrics,
        current_sort_by=sort_by,
        current_order=order,
    )


@app.route("/project/new", methods=["GET", "POST"])
def new_project() -> str:
    """
    Resumo:
        Exibe o formulário de cadastro e processa a criação de um novo projeto.

    Parâmetros:
        Nenhum diretamente. Os dados são recebidos pelo request da aplicação web.

    Retorno:
        Retorna o HTML do formulário ou redireciona para a página inicial.
    """
    if request.method == "POST":
        form_data = request.form.to_dict(flat=True)
        registered_by = form_data.get("registered_by", "").strip()
        payload = build_project_payload(form_data=form_data)
        create_project(payload=payload, registered_by=registered_by)
        return redirect(url_for("index"))

    return render_template("form.html", project=None, action_url=url_for("new_project"))


@app.route("/project/<project_id>", methods=["GET"])
def project_details(project_id: str) -> str:
    """
    Resumo:
        Exibe os detalhes do projeto com base na última versão registrada.

    Parâmetros:
        project_id: identificador lógico do projeto.

    Retorno:
        Retorna o HTML da página de detalhes do projeto.
    """
    project = get_project_by_id(project_id=project_id)
    return render_template("details.html", project=project)


@app.route("/project/<project_id>/edit", methods=["GET", "POST"])
def edit_project(project_id: str) -> str:
    """
    Resumo:
        Exibe o formulário de edição e registra uma nova versão do projeto mantendo o mesmo UUID lógico.

    Parâmetros:
        project_id: identificador lógico do projeto.

    Retorno:
        Retorna o HTML do formulário ou redireciona para a página inicial.
    """
    current_project = get_project_by_id(project_id=project_id)

    if request.method == "POST":
        form_data = request.form.to_dict(flat=True)
        registered_by = form_data.get("registered_by", "").strip()
        payload = build_project_payload(form_data=form_data)
        update_project(
            project_id=project_id,
            payload=payload,
            registered_by=registered_by,
            action_type="updated",
        )
        return redirect(url_for("index"))

    return render_template(
        "form.html",
        project=current_project,
        action_url=url_for("edit_project", project_id=project_id),
    )


@app.route("/project/<project_id>/delete", methods=["POST"])
def delete_project(project_id: str) -> Any:
    """
    Resumo:
        Realiza a exclusão lógica do projeto registrando nova versão com status inativo.

    Parâmetros:
        project_id: identificador lógico do projeto.

    Retorno:
        Redireciona para a página inicial.
    """
    current_project = get_project_by_id(project_id=project_id)

    payload = {
        "project_name": current_project["project_name"],
        "client_name": current_project["client_name"],
        "technologies": current_project["technologies"],
        "status": config("DEFAULT_STATUS_INACTIVE", default="inativo"),
        "hours_before": float(current_project["hours_before"]),
        "hours_now": float(current_project["hours_now"]),
        "people_count": int(current_project["people_count"]),
        "monthly_frequency": int(current_project["monthly_frequency"]),
        "production_start_date": current_project["production_start_date"],
        "hours_before_total": float(current_project["hours_before_total"]),
        "hours_now_total": float(current_project["hours_now_total"]),
        "saved_hours_total": float(current_project["saved_hours_total"]),
        "saved_hours_percentage": float(current_project["saved_hours_percentage"]),
    }

    update_project(
        project_id=project_id,
        payload=payload,
        registered_by="system",
        action_type="inactivated",
    )
    return redirect(url_for("index"))


if __name__ == "__main__":
    base_dir = Path(config("BASE_DIR", default="."))
    initialize_storage(base_dir=base_dir)
    start_scheduler()
    app.run(
        host=config("APP_HOST", default="127.0.0.1"),
        port=config("APP_PORT", cast=int, default=5000),
        debug=config("APP_DEBUG", cast=bool, default=True),
    )