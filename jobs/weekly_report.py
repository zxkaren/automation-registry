import logging

from services.csv_service import get_current_projects
from services.report_service import create_weekly_report


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")


def execute_weekly_report() -> None:
    """
    Resumo:
        Gera o relatório semanal em Excel e salva o arquivo na pasta de relatórios.

    Parâmetros:
        Nenhum.

    Retorno:
        Nenhum.
    """
    projects = get_current_projects()

    if not projects:
        logging.info("Sem projetos para relatorio")
        return

    report_path = create_weekly_report(projects=projects)

    if not report_path:
        logging.info("Falha ao gerar relatorio")
        return

    logging.info("Relatorio semanal salvo em %s", report_path)