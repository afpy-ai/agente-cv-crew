# 🤖 AI CV Customizer (Multi-Agent System)

Este proyecto implementa un sistema multi-agente autónomo utilizando **CrewAI** y **Groq** (con el modelo `Llama 3.1 8B`). Su objetivo principal es automatizar el proceso de adaptación de un currículum base para que encaje perfectamente con los requisitos y palabras clave (filtros ATS) de una oferta de empleo específica.

A diferencia de un prompt tradicional de un solo bloque, este software divide la carga cognitiva en agentes especialistas que simulan una cadena de montaje profesional.

---

## 🏗️ Arquitectura del Sistema y Flujo

El sistema opera de forma secuencial (`Process.sequential`), donde la salida del primer agente se convierte automáticamente en el contexto de entrada del segundo:

1. **Filtro ATS y Análisis:** El agente **Reclutador** destripa la oferta de empleo para identificar lo que la empresa busca de verdad.
2. **Redacción y Optimización:** El agente **Redactor** recibe las conclusiones del reclutador y reescribe las secciones clave del CV original, alineando los logros del candidato con la oferta sin inventar información.

---

## 🌟 Características Principales

* **Arquitectura Multi-Agente:** Flujo de trabajo segmentado para una mayor precisión y menor tasa de alucinaciones.
* **Coste Cero (Free Tier):** Integrado nativamente con la API de **Groq** utilizando el modelo ultra rápido `llama-3.1-8b-instant`.
* **Bypass de Compatibilidad:** Configurado mediante el protocolo de OpenAI redirigido a Groq para evitar errores de validación de datos en Pydantic.
* **Blindaje Antifallos (Monkey Patch):** Incluye una función interceptora que limpia las propiedades de caché (`cache_breakpoint`) inyectadas por CrewAI antes de enviar la petición, evitando crasheos por incompatibilidad con el backend de Groq.
* **Salida Estructurada:** Genera el resultado final directamente en formato **Markdown**, ideal para su posterior conversión a PDF o HTML.

---

## 🛠️ Requisitos e Instalación

Este proyecto utiliza **uv** como gestor de paquetes de Python de alta velocidad.

### 1. Clonar el repositorio y preparar el entorno
```bash
# Entrar a la carpeta del proyecto
cd agente-cv-crew

# Crear y activar el entorno virtual
uv venv
.venv\Scripts\activate  # En Windows (PowerShell)
source .venv/bin/activate  # En Linux/macOS
```

#### 2. Instalar dependencias
```bash
uv pip install crewai litellm langchain-groq
```

## 🚀 Uso y Configuración
1. Abre el archivo src/app.py.
2. Introduce tu API Key gratuita de Groq en la variable correspondiente:
```Python
CLAVE_GROQ = "gsk_tu_clave_aqui"
```
3. Ejecuta el script desde tu terminal:
```bash
python src/app.py
```

## 📂 Estructura del Código Principal (app.py)
- **Sección 0 (Monkey Patch)**: Intercepta `litellm.completion` para eliminar parámetros de caché que causan `BadRequestError` en Groq.
- **Sección 1 (LLM Setup)**: Inicializa la clase `LLM` apuntando a api.groq.com.
- **Sección 2 (Agentes)**: Define los roles, metas y trasfondos (backstory) del Reclutador y el Redactor.
- **Sección 3 (Inputs)**: Variables triples donde se almacena el CV original del usuario y la oferta de trabajo elegida.
- **Sección 4 (Tareas)**: Define los entregables esperados (`expected_output`) de cada fase del flujo.
- **Sección 5 (Orquestación)**: Instancia la `Crew` reuniendo a los agentes y las tareas de forma secuencial.