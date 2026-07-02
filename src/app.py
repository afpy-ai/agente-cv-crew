import os
from crewai import Agent, Task, Crew, Process
from langchain_groq import ChatGroq

# 1. CONFIGURACIÓN DE LAS LLAVES DE API
# Reemplaza con tu clave real de OpenAI. 
# Nota: gpt-4o-mini es baratísimo para hacer pruebas y vuela.
os.environ["GROQ_API_KEY"] = "TU_CLAVE_GSK_DE_GROQ_AQUI"

# Inicializamos Llama 3.1 de 70B a través de Groq
llm = ChatGroq(model="llama-3.1-70b-versatile", temperature=0.2)

# 2. DEFINICIÓN DEL EQUIPO DE AGENTES
reclutador = Agent(
    role="Reclutador Técnico Senior",
    goal="Analizar ofertas de empleo y extraer los requisitos técnicos esenciales y palabras clave para filtros ATS.",
    backstory="Eres un reclutador experto en el sector tecnológico en España. Sabes exactamente qué buscan las empresas y qué términos técnicos indexan los filtros automáticos de los portales de empleo.",
    verbose=True,
    llm=llm
)

redactor = Agent(
    role="Consultor de Carreras y Experto en CVs",
    goal="Adaptar el CV del usuario para alinearlo perfectamente con los requisitos de la oferta de trabajo, destacando el valor real.",
    backstory="Eres un redactor profesional de currículums técnicos. Tu habilidad consiste en coger el historial de un profesional y redactar sus logros usando el vocabulario exacto de la oferta, sin inventar jamás información nueva.",
    verbose=True,
    llm=llm
)

auditor = Agent(
    role="Auditor de Veracidad de Datos",
    goal="Garantizar que el CV adaptado final sea 100% fiel al historial original del usuario y no contenga alucinaciones.",
    backstory="Eres un auditor estricto y desconfiado. Tu único trabajo es comparar el texto final generado con el CV original del usuario. Si el redactor inventó una tecnología, años de experiencia o un título que no estaba en el origen, obligas a corregirlo.",
    verbose=True,
    llm=llm
)

# 3. DATOS DE ENTRADA (Simulando lo que metería un usuario en tu SaaS)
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

# 4. DEFINICIÓN DE LAS TAREAS SECUENCIALES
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

tarea_auditoria = Task(
    description=f"Compara minuciosamente el borrador del CV adaptado con el CV original del usuario ({cv_usuario_raw}). Comprueba que no se hayan añadido tecnologías que el usuario no conoce (por ejemplo, si no sabe Kubernetes, que no aparezca). Asegúrate de que el formato Markdown sea impecable y esté listo para producción.",
    expected_output="El currículum final óptimo y verídico adaptado en formato Markdown.",
    agent=auditor
)

# 5. ORQUESTACIÓN DEL EQUIPO (THE CREW)
crew = Crew(
    agents=[reclutador, redactor, auditor],
    tasks=[tarea_analisis, tarea_adaptacion, tarea_auditoria],
    process=Process.sequential  # Se ejecutan en orden estricto: 1 -> 2 -> 3
)

# 6. ¡FUEGO! (KICKOFF)
if __name__ == "__main__":
    print("Iniciando flujo de agentes de IA...")
    resultado_final = crew.kickoff()
    
    print("\n" + "="*40)
    print("      CURRÍCULUM FINAL ADAPTADO")
    print("="*40 + "\n")
    print(resultado_final)