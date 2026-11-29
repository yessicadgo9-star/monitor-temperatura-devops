"""Aplicación educativa: evaluación de una temperatura ingresada manualmente."""
import math

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
LIMITE_ALERTA = 80.0  # °C. Umbral ilustrativo, no validado para equipos reales.


def evaluar_temperatura(texto):
    """Convierte el dato y devuelve su estado; rechaza entradas no válidas."""
    try:
        temperatura = float(texto)
    except (ValueError, TypeError):
        raise ValueError("Ingresa una temperatura numérica.") from None
    if not math.isfinite(temperatura):
        raise ValueError("La temperatura debe ser un número finito.")
    estado = "alerta" if temperatura >= LIMITE_ALERTA else "normal"
    return temperatura, estado


@app.route("/", methods=["GET", "POST"])
def inicio():
    resultado = None
    error = None
    codigo = 200
    valor = request.form.get("temperatura", "")
    if request.method == "POST":
        try:
            temperatura, estado = evaluar_temperatura(valor)
            resultado = {"temperatura": temperatura, "estado": estado}
        except ValueError as exc:
            error = str(exc)
            codigo = 400
    return render_template(
        "index.html", resultado=resultado, error=error,
        valor=valor, limite=LIMITE_ALERTA
    ), codigo


@app.get("/health")
def salud():
    return jsonify(status="ok"), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
