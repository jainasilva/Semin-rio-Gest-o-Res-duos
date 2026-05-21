from __future__ import annotations

import json
import re
import uuid
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = BASE_DIR / "assets" / "images"
HERO_IMAGE_FILE = IMAGES_DIR / "image1.png"
REGISTROS_FILE = DATA_DIR / "registros_residuos.json"

TIPOS_RESIDUO = [
    "Cinzas (CAL) industriais",
    "Lodo biologico",
    "Oleos lubrificantes",
    "Residuos quimicos",
    "Residuos reciclaveis",
    "Biomassa",
    "Solo contaminado",
    "Absorventes e EPIs contaminados",
]

CLASSES_RESIDUO = ["Classe I", "Classe IIA", "Classe IIB"]

DESTINACOES = [
    "Reciclagem",
    "Coprocessamento",
    "Reaproveitamento energetico",
    "Aterro industrial licenciado",
    "Tratamento externo especializado",
]

STATUS_REGISTRO = [
    "Aguardando coleta",
    "Em transporte",
    "Destinado",
    "Nao conformidade",
]

SAMPLE_REGISTROS = [
    {
        "id": "r1",
        "data": "2026-05-10",
        "tipo": "Cinzas (CAL) industriais",
        "classe": "Classe IIA",
        "origem": "Caldeira de recuperacao",
        "quantidade": 850.0,
        "destino": "Reaproveitamento energetico",
        "status": "Destinado",
    },
    {
        "id": "r2",
        "data": "2026-05-11",
        "tipo": "Residuos reciclaveis",
        "classe": "Classe IIB",
        "origem": "Area administrativa",
        "quantidade": 210.0,
        "destino": "Reciclagem",
        "status": "Destinado",
    },
    {
        "id": "r3",
        "data": "2026-05-12",
        "tipo": "Oleos lubrificantes",
        "classe": "Classe I",
        "origem": "Oficina mecanica",
        "quantidade": 120.0,
        "destino": "Tratamento externo especializado",
        "status": "Em transporte",
    },
    {
        "id": "r4",
        "data": "2026-05-13",
        "tipo": "Lodo biologico",
        "classe": "Classe IIA",
        "origem": "ETE industrial",
        "quantidade": 430.0,
        "destino": "Coprocessamento",
        "status": "Aguardando coleta",
    },
]

CORES_GRAFICOS = [
    "#0ea5e9",
    "#22c55e",
    "#06b6d4",
    "#10b981",
    "#38bdf8",
    "#4ade80",
]

RELATORIO_PRAD = {
    "empresa": "Empresa nao informada",
    "empreendimento": "Unidade Industrial",
    "localizacao": "Municipio/UF",
    "responsavel": "Responsavel tecnico",
    "prazo_meses": 18,
    "area_total_ha": 14.2,
    "area_recuperacao_ha": 9.8,
    "cobertura_vegetal_pct": 68.0,
    "meta_sobrevivencia_pct": 85.0,
    "diagnostico": [
        "Presenca de processos erosivos lineares em trechos de talude.",
        "Compactacao superficial em acessos operacionais desativados.",
        "Necessidade de reforco na drenagem e no controle de sedimentos.",
    ],
    "metas": [
        "Estabilizar 100% dos focos erosivos prioritarios em ate 6 meses.",
        "Restabelecer cobertura vegetal em no minimo 90% da area critica.",
        "Reduzir em 80% o carreamento de sedimentos para drenagens adjacentes.",
    ],
    "acoes": [
        ("Reconformacao de taludes", "Engenharia ambiental", "Alta", "Em andamento"),
        ("Implantacao de canaletas e dissipadores", "Infraestrutura", "Alta", "Planejada"),
        ("Plantio de especies nativas", "Equipe florestal", "Media", "Em andamento"),
        ("Monitoramento semestral de solo e agua", "Laboratorio", "Media", "Planejada"),
    ],
}

KPIS_BASE = [
    ("Residuos para aterro (2025)", "33,1 kg/adt", "Meta 2030: -90%"),
    ("Recuperacao quimica", "95,8%", "Meta reportada: 97%"),
    ("Consumo de agua (2025)", "19,9 m3/adt", "Meta 2030: 16,6 m3/adt"),
    ("Energia renovavel", "90%", "Biomassa + licor negro + solar"),
    ("CO2 removido em 2025", "3,4 mi tCO2e", "Meta 2030: 25 mi tCO2e"),
    ("Area nativa conservada", "301 mil ha", "Compromisso Um-Para-Um"),
]

FLUXO_TRATAMENTO = [
    {
        "etapa": "Segregacao na origem",
        "detalhe": "Separar por classe e compatibilidade para evitar mistura e reduzir risco operacional.",
    },
    {
        "etapa": "Acondicionamento seguro",
        "detalhe": "Identificar recipientes, manter rotulagem e usar embalagem compativel com o residuo.",
    },
    {
        "etapa": "Armazenamento temporario",
        "detalhe": "Manter em area impermeabilizada, com controle de acesso e protecao contra intemperies.",
    },
    {
        "etapa": "Tratamento e destinacao",
        "detalhe": "Priorizar reciclagem, coprocessamento e reaproveitamento energetico antes do aterro.",
    },
    {
        "etapa": "Rastreabilidade",
        "detalhe": "Controlar MTR, CDF, transportadora e indicadores de reaproveitamento e reducao de aterro.",
    },
]

PLANOS_ACAO = [
    {
        "titulo": "PRAD - Erosao Hidrica",
        "subtitulo": "Slide 18 e 19",
        "itens": [
            "Fase 1 (16/05 a 23/05): contencao emergencial com isolamento e desvio de agua.",
            "Fase 2 (24/05 a 07/06): levantamento topografico, ensaios de solo e projeto executivo.",
            "Fase 3 (08/06 a 20/07): curvas de nivel, canaletas, dissipadores e check dams.",
            "Fase 4/5 (21/07 a 12/11): revegetacao, biomanta e inspecoes quinzenais.",
            "KPIs: cobertura vegetal >= 85% em 180 dias e reducao >= 80% de sedimentos.",
        ],
    },
    {
        "titulo": "Resposta a Vazamento de Oleo",
        "subtitulo": "Slide 20 e 21",
        "itens": [
            "D0-D1: interromper fonte, isolar area e conter com barreiras/absorventes.",
            "D1-D7: reparar equipamento e validar estanqueidade antes da liberacao.",
            "D7-D30: treinar equipes, checklist pre-operacao e inspecoes diarias.",
            "Implantar kit de mitigacao obrigatorio e bacia de contencao secundaria.",
            "Meta: 0 recorrencia e 100% dos equipamentos criticos com contencao disponivel.",
        ],
    },
]

RELATORIO_RECUPERACAO = {
    "area": "Talude de drenagem - Setor Florestal Leste",
    "municipio": "Lencois Paulista - SP",
    "referencia": "18/05/2026",
    "diagnostico": [
        "Processo erosivo em ravina com risco de evolucao para vocoroca.",
        "Concentracao de escoamento superficial por ausencia de drenagem definitiva.",
        "Solo exposto com baixa cobertura vegetal e perda de horizonte superficial.",
        "Risco de carreamento de sedimentos para area de APP a jusante.",
    ],
    "metas": [
        "Estabilizar fisicamente 100% da feicao erosiva em ate 90 dias.",
        "Alcancar cobertura vegetal >= 85% em ate 180 dias.",
        "Reduzir >= 80% do carreamento de sedimentos em eventos de chuva.",
        "Manter 100% de funcionalidade do sistema de drenagem implantado.",
    ],
    "cronograma": [
        {
            "fase": "Fase 1 - Contencao emergencial",
            "periodo": "16/05/2026 a 23/05/2026",
            "escopo": "Isolamento de area, desvio temporario de agua e barreiras de sedimento.",
            "entregavel": "Area estabilizada provisoriamente e risco imediato reduzido.",
        },
        {
            "fase": "Fase 2 - Projeto executivo",
            "periodo": "24/05/2026 a 07/06/2026",
            "escopo": "Levantamento topografico, ensaio e dimensionamento hidraulico.",
            "entregavel": "Projeto tecnico validado e plano de obra aprovado.",
        },
        {
            "fase": "Fase 3 - Obras de recuperacao",
            "periodo": "08/06/2026 a 20/07/2026",
            "escopo": "Canaletas, dissipadores, terraceamento e protecao superficial do solo.",
            "entregavel": "Drenagem definitiva implantada e erosao controlada.",
        },
        {
            "fase": "Fase 4 - Revegetacao e monitoramento",
            "periodo": "21/07/2026 a 12/11/2026",
            "escopo": "Hidrossemeadura, biomanta e inspecoes quinzenais.",
            "entregavel": "Cobertura vegetal consolidada e relatorio de eficacia.",
        },
    ],
    "acoes": [
        {
            "acao": "Implantar drenagem superficial definitiva no trecho critico.",
            "responsavel": "Engenharia Ambiental + Civil",
            "prazo": "20/07/2026",
            "prioridade": "Alta",
            "status": "Em andamento",
        },
        {
            "acao": "Executar recomposicao de solo e protecao anti-erosiva com biomanta.",
            "responsavel": "Operacao Florestal",
            "prazo": "05/08/2026",
            "prioridade": "Alta",
            "status": "Planejada",
        },
        {
            "acao": "Revegetar area degradada com especies adaptadas e manutencao inicial.",
            "responsavel": "Equipe de Restauracao",
            "prazo": "30/08/2026",
            "prioridade": "Media",
            "status": "Planejada",
        },
        {
            "acao": "Realizar monitoramento e auditoria tecnica mensal por 6 meses.",
            "responsavel": "SGA / Meio Ambiente",
            "prazo": "12/11/2026",
            "prioridade": "Media",
            "status": "Planejada",
        },
    ],
    "monitoramento": [
        "Inspecoes quinzenais com checklist de estabilidade geotecnica.",
        "Levantamento fotografico em pontos fixos para rastreabilidade.",
        "Medicao de cobertura vegetal e taxa de sobrevivencia das mudas.",
        "Controle de sedimentos em pontos de saida de drenagem.",
        "Relatorio tecnico mensal com acoes corretivas e preventivas.",
    ],
}

DESTINOS_VALORIZACAO = {"Reciclagem", "Coprocessamento", "Reaproveitamento energetico"}

MOJIBAKE_MAP = {
    "Ã¡": "á",
    "Ã¢": "â",
    "Ã£": "ã",
    "Ã ": "à",
    "Ã¤": "ä",
    "Ã©": "é",
    "Ãª": "ê",
    "Ã¨": "è",
    "Ã­": "í",
    "Ã¬": "ì",
    "Ã³": "ó",
    "Ã´": "ô",
    "Ãµ": "õ",
    "Ã²": "ò",
    "Ãº": "ú",
    "Ã¹": "ù",
    "Ã§": "ç",
    "Ã": "Á",
    "Ã‚": "Â",
    "Ãƒ": "Ã",
    "Ã€": "À",
    "Ã‰": "É",
    "ÃŠ": "Ê",
    "Ã“": "Ó",
    "Ã”": "Ô",
    "Ã•": "Õ",
    "Ãš": "Ú",
    "Ã‡": "Ç",
    "â€¢": "",
    "â€“": "-",
    "â€”": "-",
}

def aplicar_tema_css(tema: str) -> None:
    if tema == "dark":
        fundo = "#0b1324"
        cartao = "#13203a"
        texto = "#e2e8f0"
        borda = "#1d4ed8"
        subtexto = "#94a3b8"
    else:
        fundo = "#f0fdf4"
        cartao = "#ffffff"
        texto = "#0f172a"
        borda = "#0ea5e9"
        subtexto = "#334155"

    st.markdown(
        f"""
        <style>
            .stApp {{ background: linear-gradient(135deg, {fundo}, #e0f2fe); color: {texto}; }}
            .block-container {{ padding-top: 1.3rem; padding-bottom: 2rem; }}
            .app-card {{
                background: {cartao};
                border: 1px solid {borda};
                border-radius: 14px;
                padding: 16px;
                margin-bottom: 12px;
            }}
            .subtle {{ color: {subtexto}; }}
            .stButton > button {{ border-radius: 10px; }}
            .stMetric {{
                background: {cartao};
                border: 1px solid {borda};
                border-radius: 12px;
                padding: 8px;
            }}
            div[data-testid="stHorizontalBlock"] > div {{
                min-width: 0;
            }}
            h1, h2, h3 {{ letter-spacing: 0.2px; }}
            .hero-card {{
                border: 1px solid {borda};
                border-radius: 14px;
                background: linear-gradient(140deg, rgba(31, 122, 72, 0.12), rgba(12, 108, 187, 0.1));
                padding: 16px 18px;
                margin-bottom: 12px;
            }}
            .hero-card p {{
                margin: 0.4rem 0 0.8rem 0;
                line-height: 1.5;
            }}
            .hero-badges {{
                display: flex;
                flex-wrap: wrap;
                gap: 0.5rem;
            }}
            .hero-badges span {{
                border: 1px solid {borda};
                background: rgba(14, 165, 233, 0.1);
                border-radius: 999px;
                padding: 0.2rem 0.6rem;
                font-size: 0.8rem;
            }}
            @media (max-width: 900px) {{
                .block-container {{
                    padding-left: 1rem;
                    padding-right: 1rem;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def carregar_registros() -> list[dict]:
    if REGISTROS_FILE.exists():
        try:
            data = json.loads(REGISTROS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (json.JSONDecodeError, OSError):
            pass

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REGISTROS_FILE.write_text(json.dumps(SAMPLE_REGISTROS, ensure_ascii=False, indent=2), encoding="utf-8")
    return SAMPLE_REGISTROS.copy()


def salvar_registros(registros: list[dict]) -> tuple[bool, str]:
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        REGISTROS_FILE.write_text(json.dumps(registros, ensure_ascii=False, indent=2), encoding="utf-8")
        return True, ""
    except OSError as exc:
        return False, str(exc)


def registros_para_df(registros: list[dict]) -> pd.DataFrame:
    if not registros:
        return pd.DataFrame(columns=["id", "data", "tipo", "classe", "origem", "quantidade", "destino", "status"])

    df = pd.DataFrame(registros).copy()
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0.0)
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.sort_values("data", ascending=False)
    return df


def formatar_data_br(valor: pd.Timestamp | None) -> str:
    if pd.isna(valor):
        return "-"
    return valor.strftime("%d/%m/%Y")


def formatar_numero_br(valor: float, casas: int = 1) -> str:
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def texto_para_itens(texto: str, padrao: list[str]) -> list[str]:
    itens = [linha.strip().lstrip("-").strip() for linha in texto.splitlines() if linha.strip()]
    return itens if itens else padrao


def slug_nome_arquivo(texto: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", texto.strip().lower())
    return slug.strip("_") or "prad"


def corrigir_mojibake(texto: str) -> str:
    saida = texto
    for _ in range(3):
        antes = saida
        for quebrado, correto in MOJIBAKE_MAP.items():
            saida = saida.replace(quebrado, correto)
        if saida == antes:
            break
    return saida


def normalizar_texto(texto: str) -> str:
    if not texto:
        return ""
    normalizado = str(texto).strip()
    if "Ã" in normalizado or "â" in normalizado:
        normalizado = corrigir_mojibake(normalizado)
    normalizado = re.sub(r"\s+", " ", normalizado).strip()
    return normalizado


@st.cache_data(show_spinner=False)
def carregar_slides() -> list[dict]:
    slides_file = DATA_DIR / "slides.json"
    if not slides_file.exists():
        return []
    try:
        conteudo = json.loads(slides_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(conteudo, list):
        return []

    slides: list[dict] = []
    for slide in conteudo:
        if not isinstance(slide, dict):
            continue
        titulo = normalizar_texto(str(slide.get("title", "")))
        textos_brutos = slide.get("texts", [])
        if not isinstance(textos_brutos, list):
            textos_brutos = []
        textos = [normalizar_texto(str(item)) for item in textos_brutos]
        textos = [item for item in textos if item and item != titulo]
        imagens = slide.get("images", [])
        if not isinstance(imagens, list):
            imagens = []
        slides.append(
            {
                "slide": int(slide.get("slide", 0) or 0),
                "title": titulo,
                "texts": textos,
                "images": [str(img) for img in imagens if str(img).strip()],
            }
        )
    return slides


def exibir_tratamento() -> None:
    st.subheader("Fluxo de Tratamento e Destinacao")
    st.caption("Procedimento tecnico com rastreabilidade e conformidade documental (MTR/CDF).")
    for idx, etapa in enumerate(FLUXO_TRATAMENTO, start=1):
        st.markdown(
            f"""
            <div class="app-card">
                <strong>Etapa {idx}: {etapa["etapa"]}</strong>
                <div style="margin-top: 6px;">{etapa["detalhe"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def exibir_planos_acao() -> None:
    st.subheader("Planos de Acao de Passivos")
    st.caption("Planos estruturados para erosao hidrica (PRAD) e vazamento de oleo.")
    col1, col2 = st.columns(2)
    for idx, plano in enumerate(PLANOS_ACAO):
        destino_col = col1 if idx % 2 == 0 else col2
        with destino_col:
            st.markdown(f"### {plano['titulo']}")
            st.caption(plano["subtitulo"])
            for item in plano["itens"]:
                st.write(f"- {item}")


def exibir_galeria() -> None:
    st.subheader("Galeria Tecnica da Apresentacao")
    st.caption("Slides e fotos originais utilizados como base de consulta operacional.")
    termo = st.text_input(
        "Buscar por tema",
        placeholder="agua, residuos, carbono, licenciamento...",
    ).strip().lower()
    slides = carregar_slides()
    if not slides:
        st.warning("Nenhum slide encontrado em data/slides.json.")
        return

    filtrados = []
    for slide in slides:
        texto_composto = f"{slide['title']} {' '.join(slide['texts'])}".lower()
        if not termo or termo in texto_composto:
            filtrados.append(slide)

    if not filtrados:
        st.info("Nenhum slide encontrado para essa busca.")
        return

    for i in range(0, len(filtrados), 2):
        linha = filtrados[i : i + 2]
        colunas = st.columns(len(linha))
        for col, slide in zip(colunas, linha):
            with col:
                st.markdown(f"**Slide {slide['slide']}: {slide['title'] or 'Sem titulo'}**")
                if slide["images"]:
                    for imagem in slide["images"]:
                        img_path = IMAGES_DIR / imagem
                        if img_path.exists():
                            st.image(str(img_path), width="stretch")
                with st.expander("Ver pontos do slide"):
                    if slide["texts"]:
                        for item in slide["texts"][:8]:
                            st.write(f"- {item}")
                    else:
                        st.write("Conteudo textual nao identificado.")


def gerar_relatorio_prad_texto(
    empresa: str,
    empreendimento: str,
    localizacao: str,
    responsavel: str,
    data_vistoria: date,
    area_total_ha: float,
    area_recuperacao_ha: float,
    cobertura_vegetal_pct: float,
    meta_sobrevivencia_pct: float,
    prazo_meses: int,
    diagnostico_itens: list[str],
    metas_itens: list[str],
    observacoes: str,
    acoes_df: pd.DataFrame,
    df_residuos: pd.DataFrame,
) -> str:
    percentual_recuperacao = (area_recuperacao_ha / area_total_ha * 100) if area_total_ha > 0 else 0.0

    acoes_linhas: list[str] = []
    for _, linha in acoes_df.fillna("").iterrows():
        acao = str(linha.get("Acao", "")).strip()
        if not acao:
            continue
        responsavel_acao = str(linha.get("Responsavel", "")).strip() or "Nao definido"
        prioridade = str(linha.get("Prioridade", "")).strip() or "Nao definida"
        status = str(linha.get("Status", "")).strip() or "Nao iniciado"
        acoes_linhas.append(
            f"{len(acoes_linhas) + 1}. {acao} | Responsavel: {responsavel_acao} | "
            f"Prioridade: {prioridade} | Status: {status}"
        )
    if not acoes_linhas:
        acoes_linhas = ["1. Definir acoes executivas de recuperacao."]

    if df_residuos.empty:
        resumo_residuos = "- Sem registros de residuos para correlacao com o monitoramento ambiental."
    else:
        total_registros = len(df_residuos)
        volume_total_kg = float(df_residuos["quantidade"].sum())
        taxa_destinado = float((df_residuos["status"] == "Destinado").mean() * 100)
        data_ref = formatar_data_br(df_residuos["data"].max())
        resumo_residuos = (
            f"- Registros avaliados: {total_registros}\n"
            f"- Volume total de residuos monitorados: {formatar_numero_br(volume_total_kg, 1)} kg\n"
            f"- Taxa de destinacao concluida: {formatar_numero_br(taxa_destinado, 1)}%\n"
            f"- Data de referencia da base operacional: {data_ref}"
        )

    linhas = [
        "# Relatorio de Recuperacao de Area Degradada (PRAD)",
        "",
        f"Data de emissao: {date.today().strftime('%d/%m/%Y')}",
        "",
        "## 1. Identificacao do Empreendimento",
        f"- Empresa: {empresa or 'Nao informada'}",
        f"- Empreendimento: {empreendimento or 'Nao informado'}",
        f"- Localizacao: {localizacao or 'Nao informada'}",
        f"- Responsavel tecnico: {responsavel or 'Nao informado'}",
        f"- Data da vistoria tecnica: {data_vistoria.strftime('%d/%m/%Y')}",
        "",
        "## 2. Diagnostico Ambiental",
        *[f"- {item}" for item in diagnostico_itens],
        "",
        "## 3. Objetivos e Metas de Recuperacao",
        f"- Area total degradada: {formatar_numero_br(area_total_ha, 2)} ha",
        f"- Area em recuperacao: {formatar_numero_br(area_recuperacao_ha, 2)} ha",
        f"- Percentual de recuperacao atual: {formatar_numero_br(percentual_recuperacao, 1)}%",
        f"- Cobertura vegetal atual: {formatar_numero_br(cobertura_vegetal_pct, 1)}%",
        f"- Meta de sobrevivencia de mudas: >= {formatar_numero_br(meta_sobrevivencia_pct, 1)}%",
        f"- Prazo previsto para execucao: {prazo_meses} meses",
        *[f"- {item}" for item in metas_itens],
        "",
        "## 4. Plano de Acao",
        *acoes_linhas,
        "",
        "## 5. Integracao com Monitoramento Operacional",
        resumo_residuos,
        "",
        "## 6. Observacoes Tecnicas",
        observacoes.strip() if observacoes.strip() else "Sem observacoes adicionais.",
        "",
        "## 7. Conclusao",
        (
            "Este PRAD deve ser executado conforme as prioridades estabelecidas e revisado "
            "periodicamente para validacao de desempenho ambiental."
        ),
    ]

    return "\n".join(linhas)


def obter_registro_por_id(registros: list[dict], registro_id: str | None) -> dict | None:
    if not registro_id:
        return None
    for registro in registros:
        if registro.get("id") == registro_id:
            return registro
    return None


def exibir_dashboard(df: pd.DataFrame, tema: str) -> None:
    st.subheader("Dashboard Ambiental")
    st.caption("Indicadores da apresentacao + dados operacionais cadastrados no aplicativo.")

    if df.empty:
        st.info("Sem registros para gerar indicadores. Cadastre ao menos um residuo.")
        return

    total_registros = len(df)
    total_kg = float(df["quantidade"].sum())
    media_kg = float(df["quantidade"].mean())
    destinado_pct = float((df["status"] == "Destinado").mean() * 100)

    kpis_dinamicos = [
        ("Total de registros", f"{total_registros}", "Base operacional atual"),
        ("Taxa de destinacao", f"{formatar_numero_br(destinado_pct, 1)}%", "Registros com status Destinado"),
    ]
    cards_kpi = KPIS_BASE + kpis_dinamicos
    for i in range(0, len(cards_kpi), 3):
        linha = cards_kpi[i : i + 3]
        colunas = st.columns(len(linha))
        for col, (titulo, valor, meta) in zip(colunas, linha):
            with col:
                st.markdown(
                    f"""
                    <div class="app-card">
                        <div style="font-size:0.85rem;opacity:0.85;">{titulo}</div>
                        <div style="font-size:1.5rem;font-weight:700;line-height:1.3;">{valor}</div>
                        <div style="font-size:0.8rem;opacity:0.75;">{meta}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Registros", f"{total_registros}")
    k2.metric("Volume total", f"{formatar_numero_br(total_kg, 1)} kg")
    k3.metric("Media por registro", f"{formatar_numero_br(media_kg, 1)} kg")
    k4.metric("Taxa destinado", f"{formatar_numero_br(destinado_pct, 1)}%")
    st.markdown("#### Graficos Coloridos com Percentuais")

    tipo_volume_df = (
        df.groupby("tipo", as_index=False)["quantidade"]
        .sum()
        .sort_values("quantidade", ascending=False)
    )
    tipo_registros_df = (
        df.groupby("tipo", as_index=False)
        .size()
        .rename(columns={"size": "registros"})
        .sort_values("registros", ascending=False)
    )
    status_df = (
        df.groupby("status", as_index=False)
        .size()
        .rename(columns={"size": "registros"})
        .sort_values("registros", ascending=False)
    )
    destino_df = (
        df.groupby("destino", as_index=False)["quantidade"]
        .sum()
        .sort_values("quantidade", ascending=False)
    )
    classe_df = (
        df.groupby("classe", as_index=False)["quantidade"]
        .sum()
        .sort_values("quantidade", ascending=False)
    )

    total_tipo_kg = float(tipo_volume_df["quantidade"].sum())
    if total_tipo_kg > 0:
        tipo_volume_df["percentual"] = (tipo_volume_df["quantidade"] / total_tipo_kg) * 100
    else:
        tipo_volume_df["percentual"] = 0.0
    total_status = int(status_df["registros"].sum())
    if total_status > 0:
        status_df["percentual"] = (status_df["registros"] / total_status) * 100
    else:
        status_df["percentual"] = 0.0
    total_destino_kg = float(destino_df["quantidade"].sum())
    if total_destino_kg > 0:
        destino_df["percentual"] = (destino_df["quantidade"] / total_destino_kg) * 100
    else:
        destino_df["percentual"] = 0.0
    total_classe_kg = float(classe_df["quantidade"].sum())
    if total_classe_kg > 0:
        classe_df["percentual"] = (classe_df["quantidade"] / total_classe_kg) * 100
    else:
        classe_df["percentual"] = 0.0

    paleta_tipos = [
        "#0ea5e9",
        "#22c55e",
        "#0284c7",
        "#16a34a",
        "#06b6d4",
        "#15803d",
        "#38bdf8",
        "#4ade80",
        "#0369a1",
        "#166534",
    ]
    mapa_cores_tipos = {
        tipo: paleta_tipos[idx % len(paleta_tipos)]
        for idx, tipo in enumerate(tipo_volume_df["tipo"].tolist())
    }
    mapa_cores_status = {
        "Destinado": "#22c55e",
        "Em transporte": "#0ea5e9",
        "Aguardando coleta": "#f59e0b",
        "Nao conformidade": "#ef4444",
    }
    paleta_destino = ["#16a34a", "#0ea5e9", "#14b8a6", "#f59e0b", "#3b82f6", "#f97316"]
    mapa_cores_destino = {
        destino: paleta_destino[idx % len(paleta_destino)]
        for idx, destino in enumerate(destino_df["destino"].tolist())
    }
    paleta_classes = ["#06b6d4", "#22c55e", "#a855f7"]
    mapa_cores_classes = {
        classe: paleta_classes[idx % len(paleta_classes)]
        for idx, classe in enumerate(classe_df["classe"].tolist())
    }

    template_plotly = "plotly_dark" if tema == "dark" else "plotly_white"

    st.markdown(
        """
        <style>
            .dashboard-legenda {
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 6px;
                margin-top: 8px;
            }
            .dashboard-legenda-item {
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 7px 9px;
                border-radius: 8px;
                background: rgba(14, 165, 233, 0.08);
                line-height: 1.2;
            }
            @media (max-width: 900px) {
                .dashboard-legenda {
                    grid-template-columns: 1fr;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    linha1_col1, linha1_col2 = st.columns(2)

    with linha1_col1:
        fig_tipos = px.pie(
            tipo_volume_df,
            names="tipo",
            values="quantidade",
            color="tipo",
            color_discrete_map=mapa_cores_tipos,
            hole=0.5,
            title="Percentual de Volume por Tipo",
        )
        fig_tipos.update_traces(
            textposition="inside",
            texttemplate="%{percent:.1%}",
            hovertemplate="%{label}<br>%{value:.1f} kg<br>%{percent:.1%}<extra></extra>",
        )
        fig_tipos.update_layout(
            template=template_plotly,
            legend_title_text="Tipo de residuo",
            height=460,
            margin=dict(l=0, r=0, t=48, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            annotations=[
                dict(
                    text=f"<b>{formatar_numero_br(total_tipo_kg, 0)} kg</b><br>Total",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=16),
                )
            ],
        )
        st.plotly_chart(fig_tipos, width="stretch")

    with linha1_col2:
        fig_status = px.pie(
            status_df,
            names="status",
            values="registros",
            color="status",
            color_discrete_map=mapa_cores_status,
            hole=0.5,
            title="Percentual de Registros por Status",
        )
        fig_status.update_traces(
            textposition="inside",
            texttemplate="%{percent:.1%}",
            hovertemplate="%{label}<br>%{value:.0f} registros<br>%{percent:.1%}<extra></extra>",
        )
        fig_status.update_layout(
            template=template_plotly,
            legend_title_text="Status",
            height=460,
            margin=dict(l=0, r=0, t=48, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_status, width="stretch")

    linha2_col1, linha2_col2 = st.columns(2)

    with linha2_col1:
        destino_plot_df = destino_df.sort_values("percentual", ascending=True).copy()
        destino_plot_df["rotulo"] = destino_plot_df.apply(
            lambda linha: f"{linha['percentual']:.1f}% ({linha['quantidade']:.1f} kg)",
            axis=1,
        )
        fig_destino = px.bar(
            destino_plot_df,
            x="percentual",
            y="destino",
            orientation="h",
            color="destino",
            color_discrete_map=mapa_cores_destino,
            title="Destinacao (% do Volume Total)",
        )
        fig_destino.update_layout(
            template=template_plotly,
            showlegend=False,
            xaxis_title="% do volume",
            yaxis_title="",
            xaxis_ticksuffix="%",
            height=440,
            margin=dict(l=0, r=0, t=48, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        fig_destino.update_traces(
            text=destino_plot_df["rotulo"],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}<br>%{x:.1f}%<extra></extra>",
        )
        st.plotly_chart(fig_destino, width="stretch")

    with linha2_col2:
        classe_plot_df = classe_df.sort_values("percentual", ascending=False).copy()
        fig_classes = px.bar(
            classe_plot_df,
            x="classe",
            y="percentual",
            color="classe",
            color_discrete_map=mapa_cores_classes,
            title="Participacao por Classe de Residuo (%)",
            text=classe_plot_df["percentual"].map(lambda v: f"{v:.1f}%"),
        )
        fig_classes.update_layout(
            template=template_plotly,
            showlegend=False,
            xaxis_title="Classe",
            yaxis_title="Percentual",
            yaxis_ticksuffix="%",
            height=440,
            margin=dict(l=0, r=0, t=48, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        fig_classes.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(fig_classes, width="stretch")

    resumo_pct_df = tipo_registros_df.copy()
    total_reg_tipo = float(resumo_pct_df["registros"].sum())
    if total_reg_tipo > 0:
        resumo_pct_df["percentual_registros"] = (resumo_pct_df["registros"] / total_reg_tipo) * 100
    else:
        resumo_pct_df["percentual_registros"] = 0.0
    resumo_pct_df = resumo_pct_df.rename(
        columns={
            "tipo": "Tipo de residuo",
            "registros": "Registros",
            "percentual_registros": "Participacao (%)",
        }
    )
    resumo_pct_df["Participacao (%)"] = resumo_pct_df["Participacao (%)"].map(lambda valor: f"{valor:.1f}%")
    st.markdown("#### Resumo Percentual por Tipo (Registros)")
    st.dataframe(resumo_pct_df, width="stretch", hide_index=True)

    linhas_legenda = []
    for _, linha in tipo_volume_df.iterrows():
        tipo_nome = str(linha["tipo"])
        cor = mapa_cores_tipos[tipo_nome]
        percentual = float(linha["percentual"])
        volume = float(linha["quantidade"])
        linhas_legenda.append(
            (
                "<div class='dashboard-legenda-item'>"
                f"<span style='display:inline-block;width:12px;height:12px;border-radius:999px;background:{cor};'></span>"
                f"<span style='font-size:0.9rem'>{tipo_nome}: <b>{percentual:.1f}%</b> ({volume:.1f} kg)</span>"
                "</div>"
            )
        )
    st.markdown(
        "<div class='dashboard-legenda'>"
        + "".join(linhas_legenda)
        + "</div>",
        unsafe_allow_html=True,
    )


def exibir_relatorio_prad(df_residuos: pd.DataFrame) -> None:
    st.subheader("Relatorio de Recuperacao de Area Degradada (PRAD)")
    st.caption("Diagnostico, metas, cronograma e plano de acao para recuperacao ambiental.")

    total_kg = float(df_residuos["quantidade"].sum()) if not df_residuos.empty else 0.0
    solo_contaminado_kg = (
        float(
            df_residuos[df_residuos["tipo"].str.lower().str.contains("solo contaminado", na=False)][
                "quantidade"
            ].sum()
        )
        if not df_residuos.empty
        else 0.0
    )
    nao_conformes = int((df_residuos["status"] == "Nao conformidade").sum()) if not df_residuos.empty else 0
    taxa_nao_conforme = (nao_conformes / len(df_residuos) * 100) if len(df_residuos) > 0 else 0.0
    kg_valorizado = (
        float(df_residuos[df_residuos["destino"].isin(DESTINOS_VALORIZACAO)]["quantidade"].sum())
        if not df_residuos.empty
        else 0.0
    )
    taxa_valorizacao = (kg_valorizado / total_kg * 100) if total_kg > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Area em recuperacao", "3,8 ha", RELATORIO_RECUPERACAO["area"])
    k2.metric("Solo contaminado monitorado", f"{formatar_numero_br(solo_contaminado_kg, 1)} kg")
    k3.metric("Nao conformidades", f"{nao_conformes}", f"{formatar_numero_br(taxa_nao_conforme, 1)}%")
    k4.metric("Valorizacao de residuos", f"{formatar_numero_br(taxa_valorizacao, 1)}%")
    st.caption(
        f"Local de referencia: {RELATORIO_RECUPERACAO['municipio']} | Data base: {RELATORIO_RECUPERACAO['referencia']}"
    )

    d1, d2 = st.columns(2)
    with d1:
        st.markdown("**Diagnostico tecnico**")
        for item in RELATORIO_RECUPERACAO["diagnostico"]:
            st.write(f"- {item}")
    with d2:
        st.markdown("**Objetivos e metas**")
        for item in RELATORIO_RECUPERACAO["metas"]:
            st.write(f"- {item}")

    st.markdown("**Cronograma de recuperacao**")
    cronograma_df = pd.DataFrame(RELATORIO_RECUPERACAO["cronograma"])
    cronograma_df = cronograma_df.rename(
        columns={
            "fase": "Fase",
            "periodo": "Periodo",
            "escopo": "Escopo",
            "entregavel": "Entregavel",
        }
    )
    st.dataframe(cronograma_df, width="stretch", hide_index=True)

    st.markdown("**Plano de acao**")
    plano_df = pd.DataFrame(RELATORIO_RECUPERACAO["acoes"])
    plano_df = plano_df.rename(
        columns={
            "acao": "Acao",
            "responsavel": "Responsavel",
            "prazo": "Prazo",
            "prioridade": "Prioridade",
            "status": "Status",
        }
    )
    st.dataframe(plano_df, width="stretch", hide_index=True)

    st.markdown("**Plano de monitoramento**")
    for item in RELATORIO_RECUPERACAO["monitoramento"]:
        st.write(f"- {item}")

    st.markdown("---")
    st.markdown("### Gerador do Relatorio PRAD")
    st.caption("Preencha os campos para gerar e baixar o relatorio PRAD atualizado.")

    i1, i2, i3 = st.columns(3)
    empresa = i1.text_input("Empresa", value=RELATORIO_PRAD["empresa"])
    empreendimento = i2.text_input("Empreendimento", value=RELATORIO_PRAD["empreendimento"])
    localizacao = i3.text_input("Localizacao", value=RELATORIO_PRAD["localizacao"])

    i4, i5, i6 = st.columns(3)
    responsavel = i4.text_input("Responsavel tecnico", value=RELATORIO_PRAD["responsavel"])
    data_vistoria = i5.date_input("Data da vistoria", value=date.today())
    prazo_meses = int(
        i6.number_input(
            "Prazo de execucao (meses)",
            min_value=1,
            max_value=120,
            value=int(RELATORIO_PRAD["prazo_meses"]),
            step=1,
        )
    )

    c1, c2, c3, c4 = st.columns(4)
    area_total_ha = float(
        c1.number_input(
            "Area total degradada (ha)",
            min_value=0.0,
            value=float(RELATORIO_PRAD["area_total_ha"]),
            step=0.1,
        )
    )
    area_recuperacao_ha = float(
        c2.number_input(
            "Area em recuperacao (ha)",
            min_value=0.0,
            value=float(RELATORIO_PRAD["area_recuperacao_ha"]),
            step=0.1,
        )
    )
    cobertura_vegetal_pct = float(
        c3.number_input(
            "Cobertura vegetal atual (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(RELATORIO_PRAD["cobertura_vegetal_pct"]),
            step=0.1,
        )
    )
    meta_sobrevivencia_pct = float(
        c4.number_input(
            "Meta de sobrevivencia (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(RELATORIO_PRAD["meta_sobrevivencia_pct"]),
            step=0.1,
        )
    )

    if area_total_ha > 0 and area_recuperacao_ha > area_total_ha:
        st.warning("A area em recuperacao esta maior que a area total degradada. Revise os valores.")

    percentual_recuperacao = (area_recuperacao_ha / area_total_ha * 100) if area_total_ha > 0 else 0.0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Area total degradada", f"{formatar_numero_br(area_total_ha, 1)} ha")
    m2.metric("Area em recuperacao", f"{formatar_numero_br(area_recuperacao_ha, 1)} ha")
    m3.metric("Recuperacao atual", f"{formatar_numero_br(percentual_recuperacao, 1)}%")
    m4.metric("Cobertura vegetal", f"{formatar_numero_br(cobertura_vegetal_pct, 1)}%")

    d1, d2 = st.columns(2)
    diagnostico_texto = d1.text_area(
        "Diagnostico tecnico",
        value="\n".join(f"- {item}" for item in RELATORIO_PRAD["diagnostico"]),
        height=160,
    )
    metas_texto = d2.text_area(
        "Objetivos e metas",
        value="\n".join(f"- {item}" for item in RELATORIO_PRAD["metas"]),
        height=160,
    )

    st.markdown("**Plano de acao**")
    if "prad_acoes_df" not in st.session_state:
        st.session_state.prad_acoes_df = pd.DataFrame(
            RELATORIO_PRAD["acoes"],
            columns=["Acao", "Responsavel", "Prioridade", "Status"],
        )

    acoes_df = st.data_editor(
        st.session_state.prad_acoes_df,
        width="stretch",
        hide_index=True,
        num_rows="dynamic",
        key="prad_acoes_editor",
    )
    st.session_state.prad_acoes_df = acoes_df

    observacoes = st.text_area(
        "Observacoes tecnicas complementares",
        value="Incluir evidencias fotograficas, ART e cronograma executivo detalhado na versao final.",
        height=100,
    )

    diagnostico_itens = texto_para_itens(diagnostico_texto, RELATORIO_PRAD["diagnostico"])
    metas_itens = texto_para_itens(metas_texto, RELATORIO_PRAD["metas"])
    relatorio_texto = gerar_relatorio_prad_texto(
        empresa=empresa,
        empreendimento=empreendimento,
        localizacao=localizacao,
        responsavel=responsavel,
        data_vistoria=data_vistoria,
        area_total_ha=area_total_ha,
        area_recuperacao_ha=area_recuperacao_ha,
        cobertura_vegetal_pct=cobertura_vegetal_pct,
        meta_sobrevivencia_pct=meta_sobrevivencia_pct,
        prazo_meses=prazo_meses,
        diagnostico_itens=diagnostico_itens,
        metas_itens=metas_itens,
        observacoes=observacoes,
        acoes_df=acoes_df,
        df_residuos=df_residuos,
    )

    st.markdown("**Previa do relatorio gerado**")
    st.text_area("Conteudo PRAD", value=relatorio_texto, height=420, disabled=True)

    nome_base = f"PRAD_{slug_nome_arquivo(empreendimento or empresa)}_{date.today().isoformat()}"
    b1, b2 = st.columns(2)
    b1.download_button(
        "Baixar relatorio (.md)",
        data=relatorio_texto.encode("utf-8"),
        file_name=f"{nome_base}.md",
        mime="text/markdown",
        width="stretch",
    )
    b2.download_button(
        "Baixar relatorio (.txt)",
        data=relatorio_texto.encode("utf-8"),
        file_name=f"{nome_base}.txt",
        mime="text/plain",
        width="stretch",
    )


def main() -> None:
    st.set_page_config(page_title="Gestao de Residuos", page_icon="♻️", layout="wide")

    if "tema" not in st.session_state:
        st.session_state.tema = "light"
    if "registros" not in st.session_state:
        st.session_state.registros = carregar_registros()
    if "editando_id" not in st.session_state:
        st.session_state.editando_id = None
    if "flash" not in st.session_state:
        st.session_state.flash = ""

    aplicar_tema_css(st.session_state.tema)

    topo1, topo2 = st.columns([0.82, 0.18])
    with topo1:
        st.markdown("`Aplicativo Operacional`")
        st.title("Gestao de Residuos Industriais")
        st.caption("Baseado na apresentacao de Gestao Ambiental da Bracell.")
    with topo2:
        t1, t2 = st.columns(2)
        if t1.button("☀", width="stretch", help="Tema claro"):
            st.session_state.tema = "light"
            st.rerun()
        if t2.button("🌙", width="stretch", help="Tema escuro"):
            st.session_state.tema = "dark"
            st.rerun()

    hero1, hero2 = st.columns([0.63, 0.37])
    with hero1:
        st.markdown(
            """
            <div class="hero-card">
                <h3>Visao Estrategica</h3>
                <p>
                    Plataforma para registrar, acompanhar e analisar a gestao de residuos com base
                    nos indicadores e nas praticas ambientais da Bracell.
                </p>
                <div class="hero-badges">
                    <span>ISO 14001</span>
                    <span>PNRS 12.305/2010</span>
                    <span>Rastreabilidade MTR/CDF</span>
                    <span>Meta 2030: -90% aterro</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hero2:
        if HERO_IMAGE_FILE.exists():
            st.image(str(HERO_IMAGE_FILE), caption="Foto de referencia da operacao Bracell", width="stretch")
        else:
            st.warning("Imagem da Bracell nao encontrada em assets/images/image1.png.")

    if st.session_state.flash:
        st.success(st.session_state.flash)
        st.session_state.flash = ""

    abas = st.tabs(["Dashboard", "Residuos", "Tratamento", "Planos de Acao", "Relatorio PRAD", "Galeria"])

    with abas[1]:
        st.subheader("Registro de novos residuos")

        editando = obter_registro_por_id(st.session_state.registros, st.session_state.editando_id)
        padrao_data = date.today()
        padrao_tipo = TIPOS_RESIDUO[0]
        padrao_classe = CLASSES_RESIDUO[0]
        padrao_origem = ""
        padrao_quantidade = 0.0
        padrao_destino = DESTINACOES[0]
        padrao_status = STATUS_REGISTRO[0]

        if editando:
            try:
                padrao_data = date.fromisoformat(str(editando.get("data", date.today().isoformat())))
            except ValueError:
                padrao_data = date.today()
            padrao_tipo = editando.get("tipo", padrao_tipo)
            padrao_classe = editando.get("classe", padrao_classe)
            padrao_origem = editando.get("origem", "")
            padrao_quantidade = float(editando.get("quantidade", 0.0))
            padrao_destino = editando.get("destino", padrao_destino)
            padrao_status = editando.get("status", padrao_status)
            st.info("Modo edicao ativo. Atualize os campos e clique em salvar.")

        with st.form("form_residuos", clear_on_submit=False):
            f1, f2, f3 = st.columns(3)
            data_registro = f1.date_input("Data", value=padrao_data)
            tipo = f2.selectbox(
                "Tipo de residuo",
                TIPOS_RESIDUO,
                index=TIPOS_RESIDUO.index(padrao_tipo) if padrao_tipo in TIPOS_RESIDUO else 0,
            )
            classe = f3.selectbox(
                "Classe",
                CLASSES_RESIDUO,
                index=CLASSES_RESIDUO.index(padrao_classe) if padrao_classe in CLASSES_RESIDUO else 0,
            )

            f4, f5, f6 = st.columns(3)
            origem = f4.text_input("Origem / Setor", value=padrao_origem)
            quantidade = f5.number_input("Quantidade (kg)", min_value=0.0, value=padrao_quantidade, step=0.1)
            destino = f6.selectbox(
                "Destinacao",
                DESTINACOES,
                index=DESTINACOES.index(padrao_destino) if padrao_destino in DESTINACOES else 0,
            )

            status = st.selectbox(
                "Status",
                STATUS_REGISTRO,
                index=STATUS_REGISTRO.index(padrao_status) if padrao_status in STATUS_REGISTRO else 0,
            )

            salvar = st.form_submit_button("Salvar registro", type="primary", width="stretch")

        if salvar:
            if not origem.strip():
                st.error("Preencha o campo de origem/setor antes de salvar.")
            else:
                novo_registro = {
                    "id": editando["id"] if editando else str(uuid.uuid4()),
                    "data": data_registro.isoformat(),
                    "tipo": tipo,
                    "classe": classe,
                    "origem": origem.strip(),
                    "quantidade": float(quantidade),
                    "destino": destino,
                    "status": status,
                }

                if editando:
                    atualizados = []
                    for registro in st.session_state.registros:
                        if registro.get("id") == editando["id"]:
                            atualizados.append(novo_registro)
                        else:
                            atualizados.append(registro)
                    st.session_state.registros = atualizados
                    st.session_state.editando_id = None
                    st.session_state.flash = "Registro atualizado com sucesso."
                else:
                    st.session_state.registros.append(novo_registro)
                    st.session_state.flash = "Registro salvo com sucesso."

                ok, erro = salvar_registros(st.session_state.registros)
                if not ok:
                    st.error(f"Registro salvo na sessao, mas nao foi possivel gravar em arquivo: {erro}")
                st.rerun()

        ac1, ac2 = st.columns([0.2, 0.8])
        if ac1.button("Cancelar edicao", width="stretch", disabled=st.session_state.editando_id is None):
            st.session_state.editando_id = None
            st.rerun()

        st.markdown("---")
        st.subheader("Registros cadastrados")

        df = registros_para_df(st.session_state.registros)

        p1, p2 = st.columns(2)
        termo_busca = p1.text_input("Buscar por tipo, origem ou destinacao")
        filtro_status = p2.selectbox("Filtrar por status", ["Todos"] + STATUS_REGISTRO)

        if termo_busca.strip():
            termo = termo_busca.strip().lower()
            mascara = (
                df["tipo"].str.lower().str.contains(termo, na=False)
                | df["origem"].str.lower().str.contains(termo, na=False)
                | df["destino"].str.lower().str.contains(termo, na=False)
            )
            df = df[mascara]

        if filtro_status != "Todos":
            df = df[df["status"] == filtro_status]

        if df.empty:
            st.warning("Nenhum registro encontrado para os filtros aplicados.")
        else:
            tabela = df.copy()
            tabela["data"] = tabela["data"].apply(formatar_data_br)
            st.dataframe(
                tabela[["data", "tipo", "classe", "origem", "quantidade", "destino", "status"]],
                width="stretch",
                hide_index=True,
            )

            registros_opcoes = df["id"].tolist()
            selecionado = st.selectbox(
                "Selecionar registro para editar ou excluir",
                registros_opcoes,
                format_func=lambda rid: (
                    f"{formatar_data_br(df.loc[df['id'] == rid, 'data'].iloc[0])} | "
                    f"{df.loc[df['id'] == rid, 'tipo'].iloc[0]} | "
                    f"{df.loc[df['id'] == rid, 'origem'].iloc[0]}"
                ),
            )

            b1, b2 = st.columns(2)
            if b1.button("Editar selecionado", width="stretch"):
                st.session_state.editando_id = selecionado
                st.rerun()

            if b2.button("Excluir selecionado", width="stretch"):
                st.session_state.registros = [
                    item for item in st.session_state.registros if item.get("id") != selecionado
                ]
                ok, erro = salvar_registros(st.session_state.registros)
                if ok:
                    st.session_state.flash = "Registro excluido com sucesso."
                    st.session_state.editando_id = None
                    st.rerun()
                else:
                    st.error(f"Falha ao excluir em arquivo: {erro}")

    with abas[0]:
        exibir_dashboard(registros_para_df(st.session_state.registros), st.session_state.tema)

    with abas[2]:
        exibir_tratamento()

    with abas[3]:
        exibir_planos_acao()

    with abas[4]:
        exibir_relatorio_prad(registros_para_df(st.session_state.registros))

    with abas[5]:
        exibir_galeria()


if __name__ == "__main__":
    main()
