---
name: "NexoPlay — Biblioteca Editorial de Videojuegos"
description: "Sistema de diseño editorial en modo oscuro para NexoPlay: fondo carbón, superficies tonales oscuras, texto marfil, acento verde lima y acentos secundarios azul hielo y lavanda."
---

## Overview

NexoPlay es una biblioteca editorial de videojuegos construida alrededor de una idea central: **«Un buen juego lleva a otro»**. Su estética prioriza las ilustraciones de los videojuegos como protagonistas sobre un lienzo carbón tranquilo, con tipografía sans serif de alta legibilidad, metadatos discretos y relaciones transparentes entre géneros, plataformas, modos de juego y desarrolladores.

El tono visual combina **minimalismo editorial** con **capas tonales oscuras** y bordes sutiles. Se evitan los efectos llamativos, las estadísticas inventadas, las reseñas numéricas y el exceso de tarjetas anidadas. Cada decisión de diseño protege la lectura cómoda (mínimo 16 px para el texto de lectura), el foco visible por teclado y el contraste adecuado sobre las ilustraciones mediante gradientes oscuros.

## Colors

La paleta parte de un fondo carbón profundo (`#111317`) y superficies tonales oscuras (`#1A1C20`, `#1E2024`, `#282A2E`) con texto marfil (`#F0EFE9`) para una lectura prolongada sin deslumbramiento.

- **Primary (Verde lima):** Acento principal para acciones clave, foco de teclado y estados activos.
- **Secondary (Azul hielo):** Acento secundario para plataformas, enlaces de fuente y nodos de contexto.
- **Tertiary (Lavanda):** Acento secundario para modos de juego y etiquetas de relación compartida.

```yaml
colors:
  accent-lime: "#A3E635"
  accent-ice: "#7BD1FA"
  accent-lavender: "#D7CBFF"
  light:
    primary: "#446900"
    on-primary: "#FFFFFF"
    primary-container: "#A3E635"
    on-primary-container: "#416400"
    secondary: "#006686"
    on-secondary: "#FFFFFF"
    secondary-container: "#7ED4FD"
    on-secondary-container: "#005B78"
    tertiary: "#625595"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#D7CBFF"
    on-tertiary-container: "#5D5091"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F9F9FF"
    on-background: "#1A1C20"
    surface: "#F9F9FF"
    surface-dim: "#D9D9DF"
    surface-bright: "#F9F9FF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F3F3F9"
    surface-container: "#EDEDF3"
    surface-container-high: "#E8E8ED"
    surface-container-highest: "#E2E2E8"
    on-surface: "#1A1C20"
    surface-variant: "#DEE6CB"
    on-surface-variant: "#424936"
    outline: "#727A64"
    outline-variant: "#C2CAB0"
    inverse-surface: "#2F3035"
    inverse-on-surface: "#F0F0F6"
    inverse-primary: "#98DA27"
    shadow: "#000000"
    scrim: "#000000"
  dark:
    primary: "#CCFF80"
    on-primary: "#213600"
    primary-container: "#A3E635"
    on-primary-container: "#213600"
    secondary: "#7BD1FA"
    on-secondary: "#003547"
    secondary-container: "#004D66"
    on-secondary-container: "#E1F3FF"
    tertiary: "#D7CBFF"
    on-tertiary: "#332664"
    tertiary-container: "#4A3D7C"
    on-tertiary-container: "#F5EEFF"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#111317"
    on-background: "#F0EFE9"
    surface: "#111317"
    surface-dim: "#111317"
    surface-bright: "#37393E"
    surface-container-lowest: "#0C0E12"
    surface-container-low: "#1A1C20"
    surface-container: "#1E2024"
    surface-container-high: "#282A2E"
    surface-container-highest: "#333539"
    on-surface: "#F0EFE9"
    surface-variant: "#2C3036"
    on-surface-variant: "#C2C5CC"
    outline: "#8B9099"
    outline-variant: "#32353D"
    inverse-surface: "#F0EFE9"
    inverse-on-surface: "#1A1C20"
    inverse-primary: "#446900"
    shadow: "#000000"
    scrim: "#000000"
```

## Typography

Sistema tipográfico íntegramente sans serif con **Instrument Sans** para titulares de ritmo editorial y **Plus Jakarta Sans** para lectura cómoda (16 px base) y controles, complementado con **Spline Sans Mono** para fechas y metadatos discretos.

```yaml
typography:
  display-lg:
    fontFamily: "Instrument Sans"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 50px
    letterSpacing: -0.75px
  display-lg-mobile:
    fontFamily: "Instrument Sans"
    fontSize: 30px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.5px
  headline-lg:
    fontFamily: "Instrument Sans"
    fontSize: 34px
    fontWeight: 600
    lineHeight: 40px
    letterSpacing: -0.5px
  headline-lg-mobile:
    fontFamily: "Instrument Sans"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Instrument Sans"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: -0.25px
  title-lg:
    fontFamily: "Instrument Sans"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.1px
  title-md:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  body-md:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0.15px
  label-sm:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0.25px
```

## Layout & Spacing

En escritorio (`1280px+`), el shell prescinde de barras laterales o cabeceras completas en favor de una **cápsula radial «Nexo Hub»** flotante en la esquina superior izquierda que despliega las rutas principales (*Catálogo*, *Conexiones*, *Describir juego*) con estética de HUD, acompañada únicamente de una acción contextual o buscador compacto en el lado opuesto. En móvil (`390px`), se mantiene la cabecera compacta y navegación accesible. Escala estricta de 8 px (con medio paso de 4 px).

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Jerarquía basada en **capas tonales** (`surface` → `surface-container-low` → `surface-container` → `surface-container-high`) y **bordes sutiles** de 1 px (`outline-variant`) sobre un **fondo tecnológico animado de bajo consumo** con retícula sutil e **iconos vectoriales de videojuegos** (mando, cruceta, espada, cristal, portal y corazón pixelado) animados mediante `transform` CSS en GPU sin consumo extra de RAM. No se utilizan sombras pesadas ni desenfoques decorativos.

## Shapes

Esquinas editoriales limpias que enmarcan las carátulas sin restar protagonismo al arte.

```yaml
rounded:
  sm: 4px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 20px
  full: 9999px
```

## Motion & Micro-interaction

Transiciones breves y precisas (`120ms` para cambios de estado y foco, `200ms` para aparición de paneles). Se anima únicamente `transform`, `opacity` y `color`, respetando `prefers-reduced-motion`.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tono:** Editorial, honesto, cercano y claro. En español natural, sin anglicismos innecesarios salvo los nombres propios de fuentes externas (Steam, IGDB, RAWG, Wikidata).
- **Honestidad de datos:** Mostrar únicamente los juegos reales del catálogo inicial (Hollow Knight, Celeste, Portal 2, Stardew Valley, Terraria) y las relaciones respaldadas por datos. Prohibido inventar miles de títulos, porcentajes de similitud, valoraciones o precios.
- **Estados claros:** Diferenciar visual y textualmente carga, lista vacía, servicio no disponible y error de consulta con botón de reintento.
- **Acciones:** Verbos directos («Explorar conexiones», «Limpiar filtros», «Reintentar», «Abrir ficha»).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Chip** → `@components/chip.html` — `chip-action`, `chip-input`, `chip-with-icon`
- **Searchbar** → `@components/searchbar.html` — `searchbar-standard`, `searchbar-with-suggestions`
