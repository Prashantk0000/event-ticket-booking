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
        
def test_database_session():
    from app.database import create_session_factory

    engine = create_db_engine(testing=True)

    try:
        session_factory = create_session_factory(engine)

        with session_factory() as session:
            result = session.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        engine.dispose()