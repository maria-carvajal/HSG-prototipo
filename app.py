import streamlit as st
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="HSG - Confirmación de Consultas",
    page_icon="🏥",
    layout="wide"
)

# ─────────────────────────────────────────────
# GENERACIÓN DE DATOS FICTICIOS
# ─────────────────────────────────────────────
@st.cache_data
def generar_datos():
    random.seed(42)
    np.random.seed(42)

    nombres = ["Ana","María","Juan","Carlos","Luis","Rosa","Pedro","Elena","Jorge","Carmen",
               "Felipe","Isabel","Diego","Claudia","Rodrigo","Patricia","Andrés","Verónica",
               "Tomás","Francisca","Gabriel","Valentina","Ignacio","Sofía","Sebastián","Daniela",
               "Matías","Camila","Nicolás","Alejandra","Cristóbal","Javiera","Mauricio","Lorena",
               "Roberto","Cecilia","Marcelo","Pilar","Héctor","Beatriz"]

    apellidos = ["González","Muñoz","Rodríguez","López","Martínez","Pérez","Sánchez","Ramírez",
                 "Torres","Flores","Rivera","Morales","Jiménez","Ortega","Herrera","Medina",
                 "Castro","Rojas","Vargas","Álvarez","Reyes","Díaz","Vega","Contreras","Ramos",
                 "Espinoza","Fuentes","Cortés","Miranda","Silva"]

    especialidades = ["Cardiología","Traumatología","Neurología","Ginecología","Oftalmología",
                      "Urología","Dermatología","Endocrinología","Gastroenterología","Reumatología"]

    comunas = ["Concepción","Talcahuano","San Pedro","Chiguayante","Penco","Tomé","Coronel",
               "Lota","Lebu","Los Ángeles","Chillán","Arauco","Cañete","Tirúa","Curanilahue"]

    causas_ausencia = ["No sabía que tenía hora","Olvidó la cita","Problemas de transporte",
                       "Trabajaba y no pudo ausentarse","Enfermedad intercurrente",
                       "Contacto inválido","Error de agenda"]

    pacientes = []
    for i in range(1, 2001):
        nombre = f"{random.choice(nombres)} {random.choice(apellidos)} {random.choice(apellidos)}"
        edad = random.randint(18, 85)
        pacientes.append({
            "id_paciente": f"P{i:04d}",
            "nombre": nombre,
            "edad": edad,
            "rut": f"{random.randint(5000000,25000000)}-{random.randint(0,9)}",
            "telefono": f"+569{random.randint(10000000,99999999)}",
            "comuna": random.choice(comunas),
            "contacto_valido": random.random() > 0.15
        })
    df_pacientes = pd.DataFrame(pacientes)

    hoy = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    citas = []
    for j in range(1, 601):
        pac = df_pacientes.sample(1).iloc[0]
        dias_adelante = random.randint(0, 29)
        hora = random.choice(["08:30","09:00","09:30","10:00","10:30","11:00",
                               "11:30","14:00","14:30","15:00","15:30","16:00"])
        estado = random.choices(
            ["Pendiente","Confirmada","Cancelada","Ausente"],
            weights=[45, 30, 15, 10]
        )[0]
        citas.append({
            "id_cita": f"C{j:04d}",
            "id_paciente": pac["id_paciente"],
            "nombre_paciente": pac["nombre"],
            "edad": pac["edad"],
            "rut": pac["rut"],
            "telefono": pac["telefono"],
            "comuna": pac["comuna"],
            "especialidad": random.choice(especialidades),
            "fecha": (hoy + timedelta(days=dias_adelante)).strftime("%Y-%m-%d"),
            "hora": hora,
            "estado": estado,
            "causa_ausencia": random.choice(causas_ausencia) if estado == "Ausente" else "",
            "contacto_valido": pac["contacto_valido"]
        })
    df_citas = pd.DataFrame(citas)

    espera = []
    for k in range(1, 301):
        pac = df_pacientes.sample(1).iloc[0]
        espera.append({
            "id_espera": f"E{k:04d}",
            "id_paciente": pac["id_paciente"],
            "nombre": pac["nombre"],
            "rut": pac["rut"],
            "telefono": pac["telefono"],
            "comuna": pac["comuna"],
            "especialidad": random.choice(especialidades),
            "fecha_ingreso_espera": (hoy - timedelta(days=random.randint(1,180))).strftime("%Y-%m-%d"),
            "prioridad": random.choice(["Alta","Media","Baja"]),
            "estado_espera": random.choices(["Esperando","Asignado"], weights=[80,20])[0]
        })
    df_espera = pd.DataFrame(espera)

    return df_pacientes, df_citas, df_espera

# ─────────────────────────────────────────────
# SESSION STATE para persistir cambios
# ─────────────────────────────────────────────
if "citas" not in st.session_state:
    _, df_citas_inicial, df_espera_inicial = generar_datos()
    st.session_state.citas = df_citas_inicial.copy()
    st.session_state.espera = df_espera_inicial.copy()

df_citas = st.session_state.citas
df_espera = st.session_state.espera

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
st.sidebar.title("🏥 Hospital San Gabriel")
st.sidebar.caption("Sistema de Confirmación de Consultas")
st.sidebar.divider()

pagina = st.sidebar.radio(
    "Módulo",
    ["📋 Dashboard", "✅ Confirmación de citas", "🔄 Lista de espera", "📊 Reportes de ausentismo"],
    label_visibility="collapsed"
)

st.sidebar.divider()
st.sidebar.caption(f"Fecha: {datetime.today().strftime('%d/%m/%Y')}")
st.sidebar.caption("Usuario: Admin OIRS")

# ─────────────────────────────────────────────
# MÓDULO 1: DASHBOARD
# ─────────────────────────────────────────────
if pagina == "📋 Dashboard":
    st.title("📋 Dashboard — Resumen del día")

    hoy_str = datetime.today().strftime("%Y-%m-%d")
    citas_hoy = df_citas[df_citas["fecha"] == hoy_str]
    total_hoy = len(citas_hoy)
    confirmadas = len(citas_hoy[citas_hoy["estado"] == "Confirmada"])
    pendientes = len(citas_hoy[citas_hoy["estado"] == "Pendiente"])
    canceladas = len(citas_hoy[citas_hoy["estado"] == "Cancelada"])

    proximos_7 = df_citas[
        (df_citas["fecha"] >= hoy_str) &
        (df_citas["fecha"] <= (datetime.today() + timedelta(days=7)).strftime("%Y-%m-%d")) &
        (df_citas["estado"] == "Pendiente")
    ]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Citas hoy", total_hoy)
    col2.metric("Confirmadas", confirmadas, delta=f"{round(confirmadas/total_hoy*100) if total_hoy>0 else 0}%")
    col3.metric("Pendientes de confirmar", pendientes, delta_color="inverse", delta=f"-{pendientes}")
    col4.metric("Canceladas / liberadas", canceladas)

    st.divider()
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Citas por especialidad (próximos 7 días)")
        resumen_esp = df_citas[df_citas["fecha"] >= hoy_str].groupby("especialidad").size().reset_index(name="total")
        fig = px.bar(resumen_esp.sort_values("total", ascending=True),
                     x="total", y="especialidad", orientation="h",
                     color_discrete_sequence=["#378ADD"])
        fig.update_layout(margin=dict(l=0,r=0,t=10,b=0), height=300, xaxis_title="", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Estado de citas (próximos 7 días)")
        estado_counts = df_citas[df_citas["fecha"] >= hoy_str]["estado"].value_counts().reset_index()
        estado_counts.columns = ["estado", "cantidad"]
        colores = {"Confirmada":"#639922","Pendiente":"#EF9F27","Cancelada":"#E24B4A","Ausente":"#888780"}
        fig2 = px.pie(estado_counts, names="estado", values="cantidad",
                      color="estado", color_discrete_map=colores, hole=0.4)
        fig2.update_layout(margin=dict(l=0,r=0,t=10,b=0), height=300)
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader(f"⚠️ Citas pendientes de confirmar — próximos 7 días ({len(proximos_7)})")
    if len(proximos_7) > 0:
        st.dataframe(
            proximos_7[["id_cita","nombre_paciente","rut","especialidad","fecha","hora","telefono","comuna"]]
            .rename(columns={"id_cita":"ID","nombre_paciente":"Paciente","rut":"RUT",
                             "especialidad":"Especialidad","fecha":"Fecha","hora":"Hora",
                             "telefono":"Teléfono","comuna":"Comuna"}),
            use_container_width=True, hide_index=True
        )
    else:
        st.success("No hay citas pendientes de confirmar esta semana.")

# ─────────────────────────────────────────────
# MÓDULO 2: CONFIRMACIÓN DE CITAS
# ─────────────────────────────────────────────
elif pagina == "✅ Confirmación de citas":
    st.title("✅ Confirmación de citas")
    st.caption("Busca una cita por RUT, nombre o ID para confirmar, cancelar o registrar ausencia.")

    col_f1, col_f2, col_f3 = st.columns([2,2,1])
    with col_f1:
        busqueda = st.text_input("🔍 Buscar por nombre, RUT o ID de cita", placeholder="Ej: González / C0023")
    with col_f2:
        filtro_esp = st.selectbox("Especialidad", ["Todas"] + sorted(df_citas["especialidad"].unique().tolist()))
    with col_f3:
        filtro_estado = st.selectbox("Estado", ["Todos","Pendiente","Confirmada","Cancelada","Ausente"])

    mask = pd.Series([True]*len(df_citas), index=df_citas.index)
    if busqueda:
        b = busqueda.lower()
        mask = (
            df_citas["nombre_paciente"].str.lower().str.contains(b) |
            df_citas["rut"].str.lower().str.contains(b) |
            df_citas["id_cita"].str.lower().str.contains(b)
        )
    if filtro_esp != "Todas":
        mask = mask & (df_citas["especialidad"] == filtro_esp)
    if filtro_estado != "Todos":
        mask = mask & (df_citas["estado"] == filtro_estado)

    resultados = df_citas[mask].head(50)
    st.caption(f"{len(resultados)} resultado(s) encontrados")

    if len(resultados) == 0:
        st.info("No se encontraron citas con esos criterios.")
    else:
        for _, row in resultados.iterrows():
            color_estado = {"Confirmada":"🟢","Pendiente":"🟡","Cancelada":"🔴","Ausente":"⚫"}.get(row["estado"],"⚪")
            with st.expander(f"{color_estado} {row['nombre_paciente']} · {row['especialidad']} · {row['fecha']} {row['hora']} · {row['estado']}"):
                c1, c2, c3 = st.columns(3)
                c1.write(f"**RUT:** {row['rut']}")
                c1.write(f"**Teléfono:** {row['telefono']}")
                c2.write(f"**Comuna:** {row['comuna']}")
                c2.write(f"**Edad:** {row['edad']} años")
                c3.write(f"**ID cita:** {row['id_cita']}")
                c3.write(f"**Contacto válido:** {'✅' if row['contacto_valido'] else '❌ Actualizar'}")

                st.divider()
                accion_cols = st.columns(3)

                if accion_cols[0].button("✅ Confirmar", key=f"conf_{row['id_cita']}"):
                    st.session_state.citas.loc[st.session_state.citas["id_cita"]==row["id_cita"], "estado"] = "Confirmada"
                    st.success(f"Cita {row['id_cita']} confirmada.")
                    st.rerun()

                if accion_cols[1].button("❌ Cancelar y liberar cupo", key=f"canc_{row['id_cita']}"):
                    st.session_state.citas.loc[st.session_state.citas["id_cita"]==row["id_cita"], "estado"] = "Cancelada"
                    st.warning("Cupo liberado. El sistema notificará al siguiente paciente en lista de espera.")
                    st.rerun()

                if accion_cols[2].button("⚫ Registrar ausencia", key=f"aus_{row['id_cita']}"):
                    st.session_state.citas.loc[st.session_state.citas["id_cita"]==row["id_cita"], "estado"] = "Ausente"
                    st.error("Ausencia registrada.")
                    st.rerun()

# ─────────────────────────────────────────────
# MÓDULO 3: LISTA DE ESPERA
# ─────────────────────────────────────────────
elif pagina == "🔄 Lista de espera":
    st.title("🔄 Lista de espera — Reasignación de cupos")
    st.caption("Pacientes esperando cupo. Los cupos cancelados se asignan por prioridad.")

    cupos_disponibles = df_citas[df_citas["estado"] == "Cancelada"]
    st.metric("Cupos disponibles para reasignación", len(cupos_disponibles))

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Cupos disponibles")
        if len(cupos_disponibles) > 0:
            st.dataframe(
                cupos_disponibles[["id_cita","especialidad","fecha","hora"]]
                .rename(columns={"id_cita":"ID Cupo","especialidad":"Especialidad","fecha":"Fecha","hora":"Hora"}),
                use_container_width=True, hide_index=True
            )
        else:
            st.info("No hay cupos disponibles en este momento.")

    with col2:
        st.subheader("Pacientes en espera (por prioridad)")
        espera_activa = df_espera[df_espera["estado_espera"]=="Esperando"].copy()
        espera_activa["orden"] = espera_activa["prioridad"].map({"Alta":0,"Media":1,"Baja":2})
        espera_activa = espera_activa.sort_values(["orden","fecha_ingreso_espera"])

        filtro_esp_espera = st.selectbox("Filtrar por especialidad",
            ["Todas"] + sorted(df_espera["especialidad"].unique().tolist()), key="esp_espera")
        if filtro_esp_espera != "Todas":
            espera_activa = espera_activa[espera_activa["especialidad"]==filtro_esp_espera]

        def color_prioridad(val):
            colores = {
                "Alta": "background-color: #FCEBEB; color: #A32D2D",
                "Media": "background-color: #FAEEDA; color: #854F0B",
                "Baja": "background-color: #EAF3DE; color: #3B6D11"
            }
            return colores.get(val, "")

        styled = espera_activa[["nombre","especialidad","prioridad","fecha_ingreso_espera","comuna"]]\
                   .rename(columns={"nombre":"Paciente","especialidad":"Especialidad",
                                    "prioridad":"Prioridad","fecha_ingreso_espera":"En espera desde",
                                    "comuna":"Comuna"})\
                   .head(30)\
                   .style.map(color_prioridad, subset=["Prioridad"])

        st.dataframe(styled, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Asignar cupo manualmente")
    col_a, col_b, col_c = st.columns(3)
    cupo_sel = col_a.selectbox("Cupo disponible",
        cupos_disponibles["id_cita"].tolist() if len(cupos_disponibles)>0 else ["(sin cupos)"])
    paciente_sel = col_b.selectbox("Asignar a paciente",
        espera_activa["nombre"].head(20).tolist() if len(espera_activa)>0 else ["(sin espera)"])

    if col_c.button("✅ Confirmar asignación", disabled=(len(cupos_disponibles)==0 or len(espera_activa)==0)):
        st.session_state.citas.loc[st.session_state.citas["id_cita"]==cupo_sel, "estado"] = "Confirmada"
        st.success(f"Cupo {cupo_sel} asignado a {paciente_sel}.")
        st.rerun()

# ─────────────────────────────────────────────
# MÓDULO 4: REPORTES
# ─────────────────────────────────────────────
elif pagina == "📊 Reportes de ausentismo":
    st.title("📊 Reportes de ausentismo")

    ausentes = df_citas[df_citas["estado"] == "Ausente"]
    total_citas = len(df_citas)
    tasa = round(len(ausentes)/total_citas*100, 1) if total_citas > 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total citas registradas", total_citas)
    col2.metric("Total ausencias", len(ausentes))
    col3.metric("Tasa de ausentismo", f"{tasa}%")

    st.divider()

    causas_caso = {
        "No sabía que tenía hora": 92,
        "Olvidó la cita": 74,
        "Problemas de transporte": 68,
        "Trabajaba y no pudo": 51,
        "Enfermedad intercurrente": 46,
        "Contacto inválido": 39,
        "Error de agenda": 20,
        "Otros": 10
    }
    df_causas = pd.DataFrame(list(causas_caso.items()), columns=["Causa","Frecuencia"])
    df_causas = df_causas.sort_values("Frecuencia", ascending=False)
    df_causas["% acumulado"] = (df_causas["Frecuencia"].cumsum() / df_causas["Frecuencia"].sum() * 100).round(1)

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Diagrama de Pareto — causas de ausentismo")
        fig = go.Figure()
        fig.add_bar(x=df_causas["Causa"], y=df_causas["Frecuencia"],
                    name="Frecuencia", marker_color="#378ADD")
        fig.add_scatter(x=df_causas["Causa"], y=df_causas["% acumulado"],
                        name="% acumulado", yaxis="y2",
                        line=dict(color="#E24B4A", width=2), mode="lines+markers")
        fig.update_layout(
            yaxis=dict(title="Frecuencia"),
            yaxis2=dict(title="% acumulado", overlaying="y", side="right", range=[0,110]),
            legend=dict(orientation="h", y=-0.2),
            margin=dict(l=0,r=0,t=10,b=0), height=350
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("Ausentismo por especialidad")
        aus_esp = df_citas.groupby("especialidad").apply(
            lambda x: round(len(x[x["estado"]=="Ausente"])/len(x)*100, 1)
        ).reset_index()
        aus_esp.columns = ["Especialidad","Tasa (%)"]
        aus_esp = aus_esp.sort_values("Tasa (%)", ascending=True)
        fig3 = px.bar(aus_esp, x="Tasa (%)", y="Especialidad", orientation="h",
                      color="Tasa (%)", color_continuous_scale=["#EAF3DE","#E24B4A"])
        fig3.update_layout(margin=dict(l=0,r=0,t=10,b=0), height=350, coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Contactabilidad de pacientes ausentes")
    sin_contacto = df_citas[(df_citas["estado"]=="Ausente") & (~df_citas["contacto_valido"])]
    st.write(f"De los {len(ausentes)} ausentes, **{len(sin_contacto)}** ({round(len(sin_contacto)/len(ausentes)*100) if len(ausentes)>0 else 0}%) tenían contacto inválido.")

    csv = df_citas.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar base de citas (CSV)", csv, "citas_hsg.csv", "text/csv")
