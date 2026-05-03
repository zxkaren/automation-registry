from datetime import datetime
from typing import Any, Dict, List, Tuple

from decouple import config


REQUIRED_PROJECT_FIELDS = {
    "project_name",
    "client_name",
    "technologies",
    "status",
    "hours_before",
    "hours_now",
    "people_count",
    "monthly_frequency",
    "production_start_date",
    "registered_by",
}

EDITABLE_PROJECT_FIELDS = {
    "project_name",
    "client_name",
    "technologies",
    "status",
    "hours_before",
    "hours_now",
    "people_count",
    "monthly_frequency",
    "production_start_date",
    "registered_by",
}


def is_empty_value(value: Any) -> bool:
    """
    Resumo:
        Verifica se um valor está vazio ou ausente.

    Parâmetros:
        value (Any): Valor recebido para validação.

    Retorno:
        bool: True quando o valor está vazio, False quando possui conteúdo.
    """
    return value is None or str(value).strip() == ""


def is_valid_float(value: Any) -> bool:
    """
    Resumo:
        Verifica se um valor pode ser convertido para número decimal.

    Parâmetros:
        value (Any): Valor recebido para validação.

    Retorno:
        bool: True quando o valor pode ser convertido para float, False quando não pode.
    """
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def is_valid_integer(value: Any) -> bool:
    """
    Resumo:
        Verifica se um valor pode ser convertido para número inteiro.

    Parâmetros:
        value (Any): Valor recebido para validação.

    Retorno:
        bool: True quando o valor pode ser convertido para int, False quando não pode.
    """
    try:
        int(value)
        return True
    except (TypeError, ValueError):
        return False


def is_valid_date(value: Any) -> bool:
    """
    Resumo:
        Verifica se uma data está no formato esperado pela API.

    Parâmetros:
        value (Any): Valor recebido para validação.

    Retorno:
        bool: True quando a data está no formato AAAA-MM-DD, False quando está inválida.
    """
    try:
        datetime.strptime(str(value), "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


def get_allowed_statuses() -> set[str]:
    """
    Resumo:
        Retorna os status permitidos para cadastro e atualização de projetos.

    Parâmetros:
        Nenhum.

    Retorno:
        set[str]: Conjunto com os status permitidos pela aplicação.
    """
    active_status = config("DEFAULT_STATUS_ACTIVE", default="ativo").strip().lower()
    inactive_status = config("DEFAULT_STATUS_INACTIVE", default="inativo").strip().lower()

    return {active_status, inactive_status}


def normalize_project_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Resumo:
        Normaliza o payload recebido pela API para uso nas regras de negócio.

    Parâmetros:
        payload (Dict[str, Any]): Dados recebidos no corpo da requisição.

    Retorno:
        Dict[str, Any]: Dados normalizados para criação ou atualização do projeto.
    """
    return {
        "project_name": str(payload.get("project_name", "")).strip(),
        "client_name": str(payload.get("client_name", "")).strip(),
        "technologies": str(payload.get("technologies", "")).strip(),
        "status": str(payload.get("status", "")).strip().lower(),
        "hours_before": str(payload.get("hours_before", "")).strip(),
        "hours_now": str(payload.get("hours_now", "")).strip(),
        "people_count": str(payload.get("people_count", "")).strip(),
        "monthly_frequency": str(payload.get("monthly_frequency", "")).strip(),
        "production_start_date": str(payload.get("production_start_date", "")).strip(),
        "registered_by": str(payload.get("registered_by", "")).strip(),
    }


def normalize_partial_project_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Resumo:
        Normaliza apenas os campos enviados para atualização parcial de projeto.

    Parâmetros:
        payload (Dict[str, Any]): Dados recebidos no corpo da requisição.

    Retorno:
        Dict[str, Any]: Dados normalizados contendo somente os campos enviados.
    """
    normalized_payload: Dict[str, Any] = {}

    for field_name, field_value in payload.items():
        if field_name not in EDITABLE_PROJECT_FIELDS:
            continue

        if field_name == "status":
            normalized_payload[field_name] = str(field_value).strip().lower()
            continue

        normalized_payload[field_name] = str(field_value).strip()

    return normalized_payload


def validate_project_payload(payload: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Resumo:
        Valida os dados recebidos para criação de projeto pela API.

    Parâmetros:
        payload (Dict[str, Any]): Dados recebidos no corpo da requisição.

    Retorno:
        Tuple[bool, List[str], Dict[str, Any]]:
            Retorna se o payload é válido, a lista de erros e os dados normalizados.
    """
    errors: List[str] = []
    normalized_payload = normalize_project_payload(payload=payload)

    missing_fields = [
        field_name
        for field_name in REQUIRED_PROJECT_FIELDS
        if is_empty_value(normalized_payload.get(field_name))
    ]

    if missing_fields:
        errors.append(f"Campos obrigatórios ausentes ou vazios: {', '.join(missing_fields)}.")

    if not is_valid_float(normalized_payload.get("hours_before")):
        errors.append("O campo hours_before deve ser numerico.")

    if not is_valid_float(normalized_payload.get("hours_now")):
        errors.append("O campo hours_now deve ser numerico.")

    if not is_valid_integer(normalized_payload.get("people_count")):
        errors.append("O campo people_count deve ser um numero inteiro.")

    if not is_valid_integer(normalized_payload.get("monthly_frequency")):
        errors.append("O campo monthly_frequency deve ser um numero inteiro.")

    if not is_valid_date(normalized_payload.get("production_start_date")):
        errors.append("O campo production_start_date deve estar no formato AAAA-MM-DD.")

    if normalized_payload.get("status") not in get_allowed_statuses():
        errors.append("O campo status deve ser ativo ou inativo.")

    return len(errors) == 0, errors, normalized_payload


def validate_project_partial_payload(
    payload: Dict[str, Any],
) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Resumo:
        Valida os dados recebidos para atualização parcial de projeto pela API.

    Parâmetros:
        payload (Dict[str, Any]): Dados recebidos no corpo da requisição.

    Retorno:
        Tuple[bool, List[str], Dict[str, Any]]:
            Retorna se o payload é válido, a lista de erros e os dados normalizados.
    """
    errors: List[str] = []
    normalized_payload = normalize_partial_project_payload(payload=payload)

    invalid_fields = [
        field_name
        for field_name in payload.keys()
        if field_name not in EDITABLE_PROJECT_FIELDS
    ]

    if invalid_fields:
        errors.append(f"Campos não permitidos para atualização: {', '.join(invalid_fields)}.")

    if not normalized_payload:
        errors.append("Nenhum campo válido foi enviado para atualização.")

    if is_empty_value(normalized_payload.get("registered_by")):
        errors.append("O campo registered_by é obrigatório para atualização.")

    for field_name, field_value in normalized_payload.items():
        if is_empty_value(field_value):
            errors.append(f"O campo {field_name} não pode ser vazio.")

    if "hours_before" in normalized_payload and not is_valid_float(normalized_payload.get("hours_before")):
        errors.append("O campo hours_before deve ser numerico.")

    if "hours_now" in normalized_payload and not is_valid_float(normalized_payload.get("hours_now")):
        errors.append("O campo hours_now deve ser numerico.")

    if "people_count" in normalized_payload and not is_valid_integer(normalized_payload.get("people_count")):
        errors.append("O campo people_count deve ser um numero inteiro.")

    if (
        "monthly_frequency" in normalized_payload
        and not is_valid_integer(normalized_payload.get("monthly_frequency"))
    ):
        errors.append("O campo monthly_frequency deve ser um numero inteiro.")

    if (
        "production_start_date" in normalized_payload
        and not is_valid_date(normalized_payload.get("production_start_date"))
    ):
        errors.append("O campo production_start_date deve estar no formato AAAA-MM-DD.")

    if "status" in normalized_payload and normalized_payload.get("status") not in get_allowed_statuses():
        errors.append("O campo status deve ser ativo ou inativo.")

    return len(errors) == 0, errors, normalized_payload