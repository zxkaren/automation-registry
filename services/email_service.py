import mimetypes
import smtplib
from email.message import EmailMessage
from pathlib import Path

from decouple import config


def send_email_with_attachment(attachment_path: Path) -> None:
    """
    Resumo:
        Envia o relatório semanal por e-mail com o arquivo Excel em anexo.

    Parâmetros:
        attachment_path: caminho do arquivo que será anexado ao e-mail.

    Retorno:
        Nenhum.
    """
    smtp_server = config("SMTP_SERVER")
    smtp_port = config("SMTP_PORT", cast=int)
    smtp_username = config("SMTP_USERNAME")
    smtp_password = config("SMTP_PASSWORD")
    email_sender = config("EMAIL_SENDER")
    email_receivers = [
        email.strip()
        for email in config("EMAIL_RECEIVERS").split(",")
        if email.strip()
    ]

    message = EmailMessage()
    message["Subject"] = "Relatório semanal de automações"
    message["From"] = email_sender
    message["To"] = ", ".join(email_receivers)
    message.set_content(
        "Olá,\n\nSegue em anexo o relatório semanal das automações cadastradas.\n"
    )

    mime_type, _ = mimetypes.guess_type(str(attachment_path))
    if mime_type is None:
        mime_type = "application/octet-stream"

    maintype, subtype = mime_type.split("/", maxsplit=1)

    with open(attachment_path, "rb") as file:
        message.add_attachment(
            file.read(),
            maintype=maintype,
            subtype=subtype,
            filename=attachment_path.name,
        )

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.send_message(message)