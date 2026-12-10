# Prompt para Google Stitch sobre NexoPlay

Copia el siguiente bloque como solicitud de diseño. Describe una referencia visual para la interfaz Angular con SSR que se prepara localmente en este repositorio.

---

Diseña una aplicación web llamada **NexoPlay**, en español, para descubrir videojuegos mediante las relaciones entre sus géneros, plataformas, modos de juego y desarrolladores. Su idea central es: **«Un buen juego lleva a otro»**.

Quiero una experiencia de catálogo con personalidad y acabados de producto. El usuario debe poder explorar, combinar filtros, abrir fichas y entender por qué se recomiendan otros títulos. La implementación será Angular con renderizado en servidor y navegación posterior sin recargar toda la página.

## Dirección visual

- Estética editorial de biblioteca de videojuegos: fondo carbón, superficies oscuras, texto marfil y un acento verde lima. Usa azul hielo y lavanda sólo como acentos secundarios.
- Tipografía sans serif legible, títulos grandes con buen ritmo, metadatos discretos y espacios generosos.
- Una barra lateral estrecha en escritorio con el logotipo NexoPlay y navegación clara. En móvil, sustituirla por una cabecera compacta y navegación accesible.
- Las ilustraciones de los videojuegos son protagonistas: una imagen panorámica en el destacado y portadas en las tarjetas. Añade gradientes oscuros para proteger el contraste del texto.
- Evita interfaces saturadas de efectos, estadísticas inventadas y exceso de tarjetas anidadas. Usa bordes sutiles, cambios de tono y animaciones breves para indicar interacción.
- Mantén al menos 16 px para el texto de lectura, foco de teclado visible, controles cómodos al tacto y contrastes adecuados.

## Pantalla 1: explorar el catálogo

Una cabecera con búsqueda, navegación y una llamada discreta a la búsqueda por lenguaje natural. Un destacado con el mensaje «Un buen juego lleva a otro», arte de Hollow Knight y un botón «Explorar conexiones».

Debajo, una sección «Tu próxima partida» con filtros por nombre, género, plataforma y modo de juego. Mostrar los filtros activos como chips eliminables y permitir limpiar todos. Incluir un acceso rápido a cooperativos y aventuras, además de una cuadrícula de portadas con nombre, año y géneros reales.

Usar estos títulos como muestra: **Hollow Knight, Celeste, Portal 2, Stardew Valley y Terraria**. El catálogo inicial tiene cinco juegos; no inventar miles de títulos disponibles, valoraciones, reseñas o precios.

Las tarjetas deben abrir una ficha. Diferenciar los estados de carga, lista vacía, servicio no disponible y error de consulta; permitir reintentar. Preparar paginación para un catálogo mayor. Los filtros deben poder compartirse mediante la URL.

## Pantalla 2: ficha del videojuego

Una portada panorámica y una composición con carátula, nombre, fecha, descripción y datos: géneros, plataformas, modos, desarrolladores y distribuidores.

Mostrar enlaces a las fuentes con nombres comprensibles, como Steam, IGDB, RAWG y Wikidata, cuando existan. No presentar estos enlaces como prueba automática de identidad entre distintas ediciones.

Una sección «Si te gustó este, conecta con…» debe mostrar juegos relacionados. Cada recomendación explica su motivo con chips de géneros compartidos. Por ejemplo, «Comparte Aventura y Plataformas», sólo cuando los datos lo respalden. No inventar porcentajes de similitud.

## Pantalla 3: explorar conexiones

Crear una vista clara y navegable de un juego seleccionado y sus relacionados, mostrando los géneros compartidos y permitiendo saltar a las fichas. Puede combinar un mapa visual sencillo con una lista accesible que explique las mismas relaciones. En móvil, priorizar la lista para conservar la legibilidad.

## Pantalla 4: buscar describiendo lo que quiero

Un panel con el título «Cuéntanos qué te apetece jugar» y un campo de texto. Incluir ejemplos como «Quiero un juego cooperativo para PC» y «Busco algo parecido a Hollow Knight».

Representar los estados: solicitud en curso, resultados, petición de aclaración y servicio todavía no disponible. La aclaración actual es un mensaje para reformular el texto; no diseñar elecciones obligatorias que dependan de opciones que la API no devuelve.

El catálogo y los filtros deben seguir siendo utilizables aunque el servicio de lenguaje natural no esté conectado. Mostrar un aviso comprensible y mantener la navegación operativa.

## Interacciones y adaptación

- Entregar versiones de escritorio y móvil de las pantallas principales.
- Los filtros tienen etiquetas visibles y valores seleccionados claros.
- Las imágenes conservan su espacio durante la carga y cuentan con un reemplazo visual si fallan.
- Dar tratamiento visual a foco, hover, selección, carga, vacío y error.
- Las rutas de catálogo y ficha deben verse completas en el primer renderizado del servidor y después hidratarse para responder a las interacciones.
- No crear cuentas, compras, rankings ni funciones sociales que no forman parte de esta etapa.

## Contrato que debe respetar la implementación

El diseño se conectará con el backend ya existente:

- `GET /api/opciones`: devuelve `genero`, `plataforma` y `modo`, como listas de `{id, nombre}`.
- `GET /api/juegos`: admite `q`, `genero`, `plataforma`, `modo`, `limite` y `offset`. Devuelve `{items, limite, offset, hayMas}`. Los elementos incluyen `id`, `nombre` y `fechaLanzamiento`.
- `GET /api/juegos/:id`: devuelve la ficha con `descripcion`, `generos`, `plataformas`, `modos`, `desarrolladores`, `distribuidores`, `fuentes` y `enlacesExternos`. Las relaciones son listas de `{id, nombre}`.
- `GET /api/juegos/:id/relacionados`: devuelve `{id, items}` y cada juego relacionado tiene `coincidencias: [{id, nombre}]`.
- `POST /api/interpretar`: recibe `{texto}` y devuelve `intencion`, `parametros` y `resultado`, o `{intencion: "aclarar", mensaje}`.

Usar nombres de campos compatibles, omitir filtros vacíos y mantener las credenciales de proveedores fuera del navegador. Los términos técnicos del contrato son instrucciones para la implementación y no deben aparecer como decoración en la interfaz.

Prioriza una composición distintiva, el arte de los juegos y las explicaciones de las recomendaciones. El resultado debe sentirse como un lugar donde elegir qué jugar, con una relación visible y honesta entre lo que muestra y los datos que tiene.
