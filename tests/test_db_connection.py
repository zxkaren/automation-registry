from services.db_service import get_connection

def test_db_connection():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT 1;")
    result = cursor.fetchone()
    cursor.close()
    connection.close()

    assert result == (1,)
