"""Genera el informe a partir de los resultados existentes. Requiere reportlab."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/Informe_NexoPlay_Avance_Semantico.pdf'
REPORT=json.loads((ROOT/'resultados/validacion.json').read_text(encoding='utf-8'))
W,H=A4
INK=colors.HexColor('#172B45')
MUTED=colors.HexColor('#52657A')
BLUE=colors.HexColor('#244B75')
PALE=colors.HexColor('#EEF3F8')
M=43
CW=W-2*M
c=canvas.Canvas(str(OUT),pagesize=A4)
c.setTitle('NexoPlay - avance semántico')
c.setAuthor('Equipo NexoPlay')
body=ParagraphStyle('body',fontName='Helvetica',fontSize=10,leading=14,textColor=INK,spaceAfter=7)
small=ParagraphStyle('small',parent=body,fontSize=8.4,leading=11)
heading=ParagraphStyle('heading',parent=body,fontName='Helvetica-Bold',fontSize=12,leading=16)
y=0
page=0

def p(value,style=body,gap=7):
    global y
    para=Paragraph(value,style)
    _,h=para.wrap(CW,1000)
    if y-h<48: raise RuntimeError('Contenido fuera del área imprimible')
    para.drawOn(c,M,y-h)
    y-=h+gap

def start(title,subtitle):
    global y,page
    page+=1
    c.setFillColor(BLUE);c.rect(0,H-24,W,24,fill=1,stroke=0)
    c.setFillColor(INK);c.setFont('Helvetica-Bold',21);c.drawString(M,H-66,title)
    c.setFillColor(MUTED);c.setFont('Helvetica',9);c.drawString(M,H-86,subtitle)
    c.setStrokeColor(colors.HexColor('#D6E0EA'));c.line(M,41,W-M,41)
    c.setFont('Helvetica',8);c.drawString(M,27,'NexoPlay | Primera representación semántica | 29/11/2026')
    c.drawRightString(W-M,27,f'{page} / 7')
    y=H-110

def table(headers,rows,widths):
    global y
    cells=[[Paragraph(escape(str(v)),small) for v in headers]]
    cells += [[Paragraph(escape(str(v)),small) for v in row] for row in rows]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('GRID',(0,0),(-1,-1),.45,colors.HexColor('#D2DCE7')),
        ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    _,h=t.wrap(CW,1000)
    if y-h<48:raise RuntimeError('Tabla demasiado larga')
    t.drawOn(c,M,y-h);y-=h+10

def picture(path,maxheight):
    global y
    image=ImageReader(str(path));iw,ih=image.getSize()
    scale=min(CW/iw,maxheight/ih)
    fw,fh=iw*scale,ih*scale
    if y-fh<48:raise RuntimeError('Imagen demasiado larga')
    c.drawImage(image,M+(CW-fw)/2,y-fh,width=fw,height=fh,preserveAspectRatio=True)
    y-=fh+8

def code(value):
    global y
    lines=value.strip().splitlines();h=len(lines)*11+18
    c.setFillColor(PALE);c.roundRect(M,y-h,CW,h,6,fill=1,stroke=0)
    c.setFillColor(INK);c.setFont('Courier',8)
    for i,line in enumerate(lines): c.drawString(M+10,y-16-i*11,line)
    y-=h+10

start('NexoPlay: avance semántico','Ontología, datos RDF y enlaces entre catálogos')
p('<b>Integrantes:</b> Joel Robert Urday Jerí; Rodrigo Infanzon Acosta; Rodrigo Aldair Tineo Huaynacho; Daniel Antonio Casas Soto.',small)
p('<b>Continuidad:</b> se construye la base de conocimiento del recomendador planteado en la semana 13. El avance permite representar videojuegos, consultar sus relaciones e integrar un segundo catálogo. La aplicación web y el modelo de lenguaje quedan para otra etapa.')
p('1. Ontología desarrollada',heading)
p('La ontología inicial se construyó con RDFLib y fue revisada y guardada en Protégé por el equipo. La exportación RDF/XML se entrega como nexoplay.owl y se conserva también en nexoplay.rdf. El Turtle está sincronizado; las pruebas normalizan los textos como xsd:string para comparar ambas serializaciones.',body)
table(['Concepto','Significado'],[
    ('Videojuego','Obra de videojuego digital; los ejemplos son juegos base para PC.'),
    ('Genero','Categoría de jugabilidad; los subgéneros son individuos relacionados.'),
    ('Plataforma','Entorno de ejecución; la muestra utiliza PC con Windows.'),
    ('Desarrollador','Persona u organización que desarrolla un juego.'),
    ('Distribuidor','Persona u organización que lo publica (publisher).'),
    ('ModoDeJuego','Modalidad de participación: individual, multijugador o cooperativa.')],[112,CW-112])
p('Propiedades de objeto',heading)
table(['Propiedad','Dominio -> rango'],[
    ('perteneceAGenero','Videojuego -> Genero'),('disponibleEn','Videojuego -> Plataforma'),
    ('desarrolladoPor','Videojuego -> Desarrollador'),('publicadoPor','Videojuego -> Distribuidor'),
    ('tieneModo','Videojuego -> ModoDeJuego'),('subgeneroDe','Genero -> Genero')],[150,CW-150])
p('<b>Propiedades de datos:</b> identificador, nombre y descripcion (string, dominio general); fechaLanzamiento (date); idSteam (string); idRAWG (integer, opcional y sin valores); familia (string) y sitioWeb (anyURI). Dominios específicos: fecha e identificadores de tienda para Videojuego, familia para Plataforma.',small)
c.showPage()

start('Individuos y datos RDF','Ejemplos concretos y representación en Turtle')
p('2. Individuos creados',heading)
p('Se registran <b>25 individuos distintos</b>: cinco videojuegos, diez géneros, una plataforma, seis desarrolladores y tres modos. Cinco desarrolladores también cumplen el papel de distribuidor utilizando la misma URI; no son individuos adicionales.')
table(['Juego / Steam App ID','Desarrollador(es)','Clasificación local'],[
    ('Hollow Knight / 367520','Team Cherry','Metroidvania; Aventura'),
    ('Celeste / 504230','Maddy Makes Games Inc.; Extremely OK Games, Ltd.','Plataformas de precisión'),
    ('Stardew Valley / 413150','ConcernedApe','Simulación agrícola; Rol'),
    ('Terraria / 105600','Re-Logic','Sandbox; Aventura'),
    ('Portal 2 / 620','Valve','Rompecabezas')],[145,180,CW-325])
p('Todos los juegos de la muestra tienen modo de un jugador. Stardew Valley, Terraria y Portal 2 también tienen las relaciones Multijugador y Cooperativo. Los distribuidores coinciden con sus desarrolladores principales en esta selección.')
p('Los datos básicos se contrastaron con las fichas de Steam. Las fechas corresponden a esas fichas y la clasificación es un vocabulario curado del proyecto, no una taxonomía oficial de Steam. No se presupone que el catálogo contenga todas las características de un juego.',small)
p('3. Representación RDF/Turtle',heading)
p('El archivo datos/nexoplay.ttl incluye clases, propiedades e individuos identificados por URI. El siguiente extracto omite otros atributos y declaraciones por brevedad:')
code('''@prefix nexo: <https://example.org/nexoplay#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

nexo:HollowKnight a owl:NamedIndividual, nexo:Videojuego ;
    nexo:nombre "Hollow Knight"^^xsd:string ;
    nexo:idSteam "367520"^^xsd:string ;
    nexo:disponibleEn nexo:PCWindows ;
    nexo:perteneceAGenero nexo:Metroidvania ;
    nexo:desarrolladoPor nexo:TeamCherry ;
    nexo:tieneModo nexo:UnJugador .

nexo:Metroidvania nexo:subgeneroDe nexo:Plataformas .''')
p('Los espacios example.org son identificadores de ejemplo, no servicios publicados. La procedencia se registra con dcterms:source. Una URL de ficha describe un juego y no se identifica con él mediante owl:sameAs.',small)
c.showPage()

start('Prueba con Python y RDFLib','Carga, consulta, recorrido y edición del grafo')
p('4. Procedimiento y resultados',heading)
p('src/prueba_rdflib.py carga el Turtle, comprueba su isomorfismo con el OWL, recorre las propiedades de Hollow Knight y verifica los tipos explícitos. En una copia añade, recupera y elimina una anotación, comprobando que el grafo original permanece intacto.')
code('''python -m pip install -r requirements.txt
python src/prueba_rdflib.py''')
p('Se ejecutaron cinco consultas SPARQL. Q2 utiliza este patrón; el script declara los prefijos y ejecuta el texto mediante Graph.query:')
code('''SELECT DISTINCT ?nombre WHERE {
  ?juego a nexo:Videojuego ; nexo:nombre ?nombre ;
         nexo:disponibleEn nexo:PCWindows ;
         nexo:tieneModo nexo:Cooperativo .
}
ORDER BY ?nombre''')
table(['Consulta','Resultado observado'],[
    ('Q1: catálogo','5 videojuegos con sus fechas.'),
    ('Q2: cooperativos en PC','Portal 2; Stardew Valley; Terraria.'),
    ('Q3: subgéneros','Celeste; Hollow Knight, recorriendo subgeneroDe*.'),
    ('Q4: relacionados con Hollow Knight','Celeste (Plataformas, Acción); Terraria (Aventura).'),
    ('Q5: integración','0 filas antes del cierre OWL-RL; 2 después.')],[170,CW-170])
picture(ROOT/'docs/capturas/03_python_resumen.png',243)
p('Figura 1. Captura del reporte HTML generado por la ejecución real de Python. Entorno: Python 3.12.14, RDFLib 7.6.0 y OWL-RL 7.6.2. La salida completa se entrega en TXT y JSON.',small,gap=0)
c.showPage()

start('Alineación y enlaces RDF','Correspondencias justificadas con un segundo catálogo de prueba')
p('5. Correspondencias de esquema',heading)
p('El catálogo de prueba usa definiciones diseñadas para coincidir con el vocabulario local. No se atribuye este vocabulario a RAWG o Steam. Las equivalencias expresan igualdad del significado previsto, no una semejanza de nombres.')
table(['Correspondencia','Justificación semántica'],[
    ('Videojuego equivalentClass JuegoDigital','Misma clase de obras de videojuego digital; no incluye fichas o licencias como referentes de ejemplo.'),
    ('Plataforma equivalentClass EntornoEjecucion','Misma clase de entornos donde el juego puede ejecutarse.'),
    ('disponibleEn equivalentProperty compatibleCon','Misma relación dirigida de juego a entorno, con dominios/rangos equivalentes. No expresa crossplay.'),
    ('idSteam equivalentProperty steamAppId','Mismo Steam App ID del juego base, representado como string.')],[205,CW-205])
p('Generación de enlaces de identidad',heading)
table(['Enlace owl:sameAs','Evidencia y alcance'],[
    ('HollowKnight = cat:app367520','Juego base con ID 367520, ficha y metadatos concordantes.'),
    ('Celeste = cat:app504230','Juego base con ID 504230, ficha y metadatos concordantes.'),
    ('PCWindows = cat:WindowsPC','Mismo entorno PC con Windows por definición explícita.')],[205,CW-205])
p('Las identidades se revisan manualmente y los identificadores se contrastan antes del razonamiento. No se define una regla que convierta cualquier coincidencia de identificador o título en identidad. Cada correspondencia lleva una justificación mediante una anotación owl:Axiom.')
p('Demostración de la integración',heading)
p('Python carga explícitamente los dos catálogos y las correspondencias. Primero comprueba las equivalencias sin sameAs. Después ejecuta Q5 sobre la unión: inicialmente hay cero fichas asociadas a las URI locales; tras aplicar el cierre OWL-RL se recuperan las fichas de Hollow Knight y Celeste.')
code('''from owlrl import DeductiveClosure, OWLRL_Semantics
DeductiveClosure(OWLRL_Semantics).expand(grafo_integrado)''')
p(f"El grafo integrado pasa de <b>{REPORT['resumen']['triples_integrados_antes']}</b> a <b>{REPORT['resumen']['triples_integrados_despues']}</b> triples. El cierre incluye consecuencias del vocabulario y de identidad; ese aumento no equivale al número de nuevos videojuegos. RDFLib no aplica automáticamente estas inferencias y la prueba no es un verificador general de consistencia OWL DL.",small)
c.showPage()

start('Revisión en Protégé','Evidencias suministradas por el equipo: clases y relaciones')
p('El equipo abrió y revisó la ontología de NexoPlay en Protégé. Las siguientes capturas muestran la estructura de clases y las propiedades de objeto de la versión entregada.',small)
picture(ROOT/'docs/capturas/06_protege_clases.png',245)
p('Figura 2. Se observan las seis clases del dominio bajo owl:Thing: Desarrollador, Distribuidor, Género, Modo de juego, Plataforma y Videojuego.',small)
picture(ROOT/'docs/capturas/07_protege_propiedades_objeto.png',245)
p('Figura 3. La propiedad desarrolladoPor tiene dominio Videojuego y rango Desarrollador. La lista lateral muestra las seis propiedades de objeto del modelo.',small)
c.showPage()

start('Atributos e individuos','Evidencias suministradas por el equipo en Protégé')
picture(ROOT/'docs/capturas/08_protege_propiedades_datos.png',245)
p('Figura 4. Lista de las ocho propiedades de datos del modelo, entre ellas fechaLanzamiento, idSteam, nombre y descripcion.',small)
picture(ROOT/'docs/capturas/09_protege_individuos.png',245)
p('Figura 5. Los cinco videojuegos aparecen como individuos de Videojuego. Hollow Knight muestra sus relaciones, la fecha de lanzamiento, el identificador Steam y la fuente de procedencia.',small)
p('La revisión documenta la estructura y los datos explícitos visualizados en el editor. La integración entre catálogos y las consecuencias de los enlaces se demuestran mediante OWL-RL desde Python.',small)
c.showPage()

start('Evidencia y acceso a la entrega','Resultados de integración y archivos finales')
picture(ROOT/'docs/capturas/05_python_integracion.png',260)
p('Figura 6. Captura del reporte de ejecución: integración de las fichas del catálogo de prueba mediante OWL-RL. Los resultados completos se conservan en resultados/validacion.json.',small)
p('Revisión completada',heading)
p('Se incorporan las cuatro capturas de Protégé y la exportación guardada por el equipo. Se verificó la conservación de los datos del modelo y se sincronizó el Turtle con la versión revisada. Las instrucciones y los resultados de las pruebas se incluyen en el repositorio.',small)
p('Enlaces a GitHub',heading)
base='https://github.com/DACS-SLL/NexoPlay/blob/main/'
for title,target in [('Ontología OWL','ontologia/nexoplay.owl'),('Datos Turtle','datos/nexoplay.ttl'),('Código Python','src/prueba_rdflib.py'),('Correspondencias RDF','datos/correspondencias.ttl'),('Catálogo de prueba','datos/catalogo_prueba.ttl')]:
    p(f'<link href="{base+target}" color="#244B75">{title}: {target}</link>',small,gap=3)
p('Fuentes consultadas',heading)
p('Fichas oficiales de los juegos en Steam: App ID 367520, 504230, 413150, 105600 y 620. Referencias técnicas: W3C OWL 2 Primer; documentación de RDFLib (carga y SPARQL), OWL-RL y distribución oficial de Protégé 5.6.9. Los enlaces completos y las instrucciones de ejecución están en README.md. Consulta: 29/11/2026.',small)
c.save()
print(OUT)
