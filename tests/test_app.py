import pytest

from app import app, evaluar_temperatura


@pytest.fixture()
def cliente():
    app.config.update(TESTING=True)
    return app.test_client()


def test_inicio_muestra_formulario(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert b"Monitor de temperatura" in respuesta.data
    assert b'name="temperatura"' in respuesta.data


def test_health(cliente):
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json == {"status": "ok"}


@pytest.mark.parametrize("dato,estado", [
    ("65", "normal"), ("79.9", "normal"), ("80", "alerta"),
    ("95", "alerta"), ("-5", "normal")
])
def test_regla_y_limite(dato, estado):
    temperatura, resultado = evaluar_temperatura(dato)
    assert temperatura == float(dato)
    assert resultado == estado


@pytest.mark.parametrize("dato", ["", "abc", "NaN", "inf", "-inf"])
def test_entrada_invalida_se_rechaza(cliente, dato):
    respuesta = cliente.post("/", data={"temperatura": dato})
    assert respuesta.status_code == 400
    assert b'role="alert"' in respuesta.data


def test_campo_ausente(cliente):
    assert cliente.post("/", data={}).status_code == 400


@pytest.mark.parametrize("dato,estado", [("65", "NORMAL"), ("80", "ALERTA")])
def test_formulario_muestra_resultado(cliente, dato, estado):
    respuesta = cliente.post("/", data={"temperatura": dato})
    assert respuesta.status_code == 200
    assert estado.encode() in respuesta.data
