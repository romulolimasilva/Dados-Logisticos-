import pandas as pd

# Caminho do arquivo
caminho = r"C:\streamlit\dashvendas\base_data\base_logistica.xlsx"

# Leitura da base
df = pd.read_excel(caminho)

# Visualizar dados
print(df.head())
print(df.info())

# Remover espaços em branco dos nomes das colunas
df.columns = df.columns.str.strip()
# Remover linhas totalmente vazias
df = df.dropna(how='all')
# Preencher valores nulos (exemplo)
df = df.fillna(0)
df.to_excel(r"C:\streamlit\dashvendas\base_data\base_tratada.xlsx", index=False)