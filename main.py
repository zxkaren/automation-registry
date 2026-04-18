from datetime import datetime
from pathlib import Path
from typing import Any

from decouple import config
from flask import Flask, redirect, render_template, request, url_for

from jobs import start_scheduler
from services.csv_service import (
    create_project,
    get_current_projects,
    get_project_by_id,
    initialize_storage,
    update_project,
)
from utils.calculation import build_project_payload


app = Flask(__name__)
app.secret_key = config("SECRET_KEY", default="automation-registry-secret-key")


@app.route("/", methods=["GET"])
def index() -> str:
    """
    Resumo:
        Exibe a listagem principal dos projetos com base na última versão de cada ID.

    Parâmetros:
        Nenhum.

    Retorno:
        Retorna o HTML da página inicial.
    """
    projects = get_current_projects()
    return render_template("index.html", projects=projects)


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
        project_id: identificador único do projeto.

    Retorno:
        Retorna o HTML da página de detalhes do projeto.
    """
    project = get_project_by_id(project_id=project_id)
    return render_template("details.html", project=project)


@app.route("/project/<project_id>/edit", methods=["GET", "POST"])
def edit_project(project_id: str) -> str:
    """
    Resumo:
        Exibe o formulário de edição e registra uma nova versão do projeto mantendo o mesmo ID.

    Parâmetros:
        project_id: identificador único do projeto.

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
        project_id: identificador único do projeto.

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