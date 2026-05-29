from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor


OUTPUT_PATH = Path("docs/explicacao_projeto.docx")


def set_run_font(run, size=None, bold=None, color=None):
    run.font.name = "Arial"
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


def configure_styles(document):
    styles = document.styles

    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.15

    title = styles["Title"]
    title.font.name = "Arial"
    title.font.size = Pt(24)
    title.font.bold = True
    title.font.color.rgb = RGBColor(0, 0, 0)
    title.paragraph_format.space_after = Pt(10)

    for style_name, size, before, after in [
        ("Heading 1", 16, 18, 8),
        ("Heading 2", 14, 14, 6),
        ("Heading 3", 12, 10, 4),
    ]:
        style = styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)


def add_title(document):
    title = document.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.add_run("Pipeline de Machine Learning para Classificar o Estágio Evolutivo de Pokémon")

    subtitle = document.add_paragraph()
    run = subtitle.add_run("Documento de explicação do projeto avaliativo")
    set_run_font(run, size=11, color="555555")


def add_bullets(document, items):
    for item in items:
        document.add_paragraph(item, style="List Bullet")


def add_numbered(document, items):
    for item in items:
        document.add_paragraph(item, style="List Number")


def add_table(document, headers, rows):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False

    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        cell = header_cells[index]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(header)
        set_run_font(run, size=10, bold=True)

    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cell = cells[index]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if index == 0 or len(str(value)) > 18 else WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(str(value))
            set_run_font(run, size=10)

    document.add_paragraph()
    return table


def add_code(document, text):
    paragraph = document.add_paragraph()
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(10)


def build_document():
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    configure_styles(document)
    add_title(document)

    document.add_heading("1. Resumo do Projeto", level=1)
    document.add_paragraph(
        "Este projeto constrói um pipeline completo de Machine Learning para classificar o estágio evolutivo de Pokémon usando dados públicos da PokeAPI. O problema foi tratado como uma tarefa de classificação multiclasse, com quatro possíveis classes: inicial, intermediário, final e sem evolução."
    )
    document.add_paragraph(
        "O trabalho segue as etapas solicitadas na atividade avaliativa: coleta de dados, análise exploratória, pré-processamento, modelagem, ajuste de hiperparâmetros, avaliação dos modelos e análise crítica dos resultados."
    )

    document.add_heading("2. Objetivo", level=1)
    document.add_paragraph(
        "Treinar modelos capazes de prever o estágio evolutivo de um Pokémon com base em características numéricas e categóricas, como atributos de batalha, tipo, geração, altura, peso, experiência base e taxa de captura."
    )

    document.add_heading("3. Fonte dos Dados", level=1)
    document.add_paragraph("Os dados foram obtidos por meio da PokeAPI, uma API pública sobre o universo Pokémon.")
    add_bullets(
        document,
        [
            "https://pokeapi.co/api/v2/pokemon/{id}",
            "https://pokeapi.co/api/v2/pokemon-species/{id}",
            "https://pokeapi.co/api/v2/evolution-chain/{id}",
        ],
    )
    document.add_paragraph(
        "Foram coletados os 386 primeiros Pokémon, correspondentes às três primeiras gerações. O script de coleta cria cache local das respostas da API, evitando chamadas repetidas e permitindo retomar a coleta caso ocorra algum erro de conexão."
    )

    document.add_heading("4. Variáveis Utilizadas", level=1)
    document.add_heading("Variáveis numéricas", level=2)
    add_bullets(
        document,
        [
            "height, weight e base_experience",
            "hp, attack, defense, special_attack, special_defense e speed",
            "capture_rate",
        ],
    )
    document.add_heading("Variáveis categóricas", level=2)
    add_bullets(
        document,
        [
            "type_1, type_2, generation, color, habitat e shape",
            "is_baby, is_legendary e is_mythical",
        ],
    )
    document.add_heading("Variável alvo", level=2)
    document.add_paragraph(
        "A variável alvo é evolution_stage, criada a partir da cadeia evolutiva de cada Pokémon."
    )
    add_bullets(
        document,
        [
            "inicial: primeiro estágio de uma cadeia evolutiva.",
            "intermediario: estágio entre o inicial e o final.",
            "final: último estágio da cadeia evolutiva.",
            "sem_evolucao: Pokémon que não possui evolução.",
        ],
    )

    document.add_heading("5. Análise Exploratória dos Dados", level=1)
    document.add_paragraph("O dataset final possui 386 linhas.")
    add_table(
        document,
        ["Classe", "Quantidade", "Percentual"],
        [
            ["final", "134", "34,7%"],
            ["inicial", "143", "37,0%"],
            ["intermediario", "57", "14,8%"],
            ["sem_evolucao", "52", "13,5%"],
        ],
    )
    add_table(
        document,
        ["Classe", "Altura média", "Peso médio", "Experiência base", "Taxa de captura"],
        [
            ["final", "16,20", "793,04", "188,67", "60,57"],
            ["inicial", "7,16", "206,50", "63,71", "168,45"],
            ["intermediario", "10,47", "388,30", "140,19", "89,88"],
            ["sem_evolucao", "16,06", "983,02", "201,71", "61,52"],
        ],
    )
    document.add_paragraph(
        "A análise mostra um padrão coerente: Pokémon iniciais tendem a ter menor experiência base, menor peso e maior taxa de captura. Pokémon finais e sem evolução tendem a apresentar atributos mais altos, o que pode ajudar o modelo a diferenciar as classes."
    )

    document.add_heading("6. Pré-processamento", level=1)
    document.add_paragraph(
        "O pré-processamento foi feito com ColumnTransformer e Pipeline, seguindo boas práticas do scikit-learn."
    )
    add_bullets(
        document,
        [
            "SimpleImputer com mediana para variáveis numéricas.",
            "StandardScaler para normalização das variáveis numéricas.",
            "SimpleImputer com valor mais frequente para variáveis categóricas.",
            "OneHotEncoder para transformar categorias em variáveis numéricas.",
        ],
    )
    document.add_paragraph(
        "Esse fluxo evita vazamento de dados, pois as transformações são ajustadas apenas no conjunto de treino durante a validação cruzada."
    )

    document.add_heading("7. Modelagem", level=1)
    document.add_paragraph("Foram comparados dois algoritmos:")
    add_bullets(document, ["LogisticRegression", "RandomForestClassifier"])
    document.add_paragraph(
        "O ajuste de hiperparâmetros foi feito com GridSearchCV, utilizando f1_macro como métrica principal. Essa métrica é adequada porque o problema é multiclasse e possui certo desbalanceamento entre as classes."
    )

    document.add_heading("8. Resultados", level=1)
    add_table(
        document,
        ["Modelo", "f1_macro GridSearchCV", "Acurácia no teste", "Melhores hiperparâmetros"],
        [
            ["LogisticRegression", "0,7073", "0,6923", "C=10.0; solver=lbfgs"],
            [
                "RandomForestClassifier",
                "0,7279",
                "0,7821",
                "max_depth=None; min_samples_leaf=2; n_estimators=100",
            ],
        ],
    )
    document.add_paragraph(
        "O melhor modelo geral foi o RandomForestClassifier, pois apresentou maior f1_macro na validação cruzada e maior acurácia no conjunto de teste."
    )
    add_table(
        document,
        ["Classe", "Precision", "Recall", "F1-score"],
        [
            ["final", "0,68", "0,93", "0,78"],
            ["inicial", "0,93", "0,97", "0,95"],
            ["intermediario", "0,67", "0,33", "0,44"],
            ["sem_evolucao", "0,80", "0,40", "0,53"],
        ],
    )

    document.add_heading("9. Análise Crítica", level=1)
    document.add_paragraph(
        "O modelo teve desempenho muito bom para identificar Pokémon iniciais, provavelmente porque essa classe apresenta características bem marcantes: menor experiência base, menores atributos médios e maior taxa de captura."
    )
    document.add_paragraph(
        "As classes intermediário e sem evolução foram mais difíceis. Isso acontece porque há menos exemplos dessas classes, alguns Pokémon sem evolução são fortes como Pokémon finais, algumas linhas evolutivas possuem ramificações e evoluções adicionadas em gerações posteriores podem alterar a posição evolutiva de Pokémon antigos."
    )

    document.add_heading("10. Conclusão", level=1)
    document.add_paragraph(
        "O projeto cumpriu o objetivo de construir um pipeline completo de Machine Learning, incluindo coleta de dados, análise exploratória, pré-processamento, modelagem, ajuste de hiperparâmetros e avaliação."
    )
    document.add_paragraph(
        "Entre os modelos testados, o RandomForestClassifier apresentou o melhor desempenho geral, com acurácia de 0,7821 no conjunto de teste e f1_macro de 0,7279 na validação cruzada. Os resultados indicam que experiência base, taxa de captura, stats, altura e peso são úteis para estimar o estágio evolutivo de um Pokémon."
    )

    document.add_heading("11. Como Executar", level=1)
    add_numbered(
        document,
        [
            "Instalar dependências.",
            "Coletar dados da PokeAPI.",
            "Gerar a análise exploratória.",
            "Treinar e avaliar os modelos.",
        ],
    )
    add_code(document, "pip install -r requirements.txt")
    add_code(document, "python collect_pokemon_data.py --limit 386")
    add_code(document, "python eda_pokemon_dataset.py")
    add_code(document, "python train_pokemon_model.py")

    document.add_heading("12. Arquivos Gerados", level=1)
    add_bullets(
        document,
        [
            "data/pokemon_evolution_dataset.csv",
            "outputs/eda_summary.txt",
            "outputs/model_results.txt",
            "outputs/confusion_matrix_LogisticRegression.csv",
            "outputs/confusion_matrix_RandomForestClassifier.csv",
            "outputs/best_pokemon_evolution_model.joblib",
        ],
    )

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    document.save(OUTPUT_PATH)
    print(f"Documento salvo em: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_document()
