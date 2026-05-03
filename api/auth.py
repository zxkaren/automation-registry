import hmac
import logging
from functools import wraps
from typing import Any, Callable

from decouple import config
from flask import request

from api.responses import error_response


def get_expected_api_token() -> str:
    """
    Resumo:
        Busca o token esperado da API a partir das variáveis de ambiente.

    Parâmetros:
        Nenhum.

    Retorno:
        str: Token configurado no arquivo .env.
    """
    return config("API_TOKEN", default="").strip()


def extract_bearer_token(authorization_header: str) -> str:
    """
    Resumo:
        Extrai o token enviado no header Authorization no formato Bearer.

    Parâmetros:
        authorization_header (str): Valor recebido no header Authorization.

    Retorno:
        str: Token extraído do header ou string vazia quando o formato for inválido.
    """
    header_parts = authorization_header.strip().split(" ", 1)

    if len(header_parts) != 2:
        return ""

    token_type, received_token = header_parts

    if token_type.lower() != "bearer":
        return ""

    return received_token.strip()


def is_valid_api_token(received_token: str, expected_token: str) -> bool:
    """
    Resumo:
        Compara o token recebido com o token esperado de forma segura.

    Parâmetros:
        received_token (str): Token recebido na requisição.
        expected_token (str): Token esperado configurado no .env.

    Retorno:
        bool: True quando o token é válido, False quando é inválido.
    """
    if not received_token or not expected_token:
        return False

    return hmac.compare_digest(received_token, expected_token)


def require_api_token(route_function: Callable[..., Any]) -> Callable[..., Any]:
    """
    Resumo:
        Protege uma rota da API exigindo autenticação via API Token.

    Parâmetros:
        route_function (Callable[..., Any]): Função da rota que será protegida.

    Retorno:
        Callable[..., Any]: Função protegida com validação de autenticação.
    """

    @wraps(route_function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        authorization_header = request.headers.get("Authorization", "")
        expected_token = get_expected_api_token()
        received_token = extract_bearer_token(authorization_header)

        if not is_valid_api_token(received_token, expected_token):
            logging.info("API unauthorized request")
            return error_response(
                message="Token de autenticacao ausente ou invalido.",
                status_code=401,
            )

        return route_function(*args, **kwargs)

    return wrapper