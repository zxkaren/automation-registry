import unicodedata
from typing import Any, Dict, List, Mapping


def remove_accents(value: str) -> str:
    """
    Resumo:
        Remove acentos de um texto para permitir comparações mais flexíveis.

    Parâmetros:
        value (str): Texto recebido para normalização.

    Retorno:
        str: Texto sem acentos.
    """
    normalized_value = unicodedata.normalize("NFKD", value)

    return "".join(
        character
        for character in normalized_value
        if not unicodedata.combining(character)
    )


def normalize_filter_value(value: Any) -> str:
    """
    Resumo:
        Normaliza valores recebidos por filtro para comparação textual.

    Parâmetros:
        value (Any): Valor recebido pela query string ou pelo projeto.

    Retorno:
        str: Valor normalizado em minúsculas, sem acentos e sem espaços nas extremidades.
    """
    text_value = str(value or "").strip().lower()

    return remove_accents(value=text_value)


def filter_projects_by_status(
    projects: List[Dict[str, Any]],
    status: str,
) -> List[Dict[str, Any]]:
    """
    Resumo:
        Filtra projetos pelo status informado.

    Parâmetros:
        projects (List[Dict[str, Any]]): Lista de projetos cadastrados.
        status (str): Status usado no filtro.

    Retorno:
        List[Dict[str, Any]]: Lista de projetos filtrados pelo status.
    """
    normalized_status = normalize_filter_value(status)

    if not normalized_status:
        return projects

    return [
        project
        for project in projects
        if normalize_filter_value(project.get("status")) == normalized_status
    ]


def filter_projects_by_client_name(
    projects: List[Dict[str, Any]],
    client_name: str,
) -> List[Dict[str, Any]]:
    """
    Resumo:
        Filtra projetos pelo nome do cliente usando correspondência parcial.

    Parâmetros:
        projects (List[Dict[str, Any]]): Lista de projetos cadastrados.
        client_name (str): Nome ou parte do nome do cliente usado no filtro.

    Retorno:
        List[Dict[str, Any]]: Lista de projetos filtrados pelo cliente.
    """
    normalized_client_name = normalize_filter_value(client_name)

    if not normalized_client_name:
        return projects

    return [
        project
        for project in projects
        if normalized_client_name in normalize_filter_value(project.get("client_name"))
    ]


def filter_projects_by_technology(
    projects: List[Dict[str, Any]],
    technology: str,
) -> List[Dict[str, Any]]:
    """
    Resumo:
        Filtra projetos por tecnologia usando correspondência parcial.

    Parâmetros:
        projects (List[Dict[str, Any]]): Lista de projetos cadastrados.
        technology (str): Tecnologia usada no filtro.

    Retorno:
        List[Dict[str, Any]]: Lista de projetos filtrados pela tecnologia.
    """
    normalized_technology = normalize_filter_value(technology)

    if not normalized_technology:
        return projects

    return [
        project
        for project in projects
        if normalized_technology in normalize_filter_value(project.get("technologies"))
    ]


def apply_project_filters(
    projects: List[Dict[str, Any]],
    query_args: Mapping[str, Any],
) -> List[Dict[str, Any]]:
    """
    Resumo:
        Aplica os filtros permitidos na listagem de projetos.

    Parâmetros:
        projects (List[Dict[str, Any]]): Lista completa de projetos cadastrados.
        query_args (Mapping[str, Any]): Parâmetros recebidos pela query string.

    Retorno:
        List[Dict[str, Any]]: Lista de projetos após aplicação dos filtros.
    """
    filtered_projects = filter_projects_by_status(
        projects=projects,
        status=query_args.get("status", ""),
    )
    filtered_projects = filter_projects_by_client_name(
        projects=filtered_projects,
        client_name=query_args.get("client_name", ""),
    )
    filtered_projects = filter_projects_by_technology(
        projects=filtered_projects,
        technology=query_args.get("technology", ""),
    )

    return filtered_projects