"""
Texts of the documentation site (scripts/build_docs.py), one dict per language with the same
keys. HTML is allowed in the values.
"""
REPO = "https://github.com/marcellobenigno/dominant-overlap-join"
PLUGINS_PAGE = "https://plugins.qgis.org/plugins/dominant_overlap_join/"
AUTHOR_LINKS = (("GitHub", "https://github.com/marcellobenigno"),
                ("LinkedIn", "https://linkedin.com/in/marcellobenigno"),
                ("E-mail", "mailto:marcello@ifpb.edu.br"))

PYTHON_CODE = {
    "en": '''import processing

result = processing.run("dominant_overlap:join", {
    "INPUT": "C:/data/city.gpkg|layername=parcels",    # features copied to the output
    "OVERLAY": "C:/data/city.gpkg|layername=zoning",   # provides the attribute
    "FIELD": "zone",                                   # overlay field to transfer
    "TIE_TOLERANCE": 0.001,                            # percentage points of the input area
    "FIELD_NAME": "",                                  # empty: same name as the overlay field
    "OUTPUT": "C:/data/parcels_zone.gpkg",
})
print(result["ASSIGNED"], result["TIES"], result["NO_INTERSECTION"], result["NO_GEOMETRY"])''',
    "pt-br": '''import processing

resultado = processing.run("dominant_overlap:join", {
    "INPUT": "C:/dados/cidade.gpkg|layername=lotes",       # feições copiadas para a saída
    "OVERLAY": "C:/dados/cidade.gpkg|layername=zoneamento",  # fornece o atributo
    "FIELD": "zona",                                        # campo a transferir
    "TIE_TOLERANCE": 0.001,                                 # pontos percentuais da área
    "FIELD_NAME": "",                                       # vazio: mesmo nome do campo
    "OUTPUT": "C:/dados/lotes_zona.gpkg",
})
print(resultado["ASSIGNED"], resultado["TIES"], resultado["NO_INTERSECTION"],
      resultado["NO_GEOMETRY"])''',
}

LOG = {   # real output of the algorithm on the synthetic data of the figures
    "en": """Area measurement: ellipsoidal areas on EPSG:7019 — ellipsoid of the project.
Validating geometries…
Indexing the overlay layer…
Measuring intersections…

Summary: 336 assigned, 0 tie(s), 18 without intersection, 0 without geometry.
1 assigned feature(s) are covered less than 50 % by the winner (smallest coverage: 47.14 %). \
The largest intersection wins even when it is small: check the 'dom_pct' field.""",
    "pt-br": """Medição de área: áreas elipsoidais em EPSG:7019 — elipsoide do projeto.
Validando geometrias…
Indexando a camada de sobreposição…
Medindo interseções…

Resumo: 336 atribuída(s), 0 empate(s), 18 sem interseção, 0 sem geometria.
1 feição(ões) atribuída(s) têm menos de 50 % de cobertura pelo vencedor (menor cobertura: \
47.14 %). A maior interseção vence mesmo quando é pequena: confira o campo 'dom_pct'.""",
}

STATUS_COLORS = {"atribuido": "#4daf4a", "empate": "#ff7f00", "sem_intersecao": "#bdbdbd",
                 "sem_geometria": "#e41a1c"}

TEXTS = {
    "en": {
        "title": "Dominant Overlap Join — QGIS plugin",
        "description": "QGIS plugin that gives each polygon the attribute of the overlay polygon "
                       "that covers the largest part of it, with coverage percentage, tie "
                       "detection, ellipsoidal areas and geometry validation.",
        "copy": "Copy", "menu": "Menu",
        "nav": ["Overview", "Install", "Quick start", "The rule", "Output", "Areas & CRS",
                "Validation", "Help", "Author"],
        "hero_badges": ["QGIS 3.28+ · Qt5 and Qt6", "Processing algorithm",
                        "English · Português · Español", "GPL-2.0"],
        "hero_h1": "Dominant Overlap Join",
        "hero_lead": "Which zone does each parcel belong to? Which census tract, watershed or "
                     "municipality covers most of each polygon? The plugin answers in one step: "
                     "it copies your polygons and adds the attribute of the overlay polygon "
                     "with the <b>largest intersection area</b>, the <b>percentage</b> it "
                     "covers and a <b>status</b> that flags ties and polygons left uncovered.",
        "hero_install": "Install the plugin", "hero_github": "Source on GitHub",
        "hero_alt": "Synthetic parcels coloured by the zoning zone that covers most of each "
                    "one; dashed lines are the zone borders and hatched parcels are covered "
                    "less than 60 % by their winning zone.",
        "hero_cap": "Synthetic data in SIRGAS 2000 / UTM 25S, made with the plugin itself.",
        # overview
        "feat_k": "Overview", "feat_h": "The largest share wins — and you see how large it is",
        "feat_intro": "A spatial join that keeps <b>one value per polygon</b>: the one of the "
                      "overlay feature that covers the largest area. Unlike a simple “intersects” "
                      "join it never duplicates features and never picks an arbitrary "
                      "neighbour.",
        "features": [
            ("📐", "t-green", "Correct areas in any CRS",
             "Areas follow the project's measurement settings and are never compared in square "
             "degrees; the overlay is reprojected to the input CRS."),
            ("⚖️", "t-orange", "Ties are ties",
             "Near-equal intersections, within a tolerance you control, give "
             "<code>empate</code> instead of a coin toss. Never exact float equality."),
            ("🛡️", "t-red", "Validates, never repairs",
             "Invalid geometries in either layer stop the run, listing each feature id and "
             "the reason. Your layers are never modified."),
            ("⚡", "t-blue", "Fast and non-blocking",
             "Spatial index and prepared geometries; runs in the background with progress, "
             "cancel, batch mode, models and <code>processing.run</code>."),
        ],
        "warn_h": "No minimum coverage",
        "warn": "The largest intersection wins even when it is small: if the best overlay "
                "polygon covers 15 % of a parcel and the second 10 %, the first wins with "
                "<code>dom_pct = 15</code>. Check <code>dom_pct</code> before trusting a "
                "value — the log tells how many features are covered less than 50 %.",
        "before_alt": "Left: parcels over coloured zoning zones. Right: the same parcels "
                      "coloured by the zone that covers most of each one, with the zone borders "
                      "dashed; parcels on the right edge, outside the zoning, are grey.",
        "before_cap": "Left: input (parcels) over the overlay (zoning). Right: the output, "
                      "coloured by the transferred zone. Hatched: covered less than 60 % by "
                      "the winner. Grey: <code>sem_intersecao</code>.",
        "uses_h": "Typical uses",
        "uses": ["Zoning or land use of each urban parcel",
                 "Census tract, district or municipality of polygons that cross borders",
                 "Watershed, biome or soil class of each farm",
                 "Service area (school, clinic, police unit) of each block"],
        # install
        "inst_k": "Install", "inst_h": "Installation",
        "inst_intro": "Only QGIS is needed: no extra Python library.",
        "inst_steps": [
            ("From the plugin repository",
             "<i>Plugins → Manage and Install Plugins → All</i>, search for "
             "<b>Dominant Overlap Join</b> and click <i>Install Plugin</i>."),
            ("Or from a ZIP file",
             "Download a ZIP from the <a href=\"{repo}/releases\">releases</a> and use "
             "<i>Plugins → Manage and Install Plugins → Install from ZIP</i>."),
            ("Find it",
             "<i>Vector → Dominant Overlap Join</i>, the toolbar button, or the Processing "
             "Toolbox (<code>Ctrl+Alt+T</code>) → <b>Dominant Overlap Join</b>."),
        ],
        "req_h": "Requirements",
        "req": ["QGIS 3.28 or later (tested on 3.34, the current LTR and 3.44), Qt5 or Qt6",
                "Two <b>polygon</b> layers (any format QGIS reads) with a CRS — or both "
                "without one"],
        # quick start
        "qs_k": "Quick start", "qs_h": "Five steps",
        "qs_intro": "The dialog is a standard Processing dialog, so everything you know from "
                    "the other tools applies: selected features only, temporary or file "
                    "output, batch mode.",
        "qs_steps": [
            ("Input layer", "The polygons that will be copied to the output (e.g. parcels). "
                            "Only polygon layers are listed."),
            ("Overlay layer", "The polygons that provide the attribute (e.g. zoning)."),
            ("Field", "The overlay field to transfer. Optionally give the new field another "
                      "name."),
            ("Tie tolerance", "Keep <code>0.001</code> unless you want near-equal shares to "
                              "count as a tie (see <a href=\"#rule\">the rule</a>)."),
            ("Output and Run", "Temporary layer or a file (GeoPackage, shapefile…). The result "
                               "is loaded coloured by status; the <i>Log</i> tab ends with a "
                               "summary."),
        ],
        "dialog_alt": "The algorithm dialog with input layer parcels, overlay layer zoning, "
                      "field zone, tie tolerance 0.001 and a temporary output, next to the "
                      "built-in help.",
        "dialog_cap": "The algorithm dialog, with the built-in help on the right.",
        "log_h": "What the log says",
        # rule
        "rule_k": "The rule", "rule_h": "How the winner is chosen",
        "rule_intro": "For each input polygon of area <i>A</i>, every overlay polygon that "
                      "intersects it gets the area of its intersection. Then:",
        "rule_steps": [
            ("Largest intersection wins",
             "The overlay polygon with the largest intersection gives its value; "
             "<code>dom_pct</code> = 100 × intersection / <i>A</i>."),
            ("Near-equal is a tie",
             "If the two largest differ by no more than the tolerance, the status is "
             "<code>empate</code> and no value is transferred."),
            ("Slivers are not overlaps",
             "Intersections smaller than the tolerance (polygons that only share a border) "
             "are ignored. Nothing left → <code>sem_intersecao</code>."),
        ],
        "cases": [("70 % vs 30 %", "atribuido · 70 %"), ("15 % vs 10 %", "atribuido · 15 %"),
                  ("50 % vs 50 %", "empate"), ("touches only", "sem_intersecao")],
        "cases_aria": "Four examples: a 70/30 split is assigned with 70 %, a 15/10 split is "
                      "assigned with 15 %, a 50/50 split is a tie and a polygon that only "
                      "touches the overlay has no intersection.",
        "tol_h": "The tie tolerance",
        "tol": "It is given in <b>percentage points of the input polygon's area</b>, so it does "
               "not depend on units or polygon size. Two intersections are a tie when their "
               "areas differ by <i>tolerance</i> % of <i>A</i> or less. A fixed 10<sup>−12</sup> "
               "× <i>A</i> is always added, so areas are never compared for exact floating-point "
               "equality, even with tolerance 0. The default, <b>0.001</b>, is 1 part in 100 000 "
               "of the area — 0.1 m² for a 1 ha parcel: it absorbs rounding and the tiny "
               "differences an ellipsoid introduces between halves that are exactly symmetric in "
               "a projected CRS (about 10<sup>−7</sup> of the area for a 100 m parcel in UTM). "
               "Raise it, e.g. to 1, to treat shares within 1 % of each other as a tie.",
        # playground
        "play_h": "Try it",
        "play_intro": "Move the sliders: each one is the share of an input polygon covered by "
                      "one overlay polygon. This runs the same rule as the plugin.",
        "play_overlay": "Overlay", "play_uncovered": "not covered", "play_tol": "Tie tolerance",
        "play_result": "Result", "play_value": "Transferred value", "play_pct": "dom_pct",
        "play_status": "dom_status", "play_presets": "Examples",
        "play_preset_names": ["70 / 30", "15 / 10", "50 / 50", "49.9995 / 50", "No overlap"],
        "play_note_small": "The winner covers less than half of the polygon.",
        "play_note_tie": "The two largest shares are within the tolerance.",
        "play_note_none": "No overlay polygon covers more than the tolerance.",
        "play_note_ok": "A single overlay polygon has the largest share.",
        # output
        "out_k": "Output", "out_h": "The output layer",
        "out_intro": "A new layer with the geometry and all the attributes of the input layer, "
                     "plus three fields. Your layers are never modified.",
        "out_cols": ["Field", "Content"],
        "out_rows": [
            ("<i>transferred value</i>",
             "Named after the overlay field (or as chosen). Same <b>type</b> as the overlay "
             "field. Filled only when the status is <code>atribuido</code>; a NULL in the "
             "winner stays NULL."),
            ("<code>dom_pct</code>",
             "Percentage of the input polygon covered by the winner (0–100). Filled only when "
             "<code>atribuido</code>."),
            ("<code>dom_status</code>", "One of the four codes below."),
        ],
        "status_cols": ["dom_status", "When"],
        "status_rows": {
            "atribuido": "One overlay polygon has the largest intersection.",
            "empate": "Two or more overlay polygons tie for the largest intersection.",
            "sem_intersecao": "No intersection with positive area (no overlap, or only touching).",
            "sem_geometria": "The input feature has no geometry, or an empty one.",
        },
        "status_note": "The codes are fixed (in Portuguese, never translated), so expressions "
                       "such as <code>\"dom_status\" = 'empate'</code> work in any QGIS "
                       "language.",
        "names_h": "Field names",
        "names": "New fields never overwrite input fields: on a clash a suffix is added "
                 "(<code>zone</code> → <code>zone_1</code>), compared case-insensitively. For "
                 "shapefiles, names are cut to 10 characters, made ASCII and compared with the "
                 "input names as the shapefile will truncate them. Every renamed field is "
                 "reported in the log.",
        "py_h": "From Python, models and batch mode",
        "py_intro": "The algorithm id is <code>dominant_overlap:join</code>. It also returns the "
                    "counts of each status.",
        # areas
        "areas_k": "Areas & CRS", "areas_h": "Areas you can trust, in any CRS",
        "areas_intro": "Intersections are computed in the CRS of the input layer (the overlay "
                       "is reprojected with the project's datum transformations). Areas are "
                       "measured with <code>QgsDistanceArea</code> and follow the project's "
                       "measurement settings, like the <code>$area</code> expression:",
        "areas_cols": ["Project ellipsoid", "Input CRS", "Areas"],
        "areas_rows": [
            ("an ellipsoid (e.g. WGS 84, GRS 80)", "any", "ellipsoidal, on that ellipsoid"),
            ("None / Planimetric", "projected (metres, feet)", "planar, in the CRS units"),
            ("None / Planimetric", "geographic (degrees)",
             "ellipsoidal, on the CRS ellipsoid — square degrees are never compared"),
            ("—", "neither layer has a CRS", "planar, same unknown units (warning)"),
        ],
        "areas_note": "QGIS reports the project ellipsoid only when the project has a CRS: a "
                      "project without CRS counts as “None / Planimetric”. The method used is "
                      "written in the log. Only ratios of areas of the same input polygon are "
                      "used, so the choice barely changes results — except for layers in "
                      "degrees, where planar areas would be distorted.",
        "areas_example": "Example: at 60° N, a 2°-tall polygon split at 61° has two halves of "
                         "equal planar area in degrees, but the southern half is 50.8 % of it "
                         "on the ellipsoid. The plugin gives it to the southern zone.",
        "crs_mismatch": "If only one of the layers has a CRS the run is refused: the "
                        "coordinates could not be related. Set it in <i>Layer Properties → "
                        "Source</i>.",
        # validation
        "val_k": "Validation", "val_h": "Validated before anything is written",
        "val_intro": "Both layers are checked feature by feature with GEOS (the same test as "
                     "<i>Check Validity</i>), whatever the Processing setting <i>Invalid "
                     "features filtering</i>: invalid features are never silently skipped.",
        "val_rows": [
            ("Invalid geometry or not a polygon (either layer)",
             "The run stops before creating the output. The message lists, per layer, the "
             "feature ids (<code>$id</code>, the <code>fid</code> in a GeoPackage) and the "
             "reason. Nothing is repaired — use <i>Fix Geometries</i> yourself if appropriate."),
            ("Input feature without geometry or empty", "Copied with "
                                                        "<code>sem_geometria</code>."),
            ("Overlay feature without geometry", "Ignored and counted in the log."),
            ("Multipart features", "Handled as a whole: their parts are added up."),
            ("Line or point layer", "Refused with a clear message."),
        ],
        "val_cols": ["Case", "What happens"],
        "val_example_h": "Example message",
        "val_example": """Invalid geometries found: nothing was written. Fix them (e.g. with
Vector > Geometry Tools > Fix Geometries or Check Validity) and run again.
Input layer 'parcels': 1 feature(s) — feature ids: 2
  • id 2: Self-intersection""",
        # help
        "faq_k": "Help", "faq_h": "Troubleshooting",
        "faq_intro": "Each entry gives the likely cause and what to do.",
        "cause_l": "Cause", "action_l": "What to do",
        "faq": [
            ("“Invalid geometries found: nothing was written”",
             "One or both layers have self-intersections, bad rings or non-polygon "
             "geometries.",
             "Look at the ids in the message (and the full list in the log), run <i>Vector → "
             "Geometry Tools → Check Validity</i>, then fix them — e.g. with <i>Fix "
             "Geometries</i> — into a new layer and run again."),
            ("A parcel got a zone that covers only a small part of it",
             "By design there is no minimum coverage: the largest share wins.",
             "Filter <code>\"dom_pct\" &lt; 50</code> (or your own threshold) and review those "
             "features."),
            ("I expected a tie but got <code>atribuido</code> (or the opposite)",
             "The two shares differ by more (or less) than the tie tolerance. With an "
             "ellipsoid, halves symmetric in a projected CRS differ by about 10<sup>−7</sup> of "
             "the area.",
             "Look at <code>dom_pct</code> and adjust the tolerance (percentage points of the "
             "input area)."),
            ("The new field is called <code>zone_1</code>",
             "The input layer already has a field with that name (case-insensitive), or the "
             "shapefile limit of 10 characters made two names equal.",
             "Choose another name in <i>Name of the new field</i>; the log lists every "
             "renamed field."),
            ("“… has no coordinate reference system (CRS)”",
             "Only one of the two layers has a CRS.",
             "Set the missing CRS in <i>Layer Properties → Source</i>."),
            ("“overlay feature(s) could not be transformed”",
             "Some overlay coordinates are outside the area of use of the input CRS.",
             "Check the CRS of both layers, or reproject the input layer to a CRS that covers "
             "both."),
            ("Two overlay polygons with the same value did not add up",
             "The rule is per feature: each overlay polygon competes on its own.",
             "If you want shares per value, <i>Dissolve</i> the overlay layer by that field "
             "first."),
        ],
        "report_h": "Found a bug?",
        "report": "Open an <a href=\"{repo}/issues\">issue</a> with the text of the <i>Log</i> "
                  "tab, the QGIS version and, if possible, a small GeoPackage with the two "
                  "layers.",
        # author
        "author_k": "About the author", "author_h": "Marcello Benigno",
        "author_bio": [
            "He holds a master's degree in Geodetic Sciences and Geoinformation Technologies "
            "from the Federal University of Pernambuco (UFPE), a specialisation in Web "
            "Programming and a degree in Civil Engineering from the Federal University of "
            "Campina Grande (UFCG).",
            "A lecturer at the Federal Institute of Paraíba (IFPB) for more than 20 years, he "
            "trains professionals in Geoprocessing and develops technological solutions for "
            "the analysis and management of geospatial data.",
            "He has experience developing Geographic Information Systems (GIS) and WebGIS "
            "applications, designing and administering spatial databases, and automating "
            "geoprocessing workflows. He works mainly with open source technologies, "
            "integrating tools such as QGIS, PostgreSQL/PostGIS, GeoServer, Python and "
            "JavaScript."],
        "author_photo": "Photo of Marcello Benigno",
        "other_h": "Other plugins by the author",
        "footer_data": "Figures made with the plugin on synthetic data.",
        "footer_license": "Plugin licensed under GPL-2.0-or-later.",
    },
    "pt-br": {
        "title": "Interseção Dominante (Dominant Overlap Join) — complemento do QGIS",
        "description": "Complemento do QGIS que atribui a cada polígono o atributo do polígono "
                       "de sobreposição que cobre a maior parte dele, com percentual de "
                       "cobertura, detecção de empates, áreas elipsoidais e validação de "
                       "geometrias.",
        "copy": "Copiar", "menu": "Menu",
        "nav": ["Visão geral", "Instalação", "Início rápido", "A regra", "Saída", "Áreas e CRS",
                "Validação", "Ajuda", "Autor"],
        "hero_badges": ["QGIS 3.28+ · Qt5 e Qt6", "Algoritmo de Processamento",
                        "English · Português · Español", "GPL-2.0"],
        "hero_h1": "Interseção Dominante",
        "hero_lead": "Em que zona fica cada lote? Que setor censitário, bacia ou município "
                     "cobre a maior parte de cada polígono? O complemento responde em um passo: "
                     "copia os seus polígonos e acrescenta o atributo do polígono de "
                     "sobreposição com a <b>maior área de interseção</b>, o <b>percentual</b> "
                     "coberto e um <b>status</b> que sinaliza empates e polígonos sem "
                     "cobertura.",
        "hero_install": "Instalar o complemento", "hero_github": "Código no GitHub",
        "hero_alt": "Lotes sintéticos coloridos pela zona do zoneamento que cobre a maior parte "
                    "de cada um; linhas tracejadas são os limites das zonas e lotes hachurados "
                    "têm menos de 60 % de cobertura pela zona vencedora.",
        "hero_cap": "Dados sintéticos em SIRGAS 2000 / UTM 25S, gerados com o próprio "
                    "complemento.",
        "feat_k": "Visão geral", "feat_h": "A maior parte vence — e você vê o quanto ela é grande",
        "feat_intro": "Uma junção espacial que mantém <b>um valor por polígono</b>: o da feição "
                      "de sobreposição que cobre a maior área. Diferente de uma junção simples "
                      "por “intersecta”, ela nunca duplica feições nem escolhe um vizinho "
                      "arbitrário.",
        "features": [
            ("📐", "t-green", "Áreas corretas em qualquer CRS",
             "As áreas seguem as configurações de medição do projeto e nunca são comparadas em "
             "graus quadrados; a sobreposição é reprojetada para o CRS da entrada."),
            ("⚖️", "t-orange", "Empate é empate",
             "Interseções quase iguais, dentro de uma tolerância que você controla, dão "
             "<code>empate</code> em vez de cara ou coroa. Nunca igualdade exata de ponto "
             "flutuante."),
            ("🛡️", "t-red", "Valida, nunca corrige",
             "Geometrias inválidas em qualquer das camadas interrompem a execução, listando o "
             "id de cada feição e o motivo. Suas camadas nunca são modificadas."),
            ("⚡", "t-blue", "Rápido e sem travar",
             "Índice espacial e geometrias preparadas; roda em segundo plano com progresso, "
             "cancelamento, lote, modelos e <code>processing.run</code>."),
        ],
        "warn_h": "Sem cobertura mínima",
        "warn": "A maior interseção vence mesmo quando é pequena: se o melhor polígono de "
                "sobreposição cobre 15 % de um lote e o segundo 10 %, o primeiro vence com "
                "<code>dom_pct = 15</code>. Confira <code>dom_pct</code> antes de confiar em um "
                "valor — o log informa quantas feições têm menos de 50 % de cobertura.",
        "before_alt": "À esquerda: lotes sobre as zonas coloridas do zoneamento. À direita: os "
                      "mesmos lotes coloridos pela zona que cobre a maior parte de cada um, com "
                      "os limites das zonas tracejados; os lotes da borda direita, fora do "
                      "zoneamento, ficam cinza.",
        "before_cap": "À esquerda: entrada (lotes) sobre a sobreposição (zoneamento). À "
                      "direita: a saída, colorida pela zona transferida. Hachurados: menos de "
                      "60 % de cobertura pelo vencedor. Cinza: <code>sem_intersecao</code>.",
        "uses_h": "Usos típicos",
        "uses": ["Zona ou uso do solo de cada lote urbano",
                 "Setor censitário, bairro ou município de polígonos que cruzam limites",
                 "Bacia, bioma ou classe de solo de cada imóvel rural",
                 "Área de atendimento (escola, posto de saúde, unidade policial) de cada "
                 "quadra"],
        "inst_k": "Instalação", "inst_h": "Instalação",
        "inst_intro": "Só é preciso o QGIS: nenhuma biblioteca Python extra.",
        "inst_steps": [
            ("Pelo repositório de complementos",
             "<i>Complementos → Gerenciar e instalar complementos → Tudo</i>, procure "
             "<b>Dominant Overlap Join</b> e clique em <i>Instalar complemento</i>."),
            ("Ou a partir de um ZIP",
             "Baixe um ZIP dos <a href=\"{repo}/releases\">releases</a> e use "
             "<i>Complementos → Gerenciar e instalar complementos → Instalar a partir do "
             "ZIP</i>."),
            ("Onde encontrar",
             "<i>Vetor → Dominant Overlap Join</i>, o botão da barra de ferramentas, ou a "
             "Caixa de Ferramentas de Processamento (<code>Ctrl+Alt+T</code>) → "
             "<b>Dominant Overlap Join</b>."),
        ],
        "req_h": "Requisitos",
        "req": ["QGIS 3.28 ou superior (testado na 3.34, na LTR atual e na 3.44), Qt5 ou Qt6",
                "Duas camadas de <b>polígonos</b> (qualquer formato que o QGIS leia) com CRS — "
                "ou ambas sem"],
        "qs_k": "Início rápido", "qs_h": "Cinco passos",
        "qs_intro": "O diálogo é um diálogo padrão do Processamento, então tudo o que você já "
                    "conhece das outras ferramentas vale aqui: apenas feições selecionadas, "
                    "saída temporária ou em arquivo, processamento em lote.",
        "qs_steps": [
            ("Camada de entrada", "Os polígonos copiados para a saída (ex.: lotes). Só "
                                  "camadas de polígonos aparecem."),
            ("Camada de sobreposição", "Os polígonos que fornecem o atributo (ex.: "
                                       "zoneamento)."),
            ("Campo", "O campo da sobreposição a transferir. Opcionalmente, dê outro nome ao "
                      "campo novo."),
            ("Tolerância de empate", "Mantenha <code>0,001</code>, a menos que queira que "
                                     "partes quase iguais contem como empate (veja <a "
                                     "href=\"#rule\">a regra</a>)."),
            ("Saída e Executar", "Camada temporária ou arquivo (GeoPackage, shapefile…). O "
                                 "resultado é carregado colorido por status; a aba <i>Log</i> "
                                 "termina com um resumo."),
        ],
        "dialog_alt": "O diálogo do algoritmo com camada de entrada lotes, sobreposição "
                      "zoneamento, campo zona, tolerância 0,001 e saída temporária, ao lado da "
                      "ajuda embutida.",
        "dialog_cap": "O diálogo do algoritmo, com a ajuda embutida à direita.",
        "log_h": "O que o log mostra",
        "rule_k": "A regra", "rule_h": "Como o vencedor é escolhido",
        "rule_intro": "Para cada polígono de entrada de área <i>A</i>, cada polígono de "
                      "sobreposição que o intersecta recebe a área da sua interseção. Então:",
        "rule_steps": [
            ("A maior interseção vence",
             "O polígono de sobreposição com a maior interseção fornece o valor; "
             "<code>dom_pct</code> = 100 × interseção / <i>A</i>."),
            ("Quase igual é empate",
             "Se as duas maiores diferem no máximo pela tolerância, o status é "
             "<code>empate</code> e nenhum valor é transferido."),
            ("Lascas não são sobreposição",
             "Interseções menores que a tolerância (polígonos que só compartilham a borda) "
             "são ignoradas. Se nada sobrar → <code>sem_intersecao</code>."),
        ],
        "cases": [("70 % e 30 %", "atribuido · 70 %"), ("15 % e 10 %", "atribuido · 15 %"),
                  ("50 % e 50 %", "empate"), ("só encosta", "sem_intersecao")],
        "cases_aria": "Quatro exemplos: uma divisão 70/30 é atribuída com 70 %, uma divisão "
                      "15/10 é atribuída com 15 %, uma divisão 50/50 é empate e um polígono que "
                      "só encosta na sobreposição fica sem interseção.",
        "tol_h": "A tolerância de empate",
        "tol": "É dada em <b>pontos percentuais da área do polígono de entrada</b>, então não "
               "depende de unidades nem do tamanho do polígono. Duas interseções empatam quando "
               "suas áreas diferem em <i>tolerância</i> % de <i>A</i> ou menos. Um valor fixo de "
               "10<sup>−12</sup> × <i>A</i> é sempre somado, então as áreas nunca são comparadas "
               "por igualdade exata de ponto flutuante, nem com tolerância 0. O padrão, "
               "<b>0,001</b>, é 1 parte em 100 000 da área — 0,1 m² num lote de 1 ha: absorve "
               "arredondamentos e as diferenças mínimas que o elipsoide introduz entre metades "
               "exatamente simétricas num CRS projetado (cerca de 10<sup>−7</sup> da área para "
               "um lote de 100 m em UTM). Aumente, por exemplo para 1, para tratar partes a "
               "menos de 1 % uma da outra como empate.",
        "play_h": "Experimente",
        "play_intro": "Mova os controles: cada um é a parte de um polígono de entrada coberta "
                      "por um polígono de sobreposição. Aqui roda a mesma regra do complemento.",
        "play_overlay": "Sobreposição", "play_uncovered": "não coberto",
        "play_tol": "Tolerância de empate", "play_result": "Resultado",
        "play_value": "Valor transferido", "play_pct": "dom_pct", "play_status": "dom_status",
        "play_presets": "Exemplos",
        "play_preset_names": ["70 / 30", "15 / 10", "50 / 50", "49,9995 / 50", "Sem sobreposição"],
        "play_note_small": "O vencedor cobre menos da metade do polígono.",
        "play_note_tie": "As duas maiores partes estão dentro da tolerância.",
        "play_note_none": "Nenhum polígono de sobreposição cobre mais que a tolerância.",
        "play_note_ok": "Um único polígono de sobreposição tem a maior parte.",
        "out_k": "Saída", "out_h": "A camada de saída",
        "out_intro": "Uma nova camada com a geometria e todos os atributos da camada de "
                     "entrada, mais três campos. Suas camadas nunca são modificadas.",
        "out_cols": ["Campo", "Conteúdo"],
        "out_rows": [
            ("<i>valor transferido</i>",
             "Com o nome do campo de sobreposição (ou o escolhido). Mesmo <b>tipo</b> do campo "
             "de sobreposição. Preenchido só quando o status é <code>atribuido</code>; um NULL "
             "no vencedor continua NULL."),
            ("<code>dom_pct</code>",
             "Percentual do polígono de entrada coberto pelo vencedor (0–100). Preenchido só "
             "quando <code>atribuido</code>."),
            ("<code>dom_status</code>", "Um dos quatro códigos abaixo."),
        ],
        "status_cols": ["dom_status", "Quando"],
        "status_rows": {
            "atribuido": "Um polígono de sobreposição tem a maior interseção.",
            "empate": "Dois ou mais polígonos de sobreposição empatam na maior interseção.",
            "sem_intersecao": "Nenhuma interseção com área positiva (sem sobreposição, ou só "
                              "encostam).",
            "sem_geometria": "A feição de entrada não tem geometria, ou ela está vazia.",
        },
        "status_note": "Os códigos são fixos (em português, nunca traduzidos), então "
                       "expressões como <code>\"dom_status\" = 'empate'</code> funcionam em "
                       "qualquer idioma do QGIS.",
        "names_h": "Nomes dos campos",
        "names": "Os campos novos nunca sobrescrevem campos da entrada: em caso de conflito, "
                 "um sufixo é acrescentado (<code>zona</code> → <code>zona_1</code>), sem "
                 "diferenciar maiúsculas. Em shapefiles, os nomes são cortados em 10 caracteres, "
                 "convertidos para ASCII e comparados com os nomes da entrada já truncados como "
                 "o shapefile fará. Todo campo renomeado é informado no log.",
        "py_h": "Pelo Python, modelos e processamento em lote",
        "py_intro": "O id do algoritmo é <code>dominant_overlap:join</code>. Ele também devolve "
                    "a contagem de cada status.",
        "areas_k": "Áreas e CRS", "areas_h": "Áreas confiáveis, em qualquer CRS",
        "areas_intro": "As interseções são calculadas no CRS da camada de entrada (a "
                       "sobreposição é reprojetada com as transformações de datum do "
                       "projeto). As áreas são medidas com <code>QgsDistanceArea</code> e "
                       "seguem as configurações de medição do projeto, como a expressão "
                       "<code>$area</code>:",
        "areas_cols": ["Elipsoide do projeto", "CRS da entrada", "Áreas"],
        "areas_rows": [
            ("um elipsoide (ex.: WGS 84, GRS 80)", "qualquer", "elipsoidais, nesse elipsoide"),
            ("Nenhum / Planimétrico", "projetado (metros, pés)",
             "planares, nas unidades do CRS"),
            ("Nenhum / Planimétrico", "geográfico (graus)",
             "elipsoidais, no elipsoide do CRS — graus quadrados nunca são comparados"),
            ("—", "nenhuma camada tem CRS", "planares, mesmas unidades desconhecidas (aviso)"),
        ],
        "areas_note": "O QGIS só informa o elipsoide do projeto quando o projeto tem CRS: um "
                      "projeto sem CRS conta como “Nenhum / Planimétrico”. O método usado é "
                      "escrito no log. Só razões entre áreas do mesmo polígono de entrada são "
                      "usadas, então a escolha quase não muda o resultado — exceto em camadas "
                      "em graus, onde áreas planares seriam distorcidas.",
        "areas_example": "Exemplo: a 60° N, um polígono de 2° de altura dividido em 61° tem duas "
                         "metades de área planar igual em graus, mas a metade sul é 50,8 % dele "
                         "no elipsoide. O complemento a atribui à zona sul.",
        "crs_mismatch": "Se só uma das camadas tiver CRS, a execução é recusada: as coordenadas "
                        "não poderiam ser relacionadas. Defina-o em <i>Propriedades da camada → "
                        "Fonte</i>.",
        "val_k": "Validação", "val_h": "Validado antes de gravar qualquer coisa",
        "val_intro": "As duas camadas são verificadas feição por feição com o GEOS (o mesmo "
                     "teste de <i>Verificar validade</i>), qualquer que seja a configuração "
                     "<i>Filtragem de feições inválidas</i> do Processamento: feições inválidas "
                     "nunca são puladas em silêncio.",
        "val_rows": [
            ("Geometria inválida ou que não é polígono (qualquer camada)",
             "A execução para antes de criar a saída. A mensagem lista, por camada, os ids das "
             "feições (<code>$id</code>, o <code>fid</code> num GeoPackage) e o motivo. Nada é "
             "corrigido — use <i>Corrigir geometrias</i> se for o caso."),
            ("Feição de entrada sem geometria ou vazia",
             "Copiada com <code>sem_geometria</code>."),
            ("Feição de sobreposição sem geometria", "Ignorada e contada no log."),
            ("Feições multipartes", "Tratadas como um todo: as partes são somadas."),
            ("Camada de linhas ou pontos", "Recusada com uma mensagem clara."),
        ],
        "val_cols": ["Caso", "O que acontece"],
        "val_example_h": "Exemplo de mensagem",
        "val_example": """Geometrias inválidas encontradas: nada foi gravado. Corrija-as (por
exemplo com Vetor > Geometrias > Corrigir geometrias ou Verificar validade) e execute
novamente.
Camada de entrada 'lotes': 1 feição(ões) — ids das feições: 2
  • id 2: Self-intersection""",
        "faq_k": "Ajuda", "faq_h": "Solução de problemas",
        "faq_intro": "Cada item traz a causa provável e o que fazer.",
        "cause_l": "Causa", "action_l": "O que fazer",
        "faq": [
            ("“Geometrias inválidas encontradas: nada foi gravado”",
             "Uma ou as duas camadas têm autointerseções, anéis com problema ou geometrias "
             "que não são polígonos.",
             "Veja os ids na mensagem (e a lista completa no log), rode <i>Vetor → Geometrias "
             "→ Verificar validade</i>, corrija — por exemplo com <i>Corrigir geometrias</i> "
             "— numa nova camada e execute novamente."),
            ("Um lote recebeu uma zona que cobre só uma parte pequena dele",
             "Por definição não há cobertura mínima: a maior parte vence.",
             "Filtre <code>\"dom_pct\" &lt; 50</code> (ou o seu limiar) e revise essas "
             "feições."),
            ("Esperava empate e veio <code>atribuido</code> (ou o contrário)",
             "As duas partes diferem por mais (ou menos) que a tolerância. Com elipsoide, "
             "metades simétricas num CRS projetado diferem cerca de 10<sup>−7</sup> da área.",
             "Veja o <code>dom_pct</code> e ajuste a tolerância (pontos percentuais da área "
             "de entrada)."),
            ("O campo novo se chama <code>zona_1</code>",
             "A camada de entrada já tem um campo com esse nome (sem diferenciar maiúsculas), "
             "ou o limite de 10 caracteres do shapefile igualou dois nomes.",
             "Escolha outro nome em <i>Nome do novo campo</i>; o log lista todo campo "
             "renomeado."),
            ("“… não tem sistema de referência de coordenadas (CRS)”",
             "Só uma das duas camadas tem CRS.",
             "Defina o CRS que falta em <i>Propriedades da camada → Fonte</i>."),
            ("“feição(ões) de sobreposição não puderam ser transformadas”",
             "Há coordenadas da sobreposição fora da área de uso do CRS da entrada.",
             "Confira o CRS das duas camadas, ou reprojete a entrada para um CRS que cubra "
             "ambas."),
            ("Dois polígonos de sobreposição com o mesmo valor não somaram",
             "A regra é por feição: cada polígono de sobreposição compete sozinho.",
             "Se quiser partes por valor, faça antes um <i>Dissolver</i> da sobreposição por "
             "esse campo."),
        ],
        "report_h": "Encontrou um erro?",
        "report": "Abra uma <a href=\"{repo}/issues\">issue</a> com o texto da aba <i>Log</i>, "
                  "a versão do QGIS e, se possível, um GeoPackage pequeno com as duas camadas.",
        "author_k": "Sobre o autor", "author_h": "Marcello Benigno",
        "author_bio": [
            "É mestre em Ciências Geodésicas e Tecnologias da Geoinformação pela Universidade "
            "Federal de Pernambuco (UFPE), especialista em Programação para Web e engenheiro "
            "civil pela Universidade Federal de Campina Grande (UFCG).",
            "Professor do Instituto Federal da Paraíba (IFPB) há mais de 20 anos, atua na "
            "formação de profissionais em Geoprocessamento e no desenvolvimento de soluções "
            "tecnológicas aplicadas à análise e à gestão de dados geoespaciais.",
            "Possui experiência no desenvolvimento de Sistemas de Informação Geográfica (SIG) "
            "e aplicações WebGIS, na arquitetura e administração de bancos de dados espaciais "
            "e na automação de processos de geoprocessamento. Trabalha principalmente com "
            "tecnologias de código aberto, integrando ferramentas como QGIS, "
            "PostgreSQL/PostGIS, GeoServer, Python e JavaScript."],
        "author_photo": "Foto de Marcello Benigno",
        "other_h": "Outros complementos do autor",
        "footer_data": "Figuras feitas com o complemento sobre dados sintéticos.",
        "footer_license": "Complemento sob licença GPL-2.0-or-later.",
    },
}

OTHER_PLUGINS = (
    ("OSMnx Routing &amp; Isochrones", "https://marcellobenigno.github.io/osmnx-routing-isochrones/"),
    ("TOPODATA Downloader", "https://marcellobenigno.github.io/topodata-downloader/"),
)
