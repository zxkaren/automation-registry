from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from decouple import config


def build_summary(projects: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Resumo:
        Consolida os indicadores principais do relatório semanal.

    Parâmetros:
        projects: lista de projetos consolidados pela última versão.

    Retorno:
        Retorna um dicionário com os indicadores do relatório.
    """
    dataframe = pd.DataFrame(projects)

    active_projects = dataframe[dataframe["status"].str.lower() == "ativo"].copy()
    inactive_projects = dataframe[dataframe["status"].str.lower() == "inativo"].copy()

    hours_before_total = float(active_projects["hours_before_total"].astype(float).sum())
    hours_now_total = float(active_projects["hours_now_total"].astype(float).sum())
    saved_hours_total = float(active_projects["saved_hours_total"].astype(float).sum())

    saved_hours_percentage = 0.0
    if hours_before_total > 0:
        saved_hours_percentage = (saved_hours_total / hours_before_total) * 100

    annual_target = float(config("ANNUAL_HOURS_TARGET", cast=float, default=35000))
    remaining_percentage = 0.0

    if annual_target > 0:
        remaining_hours = max(annual_target - saved_hours_total, 0)
        remaining_percentage = (remaining_hours / annual_target) * 100

    return {
        "total_cadastrados": int(dataframe["project_id"].nunique()),
        "total_ativos": int(active_projects["project_id"].nunique()),
        "total_inativos": int(inactive_projects["project_id"].nunique()),
        "horas_dedicadas_antes": round(hours_before_total, 2),
        "horas_dedicadas_agora": round(hours_now_total, 2),
        "horas_economizadas": round(saved_hours_total, 2),
        "percentual_economia": round(saved_hours_percentage, 2),
        "meta_anual_horas": round(annual_target, 2),
        "percentual_restante_meta": round(remaining_percentage, 2),
        "gerado_em": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
    }


def create_weekly_report(projects: list[dict[str, Any]]) -> Path:
    """
    Resumo:
        Gera o arquivo Excel do relatório semanal com abas de resumo, ativos e indicadores.

    Parâmetros:
        projects: lista de projetos consolidados pela última versão.

    Retorno:
        Retorna o caminho do arquivo Excel gerado.
    """
    summary = build_summary(projects=projects)
    dataframe = pd.DataFrame(projects)
    active_dataframe = dataframe[dataframe["status"].str.lower() == "ativo"].copy()

    indicators_dataframe = pd.DataFrame(
        [
            {"indicador": "Total cadastrados", "valor": summary["total_cadastrados"]},
            {"indicador": "Total ativos", "valor": summary["total_ativos"]},
            {"indicador": "Total inativos", "valor": summary["total_inativos"]},
            {"indicador": "Horas dedicadas antes", "valor": summary["horas_dedicadas_antes"]},
            {"indicador": "Horas dedicadas agora", "valor": summary["horas_dedicadas_agora"]},
            {"indicador": "Horas economizadas", "valor": summary["horas_economizadas"]},
            {"indicador": "Percentual de economia", "valor": summary["percentual_economia"]},
            {"indicador": "Meta anual de horas", "valor": summary["meta_anual_horas"]},
            {"indicador": "Percentual restante para meta", "valor": summary["percentual_restante_meta"]},
            {"indicador": "Gerado em", "valor": summary["gerado_em"]},
        ]
    )

    summary_dataframe = pd.DataFrame([summary])

    base_dir = Path(config("BASE_DIR", default="."))
    report_dir = base_dir / config("REPORT_DIR", default="data/reports")
    file_name = f"relatorio_automacoes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    report_path = report_dir / file_name

    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
        summary_dataframe.to_excel(writer, sheet_name="Resumo Executivo", index=False)
        active_dataframe.to_excel(writer, sheet_name="Base Projetos Ativos", index=False)
        indicators_dataframe.to_excel(writer, sheet_name="Indicadores", index=False)

    return report_path