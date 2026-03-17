import pandas as pd
import numpy as np
import os
from datetime import datetime

'''Alteração necessária''' 
caminho_arquivo = r"C:\Users\mathe\Downloads\DadosConsolidados.xlsx"

abas_por_ano = {
    2022: ["ABR - 22", "MAI - 22", "JUN - 22"],
    2023: ["ABR - 23", "MAI - 23", "JUN - 23"],
    2024: ["ABR - 24", "MAI - 24", "JUN - 24"],
    2025: ["ABR - 25", "MAI - 25", "JUN - 25"]
}

linhas_por_ano = {
    2022: [92, 169, 338, 432],
    2023: [87, 164, 333, 427],
    2024: [87, 164, 333, 427],
    2025: [87, 164, 333, 427]
}

municipios = ["Canoas", "Esteio", "Porto Alegre", "Sapucaia"]

colunas_info = [
    {'letra': 'D', 'indice': 3, 'nome': 'Latrocinio'},
    {'letra': 'E', 'indice': 4, 'nome': 'Roubo'},
    {'letra': 'F', 'indice': 5, 'nome': 'Abigeato'},
    {'letra': 'G', 'indice': 6, 'nome': 'Furto_Veiculo'},
    {'letra': 'H', 'indice': 7, 'nome': 'Roubos'},
    {'letra': 'I', 'indice': 8, 'nome': 'Roubos_Veiculo'}
]

def extrair_dados_excel(caminho_arquivo):
    print("=" * 70)
    print("EXTRATANDO DADOS DO EXCEL...")
    print("=" * 70)
    
    if not os.path.exists(caminho_arquivo):
        print(f"ERRO: Arquivo não encontrado: {caminho_arquivo}")
        return None
    
    registros = []
    
    for ano, abas in abas_por_ano.items():
        for nome_aba in abas:
            try:
                df_aba = pd.read_excel(caminho_arquivo, sheet_name=nome_aba, header=None)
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
                                    'municipio': municipio,
                                    'crime': col_info['nome'],
                                    'valor': float(valor)
                                })
                        except Exception:
                            pass
            except Exception as e:
                print(f"ERRO na aba {nome_aba}: {e}")
    
    df = pd.DataFrame(registros)
    print(f"Total de registros extraídos: {len(df)}")
    return df

def tabela_1_detalhamento_por_crime(df):
    print("\n" + "=" * 70)
    print("TABELA 1: DETALHAMENTO DA COLUNA 'valor' POR CRIME")
    print("=" * 70)
    
    resultados = []
    
    for crime in sorted(df['crime'].unique()):
        dados = df[df['crime'] == crime]['valor']
        
        media = dados.mean()
        mediana = dados.median()
        desvio = dados.std()
        minimo = dados.min()
        maximo = dados.max()
        moda = dados.mode().iloc[0] if not dados.mode().empty else 0
        q1 = dados.quantile(0.25)
        q3 = dados.quantile(0.75)
        total = dados.sum()
        pct_zeros = (dados == 0).sum() / len(dados) * 100
        
        resultados.append({
            'Crime': crime,
            'Média': round(media, 2),
            'Mediana': round(mediana, 2),
            'Desvio-padrão': round(desvio, 2),
            'Mínimo': int(minimo),
            'Máximo': int(maximo),
            'Moda': int(moda),
            'Quartil 25%': int(q1),
            'Quartil 75%': int(q3),
            'Total (Soma)': int(total),
            '% Zeros': round(pct_zeros, 1)
        })
    
    df_resultado = pd.DataFrame(resultados)
    
    linha_total = {
        'Crime': 'TOTAL GERAL',
        'Média': round(df['valor'].mean(), 2),
        'Mediana': round(df['valor'].median(), 2),
        'Desvio-padrão': round(df['valor'].std(), 2),
        'Mínimo': int(df['valor'].min()),
        'Máximo': int(df['valor'].max()),
        'Moda': int(df['valor'].mode().iloc[0]),
        'Quartil 25%': int(df['valor'].quantile(0.25)),
        'Quartil 75%': int(df['valor'].quantile(0.75)),
        'Total (Soma)': int(df['valor'].sum()),
        '% Zeros': round((df['valor'] == 0).sum() / len(df) * 100, 1)
    }
    
    df_resultado = pd.concat([df_resultado, pd.DataFrame([linha_total])], ignore_index=True)
    
    print(df_resultado.to_string(index=False))
    df_resultado.to_csv('tabela_1_crimes.csv', index=False)
    print("Tabela 1 salva.'")
    
    return df_resultado

def tabela_2_matriz_correlacao(df):
    print("\n" + "=" * 70)
    print("TABELA 2: MATRIZ DE CORRELAÇÃO ENTRE CRIMES")
    print("=" * 70)
    
    pivot = df.pivot_table(
        index=['municipio', 'ano', 'mes'],
        columns='crime',
        values='valor',
        aggfunc='sum'
    ).fillna(0)
    
    correlacao = pivot.corr()
    
    correlacao = correlacao.round(3)
    
    print("\nMatriz de Correlação:")
    print(correlacao.to_string())
    
    correlacao.to_csv('tabela_2_correlacao.csv')
    print("\nTabela 2 salva.'")
    
    print("\nInterpretação das correlações mais fortes:")
    pares = []
    for i in range(len(correlacao.columns)):
        for j in range(i+1, len(correlacao.columns)):
            pares.append({
                'crime1': correlacao.columns[i],
                'crime2': correlacao.columns[j],
                'correlacao': correlacao.iloc[i, j]
            })
    
    pares = sorted(pares, key=lambda x: abs(x['correlacao']), reverse=True)
    
    for par in pares[:5]:
        print(f"  {par['crime1']} x {par['crime2']}: {par['correlacao']:.3f}")
    
    return correlacao

def tabela_3_evolucao_temporal(df):
    print("\n" + "=" * 70)
    print("TABELA 3: EVOLUÇÃO TEMPORAL (MÉDIA POR ANO)")
    print("=" * 70)
    
    anos = sorted(df['ano'].unique())
    base_ano = anos[0]
    total_base = df[df['ano'] == base_ano]['valor'].sum()
    
    resultados = []
    
    for ano in anos:
        dados_ano = df[df['ano'] == ano]['valor']
        
        media = dados_ano.mean()
        mediana = dados_ano.median()
        total = dados_ano.sum()
        pct_relacao = (total / total_base * 100) if total_base > 0 else 0
        
        resultados.append({
            'Ano': ano,
            'Média': round(media, 2),
            'Mediana': round(mediana, 2),
            'Total (Soma)': int(total),
            '% em relação ao ano base': round(pct_relacao, 1)
        })
    
    df_resultado = pd.DataFrame(resultados)
    
    print(df_resultado.to_string(index=False))
    df_resultado.to_csv('tabela_3_evolucao.csv', index=False)
    print("\nTabela 3 salva.csv'")
    
    variacao = ((resultados[-1]['Total (Soma)'] / resultados[0]['Total (Soma)']) - 1) * 100
    print(f"\nTendência: {'Redução' if variacao < 0 else 'Aumento'} de {abs(variacao):.1f}% no período")
    
    return df_resultado

def gerar_relatorio_completo(df):
    print("\n" + "=" * 70)
    print("RELATÓRIO ESTATÍSTICO - DADOS CRIMINAIS RS")
    print("=" * 70)
    print(f"Data da análise: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"Total de registros: {len(df)}")
    print(f"Período: {df['ano'].min()} - {df['ano'].max()}")
    print(f"Municípios: {', '.join(df['municipio'].unique())}")
    print(f"Tipos de crime: {', '.join(df['crime'].unique())}")
    
    tabela_1 = tabela_1_detalhamento_por_crime(df)
    tabela_2 = tabela_2_matriz_correlacao(df)
    tabela_3 = tabela_3_evolucao_temporal(df)
    
    return {
        'tabela_1': tabela_1,
        'tabela_2': tabela_2,
        'tabela_3': tabela_3
    }

print("\n" + "=" * 70)
print("SCRIPT DE ANÁLISE ESTATÍSTICA - 3 TABELAS")
print("=" * 70)

df = extrair_dados_excel(caminho_arquivo)

if df is not None:
    resultados = gerar_relatorio_completo(df)
    
    print("\n" + "=" * 70)
    print("=" * 70)
    
    print("\nRESUMO:")
    print(f"   Média geral: {df['valor'].mean():.2f}")
    print(f"   Mediana geral: {df['valor'].median():.2f}")
    print(f"   Desvio padrão geral: {df['valor'].std():.2f}")
    print(f"   Total de ocorrências: {df['valor'].sum():.0f}")
    print(f"   Percentual de zeros: {(df['valor'] == 0).sum()/len(df)*100:.1f}%")
    
    print("\nArquivos gerados:")
    print("   - tabela_1_crimes.csv")
    print("   - tabela_2_correlacao.csv")
    print("   - tabela_3_evolucao.csv")
else:
    print("\nERRO, não foi possível extrair os dados.")