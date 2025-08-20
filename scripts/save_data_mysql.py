import mysql.connector
import pandas as pd

# 1 - connect_mysql(host_name, user_name, pw): conecta ao servidor MySQL
def connect_mysql(host_name, user_name, pw):
    
    try:
        cnx = mysql.connector.connect(
            host=host_name,
            user=user_name,
            password=pw
        )
        print("Conexão com o MySQL estabelecida com sucesso!")
        return cnx
    except mysql.connector.Error as err:
        print(f"Erro ao conectar ao MySQL: {err}")
        return None

# 2 - create_cursor(cnx): cria e retorna um cursor
def create_cursor(cnx):
    if cnx:
        return cnx.cursor()
    return None

# 3 - create_database(cursor, db_name): cria um banco de dados
def create_database(cursor, db_name):

    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        print(f"Banco de dados '{db_name}' criado ou já existente.")
    except mysql.connector.Error as err:
        print(f"Erro ao criar o banco de dados: {err}")

# 4 - show_databases(cursor): exibe todos os bancos de dados existentes
def show_databases(cursor):
    
    try:
        cursor.execute("SHOW DATABASES")
        print("\nBancos de dados existentes:")
        for db in cursor:
            print(db[0])
    except mysql.connector.Error as err:
        print(f"Erro ao exibir bancos de dados: {err}")

# 5 - create_product_table(cursor, db_name, tb_name): cria uma tabela
def create_product_table(cursor, db_name, tb_name):
   
    try:
        cursor.execute(f"USE {db_name}")
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {tb_name} (
            id INT AUTO_INCREMENT PRIMARY KEY,
            titulo VARCHAR(255),
            autor VARCHAR(255),
            ano INT,
            genero VARCHAR(255),
            preco DECIMAL(10, 2)
        )
        """
        cursor.execute(create_table_query)
        print(f"Tabela '{tb_name}' criada ou já existente no banco de dados '{db_name}'.")
    except mysql.connector.Error as err:
        print(f"Erro ao criar a tabela: {err}")

# 6 - show_tables(cursor, db_name): lista todas as tabelas existentes no banco de dados especificado
def show_tables(cursor, db_name):
   
    try:
        cursor.execute(f"USE {db_name}")
        cursor.execute("SHOW TABLES")
        print(f"\nTabelas no banco de dados '{db_name}':")
        for tb in cursor:
            print(tb[0])
    except mysql.connector.Error as err:
        print(f"Erro ao exibir tabelas: {err}")

# 7 - read_csv(path): lê um arquivo csv e retorna um DataFrame
def read_csv(path):
   
    try:
        df = pd.read_csv(path)
        print(f"Arquivo CSV '{path}' lido com sucesso!")
        return df
    except FileNotFoundError:
        print(f"Erro: O arquivo CSV '{path}' não foi encontrado.")
        return None
    except Exception as e:
        print(f"Erro ao ler o arquivo CSV: {e}")
        return None

# 8 - add_product_data(cnx, cursor, df, db_name, tb_name): insere os dados do DataFrame à tabela
def add_product_data(cnx, cursor, df, db_name, tb_name):
    
    try:
        cursor.execute(f"USE {db_name}")
        sql_insert_query = f"""
        INSERT INTO {tb_name} (titulo, autor, ano, genero, preco)
        VALUES (%s, %s, %s, %s, %s)
        """
        data_to_insert = [tuple(row) for row in df[['titulo', 'autor', 'ano', 'genero', 'preco']].values]
        cursor.executemany(sql_insert_query, data_to_insert)
        cnx.commit()
        print(f"{cursor.rowcount} registros inseridos com sucesso na tabela '{tb_name}'.")
    except mysql.connector.Error as err:
        print(f"Erro ao inserir dados na tabela: {err}")

# Bloco principal para execução das funções
if __name__ == "__main__":
    # Configurações do banco de dados
    MYSQL_HOST = "localhost"
    MYSQL_USER = "root"  
    MYSQL_PASSWORD = "password"  

    DB_NAME = "db_produtos_teste"
    TABLE_NAME = "tb_livros"
    CSV_PATH = "../data/tabela_livros.csv"  

    # 1. Conectar ao servidor MySQL
    connection = connect_mysql(MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD)

    if connection:
        # 2. Criar um cursor
        cursor = create_cursor(connection)

        if cursor:
            
            create_database(cursor, DB_NAME)

            show_databases(cursor)

            create_product_table(cursor, DB_NAME, TABLE_NAME)

            show_tables(cursor, DB_NAME)

            df_livros = read_csv(CSV_PATH)

            if df_livros is not None:

                add_product_data(connection, cursor, df_livros, DB_NAME, TABLE_NAME)
            else:
                print("Não foi possível carregar os dados do CSV para inserção.")

            cursor.close()
            connection.close()
            print("\nConexão com o MySQL encerrada.")
        else:
            print("Não foi possível criar o cursor.")
    else:
        print("Não foi possível estabelecer a conexão com o MySQL.")