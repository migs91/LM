# ==========================================
# CONFIGURAÇÕES E CONSTANTES DO LMCALC
# ==========================================

# --- PARÂMETROS DE CÁLCULO ---
FLECHA_INICIAL_PCT_RETENCAO = 0.03    # 3% do vão para sistemas de retenção de queda
FLECHA_INICIAL_PCT_RESTRICAO = 0.01   # 1% do vão para sistemas de restrição

T1_GUESS_INICIAL = 500.0               # Chute inicial para a iteração da Força (kgf)
ERRO_TOLERANCIA = 0.01                  # Margem de erro aceitável no laço while
MODULO_ELASTICIDADE = 9500.0            # Módulo de elasticidade do cabo (kgf/mm²) - valor do guia SESI
FATOR_AREA_CABO_PADRAO = 0.395           # Fator de área metálica efetiva (usado se área não for informada)

# --- CARGAS E FATORES DE SEGURANÇA ---
CARGA_IMPACTO_BASE_RETENCAO = 600.0     # Carga dinâmica base para 1 pessoa em retenção (kgf)
CARGA_IMPACTO_BASE_RESTRICAO = 100.0    # Carga horizontal base para 1 pessoa em restrição (kgf)

FATOR_SEGURANCA_RUPTURA = 2.0           # Divisor da carga de ruptura para achar a Fadm (retenção)
FATOR_REDUCAO_FADM = 0.8                 # Fator de redução (20%) para nós/terminais

FATOR_SEGURANCA_MIN_RETENCAO = 2.0       # Fator de serviço mínimo exigido para retenção
FATOR_SEGURANCA_MIN_RESTRICAO = 3.0      # Fator de serviço mínimo exigido para restrição

LIMITE_UTILIZACAO_MAX = 80.0              # % máximo de uso aceitável para recomendação de cabo (ajustado de 50 para 80)

# --- ZONA LIVRE DE QUEDA (ZLQ) ---
ALTURA_TRABALHADOR = 1.8                  # Estatura média considerada para o usuário (m)
MARGEM_SEGURANCA_ZLQ = 1.0                # Margem livre de segurança no solo (m)