
import tkinter as tk
from tkinter import ttk, messagebox
from conexao import conectar


# Função para limpar a área principal
def limpar_conteudo():
    for widget in conteudo.winfo_children():
        widget.destroy()


# Função para trocar as telas
def mostrar_tela(nome):
    limpar_conteudo()

    titulo = tk.Label(
        conteudo,
        text=nome,
        font=("Arial", 20, "bold"),
        bg="#f2f2f2",
        fg="#1e293b"
    )

    titulo.pack(anchor="w", padx=30, pady=40)

    if nome == "Produtos":
        carregar_produtos()

    elif nome == "Cadastrar produto":
        tela_cadastro()


# Função para carregar produtos
def carregar_produtos():
    conexao = conectar()

    if conexao is None:
        messagebox.showerror("Erro", "Não foi possível conectar ao banco.")
        return

    cursor = conexao.cursor()

    try:
        cursor.execute(
            "SELECT id, sku, nome, preco, quantidade FROM produtos"
        )

        produtos = cursor.fetchall()

        tabela = ttk.Treeview(
            conteudo,
            columns=("ID", "SKU", "Nome", "Preço", "Quantidade"),
            show="headings"
        )

        tabela.pack(fill="both", expand=True, padx=30, pady=20)

        for coluna in ("ID", "SKU", "Nome", "Preço", "Quantidade"):
            tabela.heading(coluna, text=coluna)

        tabela.column("ID", width=50, anchor="center")
        tabela.column("SKU", width=100, anchor="center")
        tabela.column("Nome", width=100, anchor="center")
        tabela.column("Preço", width=100, anchor="center")
        tabela.column("Quantidade", width=100, anchor="center")

        for produto in produtos:
            tabela.insert("", "end", values=produto)

    except Exception as erro:
        messagebox.showerror("Erro", f"Erro ao carregar produtos: {erro}")

    finally:
        cursor.close()
        conexao.close()


# Função para exibir o formulário
def tela_cadastro():

    formulario = tk.Frame(conteudo, bg="#f2f2f2")
    formulario.pack(anchor="nw", padx=30, pady=10)

    campos = [
        ("Nome do produto", "nome"),
        ("SKU", "sku"),
        ("Preço", "preco"),
        ("Quantidade", "quantidade")
    ]

    entradas = {}

    for linha, (texto, chave) in enumerate(campos):

        label = tk.Label(
            formulario,
            text=texto,
            font=("Arial", 11),
            bg="#f2f2f2"
        )

        label.grid(row=linha, column=0, sticky="w", pady=10)

        entrada = tk.Entry(
            formulario,
            font=("Arial", 11),
            width=35
        )

        entrada.grid(row=linha, column=1, padx=15, pady=10)

        entradas[chave] = entrada

    # Função para salvar o produto
    def salvar_produto():

        nome = entradas["nome"].get().strip()
        sku_texto = entradas["sku"].get().strip()
        preco_texto = entradas["preco"].get().strip()
        quantidade_texto = entradas["quantidade"].get().strip()

        # Validar nome
        if not nome:
            messagebox.showwarning("Atenção", "Informe o nome do produto.")
            return

        # Validar SKU
        try:
            sku = int(sku_texto)

            if sku < 1:
                raise ValueError

        except ValueError:
            messagebox.showwarning("Atenção", "Digite um SKU inteiro válido.")
            return

        # Validar preço
        try:
            preco = float(preco_texto.replace(",", "."))

            if preco < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning("Atenção", "Digite um preço válido.")
            return

        # Validar quantidade
        try:
            quantidade = int(quantidade_texto)

            if quantidade < 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning("Atenção", "Digite uma quantidade válida.")
            return

        conexao = conectar()

        if conexao is None:
            messagebox.showerror("Erro", "Não foi possível conectar ao banco.")
            return

        cursor = conexao.cursor()

        try:
            sql = """
                INSERT INTO produtos (nome, sku, preco, quantidade)
                VALUES (%s, %s, %s, %s)
            """

            valores = (nome, sku, preco, quantidade)

            cursor.execute(sql, valores)
            conexao.commit()

            messagebox.showinfo(
                "Sucesso",
                "Produto cadastrado com sucesso!"
            )

            # Limpar os campos
            for entrada in entradas.values():
                entrada.delete(0, tk.END)

        except Exception as erro:
            conexao.rollback()
            messagebox.showerror("Erro", f"Não foi possível cadastrar: {erro}")

        finally:
            cursor.close()
            conexao.close()

    # Botão salvar
    botao_salvar = tk.Button(
        formulario,
        text="Salvar produto",
        font=("Arial", 11, "bold"),
        bg="#1e293b",
        fg="white",
        activebackground="#334155",
        activeforeground="white",
        relief="flat",
        padx=20,
        pady=8,
        command=salvar_produto
    )

    botao_salvar.grid(
        row=len(campos),
        column=1,
        sticky="w",
        padx=15,
        pady=20
    )


# Janela principal
janela = tk.Tk()
janela.title("Sistema de Estoque")
janela.geometry("1000x600")
janela.configure(bg="#f2f2f2")


# Menu lateral
menu = tk.Frame(
    janela,
    bg="#1e293b",
    width=220
)

menu.pack(side="left", fill="y")
menu.pack_propagate(False)


# Título do menu
titulo = tk.Label(
    menu,
    text="ESTOQUE",
    font=("Arial", 18, "bold"),
    fg="white",
    bg="#1e293b"
)

titulo.pack(pady=30)


# Área principal
conteudo = tk.Frame(
    janela,
    bg="#f2f2f2"
)

conteudo.pack(side="right", fill="both", expand=True)


# Botões do menu
opcoes = ["Dashboard", "Produtos", "Cadastrar produto"]

for opcao in opcoes:

    botao = tk.Button(
        menu,
        text=opcao,
        font=("Arial", 11),
        fg="white",
        bg="#334155",
        activebackground="#475569",
        activeforeground="white",
        relief="flat",
        anchor="w",
        padx=20,
        command=lambda nome=opcao: mostrar_tela(nome)
    )

    botao.pack(fill="x", padx=10, pady=5)


# Abrir Dashboard inicialmente
mostrar_tela("Dashboard")


# Executar janela
janela.mainloop()
