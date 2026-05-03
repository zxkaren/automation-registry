from typing import Any, Dict, List, Optional, Tuple

from flask import Response, jsonify


def success_response(
    message: str,
    data: Optional[Any] = None,
    status_code: int = 200,
    pagination: Optional[Dict[str, Any]] = None,
) -> Tuple[Response, int]:
    """
    Resumo:
        Cria uma resposta JSON padronizada para operações executadas com sucesso.

    Parâmetros:
        message (str): Mensagem descritiva sobre o resultado da operação.
        data (Optional[Any]): Dados retornados pela API.
        status_code (int): Código HTTP da resposta.
        pagination (Optional[Dict[str, Any]]): Informações de paginação, quando aplicável.

    Retorno:
        Tuple[Response, int]: Resposta JSON e código HTTP correspondente.
    """
    response_payload: Dict[str, Any] = {
        "success": True,
        "message": message,
        "data": data,
    }

    if pagination is not None:
        response_payload["pagination"] = pagination

    return jsonify(response_payload), status_code


def error_response(
    message: str,
    status_code: int = 400,
    errors: Optional[List[str]] = None,
) -> Tuple[Response, int]:
    """
    Resumo:
        Cria uma resposta JSON padronizada para operações com erro.

    Parâmetros:
        message (str): Mensagem descritiva sobre o erro ocorrido.
        status_code (int): Código HTTP da resposta.
        errors (Optional[List[str]]): Lista de erros identificados durante o processamento.

    Retorno:
        Tuple[Response, int]: Resposta JSON e código HTTP correspondente.
    """
    response_payload: Dict[str, Any] = {
        "success": False,
        "message": message,
        "errors": errors or [],
    }

    return jsonify(response_payload), status_code