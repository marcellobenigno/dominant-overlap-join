<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="es" sourcelanguage="en">
<context>
    <name>DominantOverlap</name>
    <message>
        <source>  • … see the log for the complete list</source>
        <translation>  • … vea el registro para la lista completa</translation>
    </message>
    <message>
        <source>&lt;p&gt;Copies the &lt;b&gt;input&lt;/b&gt; polygons to a new layer and adds the value of a field of the &lt;b&gt;overlay&lt;/b&gt; polygon that covers the &lt;b&gt;largest area&lt;/b&gt; of each input polygon.&lt;/p&gt;&lt;p&gt;New fields: the transferred value (named after the overlay field, or as chosen), &lt;b&gt;dom_pct&lt;/b&gt; (percentage of the input polygon covered by the winner) and &lt;b&gt;dom_status&lt;/b&gt;:&lt;/p&gt;&lt;ul&gt;&lt;li&gt;&lt;b&gt;assigned&lt;/b&gt; — a single overlay polygon has the largest intersection;&lt;/li&gt;&lt;li&gt;&lt;b&gt;tie&lt;/b&gt; — two or more overlay polygons tie for the largest intersection (within the tie tolerance): value and percentage are left empty;&lt;/li&gt;&lt;li&gt;&lt;b&gt;no_intersection&lt;/b&gt; — no intersection with positive area;&lt;/li&gt;&lt;li&gt;&lt;b&gt;no_geometry&lt;/b&gt; — the input feature has no geometry or it is empty.&lt;/li&gt;&lt;/ul&gt;&lt;p&gt;The status values are in Portuguese (atribuido, empate, sem_intersecao, sem_geometria) when the QGIS interface is in Portuguese.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Attention:&lt;/b&gt; there is no minimum coverage. The largest intersection wins even if it is small (15 % beats 10 %), so check &lt;b&gt;dom_pct&lt;/b&gt;: the winner may cover only a small part of the input polygon.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Tie tolerance&lt;/b&gt;, in percentage points of the input polygon's area: two intersections whose areas differ by this much or less are a tie. The default, 0.001, is 1 part in 100 000 of the area (0.1 m² for a 1 ha parcel): it only absorbs rounding noise.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Areas&lt;/b&gt; follow the project's measurement settings, like $area: on the project ellipsoid if there is one; otherwise planar in a projected input CRS, or on the CRS ellipsoid for a geographic (degrees) CRS. Overlay polygons are reprojected to the input layer's CRS, so layers in different CRSs are compared correctly.&lt;/p&gt;&lt;p&gt;Geometries are validated first: if any is invalid, the ids of the features and their layer are listed and nothing is written. Nothing is repaired and the source layers are not modified.&lt;/p&gt;</source>
        <translation>&lt;p&gt;Copia los polígonos de la capa de &lt;b&gt;entrada&lt;/b&gt; a una nueva capa y añade el valor de un campo del polígono de &lt;b&gt;superposición&lt;/b&gt; que cubre la &lt;b&gt;mayor área&lt;/b&gt; de cada polígono de entrada.&lt;/p&gt;&lt;p&gt;Campos nuevos: el valor transferido (con el nombre del campo de superposición, o el nombre elegido), &lt;b&gt;dom_pct&lt;/b&gt; (porcentaje del polígono de entrada cubierto por el ganador) y &lt;b&gt;dom_status&lt;/b&gt;:&lt;/p&gt;&lt;ul&gt;&lt;li&gt;&lt;b&gt;assigned&lt;/b&gt; — un único polígono de superposición tiene la mayor intersección;&lt;/li&gt;&lt;li&gt;&lt;b&gt;tie&lt;/b&gt; — dos o más polígonos de superposición empatan en la mayor intersección (dentro de la tolerancia de empate): valor y porcentaje quedan vacíos;&lt;/li&gt;&lt;li&gt;&lt;b&gt;no_intersection&lt;/b&gt; — ninguna intersección con área positiva;&lt;/li&gt;&lt;li&gt;&lt;b&gt;no_geometry&lt;/b&gt; — la entidad de entrada no tiene geometría o está vacía.&lt;/li&gt;&lt;/ul&gt;&lt;p&gt;Los valores de estado están en portugués (atribuido, empate, sem_intersecao, sem_geometria) cuando la interfaz de QGIS está en portugués.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Atención:&lt;/b&gt; no hay cobertura mínima. La mayor intersección gana aunque sea pequeña (15 % gana a 10 %); revise &lt;b&gt;dom_pct&lt;/b&gt;: el ganador puede cubrir solo una pequeña parte del polígono de entrada.&lt;/p&gt;&lt;p&gt;&lt;b&gt;Tolerancia de empate&lt;/b&gt;, en puntos porcentuales del área del polígono de entrada: dos intersecciones cuyas áreas difieren en ese valor o menos son un empate. El valor por defecto, 0.001, es 1 parte en 100 000 del área (0,1 m² en una parcela de 1 ha): solo absorbe el ruido de redondeo.&lt;/p&gt;&lt;p&gt;Las &lt;b&gt;áreas&lt;/b&gt; siguen la configuración de medición del proyecto, como $area: en el elipsoide del proyecto, si lo hay; si no, planas en un SRC de entrada proyectado, o en el elipsoide del SRC para un SRC geográfico (grados). Los polígonos de superposición se reproyectan al SRC de la capa de entrada, así que capas en SRC distintos se comparan correctamente.&lt;/p&gt;&lt;p&gt;Las geometrías se validan primero: si alguna es inválida, se listan los ids de las entidades y su capa y no se escribe nada. Nada se corrige y las capas de origen no se modifican.&lt;/p&gt;</translation>
    </message>
    <message>
        <source>Area measurement: {how}.</source>
        <translation>Medición de área: {how}.</translation>
    </message>
    <message>
        <source>Choose a field of the overlay layer to transfer.</source>
        <translation>Elija un campo de la capa de superposición para transferir.</translation>
    </message>
    <message>
        <source>Could not write feature {fid} to the output: {error}</source>
        <translation>No se pudo escribir la entidad {fid} en la salida: {error}</translation>
    </message>
    <message>
        <source>Dominant Overlap Join — attribute of the overlay polygon with the largest intersection</source>
        <translation>Dominant Overlap Join — atributo del polígono de superposición con la mayor intersección</translation>
    </message>
    <message>
        <source>Dominant overlap join</source>
        <translation>Unión por superposición dominante</translation>
    </message>
    <message>
        <source>Dominant overlap join…</source>
        <translation>Unión por superposición dominante…</translation>
    </message>
    <message>
        <source>Features assigned</source>
        <translation>Entidades asignadas</translation>
    </message>
    <message>
        <source>Features with a tie</source>
        <translation>Entidades con empate</translation>
    </message>
    <message>
        <source>Features without geometry</source>
        <translation>Entidades sin geometría</translation>
    </message>
    <message>
        <source>Features without intersection</source>
        <translation>Entidades sin intersección</translation>
    </message>
    <message>
        <source>Field '{field}' does not exist in the overlay layer.</source>
        <translation>El campo '{field}' no existe en la capa de superposición.</translation>
    </message>
    <message>
        <source>Field '{wanted}' is named '{used}' in the output (name already used or too long for the format).</source>
        <translation>El campo '{wanted}' se llama '{used}' en la salida (nombre ya usado o demasiado largo para el formato).</translation>
    </message>
    <message>
        <source>Indexing the overlay layer…</source>
        <translation>Indexando la capa de superposición…</translation>
    </message>
    <message>
        <source>Input layer</source>
        <translation>Capa de entrada</translation>
    </message>
    <message>
        <source>Input layer (features copied to the output)</source>
        <translation>Capa de entrada (entidades copiadas a la salida)</translation>
    </message>
    <message>
        <source>Invalid geometries found: nothing was written. Fix them (e.g. with Vector &gt; Geometry Tools &gt; Fix Geometries or Check Validity) and run again.</source>
        <translation>Se encontraron geometrías inválidas: no se escribió nada. Corríjalas (por ejemplo con Vectorial &gt; Herramientas de geometría &gt; Reparar geometrías o Comprobar validez) y ejecute de nuevo.</translation>
    </message>
    <message>
        <source>Measuring intersections…</source>
        <translation>Midiendo intersecciones…</translation>
    </message>
    <message>
        <source>Multipart features (each one handled as a whole): {i} in the input layer, {o} in the overlay layer.</source>
        <translation>Entidades multiparte (cada una tratada como un todo): {i} en la capa de entrada, {o} en la capa de superposición.</translation>
    </message>
    <message>
        <source>Name of the new field (empty = name of the overlay field)</source>
        <translation>Nombre del campo nuevo (vacío = nombre del campo de superposición)</translation>
    </message>
    <message>
        <source>Output layer</source>
        <translation>Capa de salida</translation>
    </message>
    <message>
        <source>Overlay field to transfer</source>
        <translation>Campo de superposición a transferir</translation>
    </message>
    <message>
        <source>Overlay geometries are transformed from {src} to {dst} (CRS of the input layer).</source>
        <translation>Las geometrías de superposición se transforman de {src} a {dst} (SRC de la capa de entrada).</translation>
    </message>
    <message>
        <source>Overlay layer</source>
        <translation>Capa de superposición</translation>
    </message>
    <message>
        <source>Overlay layer (provides the attribute)</source>
        <translation>Capa de superposición (aporta el atributo)</translation>
    </message>
    <message>
        <source>Summary: {a} assigned, {t} tie(s), {s} without intersection, {g} without geometry.</source>
        <translation>Resumen: {a} asignada(s), {t} empate(s), {s} sin intersección, {g} sin geometría.</translation>
    </message>
    <message>
        <source>The intersection of input feature {a} with overlay feature {b} failed ({error}).</source>
        <translation>La intersección de la entidad de entrada {a} con la entidad de superposición {b} falló ({error}).</translation>
    </message>
    <message>
        <source>Tie tolerance (percentage points of the input polygon's area)</source>
        <translation>Tolerancia de empate (puntos porcentuales del área del polígono de entrada)</translation>
    </message>
    <message>
        <source>Transfer the attribute of the overlay polygon with the largest intersection</source>
        <translation>Transferir el atributo del polígono de superposición con la mayor intersección</translation>
    </message>
    <message>
        <source>Validating geometries…</source>
        <translation>Validando geometrías…</translation>
    </message>
    <message>
        <source>WGS 84 ellipsoid (fallback)</source>
        <translation>elipsoide WGS 84 (alternativa)</translation>
    </message>
    <message>
        <source>ellipsoid of the input layer's geographic CRS</source>
        <translation>elipsoide del SRC geográfico de la capa de entrada</translation>
    </message>
    <message>
        <source>ellipsoid of the project</source>
        <translation>elipsoide del proyecto</translation>
    </message>
    <message>
        <source>ellipsoidal areas on {ellipsoid} — {why}</source>
        <translation>áreas elipsoidales en {ellipsoid} — {why}</translation>
    </message>
    <message>
        <source>invalid geometry</source>
        <translation>geometría inválida</translation>
    </message>
    <message>
        <source>join, largest overlap, intersection, area, majority, dominant, attribute, overlay, polygon, coverage</source>
        <translation>unión, mayor superposición, intersección, área, mayoría, dominante, atributo, superposición, polígono, cobertura</translation>
    </message>
    <message>
        <source>not a polygon ({type})</source>
        <translation>no es un polígono ({type})</translation>
    </message>
    <message>
        <source>planar areas in the (unknown) units of the layers: neither layer has a CRS</source>
        <translation>áreas planas en las unidades (desconocidas) de las capas: ninguna capa tiene SRC</translation>
    </message>
    <message>
        <source>planar areas in the units of {crs} (the project has no ellipsoid)</source>
        <translation>áreas planas en las unidades de {crs} (el proyecto no tiene elipsoide)</translation>
    </message>
    <message>
        <source>planar areas in the units of {crs}: no ellipsoid could be used</source>
        <translation>áreas planas en las unidades de {crs}: no se pudo usar ningún elipsoide</translation>
    </message>
    <message>
        <source>unknown error</source>
        <translation>error desconocido</translation>
    </message>
    <message>
        <source>{label} '{layer}' is not a polygon layer ({type}). Only polygon layers are accepted.</source>
        <translation>{label} '{layer}' no es una capa de polígonos ({type}). Solo se aceptan capas de polígonos.</translation>
    </message>
    <message>
        <source>{label} '{layer}': {n} feature(s) — feature ids: {ids}</source>
        <translation>{label} '{layer}': {n} entidad(es) — ids de las entidades: {ids}</translation>
    </message>
    <message>
        <source>{label} has no coordinate reference system (CRS), the other layer has one: set the layer CRS (Layer Properties &gt; Source) and run again.</source>
        <translation>{label} no tiene sistema de referencia de coordenadas (SRC) y la otra capa sí: defina el SRC de la capa (Propiedades de la capa &gt; Fuente) y ejecute de nuevo.</translation>
    </message>
    <message>
        <source>{n} assigned feature(s) are covered less than 50 % by the winner (smallest coverage: {p:.2f} %). The largest intersection wins even when it is small: check the '{field}' field.</source>
        <translation>{n} entidad(es) asignada(s) están cubiertas menos del 50 % por el ganador (menor cobertura: {p:.2f} %). La mayor intersección gana aunque sea pequeña: revise el campo '{field}'.</translation>
    </message>
    <message>
        <source>{n} overlay feature(s) could not be transformed to the CRS of the input layer (coordinates outside the area of use?). Feature ids: {ids}</source>
        <translation>{n} entidad(es) de superposición no se pudieron transformar al SRC de la capa de entrada (¿coordenadas fuera del área de uso?). Ids de las entidades: {ids}</translation>
    </message>
    <message>
        <source>{n} overlay feature(s) without geometry were ignored.</source>
        <translation>{n} entidad(es) de superposición sin geometría fueron ignoradas.</translation>
    </message>
</context>
</TS>
