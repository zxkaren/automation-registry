from typing import Any, Dict, List, Mapping, Tuple


DEFAULT_PAGE = 1
DEFAULT_LIMIT = 20
MAX_LIMIT = 100


def convert_to_positive_integer(value: Any, default_value: int) -> int:
    """
    Resumo:
        Converte um valor para inteiro positivo de forma segura.

    Parâmetros:
        value (Any): Valor recebido para conversão.
        default_value (int): Valor padrão usado quando a conversão falhar.

    Retorno:
        int: Número inteiro positivo convertido ou valor padrão.
    """
    try:
        converted_value = int(value)

        if converted_value <= 0:
            return default_value

        return converted_value

    except (TypeError, ValueError):
        return default_value


def get_pagination_params(query_args: Mapping[str, Any]) -> Tuple[int, int]:
    """
    Resumo:
        Extrai os parâmetros de paginação recebidos pela query string.

    Parâmetros:
        query_args (Mapping[str, Any]): Argumentos recebidos na URL da requisição.

    Retorno:
        Tuple[int, int]: Página atual e limite de registros por página.
    """
    page = convert_to_positive_integer(
        value=query_args.get("page"),
        default_value=DEFAULT_PAGE,
    )
    limit = convert_to_positive_integer(
        value=query_args.get("limit"),
        default_value=DEFAULT_LIMIT,
    )

    limited_value = min(limit, MAX_LIMIT)

    return page, limited_value


def paginate_items(
    items: List[Dict[str, Any]],
    page: int,
    limit: int,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Resumo:
        Pagina uma lista de registros e monta os metadados da paginação.

    Parâmetros:
        items (List[Dict[str, Any]]): Lista completa de registros.
        page (int): Página atual solicitada.
        limit (int): Quantidade máxima de registros por página.

    Retorno:
        Tuple[List[Dict[str, Any]], Dict[str, Any]]:
            Retorna os registros paginados e os metadados da paginação.
    """
    total_items = len(items)
    start_index = (page - 1) * limit
    end_index = start_index + limit
    paginated_items = items[start_index:end_index]

    total_pages = 0

    if total_items > 0:
        total_pages = (total_items + limit - 1) // limit

    pagination = {
        "page": page,
        "limit": limit,
        "total_items": total_items,
        "total_pages": total_pages,
        "returned_items": len(paginated_items),
    }

    return paginated_items, pagination