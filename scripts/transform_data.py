from extract_and_save_data import connect_mongo, create_connect_db, create_connect_collection
import pandas as pd
import re

def visualize_collection(col):
    
    print("Documentos na coleção:")
    for document in col.find():
        print(document)
    print("-" * 30)

def rename_column(col, col_name, new_name):
   
    update_result = col.update_many(
        {col_name: {"$exists": True}},
        {"$rename": {col_name: new_name}}
    )
    print(f"Colunas renomeadas: {update_result.modified_count} documentos afetados.")
    print("-" * 30)

def select_category(col, category):
    
    documents = list(col.find({"categoria": category}))
    print(f"Documentos da categoria '{category}': {len(documents)} encontrados.")
    print("-" * 30)
    return documents

def make_regex(col, regex):
    
    documents = list(col.find({"$where": f"function() {{ for (var key in this) {{ if (new RegExp('{regex}').test(this[key])) return true; }} return false; }}"}))
    print(f"Documentos que correspondem à regex '{regex}': {len(documents)} encontrados.")
    print("-" * 30)
    return documents

def create_dataframe(lista):
  
    df = pd.DataFrame(lista)
    if '_id' in df.columns:
        df = df.drop(columns=['_id'])  # Remover a coluna _id, se existir
    print("DataFrame criado com sucesso!")
    print("-" * 30)
    return df

def format_date(df):
    
    if 'data_venda' in df.columns:
        df['data_venda'] = pd.to_datetime(df['data_venda'], errors='coerce').dt.strftime('%Y-%m-%d')
        print("Coluna 'data_venda' formatada para 'ano-mes-dia'.")
    else:
        print("Coluna 'data_venda' não encontrada no DataFrame.")
    print("-" * 30)
    return df

def save_csv(df, path):
    
    df.to_csv(path, index=False)
    print(f"DataFrame salvo como CSV em: {path}")
    print("-" * 30)

if __name__ == "__main__":
   
    client = connect_mongo("mongodb://localhost:27017/")
    db = create_connect_db(client, "db_produtos_desafio")
    col = create_connect_collection(db, "produtos")

    # 1. Visualizar a coleção (opcional, para verificar os dados antes das transformações)
    print("Visualizando a coleção original:")
    visualize_collection(col)

    # 2. Renomear as colunas "lat" para "Latitude" e "lon" para "Longitude"
    print("Renomeando colunas 'lat' e 'lon'...")
    rename_column(col, "lat", "Latitude")
    rename_column(col, "lon", "Longitude")
    print("Visualizando a coleção após renomear colunas:")
    visualize_collection(col) # Visualizar para confirmar as mudanças

    # 3. Selecionar os dados da categoria "livros" e salvá-los em CSV
    print("Selecionando e salvando dados da categoria 'livros'...")
    livros_docs = select_category(col, "livros")
    if livros_docs:
        df_livros = create_dataframe(livros_docs)
        df_livros = format_date(df_livros) # Formatar a data para o CSV de livros
        save_csv(df_livros, "livros.csv")
    else:
        print("Nenhum documento encontrado para a categoria 'livros'.")
    print("-" * 30)

    # 4. Filtrar os produtos vendidos a partir de 2021 e salvá-los em CSV
    print("Filtrando e salvando produtos vendidos a partir de 2021...")
    # Para filtrar por ano, precisamos converter a data de venda no MongoDB
    # ou filtrar no DataFrame após a criação. Vamos filtrar no DataFrame para simplificar.
    all_docs = list(col.find())
    if all_docs:
        df_all = create_dataframe(all_docs)
        df_all = format_date(df_all) # Garante que a coluna de data esteja formatada antes de filtrar

        # Filtrar o DataFrame
        df_2021_onwards = df_all[pd.to_datetime(df_all['data_venda']).dt.year >= 2021]
        save_csv(df_2021_onwards, "produtos_apos_2021.csv")
    else:
        print("Nenhum documento encontrado na coleção para filtrar.")
    print("-" * 30)

    # Fechar a conexão com o MongoDB
    client.close()
    print("Conexão com MongoDB fechada.")