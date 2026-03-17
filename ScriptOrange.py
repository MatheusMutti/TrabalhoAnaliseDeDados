import numpy as np
import pandas as pd
from Orange.data import Table, Domain, DiscreteVariable, ContinuousVariable
import os

caminho_arquivo = r"C:\Users\mathe\Downloads\DadosConsolidados.xlsx"

# ============================================
# DICIONÁRIOS COM AS INFORMAÇÕES FORNECIDAS
# ============================================

# 1. Abas organizadas por ano
abas_por_ano = {
    2022: ["ABR - 22", "MAI - 22", "JUN - 22"],
    2023: ["ABR - 23", "MAI - 23", "JUN - 23"],
    2024: ["ABR - 24", "MAI - 24", "JUN - 24"],
    2025: ["ABR - 25", "MAI - 25", "JUN - 25"]
}

# 2. Linhas para cada ano (valores originais do Excel)
linhas_por_ano = {
    2022: [92, 169, 338, 432],
    2023: [87, 164, 333, 427],
    2024: [87, 164, 333, 427],
    2025: [87, 164, 333, 427]
}

# 3. Nomes dos municípios na ordem das linhas
municipios = ["Canoas", "Esteio", "Porto Alegre", "Sapucaia"]  # SEM Total RS

# 4. Mapeamento de colunas
colunas_info = [
    {'letra': 'D', 'indice': 3, 'nome': 'Latrocinio'},
    {'letra': 'E', 'indice': 4, 'nome': 'Roubo'},
    {'letra': 'F', 'indice': 5, 'nome': 'Abigeato'},
    {'letra': 'G', 'indice': 6, 'nome': 'Furto_Veiculo'},
    {'letra': 'H', 'indice': 7, 'nome': 'Roubos'},
    {'letra': 'I', 'indice': 8, 'nome': 'Roubos_Veiculo'}
]
ordem_meses = ["ABR", "MAI", "JUN"]

# ============================================
# FUNÇÃO PARA EXTRAIR DADOS
# ============================================

def extrair_dados_orange(caminho_arquivo):
    """
    Extrai dados e retorna no formato do Orange Table
    """
    try:
        if not os.path.exists(caminho_arquivo):
            print(f"ERRO: Arquivo não encontrado: {caminho_arquivo}")
            return None
        
        print("Script de Extração de Dados - Versão Corrigida (SEM TOTAL RS)")
        print("=" * 60)
        print("Iniciando extração de dados...")
        print("-" * 60)
        registros = []
        abas_processadas = 0
        
        for ano, abas in abas_por_ano.items():
            for nome_aba in abas:
                print(f"Processando: {nome_aba}")
                
                try:
                    df_aba = pd.read_excel(caminho_arquivo, sheet_name=nome_aba, header=None)
                    abas_processadas += 1
                    
                    mes = nome_aba.split(" - ")[0]
                    
                    linhas = linhas_por_ano[ano]
                    
                    for idx_municipio, num_linha in enumerate(linhas):
                        linha_pandas = num_linha - 1
                        municipio = municipios[idx_municipio]
                        
                        for col_info in colunas_info:
                            try:
                                valor = df_aba.iloc[linha_pandas, col_info['indice']]
                                if pd.notna(valor) and isinstance(valor, (int, float)):
                                    registros.append({
                                        'ano': ano,
                                        'mes': mes,
                                        'mes_completo': nome_aba,
                                        'municipio': municipio,
                                        'crime': col_info['nome'],
                                        'valor': float(valor)
                                    })
                            except Exception as e:
                                print(f"  Aviso: Erro em {municipio}, {col_info['nome']}: {e}")
                                
                except Exception as e:
                    print(f"  ERRO na aba {nome_aba}: {e}")
        
        print("-" * 60)
        print(f"Abas processadas com sucesso: {abas_processadas}/12")
        print(f"Total de registros extraídos: {len(registros)}")
        
        if not registros:
            print("NENHUM REGISTRO FOI ENCONTRADO!")
            return None
        
        # ============================================
        # CRIAÇÃO DA TABELA DO ORANGE
        # ============================================
        
        df = pd.DataFrame(registros)
        meses_presentes = sorted(set(df['mes']), key=lambda x: ordem_meses.index(x) if x in ordem_meses else 999)
        
        print("\n" + "=" * 60)
        print("RESUMO DOS DADOS CARREGADOS:")
        print("=" * 60)
        print(f"Anos: {sorted(df['ano'].unique())}")
        print(f"Meses: {meses_presentes}")
        print(f"Municípios: {df['municipio'].unique()}")
        print(f"Crimes: {df['crime'].unique()}")
        print(f"Total de registros: {len(df)}")
        print(f"Amplitude dos valores: {df['valor'].min():.0f} - {df['valor'].max():.0f}")
        print(f"Média dos valores: {df['valor'].mean():.2f}")
        
        # Verifica se há valores negativos ou zerados
        zeros = len(df[df['valor'] == 0])
        print(f"Registros com valor zero: {zeros} ({zeros/len(df)*100:.1f}%)")
        
        # Cria o Domain do Orange
        ano_var = DiscreteVariable("ano", values=[str(a) for a in sorted(df['ano'].unique())])
        mes_var = DiscreteVariable("mes", values=meses_presentes)
        municipio_var = DiscreteVariable("municipio", values=municipios)  # Agora só 4 cidades
        crime_var = DiscreteVariable("crime", values=[c['nome'] for c in colunas_info])
        valor_var = ContinuousVariable("valor")
        
        # Domain com todas as variáveis
        domain = Domain([ano_var, mes_var, municipio_var, crime_var, valor_var])
        
        # Converte os dados para numpy array
        X_list = []
        for _, r in df.iterrows():
            try:
                row = [
                    list(domain[0].values).index(str(r['ano'])),
                    list(domain[1].values).index(r['mes']),
                    list(domain[2].values).index(r['municipio']),
                    list(domain[3].values).index(r['crime']),
                    r['valor']
                ]
                X_list.append(row)
            except Exception as e:
                print(f"Erro ao converter linha: {r.to_dict()} - {e}")
        
        X = np.array(X_list)
        
        orange_table = Table.from_numpy(domain, X)
        
        print("\n" + "=" * 60)
        print("DADOS CARREGADOS COM SUCESSO!")
        print(f"   Formato: {len(orange_table)} linhas x {len(orange_table.domain.attributes)} colunas")
        print(f"   Atributos: {[var.name for var in orange_table.domain.attributes]}")
        print("=" * 60)
        
        return orange_table
        
    except Exception as e:
        print(f"ERRO CRÍTICO: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# ============================================
# EXECUÇÃO PRINCIPAL
# ============================================

print("Script de Extração de Dados - Versão Corrigida (SEM TOTAL RS)")
print("=" * 60)

out_data = extrair_dados_orange(caminho_arquivo)

if out_data is None:
    print("\nCriando tabela de exemplo para teste...")
    domain = Domain([
        DiscreteVariable("ano", values=["2022", "2023", "2024", "2025"]),
        DiscreteVariable("mes", values=["ABR", "MAI", "JUN"]),
        DiscreteVariable("municipio", values=municipios),
        DiscreteVariable("crime", values=[c['nome'] for c in colunas_info]),
        ContinuousVariable("valor")
    ])
    X = np.array([
        [0, 0, 0, 0, 100],
        [1, 1, 1, 1, 200],
    ])
    out_data = Table.from_numpy(domain, X)
    print("Tabela de exemplo criada para teste.")

print("\nScript concluído.")