"""Genera draw.io editable y PDF a partir del mismo modelo de componentes.

Uso: python scripts/generar_diagramas.py
Requiere reportlab. No modifica los diagramas externos de E1.
"""
from pathlib import Path
import textwrap
import xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'diagramas'
W, H = 1440, 960
PAGES = []


def page(title, note):
    p = {'title': title, 'note': note, 'nodes': [], 'edges': []}
    PAGES.append(p)
    return p


def box(p, key, title, body, x, y, w=230, h=95, kind='component'):
    p['nodes'].append(dict(id=key, title=title, body=body, x=x, y=y, w=w, h=h, kind=kind))


def edge(p, a, b, label, asynchronous=False, route=None):
    p['edges'].append(dict(a=a, b=b, label=label, asynchronous=asynchronous, route=route))


names = ['Usuarios', 'Cronograma', 'Solicitudes y documentos', 'Evaluación y actas', 'Notificaciones']
owners = ['Cuentas y roles', 'Asignaciones y agenda', 'Expediente y archivos', 'Calificaciones y actas', 'Entrega de avisos']
p = page('00 · Contexto de contenedores para las vistas C3',
         'Propuesta MPZ basada en E1 autorizada: reyshadow0/isr701-pfc. No sustituye sus C1/C2 originales.')
box(p, 'web', 'Cliente web / móvil', 'Angular en navegador; RNF-03', 55, 105, 300, 75, 'external')
box(p, 'gateway', 'API Gateway · única entrada', 'Enrutamiento + JWT + rate limit\nSpring Cloud Gateway; RNF-05/06', 500, 105, 440, 90)
edge(p, 'web', 'gateway', 'REST/HTTPS · síncrono')
for i, (name, owner) in enumerate(zip(names, owners)):
    x = 35 + i * 280
    box(p, f's{i}', name, owner + '\nSpring Boot · despliegue independiente', x, 320, 250, 100)
    box(p, f'd{i}', 'PostgreSQL propio', 'Solo el servicio propietario accede', x, 495, 250, 70, 'database')
    edge(p, 'gateway', f's{i}', 'REST · síncrono', route=[(720, 255), (x+125, 255)])
    edge(p, f's{i}', f'd{i}', 'JDBC · síncrono')
box(p, 'bus', 'RabbitMQ · intercambio y colas durables',
    'FechaAsignada: Cronograma -> Solicitudes / Evaluación / Notificaciones\n'
    'EstadoCambiado: Solicitudes -> Cronograma / Notificaciones\n'
    'ActaFirmada: Evaluación -> Notificaciones', 90, 650, 900, 120, 'broker')
box(p, 'minio', 'MinIO · objetos del expediente', 'Solo Solicitudes gestiona sus PDF\nSin acceso directo desde clientes', 1060, 650, 300, 100, 'database')
box(p, 'notes', 'Canales internos y salidas',
    'Evaluación -> Solicitudes: gRPC síncrono (ConsultarSolicitud)\n'
    'Servicios -> RabbitMQ -> consumidores: AMQP asíncrono\n'
    'Solicitudes -> MinIO: API S3 síncrona\n'
    'Notificaciones -> gateway -> web: STOMP/WSS asíncrono\n'
    'Notificaciones -> proveedor de correo: SMTP/TLS en worker', 90, 800, 1270, 95, 'external')

components = [
    [('api','Controlador de autenticación','POST /auth/login; valida entrada'),
     ('auth','Servicio de identidad','Valida credenciales; roles; emite JWT'),
     ('repo','Repositorio de cuentas','Hash de contraseñas; consultas propias')],
    [('api','Controlador de asignaciones','PUT /asignaciones/{id}'),
     ('domain','Gestor de cronograma','Exige presidente y dos miembros; audita cambios'),
     ('repo','Repositorio de agenda','Asignación, fecha, sala, versión, auditoría'),
     ('events','Adaptador de eventos','Publica FechaAsignada; consume EstadoCambiado')],
    [('api','Controlador de expediente','POST/GET /solicitudes; POST /documentos; GET /reportes'),
     ('domain','Gestor de expediente','Versiones; estado; URKUND; permisos'),
     ('repo','Repositorio de solicitudes','Expediente; metadatos; asignación proyectada'),
     ('events','Adaptador de eventos','Publica EstadoCambiado; consume FechaAsignada'),
     ('rpc','Servidor gRPC','ConsultarSolicitud; contrato E1'),
     ('files','Adaptador de archivos','Valida PDF <= 20 MB; objetos privados')],
    [('api','Controlador de evaluación','POST /evaluaciones; POST /actas'),
     ('domain','Gestor de evaluación y actas','Tres notas vigentes; genera acta; auditoría'),
     ('repo','Repositorio académico','Notas y actas permanentes; transacción local'),
     ('events','Adaptador de eventos','Publica ActaFirmada; consume FechaAsignada'),
     ('rpc','Cliente de Solicitudes','Consulta vigente antes de abrir rúbrica')],
    [('api','Controlador de avisos','GET /avisos: solo destinatario autenticado'),
     ('domain','Gestor de entrega','Destinatario; plantilla; idempotencia'),
     ('repo','Repositorio de avisos','Envíos, estado e intentos'),
     ('events','Consumidor AMQP','EstadoCambiado / FechaAsignada / ActaFirmada'),
     ('worker','Worker de avisos','Reintento acotado; correo y avisos web')]
]

for index, cs in enumerate(components):
    p = page(f'{index+1:02} · C3: {names[index]}',
        f'Responsabilidad: {owners[index]}. Componentes propuestos; servicios externos fuera del límite.')
    # El contenedor encierra solo componentes, no sus dependencias externas.
    box(p, 'boundary', f'Contenedor: {names[index]} · Spring Boot',
        'Cada servicio se despliega por separado; su base no se comparte', 210, 160, 1000, 440, 'boundary')
    box(p, 'gateway', 'API Gateway', 'REST interno · JWT validado; el servicio autoriza', 430, 90, 590, 55, 'external')
    coords = {'api': (250,220), 'domain': (590,220), 'repo': (930,220),
              'events':(250,495), 'rpc':(590,495), 'files':(930,495), 'worker':(590,495), 'auth':(590,220)}
    for key, title, body in cs:
        x,y=coords[key]; box(p,key,title,body,x,y,240,100)
    logic = 'auth' if index == 0 else 'domain'
    edge(p,'gateway','api','REST · síncrono')
    edge(p,'api',logic,'Llamada local · síncrona')
    edge(p,logic,'repo','Llamada local · síncrona')
    box(p, 'db', 'PostgreSQL · '+names[index], 'Credencial y datos exclusivos del servicio', 930, 760, 300, 75, 'database')
    edge(p,'repo','db','JDBC · síncrono',route=[(1200,355),(1240,355),(1240,720),(1080,720)])
    if index:
        box(p,'bus','RabbitMQ','Colas durables; ACK; reintento y DLQ',30,760,340,75,'broker')
        edge(p,'events',logic,'Llamada local · síncrona')
        if index != 4:
            edge(p,logic,'events','Evento local a outbox · transacción',route=[(710,385),(370,385)])
            edge(p,'events','bus','AMQP · asíncrono',True)
        edge(p,'bus','events','AMQP · asíncrono',True)
        if index != 4:
            box(p,'outbox','Outbox / inbox en BD propia',
                'Propuesta: mismo commit que dato de negocio;\nrelay confirma broker; deduplicar event_id',430,760,420,90,'external')
    if index == 2:
        box(p,'cronograma','Cronograma externo','Validar asignación vigente\ngRPC propuesto en ADR-004',25,350,170,110,'external')
        edge(p,'domain','cronograma','gRPC · síncrono; acceso vigente',route=[(710,370),(110,370)])
        edge(p,'rpc','domain','Llamada local · síncrona')
        box(p,'evaluation','Evaluación (cliente externo)','ConsultarSolicitud · plazo 5 s',430,630,330,55,'external')
        edge(p,'evaluation','rpc','gRPC · síncrono')
        edge(p,'domain','files','Llamada local · síncrona',route=[(710,410),(1050,410)])
        box(p,'minio','MinIO · bucket privado','Solo Solicitudes administra este almacén',930,620,300,60,'database')
        edge(p,'files','minio','API S3 · síncrona')
    elif index == 3:
        edge(p,'domain','rpc','Llamada local · síncrona')
        box(p,'solicitudes','Solicitudes (servidor externo)','Datos vigentes; no usar caché para URKUND',590,620,340,60,'external')
        edge(p,'rpc','solicitudes','gRPC · síncrono; deadline 5 s')
    elif index == 4:
        edge(p,'domain','worker','Trabajo persistido · asíncrono',True)
        box(p,'mail','Proveedor de correo','Sin documentos ni notas; HU-11',510,760,330,70,'external')
        edge(p,'worker','mail','SMTP/TLS · síncrono dentro del worker')
        box(p,'web','Web a través del gateway','Sesión autenticada; destino por usuario',30,610,350,65,'external')
        edge(p,'worker','web','STOMP/WSS · asíncrono',True,route=[(710,650),(400,650)])


COLORS = {'component':('#E5F1FA','#176299'),'external':('#F1F3F5','#526071'),
          'database':('#EEE8F7','#7651A5'),'broker':('#FFF0D9','#B97517'),
          'boundary':('#FFFFFF','#8092A3')}


def render():
    OUT.mkdir(parents=True, exist_ok=True)
    mx = ET.Element('mxfile',host='app.diagrams.net',version='24.7.17',type='device')
    pdf = canvas.Canvas(str(OUT/'c4-nivel3-componentes.pdf'),pagesize=(W,H))
    pdf.setTitle('FORM-TL-02 | C4 nivel 3 | Equipo MPZ')
    for idx,p in enumerate(PAGES):
        diagram=ET.SubElement(mx,'diagram',id=f'page-{idx}',name=p['title'])
        model=ET.SubElement(diagram,'mxGraphModel',dx=str(W),dy=str(H),grid='1',page='1',pageWidth=str(W),pageHeight=str(H))
        root=ET.SubElement(model,'root'); ET.SubElement(root,'mxCell',id='0'); ET.SubElement(root,'mxCell',id='1',parent='0')
        def cell_node(n):
            fill,stroke=COLORS[n['kind']]
            value=n['title']+'\n'+n['body']
            style=f'rounded=1;whiteSpace=wrap;html=0;fillColor={fill};strokeColor={stroke};fontSize=14;'
            if n['kind']=='boundary': style+='dashed=1;verticalAlign=top;align=left;spacing=12;'
            c=ET.SubElement(root,'mxCell',id=n['id'],value=value,style=style,vertex='1',parent='1')
            ET.SubElement(c,'mxGeometry',x=str(n['x']),y=str(n['y']),width=str(n['w']),height=str(n['h']),attrib={'as':'geometry'})
        title=dict(id='title',title=p['title'],body=p['note'],x=30,y=15,w=1380,h=65,kind='external')
        cell_node(title)
        for n in p['nodes']: cell_node(n)
        nodes={n['id']:n for n in p['nodes']}
        for k,e in enumerate(p['edges']):
            a,b=nodes[e['a']],nodes[e['b']]
            c=ET.SubElement(root,'mxCell',id=f'edge{k}',value=e['label'],source=e['a'],target=e['b'],parent='1',edge='1',style='edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;endArrow=block;fontSize=12;labelBackgroundColor=#FFFFFF;'+('dashed=1;strokeColor=#B97517;' if e['asynchronous'] else 'strokeColor=#526071;'))
            geom=ET.SubElement(c,'mxGeometry',relative='1',attrib={'as':'geometry'})
            if e['route']:
                arr=ET.SubElement(geom,'Array',attrib={'as':'points'})
                for x,y in e['route']: ET.SubElement(arr,'mxPoint',x=str(x),y=str(y))
        # PDF usa las mismas cajas y relaciones del modelo editable.
        pdf.setFillColor(HexColor('#132E45')); pdf.setFont('Helvetica-Bold',23); pdf.drawString(35,H-40,p['title'])
        pdf.setFont('Helvetica',11); pdf.drawString(35,H-62,p['note'])
        for n in p['nodes']:
            fill,stroke=COLORS[n['kind']]; pdf.setFillColor(HexColor(fill));pdf.setStrokeColor(HexColor(stroke))
            if n['kind']=='boundary':pdf.setDash(6,4)
            pdf.roundRect(n['x'],H-n['y']-n['h'],n['w'],n['h'],8,stroke=1,fill=1)
            pdf.setDash();pdf.setFillColor(HexColor('#172D3D'))
            ty=H-n['y']-20;pdf.setFont('Helvetica-Bold',13)
            for line in textwrap.wrap(n['title'],max(22,int(n['w']/7))):pdf.drawString(n['x']+12,ty,line);ty-=16
            pdf.setFont('Helvetica',11)
            for para in n['body'].splitlines():
                for line in textwrap.wrap(para,max(24,int(n['w']/5.8))):pdf.drawString(n['x']+12,ty-4,line);ty-=14
        for e in p['edges']:
            a,b=nodes[e['a']],nodes[e['b']]
            if a['y']==b['y']:
                points=[(a['x']+a['w'],a['y']+a['h']/2),(b['x'],b['y']+b['h']/2)]
            elif a['y']<b['y']:
                points=[(a['x']+a['w']/2,a['y']+a['h'])]+(e['route'] or [])+[(b['x']+b['w']/2,b['y'])]
            else:
                points=[(a['x']+a['w']/2,a['y'])]+(e['route'] or [])+[(b['x']+b['w']/2,b['y']+b['h'])]
            pdf.setStrokeColor(HexColor('#B97517' if e['asynchronous'] else '#526071'));pdf.setLineWidth(1.3)
            if e['asynchronous']: pdf.setDash(5,3)
            path=pdf.beginPath();path.moveTo(points[0][0],H-points[0][1])
            for x,y in points[1:]:path.lineTo(x,H-y)
            pdf.drawPath(path);pdf.setDash()
            x,y=points[-1];px,py=points[-2];dx,dy=x-px,y-py;length=max(1,(dx*dx+dy*dy)**.5);ux,uy=dx/length,dy/length
            arrow=pdf.beginPath();arrow.moveTo(x,H-y);arrow.lineTo(x-8*ux+4*uy,H-(y-8*uy-4*ux));arrow.lineTo(x-8*ux-4*uy,H-(y-8*uy+4*ux));arrow.close();pdf.setFillColor(HexColor('#526071'));pdf.drawPath(arrow,fill=1)
            x1,y1=points[0];x2,y2=points[1];lx=(x1+x2)/2;ly=(y1+y2)/2
            pdf.setFont('Helvetica',9);tw=pdf.stringWidth(e['label'],'Helvetica',9)
            pdf.setFillColor(HexColor('#FFFFFF'));pdf.rect(lx-tw/2-3,H-ly-4,tw+6,13,fill=1,stroke=0)
            pdf.setFillColor(HexColor('#344A59'));pdf.drawCentredString(lx,H-ly,e['label'])
        pdf.setFont('Helvetica',10);pdf.drawString(35,28,'Línea continua: síncrona | Discontinua: asíncrona | Azul: componente | Morado: datos | Naranja: broker')
        pdf.drawRightString(W-35,28,f'Propuesta para revisión · 30/11/2026 · {idx+1}/{len(PAGES)}');pdf.showPage()
    ET.indent(mx); ET.ElementTree(mx).write(OUT/'c4-nivel3-componentes.drawio',encoding='utf-8',xml_declaration=True)
    pdf.save()
    print(f'{len(PAGES)} vistas generadas en {OUT}')


if __name__=='__main__':render()
