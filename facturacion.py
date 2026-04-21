import streamlit as st
from fpdf import FPDF
from datetime import datetime
import random
import re

st.set_page_config(page_title="Facturación Pro", layout="centered")

# =========================
# UTILIDADES
# =========================
def formato_cop(valor: int) -> str:
    return f"$ {valor:,}".replace(",", ".")

def numero_factura():
    base = datetime.now().strftime("%Y%m%d")
    sufijo = random.randint(100, 999)
    return f"F-{base}-{sufijo}"

def validar_telefono(tel: str) -> bool:
    return bool(re.fullmatch(r"\d{7,15}", tel))

def validar_correo(correo):
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", correo))

# =========================
# HEADER
# =========================
st.title("🧾 Generador de Facturación Pro")

# =========================
# CLIENTE DINÁMICO
# =========================
st.subheader("👤 Datos del Cliente")

tipo_cliente = st.selectbox("Tipo de cliente", ["Persona Natural", "Empresa"])

col1, col2 = st.columns(2)

if tipo_cliente == "Persona Natural":
    with col1:
        nombre = st.text_input("Nombre")
        telefono = st.text_input("Teléfono")
        ciudad = st.text_input("Ciudad")

    with col2:
        apellidos = st.text_input("Apellidos")
        documento = st.text_input("Cédula")
        correo = st.text_input("Correo electrónico")

    razon_social = ""
    nit = ""

else:
    with col1:
        razon_social = st.text_input("Razón Social")
        telefono = st.text_input("Teléfono")
        ciudad = st.text_input("Ciudad")

    with col2:
        nit = st.text_input("NIT")
        correo = st.text_input("Correo electrónico")

    nombre = ""
    apellidos = ""
    documento = ""

# =========================
# SERVICIOS
# =========================
st.subheader("🛠️ Servicios")

if "servicios" not in st.session_state:
    st.session_state.servicios = [{"nombre": "", "precio": 0}]

def agregar_servicio():
    st.session_state.servicios.append({"nombre": "", "precio": 0})

def eliminar_servicio(index):
    if len(st.session_state.servicios) > 1:
        st.session_state.servicios.pop(index)

for i, srv in enumerate(st.session_state.servicios):
    c1, c2, c3 = st.columns([4, 2, 1])

    with c1:
        st.session_state.servicios[i]["nombre"] = st.text_input(
            f"Servicio #{i+1}", value=srv["nombre"], key=f"n_{i}"
        )

    with c2:
        st.session_state.servicios[i]["precio"] = st.number_input(
            "Precio", min_value=0, step=1000,
            value=int(srv["precio"]), key=f"p_{i}"
        )

    with c3:
        if st.button("🗑️", key=f"d_{i}"):
            eliminar_servicio(i)
            st.rerun()

st.button("➕ Agregar servicio", on_click=agregar_servicio)

# =========================
# CONFIGURACIÓN
# =========================
st.subheader("⚙️ Configuración")

descuento_pct = st.number_input("Descuento (%)", 0, 100, 0)
incluir_iva = st.toggle("¿Incluir IVA (19%)?", True)

# =========================
# CÁLCULOS (SIN DECIMALES)
# =========================
IVA = 0.19

subtotal = sum(s["precio"] for s in st.session_state.servicios if s["precio"] > 0)

descuento_valor = int(subtotal * (descuento_pct / 100))
subtotal_desc = subtotal - descuento_valor

iva_valor = int(subtotal_desc * IVA) if incluir_iva else 0
total = subtotal_desc + iva_valor

# =========================
# TOTALES
# =========================
st.subheader("💰 Totales")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Subtotal", formato_cop(subtotal))
c2.metric("Descuento", f"- {formato_cop(descuento_valor)}")
c3.metric("IVA (19%)" if incluir_iva else "IVA", formato_cop(iva_valor))
c4.metric("Total", formato_cop(total))

# =========================
# RESUMEN
# =========================
st.subheader("📋 Resumen")

if tipo_cliente == "Persona Natural":
    st.write(f"**Cliente:** {nombre} {apellidos}")
    st.write(f"**Cédula:** {documento}")
else:
    st.write(f"**Empresa:** {razon_social}")
    st.write(f"**NIT:** {nit}")

st.write(f"**Correo:** {correo}")
st.write(f"**Ciudad:** {ciudad}")

# =========================
# PDF CORPORATIVO
# =========================
def generar_pdf():
    pdf = FPDF()
    pdf.add_page()

    azul = (0, 102, 204)

    pdf.set_fill_color(*azul)
    pdf.rect(0, 0, 210, 25, 'F')

    pdf.set_text_color(255,255,255)
    pdf.set_font("Arial","B",14)
    pdf.cell(0,15,"Roco Solutions",0,1,"R")

    pdf.ln(5)
    pdf.set_text_color(0,0,0)

    pdf.set_font("Arial","B",16)
    pdf.cell(100,10,"FACTURA",0,0)

    pdf.set_font("Arial",size=10)
    pdf.cell(0,10,f"No: {numero_factura()}",0,1,"R")

    pdf.cell(0,6,f"Fecha: {datetime.now().strftime('%d/%m/%Y')}",0,1)

    pdf.ln(5)

    pdf.set_font("Arial","B",11)
    pdf.cell(0,6,"DATOS DEL CLIENTE",0,1)

    pdf.set_font("Arial",size=10)

    if tipo_cliente == "Persona Natural":
        pdf.cell(0,6,f"Nombre: {nombre} {apellidos}",0,1)
        pdf.cell(0,6,f"Cédula: {documento}",0,1)
    else:
        pdf.cell(0,6,f"Empresa: {razon_social}",0,1)
        pdf.cell(0,6,f"NIT: {nit}",0,1)

    pdf.cell(0,6,f"Correo: {correo}",0,1)
    pdf.cell(0,6,f"Teléfono: {telefono}",0,1)
    pdf.cell(0,6,f"Ciudad: {ciudad}",0,1)

    pdf.ln(5)

    pdf.set_font("Arial","B",10)
    pdf.cell(90,8,"Descripción",1)
    pdf.cell(0,8,"Precio",1,1)

    pdf.set_font("Arial",size=10)
    for s in st.session_state.servicios:
        if s["nombre"] and s["precio"] > 0:
            pdf.cell(90,8,s["nombre"],1)
            pdf.cell(0,8,formato_cop(s["precio"]),1,1)

    pdf.ln(5)

    pdf.cell(120)
    pdf.cell(30,8,"Subtotal",1)
    pdf.cell(0,8,formato_cop(subtotal),1,1)

    pdf.cell(120)
    pdf.cell(30,8,"Descuento",1)
    pdf.cell(0,8,formato_cop(descuento_valor),1,1)

    if incluir_iva:
        pdf.cell(120)
        pdf.cell(30,8,"IVA",1)
        pdf.cell(0,8,formato_cop(iva_valor),1,1)

    pdf.set_font("Arial","B",11)
    pdf.cell(120)
    pdf.cell(30,8,"TOTAL",1)
    pdf.cell(0,8,formato_cop(total),1,1)

    archivo = "factura.pdf"
    pdf.output(archivo)

    with open(archivo,"rb") as f:
        return f.read()

# =========================
# VALIDACIONES
# =========================
errores = []

if tipo_cliente == "Persona Natural":
    if not nombre or not documento:
        errores.append("Faltan datos del cliente")
else:
    if not razon_social or not nit:
        errores.append("Faltan datos de la empresa")

if not correo or not validar_correo(correo):
    errores.append("Correo inválido")

if not validar_telefono(telefono):
    errores.append("Teléfono inválido")

if subtotal <= 0:
    errores.append("Agrega al menos un servicio")

# =========================
# BOTÓN
# =========================
st.divider()

if st.button("🚀 Generar Factura"):
    if errores:
        for e in errores:
            st.error(e)
    else:
        pdf = generar_pdf()
        st.success("Factura generada correctamente")

        st.download_button(
            "⬇️ Descargar Factura",
            data=pdf,
            file_name="factura.pdf",
            mime="application/pdf"
        )