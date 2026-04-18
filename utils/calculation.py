from typing import Any

from decouple import config


def calculate_total_hours(hours_value: float, people_count: int, monthly_frequency: int) -> float:
    """
    Resumo:
        Calcula o total de horas considerando horas base, quantidade de pessoas e frequência mensal.

    Parâmetros:
        hours_value: quantidade de horas por execução.
        people_count: quantidade de pessoas beneficiadas.
        monthly_frequency: quantidade de execuções por mês.

    Retorno:
        Retorna o total de horas calculado.
    """
    hours_multiplier = 1.0
    people_multiplier = config("PEOPLE_MULTIPLIER", cast=float, default=1.0)
    frequency_multiplier = config("FREQUENCY_MULTIPLIER", cast=float, default=1.0)

    total_hours = (
        hours_value
        * hours_multiplier
        * people_count
        * people_multiplier
        * monthly_frequency
        * frequency_multiplier
    )
    return round(total_hours, 2)


def calculate_saved_hours_percentage(hours_before_total: float, saved_hours_total: float) -> float:
    """
    Resumo:
        Calcula o percentual de economia de horas do projeto.

    Parâmetros:
        hours_before_total: total de horas antes da automação.
        saved_hours_total: total de horas economizadas.

    Retorno:
        Retorna o percentual de economia.
    """
    if hours_before_total <= 0:
        return 0.0

    percentage = (saved_hours_total / hours_before_total) * 100
    return round(percentage, 2)


def build_project_payload(form_data: dict[str, Any]) -> dict[str, Any]:
    """
    Resumo:
        Constrói o payload padronizado do projeto com os cálculos derivados.

    Parâmetros:
        form_data: dicionário recebido do formulário web.

    Retorno:
        Retorna um dicionário estruturado para persistência.
    """
    technologies = form_data.get("technologies", "").strip()
    other_technologies = form_data.get("other_technologies", "").strip()

    if other_technologies:
        if technologies:
            technologies = f"{technologies};{other_technologies}"
        else:
            technologies = other_technologies

    hours_before = float(form_data.get("hours_before", 0))
    hours_now = float(form_data.get("hours_now", 0))
    people_count = int(form_data.get("people_count", 0))
    monthly_frequency = int(form_data.get("monthly_frequency", 0))

    hours_before_multiplier = config("HOURS_BEFORE_MULTIPLIER", cast=float, default=1.0)
    hours_now_multiplier = config("HOURS_NOW_MULTIPLIER", cast=float, default=1.0)

    hours_before_total = calculate_total_hours(
        hours_value=hours_before * hours_before_multiplier,
        people_count=people_count,
        monthly_frequency=monthly_frequency,
    )

    hours_now_total = calculate_total_hours(
        hours_value=hours_now * hours_now_multiplier,
        people_count=people_count,
        monthly_frequency=monthly_frequency,
    )

    saved_hours_total = round(hours_before_total - hours_now_total, 2)
    saved_hours_percentage = calculate_saved_hours_percentage(
        hours_before_total=hours_before_total,
        saved_hours_total=saved_hours_total,
    )

    return {
        "project_name": form_data.get("project_name", "").strip(),
        "client_name": form_data.get("client_name", "").strip(),
        "technologies": technologies,
        "status": form_data.get("status", "ativo").strip().lower(),
        "hours_before": round(hours_before, 2),
        "hours_now": round(hours_now, 2),
        "people_count": people_count,
        "monthly_frequency": monthly_frequency,
        "production_start_date": form_data.get("production_start_date", "").strip(),
        "hours_before_total": hours_before_total,
        "hours_now_total": hours_now_total,
        "saved_hours_total": saved_hours_total,
        "saved_hours_percentage": saved_hours_percentage,
    }