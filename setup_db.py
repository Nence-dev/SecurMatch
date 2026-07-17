import sqlite3
import os

def criar_banco():
    caminho_pasta = os.path.dirname(os.path.abspath(__file__))
    caminho_banco = os.path.join(caminho_pasta, 'securmatch.db')
    
    # Remove banco antigo para garantir uma instalação limpa
    if os.path.exists(caminho_banco):
        os.remove(caminho_banco)
    
    conn = sqlite3.connect(caminho_banco)
    cursor = conn.cursor()

    # 1. TABELA DE FABRICANTES
    cursor.execute('''
        CREATE TABLE fabricantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL
        )
    ''')

    # 2. TABELA DE PRODUTOS
    cursor.execute('''
        CREATE TABLE produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fabricante_id INTEGER NOT NULL,
            classe TEXT NOT NULL,
            modelo TEXT NOT NULL,
            categoria TEXT NOT NULL,
            tecnologia TEXT,
            frequencia TEXT,
            imagem TEXT,
            descricao TEXT,
            FOREIGN KEY (fabricante_id) REFERENCES fabricantes(id)
        )
    ''')

    # 3. TABELA DE COMPATIBILIDADES
    cursor.execute('''
        CREATE TABLE compatibilidades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_principal_id INTEGER NOT NULL,
            produto_compativel_id INTEGER NOT NULL,
            tipo_conexao TEXT NOT NULL,
            notas_tecnicas TEXT,
            FOREIGN KEY (produto_principal_id) REFERENCES produtos(id),
            FOREIGN KEY (produto_compativel_id) REFERENCES produtos(id)
        )
    ''')

    try:
        # FABRICANTES
        fabricantes = [
            (1, 'JFL Alarmes'),
            (2, 'Intelbras'),
            (3, 'Hikvision'),
            (4, 'PPA'),
            (5, 'Control iD')
        ]
        cursor.executemany("INSERT INTO fabricantes (id, nome) VALUES (?, ?)", fabricantes)

        # PRODUTOS JFL (fabricante_id = 1)
        
        desc_full_32 = """• 32 zonas (até 32 sensores Duo+, até 16 sensores Bus, 1 zona com fio por teclado);
• Tecnologia Duo+ e Bus;
• 4 partições reais;
• 99 usuários;
• 1 saída de sirene integrada na placa;
• 4 teclados sem fio;
• 16 caracteres para nomes de zonas e usuários;
• Bateria inclusa;
• 4G com nuvem (necessário MGP-04 4G);
• Rádio alarme;
• Bluetooth® integrado para programação;
• Ethernet e Wi-Fi integrados;
• Até 16 PGMs;
• Aplicativo para Android® e iOS® com acesso por nuvem;
• Pânico por aplicativo com envio da localização;
• Nuvem segura e criptografada com TLS 1.2."""

        desc_active_8w = """• 32 zonas (até 32 sensores Duo+, 4 zonas duplas, 1 zona com fio por teclado);
• 99 usuários;
• 2 partições reais;
• 8 teclados: 4 teclados com fio + 4 teclados sem fio;
• Bluetooth® integrado para programação via app;
• Wi-Fi integrado para reporte e/ou controle via app;
• Atualização remota;
• 4G com nuvem (necessário MGP-04 4G);
• Ethernet* (necessário ME-05 WB);
• 1 partição para eletrificador;
• Rádio alarme;
• Aplicativo para Android® e iOS® com acesso por nuvem;
• Pânico por aplicativo com envio da localização;
• Até 4 saídas PGM com módulo expansor;
• Tarefas agendadas;
• Nuvem segura e criptografada com TLS 1.2."""

        produtos = [
            # Centrais
            (1, 1, 'Alarmes', 'Active Full 32', 'Central de Alarme', 'Duo+ e Bus', '868MHz', '', desc_full_32),
            (2, 1, 'Alarmes', 'Active 8W', 'Central de Alarme', 'Duo+', '868MHz', '', desc_active_8w),
            (3, 1, 'Alarmes', 'Active-100 Bus', 'Central de Alarme', 'Bus', 'N/A', '', 'Central monitorável para até 99 zonas com tecnologia Bus.'),
            (4, 1, 'Alarmes', 'Active 20 Bus', 'Central de Alarme', 'Bus', 'N/A', '', 'Central monitorável para até 32 zonas com tecnologia Bus.'),
            (5, 1, 'Alarmes', 'JFL SmartCloud 32', 'Central de Alarme', 'Híbrida', '433.92 MHz', '', '32 zonas (4 mistas na placa + 28 sem fio); Modo dividido com duas áreas independentes.'),
            (6, 1, 'Alarmes', 'JFL SmartCloud 20', 'Central de Alarme', 'Híbrida', '433.92 MHz', '', '20 zonas sem fio; Modo dividido com duas áreas independentes.'),
            
            # Sensores Duo+
            (7, 1, 'Alarmes', 'IRD-650 Duo+', 'Sensor IVP', 'Duo+ (Sem Fio)', '868MHz', '', 'Sensor infravermelho passivo PET PIR Dual sem fio com tecnologia Duo+ e 3 níveis de sensibilidade.'),
            (8, 1, 'Alarmes', 'LZ-520 Duo+', 'Sensor IVP', 'Duo+ (Sem Fio)', '868MHz', '', 'Sensor infravermelho passivo PET PIR Dual sem fio com tecnologia Duo+ e ângulo de detecção de 115º.'),
            (9, 1, 'Alarmes', 'SL-320 Duo+', 'Sensor de Abertura', 'Duo+ (Sem Fio)', '868MHz', '', 'Sensor de abertura sem fio com tecnologia Duo+ e entrada para sensor com fio.'),
            
            # Sensores Bus
            (10, 1, 'Alarmes', 'IRD-651 Bus', 'Sensor IVP', 'Bus (Com Fio)', 'N/A', '', 'Sensor infravermelho passivo PET Duplo PIR Quad com tecnologia Bus.'),
            (11, 1, 'Alarmes', 'IDX-500 Bus', 'Sensor IVP', 'Bus (Com Fio)', 'N/A', '', 'Sensor infravermelho passivo PIR Dual com tecnologia Bus.'),
            (12, 1, 'Alarmes', 'SL-320 Bus', 'Sensor de Abertura', 'Bus (Com Fio)', 'N/A', '', 'Sensor de abertura com tecnologia Bus.'),
            
            # Sensores Convencionais Sem Fio (433.92MHz)
            (13, 1, 'Alarmes', 'IRPET-530 SF', 'Sensor IVP', 'Sem Fio', '433.92 MHz', '', 'Sensor infravermelho sem fio passivo PET PIR Dual.'),
            (14, 1, 'Alarmes', 'IDX-530 SF', 'Sensor IVP', 'Sem Fio', '433.92 MHz', '', 'Sensor infravermelho passivo sem fio PET PIR Dual.'),
            (15, 1, 'Alarmes', 'SL-310', 'Sensor de Abertura', 'Sem Fio', '433.92 MHz', '', 'Sensor de abertura sem fio com bateria inclusa.'),
            (16, 1, 'Alarmes', 'SHC-FIT', 'Sensor de Abertura', 'Sem Fio', '433.92 MHz', '', 'Sensor de abertura sem fio compacto.'),
            
            # Sensores Convencionais Com Fio
            (17, 1, 'Alarmes', 'DSE-830i', 'Sensor IVP Externo', 'Com Fio', 'N/A', '', 'Sensor infravermelho passivo PET Duplo PIR Quad e canal micro-ondas para ambiente externo.'),
            (18, 1, 'Alarmes', 'Dual Tec-650', 'Sensor IVP', 'Com Fio', 'N/A', '', 'Sensor infravermelho passivo PET PIR Quad e canal micro-ondas.'),
            (19, 1, 'Alarmes', 'SPA-1002', 'Sensor de Abertura', 'Com Fio', 'N/A', '', 'Sensor de abertura para portas e portões de aço.'),
            (20, 1, 'Alarmes', 'IRA-260 Digital', 'Sensor IVA (Barreira)', 'Com Fio', 'N/A', '', 'Sensor infravermelho ativo com 2 feixes, alcance de até 60 m.')
        ]
        
        # Corrigido o número de placeholders para 9 colunas
        cursor.executemany("INSERT INTO produtos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", produtos)
        
        # COMPATIBILIDADES
        compatibilidades = [
            # Active Full 32 aceita Duo+, Bus e Com Fio
            (1, 7, 'Duo+ (Sem Fio)', 'Até 32 sensores Duo+'),
            (1, 8, 'Duo+ (Sem Fio)', 'Até 32 sensores Duo+'),
            (1, 9, 'Duo+ (Sem Fio)', 'Até 32 sensores Duo+'),
            (1, 10, 'Bus', 'Até 16 sensores Bus'),
            (1, 11, 'Bus', 'Até 16 sensores Bus'),
            (1, 12, 'Bus', 'Até 16 sensores Bus'),
            (1, 17, 'Com Fio', 'Ligação em zona com fio da placa/teclado'),
            (1, 18, 'Com Fio', 'Ligação em zona com fio da placa/teclado'),
            (1, 19, 'Com Fio', 'Ligação em zona com fio da placa/teclado'),
            
            # Active 8W aceita Duo+ e Com Fio
            (2, 7, 'Duo+ (Sem Fio)', 'Até 32 sensores Duo+'),
            (2, 8, 'Duo+ (Sem Fio)', 'Até 32 sensores Duo+'),
            (2, 9, 'Duo+ (Sem Fio)', 'Até 32 sensores Duo+'),
            (2, 17, 'Com Fio', 'Ligação em zona com fio da placa'),
            
            # Active-100 Bus e Active 20 Bus aceitam Bus e Com Fio
            (3, 10, 'Bus', 'Até 99 sensores Bus'),
            (3, 11, 'Bus', 'Até 99 sensores Bus'),
            (3, 12, 'Bus', 'Até 99 sensores Bus'),
            (4, 10, 'Bus', 'Até 32 sensores Bus'),
            (4, 11, 'Bus', 'Até 32 sensores Bus'),
            (4, 12, 'Bus', 'Até 32 sensores Bus'),
            
            # JFL SmartCloud 32 aceita 433.92MHz e Com Fio
            (5, 13, 'Sem Fio (433.92MHz)', 'Até 28 sensores sem fio'),
            (5, 14, 'Sem Fio (433.92MHz)', 'Até 28 sensores sem fio'),
            (5, 15, 'Sem Fio (433.92MHz)', 'Até 28 sensores sem fio'),
            (5, 16, 'Sem Fio (433.92MHz)', 'Até 28 sensores sem fio'),
            (5, 17, 'Com Fio', 'Zonas 1 a 4 na placa'),
            (5, 18, 'Com Fio', 'Zonas 1 a 4 na placa'),
            (5, 19, 'Com Fio', 'Zonas 1 a 4 na placa'),
            (5, 20, 'Com Fio', 'Zonas 1 a 4 na placa')
        ]
        
        cursor.executemany('''
            INSERT INTO compatibilidades (produto_principal_id, produto_compativel_id, tipo_conexao, notas_tecnicas)
            VALUES (?, ?, ?, ?)
        ''', compatibilidades)

    except Exception as e:
        print(f"Erro ao inserir dados: {e}")

    conn.commit()
    conn.close()
    print("Banco de dados 'securmatch.db' reconstruído e populado com dezenas de produtos JFL!")

if __name__ == '__main__':
    criar_banco()