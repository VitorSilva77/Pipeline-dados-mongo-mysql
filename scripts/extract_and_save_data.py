import requests
import pymongo

def connect_mongo(uri: str):
    
    try:
        client = pymongo.MongoClient(uri)
        client.server_info()
        print("Conexão com MongoDB estabelecida com sucesso!")
        return client
    except pymongo.errors.ConnectionFailure as e:
        print(f"Não foi possível conectar ao MongoDB: {e}")
        return None

def create_connect_db(client: pymongo.MongoClient, db_name: str):
   
    if client is None:
        print("Cliente MongoDB não fornecido. Não é possível conectar ao banco de dados.")
        return None
    db = client[db_name]
    print(f"Conectado ao banco de dados: {db_name}")
    return db

def create_connect_collection(db: pymongo.database.Database, col_name: str):

    if db is None:
        print("Objeto de banco de dados MongoDB não fornecido. Não é possível conectar à coleção.")
        return None
    collection = db[col_name]
    print(f"Conectado à coleção: {col_name}")
    return collection

def extract_api_data(url: str):
   
    try:
        response = requests.get(url)
        response.raise_for_status()  
        print(f"Dados extraídos da API: {url}")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao extrair dados da API: {e}")
        return None

def insert_data(collection: pymongo.collection.Collection, data: list):
   
    if collection is None or not data:
        print("Coleção ou dados inválidos para inserção.")
        return 0
    try:
        result = collection.insert_many(data)
        print(f"{len(result.inserted_ids)} documentos inseridos na coleção.")
        return len(result.inserted_ids)
    except pymongo.errors.PyMongoError as e:
        print(f"Erro ao inserir dados no MongoDB: {e}")
        return 0