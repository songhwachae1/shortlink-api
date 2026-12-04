import pytest

from shortlink_api.core.security.bcrypt_password_hasher import BcryptPasswordHasher
from shortlink_api.core.security.password_hasher import PasswordHasher

# bcrypt's minimum cost factor; keeps the suite fast. Production uses the default (12).
FAST_ROUNDS = 4


@pytest.fixture
def hasher() -> BcryptPasswordHasher:
    return BcryptPasswordHasher(rounds=FAST_ROUNDS)


# --- interface ---------------------------------------------------------------


def test_is_a_password_hasher(hasher):
    """BcryptPasswordHasher implements the PasswordHasher ABC."""
    assert isinstance(hasher, PasswordHasher)


# --- hash() ------------------------------------------------------------------


def test_hash_returns_bcrypt_formatted_str(hasher):
    """hash() returns a str in modular-crypt format ($2b$<cost>$...), 60 chars long."""
    pytest.skip("TODO")


def test_hash_uses_configured_rounds(hasher):
    """The cost segment of the hash reflects the `rounds` passed to the constructor."""
    pytest.skip("TODO")


def test_hash_does_not_contain_plain_password(hasher):
    """The plaintext never appears in the output."""
    pw = "plain_password"
    hashed = hasher.hash(pw)
    
    assert isinstance(hashed, str)
    assert hashed != pw


def test_hash_is_salted(hasher):
    """Hashing the same password twice yields different hashes."""
    pytest.skip("TODO")


# --- matches(): happy path ---------------------------------------------------


def test_matches_correct_password(hasher):
    """matches() returns True for the password that was hashed."""
    pw = "plain_password"
    assert hasher.matches(pw, hasher.hash(pw))


def test_rejects_wrong_password(hasher):
    """matches() returns False for a different password."""
    result = hasher.matches("wrong_password", hasher.hash("password"))
    assert result is False


def test_is_case_sensitive(hasher):
    """'Secret' and 'secret' are different passwords."""
    result = hasher.matches("Secret", hasher.hash("secret"))
    assert result is False


@pytest.mark.parametrize(
    "password",
    [
        "pässwörd-üñíçødé",  # non-ASCII
        "🔐🔑emoji",  # 4-byte UTF-8
        "x" * 1000,  # very long
    ],
)
def test_round_trip_unusual_passwords(hasher, password):
    """hash() → matches() round-trips for non-ASCII and very long inputs."""
    pytest.skip("TODO")


# --- matches(): SHA-256 prehash vs. bcrypt's 72-byte truncation --------------


def test_passwords_differing_after_72_bytes_are_distinct(hasher):
    """Two passwords sharing the first 72 bytes must NOT match each other.

    Raw bcrypt silently truncates input at 72 bytes; the prehash exists to prevent that.
    """
    pytest.skip("TODO")


def test_prehash_with_null_bytes(hasher):
    """A password containing '\\x00' round-trips (the base64 prehash has no NULs)."""
    pytest.skip("TODO")


# --- matches(): defensive behaviour ------------------------------------------


@pytest.mark.parametrize("password", ["", None])
def test_matches_empty_or_none_password_returns_false(hasher, password):
    """Empty/None plaintext returns False without raising."""
    pytest.skip("TODO")


@pytest.mark.parametrize("hashed", ["", None])
def test_matches_empty_or_none_hash_returns_false(hasher, hashed):
    """Empty/None stored hash returns False without raising."""
    pytest.skip("TODO")


@pytest.mark.parametrize(
    "hashed",
    [
        "not-a-bcrypt-hash",
        "$2b$04$tooshort",
        "$2b$99$" + "a" * 53,  # invalid cost
    ],
)
def test_matches_malformed_hash_returns_false(hasher, hashed):
    """Malformed hashes make bcrypt raise ValueError; matches() swallows it and returns False."""
    pytest.skip("TODO")


def test_hash_from_other_rounds_still_verifies(hasher):
    """A hash created with a different cost verifies (cost is read from the hash, not the instance)."""
    pytest.skip("TODO")
