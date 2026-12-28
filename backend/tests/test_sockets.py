from webserver import app


def test_the_current_protocol_is_accepted():
    response = app.test_client().get("/socket.io/?EIO=4&transport=polling")

    assert response.status_code == 200
    assert b'"sid"' in response.data
    assert b'"websocket"' in response.data


def test_the_listener_queue_is_one_that_rabbitmq_4_accepts():
    manager = app.extensions["socketio"].server.manager

    assert manager.channel == "flask-socketio"
    assert manager._queue().exclusive
