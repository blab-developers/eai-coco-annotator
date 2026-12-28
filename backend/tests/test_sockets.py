from webserver import app


def test_the_current_protocol_is_accepted():
    response = app.test_client().get("/socket.io/?EIO=4&transport=polling")

    assert response.status_code == 200
    assert b'"sid"' in response.data
    assert b'"websocket"' in response.data
