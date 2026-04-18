import logging
from pathlib import Path

from decouple import config

from services.csv_service import get_current_projects
from services.email_service import send_email_with_attachment
from services.report_service import create_weekly_report


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")


def execute_weekly_report() -> None:
    """
    Resumo:
        Gera o relatório semanal em Excel e envia por e-mail para os destinatários configurados.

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

    send_email_with_attachment(attachment_path=report_path)
    logging.info("Relatorio semanal enviado")