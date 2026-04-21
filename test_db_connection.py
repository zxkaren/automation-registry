from services.db_service import get_connection


def test_connection() -> None:
    """
    Resumo:
        Testa a conexão com o banco de dados MySQL.

    Parâmetros:
        Nenhum.

    Retorno:
        Nenhum.
    """
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT 1;")
    result = cursor.fetchone()

    print("Conexão bem-sucedida.")
    print(f"Resultado do teste: {result}")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    test_connection()