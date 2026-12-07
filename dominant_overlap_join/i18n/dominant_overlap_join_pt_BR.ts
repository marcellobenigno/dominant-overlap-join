<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="pt_BR" sourcelanguage="en">
<context>
    <name>DominantOverlap</name>
    <message>
        <source>  • … see the log for the complete list</source>
        <translation>  • … veja o log para a lista completa</translation>
    </message>
    <message>
        <source>&lt;p&gt;Copies the &lt;b&gt;input&lt;/b&gt; polygons to a new layer and adds the value of a field of the &lt;b&gt;overlay&lt;/b&gt; polygon that covers the &lt;b&gt;largest area&lt;/b&gt; of each input polygon.&lt;/p&gt;&lt;p&gt;New fields: the transferred value (named after the overlay field, or as chosen), &lt;b&gt;dom_pct&lt;/b&gt; (percentage of the input polygon covered by the winner) and &lt;b&gt;dom_status&lt;/b&gt;:&lt;/p&gt;&lt;ul&gt;&lt;li&gt;&lt;b&gt;assigned&lt;/b&gt; — a single overlay polygon has the largest intersection;&lt;/li&gt;&lt;li&gt;&lt;b&gt;tie&lt;/b&gt; — two or more overlay polygons tie for the largest intersection (within the tie tolerance): value and percentage are left empty;&lt;/li&gt;&lt;li&gt;&lt;b&gt;no_intersection&lt;/b&gt; — no intersection with positive area;&lt;/li&gt;&lt;li&gt;&lt;b&gt;no_geometry&lt;/b&gt; — the input feature has no geometry or it is empty.&lt;/li&gt;&lt;/ul&gt;&lt;p&gt;The status values are in Portuguese (atribuido, empate, sem_intersecao, sem_geometria) when the QGIS interface is in Portuguese.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Attention:&lt;/b&gt; there is no minimum coverage. The largest intersection wins even if it is small (15 % beats 10 %), so check &lt;b&gt;dom_pct&lt;/b&gt;: the winner may cover only a small part of the input polygon.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Tie tolerance&lt;/b&gt;, in percentage points of the input polygon's area: two intersections whose areas differ by this much or less are a tie. The default, 0.001, is 1 part in 100 000 of the area (0.1 m² for a 1 ha parcel): it only absorbs rounding noise.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Areas&lt;/b&gt; follow the project's measurement settings, like $area: on the project ellipsoid if there is one; otherwise planar in a projected input CRS, or on the CRS ellipsoid for a geographic (degrees) CRS. Overlay polygons are reprojected to the input layer's CRS, so layers in different CRSs are compared correctly.&lt;/p&gt;&lt;p&gt;Geometries are validated first: if any is invalid, the ids of the features and their layer are listed and nothing is written. Nothing is repaired and the source layers are not modified.&lt;/p&gt;</source>
        <translation>&lt;p&gt;Copia os polígonos da camada de &lt;b&gt;entrada&lt;/b&gt; para uma nova camada e acrescenta o valor de um campo do polígono de &lt;b&gt;sobreposição&lt;/b&gt; que cobre a &lt;b&gt;maior área&lt;/b&gt; de cada polígono de entrada.&lt;/p&gt;&lt;p&gt;Novos campos: o valor transferido (com o nome do campo de sobreposição, ou o nome escolhido), &lt;b&gt;dom_pct&lt;/b&gt; (percentual do polígono de entrada coberto pelo vencedor) e &lt;b&gt;dom_status&lt;/b&gt;:&lt;/p&gt;&lt;ul&gt;&lt;li&gt;&lt;b&gt;atribuido&lt;/b&gt; — um único polígono de sobreposição tem a maior interseção;&lt;/li&gt;&lt;li&gt;&lt;b&gt;empate&lt;/b&gt; — dois ou mais polígonos de sobreposição empatam na maior interseção (dentro da tolerância de empate): valor e percentual ficam vazios;&lt;/li&gt;&lt;li&gt;&lt;b&gt;sem_intersecao&lt;/b&gt; — nenhuma interseção com área positiva;&lt;/li&gt;&lt;li&gt;&lt;b&gt;sem_geometria&lt;/b&gt; — a feição de entrada não tem geometria ou ela está vazia.&lt;/li&gt;&lt;/ul&gt;&lt;p&gt;Os valores de status ficam em português (como acima) quando a interface do QGIS está em português; nos outros idiomas, em inglês (assigned, tie, no_intersection, no_geometry).&lt;/p&gt;&lt;p&gt;&lt;b&gt;Atenção:&lt;/b&gt; não há cobertura mínima. A maior interseção vence mesmo que seja pequena (15 % vence 10 %); por isso confira &lt;b&gt;dom_pct&lt;/b&gt;: o vencedor pode cobrir só uma pequena parte do polígono de entrada.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Tolerância de empate&lt;/b&gt;, em pontos percentuais da área do polígono de entrada: duas interseções cujas áreas diferem por esse valor ou menos são um empate. O padrão, 0.001, é 1 parte em 100 000 da área (0,1 m² num lote de 1 ha): só absorve ruído de arredondamento.&lt;/p&gt;&lt;p&gt;As &lt;b&gt;áreas&lt;/b&gt; seguem as configurações de medição do projeto, como $area: no elipsoide do projeto, se houver; senão, planares num CRS de entrada projetado, ou no elipsoide do CRS para um CRS geográfico (graus). Os polígonos de sobreposição são reprojetados para o CRS da camada de entrada, então camadas em CRS diferentes são comparadas corretamente.&lt;/p&gt;&lt;p&gt;As geometrias são validadas antes: se alguma for inválida, os ids das feições e sua camada são listados e nada é gravado. Nada é corrigido e as camadas de origem não são modificadas.&lt;/p&gt;</translation>
    </message>
    <message>
        <source>Area measurement: {how}.</source>
        <translation>Medição de área: {how}.</translation>
    </message>
    <message>
        <source>Choose a field of the overlay layer to transfer.</source>
        <translation>Escolha um campo da camada de sobreposição para transferir.</translation>
    </message>
    <message>
        <source>Could not write feature {fid} to the output: {error}</source>
        <translation>Não foi possível gravar a feição {fid} na saída: {error}</translation>
    </message>
    <message>
        <source>Dominant Overlap Join — attribute of the overlay polygon with the largest intersection</source>
        <translation>Dominant Overlap Join — atributo do polígono de sobreposição com a maior interseção</translation>
    </message>
    <message>
        <source>Dominant overlap join</source>
        <translation>Interseção dominante</translation>
    </message>
    <message>
        <source>Dominant overlap join…</source>
        <translation>Interseção dominante…</translation>
    </message>
    <message>
        <source>Features assigned</source>
        <translation>Feições atribuídas</translation>
    </message>
    <message>
        <source>Features with a tie</source>
        <translation>Feições com empate</translation>
    </message>
    <message>
        <source>Features without geometry</source>
        <translation>Feições sem geometria</translation>
    </message>
    <message>
        <source>Features without intersection</source>
        <translation>Feições sem interseção</translation>
    </message>
    <message>
        <source>Field '{field}' does not exist in the overlay layer.</source>
        <translation>O campo '{field}' não existe na camada de sobreposição.</translation>
    </message>
    <message>
        <source>Field '{wanted}' is named '{used}' in the output (name already used or too long for the format).</source>
        <translation>O campo '{wanted}' se chama '{used}' na saída (nome já usado ou longo demais para o formato).</translation>
    </message>
    <message>
        <source>Indexing the overlay layer…</source>
        <translation>Indexando a camada de sobreposição…</translation>
    </message>
    <message>
        <source>Input layer</source>
        <translation>Camada de entrada</translation>
    </message>
    <message>
        <source>Input layer (features copied to the output)</source>
        <translation>Camada de entrada (feições copiadas para a saída)</translation>
    </message>
    <message>
        <source>Invalid geometries found: nothing was written. Fix them (e.g. with Vector &gt; Geometry Tools &gt; Fix Geometries or Check Validity) and run again.</source>
        <translation>Geometrias inválidas encontradas: nada foi gravado. Corrija-as (por exemplo com Vetor &gt; Geometrias &gt; Corrigir geometrias ou Verificar validade) e execute novamente.</translation>
    </message>
    <message>
        <source>Measuring intersections…</source>
        <translation>Medindo interseções…</translation>
    </message>
    <message>
        <source>Multipart features (each one handled as a whole): {i} in the input layer, {o} in the overlay layer.</source>
        <translation>Feições multipartes (cada uma tratada como um todo): {i} na camada de entrada, {o} na camada de sobreposição.</translation>
    </message>
    <message>
        <source>Name of the new field (empty = name of the overlay field)</source>
        <translation>Nome do novo campo (vazio = nome do campo de sobreposição)</translation>
    </message>
    <message>
        <source>Output layer</source>
        <translation>Camada de saída</translation>
    </message>
    <message>
        <source>Overlay field to transfer</source>
        <translation>Campo da sobreposição a transferir</translation>
    </message>
    <message>
        <source>Overlay geometries are transformed from {src} to {dst} (CRS of the input layer).</source>
        <translation>As geometrias de sobreposição são transformadas de {src} para {dst} (CRS da camada de entrada).</translation>
    </message>
    <message>
        <source>Overlay layer</source>
        <translation>Camada de sobreposição</translation>
    </message>
    <message>
        <source>Overlay layer (provides the attribute)</source>
        <translation>Camada de sobreposição (fornece o atributo)</translation>
    </message>
    <message>
        <source>Summary: {a} assigned, {t} tie(s), {s} without intersection, {g} without geometry.</source>
        <translation>Resumo: {a} atribuída(s), {t} empate(s), {s} sem interseção, {g} sem geometria.</translation>
    </message>
    <message>
        <source>The intersection of input feature {a} with overlay feature {b} failed ({error}).</source>
        <translation>A interseção da feição de entrada {a} com a feição de sobreposição {b} falhou ({error}).</translation>
    </message>
    <message>
        <source>Tie tolerance (percentage points of the input polygon's area)</source>
        <translation>Tolerância de empate (pontos percentuais da área do polígono de entrada)</translation>
    </message>
    <message>
        <source>Transfer the attribute of the overlay polygon with the largest intersection</source>
        <translation>Transferir o atributo do polígono de sobreposição com a maior interseção</translation>
    </message>
    <message>
        <source>Validating geometries…</source>
        <translation>Validando geometrias…</translation>
    </message>
    <message>
        <source>WGS 84 ellipsoid (fallback)</source>
        <translation>elipsoide WGS 84 (alternativa)</translation>
    </message>
    <message>
        <source>ellipsoid of the input layer's geographic CRS</source>
        <translation>elipsoide do CRS geográfico da camada de entrada</translation>
    </message>
    <message>
        <source>ellipsoid of the project</source>
        <translation>elipsoide do projeto</translation>
    </message>
    <message>
        <source>ellipsoidal areas on {ellipsoid} — {why}</source>
        <translation>áreas elipsoidais em {ellipsoid} — {why}</translation>
    </message>
    <message>
        <source>invalid geometry</source>
        <translation>geometria inválida</translation>
    </message>
    <message>
        <source>join, largest overlap, intersection, area, majority, dominant, attribute, overlay, polygon, coverage</source>
        <translation>junção, maior sobreposição, interseção, área, maioria, dominante, atributo, sobreposição, polígono, cobertura</translation>
    </message>
    <message>
        <source>not a polygon ({type})</source>
        <translation>não é polígono ({type})</translation>
    </message>
    <message>
        <source>planar areas in the (unknown) units of the layers: neither layer has a CRS</source>
        <translation>áreas planares nas unidades (desconhecidas) das camadas: nenhuma camada tem CRS</translation>
    </message>
    <message>
        <source>planar areas in the units of {crs} (the project has no ellipsoid)</source>
        <translation>áreas planares nas unidades de {crs} (o projeto não tem elipsoide)</translation>
    </message>
    <message>
        <source>planar areas in the units of {crs}: no ellipsoid could be used</source>
        <translation>áreas planares nas unidades de {crs}: nenhum elipsoide pôde ser usado</translation>
    </message>
    <message>
        <source>unknown error</source>
        <translation>erro desconhecido</translation>
    </message>
    <message>
        <source>{label} '{layer}' is not a polygon layer ({type}). Only polygon layers are accepted.</source>
        <translation>{label} '{layer}' não é uma camada de polígonos ({type}). Só camadas de polígonos são aceitas.</translation>
    </message>
    <message>
        <source>{label} '{layer}': {n} feature(s) — feature ids: {ids}</source>
        <translation>{label} '{layer}': {n} feição(ões) — ids das feições: {ids}</translation>
    </message>
    <message>
        <source>{label} has no coordinate reference system (CRS), the other layer has one: set the layer CRS (Layer Properties &gt; Source) and run again.</source>
        <translation>{label} não tem sistema de referência de coordenadas (CRS) e a outra camada tem: defina o CRS da camada (Propriedades da camada &gt; Fonte) e execute novamente.</translation>
    </message>
    <message>
        <source>{n} assigned feature(s) are covered less than 50 % by the winner (smallest coverage: {p:.2f} %). The largest intersection wins even when it is small: check the '{field}' field.</source>
        <translation>{n} feição(ões) atribuída(s) têm menos de 50 % de cobertura pelo vencedor (menor cobertura: {p:.2f} %). A maior interseção vence mesmo quando é pequena: confira o campo '{field}'.</translation>
    </message>
    <message>
        <source>{n} overlay feature(s) could not be transformed to the CRS of the input layer (coordinates outside the area of use?). Feature ids: {ids}</source>
        <translation>{n} feição(ões) de sobreposição não puderam ser transformadas para o CRS da camada de entrada (coordenadas fora da área de uso?). Ids das feições: {ids}</translation>
    </message>
    <message>
        <source>{n} overlay feature(s) without geometry were ignored.</source>
        <translation>{n} feição(ões) de sobreposição sem geometria foram ignoradas.</translation>
    </message>
</context>
</TS>
