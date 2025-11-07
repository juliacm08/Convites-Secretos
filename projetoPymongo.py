import tkinter as tk
from tkinter import messagebox, ttk
from pymongo import MongoClient
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from bson import ObjectId

client = MongoClient("mongodb+srv://root:123@cluster0.27rzogn.mongodb.net/?appName=Cluster0")
database = client["DB_FestaAssombrada"]
colecao = database["visitantes_noite"]

chave_privada = rsa.generate_private_key(public_exponent=65537, key_size=2048)
chave_publica = chave_privada.public_key()

def criptografar(texto):
    return chave_publica.encrypt(
        texto.encode(),
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                     algorithm=hashes.SHA256(),
                     label=None)
    )

def descriptografar(cifra):
    try:
        return chave_privada.decrypt(
            cifra,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                         algorithm=hashes.SHA256(),
                         label=None)
        ).decode()
    except Exception:
        return "🔐 Informação protegida"

root = tk.Tk()
root.title("💀 Mansão da Meia-Noite – Visitantes 💀")
root.geometry("900x650")
root.configure(bg="#190022")

tk.Label(root, text="🕸 Painel de Visitantes Secretos 🕸",
         bg="#190022", fg="#d291ff", font=("Arial Black", 24, "bold")).pack(pady=15)

painel_filtro = tk.Frame(root, bg="#32004a", bd=3, relief="ridge")
painel_filtro.pack(pady=10, padx=10, fill="x")

tk.Label(painel_filtro, text="Nome:", bg="#32004a", fg="white", font=("Arial", 12)).grid(row=0, column=0, padx=5)
campo_busca = tk.Entry(painel_filtro, font=("Arial", 12), width=20)
campo_busca.grid(row=0, column=1, padx=5)

tk.Label(painel_filtro, text="Confirmação:", bg="#32004a", fg="white", font=("Arial", 12)).grid(row=0, column=2, padx=5)
filtro_confirmacao = ttk.Combobox(painel_filtro, values=["", "SIM", "NÃO", "TALVEZ"], width=10, font=("Arial", 11))
filtro_confirmacao.grid(row=0, column=3, padx=5)

tk.Button(painel_filtro, text="🔍 Buscar", command=lambda: atualizar_tabela(),
          bg="#b76cff", fg="black", font=("Arial", 11, "bold")).grid(row=0, column=4, padx=10)

tk.Button(painel_filtro, text="Mostrar Todos",
          command=lambda: (campo_busca.delete(0, tk.END), filtro_confirmacao.set(""), atualizar_tabela()),
          bg="#ff9cf0", fg="black", font=("Arial", 11, "bold")).grid(row=0, column=5, padx=10)

estilo = ttk.Style()
estilo.configure("Treeview",
                 background="#2e0040",
                 foreground="white",
                 rowheight=28,
                 fieldbackground="#2e0040",
                 font=("Arial", 12))
estilo.configure("Treeview.Heading",
                 background="#b76cff",
                 foreground="black",
                 font=("Arial Black", 13, "bold"))
estilo.map("Treeview", background=[("selected", "#ff9cf0")])

tabela = ttk.Treeview(root, columns=("Nome", "Email", "Celular", "Confirmação"), show="headings")
for coluna in ("Nome", "Email", "Celular", "Confirmação"):
    tabela.heading(coluna, text=coluna)
tabela.pack(pady=15, fill="both", expand=True)
tabela.tag_configure("linha", background="#39004a")

formulario = tk.LabelFrame(root, text="👻 Detalhes do Visitante 👻",
                           bg="#32004a", fg="white", font=("Arial Black", 13),
                           bd=4, relief="ridge")
formulario.pack(padx=15, pady=15, fill="x")

def criar_label(texto, linha):
    tk.Label(formulario, text=texto, bg="#32004a", fg="white", font=("Arial", 12)).grid(row=linha, column=0, padx=10, pady=6, sticky="e")

criar_label("Nome:", 0)
entrada_nome = tk.Entry(formulario, font=("Arial", 12), width=30)
entrada_nome.grid(row=0, column=1, padx=10, pady=6)

criar_label("Email:", 1)
entrada_email = tk.Entry(formulario, font=("Arial", 12), width=30)
entrada_email.grid(row=1, column=1, padx=10, pady=6)

criar_label("Celular:", 2)
entrada_celular = tk.Entry(formulario, font=("Arial", 12), width=30)
entrada_celular.grid(row=2, column=1, padx=10, pady=6)

criar_label("Confirmação:", 3)
entrada_confirmacao = ttk.Combobox(formulario, values=["SIM", "NÃO", "TALVEZ"], width=28, font=("Arial", 12))
entrada_confirmacao.grid(row=3, column=1, padx=10, pady=6)

id_selecionado = None

def atualizar_tabela():
    tabela.delete(*tabela.get_children())
    filtro = {}
    if campo_busca.get():
        filtro["nome"] = {"$regex": campo_busca.get(), "$options": "i"}
    if filtro_confirmacao.get():
        filtro["confirmacao"] = filtro_confirmacao.get()

    for pessoa in colecao.find(filtro):
        email = descriptografar(pessoa["email"]) if isinstance(pessoa["email"], (bytes, bytearray)) else pessoa.get("email", "")
        celular = descriptografar(pessoa["celular"]) if isinstance(pessoa["celular"], (bytes, bytearray)) else pessoa.get("celular", "")
        tabela.insert("", "end", iid=str(pessoa["_id"]),
                      values=(pessoa.get("nome", ""), email, celular, pessoa.get("confirmacao", "")),
                      tags=("linha",))

def limpar_campos():
    entrada_nome.delete(0, tk.END)
    entrada_email.delete(0, tk.END)
    entrada_celular.delete(0, tk.END)
    entrada_confirmacao.set("")
    global id_selecionado
    id_selecionado = None

def adicionar_visitante():
    nome = entrada_nome.get().strip()
    email = entrada_email.get().strip()
    celular = entrada_celular.get().strip()
    confirmacao = entrada_confirmacao.get().strip()

    if not nome or not email or not celular or not confirmacao:
        messagebox.showwarning("Aviso", "Por favor, preencha todos os campos.")
        return

    colecao.insert_one({
        "nome": nome,
        "email": criptografar(email),
        "celular": criptografar(celular),
        "confirmacao": confirmacao
    })
    messagebox.showinfo("Sucesso", f"🎉 {nome} foi adicionado à lista da meia-noite!")
    atualizar_tabela()
    limpar_campos()

def selecionar_registro():
    global id_selecionado
    selecionado = tabela.selection()
    if not selecionado:
        messagebox.showwarning("Seleção", "Escolha um registro na tabela primeiro.")
        return
    id_selecionado = selecionado[0]
    valores = tabela.item(id_selecionado, "values")
    entrada_nome.delete(0, tk.END)
    entrada_email.delete(0, tk.END)
    entrada_celular.delete(0, tk.END)
    entrada_confirmacao.set("")
    entrada_nome.insert(0, valores[0])
    entrada_email.insert(0, valores[1])
    entrada_celular.insert(0, valores[2])
    entrada_confirmacao.set(valores[3])

def atualizar_visitante():
    global id_selecionado
    if not id_selecionado:
        messagebox.showwarning("Erro", "Nenhum visitante foi selecionado.")
        return

    nome = entrada_nome.get().strip()
    email = entrada_email.get().strip()
    celular = entrada_celular.get().strip()
    confirmacao = entrada_confirmacao.get().strip()

    dados_novos = {}
    if nome:
        dados_novos["nome"] = nome
    if email and email != "🔐 Informação protegida":
        dados_novos["email"] = criptografar(email)
    if celular and celular != "🔐 Informação protegida":
        dados_novos["celular"] = criptografar(celular)
    if confirmacao:
        dados_novos["confirmacao"] = confirmacao

    if not dados_novos:
        messagebox.showwarning("Atenção", "Nada novo foi inserido.")
        return

    colecao.update_one({"_id": ObjectId(id_selecionado)}, {"$set": dados_novos})
    messagebox.showinfo("Atualizado", "🕯 Registro atualizado com sucesso.")
    atualizar_tabela()
    limpar_campos()

def remover_visitante():
    global id_selecionado
    if not id_selecionado:
        messagebox.showwarning("Erro", "Selecione um visitante para remover.")
        return
    confirmar = messagebox.askyesno("Confirmação", "Deseja realmente remover este visitante da lista?")
    if confirmar:
        colecao.delete_one({"_id": ObjectId(id_selecionado)})
        messagebox.showinfo("Removido", "💀 Visitante apagado da lista.")
        atualizar_tabela()
        limpar_campos()

painel_botoes = tk.Frame(root, bg="#190022")
painel_botoes.pack(pady=10)

tk.Button(painel_botoes, text="Adicionar", command=adicionar_visitante,
          bg="#b76cff", fg="white", font=("Arial", 12, "bold"), width=14).grid(row=0, column=0, padx=10)
tk.Button(painel_botoes, text="Selecionar Registro", command=selecionar_registro,
          bg="#ff9cf0", fg="black", font=("Arial", 12, "bold"), width=18).grid(row=0, column=1, padx=10)
tk.Button(painel_botoes, text="Atualizar", command=atualizar_visitante,
          bg="#8b00cc", fg="white", font=("Arial", 12, "bold"), width=14).grid(row=0, column=2, padx=10)
tk.Button(painel_botoes, text="Remover", command=remover_visitante,
          bg="#5c0078", fg="white", font=("Arial", 12, "bold"), width=14).grid(row=0, column=3, padx=10)
tk.Button(painel_botoes, text="Limpar Campos", command=limpar_campos,
          bg="#2e003e", fg="white", font=("Arial", 12, "bold"), width=16).grid(row=0, column=4, padx=10)

atualizar_tabela()
root.mainloop()