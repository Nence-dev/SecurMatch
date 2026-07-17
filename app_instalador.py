import sqlite3
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk

class ScrollableFrame(ttk.Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg="#f4f6f9", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#f4f6f9")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind('<Configure>', self._on_canvas_configure)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

class WrappingFrame(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.bind('<Configure>', self._on_configure)

    def _on_configure(self, event=None):
        largura = self.winfo_width()
        if largura <= 1: return
        x, y, max_altura = 0, 0, 0
        for w in self.winfo_children():
            w.update_idletasks()
            wd, ht = w.winfo_reqwidth(), w.winfo_reqheight()
            if x + wd > largura and x > 0:
                x = 0
                y += max_altura + 10
                max_altura = 0
            w.place(x=x, y=y)
            x += wd + 10
            max_altura = max(max_altura, ht)
        self.config(height=y + max_altura)

class SecurMatchClient:
    def __init__(self, root):
        self.root = root
        self.root.title("SecurMatch - Instalador")
        self.root.geometry("1024x720")
        self.root.configure(bg="#f4f6f9")
        
        self.caminho_pasta = os.path.dirname(os.path.abspath(__file__))
        self.pasta_imagens = os.path.join(self.caminho_pasta, 'imagens')
        
        self.image_refs = []
        self.logo_header_img = None
        
        # Estado do Sistema (Para a Busca e Filtros)
        self.tela_atual = 'marcas' # marcas, produtos, detalhes
        self.filtro_ativo = 'Todas'
        self.contexto_atual = None 
        self.historico_produtos = []
        self.botoes_filtro = {}

        self.criar_header()
        self.criar_barra_filtros()
        
        self.container_principal = tk.Frame(self.root, bg="#f4f6f9")
        self.container_principal.pack(fill="both", expand=True)
        
        self.criar_footer()
        
        self.mostrar_tela_marcas()

    def conectar(self):
        caminho_banco = os.path.join(self.caminho_pasta, 'securmatch.db')
        return sqlite3.connect(caminho_banco)

    def criar_header(self):
        self.frame_header = tk.Frame(self.root, bg="#0b1b3d", height=70)
        self.frame_header.pack(fill="x")
        self.frame_header.pack_propagate(False)

        frame_esq = tk.Frame(self.frame_header, bg="#0b1b3d")
        frame_esq.pack(side="left", padx=20, pady=10)
        self.lbl_logo_header = tk.Label(frame_esq, text="🛡️", bg="#0b1b3d", fg="#4a8bfa", font=("Arial", 28))
        self.lbl_logo_header.pack(side="left", padx=(0, 10))
        
        frame_titulos = tk.Frame(frame_esq, bg="#0b1b3d")
        frame_titulos.pack(side="left")
        self.lbl_titulo = tk.Label(frame_titulos, text="SecurMatch", fg="white", bg="#0b1b3d", font=("Arial", 16, "bold"))
        self.lbl_titulo.pack(anchor="w")
        self.lbl_subtitulo = tk.Label(frame_titulos, text="Selecione a Marca", fg="#a0aec0", bg="#0b1b3d", font=("Arial", 10))
        self.lbl_subtitulo.pack(anchor="w")

        frame_centro = tk.Frame(self.frame_header, bg="#0b1b3d")
        frame_centro.pack(side="left", fill="x", expand=True, padx=40)
        self.busca_frame = tk.Frame(frame_centro, bg="#1a2b50", padx=10, pady=5)
        self.busca_frame.pack(fill="x", pady=15)
        self.lbl_busca = tk.Label(self.busca_frame, text="🔍", bg="#1a2b50", fg="#718096")
        self.lbl_busca.pack(side="left")
        
        self.entry_busca = tk.Entry(self.busca_frame, bg="#1a2b50", fg="white", insertbackground="white", bd=0, font=("Arial", 11), width=40)
        self.entry_busca.insert(0, "Pesquisar marca...")
        self.entry_busca.pack(side="left", padx=10, fill="x", expand=True)
        
        self.entry_busca.bind('<Return>', self.ao_pesquisar)
        self.entry_busca.bind('<FocusIn>', self.limpar_placeholder)
        self.entry_busca.bind('<FocusOut>', self.restaurar_placeholder)

        frame_dir = tk.Frame(self.frame_header, bg="#0b1b3d")
        frame_dir.pack(side="right", padx=20)
        lbl_cfg = tk.Label(frame_dir, text="⚙️ Configurações", fg="white", bg="#0b1b3d", font=("Arial", 10), cursor="hand2")
        lbl_cfg.pack(pady=25)

        self.elementos_tema = [
            self.frame_header, frame_esq, self.lbl_logo_header, frame_titulos, 
            self.lbl_titulo, self.lbl_subtitulo, frame_centro, frame_dir, lbl_cfg,
            self.busca_frame, self.lbl_busca, self.entry_busca
        ]

    def aplicar_tema(self, fab_nome=None):
        temas = {
            'JFL Alarmes': {'bg': '#FFB81C', 'fg': '#434b4d', 'sub_fg': '#434b4d', 'busca_bg': '#e5a519'},
            'Intelbras': {'bg': '#16a34a', 'fg': 'white', 'sub_fg': '#e2e8f0', 'busca_bg': '#15803d'},
            'Hikvision': {'bg': '#dc2626', 'fg': 'white', 'sub_fg': '#fca5a5', 'busca_bg': '#b91c1c'},
            'PPA': {'bg': '#f97316', 'fg': 'white', 'sub_fg': '#fdba74', 'busca_bg': '#ea580c'},
            'Control iD': {'bg': '#9333ea', 'fg': 'white', 'sub_fg': '#d8b4fe', 'busca_bg': '#7e22ce'}
        }
        
        default_tema = {'bg': '#0b1b3d', 'fg': 'white', 'sub_fg': '#a0aec0', 'busca_bg': '#1a2b50'}
        tema = temas.get(fab_nome, default_tema)

        for el in self.elementos_tema:
            if el not in [self.busca_frame, getattr(self, 'lbl_busca', None), getattr(self, 'entry_busca', None)]:
                el.config(bg=tema['bg'])
                if isinstance(el, tk.Label) and el != getattr(self, 'lbl_logo_header', None):
                    if el == getattr(self, 'lbl_subtitulo', None):
                        el.config(fg=tema['sub_fg'])
                    else:
                        el.config(fg=tema['fg'])

        if hasattr(self, 'busca_frame'):
            self.busca_frame.config(bg=tema['busca_bg'])
        if hasattr(self, 'lbl_busca'):
            self.lbl_busca.config(bg=tema['busca_bg'], fg=tema['fg'])
        if hasattr(self, 'entry_busca'):
            self.entry_busca.config(bg=tema['busca_bg'], fg=tema['fg'], insertbackground=tema['fg'])

        if hasattr(self, 'lbl_logo_header'):
            if fab_nome:
                caminho_logo = os.path.join(self.pasta_imagens, f"logo_{fab_nome.replace(' ', '_')}.png")
                if os.path.exists(caminho_logo):
                    try:
                        img = Image.open(caminho_logo)
                        img.thumbnail((120, 50), Image.Resampling.LANCZOS)
                        img_tk = ImageTk.PhotoImage(img)
                        self.logo_header_img = img_tk
                        self.lbl_logo_header.config(image=img_tk, text="", bg=tema['bg'])
                    except:
                        self.lbl_logo_header.config(image='', text="🛡️", fg=tema['fg'], bg=tema['bg'])
                else:
                    self.lbl_logo_header.config(image='', text="🛡️", fg=tema['fg'], bg=tema['bg'])
            else:
                self.lbl_logo_header.config(image='', text="🛡️", fg="#4a8bfa", bg=tema['bg'])

    def limpar_placeholder(self, event):
        if self.entry_busca.get() in ["Pesquisar marca...", "Pesquisar equipamento..."]:
            self.entry_busca.delete(0, tk.END)
            
    def restaurar_placeholder(self, event):
        if not self.entry_busca.get():
            self.atualizar_texto_busca()
            
    def atualizar_texto_busca(self, forcar_placeholder=False):
        if forcar_placeholder or self.entry_busca.get() in ["Pesquisar marca...", "Pesquisar equipamento...", ""]:
            self.entry_busca.delete(0, tk.END)
            texto = "Pesquisar marca..." if self.tela_atual == 'marcas' else "Pesquisar equipamento..."
            self.entry_busca.insert(0, texto)
            self.root.focus_set()

    def ao_pesquisar(self, event):
        termo = self.entry_busca.get().strip()
        if termo in ["Pesquisar marca...", "Pesquisar equipamento..."]:
            termo = ""
            
        if self.tela_atual == 'marcas':
            self.mostrar_tela_marcas(termo)
        elif self.tela_atual == 'produtos' and self.contexto_atual:
            self.mostrar_tela_produtos(self.contexto_atual[0], self.contexto_atual[1], termo)

    def criar_barra_filtros(self):
        self.frame_filtros_container = tk.Frame(self.root, bg="#ffffff")
        self.linha_separadora = tk.Frame(self.root, bg="#e2e8f0", height=1)

        self.container_botoes = WrappingFrame(self.frame_filtros_container, bg="#ffffff")
        self.container_botoes.pack(fill="x", padx=20, pady=15)
        
    def estilizar_filtros(self):
        cores_ativa = {'JFL Alarmes': ('#434b4d', '#FFB81C')}
        fab_nome = self.contexto_atual[1] if self.contexto_atual else ''
        cor_bg, cor_fg = cores_ativa.get(fab_nome, ('#0b57d0', 'white'))
        
        for nome, btn in self.botoes_filtro.items():
            if nome == self.filtro_ativo:
                btn.config(bg=cor_bg, fg=cor_fg, font=("Arial", 9, "bold"), highlightbackground=cor_bg, highlightthickness=0)
            else:
                btn.config(bg="#ffffff", fg="#4a5568", font=("Arial", 9, "normal"), highlightbackground="#e2e8f0", highlightthickness=1)

    def aplicar_filtro_produto(self, filtro, fab_id, fab_nome):
        self.filtro_ativo = filtro
        termo = self.entry_busca.get()
        if termo in ["Pesquisar marca...", "Pesquisar equipamento..."]: termo = ""
        self.mostrar_tela_produtos(fab_id, fab_nome, busca=termo, reset_filtro=False)

    def limpar_container(self):
        for widget in self.container_principal.winfo_children(): widget.destroy()
        self.image_refs.clear()

    def mostrar_vazio(self):
        frame_vazio = tk.Frame(self.container_principal, bg="#f4f6f9")
        frame_vazio.pack(fill="both", expand=True)
        tk.Label(frame_vazio, text="🔍", font=("Arial", 48), bg="#f4f6f9", fg="#cbd5e1").pack(pady=(100, 10))
        tk.Label(frame_vazio, text="Nenhum resultado encontrado.", font=("Arial", 16, "bold"), bg="#f4f6f9", fg="#4a5568").pack()
        tk.Label(frame_vazio, text="Tente usar termos diferentes ou limpar a busca/filtros.", font=("Arial", 12), bg="#f4f6f9", fg="#a0aec0").pack(pady=5)

    def mostrar_tela_marcas(self, busca=""):
        self.tela_atual = 'marcas'
        self.contexto_atual = None
        self.historico_produtos.clear()
        self.aplicar_tema()
        self.atualizar_texto_busca(forcar_placeholder=(busca == ""))
        self.limpar_container()
        self.lbl_subtitulo.config(text="Selecione a Marca")
        
        self.frame_filtros_container.pack_forget()
        self.linha_separadora.pack_forget()

        conn = self.conectar()
        cursor = conn.cursor()
        termo_sql = f"%{busca}%"
        
        cursor.execute('''
            SELECT f.id, f.nome, COUNT(p.id) 
            FROM fabricantes f 
            LEFT JOIN produtos p ON f.id = p.fabricante_id 
            WHERE f.nome LIKE ?
            GROUP BY f.id
        ''', (termo_sql,))
            
        marcas = cursor.fetchall()
        
        # Atualiza status no rodapé
        cursor.execute("SELECT COUNT(id) FROM produtos")
        self.lbl_status_equip.config(text=f"💾 {cursor.fetchone()[0]} equipamentos gerais")
        self.lbl_status_marcas.config(text=f"🔠 {len(marcas)} marcas listadas")
        conn.close()

        if not marcas:
            self.mostrar_vazio()
            return

        scroll_area = ScrollableFrame(self.container_principal)
        scroll_area.pack(fill="both", expand=True, padx=20, pady=10)

        for i in range(3): scroll_area.scrollable_frame.columnconfigure(i, weight=1)
        row_idx, col_idx = 0, 0
        cores_badge = {'JFL Alarmes': '#0b57d0', 'Intelbras': '#16a34a', 'Hikvision': '#dc2626', 'PPA': '#f97316', 'Control iD': '#9333ea'}

        for f_id, f_nome, qtd_prods in marcas:
            cor_dot = cores_badge.get(f_nome, '#64748b')
            card = self.criar_card(scroll_area.scrollable_frame, f_id, f_nome, f"{qtd_prods} equipamentos", 
                                   f"logo_{f_nome.replace(' ', '_')}.png", is_marca=True, cor_dot=cor_dot)
            card.grid(row=row_idx, column=col_idx, padx=15, pady=15, sticky="nsew")
            
            col_idx += 1
            if col_idx > 2:
                col_idx = 0
                row_idx += 1

    def criar_card(self, parent, item_id, titulo, subtitulo, caminho_img, is_marca=False, cor_dot="#0b57d0", fab_context=None, is_mini=False):
        card = tk.Frame(parent, bg="#ffffff", highlightbackground="#e2e8f0", highlightthickness=1, cursor="hand2")
        img_tk = None
        caminho_final = os.path.join(self.pasta_imagens, caminho_img) if is_marca else caminho_img
        
        img_w, img_h = (90, 90) if is_mini else (140, 70)
        font_titulo = ("Arial", 9, "bold") if is_mini else ("Arial", 12, "bold")
        font_sub = ("Arial", 7) if is_mini else ("Arial", 9)
        pad_x_badge = 5 if is_mini else 10
            
        try:
            if caminho_final and os.path.exists(caminho_final):
                img = Image.open(caminho_final)
                img.thumbnail((img_w, img_h), Image.Resampling.LANCZOS)
                img_tk = ImageTk.PhotoImage(img)
                self.image_refs.append(img_tk)
        except: pass 

        if not is_mini:
            tk.Label(card, bg="#ffffff").pack(pady=5)
            
        lbl_img = tk.Label(card, bg="#ffffff")
        if img_tk: lbl_img.config(image=img_tk)
        else: lbl_img.config(text=titulo[0].upper() if titulo else "?", font=("Arial", 16 if is_mini else 36, "bold"), fg="#cbd5e1")
        lbl_img.pack(pady=(5 if is_mini else 10, 2 if is_mini else 10))

        lbl_titulo = tk.Label(card, text=titulo, bg="#ffffff", font=font_titulo, fg="#1e293b", wraplength=100 if is_mini else 200)
        lbl_titulo.pack()
        
        frame_badge = tk.Frame(card, bg="#ffffff")
        frame_badge.pack(pady=2 if is_mini else 8)
        badge_bg = tk.Frame(frame_badge, bg="#f8f9fa", highlightbackground="#e2e8f0", highlightthickness=1)
        badge_bg.pack()
        tk.Label(badge_bg, text="●", bg="#f8f9fa", fg=cor_dot, font=("Arial", 7 if is_mini else 10)).pack(side="left", padx=(pad_x_badge, 2), pady=2)
        tk.Label(badge_bg, text=subtitulo, bg="#f8f9fa", fg="#64748b", font=font_sub, wraplength=120 if is_mini else 200).pack(side="left", padx=(0, pad_x_badge), pady=2)

        def ao_clicar(event):
            if is_marca: self.mostrar_tela_produtos(item_id, titulo)
            else: self.mostrar_tela_detalhes(item_id, titulo, fab_context)
                
        for widget in [card, lbl_img, lbl_titulo, frame_badge, badge_bg]:
            widget.bind("<Button-1>", ao_clicar)
            for sub_w in badge_bg.winfo_children(): sub_w.bind("<Button-1>", ao_clicar)

        def on_enter(e): card.config(highlightbackground=cor_dot, highlightthickness=2)
        def on_leave(e): card.config(highlightbackground="#e2e8f0", highlightthickness=1)
        card.bind("<Enter>", on_enter); card.bind("<Leave>", on_leave)

        return card

    def criar_card_produto(self, parent, item_id, modelo, categoria, caminho_img, descricao, fab_context, compact=False):
        card = tk.Frame(parent, bg="#ffffff", highlightbackground="#e2e8f0", highlightthickness=1, cursor="hand2")
        
        tamanho_img = 90 if compact else 140
        frame_img = tk.Frame(card, bg="#f8f9fa", width=tamanho_img, height=tamanho_img)
        frame_img.pack(side="left", padx=10, pady=10, fill="y")
        frame_img.pack_propagate(False)
        
        img_tk = None
        caminho_real = caminho_img
        if caminho_img and not os.path.exists(caminho_img):
            caminho_real = os.path.join(self.pasta_imagens, os.path.basename(caminho_img))
            
        if caminho_real and os.path.exists(caminho_real):
            try:
                img = Image.open(caminho_real)
                if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                    fundo = Image.new("RGB", img.size, (248, 249, 250)) # Cor #f8f9fa
                    fundo.paste(img, mask=img.convert('RGBA').split()[3])
                    img = fundo
                else:
                    img = img.convert("RGB")
                img.thumbnail((tamanho_img-10, tamanho_img-10), Image.Resampling.LANCZOS)
                img_tk = ImageTk.PhotoImage(img)
                self.image_refs.append(img_tk)
            except Exception as e:
                print(f"Erro na imagem do card {modelo}: {e}")
            
        lbl_img = tk.Label(frame_img, bg="#f8f9fa")
        if img_tk:
            lbl_img.config(image=img_tk)
        else:
            lbl_img.config(text="📷" if compact else "📷\nSem Imagem", font=("Arial", 10), fg="#cbd5e1", justify="center")
        lbl_img.place(relx=0.5, rely=0.5, anchor="center")

        frame_txt = tk.Frame(card, bg="#ffffff")
        frame_txt.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)
        
        lbl_titulo = tk.Label(frame_txt, text=modelo, bg="#ffffff", font=("Arial", 10 if compact else 11, "bold"), fg="#1e293b", anchor="w")
        lbl_titulo.pack(fill="x")
        
        lbl_desc = None
        if not compact:
            desc_resumo = (descricao[:80] + '...') if descricao and len(descricao) > 80 else (descricao or "Sem descrição disponível.")
            lbl_desc = tk.Label(frame_txt, text=desc_resumo, bg="#ffffff", font=("Arial", 9), fg="#64748b", justify="left", wraplength=190, anchor="nw")
            lbl_desc.pack(fill="both", expand=True, pady=(5, 0))
        
        frame_cat = tk.Frame(frame_txt, bg="#ffffff")
        frame_cat.pack(fill="x", side="bottom")
            
        lbl_cat = tk.Label(frame_cat, text=categoria, bg="#f1f5f9", fg="#475569", font=("Arial", 8, "bold"), padx=5, pady=2)
        if compact:
            lbl_cat.pack(side="left", pady=(5, 0))
        else:
            lbl_cat.pack(side="right")

        def ao_clicar(event):
            self.mostrar_tela_detalhes(item_id, modelo, fab_context)
            
        widgets_to_bind = [card, frame_img, lbl_img, frame_txt, lbl_titulo, frame_cat, lbl_cat]
        if lbl_desc: widgets_to_bind.append(lbl_desc)
        for w in widgets_to_bind:
            w.bind("<Button-1>", ao_clicar)

        fab_nome = fab_context[1]
        cores_borda = {'JFL Alarmes': '#FFB81C', 'Intelbras': '#16a34a', 'Hikvision': '#dc2626', 'PPA': '#f97316', 'Control iD': '#9333ea'}
        cor_borda = cores_borda.get(fab_nome, '#0b57d0')

        def on_enter(e): card.config(highlightbackground=cor_borda, highlightthickness=2)
        def on_leave(e): card.config(highlightbackground="#e2e8f0", highlightthickness=1)
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

        return card

    def mostrar_tela_produtos(self, fab_id, fab_nome, busca="", reset_filtro=True):
        self.tela_atual = 'produtos'
        
        if reset_filtro:
            self.filtro_ativo = "Todas"
            
        self.contexto_atual = (fab_id, fab_nome)
        self.historico_produtos.clear()
        self.atualizar_texto_busca(forcar_placeholder=(busca == ""))
        self.limpar_container()
        self.lbl_subtitulo.config(text=f"Equipamentos: {fab_nome}")
        
        self.frame_filtros_container.pack(fill="x", before=self.container_principal)
        self.linha_separadora.pack(fill="x", before=self.container_principal)
        
        for widget in self.frame_filtros_container.winfo_children():
            if widget != self.container_botoes:
                widget.destroy()
        
        self.aplicar_tema(fab_nome)

        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT categoria FROM produtos WHERE fabricante_id = ? AND categoria IS NOT NULL ORDER BY categoria", (fab_id,))
        categorias = [c[0] for c in cursor.fetchall() if c[0]]
        
        for widget in self.container_botoes.winfo_children():
            widget.destroy()
        
        self.botoes_filtro.clear()
        
        btn_voltar = tk.Label(self.container_botoes, text="< Voltar", font=("Arial", 9, "bold"), bg="#f8f9fa", fg="#4a5568", padx=15, pady=5, cursor="hand2", highlightbackground="#cbd5e1", highlightthickness=1)
        btn_voltar.bind("<Button-1>", lambda e: self.mostrar_tela_marcas(""))
        btn_voltar.bind("<Enter>", lambda e: btn_voltar.config(bg="#e2e8f0"))
        btn_voltar.bind("<Leave>", lambda e: btn_voltar.config(bg="#f8f9fa"))
        
        filtros = ["Todas"] + categorias
        for f in filtros:
            btn = tk.Label(self.container_botoes, text=f, font=("Arial", 9), padx=15, pady=5, cursor="hand2")
            btn.bind("<Button-1>", lambda e, flt=f: self.aplicar_filtro_produto(flt, fab_id, fab_nome))
            self.botoes_filtro[f] = btn
            
        self.estilizar_filtros()
        
        self.container_botoes.update_idletasks()
        self.container_botoes._on_configure()
        
        termo_sql = f"%{busca}%"
        if self.filtro_ativo == "Todas":
            cursor.execute('''
                SELECT id, modelo, categoria, imagem, descricao 
                FROM produtos 
                WHERE fabricante_id = ? AND (modelo LIKE ? OR categoria LIKE ?)
                ORDER BY modelo
            ''', (fab_id, termo_sql, termo_sql))
        else:
            cursor.execute('''
                SELECT id, modelo, categoria, imagem, descricao 
                FROM produtos 
                WHERE fabricante_id = ? AND categoria = ? AND (modelo LIKE ?)
                ORDER BY modelo
            ''', (fab_id, self.filtro_ativo, termo_sql))
        produtos = cursor.fetchall()
        conn.close()

        if not produtos:
            self.mostrar_vazio()
            return

        scroll_area = ScrollableFrame(self.container_principal)
        scroll_area.pack(fill="both", expand=True, padx=20, pady=10)

        for i in range(2): scroll_area.scrollable_frame.columnconfigure(i, weight=1)
        row_idx, col_idx = 0, 0
        for p_id, p_modelo, p_cat, p_img, p_desc in produtos:
            card = self.criar_card_produto(scroll_area.scrollable_frame, p_id, p_modelo, p_cat, p_img, p_desc, fab_context=(fab_id, fab_nome))
            card.grid(row=row_idx, column=col_idx, padx=15, pady=15, sticky="nsew")
            col_idx += 1
            if col_idx > 1:
                col_idx = 0; row_idx += 1

    def mostrar_tela_detalhes(self, prod_id, prod_nome, fab_context, from_history=False):
        self.tela_atual = 'detalhes'
        self.atualizar_texto_busca()
        self.frame_filtros_container.pack_forget()
        self.linha_separadora.pack_forget()
        
        fab_id, fab_nome = fab_context
        
        if not from_history:
            self.historico_produtos.append((prod_id, prod_nome))

        self.limpar_container()
        self.aplicar_tema(fab_nome)
        self.lbl_subtitulo.config(text=f"Analisando: {prod_nome}")
        
        def acao_voltar():
            if len(self.historico_produtos) > 1:
                self.historico_produtos.pop() # remove atual
                prev_id, prev_nome = self.historico_produtos[-1]
                self.mostrar_tela_detalhes(prev_id, prev_nome, fab_context, from_history=True)
            else:
                self.historico_produtos.clear()
                self.mostrar_tela_produtos(fab_id, fab_nome)

        # Botão Voltar Estilizado
        frame_nav = tk.Frame(self.container_principal, bg="#f4f6f9")
        frame_nav.pack(fill="x", padx=20, pady=(20, 0))
        
        frame_btn_bg = tk.Frame(frame_nav, bg="#e2e8f0", padx=1, pady=1)
        frame_btn_bg.pack(side="left")
        
        texto_voltar = f"< Voltar para {fab_nome}" if not from_history else "< Voltar"
        btn_voltar = tk.Label(frame_btn_bg, text=texto_voltar, bg="#ffffff", fg="#4a5568", font=("Arial", 10, "bold"), cursor="hand2", padx=15, pady=8)
        btn_voltar.pack(side="left")
        
        btn_voltar.bind("<Enter>", lambda e: btn_voltar.config(bg="#f0f4ff", fg="#0b57d0"))
        btn_voltar.bind("<Leave>", lambda e: btn_voltar.config(bg="#ffffff", fg="#4a5568"))
        btn_voltar.bind("<Button-1>", lambda e: acao_voltar())

        def acao_exportar_pdf():
            caminho_salvar = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Ficha_{prod_nome.replace(' ', '_')}.pdf",
                title="Salvar Ficha Técnica PDF"
            )
            if not caminho_salvar:
                return
            
            conn = self.conectar()
            cursor = conn.cursor()
            cursor.execute("SELECT id, modelo, classe, categoria, tecnologia, frequencia, descricao, imagem FROM produtos WHERE id = ?", (prod_id,))
            prod_bd = cursor.fetchone()
            
            if prod_bd:
                prod_completo = (*prod_bd, fab_id, fab_nome)
                cursor.execute('''
                    SELECT p.id, p.modelo, p.categoria, p.imagem, c.notas_tecnicas
                    FROM compatibilidades c
                    JOIN produtos p ON c.produto_compativel_id = p.id
                    WHERE c.produto_principal_id = ?
                ''', (prod_id,))
                comps = cursor.fetchall()
                
                import gerador_pdf
                try:
                    gerador_pdf.exportar_ficha_tecnica(caminho_salvar, prod_completo, comps, self.pasta_imagens)
                    messagebox.showinfo("Sucesso", "Ficha Técnica em PDF gerada e salva com sucesso!")
                except Exception as e:
                    messagebox.showerror("Erro", f"Erro ao gerar PDF: {e}")
            conn.close()

        frame_gap = tk.Frame(frame_btn_bg, width=2, bg="#e2e8f0")
        frame_gap.pack(side="left", fill="y")

        btn_exportar = tk.Label(frame_btn_bg, text="📥 Salvar PDF", bg="#ffffff", fg="#4a5568", font=("Arial", 10, "bold"), cursor="hand2", padx=15, pady=8)
        btn_exportar.pack(side="left")
        btn_exportar.bind("<Enter>", lambda e: btn_exportar.config(bg="#f0f4ff", fg="#0b57d0"))
        btn_exportar.bind("<Leave>", lambda e: btn_exportar.config(bg="#ffffff", fg="#4a5568"))
        btn_exportar.bind("<Button-1>", lambda e: acao_exportar_pdf())

        # Criar uma área rolável única para toda a tela
        scroll_area = ScrollableFrame(self.container_principal)
        scroll_area.pack(fill="both", expand=True)
        parent = scroll_area.scrollable_frame

        frame_topo = tk.Frame(parent, bg="#f4f6f9")
        frame_topo.pack(fill="x", padx=20, pady=20)
        
        self.frame_detalhes = tk.Frame(frame_topo, bg="#ffffff", highlightbackground="#e2e8f0", highlightthickness=1)
        self.frame_detalhes.pack(fill="x")

        frame_imagem = tk.Frame(self.frame_detalhes, bg="#ffffff", width=350, height=350)
        frame_imagem.pack(side="left", padx=20, pady=20)
        frame_imagem.pack_propagate(False)
        self.lbl_imagem = tk.Label(frame_imagem, bg="#ffffff")
        self.lbl_imagem.place(relx=0.5, rely=0.5, anchor="center")

        frame_info = tk.Frame(self.frame_detalhes, bg="#ffffff")
        frame_info.pack(side="left", fill="both", expand=True, padx=20, pady=20)

        self.lbl_modelo = tk.Label(frame_info, text="-", font=("Arial", 22, "bold"), bg="#ffffff", fg="#1e293b")
        self.lbl_modelo.pack(anchor="w", pady=(0, 10))
        self.lbl_categoria = tk.Label(frame_info, text="-", font=("Arial", 12), bg="#ffffff", fg="#4a5568")
        self.lbl_categoria.pack(anchor="w")
        self.lbl_tec = tk.Label(frame_info, text="-", font=("Arial", 12), bg="#ffffff", fg="#4a5568")
        self.lbl_tec.pack(anchor="w")

        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT modelo, categoria, tecnologia, frequencia, imagem, descricao FROM produtos WHERE id = ?", (prod_id,))
        resultado = cursor.fetchone()
        
        if resultado:
            self.lbl_modelo.config(text=resultado[0])
            self.lbl_categoria.config(text=f"Categoria: {resultado[1]}")
            self.lbl_tec.config(text=f"Tecnologia: {resultado[2]} | Frequência: {resultado[3] or 'N/A'}")
            
            descricao_texto = resultado[5]
            if descricao_texto:
                frame_desc = tk.Frame(frame_info, bg="#ffffff")
                frame_desc.pack(fill="both", expand=True, pady=(15, 0))
                
                lbl_desc = tk.Label(frame_desc, text=descricao_texto, bg="#f8f9fa", fg="#4a5568", font=("Arial", 10), justify="left", anchor="nw", padx=10, pady=10)
                lbl_desc.pack(side="left", fill="both", expand=True)
                lbl_desc.bind("<Configure>", lambda e: lbl_desc.config(wraplength=e.width - 20))
                
            if resultado[4]:
                caminho_real = resultado[4]
                if not os.path.exists(caminho_real):
                    caminho_real = os.path.join(self.pasta_imagens, os.path.basename(caminho_real))
                if os.path.exists(caminho_real):
                    try:
                        img = Image.open(caminho_real)
                        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                            fundo = Image.new("RGB", img.size, (255, 255, 255))
                            fundo.paste(img, mask=img.convert('RGBA').split()[3])
                            img = fundo
                        else:
                            img = img.convert("RGB")
                        img.thumbnail((350, 350), Image.Resampling.LANCZOS)
                        foto_tk = ImageTk.PhotoImage(img)
                        self.lbl_imagem.config(image=foto_tk)
                        self.image_refs.append(foto_tk)
                    except Exception as e:
                        print(f"Erro na imagem detalhada {resultado[0]}: {e}")

        cursor.execute('''
            SELECT p.id, p.modelo, p.categoria, p.imagem, c.notas_tecnicas
            FROM compatibilidades c
            JOIN produtos p ON c.produto_compativel_id = p.id
            WHERE c.produto_principal_id = ?
        ''', (prod_id,))
        
        compativeis = cursor.fetchall()
        conn.close()

        # Se não há compatíveis, nós encerramos por aqui e nem exibimos o título da seção
        if not compativeis:
            return

        frame_compat = tk.Frame(parent, bg="#f4f6f9")
        frame_compat.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        tk.Label(frame_compat, text="Equipamentos Compatíveis", bg="#f4f6f9", fg="#1e293b", font=("Arial", 14, "bold")).pack(anchor="w", pady=(0, 10))

        frame_grade = tk.Frame(frame_compat, bg="#f4f6f9")
        frame_grade.pack(fill="both", expand=True)

        for i in range(3): frame_grade.columnconfigure(i, weight=1)
        row_idx, col_idx = 0, 0
        
        for p_comp_id, p_comp_modelo, p_comp_cat, p_comp_img, notas in compativeis:
            subtitulo = notas if notas else p_comp_cat
            card = self.criar_card_produto(frame_grade, p_comp_id, p_comp_modelo, subtitulo, p_comp_img, "", fab_context=fab_context, compact=True)
            card.grid(row=row_idx, column=col_idx, padx=5, pady=5, sticky="nsew")
            col_idx += 1
            if col_idx > 2:
                col_idx = 0; row_idx += 1

    def criar_footer(self):
        tk.Frame(self.root, bg="#e2e8f0", height=1).pack(fill="x")
        frame_footer = tk.Frame(self.root, bg="#ffffff", height=40)
        frame_footer.pack(fill="x", side="bottom")
        frame_footer.pack_propagate(False)

        tk.Label(frame_footer, text="🛡️ SecurMatch v1.0.0", bg="#ffffff", fg="#64748b", font=("Arial", 9)).pack(side="left", padx=20)
        self.lbl_status_marcas = tk.Label(frame_footer, text="🔠 0 marcas", bg="#ffffff", fg="#64748b", font=("Arial", 9))
        self.lbl_status_marcas.pack(side="left", expand=True)
        self.lbl_status_equip = tk.Label(frame_footer, text="💾 0 equipamentos totais", bg="#ffffff", fg="#64748b", font=("Arial", 9))
        self.lbl_status_equip.pack(side="right", padx=20)

if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("Treeview.Heading", font=('Arial', 10, 'bold'), background="#f4f6f9", foreground="#4a5568", borderwidth=0)
    style.configure("Treeview", font=('Arial', 10), rowheight=30, borderwidth=0)
    app = SecurMatchClient(root)
    root.mainloop()