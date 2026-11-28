from store import connect, get_online, put_online


def test_repeat_replaces_value(tmp_path):
    conn = connect(tmp_path / "online.sqlite")
    put_online(conn, "c100", 50)
    put_online(conn, "c100", 50)
    assert get_online(conn, "c100") == 50
    put_online(conn, "c100", 10)
    assert get_online(conn, "c100") == 10


def test_missing_client_is_empty(tmp_path):
    conn = connect(tmp_path / "online.sqlite")
    put_online(conn, "c100", 50)
    assert get_online(conn, "c999") is None
