from argon2 import PasswordHasher

from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)

from argon2.low_level import Type


# Password hashing configuration

password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)


# Password policy

MIN_PASSWORD_LENGTH = 15

MAX_PASSWORD_LENGTH = 128


def validate_password(password: str) -> None:
    """
    Validate a password during registration
    or password changes.
    """

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            "Password must contain at least "
            "15 characters"
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            "Password cannot exceed "
            "128 characters"
        )

    if not password.strip():
        raise ValueError(
            "Password cannot contain only spaces"
        )


def hash_password(password: str) -> str:
    """
    Generate an Argon2id password hash.
    """

    validate_password(password)

    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a supplied password against
    the stored Argon2id hash.
    """

    try:

        return password_hasher.verify(
            hashed_password,
            plain_password,
        )

    except VerifyMismatchError:

        return False

    except (InvalidHashError, VerificationError):

        return False


def needs_rehash(
    hashed_password: str,
) -> bool:
    """
    Check whether the stored password hash
    uses outdated hashing parameters.
    """

    return password_hasher.check_needs_rehash(
        hashed_password
    )