import logging

from apscheduler.schedulers.background import BackgroundScheduler
from decouple import config

from jobs.weekly_report import execute_weekly_report


scheduler = BackgroundScheduler(timezone=config("TIMEZONE", default="America/Sao_Paulo"))


def start_scheduler() -> None:
    """
    Resumo:
        Inicia o agendador e registra o job semanal de envio do relatório.

    Parâmetros:
        Nenhum.

    Retorno:
        Nenhum.
    """
    if not scheduler.running:
        scheduler.add_job(
            func=execute_weekly_report,
            trigger="cron",
            day_of_week=config("REPORT_WEEKDAY", default="mon"),
            hour=config("REPORT_HOUR", cast=int, default=8),
            minute=config("REPORT_MINUTE", cast=int, default=0),
            id="weekly_report_job",
            replace_existing=True,
        )
        scheduler.start()
        logging.info("Scheduler iniciado")