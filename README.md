# SecurMatch - Catálogo Desktop 🛡️

O **SecurMatch** é um aplicativo desktop focado em revolucionar a forma como instaladores de segurança eletrônica consultam catálogos de produtos e geram propostas. Construído puramente em **Python (Tkinter)**, ele oferece uma interface moderna e intuitiva sem depender de conexão com a internet (banco de dados SQLite local).

## 🚀 Principais Funcionalidades

- **Catálogo de Fabricantes:** Navegue por grandes marcas do mercado (ex: JFL Alarmes).
- **Filtros Dinâmicos:** Filtre equipamentos por categoria instantaneamente.
- **Detalhamento e Compatibilidade:** Veja fotos reais e descubra quais equipamentos (módulos, teclados, cabos) são compatíveis com o produto selecionado.
- **Exportador de Ficha Técnica PDF:** Gere uma ficha técnica elegante em PDF com cores da marca, atributos, imagem e tabelas de itens compatíveis com apenas um clique!
- **Painel Administrativo:** (Para os mantenedores do app) Cadastre novos produtos, associe imagens locais e defina regras de compatibilidade facilmente através da interface gráfica (`admin_panel.py`).

## 🛠️ Tecnologias Utilizadas

- **Python 3**
- **Tkinter:** Interface Gráfica nativa do Python.
- **SQLite3:** Banco de dados super leve e embutido.
- **Pillow:** Processamento e manipulação de imagens.
- **ReportLab:** Motor de renderização de arquivos PDF estruturados.

## 📦 Como rodar o projeto localmente

1. Clone o repositório no seu computador:
```bash
git clone https://github.com/SEU-USUARIO/SecurMatch.git
cd SecurMatch
```

2. Instale as dependências visuais e gráficas necessárias (Pillow e ReportLab):
```bash
pip install -r requirements.txt
```

3. Execute o aplicativo principal para usuários:
```bash
python app_instalador.py
```

4. *(Opcional)* Se quiser gerenciar o catálogo, execute o painel administrativo:
```bash
python admin_panel.py
```

## 📸 Estrutura de Arquivos
- `app_instalador.py`: A interface principal, limpa e funcional que o instalador usa (Busca, Visualização e Geração de Fichas PDF).
- `admin_panel.py`: Acesso restrito para criação de produtos e gerenciamento avançado do Banco de Dados.
- `gerador_pdf.py`: Motor gráfico feito em ReportLab que desenha as Fichas Técnicas Premium.
- `securmatch.db`: O cérebro local do projeto contendo todos os modelos, atributos e regras de compatibilidade.
- `imagens/`: O repositório estático de fotos lidas automaticamente pelo sistema.
