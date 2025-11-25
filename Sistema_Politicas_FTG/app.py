import os, csv, json
from io import BytesIO
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

app = Flask(__name__)
app.secret_key = "cambia-esta-clave-por-una-segura"

DATA_DIR = "data"
CSV_FILE = os.path.join(DATA_DIR, "policies.csv")
CSV_FIELDS = [
    "id", "politica", "ftg", "vdom", "descripcion", "sistema",
    "origen", "origen_nombres", "destino", "destino_nombres"
]

# Crear carpeta y archivo si no existen
os.makedirs(DATA_DIR, exist_ok=True)
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()

# Funciones para leer y guardar CSV
def read_df():
    try:
        df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
    except Exception:
        df = pd.DataFrame(columns=CSV_FIELDS)
    return df

def save_df(df):
    df.to_csv(CSV_FILE, index=False)

# Rutas Flask
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add', methods=['POST'])
def add():
    politica = request.form.get('politica','').strip()
    ftg = request.form.get('ftg','').strip()
    vdom = request.form.get('vdom','').strip()
    descripcion = request.form.get('descripcion','').strip()
    sistema = request.form.get('sistema','').strip()
    origen_json = request.form.get('origen_json','[]')
    destino_json = request.form.get('destino_json','[]')
    try:
        origen = json.loads(origen_json)
        destino = json.loads(destino_json)
    except Exception:
        flash('Formato incorrecto en origen/destino','danger')
        return redirect(url_for('index'))

    errors = []
    if not politica: errors.append('Política es requerida.')
    if not ftg: errors.append('FTG es requerido.')
    if not vdom: errors.append('VDOM es requerido.')
    if not origen and not destino:
        errors.append('Agrega al menos un origen o destino.')

    if errors:
        for e in errors: flash(e,'danger')
        return redirect(url_for('index'))

    df = read_df()
    try:
        next_id = int(df['id'].astype(int).max()) + 1 if not df.empty else 1
    except Exception:
        next_id = len(df) + 1

    record = {
        'id': next_id,
        'politica': politica,
        'ftg': ftg,
        'vdom': vdom,
        'descripcion': descripcion,
        'sistema': sistema,
        'origen': json.dumps(origen, ensure_ascii=False),
        'origen_nombres': json.dumps([r.get('nombre','') for r in origen], ensure_ascii=False),
        'destino': json.dumps(destino, ensure_ascii=False),
        'destino_nombres': json.dumps([r.get('nombre','') for r in destino], ensure_ascii=False)
    }
    df = df.append(record, ignore_index=True)
    save_df(df)
    flash('Política agregada.','success')
    return redirect(url_for('index'))

@app.route('/view')
def view():
    df = read_df()
    rows = []
    for _, r in df.iterrows():
        try:
            origen_list = json.loads(r.get('origen','[]'))
        except: origen_list = []
        try:
            destino_list = json.loads(r.get('destino','[]'))
        except: destino_list = []
        rows.append({
            'id': r.get('id',''),
            'politica': r.get('politica',''),
            'ftg': r.get('ftg',''),
            'vdom': r.get('vdom',''),
            'descripcion': r.get('descripcion',''),
            'sistema': r.get('sistema',''),
            'origen_list': origen_list,
            'destino_list': destino_list
        })
    return render_template('view.html', rows=rows)

@app.route('/edit/<id>', methods=['GET','POST'])
def edit(id):
    df = read_df()
    if request.method == 'GET':
        row = df[df['id'].astype(str) == str(id)]
        if row.empty:
            flash('Registro no encontrado','danger')
            return redirect(url_for('view'))
        r = row.iloc[0].to_dict()
        try:
            origen_list = json.loads(r.get('origen','[]'))
        except: origen_list = []
        try:
            destino_list = json.loads(r.get('destino','[]'))
        except: destino_list = []
        return render_template('edit.html', r=r, origen_list=origen_list, destino_list=destino_list)
    else:
        # POST: update row
        politica = request.form.get('politica','').strip()
        ftg = request.form.get('ftg','').strip()
        vdom = request.form.get('vdom','').strip()
        descripcion = request.form.get('descripcion','').strip()
        sistema = request.form.get('sistema','').strip()
        origen_json = request.form.get('origen_json','[]')
        destino_json = request.form.get('destino_json','[]')
        try:
            origen = json.loads(origen_json)
            destino = json.loads(destino_json)
        except Exception:
            flash('Formato incorrecto en origen/destino','danger')
            return redirect(url_for('view'))

        if not politica or not ftg or not vdom:
            flash('Política, FTG y VDOM son obligatorios','danger')
            return redirect(url_for('edit', id=id))

        idx = df[df['id'].astype(str) == str(id)].index
        if idx.empty:
            flash('Registro no encontrado','danger')
            return redirect(url_for('view'))

        i = idx[0]
        df.at[i,'politica'] = politica
        df.at[i,'ftg'] = ftg
        df.at[i,'vdom'] = vdom
        df.at[i,'descripcion'] = descripcion
        df.at[i,'sistema'] = sistema
        df.at[i,'origen'] = json.dumps(origen, ensure_ascii=False)
        df.at[i,'origen_nombres'] = json.dumps([r.get('nombre','') for r in origen], ensure_ascii=False)
        df.at[i,'destino'] = json.dumps(destino, ensure_ascii=False)
        df.at[i,'destino_nombres'] = json.dumps([r.get('nombre','') for r in destino], ensure_ascii=False)

        save_df(df)
        flash('Registro actualizado','success')
        return redirect(url_for('view'))

@app.route('/delete/<id>', methods=['POST'])
def delete(id):
    df = read_df()
    df2 = df[df['id'].astype(str) != str(id)]
    if len(df2) == len(df):
        flash('Registro no encontrado','danger')
    else:
        save_df(df2)
        flash('Registro eliminado','success')
    return redirect(url_for('view'))

@app.route('/export/excel')
def export_excel():
    df = read_df()
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Policies')
    output.seek(0)
    return send_file(
        output, 
        download_name='policies.xlsx', 
        as_attachment=True, 
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@app.route('/export/pdf')
def export_pdf():
    df = read_df()
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []
    elements.append(Paragraph('Listado de Políticas FTG (detallado)', styles['Title']))
    elements.append(Spacer(1,12))

    for _, r in df.iterrows():
        elements.append(Paragraph(
            f"<b>ID:</b> {r.get('id','')} - <b>Política:</b> {r.get('politica','')}",
            styles['Heading3']
        ))
        elements.append(Paragraph(
            f"<b>FTG:</b> {r.get('ftg','')} &nbsp;&nbsp; <b>VDOM:</b> {r.get('vdom','')} &nbsp;&nbsp; <b>Sistema:</b> {r.get('sistema','')}",
            styles['Normal']
        ))
        elements.append(Paragraph(
            f"<b>Descripción:</b> {r.get('descripcion','')}",
            styles['Normal']
        ))
        elements.append(Spacer(1,6))

        # Origen table
        origen = []
        try:
            origen = json.loads(r.get('origen','[]'))
        except:
            origen = []
        if origen:
            data = [['#','Origen Nombre']]
            for i,o in enumerate(origen, start=1):
                data.append([str(i), o.get('nombre','')])
            t = Table(data, hAlign='LEFT')
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#6b4f3a')),
                ('TEXTCOLOR',(0,0),(-1,0),colors.white),
                ('GRID',(0,0),(-1,-1),0.25,colors.gray)
            ]))
            elements.append(Paragraph('<b>Orígenes:</b>', styles['Normal']))
            elements.append(t)
            elements.append(Spacer(1,6))

        # Destino table
        destino = []
        try:
            destino = json.loads(r.get('destino','[]'))
        except:
            destino = []
        if destino:
            data = [['#','Destino Nombre']]
            for i,d in enumerate(destino, start=1):
                data.append([str(i), d.get('nombre','')])
            t = Table(data, hAlign='LEFT')
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#6b4f3a')),                     
                ('TEXTCOLOR',(0,0),(-1,0),colors.white),
                ('GRID',(0,0),(-1,-1),0.25,colors.gray)
            ]))
            elements.append(Paragraph('<b>Destinos:</b>', styles['Normal']))
            elements.append(t)
            elements.append(Spacer(1,12))

        elements.append(Spacer(1,8))
        elements.append(Paragraph('---------------------------------------------------------------', styles['Normal']))
        elements.append(Spacer(1,8))

    # Construir PDF fuera del for
    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer, 
        download_name='policies_detailed.pdf', 
        as_attachment=True, 
        mimetype='application/pdf'
    )

if __name__ == '__main__':
    app.run(debug=True)
