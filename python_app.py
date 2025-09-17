# -*- coding: utf-8 -*-
"""
FarmTech Solutions - App de Campo (Python)
Requisitos atendidos:
- 2 culturas (ex.: café e milho)
- Cálculo de área (retângulo, círculo, triângulo)
- Cálculo de insumos:
    a) mL por metro (ruas x comprimento)
    b) L por hectare (usa a área em m² -> ha)
- Dados organizados em vetores (listas) por cultura
- Menu com: inserir, listar, atualizar, deletar, exportar CSV, sair
- Uso de loops e decisões
"""

import itertools
import csv

# ---------- Configuração inicial ----------
CULTURAS = ["cafe", "milho"]  # altere aqui se quiser outras culturas
GERA_ID = itertools.count(start=1)

# "Vetores" para armazenar os dados por cultura
REGISTROS = {c: [] for c in CULTURAS}

# ---------- Utilidades de entrada ----------
def leia_opcao(msg, opcoes_validas):
    while True:
        v = input(msg).strip().lower()
        if v in opcoes_validas:
            return v
        print(f"Opção inválida. Válidas: {', '.join(sorted(opcoes_validas))}")

def leia_float(msg, min_val=None, max_val=None):
    while True:
        try:
            v = float(input(msg).replace(",", ".").strip())
            if (min_val is not None and v < min_val) or (max_val is not None and v > max_val):
                print(f"Valor fora do intervalo permitido ({min_val} a {max_val}).")
                continue
            return v
        except ValueError:
            print("Digite um número válido.")

def escolha_cultura():
    print("\nCulturas disponíveis:")
    for i, c in enumerate(CULTURAS, 1):
        print(f"  {i}. {c}")
    while True:
        idx = leia_float("Escolha a cultura (número): ", 1, len(CULTURAS))
        return CULTURAS[int(idx) - 1]

# ---------- Cálculo de área ----------
def calc_area():
    """
    Retorna (forma, parametros_dict, area_m2)
    """
    print("\nFormas de área:")
    print("  1. Retângulo (largura x comprimento)")
    print("  2. Círculo (raio)")
    print("  3. Triângulo (base x altura / 2)")
    escolha = leia_float("Escolha a forma (1-3): ", 1, 3)

    if int(escolha) == 1:
        largura = leia_float("Largura (m): ", 0)
        comprimento = leia_float("Comprimento (m): ", 0)
        area = largura * comprimento
        forma = "retangulo"
        params = {"largura_m": largura, "comprimento_m": comprimento}
    elif int(escolha) == 2:
        raio = leia_float("Raio (m): ", 0)
        area = 3.141592653589793 * (raio ** 2)
        forma = "circulo"
        params = {"raio_m": raio}
    else:
        base = leia_float("Base (m): ", 0)
        altura = leia_float("Altura (m): ", 0)
        area = (base * altura) / 2.0
        forma = "triangulo"
        params = {"base_m": base, "altura_m": altura}

    print(f"Área calculada: {area:.2f} m²")
    return forma, params, area

# ---------- Cálculo de insumos ----------
def calc_insumos(area_m2):
    """
    Dois modos:
    a) mL por metro: requer num_ruas e comprimento_m por rua -> total_litros
    b) L por hectare: usa área em ha (m²/10000) -> total_litros
    Retorna dicionário com produto, modo, parâmetros e total_litros.
    """
    print("\nManejo de insumos - modo de cálculo:")
    print("  1. mL por metro (ex.: 500 mL/m)")
    print("  2. L por hectare (ex.: 2 L/ha)")
    modo = leia_float("Escolha o modo (1-2): ", 1, 2)

    produto = input("Produto (ex.: fosfato, herbicida): ").strip()

    if int(modo) == 1:
        taxa_ml_por_m = leia_float("Taxa (mL por metro): ", 0)
        num_ruas = leia_float("Número de ruas da lavoura: ", 0)
        comp_por_rua_m = leia_float("Comprimento por rua (m): ", 0)
        metros_totais = num_ruas * comp_por_rua_m
        total_litros = (metros_totais * taxa_ml_por_m) / 1000.0  # mL -> L
        return {
            "produto": produto,
            "modo": "ml_por_m",
            "taxa_ml_por_m": taxa_ml_por_m,
            "num_ruas": num_ruas,
            "comprimento_por_rua_m": comp_por_rua_m,
            "metros_totais": metros_totais,
            "total_litros": total_litros
        }
    else:
        taxa_l_ha = leia_float("Taxa (L por hectare): ", 0)
        area_ha = area_m2 / 10000.0
        total_litros = area_ha * taxa_l_ha
        return {
            "produto": produto,
            "modo": "l_por_ha",
            "taxa_l_por_ha": taxa_l_ha,
            "area_ha": area_ha,
            "total_litros": total_litros
        }

# ---------- CRUD ----------
def inserir_registro():
    cultura = escolha_cultura()
    print(f"\n>>> Inserindo registro para cultura: {cultura}")
    forma, params_area, area_m2 = calc_area()
    manejo = calc_insumos(area_m2)

    reg = {
        "id": next(GERA_ID),
        "cultura": cultura,
        "area": {
            "forma": forma,
            "parametros": params_area,
            "area_m2": area_m2
        },
        "manejo": manejo
    }
    REGISTROS[cultura].append(reg)
    print(f"\nRegistro inserido com sucesso! ID: {reg['id']}")

def listar_registros():
    cultura = escolha_cultura()
    registros = REGISTROS[cultura]
    if not registros:
        print("\nNenhum registro encontrado para essa cultura.")
        return
    print(f"\n--- Registros ({cultura}) ---")
    for r in registros:
        print(f"ID: {r['id']}")
        a = r["area"]
        print(f"  Área: forma={a['forma']}, m²={a['area_m2']:.2f}, params={a['parametros']}")
        m = r["manejo"]
        if m["modo"] == "ml_por_m":
            print(f"  Manejo: {m['produto']} | modo=ml/m | taxa={m['taxa_ml_por_m']} mL/m | ruas={m['num_ruas']} | comp/rua={m['comprimento_por_rua_m']} m | total={m['total_litros']:.2f} L")
        else:
            print(f"  Manejo: {m['produto']} | modo=L/ha | taxa={m['taxa_l_por_ha']} L/ha | área={m['area_ha']:.4f} ha | total={m['total_litros']:.2f} L")
        print("-" * 60)

def localizar_registro_por_id(cultura, rid):
    for i, r in enumerate(REGISTROS[cultura]):
        if r["id"] == rid:
            return i, r
    return None, None

def atualizar_registro():
    cultura = escolha_cultura()
    if not REGISTROS[cultura]:
        print("\nNão há registros para atualizar.")
        return
    listar_registros()
    rid = int(leia_float("Digite o ID a atualizar: ", 1))
    idx, reg = localizar_registro_por_id(cultura, rid)
    if reg is None:
        print("ID não encontrado.")
        return

    print("\nO que deseja atualizar?")
    print("  1. Área")
    print("  2. Manejo de insumos")
    op = leia_float("Escolha (1-2): ", 1, 2)

    if int(op) == 1:
        forma, params_area, area_m2 = calc_area()
        reg["area"] = {"forma": forma, "parametros": params_area, "area_m2": area_m2}
        # Se o manejo for L/ha, recalcule o total com a nova área
        if reg["manejo"]["modo"] == "l_por_ha":
            taxa = reg["manejo"]["taxa_l_por_ha"]
            area_ha = area_m2 / 10000.0
            reg["manejo"]["area_ha"] = area_ha
            reg["manejo"]["total_litros"] = area_ha * taxa
        REGISTROS[cultura][idx] = reg
        print("Área atualizada com sucesso.")
    else:
        # Recalcula manejo (passando área atual para permitir L/ha)
        novo_manejo = calc_insumos(reg["area"]["area_m2"])
        reg["manejo"] = novo_manejo
        REGISTROS[cultura][idx] = reg
        print("Manejo atualizado com sucesso.")

def deletar_registro():
    cultura = escolha_cultura()
    if not REGISTROS[cultura]:
        print("\nNão há registros para deletar.")
        return
    listar_registros()
    rid = int(leia_float("Digite o ID a deletar: ", 1))
    idx, reg = localizar_registro_por_id(cultura, rid)
    if reg is None:
        print("ID não encontrado.")
        return
    REGISTROS[cultura].pop(idx)
    print("Registro deletado com sucesso.")

# ---------- Exportação CSV ----------
def exportar_csv(caminho="dados_farmtech.csv"):
    campos = ["id","cultura","forma","area_m2","modo_insumo","produto",
              "taxa_ml_por_m","num_ruas","comp_por_rua_m","metros_totais",
              "taxa_l_por_ha","area_ha","total_litros"]
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for cultura, regs in REGISTROS.items():
            for r in regs:
                a = r["area"]
                m = r["manejo"]
                row = {
                    "id": r["id"],
                    "cultura": r["cultura"],
                    "forma": a["forma"],
                    "area_m2": a["area_m2"],
                    "modo_insumo": m["modo"],
                    "produto": m["produto"],
                    "taxa_ml_por_m": m.get("taxa_ml_por_m"),
                    "num_ruas": m.get("num_ruas"),
                    "comp_por_rua_m": m.get("comprimento_por_rua_m"),
                    "metros_totais": m.get("metros_totais"),
                    "taxa_l_por_ha": m.get("taxa_l_por_ha"),
                    "area_ha": m.get("area_ha"),
                    "total_litros": m["total_litros"],
                }
                w.writerow(row)
    print(f"\nCSV exportado: {caminho}")

# ---------- Menu ----------
def menu():
    while True:
        print("\n===== FarmTech Solutions - Menu =====")
        print("1. Inserir dados")
        print("2. Listar dados")
        print("3. Atualizar dados")
        print("4. Deletar dados")
        print("5. Exportar CSV")
        print("6. Sair")
        op = leia_opcao("Escolha uma opção (1-6): ", {"1", "2", "3", "4", "5", "6"})

        if op == "1":
            inserir_registro()
        elif op == "2":
            listar_registros()
        elif op == "3":
            atualizar_registro()
        elif op == "4":
            deletar_registro()
        elif op == "5":
            exportar_csv()
        elif op == "6":
            print("Saindo... até mais!")
            break

if __name__ == "__main__":
    menu()
