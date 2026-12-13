from app.security import hash_password, verify_password


def test_password_is_hashed():
    password = "Test@12345"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert hashed_password.startswith("$argon2id$")


def test_correct_password_is_verified():
    password = "Test@12345"

    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_wrong_password_is_rejected():
    hashed_password = hash_password("Test@12345")

    assert verify_password("WrongPassword", hashed_password) is False


def test_same_password_generates_different_hashes():
    password = "Test@12345"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash