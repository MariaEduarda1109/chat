import os
from db import get_connection
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from user import KEYS_DIR, generate_keys, save_private_key

from datetime import datetime, timedelta

# Carrega a chave privada
def load_private_key(username, senha_chave):
    path = os.path.join(KEYS_DIR, f"{username}_priv.pem")
    if not os.path.exists(path):
        print("Chave privada não encontrada!")
        return None
    try:
        with open(path, "rb") as f:
            return RSA.import_key(f.read(), passphrase=senha_chave)
    except ValueError:
        print("Senha da chave privada incorreta ou inválida!")
        return None

# Busca a chave pública do usuário
def get_public_key(destinatario_id):

    #Retorna a chave pública ativa e válida do destinatário
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, chave, validade FROM chave_publica
            WHERE usuario_id=%s AND ativa=TRUE
            ORDER BY validade DESC LIMIT 1
        """, (destinatario_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        if result:
            chave_id, chave_str, validade = result
            if validade and validade > datetime.now():
                return RSA.import_key(chave_str)
    return None

# Gera uma nova chave 
def ensure_valid_key(username, usuario_id, senha_chave):

   #Verifica se existe chave pública válida do usuário.
    #Se não existir ou estiver expirada, gera novo par de chaves.
    #Retorna a chave pública RSA.
    
    public_key = get_public_key(usuario_id)
    if public_key:
        return public_key

    # Gera novo par de chaves
    private_key_bytes, public_key_bytes = generate_keys(senha_chave)

    # Salvar chave privada localmente
    save_private_key(username, private_key_bytes)

    # Insere chave pública no banco
    validade = datetime.now() + timedelta(days=30)
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chave_publica (usuario_id, chave, validade, ativa) VALUES (%s, %s, %s, TRUE)",
            (usuario_id, public_key_bytes.decode(), validade)
        )
        conn.commit()
        cursor.close()
        conn.close()
    print(f"🔑 Nova chave gerada para {username}")
    return RSA.import_key(public_key_bytes)

# Criptografa a mensagem
def encrypt_message(public_key, mensagem):
    cipher = PKCS1_OAEP.new(public_key)
    return cipher.encrypt(mensagem.encode("utf-8"))

# Decriptografa a mensagem
def decrypt_message(private_key, mensagem_cifrada):
    cipher = PKCS1_OAEP.new(private_key)
    return cipher.decrypt(mensagem_cifrada).decode("utf-8")

# ENvia a mensagem
def send_message(remetente_id, remetente_name, username, senha_chave, destinatario_id, mensagem):
    # Garante que o emissor tenha chave válida
    ensure_valid_key(username, remetente_id, senha_chave)

    # Busca chave pública do destinatário
    public_key_dest = get_public_key(destinatario_id)
    if not public_key_dest:
        print("Nenhuma chave pública válida do destinatário!")
        return

    mensagem_cifrada = encrypt_message(public_key_dest, mensagem)

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO mensagem (remetente_id, destinatario_id, conteudo, chave_publica, lida_emissor, lida_receptor)
            VALUES (%s, %s, %s, %s, 1, 0)
        """, (remetente_id, destinatario_id, mensagem_cifrada.hex(), public_key_dest.export_key().decode()))
        conn.commit()
        cursor.close()
        conn.close()
        print(f"Mensagem enviada de {remetente_name} para {destinatario_id}")

# Recebe as mensagens
def receive_messages(destinatario_id, username, senha_chave):
    private_key = load_private_key(username, senha_chave)
    if not private_key:
        return []

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, remetente_id, conteudo FROM mensagem
            WHERE destinatario_id=%s AND lida_receptor=0
            ORDER BY data_envio ASC
        """, (destinatario_id,))
        mensagens = cursor.fetchall()
        resultado = []

        for mid, remetente_id, conteudo_hex in mensagens:
            try:
                conteudo_hex = conteudo_hex.strip()
                # Validar se é hexadecimal
                if all(c in "0123456789abcdefABCDEF" for c in conteudo_hex):
                    conteudo_bytes = bytes.fromhex(conteudo_hex)
                    texto = decrypt_message(private_key, conteudo_bytes)
                    resultado.append((remetente_id, texto))
                    # Marcar como lida pelo receptor
                    cursor.execute("UPDATE mensagem SET lida_receptor=1 WHERE id=%s", (mid,))
                else:
                    print(f"Conteúdo inválido, não é hexadecimal: {conteudo_hex[:30]}...")
            except Exception as e:
                print(f"Erro ao decifrar: {e}")

        conn.commit()
        cursor.close()
        conn.close()
        return resultado
    return []
