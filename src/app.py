import os
import litellm
from crewai import Agent, Task, Crew, Process, LLM

# =====================================================================
# 0. BLINDAJE TOTAL: PARCHE EN LA MATRIZ DE MENSAJES DE LITELLM
# =====================================================================
origen_completion = litellm.completion

def mi_completion_ultra_parcheada(*args, **kwargs):
    # Forzamos la limpieza dentro del array de mensajes que recibe la API
    if 'messages' in kwargs and isinstance(kwargs['messages'], list):
        for msg in kwargs['messages']:
            if isinstance(msg, dict):
                # Borramos cualquier propiedad de caché que CrewAI meta en los roles
                msg.pop('cache_breakpoint', None)
                msg.pop('cache_control', None)
                msg.pop('cache_control_immutable', None)
    
    # Limpiamos también de la raíz por si acaso
    if 'cache' in kwargs:
        del kwargs['cache']
        
    return origen_completion(*args, **kwargs)

# Aplicamos el parche del sistema
litellm.completion = mi_completion_ultra_parcheada

# =====================================================================
# 1. CONFIGURACIÓN DEL LLM CON GROQ (100% GRATIS)
# =====================================================================
# Pon aquí tu clave real de Groq (gsk_...)
CLAVE_GROQ = "TU-CLAVE-API-KEY"

llm_groq = LLM(
    model="openai/llama-3.1-8b-instant",  
    base_url="https://api.groq.com/openai/v1", 
    api_key=CLAVE_GROQ
)

# =====================================================================
# 2. DEFINICIÓN DEL EQUIPO DE AGENTES
# =====================================================================
reclutador = Agent(
    role="Reclutador Técnico Senior",
    goal="Analizar ofertas de empleo y extraer los requisitos técnicos esenciales y palabras clave para filtros ATS.",
    backstory="Eres un reclutador experto en el sector tecnológico en España. Sabes exactamente qué buscan las empresas y qué términos técnicos indexan los filtros automáticos de los portales de empleo.",
    verbose=True,
    llm=llm_groq
)

redactor = Agent(
    role="Consultor de Carreras y Experto en CVs",
    goal="Adaptar el CV del usuario para alinearlo perfectamente con los requisitos de la oferta de trabajo, destacando el valor real.",
    backstory="Eres un redactor profesional de currículums técnicos. Tu habilidad consiste en coger el historial de un profesional y redactar sus logros usando el vocabulario exacto de la oferta, sin inventar jamás información nueva.",
    verbose=True,
    llm=llm_groq
)

auditor = Agent(
    role="Auditor de Veracidad de Datos",
    goal="Garantizar que el CV adaptado final sea 100% fiel al historial original del usuario y no contenga alucinaciones.",
    backstory="Eres un auditor estricto y desconfiado. Tu único trabajo es comparar el texto final generado con el CV original del usuario. Si el redactor inventó una tecnología, años de experiencia o un título que no estaba en el origen, obligas a corregirlo.",
    verbose=True,
    llm=llm_groq
)

# =====================================================================
# 3. DATOS DE ENTRADA
# =====================================================================
cv_usuario_raw = """
Alexis Fernando Pérez Yamasque
Desarrollador de Software e Ingeniero de IA Junior
Ubicación: Vigo, Galicia

EDUCACIÓN:
- Técnico Superior en Desarrollo de Aplicaciones Multiplataforma (DAM)
- Técnico Superior en Administración de Sistemas Informáticos en Red (ASIR)
- Formación especializada en Big Data, IA y Deep Learning (PyTorch, TensorFlow)

EXPERIENCIA:
- Programador Técnico Industrial (Esycontrol, 2022 - 2023): Programación de sistemas de control, automatización de procesos, gestión de flujos de trabajo técnicos.
- Proyectos Personales (GitHub): Implementación de algoritmos de búsqueda en IA (A*, BFS, DFS), configuración de pipelines de datos y brokers de mensajería MQTT/Mosquitto para IoT.
HABILIDADES: Python, .NET, Docker, SQL, Git, Linux.
"""

oferta_empleo_raw = """
OFERTA: Ingeniero de Inteligencia Artificial / Data Engineer Junior
Empresa tecnológica en expansión busca perfil técnico para incorporación inmediata.
Requisitos obligatorios:
- Dominio fluido de Python y entornos de desarrollo de software.
- Conocimientos en contenedores (Docker) y despliegue de scripts o modelos.
- Interés o experiencia demostrable en arquitecturas de datos, Inteligencia Artificial, automatizaciones o pipelines de datos.
- Residencia en España o disponibilidad para trabajar en remoto.
Se valorará positivamente haber trabajado en proyectos de automatización industrial, IoT o algoritmos lógicos complejos.
"""

# =====================================================================
# 4. DEFINICIÓN DE LAS TAREAS SECUENCIALES
# =====================================================================
tarea_analisis = Task(
    description=f"Analiza detalladamente esta oferta de empleo:\n\n{oferta_empleo_raw}\n\nExtrae las 5 habilidades clave obligatorias, los puntos extra valorables y el enfoque que busca la empresa.",
    expected_output="Un reporte ejecutivo detallando las keywords y necesidades críticas de la empresa contratante.",
    agent=reclutador
)

tarea_adaptacion = Task(
    description=f"Coge el CV original del usuario:\n\n{cv_usuario_raw}\n\nUtilizando el reporte del Reclutador, adapta las secciones de Perfil y Experiencia Profesional. Modifica la redacción para destacar las habilidades de IA, Docker, pipelines y la parte industrial que encaja con los puntos extra. Mantén un formato estructurado en Markdown profesional.",
    expected_output="Un borrador del currículum adaptado estructurado en Markdown.",
    agent=redactor
)

# =====================================================================
# 5. ORQUESTACIÓN DEL EQUIPO
# =====================================================================
crew = Crew(
    agents=[reclutador, redactor],  # Simplificado a 2 agentes para asegurar velocidad en el test
    tasks=[tarea_analisis, tarea_adaptacion],
    process=Process.sequential,
    memory=False,
    cache=False
)

# =====================================================================
# 6. ¡FUEGO!
# =====================================================================
if __name__ == "__main__":
    print("Iniciando flujo de agentes de IA con parche de estabilidad...")
    resultado_final = crew.kickoff()
    
    print("\n" + "="*40)
    print("      CURRÍCULUM FINAL ADAPTADO")
    print("="*40 + "\n")
    print(resultado_final)