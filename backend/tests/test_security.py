import pytest

from app.core.security import (
    hash_password,
    verify_password,
    validate_password,
    needs_rehash,
)


TEST_PASSWORD = "ShopSense Demo Password 2026!"


def test_password_hash_created():

    hashed = hash_password(TEST_PASSWORD)

    assert hashed != TEST_PASSWORD

    assert hashed.startswith("$argon2id$")


def test_correct_password():

    hashed = hash_password(TEST_PASSWORD)

    assert verify_password(
        TEST_PASSWORD,
        hashed,
    ) is True


def test_incorrect_password():

    hashed = hash_password(TEST_PASSWORD)

    assert verify_password(
        "Incorrect Password 123!",
        hashed,
    ) is False


def test_random_salt():

    first_hash = hash_password(TEST_PASSWORD)

    second_hash = hash_password(TEST_PASSWORD)

    assert first_hash != second_hash


def test_both_hashes_are_valid():

    first_hash = hash_password(TEST_PASSWORD)

    second_hash = hash_password(TEST_PASSWORD)

    assert verify_password(
        TEST_PASSWORD,
        first_hash,
    )

    assert verify_password(
        TEST_PASSWORD,
        second_hash,
    )


def test_short_password():

    with pytest.raises(ValueError):

        hash_password("abc123")


def test_long_password():

    with pytest.raises(ValueError):

        hash_password("a" * 129)


def test_whitespace_password():

    with pytest.raises(ValueError):

        hash_password(" " * 20)


def test_minimum_password_length():

    validate_password("a" * 15)


def test_maximum_password_length():

    validate_password("a" * 128)


def test_invalid_hash():

    assert verify_password(
        TEST_PASSWORD,
        "invalid-hash",
    ) is False


def test_current_hash_configuration():

    hashed = hash_password(TEST_PASSWORD)

    assert needs_rehash(hashed) is False


def test_password_case_sensitive():

    hashed = hash_password(TEST_PASSWORD)

    assert verify_password(
        TEST_PASSWORD.lower(),
        hashed,
    ) is False