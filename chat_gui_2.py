import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox
import threading
import time
from chat import send_message, receive_messages
from user import get_all_users


class ChatWindow:
    def __init__(self, master, title):
        self.usuario = {"id": None, "name": None, "senha_chave": None}
        self.usuarios_map = {}  # inicializa para evitar erro

        # Criar janela principal ou secundária
        self.root = master if master else tk.Tk()
        if not master:
            self.root.title(title)
        else:
            self.root = tk.Toplevel(master)
            self.root.title(title)

        # Layout da tela
        frame_principal = tk.Frame(self.root, padx=10, pady=10)
        frame_principal.pack(expand=True, fill="both")

        # Área das mensagens
        self.txt_area = scrolledtext.ScrolledText(
            frame_principal, state="disabled", wrap="word", height=15
        )
        self.txt_area.pack(expand=True, fill="both", pady=(0, 10))

        # Seleciona o destinatário
        tk.Label(frame_principal, text="Destinatário:").pack(anchor="w")
        self.dest_var = tk.StringVar()
        self.dest_dropdown = tk.OptionMenu(frame_principal, self.dest_var, "")
        self.dest_dropdown.pack(fill="x", pady=(0, 10))

        # Entrada de mensagem
        tk.Label(frame_principal, text="Mensagem:").pack(anchor="w")
        self.entry_msg = tk.Entry(frame_principal)
        self.entry_msg.pack(fill="x", pady=(0, 10))

        # Botões
        frame_botoes = tk.Frame(frame_principal)
        frame_botoes.pack(fill="x")
        self.btn_login = tk.Button(frame_botoes, text="Login", command=self.login)
        self.btn_login.pack(side="left", expand=True, fill="x", padx=5)
        self.btn_enviar = tk.Button(frame_botoes, text="Enviar", command=self.enviar)
        self.btn_enviar.pack(side="right", expand=True, fill="x", padx=5)

        # Inicia thread de atualização
        threading.Thread(target=self.atualizar_mensagens, daemon=True).start()

    # Faz o login
    def login(self):
        self.usuario["name"] = simpledialog.askstring("Login", "Nome do usuário:")
        self.usuario["id"] = int(simpledialog.askstring("Login", "ID do usuário:"))
        self.usuario["senha_chave"] = simpledialog.askstring(
            "Senha da chave", "Digite a senha da chave privada:", show="*"
        )

        messagebox.showinfo("Login", f"Bem-vindo, {self.usuario['name']}!")

        # Atualiza lista de destinatários após login
        self.atualizar_destinatarios()

    # Atualiza a lista de usuaários
    def atualizar_destinatarios(self):
        usuarios = get_all_users(exclude_id=self.usuario["id"])
        menu = self.dest_dropdown["menu"]
        menu.delete(0, "end")

        self.usuarios_map.clear()
        for u in usuarios:
            self.usuarios_map[u["id"]] = u["nome"]
            menu.add_command(
                label=f"{u['id']} - {u['nome']}",
                command=lambda value=u["id"]: self.dest_var.set(value),
            )

        if usuarios:
            self.dest_var.set(usuarios[0]["id"])

    # Envio da mensagem
    def enviar(self):
        texto = self.entry_msg.get()
        if not texto:
            return
        if not self.dest_var.get():
            messagebox.showwarning("Erro", "Selecione um destinatário!")
            return

        destinatario_id = int(self.dest_var.get())
        send_message(
            self.usuario["id"],
            self.usuario["name"],
            self.usuario["name"],
            self.usuario["senha_chave"],
            destinatario_id,
            texto,
        )
        self.entry_msg.delete(0, tk.END)

    # Atualiza mensagem
    def atualizar_mensagens(self):
        while True:
            try:
                if self.usuario["id"] and self.usuario["senha_chave"]:
                    msgs = receive_messages(
                        self.usuario["id"], self.usuario["name"], self.usuario["senha_chave"]
                    )
                    if msgs:
                        self.txt_area.config(state="normal")
                        for remetente_id, texto in msgs:
                            nome = self.usuarios_map.get(remetente_id, str(remetente_id))
                            self.txt_area.insert(tk.END, f"{nome}: {texto}\n")
                        self.txt_area.yview(tk.END)
                        self.txt_area.config(state="disabled")
            except Exception as e:
                print("Erro ao atualizar mensagens:", e)
            time.sleep(1)


# Executa as janelas
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  

    janela1 = ChatWindow(root, "Usuário 1")
    janela2 = ChatWindow(root, "Usuário 2")

    root.mainloop()
