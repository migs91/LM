import sqlite3

class BancoDeDados:
    def __init__(self, nome_banco='dados_lm.db'):
        self.nome_banco = nome_banco
        self._criar_tabelas()
        self._verificar_e_atualizar_schema()

    def conectar(self):
        return sqlite3.connect(self.nome_banco)

    def _criar_tabelas(self):
        """Cria as tabelas necessárias, se não existirem."""
        conn = self.conectar()
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS calculos_lm 
                     (id INTEGER PRIMARY KEY, 
                      projeto TEXT, 
                      forca_cabo REAL, 
                      zlq1 REAL, 
                      zlq2 REAL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS cabos_aco 
                     (id INTEGER PRIMARY KEY, 
                      descricao TEXT UNIQUE, 
                      diametro REAL, 
                      ruptura_kgf REAL)''')
        conn.commit()
        conn.close()

    def _verificar_e_atualizar_schema(self):
        """Verifica se a coluna area_metalica existe na tabela cabos_aco e adiciona se necessário."""
        conn = self.conectar()
        c = conn.cursor()
        # Obtém informações das colunas da tabela cabos_aco
        c.execute("PRAGMA table_info(cabos_aco)")
        colunas = [info[1] for info in c.fetchall()]
        if 'area_metalica' not in colunas:
            c.execute("ALTER TABLE cabos_aco ADD COLUMN area_metalica REAL DEFAULT 0")
            conn.commit()
        conn.close()

    # --- Métodos para cabos ---
    def listar_cabos(self):
        """Retorna lista de tuplas (descricao, diametro, ruptura_kgf, area_metalica)."""
        conn = self.conectar()
        c = conn.cursor()
        try:
            # Tenta selecionar as 4 colunas (schema atualizado)
            cabos = c.execute("SELECT descricao, diametro, ruptura_kgf, area_metalica FROM cabos_aco ORDER BY diametro").fetchall()
        except sqlite3.OperationalError:
            # Se a coluna area_metalica ainda não existir (fallback), seleciona 3 e completa com 0
            cabos = c.execute("SELECT descricao, diametro, ruptura_kgf FROM cabos_aco ORDER BY diametro").fetchall()
            cabos = [(desc, diam, rupt, 0.0) for desc, diam, rupt in cabos]
        conn.close()
        return cabos

    def inserir_cabo(self, descricao, diametro, ruptura, area_metalica=0):
        """Adiciona um novo cabo ao banco. area_metalica em mm² (opcional)."""
        conn = self.conectar()
        c = conn.cursor()
        try:
            c.execute("INSERT INTO cabos_aco (descricao, diametro, ruptura_kgf, area_metalica) VALUES (?, ?, ?, ?)",
                      (descricao, diametro, ruptura, area_metalica))
            conn.commit()
        except sqlite3.IntegrityError:
            raise ValueError("Já existe um cabo com essa descrição.")
        finally:
            conn.close()

    # --- Métodos para projetos ---
    def salvar_projeto(self, projeto, forca, zlq1, zlq2):
        """Armazena um cálculo no histórico."""
        conn = self.conectar()
        c = conn.cursor()
        c.execute("INSERT INTO calculos_lm (projeto, forca_cabo, zlq1, zlq2) VALUES (?, ?, ?, ?)",
                  (projeto, forca, zlq1, zlq2))
        conn.commit()
        conn.close()

    def listar_projetos(self):
        """Retorna lista de tuplas (id, projeto, forca_cabo, zlq1, zlq2)."""
        conn = self.conectar()
        c = conn.cursor()
        dados = c.execute("SELECT id, projeto, forca_cabo, zlq1, zlq2 FROM calculos_lm ORDER BY id DESC").fetchall()
        conn.close()
        return dados