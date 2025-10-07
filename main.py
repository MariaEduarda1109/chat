import tkinter as tk
from chat_gui_2 import ChatWindow  # Ajuste para usar a versão atualizada do GUI

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # Oculta a janela principal

    # Cria duas janelas de chat para os usuários
    janela1 = ChatWindow(root, "Usuário 1")
    janela2 = ChatWindow(root, "Usuário 2")

    root.mainloop()
