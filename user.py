import os
import hashlib
from db import get_connection
from Crypto.PublicKey import RSA
import datetime

# Salva a chave privada do usuário
KEYS_DIR = "keys"
os.makedirs(KEYS_DIR, exist_ok=True)

#  Gera o hash da senha do login
def hash_password(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

# Gera a chave RSA
def generate_keys(senha_chave):
    key = RSA.generate(2048)
    private_key = key.export_key(
        passphrase=senha_chave,
        pkcs=8,
        protection="PBKDF2WithHMAC-SHA1AndAES256-CBC"
    )
    public_key = key.publickey().export_key()
    return private_key, public_key

# Salva a chave privada em um arquivo local
def save_private_key(username, private_key):
    path = os.path.join(KEYS_DIR, f"{username}_priv.pem")
    with open(path, "wb") as f:
        f.write(private_key)
    print(f"Chave privada salva em {path}")

# Cria o usuário
def register_user():
    nome = input("Nome: ")
    email = input("Email: ")
    senha = input("Senha de login: ")
    senha_chave = input("Senha para proteger a chave privada: ")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Hash da senha
        senha_hash = hash_password(senha)

        # Inserir usuário no banco
        cursor.execute(
            "INSERT INTO usuario (nome, email, senha_hash) VALUES (%s, %s, %s)",
            (nome, email, senha_hash)
        )
        usuario_id = cursor.lastrowid

        # Gerar chaves
        private_key, public_key = generate_keys(senha_chave)
        validade = datetime.datetime.now() + datetime.timedelta(days=30)

        # Inserir chave pública no banco
        cursor.execute(
            "INSERT INTO chave_publica (usuario_id, chave, validade, ativa) VALUES (%s, %s, %s, TRUE)",
            (usuario_id, public_key.decode(), validade)
        )
        conn.commit()

        # Salvar chave privada localmente
        save_private_key(nome, private_key)

        print(f"Usuário '{nome}' cadastrado com sucesso!")

    except Exception as e:
        print(f"Erro: {e}")
    finally:
        cursor.close()
        conn.close()

# Retorna todos os usuários do banco
def get_all_users(exclude_id=None):

    conn = get_connection(dictionary=True)
    usuarios = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        if exclude_id:
            cursor.execute("SELECT id, nome FROM usuario WHERE id != %s", (exclude_id,))
        else:
            cursor.execute("SELECT id, nome FROM usuario")
        usuarios = cursor.fetchall()
        cursor.close()
        conn.close()
    return usuarios

if __name__ == "__main__":
    register_user()
