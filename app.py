import os
import streamlit as st
from google import genai
from google.genai import types
from telco_tools import (
    consultar_estado_router,
    verificar_enlace_gpon,
    generar_ticket_remediacion,
)

st.set_page_config(page_title="NOC Copilot - Agente TELCO", page_icon="📡", layout="wide")
st.title("📡 Agente IA de Operaciones TELCO (NOC Copilot)")
st.caption("Diagnóstico autónomo de enrutamiento IP/OSPF y redes de acceso óptico GPON")

# Lectura segura solo en el servidor (nunca se envía al navegador)
api_key = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))

with st.sidebar:
    st.header("Configuración del Despliegue")
    st.success("API Key configurada de forma segura en el servidor")
    modelo = st.selectbox("Modelo Gemini", ["gemini-3.5-flash-lite", "gemini-3.5-flash"])
    st.markdown("---")
    st.markdown("**Inventario Activo en Topología:**")
    st.code("Router Core: RTR-CORE-UIO01\nOLT Acceso: OLT-GPON-04 (Puerto 0/1/1)")
    st.markdown("**Pruebas sugeridas:**")
    st.info("1. 'Tenemos pérdida de paquetes hacia el nodo norte desde RTR-CORE-UIO01, diagnostica y genera el ticket.'\n\n2. 'Revisa el puerto 0/1/1 de la OLT-GPON-04, un cliente reporta corte de servicio.'")

SYSTEM_PROMPT = """
Eres un Ingeniero Senior de Operaciones de Red (NOC Tier-3) en una operadora de telecomunicaciones.
Tu objetivo es diagnosticar fallas de red de forma autónoma usando tus herramientas disponibles.

REGLAS OPERATIVAS:
1. Nunca asumas ni inventes métricas, potencias ópticas ni estados de interfaz. Llama siempre primero a las herramientas de consulta.
2. Analiza técnicamente los parámetros obtenidos (ej. umbrales ópticos GPON estándar ITU-T G.984 donde RX < -28 dBm indica atenuación crítica, o estados OSPF atascados en EXSTART por discrepancia de MTU).
3. Tras identificar la causa raíz, invoca obligatoriamente 'generar_ticket_remediacion' con los comandos CLI exactos (estilo Huawei VRP o Cisco IOS) para solucionar el problema.
4. Mantén el principio Human-in-the-Loop: deja claro que los cambios de configuración requieren aprobación del operador.
"""

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Describe la alarma o incidente de red..."):
    if not api_key:
        st.error("Falta configurar GEMINI_API_KEY en los Secrets de Streamlit.")
        st.stop()

    st.session_state.mensajes.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    client = genai.Client(api_key=api_key.strip())
    herramientas = [consultar_estado_router, verificar_enlace_gpon, generar_ticket_remediacion]

    with st.chat_message("assistant"):
        try:
            with st.status("Analizando incidente y ejecutando herramientas de red...", expanded=True) as status:
                response = client.models.generate_content(
                    model=modelo,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        tools=herramientas,
                        temperature=0.1,
                    ),
                )
                status.update(label="Diagnóstico y triaje completados", state="complete", expanded=False)

            st.markdown(response.text)
            st.session_state.mensajes.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.error(f"Error de conexión con la API: {e}")
