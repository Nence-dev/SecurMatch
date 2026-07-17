import sqlite3
import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk  # Requer: pip install Pillow

class SecurMatchAdmin:
    def __init__(self, root):
        self.root = root
        self.root.title("SecurMatch - Painel Administrativo V2")
        self.root.geometry("950x650")
        
        # Variáveis de Estado
        self.id_selecionado = None
        self.caminho_imagem_atual = ""
        self.caminho_pasta = os.path.dirname(os.path.abspath(__file__))
        self.pasta_imagens = os.path.join(self.caminho_pasta, 'imagens')
        
        # Garante que a pasta de imagens exista
        if not os.path.exists(self.pasta_imagens):
            os.makedirs(self.pasta_imagens)

        self.criar_interface()
        self.carregar_dados_produtos()
        self.carregar_combobox_compatibilidades()

    def conectar(self):
        caminho_banco = os.path.join(self.caminho_pasta, 'securmatch.db')
        return sqlite3.connect(caminho_banco)

    def criar_interface(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.aba_produtos = ttk.Frame(self.notebook)
        self.aba_compat = ttk.Frame(self.notebook)

        self.notebook.add(self.aba_produtos, text="📦 Cadastro de Produtos")
        self.notebook.add(self.aba_compat, text="🔗 Gerenciar Compatibilidades")

        self.construir_aba_produtos()
        self.construir_aba_compatibilidades()

    def construir_aba_produtos(self):
        frame_top = tk.Frame(self.aba_produtos)
        frame_top.pack(fill="x", padx=10, pady=10)

        frame_form = tk.LabelFrame(frame_top, text="Dados do Produto", padx=10, pady=10)
        frame_form.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(frame_form, text="Fabricante:").grid(row=0, column=0, sticky="w")
        self.entry_fabricante = tk.Entry(frame_form, width=20)
        self.entry_fabricante.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Modelo:").grid(row=0, column=2, sticky="w")
        self.entry_modelo = tk.Entry(frame_form, width=25)
        self.entry_modelo.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(frame_form, text="Classe:").grid(row=1, column=0, sticky="w")
        self.combo_classe = ttk.Combobox(frame_form, values=["Alarmes", "CFTV", "Controle de Acesso", "Automação", "Comunicação"], width=17)
        self.combo_classe.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Categoria:").grid(row=1, column=2, sticky="w")
        self.combo_categoria = ttk.Combobox(frame_form, values=["Central de Alarme", "Sensor Infravermelho", "Sensor Magnético", "Teclado", "Controle", "Sirene", "Câmera", "DVR"], width=22)
        self.combo_categoria.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(frame_form, text="Tecnologia:").grid(row=2, column=0, sticky="w")
        self.combo_tecnologia = ttk.Combobox(frame_form, values=["Com Fio", "Sem Fio", "Barramento", "Híbrida", "IP", "Analógica"], width=17)
        self.combo_tecnologia.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Frequência:").grid(row=2, column=2, sticky="w")
        self.entry_frequencia = tk.Entry(frame_form, width=22)
        self.entry_frequencia.grid(row=2, column=3, padx=5, pady=5)

        tk.Label(frame_form, text="Descrição:").grid(row=3, column=0, sticky="nw", pady=5)
        self.text_descricao = tk.Text(frame_form, width=50, height=5, font=("Arial", 9))
        self.text_descricao.grid(row=3, column=1, columnspan=3, padx=5, pady=5, sticky="w")

        frame_img = tk.LabelFrame(frame_top, text="Imagem", padx=10, pady=10)
        frame_img.pack(side="right", fill="y", padx=10)

        self.lbl_imagem = tk.Label(frame_img, text="Sem Imagem\n(Clique abaixo)", bg="#f8f9fa", width=20, height=8, relief="solid", bd=1)
        self.lbl_imagem.pack(padx=5, pady=5)
        tk.Button(frame_img, text="📷 Escolher Arquivo", command=self.escolher_imagem, bg="#e2e8f0", cursor="hand2").pack(fill="x", padx=5, pady=5)

        frame_botoes = tk.Frame(self.aba_produtos)
        frame_botoes.pack(fill="x", padx=10, pady=5)
        tk.Button(frame_botoes, text="Limpar", command=self.limpar_campos, width=15).pack(side="left", padx=5)
        tk.Button(frame_botoes, text="Salvar Produto", command=self.salvar_produto, bg="green", fg="white", width=20).pack(side="left", padx=5)

        frame_tabela = tk.Frame(self.aba_produtos)
        frame_tabela.pack(fill="both", expand=True, padx=10, pady=10)

        colunas = ("ID", "Fabricante", "Classe", "Modelo", "Categoria", "Tecnologia")
        self.tree_prod = ttk.Treeview(frame_tabela, columns=colunas, show="headings")
        for col in colunas:
            self.tree_prod.heading(col, text=col)
        self.tree_prod.column("ID", width=40)
        self.tree_prod.column("Classe", width=100)
        self.tree_prod.column("Modelo", width=180)

        scrollbar = ttk.Scrollbar(frame_tabela, orient="vertical", command=self.tree_prod.yview)
        self.tree_prod.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree_prod.pack(side="left", fill="both", expand=True)
        self.tree_prod.bind("<ButtonRelease-1>", self.selecionar_produto_linha)

    def escolher_imagem(self):
        caminho = filedialog.askopenfilename(title="Selecione imagem", filetypes=[("Imagens", "*.png *.jpg *.jpeg")])
        if caminho:
            self.caminho_imagem_atual = caminho
            self.mostrar_imagem(caminho)

    def mostrar_imagem(self, caminho):
        try:
            img = Image.open(caminho)
            img = img.resize((150, 120), Image.Resampling.LANCZOS)
            self.foto_tk = ImageTk.PhotoImage(img)
            self.lbl_imagem.config(image=self.foto_tk, text="")
        except: self.lbl_imagem.config(image='', text="Erro na Imagem")

    def carregar_dados_produtos(self):
        for row in self.tree_prod.get_children(): self.tree_prod.delete(row)
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT p.id, f.nome, p.classe, p.modelo, p.categoria, p.tecnologia 
                FROM produtos p JOIN fabricantes f ON p.fabricante_id = f.id
            ''')
            for linha in cursor.fetchall(): self.tree_prod.insert("", tk.END, values=linha)
        except sqlite3.OperationalError: pass # Banco pode não ter sido criado
        conn.close()
        self.carregar_combobox_compatibilidades()

    def selecionar_produto_linha(self, event):
        item = self.tree_prod.selection()
        if not item: return
        valores = self.tree_prod.item(item[0], "values")
        self.limpar_campos()
        self.id_selecionado = valores[0]
        self.entry_fabricante.insert(0, valores[1])
        self.combo_classe.set(valores[2])
        self.entry_modelo.insert(0, valores[3])
        self.combo_categoria.set(valores[4])
        self.combo_tecnologia.set(valores[5])
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT frequencia, imagem, descricao FROM produtos WHERE id=?", (self.id_selecionado,))
        res = cursor.fetchone()
        conn.close()
        if res:
            self.entry_frequencia.insert(0, res[0] or "")
            self.text_descricao.delete("1.0", tk.END)
            self.text_descricao.insert(tk.END, res[2] or "")
            if res[1] and os.path.exists(res[1]):
                self.caminho_imagem_atual = res[1]
                self.mostrar_imagem(res[1])

    def salvar_produto(self):
        fabricante = self.entry_fabricante.get().strip()
        classe = self.combo_classe.get().strip()
        modelo = self.entry_modelo.get().strip()
        categoria = self.combo_categoria.get().strip()
        tecnologia = self.combo_tecnologia.get().strip()
        frequencia = self.entry_frequencia.get().strip()
        descricao = self.text_descricao.get("1.0", tk.END).strip()

        if not fabricante or not modelo or not categoria or not classe:
            messagebox.showwarning("Aviso", "Campos obrigatórios: Fabricante, Classe, Modelo, Categoria.")
            return

        caminho_salvar_img = self.caminho_imagem_atual
        if self.caminho_imagem_atual and not self.caminho_imagem_atual.startswith(self.pasta_imagens):
            nome_arq = os.path.basename(self.caminho_imagem_atual)
            caminho_salvar_img = os.path.join(self.pasta_imagens, f"{modelo.replace(' ', '_')}_{nome_arq}")
            shutil.copy(self.caminho_imagem_atual, caminho_salvar_img)

        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT OR IGNORE INTO fabricantes (nome) VALUES (?)", (fabricante,))
            cursor.execute("SELECT id FROM fabricantes WHERE nome = ?", (fabricante,))
            fab_id = cursor.fetchone()[0]
            if self.id_selecionado:
                cursor.execute("UPDATE produtos SET fabricante_id=?, classe=?, modelo=?, categoria=?, tecnologia=?, frequencia=?, imagem=?, descricao=? WHERE id=?", 
                               (fab_id, classe, modelo, categoria, tecnologia, frequencia, caminho_salvar_img, descricao, self.id_selecionado))
            else:
                cursor.execute("INSERT INTO produtos (fabricante_id, classe, modelo, categoria, tecnologia, frequencia, imagem, descricao) VALUES (?,?,?,?,?,?,?,?)", 
                               (fab_id, classe, modelo, categoria, tecnologia, frequencia, caminho_salvar_img, descricao))
            conn.commit()
            messagebox.showinfo("Sucesso", "Produto salvo!")
            self.limpar_campos()
            self.carregar_dados_produtos()
        except Exception as e: messagebox.showerror("Erro", str(e))
        finally: conn.close()

    def limpar_campos(self):
        self.id_selecionado = None
        self.caminho_imagem_atual = ""
        self.entry_fabricante.delete(0, tk.END)
        self.entry_modelo.delete(0, tk.END)
        self.entry_frequencia.delete(0, tk.END)
        self.text_descricao.delete("1.0", tk.END)
        self.combo_classe.set(''); self.combo_categoria.set(''); self.combo_tecnologia.set('')
        self.lbl_imagem.config(image='', text="Sem Imagem")

    def construir_aba_compatibilidades(self):
        frame_top = tk.Frame(self.aba_compat)
        frame_top.pack(fill="x", padx=10, pady=10)

        tk.Label(frame_top, text="Produto Principal:").grid(row=0, column=0, sticky="w")
        self.combo_prod_princ = ttk.Combobox(frame_top, width=40)
        self.combo_prod_princ.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_top, text="Produto Compatível:").grid(row=1, column=0, sticky="w")
        self.combo_prod_comp = ttk.Combobox(frame_top, width=40)
        self.combo_prod_comp.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(frame_top, text="Notas Técnicas:").grid(row=2, column=0, sticky="w")
        self.entry_notas = tk.Entry(frame_top, width=43)
        self.entry_notas.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(frame_top, text="Adicionar Vínculo", command=self.adicionar_compatibilidade, bg="blue", fg="white").grid(row=2, column=2, padx=10)

        frame_tabela = tk.Frame(self.aba_compat)
        frame_tabela.pack(fill="both", expand=True, padx=10, pady=10)

        colunas = ("ID", "Produto Principal", "Produto Compatível", "Notas")
        self.tree_comp = ttk.Treeview(frame_tabela, columns=colunas, show="headings")
        for col in colunas: self.tree_comp.heading(col, text=col)
        self.tree_comp.column("ID", width=50)

        scrollbar = ttk.Scrollbar(frame_tabela, orient="vertical", command=self.tree_comp.yview)
        self.tree_comp.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree_comp.pack(side="left", fill="both", expand=True)

        tk.Button(self.aba_compat, text="Remover Selecionado", command=self.remover_compatibilidade, bg="red", fg="white").pack(pady=10)

    def carregar_combobox_compatibilidades(self):
        conn = self.conectar()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT id, modelo FROM produtos ORDER BY modelo")
            prods = cursor.fetchall()
            self.produtos_map = {f"{p[0]} - {p[1]}": p[0] for p in prods}
            valores = list(self.produtos_map.keys())
            
            if hasattr(self, 'combo_prod_princ'):
                self.combo_prod_princ['values'] = valores
                self.combo_prod_comp['values'] = valores
                
                for row in self.tree_comp.get_children(): self.tree_comp.delete(row)
                cursor.execute('''
                    SELECT c.id, p1.modelo, p2.modelo, c.notas_tecnicas
                    FROM compatibilidades c
                    JOIN produtos p1 ON c.produto_principal_id = p1.id
                    JOIN produtos p2 ON c.produto_compativel_id = p2.id
                ''')
                for linha in cursor.fetchall(): self.tree_comp.insert("", tk.END, values=linha)
        except sqlite3.OperationalError: pass
        conn.close()

    def adicionar_compatibilidade(self):
        p1_str = self.combo_prod_princ.get()
        p2_str = self.combo_prod_comp.get()
        notas = self.entry_notas.get()
        
        if not p1_str or not p2_str:
            messagebox.showwarning("Aviso", "Selecione ambos os produtos!")
            return
            
        p1_id = self.produtos_map.get(p1_str)
        p2_id = self.produtos_map.get(p2_str)
        
        if p1_id == p2_id:
            messagebox.showwarning("Aviso", "Não pode vincular o produto a ele mesmo.")
            return

        conn = self.conectar()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO compatibilidades (produto_principal_id, produto_compativel_id, notas_tecnicas) VALUES (?,?,?)", (p1_id, p2_id, notas))
            conn.commit()
            messagebox.showinfo("Sucesso", "Compatibilidade adicionada!")
            self.carregar_combobox_compatibilidades()
        except sqlite3.IntegrityError:
            messagebox.showwarning("Aviso", "Essa compatibilidade já existe.")
        finally:
            conn.close()

    def remover_compatibilidade(self):
        item = self.tree_comp.selection()
        if not item: return
        comp_id = self.tree_comp.item(item[0], "values")[0]
        
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM compatibilidades WHERE id=?", (comp_id,))
        conn.commit()
        conn.close()
        self.carregar_combobox_compatibilidades()

if __name__ == "__main__":
    root = tk.Tk()
    app = SecurMatchAdmin(root)
    root.mainloop()