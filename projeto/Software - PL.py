from pulp import LpMaximize, LpProblem, LpVariable, lpSum, value

def entrada_float(mensagem):
    """Solicita um número float e repete até que o usuário digite corretamente."""
    while True:
        valor = input(mensagem)
        if valor.strip() == "":
            print("⚠️  Campo vazio! Digite um número válido.")
            continue
        try:
            return float(valor)
        except ValueError:
            print("❌ Valor inválido! Digite apenas números (use ponto para decimais).")

def main():
    print("=== MODELO DE PROGRAMAÇÃO LINEAR - ESTOQUE ===\n")
    print("⚠️  Este modelo trabalha apenas com 2 produtos (x1 e x2) para compatibilidade com o método gráfico.\n")

    n_prod = 2
    n_mat = int(entrada_float("Quantas matérias-primas diferentes existem? "))

    produtos = [f"x{i+1}" for i in range(n_prod)]
    materias = [f"M{i+1}" for i in range(n_mat)]

    print("\n--- Dados de Produção ---")
    custo = {}
    receita = {}
    limite_inferior = {}
    limite_superior = {}
    consumo = {m: {} for m in materias}
    disponibilidade = {}

    # === Entrada dos produtos ===
    for p in produtos:
        print(f"\nProduto {p}:")
        receita[p] = entrada_float(f"  Receita de venda: ")
        custo[p] = entrada_float(f"  Custo de produção: ")

        # --- Validação de limites ---
        while True:
            limite_inferior[p] = entrada_float(f"  Limite inferior (mínimo): ")
            limite_superior[p] = entrada_float(f"  Limite superior (máximo): ")

            if limite_inferior[p] <= limite_superior[p]:
                break
            else:
                print("❌ Erro: o limite inferior não pode ser maior que o limite superior. Tente novamente.\n")

    # === Entrada das matérias-primas ===
    for m in materias:
        print(f"\n--- Consumo de matéria {m} por produto ---")
        for p in produtos:
            consumo[m][p] = entrada_float(f"  Quantidade de {m} usada por {p}: ")
        disponibilidade[m] = entrada_float(f"  Disponibilidade total de {m}: ")

    # === Modelo ===
    modelo = LpProblem("Problema_Estoque", LpMaximize)

    # Variáveis de decisão com limites
    x = {
        p: LpVariable(p, lowBound=limite_inferior[p], upBound=limite_superior[p])
        for p in produtos
    }

    # Função Objetivo
    modelo += lpSum((receita[p] - custo[p]) * x[p] for p in produtos), "Lucro_Total"

    # Restrições de matéria-prima
    for m in materias:
        modelo += lpSum(consumo[m][p] * x[p] for p in produtos) <= disponibilidade[m], f"Restricao_{m}"

    # Resolve
    modelo.solve()

    # === Resultados ===
    print("\n=== RESULTADOS ===")
    print(f"FOMax (Z) = {value(modelo.objective):.2f}\n")

    for p in produtos:
        print(f"{p} = {x[p].varValue:.2f} (Limites: {limite_inferior[p]} ≤ {p} ≤ {limite_superior[p]})")

    # === Modelo simbólico final ===
    print("\n=== MODELO FINAL ===")

    # Função objetivo
    termos_objetivo = [f"({receita[p] - custo[p]:.2f}){p}" for p in produtos]
    funcao_objetivo = " + ".join(termos_objetivo)
    print(f"FOMax (Z) = {funcao_objetivo}")

    # Restrições
    print("\nRestrições:")
    for m in materias:
        termos_restricao = [f"{consumo[m][p]:.0f}{p}" for p in produtos]
        restricao_texto = " + ".join(termos_restricao)
        print(f"{restricao_texto} ≤ {disponibilidade[m]:.0f}")

    # Limites das variáveis
    print("\nLimites das variáveis:")
    for p in produtos:
        print(f"{limite_inferior[p]} ≤ {p} ≤ {limite_superior[p]}")

if __name__ == "__main__":
    main()
