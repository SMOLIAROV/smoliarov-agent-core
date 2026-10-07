from api.db.models import VerificationCode


def test_hash_code_returns_bcrypt_hash():
    h = VerificationCode.hash_code("123456")
    assert h.startswith("$2b$")
    assert len(h) == 60


def test_hash_code_uses_unique_salt():
    h1 = VerificationCode.hash_code("123456")
    h2 = VerificationCode.hash_code("123456")
    assert h1 != h2


def test_verif_code_correct():
    vc = VerificationCode()
    vc.code_hash = VerificationCode.hash_code("123456")
    assert vc.verif_code("123456") is True


def test_verif_code_wrong():
    vc = VerificationCode()
    vc.code_hash = VerificationCode.hash_code("123456")
    assert vc.verif_code("000000") is False


def test_verif_code_empty():
    vc = VerificationCode()
    vc.code_hash = VerificationCode.hash_code("123456")
    assert vc.verif_code("") is False


def test_verif_code_rejects_wrong_digits():
    vc = VerificationCode()
    vc.code_hash = VerificationCode.hash_code("123456")
    assert vc.verif_code("123457") is False
