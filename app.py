import streamlit as st
from backend_oo import BancoDeDados
from motor_oo import LinhaDeVida
import pandas as pd

st.set_page_config(page_title="LMCalc - Linha de Vida", layout="wide")

# CSS personalizado para a barra de progresso e outros ajustes
st.markdown("""
<style>
    .stProgress > div > div > div > div {
        background-color: #4CAF50;
    }
    /* opcional: destacar métricas com valor crítico */
    .metric-critical {
        color: red;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Conexão com o banco
banco = BancoDeDados()

st.title("🏗️ LMCalc - Engenharia de Linha de Vida")

# Abas principais
tab1, tab2, tab3 = st.tabs(["📐 Cálculo", "📋 Histórico", "🔧 Gerenciar Cabos"])

with tab1:
    st.header("📋 Identificação do Projeto")
    projeto = st.text_input("Nome do projeto", value="Torre 20m - Setor A",
                            help="Identificação única para este cálculo.")

    # Tipo de sistema com ícones
    st.subheader("⚙️ Tipo de Sistema")
    col_tipo1, col_tipo2 = st.columns(2)
    with col_tipo1:
        modo_retencao = st.checkbox("🔻 Retenção de queda", value=True,
                                    help="Sistema que interrompe a queda após iniciada.")
    with col_tipo2:
        modo_restricao = st.checkbox("🚧 Restrição de movimentação",
                                     help="Sistema que impede o acesso à borda.")
    # Garantir que apenas um seja selecionado
    if modo_retencao and modo_restricao:
        st.warning("Selecione apenas um tipo de sistema.")
        modo = "retencao"
    elif modo_restricao:
        modo = "restricao"
    else:
        modo = "retencao"  # padrão

    st.divider()

    # Seção: Cabo
    st.subheader("🔩 Seleção do Cabo")
    lista_cabos = banco.listar_cabos()
    if not lista_cabos:
        st.error("Nenhum cabo cadastrado. Vá até a aba 'Gerenciar Cabos' e adicione ao menos um.")
        st.stop()
    opcoes_cabos = {c[0]: (c[1], c[2], c[3]) for c in lista_cabos}
    escolha_cabo = st.selectbox("Cabo a ser utilizado", options=list(opcoes_cabos.keys()),
                                help="Selecione o cabo que deseja testar.")
    d_selecionado, fu_selecionado, area_selecionada = opcoes_cabos[escolha_cabo]

    st.divider()

    # Seção: Parâmetros Geométricos e de Carga
    st.subheader("📐 Parâmetros da Instalação")
    col1, col2, col3 = st.columns(3)
    with col1:
        m = st.number_input("Peso do usuário + equip. (kg)", min_value=1.0, value=100.0, step=5.0,
                            help="Massa total do trabalhador com EPI e ferramentas.")
        L = st.number_input("Vão entre ancoragens (m)", min_value=0.5, value=10.0, step=0.5,
                            help="Distância horizontal entre os pontos de fixação do cabo.")
    with col2:
        n = st.number_input("Número de pessoas", min_value=1, value=1, step=1,
                            help="Quantas pessoas utilizarão a linha simultaneamente.")
        a = st.number_input("Comp. talabarte (m)", min_value=0.1, value=0.9, step=0.1,
                            help="Comprimento do talabarte sem absorvedor.")
    with col3:
        altura_disponivel = st.number_input("Altura livre até piso inferior (m)", min_value=0.0, value=0.0, step=0.5,
                                            help="Se informado, o programa verificará se a ZLQ cabe neste espaço. Deixe 0 para ignorar.")

    # Parâmetros específicos do modo
    if modo == "retencao":
        st.subheader("🛡️ Parâmetros do Sistema de Retenção")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            c_abs = st.number_input("Comp. absorvedor estendido (m)", min_value=0.1, value=1.2, step=0.1,
                                    help="Comprimento do absorvedor após atuação.")
            A1 = st.number_input("Uso trava-quedas (A1) [m]", min_value=0.1, value=1.5, step=0.1,
                                 help="Altura de uso do trava-quedas.")
        with col_b:
            B1 = st.number_input("Frenagem trava-quedas (B1) [m]", min_value=0.1, value=1.5, step=0.1,
                                 help="Distância de frenagem do trava-quedas.")
            b1 = st.number_input("Dist. recolhida trab. (b1) [m]", min_value=0.1, value=1.5, step=0.1,
                                 help="Altura do trabalhador até o ponto de ancoragem.")
    else:
        # Para restrição, apenas talabarte é relevante
        c_abs = A1 = B1 = b1 = 0.0  # não utilizados
        st.info("No modo restrição, apenas o talabarte é considerado. Os parâmetros de trava-quedas são ignorados.")

    # Validações
    if m <= 0 or L <= 0 or a <= 0:
        st.error("Peso, vão e comprimento do talabarte devem ser positivos.")
        st.stop()
    if modo == "retencao" and (c_abs <= 0 or A1 <= 0 or B1 <= 0 or b1 <= 0):
        st.error("No modo retenção, todos os campos do sistema de retenção devem ser preenchidos.")
        st.stop()

    # Cálculo
    try:
        projeto_linha = LinhaDeVida(m, L, n, a, c_abs, A1, B1, b1, modo=modo)
        T1, Fadm, f3, ZLQ1, ZLQ2, Hp, coef_util, fs = projeto_linha.calcular(
            d_selecionado, fu_selecionado, area_metalica=area_selecionada
        )
    except Exception as e:
        st.error(f"Erro no cálculo: {e}")
        st.stop()

    st.divider()

    # Resultados
    st.subheader("📊 Resultados do Dimensionamento")

    # Recomendação
    recomendacao = projeto_linha.recomendar_cabo(lista_cabos)
    if recomendacao:
        if recomendacao['descricao'] == escolha_cabo:
            st.success(f"✅ **Cabo adequado** – Utilização: {recomendacao['utilizacao']:.1f}% | FS: {recomendacao['fator_servico']:.2f}")
        else:
            st.warning(f"💡 **Sugestão:** Utilize o cabo **{recomendacao['descricao']}** (utilização {recomendacao['utilizacao']:.1f}%, FS {recomendacao['fator_servico']:.2f})")
    else:
        st.error("❌ **Nenhum cabo atende aos critérios!** Cadastre um cabo de maior resistência.")

    # Verificação ZLQ
    if modo == "retencao" and altura_disponivel > 0:
        zlq_necessaria = max(ZLQ1, ZLQ2)
        if zlq_necessaria > altura_disponivel:
            st.error(f"🚫 **ZLQ incompatível!** Necessário {zlq_necessaria:.2f} m, disponível {altura_disponivel:.2f} m.")
        else:
            st.success(f"✅ **ZLQ compatível:** {zlq_necessaria:.2f} m ≤ {altura_disponivel:.2f} m.")

    # Métricas principais
    col_r1, col_r2, col_r3 = st.columns(3)
    with col_r1:
        st.metric("Força no Cabo (T1)", f"{T1:.0f} kgf".replace('.', ','),
                  help="Tração máxima no cabo durante a queda.")
        st.metric("Flecha Dinâmica (f3)", f"{f3:.0f} mm".replace('.', ','),
                  help="Deslocamento vertical máximo do cabo.")
    with col_r2:
        # Indicador de fator de serviço com cor
        fs_min = projeto_linha.fs_minimo
        if fs >= fs_min:
            st.metric("Fator de Serviço (FS)", f"{fs:.2f}".replace('.', ','),
                      delta=f"≥ {fs_min}", delta_color="off")
        else:
            st.metric("Fator de Serviço (FS)", f"{fs:.2f}".replace('.', ','),
                      delta=f"< {fs_min}", delta_color="inverse")
        if modo == "retencao":
            st.metric("ZLQ (Talabarte)", f"{ZLQ1:.2f} m".replace('.', ','),
                      help="Zona livre de queda para sistema com talabarte e absorvedor.")
    with col_r3:
        # Utilização com barra de progresso
        st.progress(min(coef_util/100, 1.0), text=f"Utilização: {coef_util:.1f}%")
        if modo == "retencao":
            st.metric("ZLQ (Trava-quedas)", f"{ZLQ2:.2f} m".replace('.', ','),
                      help="Zona livre de queda para sistema com trava-quedas.")

    # Botão salvar
    if st.button("💾 Salvar no Histórico", use_container_width=True):
        banco.salvar_projeto(projeto, T1, ZLQ1 if modo=="retencao" else 0, ZLQ2 if modo=="retencao" else 0)
        st.success("Projeto salvo com sucesso!")

with tab2:
    st.subheader("📋 Histórico de Projetos")
    dados = banco.listar_projetos()
    if dados:
        df = pd.DataFrame(dados, columns=["ID", "Projeto", "Força (kgf)", "ZLQ1 (m)", "ZLQ2 (m)"])
        st.dataframe(df, hide_index=True, width='stretch')
    else:
        st.info("Nenhum projeto cadastrado ainda.")

with tab3:
    st.subheader("🔧 Gerenciar Cabos de Aço")
    st.markdown("Lista de cabos cadastrados. Utilize o formulário abaixo para adicionar novos.")

    # Exibe a lista atual
    cabos = banco.listar_cabos()
    if cabos:
        df_cabos = pd.DataFrame(cabos, columns=["Descrição", "Diâmetro (mm)", "Ruptura (kgf)", "Área Metálica (mm²)"])
        st.dataframe(df_cabos, hide_index=True, width='stretch')
    else:
        st.info("Nenhum cabo cadastrado.")

    with st.expander("➕ Adicionar novo cabo"):
        with st.form("novo_cabo"):
            desc = st.text_input("Descrição do cabo", placeholder="Ex: Ø14.5mm 6x19 AACI EIPS (CIMAF)")
            diam = st.number_input("Diâmetro (mm)", min_value=0.1, step=0.1, format="%.2f")
            rupt = st.number_input("Carga de ruptura (kgf)", min_value=1.0, step=100.0)
            area = st.number_input("Área metálica (mm²) (opcional)", min_value=0.0, value=0.0, step=0.1,
                                   help="Se não souber, deixe 0 que o programa estimará.")
            submitted = st.form_submit_button("Cadastrar")
            if submitted:
                if desc and diam > 0 and rupt > 0:
                    try:
                        banco.inserir_cabo(desc, diam, rupt, area)
                        st.success("Cabo cadastrado com sucesso!")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                else:
                    st.error("Preencha todos os campos obrigatórios corretamente.")