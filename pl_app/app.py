from flask import Flask, render_template, request
import matplotlib.pyplot as plt
import numpy as np
from pulp import LpMaximize, LpProblem, LpVariable, lpSum, value
import io
import base64

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    resultado = None
    grafico = None

    if request.method == "POST":
        # Coleta os dados do formulário
        receita_x1 = float(request.form["receita_x1"])
        custo_x1 = float(request.form["custo_x1"])
        receita_x2 = float(request.form["receita_x2"])
        custo_x2 = float(request.form["custo_x2"])

        a11 = float(request.form["a11"])
        a12 = float(request.form["a12"])
        b1 = float(request.form["b1"])
        a21 = float(request.form["a21"])
        a22 = float(request.form["a22"])
        b2 = float(request.form["b2"])

        # --- Modelo de Programação Linear ---
        modelo = LpProblem("Problema_Estoque", LpMaximize)
        x1 = LpVariable("x1", lowBound=0)
        x2 = LpVariable("x2", lowBound=0)

        modelo += (receita_x1 - custo_x1) * x1 + (receita_x2 - custo_x2) * x2, "Lucro_Total"
        modelo += a11 * x1 + a12 * x2 <= b1
        modelo += a21 * x1 + a22 * x2 <= b2

        modelo.solve()

        x1_val = value(x1)
        x2_val = value(x2)
        z_val = value(modelo.objective)

        # --- Gráfico do método gráfico ---
        x1_vals = np.linspace(0, max(b1, b2) * 1.2, 300)
        plt.figure(figsize=(7, 6))

        # Restrições
        x2_r1 = (b1 - a11 * x1_vals) / a12
        x2_r2 = (b2 - a21 * x1_vals) / a22

        plt.plot(x1_vals, x2_r1, label=f"{a11}x1 + {a12}x2 ≤ {b1}")
        plt.plot(x1_vals, x2_r2, label=f"{a21}x1 + {a22}x2 ≤ {b2}")

        plt.fill_between(
            x1_vals, 0, np.minimum(x2_r1, x2_r2), color="lightgreen", alpha=0.4, label="Região Viável"
        )

        # Ponto ótimo
        plt.plot(x1_val, x2_val, "ro", label="Ponto Ótimo")

        # Função objetivo (reta)
        coef1 = (receita_x1 - custo_x1)
        coef2 = (receita_x2 - custo_x2)
        z_demo = z_val
        x2_obj = (z_demo - coef1 * x1_vals) / coef2
        plt.plot(x1_vals, x2_obj, "k--", label="FOMax (Z)")

        plt.xlabel("x1")
        plt.ylabel("x2")
        plt.title("Método Gráfico - Região Viável e Ponto Ótimo")
        plt.legend()
        plt.grid(True)

        # Converter gráfico em base64 para exibir no HTML
        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        grafico = base64.b64encode(buf.getvalue()).decode("utf-8")
        plt.close()

        resultado = {
            "Z": round(z_val, 2),
            "x1": round(x1_val, 2),
            "x2": round(x2_val, 2),
        }

    return render_template("index.html", resultado=resultado, grafico=grafico)

if __name__ == "__main__":
    app.run(debug=True)
