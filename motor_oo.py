import math
import config

class LinhaDeVida:
    """
    Classe responsável pelos cálculos de dimensionamento de linha de vida horizontal,
    conforme NBR 16325 e procedimentos internos.
    Suporta dois modos: 'retencao' (padrão) e 'restricao'.
    """

    def __init__(self, m, L, n, a, c_abs, A1, B1, b1, modo='retencao'):
        """
        Inicializa os parâmetros de entrada do projeto.

        :param m: massa do usuário + equipamentos (kg)
        :param L: comprimento do vão (m)
        :param n: número de pessoas
        :param a: comprimento do talabarte (m) - usado em ambos os modos
        :param c_abs: comprimento do absorvedor estendido (m) - usado apenas em retenção
        :param A1: altura de uso do trava-quedas (m) - usado apenas em retenção
        :param B1: distância de frenagem do trava-quedas (m) - usado apenas em retenção
        :param b1: distância recolhida do trabalhador (m) - usado apenas em retenção
        :param modo: 'retencao' ou 'restricao'
        """
        self.m = m
        self.L = L
        self.n = n
        self.a = a
        self.c_abs = c_abs
        self.A1 = A1
        self.B1 = B1
        self.b1 = b1
        self.modo = modo.lower()

        # Validação do modo
        if self.modo not in ['retencao', 'restricao']:
            raise ValueError("Modo deve ser 'retencao' ou 'restricao'.")

        # Definir constantes baseadas no modo
        if self.modo == 'retencao':
            self.carga_base = config.CARGA_IMPACTO_BASE_RETENCAO
            self.flecha_pct = config.FLECHA_INICIAL_PCT_RETENCAO
            self.fs_minimo = config.FATOR_SEGURANCA_MIN_RETENCAO
        else:  # restricao
            self.carga_base = config.CARGA_IMPACTO_BASE_RESTRICAO
            self.flecha_pct = config.FLECHA_INICIAL_PCT_RESTRICAO
            self.fs_minimo = config.FATOR_SEGURANCA_MIN_RESTRICAO

    def calcular(self, d, fu, area_metalica=0):
        """
        Executa o cálculo iterativo da força no cabo e demais parâmetros.

        :param d: diâmetro do cabo (mm)
        :param fu: carga de ruptura do cabo (kgf)
        :param area_metalica: área metálica efetiva do cabo (mm²). Se 0, usa aproximação 0.395 * d².
        :return: tupla (T1, Fadm, f3, ZLQ1, ZLQ2, Hp, coef_util, fator_servico)
        """
        # Validação básica
        if d <= 0 or fu <= 0:
            raise ValueError("Diâmetro e ruptura devem ser positivos.")

        # Determinar área metálica
        if area_metalica > 0:
            Ac = area_metalica
        else:
            Ac = config.FATOR_AREA_CABO_PADRAO * d**2  # aproximação

        # Constantes
        f1 = self.L * 1000 * self.flecha_pct           # flecha inicial (mm)
        L_mm_metade = (self.L * 1000) / 2               # semi-vão (mm)

        # Comprimento inicial do cabo (parábola aproximada)
        comp_cabo = 2 * (L_mm_metade * (1 + (2/3) * (f1 / L_mm_metade)**2))

        T1_guess = config.T1_GUESS_INICIAL
        erro = 1000.0
        iteracao = 0
        max_iter = 100

        while erro > config.ERRO_TOLERANCIA and iteracao < max_iter:
            # alongamento elástico
            delta_L = (T1_guess * comp_cabo) / (config.MODULO_ELASTICIDADE * Ac)

            # flecha dinâmica (garantir que a raiz não seja negativa)
            radicando = ((comp_cabo / 2) + (delta_L / 2))**2 - L_mm_metade**2
            f3 = math.sqrt(max(0, radicando))

            # carga dinâmica total (P)
            if self.modo == 'retencao':
                P = self.carga_base + (self.n - 1) * self.m
            else:  # restricao
                P = self.carga_base * self.n   # 100 kgf por pessoa, independente do peso

            # nova força calculada
            T1_calc = (P * ((comp_cabo / 2) + (delta_L / 2))) / f3 / 2

            erro = abs(T1_calc - T1_guess)
            T1_guess = T1_calc
            iteracao += 1

        if iteracao >= max_iter:
            raise RuntimeError("O cálculo iterativo não convergiu após muitas tentativas.")

        T1 = T1_calc

        # Força admissível (com fator de segurança e redução por terminais)
        Fadm = (fu / config.FATOR_SEGURANCA_RUPTURA) * config.FATOR_REDUCAO_FADM

        # Zonas Livres de Queda (apenas para retenção; para restrição não se aplica)
        if self.modo == 'retencao':
            ZLQ1 = self.a + self.c_abs + (f3 / 1000) + config.ALTURA_TRABALHADOR + config.MARGEM_SEGURANCA_ZLQ
            ZLQ2 = self.A1 + (f3 / 1000) + config.ALTURA_TRABALHADOR + config.MARGEM_SEGURANCA_ZLQ
            Hp = (f3 / 1000) - (f1 / 1000) + self.B1 - self.b1 + config.MARGEM_SEGURANCA_ZLQ
        else:
            # Em restrição, ZLQ não é relevante; retornamos zeros
            ZLQ1 = ZLQ2 = Hp = 0.0

        # Coeficientes
        coef_util = (T1 / Fadm) * 100 if Fadm != 0 else 0
        fator_servico = (Fadm * config.FATOR_SEGURANCA_RUPTURA) / T1 if T1 != 0 else 0

        return T1, Fadm, f3, ZLQ1, ZLQ2, Hp, coef_util, fator_servico

    def recomendar_cabo(self, lista_cabos):
        """
        Percorre os cabos disponíveis e retorna o primeiro que atende ao limite de utilização.
        Agora considera a área metálica fornecida na lista.

        :param lista_cabos: lista de tuplas (descricao, diametro, ruptura, area_metalica)
        :return: dicionário com os dados do cabo recomendado ou None se nenhum atender
        """
        # Ordena por diâmetro (crescente)
        cabos_ordenados = sorted(lista_cabos, key=lambda x: x[1])

        for descricao, diam, ruptura, area in cabos_ordenados:
            try:
                T1, _, _, _, _, _, coef, fs = self.calcular(diam, ruptura, area)
            except Exception:
                continue
            # Verifica se atende aos critérios (utilização < limite e fs >= mínimo)
            if coef < config.LIMITE_UTILIZACAO_MAX and fs >= self.fs_minimo:
                return {
                    "descricao": descricao,
                    "diametro": diam,
                    "ruptura": ruptura,
                    "utilizacao": coef,
                    "fator_servico": fs
                }
        return None

    def verificar_zlq(self, zlq_calculada, altura_disponivel):
        """
        Verifica se a ZLQ calculada é compatível com a altura disponível.
        Retorna uma mensagem de aviso se necessário.
        """
        if altura_disponivel <= 0:
            return ""  # sem verificação
        if zlq_calculada > altura_disponivel:
            return f"⚠️ **Atenção:** A ZLQ necessária ({zlq_calculada:.2f} m) é maior que a altura disponível ({altura_disponivel:.2f} m). Risco de colisão!"
        else:
            return f"✅ ZLQ compatível: {zlq_calculada:.2f} m ≤ {altura_disponivel:.2f} m."