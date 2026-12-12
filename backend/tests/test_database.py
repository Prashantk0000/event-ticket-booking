from sqlalchemy import text

from app.database import create_db_engine


def test_database_connection():
    engine = create_db_engine(testing=True)

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database()")
            )

            assert result.scalar_one() == "event_booking_test"
    finally:
        engine.dispose()