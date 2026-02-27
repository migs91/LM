import sqlite3

def popular_banco():
    conn = sqlite3.connect('dados_lm.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS cabos_aco 
                 (id INTEGER PRIMARY KEY, descricao TEXT, diametro REAL, ruptura_kgf REAL, area_metalica REAL DEFAULT 0)''')
    
    c.execute("DELETE FROM cabos_aco")
    
    cabos = [
        ('Cabo Inox 1/4" (6,35mm) - 6x19', 6.35, 2340.0, 0),
        ('Cabo Inox 5/16" (8,00mm) - 6x19', 8.00, 3600.0, 0),
        ('Cabo Inox 3/8" (9,50mm) - 6x19', 9.50, 5100.0, 0),
        ('Cabo Inox 1/2" (12,7mm) - 6x19', 12.70, 9100.0, 0),
        ('Cabo Galvanizado 8,00mm - 6x7', 8.00, 3850.0, 0)
    ]
    
    c.executemany("INSERT INTO cabos_aco (descricao, diametro, ruptura_kgf, area_metalica) VALUES (?, ?, ?, ?)", cabos)
    
    conn.commit()
    conn.close()
    print("Banco de dados de cabos atualizado com sucesso!")

if __name__ == "__main__":
    popular_banco()