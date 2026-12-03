from app import security


def test_password_round_trip():
    stored = security.hash_password("mango-tree-42")
    assert "mango" not in stored
    assert security.verify_password("mango-tree-42", stored)
    assert not security.verify_password("mango-tree-43", stored)


def test_same_password_is_hashed_differently_each_time():
    assert security.hash_password("mango-tree-42") != security.hash_password("mango-tree-42")


def test_token_round_trip():
    assert security.verify_token(security.create_token("asha")) == "asha"


def test_expired_tampered_and_nonsense_tokens_are_refused():
    assert security.verify_token(security.create_token("asha", minutes=-1)) is None
    assert security.verify_token(security.create_token("asha")[:-4] + "AAAA") is None
    assert security.verify_token("not-a-token") is None


def test_role_ranking():
    assert security.role_allows("admin", "hr")
    assert security.role_allows("hr", "hr")
    assert not security.role_allows("viewer", "hr")
    assert not security.role_allows("intruder", "viewer")
