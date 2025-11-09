from pulp import LpMaximize, LpProblem, LpVariable, lpSum, value

def main():
    print("=== MODELO DE PROGRAMAÇÃO LINEAR - ESTOQUE ===\n")
    n_prod = int(input("Quantos produtos deseja cadastrar? "))
    n_mat = int(input("Quantas matérias-primas diferentes existem? "))

    produtos = [f"x{i+1}" for i in range(n_prod)]
    materias = [f"M{i+1}" for i in range(n_mat)]

    print("\n--- Dados de Produção ---")
    custo = {}
    receita = {}
    consumo = {m: {} for m in materias}
    disponibilidade = {}

    for p in produtos:
        receita[p] = float(input(f"Receita de venda do produto {p}: "))
        custo[p] = float(input(f"Custo de produção do produto {p}: "))
        print()

    for m in materias:
        print(f"--- Consumo de matéria {m} por produto ---")
        for p in produtos:
            consumo[m][p] = float(input(f"Quantidade de {m} usada por {p}: "))
        disponibilidade[m] = float(input(f"Disponibilidade total de {m}: "))
        print()

    # Cria o modelo
    modelo = LpProblem("Problema_Estoque", LpMaximize)

    # Variáveis de decisão
    x = {p: LpVariable(p, lowBound=0) for p in produtos}

    # Função Objetivo
    modelo += lpSum((receita[p] - custo[p]) * x[p] for p in produtos), "Lucro_Total"

    # Restrições de matéria-prima
    for m in materias:
        modelo += lpSum(consumo[m][p] * x[p] for p in produtos) <= disponibilidade[m], f"Restricao_{m}"

    # Resolve
    modelo.solve()

    # --- Exibição formatada ---
    print("\n=== RESULTADOS ===")
    print(f"FOMax (Z) = {value(modelo.objective):.2f}")

    for p in produtos:
        print(f"{p} = {x[p].varValue:.2f}")

    # --- Modelo simbólico final ---
    print("\n=== MODELO FINAL ===")

    # Monta a função objetivo formatada
    termos_objetivo = [f"({receita[p] - custo[p]:.2f}){p}" for p in produtos]
    funcao_objetivo = " + ".join(termos_objetivo)
    print(f"FOMax (Z) = {funcao_objetivo}")

    print("\nRestrições:")
    for m in materias:
        termos_restricao = [f"{consumo[m][p]:.0f}{p}" for p in produtos]
        restricao_texto = " + ".join(termos_restricao)
        print(f"{restricao_texto} ≤ {disponibilidade[m]:.0f}")

    # Adiciona restrições de não negatividade
    print(" e ".join([f"{p} ≥ 0" for p in produtos]))

if __name__ == "__main__":
    main()
