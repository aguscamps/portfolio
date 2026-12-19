#!/usr/bin/env python3
"""Arma los cuatro CV en PDF a partir de este archivo.

    python3 _cv/build.py            (los cuatro CV y las dos cartas)
    python3 _cv/build.py cartas     (solo las cartas)

Genera _cv/html/*.html (para revisar en el navegador) y los PDF en cv/,
que son los que enlaza el portfolio. Usa Chrome sin ventana para imprimir.

La carpeta empieza con guion bajo para que GitHub Pages no la publique.
El contenido de cada CV está en el diccionario CVS, más abajo: se edita ahí.
"""
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4; margin: 13mm 15mm 12mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 400 8.8pt/1.45 'Avenir Next', 'Helvetica Neue', Arial, sans-serif; color: #1a1a1a; }
a { color: inherit; text-decoration: none; }
b { font-weight: 700; }

.cab { display: grid; grid-template-columns: 1fr auto; gap: 1.5rem; align-items: start; margin-bottom: 10pt; }
.cab h1 { margin: 0; font-size: 22pt; line-height: 1.1; font-weight: 700; color: #123c4a; }
.cab .rol { margin: 5pt 0 7pt; font-size: 10.5pt; font-weight: 600; color: #2e7186; }
.cab .datos { margin: 0; font-size: 8.3pt; line-height: 1.6; color: #555; }
.cab img { width: 78pt; height: 78pt; border-radius: 50%; object-fit: cover; }

h2 { margin: 11pt 0 5pt; padding-bottom: 3pt; border-bottom: 1px solid #c3d3d8;
  font-size: 8.8pt; font-weight: 700; letter-spacing: 0; text-transform: uppercase; color: #123c4a;
  break-after: avoid; }
p { margin: 0 0 4pt; }

.hab { display: grid; grid-template-columns: 74pt 1fr; gap: 3pt 10pt; margin: 0; }
.hab dt { font-weight: 700; color: #123c4a; }
.hab dd { margin: 0; }

.puesto { margin-bottom: 9pt; }
.puesto__cab { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; break-after: avoid; }
.puesto h3 { margin: 0; font-size: 10.5pt; font-weight: 700; color: #123c4a; }
.puesto .fecha { font-size: 8.3pt; color: #666; white-space: nowrap; }
.puesto .cargo { margin: 1pt 0 0; font-weight: 700; color: #2e7186; break-after: avoid; }
.puesto .empresa { margin: 0 0 3pt; font-style: italic; color: #666; font-size: 8.3pt; break-after: avoid; }
.puesto ul { margin: 0; padding-left: 13pt; }
.puesto li { margin-bottom: 1.5pt; break-inside: avoid; }
.puesto .extra { margin: 4pt 0 0; font-size: 8.3pt; color: #444; }
.puesto .extra b { color: #123c4a; }

.form { display: grid; grid-template-columns: 74pt 1fr; gap: 5pt 10pt; margin: 0; }
.form dt { color: #666; font-size: 8.3pt; padding-top: 1pt; }
.form dd { margin: 0; }
.form dd span { display: block; color: #666; font-size: 8.3pt; }
"""

PLANTILLA = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{titulo}</title>
<meta name="author" content="Agustín Campos">
<style>{css}</style>
</head>
<body>
<header class="cab">
  <div>
    <h1>Agustín Campos</h1>
    <p class="rol">{rol}</p>
    <p class="datos">Buenos Aires, Argentina · agus.camposbobbiesi@gmail.com · +54 9 11 3519 1425<br>
      linkedin.com/in/aguscamps · {web}</p>
  </div>
  <img src="../foto.jpeg" alt="">
</header>
{cuerpo}
</body>
</html>
"""


def habilidades(filas):
    return '<dl class="hab">' + "".join(
        f"<dt>{k}</dt><dd>{v}</dd>" for k, v in filas) + "</dl>"


def puesto(nombre, fecha, cargo, empresa, items, extra=""):
    lis = "".join(f"<li>{i}</li>" for i in items)
    ex = f'<p class="extra">{extra}</p>' if extra else ""
    return (f'<section class="puesto"><div class="puesto__cab"><h3>{nombre}</h3>'
            f'<span class="fecha">{fecha}</span></div><p class="cargo">{cargo}</p>'
            f'<p class="empresa">{empresa}</p><ul>{lis}</ul>{ex}</section>')


def formacion(filas):
    return '<dl class="form">' + "".join(
        f"<dt>{a}</dt><dd><b>{t}</b><span>{s}</span></dd>" for a, t, s in filas) + "</dl>"


# ── Bloques compartidos ─────────────────────────────────────────────────────

PAGOTIC_ES = lambda: puesto(
    "Pago TIC", "Jun 2020 – Jun 2021 · 1 año", "Diseñador UI y Maquetador Frontend",
    "Fintech de medios de pago.", [
        "Armé el sistema de diseño de las interfaces de la empresa. Diseñé el checkout de la "
        "plataforma de pagos y mejoras visuales sobre sus pantallas de backoffice y frontoffice.",
        "Diseñé y maqueté landings, formularios y banners de campaña, llevando yo mismo esas "
        "piezas a HTML y CSS, y maqueté los mailings.",
        "Produje el contenido gráfico de los sitios y piezas de motion graphics: videos "
        "promocionales y material para capacitaciones internas.",
    ])

PAGOTIC_EN = lambda: puesto(
    "Pago TIC", "Jun 2020 – Jun 2021 · 1 year", "UI Designer and Frontend Developer",
    "Payments fintech.", [
        "Built the company&#8217;s interface design system. Designed the payments platform&#8217;s "
        "checkout, plus visual improvements to its back-office and front-office screens.",
        "Designed and coded campaign landing pages, forms and banners, taking those pieces to HTML "
        "and CSS myself, and coded the mailings.",
        "Produced the graphic content for the sites and motion graphics pieces: promotional videos "
        "and material for internal training.",
    ])

GREENZAP_ES = lambda items: puesto(
    "Greenzap Equipo Creativo", "Feb 2014 – Nov 2016 · 2 años 10 meses", "Diseñador Gráfico",
    "Estudio de diseño gráfico. Clientes de retail y consumo.", items)

GREENZAP_EN = lambda items: puesto(
    "Greenzap Equipo Creativo", "Feb 2014 – Nov 2016 · 2 years 10 months", "Graphic Designer",
    "Graphic design studio. Retail and consumer clients.", items)

CERT_ES = ("2023 – 2028", "Adobe Certified Expert: Adobe Commerce Front End Developer",
           "Revalidada en enero de 2026 · Verificable en certification.adobe.com")
CERT_EN = ("2023 – 2028", "Adobe Certified Expert: Adobe Commerce Front End Developer",
           "Revalidated in January 2026 · Verifiable at certification.adobe.com")
LIC_ES = ("2009 – 2014", "Licenciatura en Diseño Gráfico y Comunicación Visual",
          "UCES, Universidad de Ciencias Empresariales y Sociales")
LIC_EN = ("2009 – 2014", "BA in Graphic Design and Visual Communication",
          "UCES, Universidad de Ciencias Empresariales y Sociales, Argentina")
UX_ES = ("2021", "Diseño UX/UI · Coderhouse", "Distinción Top 10 performers")
UX_EN = ("2021", "UX/UI Design · Coderhouse", "Top 10 performers distinction")
JS_ES = ("2021", "JavaScript · Coderhouse", "")
JS_EN = ("2021", "JavaScript · Coderhouse", "")

IDIOMA_ES = "Español nativo · Inglés B2, intermedio alto: oral y escrito, incluida la documentación técnica"
IDIOMA_EN = "Native Spanish · English B2, upper intermediate: spoken and written, including technical documentation"

IA_IMPRONTUS_ES = (
    "Escribí agentes y skills en <b>Claude Code</b>: uno lee el frame de Figma por MCP y lo pasa "
    "a la estructura del theme, otro audita el markup contra las convenciones del proyecto "
    "(nomenclatura, estructura de archivos, semántica y accesibilidad). Hacen la primera versión "
    "y la primera revisión; qué queda y qué se corrige lo decido yo.")
IA_IMPRONTUS_EN = (
    "Wrote agents and skills in <b>Claude Code</b>: one reads the Figma frame through MCP and "
    "maps it to the theme structure, another audits the markup against the project&#8217;s "
    "conventions (naming, file structure, semantics and accessibility). They produce the first "
    "version and the first review; what stays and what gets fixed is my call.")


# ── Los cuatro CV ───────────────────────────────────────────────────────────

def frontend_es():
    return "".join([
        "<h2>Perfil</h2>",
        "<p>Frontend Developer con más de cinco años construyendo interfaces de e-commerce sobre "
        "Magento 2 / Adobe Commerce para marcas líderes del retail en Latinoamérica, dentro de una "
        "trayectoria de doce años en diseño digital.</p>",
        "<p>Trabajo con el cliente desde la definición: diseño la interfaz en Figma, la programo y "
        "la reviso con agentes propios en Claude Code, conectados a Figma por MCP. Sin "
        "traspaso entre diseño y desarrollo, y trabajando con el equipo y el cliente en cada "
        "etapa.</p>",
        "<p>Adobe Certified Expert: Adobe Commerce Front End Developer.</p>",
        "<h2>Habilidades</h2>",
        habilidades([
            ("Frontend", "HTML5, CSS3, LESS, JavaScript, diseño responsive, arquitectura de "
             "componentes, accesibilidad, optimización de performance, compatibilidad "
             "cross-browser y cross-device"),
            ("E-commerce", "Magento 2 / Adobe Commerce, sistemas de theming y overrides, layout "
             "XML, templates phtml, PageBuilder, Adobe Commerce Cloud"),
            ("Diseño", "Figma, UI/UX, sistemas de diseño y UI kits, guías de estilo, identidad "
             "gráfica, Photoshop, Illustrator, modelado 3D"),
            ("IA aplicada", "Claude Code, agentes de IA propios, skills, MCP (Model Context "
             "Protocol) de Figma"),
            ("Herramientas", "Git, GitLab, Jira, Grunt, Chrome DevTools, Lighthouse"),
            ("Equipo", "Liderazgo de un equipo de tres frontends, sprints en Jira, revisión de "
             "entregas, trabajo directo con clientes"),
            ("Estudiando", "React"),
            ("Idiomas", IDIOMA_ES),
        ]),
        "<h2>Experiencia</h2>",
        puesto("Improntus", "Jul 2021 – Ago 2026 · 5 años", "Frontend Developer",
               "Agencia multinacional de desarrollo e-commerce.", [
            "Desarrollé el frontend de <b>más de 20 tiendas de e-commerce</b> para marcas líderes "
            "del retail de Argentina, Brasil, Chile, Perú, México y Colombia (Kosiuko, Bensimon, "
            "Vitamina, Uma, Sole y Granado, entre otras): home, landings, listados y fichas de "
            "producto, minicarrito, carrito, checkout y navegación, en desktop, mobile y todos los "
            "breakpoints intermedios.",
            "Para <b>New Balance Chile</b> (tienda oficial de la marca en el país) y para "
            "<b>Sparta</b> desarrollé el theme completo desde cero, y quedé a cargo del frontend de "
            "las cinco tiendas del ecosistema (New Balance, Sparta, Head, Speedo y Trek) sobre una "
            "base de código compartida. En Head, Speedo y Trek trabajé sobre el theme heredado de "
            "la agencia anterior, adaptándolo a la infraestructura nueva del sitio y aplicando las "
            "mejoras transversales.",
            "Trabajé sobre la arquitectura de theming de Magento (templates phtml, layout XML y "
            "estilos en LESS), integré y personalicé módulos propios y de terceros (checkout, "
            "medios de envío, recomendadores y constructores de página) y desarrollé módulos a "
            "medida para el panel de administración, para que el cliente pudiera editar los "
            "contenidos sin depender del equipo de desarrollo.",
            "Diseñé en <b>Figma</b> la interfaz de New Balance Chile y participé del diseño de "
            "Sparta, desde la definición con el cliente hasta la puesta en producción. Armé los "
            "<b>UI kits</b> de los proyectos (botones, inputs, selects, cards, tipografía, paleta y "
            "espaciados) como fuente única entre diseño y desarrollo.",
            "Creé el <b>theme base propio de la agencia</b>: un reemplazo del theme por defecto de "
            "la plataforma, construido para reducir los tiempos de maquetado de todo el equipo de "
            "frontend. Simplifiqué el sistema de variables, incorporé Grunt webfonts para las "
            "tipografías de iconos custom y corregí errores nativos de la plataforma que el equipo "
            "venía resolviendo caso por caso.",
            "Lideré ese proyecto con un equipo de tres frontends: definí el alcance, generé y "
            "distribuí las tareas por sprints en Jira, expliqué los objetivos a cada integrante y "
            "revisé las entregas, mientras tomaba en paralelo tareas de maquetado.",
            "Coordiné las auditorías de frontend con las que el área comercial sustentaba sus "
            "propuestas: definí el alcance (performance, responsive, accesibilidad y calidad de "
            "código), repartí las auditorías, revisé y edité cada entrega y las elevé a la "
            "dirección. Se hicieron 42: 18 de potenciales clientes y 24 de la cartera existente.",
            IA_IMPRONTUS_ES,
        ], "<b>Sitios desarrollados desde cero:</b> newbalance.cl · sparta.cl"),
        PAGOTIC_ES(),
        puesto("Inmental Interactive", "Nov 2016 – Jun 2020 · 3 años 8 meses",
               "Diseñador UI y Modelador 3D",
               "Agencia de publicidad BTL. Activaciones de marca en eventos, shoppings y exposiciones.", [
            "Diseñé el sitio de recaudación de fondos y concientización de <b>UNICEF</b> con "
            "enfoque mobile first: un flujo de donación simple y transparente, con montos "
            "preestablecidos y opción de donación recurrente, y un libro de actividades "
            "descargable entregado como regalo a los donantes.",
            "Diseñé aplicaciones móviles y, para <b>Multishan</b> (España), una plataforma de "
            "exposiciones virtuales y la interfaz de su terminal de autoservicio de comidas rápidas.",
            "Diseñé las interfaces de los juegos con los que las marcas captaban bases de datos en "
            "eventos y shoppings, sobre pantallas táctiles, realidad aumentada y virtual.",
        ], "<b>Clientes:</b> Mercado Libre · UNICEF · Multishan (España) · Colgate · Puma · "
           "Sancor · Nutrilon, entre otros"),
        GREENZAP_ES([
            "Diseñé identidad de marca, folletería y piezas gráficas para retail y consumo, y "
            "piezas audiovisuales publicitarias, incluidos comerciales de televisión.",
        ]),
        "<h2>Proyecto reciente</h2>",
        puesto("Relay: landing de gestión de proveedores", "2026",
               "Desafío de diseño web para Avature",
               "Landing B2B para que áreas de Compras y Operaciones pidan una demo.", [
            "Diseñé directamente en un prototipo funcional en código: definía la estructura y qué "
            "tenía que mostrar cada recurso, <b>Claude Code</b> lo implementaba y yo corregía en el "
            "navegador. Después llevé el sistema a Figma con el <b>MCP de Figma</b>: 19 variables "
            "de color con los nombres del CSS, modos Desktop y Mobile y componentes de formulario "
            "con sus seis estados.",
            "Escribí <b>cuatro agentes revisores</b> (heurísticas, accesibilidad WCAG 2.2 AA, UX "
            "writing y cumplimiento del brief). Solo informan: evalué cada hallazgo y corregí, "
            "entre otras cosas, el foco que no volvía al cerrar el formulario y un filtro de "
            "correos que bloqueaba dominios de empresas.",
        ], "<b>Sitio:</b> aguscamps.github.io/relay"),
        "<h2>Formación y certificaciones</h2>",
        formacion([CERT_ES, UX_ES, JS_ES, LIC_ES]),
    ])


def frontend_en():
    return "".join([
        "<h2>Profile</h2>",
        "<p>Frontend Developer with over five years building e-commerce interfaces on Magento 2 / "
        "Adobe Commerce for leading retail brands across Latin America, within a twelve-year "
        "career in digital design.</p>",
        "<p>I work with the client from the definition stage: I design the interface in Figma, "
        "code it and review it with my own agents in Claude Code, connected to Figma through MCP. "
        "No handoff between design and development, and working with the team and the client at "
        "every stage.</p>",
        "<p>Adobe Certified Expert: Adobe Commerce Front End Developer.</p>",
        "<h2>Skills</h2>",
        habilidades([
            ("Frontend", "HTML5, CSS3, LESS, JavaScript, responsive design, component "
             "architecture, accessibility, performance optimisation, cross-browser and "
             "cross-device compatibility"),
            ("E-commerce", "Magento 2 / Adobe Commerce, theming systems and overrides, layout "
             "XML, phtml templates, PageBuilder, Adobe Commerce Cloud"),
            ("Design", "Figma, UI/UX, design systems and UI kits, style guides, visual identity, "
             "Photoshop, Illustrator, 3D modelling"),
            ("Applied AI", "Claude Code, custom AI agents, skills, Figma MCP (Model Context "
             "Protocol)"),
            ("Tools", "Git, GitLab, Jira, Grunt, Chrome DevTools, Lighthouse"),
            ("Teamwork", "Led a team of three frontend developers, sprints in Jira, reviewing "
             "deliverables, working directly with clients"),
            ("Studying", "React"),
            ("Languages", IDIOMA_EN),
        ]),
        "<h2>Experience</h2>",
        puesto("Improntus", "Jul 2021 – Aug 2026 · 5 years", "Frontend Developer",
               "Multinational e-commerce development agency.", [
            "Built the frontend of <b>more than 20 e-commerce stores</b> for leading retail brands "
            "in Argentina, Brazil, Chile, Peru, Mexico and Colombia (Kosiuko, Bensimon, Vitamina, "
            "Uma, Sole and Granado, among others): home, landing pages, product listings and detail "
            "pages, minicart, cart, checkout and navigation, across desktop, mobile and every "
            "intermediate breakpoint.",
            "For <b>New Balance Chile</b> (the brand&#8217;s official store in the country) and "
            "<b>Sparta</b> I built the complete theme from scratch, and took ownership of the "
            "frontend for the ecosystem&#8217;s five stores (New Balance, Sparta, Head, Speedo and "
            "Trek) on a shared codebase. For Head, Speedo and Trek I worked on the theme inherited "
            "from the previous agency, adapting it to the site&#8217;s new infrastructure and "
            "rolling out the shared improvements.",
            "Worked across Magento&#8217;s theming architecture (phtml templates, layout XML and "
            "LESS styles), integrated and customised in-house and third-party modules (checkout, "
            "shipping methods, product recommenders and page builders) and developed custom admin "
            "modules so the client could edit site content without depending on the development "
            "team.",
            "Designed the New Balance Chile interface in <b>Figma</b> and contributed to "
            "Sparta&#8217;s design, from client definition to production release. Built the "
            "projects&#8217; <b>UI kits</b> (buttons, inputs, selects, cards, typography, palette "
            "and spacing) as the single source of truth between design and development.",
            "Created the <b>agency&#8217;s own base theme</b>: a replacement for the platform&#8217;s "
            "default theme, built to cut markup time across the entire frontend team. I simplified "
            "the variable system, brought in Grunt webfonts for custom icon typefaces and fixed "
            "native platform bugs the team had been working around project by project.",
            "Led that project with a team of three frontend developers: defined the scope, created "
            "and distributed sprint tasks in Jira, walked each member through the goals and "
            "reviewed deliverables, while taking on markup work in parallel.",
            "Coordinated the frontend audits the sales team used to back its proposals: defined the "
            "scope (performance, responsive, accessibility and code quality), distributed them, "
            "reviewed and edited every deliverable and escalated them to management. 42 were "
            "completed: 18 for prospects and 24 for the existing client base.",
            IA_IMPRONTUS_EN,
        ], "<b>Sites built from scratch:</b> newbalance.cl · sparta.cl"),
        PAGOTIC_EN(),
        puesto("Inmental Interactive", "Nov 2016 – Jun 2020 · 3 years 8 months",
               "UI Designer and 3D Modeler",
               "BTL advertising agency. Brand activations at events, shopping malls and trade shows.", [
            "Designed <b>UNICEF</b>&#8217;s fundraising and awareness site with a mobile-first "
            "approach: a simple, transparent donation flow with preset amounts and the option of "
            "recurring donations, plus a downloadable activity book given to donors as a gift.",
            "Designed mobile applications and, for <b>Multishan</b> (Spain), a virtual exhibitions "
            "platform and the interface of its fast-food self-ordering terminal.",
            "Designed the interfaces of the games brands used to capture user databases at events "
            "and malls, on touch screens, augmented and virtual reality.",
        ], "<b>Clients:</b> Mercado Libre · UNICEF · Multishan (Spain) · Colgate · Puma · Sancor "
           "· Nutrilon, among others"),
        GREENZAP_EN([
            "Designed brand identity, brochures and print collateral for retail and consumer "
            "brands, as well as advertising assets including television commercials.",
        ]),
        "<h2>Recent project</h2>",
        puesto("Relay: vendor management landing page", "2026",
               "Web design challenge for Avature",
               "B2B landing page to get Procurement and Operations teams to request a demo.", [
            "Designed directly in a working code prototype: I set the structure and what each "
            "visual had to show, <b>Claude Code</b> built it and I corrected it in the browser. "
            "Then I took the system into Figma through the <b>Figma MCP</b>: 19 colour variables "
            "named as in the CSS, Desktop and Mobile modes, and form components with their six "
            "states.",
            "Wrote <b>four reviewer agents</b> (heuristics, WCAG 2.2 AA accessibility, UX writing "
            "and compliance with the brief). They only report: I judged every finding and fixed, "
            "among other things, focus that did not return when the form closed and an email "
            "filter that blocked company domains.",
        ], "<b>Site:</b> aguscamps.github.io/relay"),
        "<h2>Education and certifications</h2>",
        formacion([CERT_EN, UX_EN, JS_EN, LIC_EN]),
    ])


def diseno_es():
    return "".join([
        "<h2>Perfil</h2>",
        "<p>Diseñador de interfaces con doce años de trayectoria en diseño digital, especializado "
        "en e-commerce y producto web para marcas líderes del retail en Latinoamérica. Licenciado "
        "en Diseño Gráfico y Comunicación Visual.</p>",
        "<p>También soy desarrollador frontend: diseño en Figma y llevo la interfaz a producción "
        "yo mismo, así que sé qué es implementable antes de proponerlo. Pruebo cada decisión en un "
        "prototipo funcional en código, con Claude Code y el MCP de Figma, y cuatro agentes "
        "propios revisan heurísticas, accesibilidad, textos y brief. Qué se aplica lo decido yo.</p>",
        "<p>Adobe Certified Expert: Adobe Commerce Front End Developer.</p>",
        "<h2>Habilidades</h2>",
        habilidades([
            ("Diseño", "Diseño de interfaces web y de e-commerce, UX, proto-personas, "
             "arquitectura de contenido, prototipado, sistemas de diseño y UI kits, guías de "
             "estilo, diseño responsive, accesibilidad (WCAG 2.2 AA), heurísticas de Nielsen, UX "
             "writing, identidad de marca, diseño editorial"),
            ("Herramientas", "Figma, Photoshop, Illustrator, After Effects, modelado e impresión 3D"),
            ("Implementación", "HTML5, CSS3, LESS, JavaScript, Magento 2 / Adobe Commerce, "
             "sistemas de theming, compatibilidad cross-browser y cross-device"),
            ("IA aplicada", "Claude Code, agentes de IA propios que revisan heurísticas, "
             "accesibilidad y UX writing, skills, MCP (Model Context Protocol) de Figma"),
            ("Equipo", "Liderazgo de un equipo de tres frontends, sprints en Jira, revisión de "
             "entregas, trabajo directo con clientes"),
            ("Estudiando", "React"),
            ("Idiomas", IDIOMA_ES),
        ]),
        "<h2>Experiencia</h2>",
        puesto("Improntus", "Jul 2021 – Ago 2026 · 5 años", "Diseñador UI y Frontend Developer",
               "Agencia multinacional de desarrollo e-commerce.", [
            "Diseñé en <b>Figma</b> las interfaces y los flujos de e-commerce de los proyectos de "
            "la agencia, cubriendo el ciclo completo desde la definición con el cliente hasta la "
            "puesta en producción.",
            "Diseñé la interfaz de <b>New Balance Chile</b> (tienda oficial de la marca en el país) "
            "y participé del diseño de <b>Sparta</b>, y desarrollé ambos sitios desde cero: de "
            "Figma a producción.",
            "Armé los <b>UI kits</b> de los proyectos (botones, inputs, selects, cards, tipografía, "
            "paleta y espaciados), usados como fuente única de verdad entre diseño y desarrollo.",
            "Desarrollé el frontend de <b>más de 20 tiendas de e-commerce</b> para marcas líderes "
            "del retail de Argentina, Brasil, Chile, Perú, México y Colombia (Kosiuko, Bensimon, "
            "Vitamina, Uma, Sole y Granado, entre otras), lo que me permite diseñar sabiendo qué es "
            "implementable y a qué costo.",
            "Quedé a cargo del frontend de las cinco tiendas del ecosistema Sparta (Chile): New "
            "Balance, Sparta, Head, Speedo y Trek, sobre una base de código compartida.",
            "Creé el <b>theme base propio de la agencia</b> para reducir los tiempos de maquetado "
            "del equipo, y lideré ese proyecto con un equipo de tres frontends.",
            "Coordiné las auditorías de frontend con las que el área comercial sustentaba sus "
            "propuestas (performance, responsive, accesibilidad y calidad de código): repartí las "
            "auditorías, revisé cada entrega y las elevé a la dirección. Se hicieron 42.",
            IA_IMPRONTUS_ES,
        ], "<b>Sitios diseñados y desarrollados desde cero:</b> newbalance.cl · sparta.cl"),
        PAGOTIC_ES(),
        puesto("Inmental Interactive", "Nov 2016 – Jun 2020 · 3 años 8 meses",
               "Diseñador UI y Modelador 3D",
               "Agencia de publicidad BTL. Activaciones de marca en eventos, shoppings y exposiciones.", [
            "Diseñé el sitio de recaudación de fondos y concientización de <b>UNICEF</b> con "
            "enfoque mobile first: un flujo de donación simple y transparente, con montos "
            "preestablecidos y opción de donación recurrente. Diseñé además un libro de "
            "actividades descargable e imprimible entregado como regalo a los donantes.",
            "Diseñé para <b>Multishan</b> (España) una plataforma de exposiciones virtuales "
            "navegables, creada durante la pandemia para reemplazar los eventos presenciales: salas "
            "recorribles por puntos interactivos, con los stands de cada marca. También diseñé la "
            "interfaz de una terminal de autoservicio de comidas rápidas.",
            "Diseñé aplicaciones móviles para clientes de distintos rubros, entre ellas la de un "
            "laboratorio, con recordatorio de tomas y recomendaciones de dieta.",
            "Diseñé las interfaces de los juegos interactivos con los que las marcas captaban bases "
            "de datos en eventos y shoppings, sobre pantallas táctiles, realidad aumentada y "
            "realidad virtual. Modelé en 3D los stands y exhibidores, y diseñé las gráficas de "
            "cada evento.",
        ], "<b>Clientes:</b> Mercado Libre · Multishan (España) · UNICEF · Colgate · Hisense · "
           "Puma · Sedal · Nutrilon · Sancor · Whiskas"),
        GREENZAP_ES([
            "Diseñé identidad de marca (logotipos y manuales de marca), folletería y piezas "
            "gráficas para mueblerías y casas de electrodomésticos.",
            "Produje piezas audiovisuales publicitarias, incluidos comerciales para televisión.",
        ]),
        "<h2>Proyecto reciente</h2>",
        puesto("Relay: landing de gestión de proveedores", "2026",
               "Desafío de diseño web para Avature",
               "Landing B2B para que áreas de Compras y Operaciones pidan una demo.", [
            "Sin investigación con usuarios, armé dos <b>proto-personas</b> a partir del "
            "relevamiento con marketing y ordené la página según las preguntas de quien decide la "
            "compra: las integraciones van antes que el producto porque «¿tengo que cambiar "
            "todo?» es la objeción que más frena. Revisé la competencia (SAP Ariba, Coupa, Ivalua "
            "y JAGGAER) y reduje el formulario a seis campos.",
            "Diseñé y probé en un prototipo funcional en código con <b>Claude Code</b>, y llevé el "
            "sistema a Figma con el <b>MCP de Figma</b>. Cuatro agentes propios revisaron "
            "heurísticas, accesibilidad WCAG 2.2 AA, UX writing y brief; evalué cada hallazgo. "
            "Dejé definida la métrica (pedidos de demo) y cinco hipótesis para validar.",
        ], "<b>Sitio:</b> aguscamps.github.io/relay"),
        "<h2>Formación y certificaciones</h2>",
        formacion([LIC_ES, UX_ES, JS_ES, CERT_ES]),
    ])


def diseno_en():
    return "".join([
        "<h2>Profile</h2>",
        "<p>Interface designer with twelve years in digital design, specialised in e-commerce and "
        "web products for leading retail brands across Latin America. BA in Graphic Design and "
        "Visual Communication.</p>",
        "<p>I am also a frontend developer: I design in Figma and take the interface to "
        "production myself, so I know what is buildable before I propose it. I test each decision "
        "in a working code prototype, with Claude Code and the Figma MCP, and four agents of my "
        "own review heuristics, accessibility, copy and the brief. What gets applied is my call.</p>",
        "<p>Adobe Certified Expert: Adobe Commerce Front End Developer.</p>",
        "<h2>Skills</h2>",
        habilidades([
            ("Design", "Web and e-commerce interface design, UX, proto-personas, content "
             "architecture, prototyping, design systems and UI kits, style guides, responsive "
             "design, accessibility (WCAG 2.2 AA), Nielsen heuristics, UX writing, brand identity, "
             "editorial design"),
            ("Tools", "Figma, Photoshop, Illustrator, After Effects, 3D modelling and printing"),
            ("Implementation", "HTML5, CSS3, LESS, JavaScript, Magento 2 / Adobe Commerce, "
             "theming systems, cross-browser and cross-device compatibility"),
            ("Applied AI", "Claude Code, custom AI agents that review heuristics, accessibility "
             "and UX writing, skills, Figma MCP (Model Context Protocol)"),
            ("Teamwork", "Led a team of three frontend developers, sprints in Jira, reviewing "
             "deliverables, working directly with clients"),
            ("Studying", "React"),
            ("Languages", IDIOMA_EN),
        ]),
        "<h2>Experience</h2>",
        puesto("Improntus", "Jul 2021 – Aug 2026 · 5 years", "UI Designer and Frontend Developer",
               "Multinational e-commerce development agency.", [
            "Designed the e-commerce interfaces and flows of the agency&#8217;s projects in "
            "<b>Figma</b>, covering the full cycle from client definition to production release.",
            "Designed the <b>New Balance Chile</b> interface (the brand&#8217;s official store in "
            "the country), contributed to <b>Sparta</b>&#8217;s design, and built both sites from "
            "scratch: from Figma to production.",
            "Built the projects&#8217; <b>UI kits</b> (buttons, inputs, selects, cards, typography, "
            "palette and spacing), used as the single source of truth between design and "
            "development.",
            "Built the frontend of <b>more than 20 e-commerce stores</b> for leading retail brands "
            "in Argentina, Brazil, Chile, Peru, Mexico and Colombia (Kosiuko, Bensimon, Vitamina, "
            "Uma, Sole and Granado, among others), which lets me design knowing what is buildable "
            "and at what cost.",
            "Took ownership of the frontend for the five stores of the Sparta ecosystem (Chile): "
            "New Balance, Sparta, Head, Speedo and Trek, on a shared codebase.",
            "Created the <b>agency&#8217;s own base theme</b> to cut markup time across the team, "
            "and led that project with a team of three frontend developers.",
            "Coordinated the frontend audits the sales team used to back its proposals "
            "(performance, responsive, accessibility and code quality): distributed them, reviewed "
            "every deliverable and escalated them to management. 42 were completed.",
            IA_IMPRONTUS_EN,
        ], "<b>Sites designed and built from scratch:</b> newbalance.cl · sparta.cl"),
        PAGOTIC_EN(),
        puesto("Inmental Interactive", "Nov 2016 – Jun 2020 · 3 years 8 months",
               "UI Designer and 3D Modeler",
               "BTL advertising agency. Brand activations at events, shopping malls and trade shows.", [
            "Designed <b>UNICEF</b>&#8217;s fundraising and awareness site with a mobile-first "
            "approach: a simple, transparent donation flow with preset amounts and the option of "
            "recurring donations. I also designed a downloadable, printable activity book given to "
            "donors as a gift.",
            "Designed for <b>Multishan</b> (Spain) a navigable virtual exhibitions platform, built "
            "during the pandemic to replace in-person events: rooms explored through interactive "
            "hotspots, holding each brand&#8217;s stand. For the same client I also designed the "
            "interface of a fast-food self-ordering terminal.",
            "Designed mobile applications for clients across different industries, including one "
            "for a pharmaceutical lab with medication reminders and diet recommendations.",
            "Designed the interfaces of the interactive games brands used to capture user databases "
            "at events and shopping malls, on touch screens, augmented and virtual reality. "
            "3D-modelled the stands and displays, and designed the graphics for each event.",
        ], "<b>Clients:</b> Mercado Libre · Multishan (Spain) · UNICEF · Colgate · Hisense · Puma "
           "· Sedal · Nutrilon · Sancor · Whiskas"),
        GREENZAP_EN([
            "Designed brand identity (logos and brand guidelines), brochures and print collateral "
            "for furniture and home appliance retailers.",
            "Produced advertising assets, including television commercials.",
        ]),
        "<h2>Recent project</h2>",
        puesto("Relay: vendor management landing page", "2026",
               "Web design challenge for Avature",
               "B2B landing page to get Procurement and Operations teams to request a demo.", [
            "With no user research, I built two <b>proto-personas</b> from the discovery session "
            "with marketing and ordered the page by the questions of the people who decide the "
            "purchase: integrations come before the product because &#8220;do I have to change "
            "everything?&#8221; is the objection that stalls the most. I reviewed competitors (SAP "
            "Ariba, Coupa, Ivalua and JAGGAER) and cut the form down to six fields.",
            "Designed and tested in a working code prototype with <b>Claude Code</b>, and took the "
            "system into Figma through the <b>Figma MCP</b>. Four agents of my own reviewed "
            "heuristics, WCAG 2.2 AA accessibility, UX writing and the brief; I judged every "
            "finding. I set the metric (demo requests) and five hypotheses to validate.",
        ], "<b>Site:</b> aguscamps.github.io/relay"),
        "<h2>Education and certifications</h2>",
        formacion([LIC_EN, UX_EN, JS_EN, CERT_EN]),
    ])


CVS = {
    "CV-Agustin-Campos-ES": ("es", "Frontend Developer · Magento 2 / Adobe Commerce · Diseñador UI/UX",
                             "aguscamps.github.io/portfolio", frontend_es),
    "CV-Agustin-Campos-EN": ("en", "Frontend Developer · Magento 2 / Adobe Commerce · UI/UX Designer",
                             "aguscamps.github.io/portfolio/en", frontend_en),
    "CV-Agustin-Campos-Diseno-ES": ("es", "Diseñador UI/UX · Interfaces web y e-commerce · Frontend Developer",
                                    "aguscamps.github.io/portfolio/diseno", diseno_es),
    "CV-Agustin-Campos-Diseno-EN": ("en", "UI/UX Designer · Web and e-commerce interfaces · Frontend Developer",
                                    "aguscamps.github.io/portfolio/en/diseno", diseno_en),
}


# ── Cartas de presentación ─────────────────────────────────────────────────
# Salen en cv/, junto a los CV, y se descargan desde aguscamps.github.io/portfolio/cv/
# (página sin enlaces ni indexación). El primer párrafo es el que se adapta a cada
# aviso (empresa, puesto y por qué).

CARTA_CSS = """
.carta { font-size: 10pt; line-height: 1.6; max-width: 165mm; }
.carta p { margin: 0 0 9pt; }
.carta .firma { margin-top: 16pt; }
.carta .firma b { display: block; color: #123c4a; }
"""

CARTAS = {
    "Carta-Agustin-Campos-ES": ("es", "Diseñador UI/UX y Frontend Developer · Magento 2 / Adobe Commerce",
                                "aguscamps.github.io/portfolio", [
        "Estimado equipo de selección:",
        "Me dirijo a ustedes para presentar mi candidatura. Soy diseñador UI/UX y desarrollador "
        "frontend, con doce años de trayectoria en diseño digital y los últimos cinco dedicados a "
        "e-commerce sobre Magento 2 / Adobe Commerce.",
        "En Improntus desarrollé el frontend de más de veinte tiendas para marcas del retail de "
        "Argentina, Brasil, Chile, Perú, México y Colombia. Para New Balance Chile y Sparta diseñé "
        "la interfaz en Figma y desarrollé el theme desde cero, desde la definición con el cliente "
        "hasta la puesta en producción. También creé el theme base de la agencia para reducir los "
        "tiempos de maquetado de todo el equipo.",
        "Trabajo sin traspaso entre diseño y desarrollo: la misma persona que define la interfaz "
        "la lleva a código, de modo que cada decisión se toma sabiendo qué es implementable. Uso "
        "Claude Code con agentes propios, conectados a Figma por MCP, para la primera versión y la "
        "primera revisión; qué queda y qué se corrige lo decido yo. Un ejemplo reciente es Relay, "
        "una landing B2B que diseñé como desafío para Avature: la probé en un prototipo funcional "
        "en código y, antes de entregarla, cuatro agentes que escribí la revisaron contra las "
        "heurísticas de Nielsen, WCAG 2.2 AA, pautas de UX writing y el brief.",
        "Cubrir las dos etapas no significa trabajar aislado. En Improntus lideré el desarrollo del "
        "theme base con un equipo de tres frontends: definí el alcance, repartí las tareas por "
        "sprints, expliqué los objetivos a cada integrante y revisé sus entregas. También coordiné "
        "las 42 auditorías de frontend con las que el área comercial sustentaba sus propuestas, "
        "repartidas entre el equipo. Explicarle una decisión de diseño a un desarrollador, o una "
        "limitación técnica a un cliente, es parte del trabajo.",
        "Soy Adobe Certified Expert: Adobe Commerce Front End Developer y tengo nivel de inglés B2. "
        "En mi portfolio, aguscamps.github.io/portfolio, están los casos con el detalle de cada "
        "proceso.",
        "Quedo a disposición para conversar sobre cómo puedo aportar a su equipo.",
    ], "Saludos cordiales,"),
    "Carta-Agustin-Campos-EN": ("en", "UI/UX Designer and Frontend Developer · Magento 2 / Adobe Commerce",
                                "aguscamps.github.io/portfolio/en", [
        "Dear Hiring Team,",
        "I am writing to apply for a position with your team. I am a UI/UX designer and frontend "
        "developer with twelve years in digital design, the last five focused on e-commerce on "
        "Magento 2 / Adobe Commerce.",
        "At Improntus I built the frontend of more than twenty stores for retail brands in "
        "Argentina, Brazil, Chile, Peru, Mexico and Colombia. For New Balance Chile and Sparta I "
        "designed the interface in Figma and built the theme from scratch, from client definition "
        "to production release. I also created the agency&#8217;s base theme to cut markup time "
        "across the whole team.",
        "I work with no handoff between design and development: the person who defines the "
        "interface is the one who codes it, so every decision is made knowing what is buildable. "
        "I use Claude Code with my own agents, connected to Figma through MCP, for the first "
        "version and the first review; what stays and what gets fixed is my call. A recent example "
        "is Relay, a B2B landing page I designed as a challenge for Avature: I tested it in a "
        "working code prototype and, before delivery, four agents I wrote reviewed it against "
        "Nielsen&#8217;s heuristics, WCAG 2.2 AA, UX writing guidelines and the brief.",
        "Covering both stages does not mean working in isolation. At Improntus I led the base "
        "theme build with a team of three frontend developers: I defined the scope, split the "
        "work into sprints, walked each member through the goals and reviewed their deliverables. "
        "I also coordinated the 42 frontend audits the sales team used to back its proposals, "
        "distributed across the team. Explaining a design decision to a developer, or a "
        "technical constraint to a client, is part of the job.",
        "I am an Adobe Certified Expert: Adobe Commerce Front End Developer, and my English is at "
        "B2 level. My portfolio, aguscamps.github.io/portfolio/en, walks through each case and its "
        "process.",
        "I would welcome the chance to talk about how I can contribute to your team.",
    ], "Kind regards,"),
}


def armar_cartas():
    salida = os.path.join(RAIZ, "cv")
    os.makedirs(salida, exist_ok=True)
    for nombre, (lang, rol, web, parrafos, cierre) in CARTAS.items():
        cuerpo = ('<div class="carta">' + "".join(f"<p>{p}</p>" for p in parrafos) +
                  f'<p class="firma">{cierre}<b>Agustín Campos</b></p></div>')
        html = PLANTILLA.format(lang=lang, titulo="Agustín Campos · Carta", css=CSS + CARTA_CSS,
                                rol=rol, web=web, cuerpo=cuerpo)
        ruta = os.path.join(AQUI, "html", nombre + ".html")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(html)
        pdf = os.path.join(salida, nombre + ".pdf")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", "--virtual-time-budget=3000",
                        f"--print-to-pdf={pdf}", "file://" + ruta],
                       check=True, capture_output=True)
        print("ok", pdf)


def main(filtro=None):
    os.makedirs(os.path.join(AQUI, "html"), exist_ok=True)
    for nombre, (lang, rol, web, cuerpo) in CVS.items():
        if filtro and filtro not in nombre.lower():
            continue
        html = PLANTILLA.format(lang=lang, titulo="Agustín Campos · CV", css=CSS, rol=rol,
                                web=web, cuerpo=cuerpo())
        ruta = os.path.join(AQUI, "html", nombre + ".html")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(html)
        pdf = os.path.join(RAIZ, "cv", nombre + ".pdf")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", "--virtual-time-budget=3000",
                        f"--print-to-pdf={pdf}", "file://" + ruta],
                       check=True, capture_output=True)
        print("ok", pdf)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    if arg == "cartas":
        armar_cartas()
    else:
        main(arg)
        if arg is None:
            armar_cartas()
