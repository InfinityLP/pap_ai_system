# 🌿 AetherFlora AI — Documentación para Presentación PowerPoint

> **Versión:** 6.4 PRO Vision (Clean Code / Thesis Grade)
> **Autor:** Gilberto Alejandro Otaño González  
> **Localización:** Portugal, 2026  
> **Estado:** Producción Local Portable (Zero-DB, Thread-Safe)

---

## 📌 

- **Título del Proyecto:** AetherFlora AI  
- **Subtítulo:** Sistema Inteligente de Visión Artificial y Asistente Conversacional para Análisis Botánico  
- **Autor:** Gilberto Alejandro Otaño González  
- **Contexto Académico:** Proyecto de Aprendizaje Profesional (PAP)  
- **Fecha:** 2026  
- **Logotipo / Icono sugerido:** 🌿 (hoja verde sobre fondo oscuro con glow neón cyan `#00F5D4`)

---

## 📌

### Concepto

**AetherFlora AI** es un sistema híbrido que combina **Visión Artificial** y **Procesamiento de Lenguaje Natural (NLP)** para el análisis inteligente de frutas y plantas.

| Componente del nombre | Significado |
|---|---|
| **Aether** | El espacio digital futurista, la capa intangible de inteligencia |
| **Flora** | La conexión orgánica con la naturaleza, las plantas y la botánica |

### Propósito

Servir como herramienta de diagnóstico inteligente para:
- 🔬 **Identificar** frutas y plantas a partir de imágenes (cámara o archivo)
- 🤖 **Asistir** al usuario con información nutricional, beneficios y recetas vía chatbot
- 📄 **Generar** reportes PDF profesionales con los resultados del análisis
- 🌐 **Operar** de forma 100% local, sin depender de APIs externas de pago

---

## 📌 

### ¿Para quién es AetherFlora?

| Público | Caso de Uso |
|---|---|
| 🎓 **Estudiantes de Biología / Botánica** | Identificación rápida de especies de frutas a partir de fotos |
| 🌾 **Agricultores** | Verificación visual de productos, control de calidad |
| 🏫 **Instituciones Educativas** | Herramienta didáctica para aulas de botánica y ciencias naturales |
| 🧑‍💻 **Investigadores** | Prototipo de sistema de visión artificial aplicado a agricultura |

### Escenarios Reales

1. Un estudiante fotografía una fruta desconocida → AetherFlora la identifica con un **Top 3 de probabilidades**
2. Un agricultor quiere saber los nutrientes de sus cultivos → pregunta al **chatbot integrado**
3. Un profesor necesita evidencia para una evaluación → genera un **reporte PDF** con resultados

---

## 📌 

### Lenguaje Principal
- **Python 3.11+** — Backend, visión artificial, NLP, generación de PDF

### Bibliotecas y Frameworks

| Categoría | Tecnología | Uso |
|---|---|---|
| **Interfaz Gráfica** | `customtkinter` | GUI moderna con modo oscuro, bordes redondeados, estética Neon/Hacker |
| **Visión (Clasificación)** | `PyTorch` + `torchvision` | Red neuronal EfficientNet_B0 (pretrained ImageNet) para clasificación |
| **Visión (Detección)** | `ultralytics` (YOLOv8 Nano) | Detección de objetos múltiples en la imagen |
| **Detección de IA** | `transformers` (HuggingFace) | Modelo `dima806/ai-generated-image-detection` para detectar imágenes generadas por IA |
| **Procesamiento de Imagen** | `OpenCV` + `Pillow (PIL)` | Streaming de webcam en tiempo real, manipulación de imágenes |
| **NLP — Intención** | `scikit-learn` (TF-IDF + LogisticRegression) | Clasificación de intención del usuario (saludo, pregunta, beneficios, recetas...) |
| **NLP — Preprocesamiento** | `re` (regex) | Normalización de texto (minúsculas, eliminar caracteres especiales) |
| **Búsqueda de Conocimiento** | `requests` | Conexión con Pollinations AI (LLM gratuito) como fallback inteligente y offline-like |
| **Generación de PDF** | `fpdf2` | Reportes técnicos profesionales con colores del sistema |
| **Persistencia** | `JSON` (archivos locales) | Memoria de chat, estado del sistema, aprendizaje autónomo |
| **Concurrencia** | `threading` (módulo estándar) | Multihilos y bloqueos (`threading.Lock`) en modelos y memoria para operaciones IO seguras |
| **Arquitectura UI** | `CustomTkinter` | Vistas particionadas (`app_tabs.py`) y Cierre Seguro (`WM_DELETE_WINDOW`) |

### Archivo `requirements.txt` Actual
```
customtkinter, pillow, opencv-python, fpdf2, torch, torchvision,
ultralytics, transformers, requests, scikit-learn
```

---

## 📌 

### Diseño Modular (5 Módulos)

```
┌──────────────────────────────────────────────────────────┐
│                AetherFlora AI v6.4 PRO Vision             │
├──────────────┬───────────────┬────────────────────────────┤
│  FRONTEND    │  PROCESAMIENTO│  DATOS (Portables)         │
│  /interface  │  /vision      │  /data                     │
│  app.py      │  predict.py   │  knowledge_base.json       │
│  app_tabs.py │  ai_detector  │  config.json (GDPR)        │
│  ui_constants│  train_tfr.py │  last_snap.png             │
├──────────────┼───────────────┼────────────────────────────┤
│  NLP         │  RAZONAMIENTO │  NÚCLEO                    │
│  /nlp        │  /reasoning   │  /core                     │
│  intent_model│  smart_resp.  │  system_state.py           │
│  text_prepro.│  (hilos / lock│  (Logger, Rutas Globales)  │
└──────────────┴───────────────┴────────────────────────────┘
```

### Flujo de Datos General

```
Usuario → [Interfaz GUI] → [Módulo de Visión] → Top 3 Resultados
                          → [Módulo NLP]       → Chatbot Inteligente
                          → [Módulo PDF]       → Reporte Exportable
```

---

## 📌 

```text
/pap_ai_system                        (Raíz del proyecto)
├── core/                              🧠 Núcleo del sistema
│   ├── __init__.py
│   ├── system_state.py                Estado global (idioma, última imagen, predicciones)
│   └── memory.json                    Memoria persistente del core
├── data/                              💾 Datos de sesión e Inteligencia Local
│   ├── knowledge_base.json            Base de Conocimiento estática (Zero-DB)
│   ├── config.json                    Configuración global y persistencia GDPR
│   ├── chat_memory.json               Memoria aprendida del chatbot
│   └── last_snap.png                  Última captura de cámara
├── datasets/                          📁 Datos de entrenamiento
│   └── Fruit-Images-Dataset/          Dataset Kaggle (Training/ + Test/)
├── interface/                         🖥️ Interfaz Gráfica
│   ├── __init__.py
│   ├── app.py                         Aplicación principal (1295 líneas, CustomTkinter)
│   ├── static/                        CSS y JS (assets web)
│   └── templates/                     index.html (template base)
├── nlp/                               🗣️ Procesamiento de Lenguaje Natural
│   ├── __init__.py
│   ├── intent_model.py                Modelo de intención (TF-IDF + Logistic Regression)
│   └── text_preprocess.py             Normalización de texto
├── reasoning/                         🧩 Motor de Razonamiento
│   ├── __init__.py
│   ├── smart_response.py              Pipeline de respuesta inteligente (Logs + Locks)
│   └── voice_engine.py                Motor TTS para lectura de respuestas
├── vision/                            👁️ Visión Artificial
│   ├── __init__.py
│   ├── predict.py                     Pipeline de predicción (241 líneas)
│   ├── ai_detector.py                 Detector de imágenes generadas por IA
│   ├── train_transfer.py              Script de entrenamiento (Transfer Learning)
│   └── checkpoint.pth                 Modelo entrenado (~9.8 MB)
├── venv/                              Entorno virtual Python
├── requirements.txt                   Dependencias del proyecto
├── run_pap_ai.bat                     Script de inicio (Windows)
├── yolov8n.pt                         Modelo YOLOv8 Nano (~6.5 MB)
├── test_inference.py                  Test de inferencia
├── test_torch.py                      Test de PyTorch
├── Project_Documentation.md           Documentación técnica completa
├── Sprint_Documentation.md            Documentación de sprints
└── AetherFlora_Specs.md               Este archivo (especificaciones)
```

---

## 📌 

### Robustez y Estándar Académico (Grado Tesis)

El sistema ha sido blindado para garantizar una ejecución impecable sin dependencias de infraestructura externa:

1. **Zero-DB (100% Portable):** En lugar de requerir SQL o MongoDB, toda la persistencia (Configuración, Memoria del Chat y la Base de Conocimientos Botánica) opera sobre esquemas `.json` ligeros y estáticos cargados en memoria.
2. **Concurrencia Segura (Thread-Safe):** La inicialización de modelos de inferencia pesados (YOLO, EfficientNet, NLP, Detección IA) está envuelta en bloqueos de hilo (`threading.Lock()`). Esto evita fugas de RAM y crashes al realizar múltiples consultas simultáneas desde la UI.
3. **Manejo Estricto de Errores e I/O:** No existen "fallos silenciosos". Todo error I/O se canaliza mediante un `Logger` global. Además, la aplicación sobreescribe el evento `WM_DELETE_WINDOW` garantizando que hilos secundarios y webcams se liberen (Graceful Shutdown) siempre.
4. **GDPR y Privacidad:** El uso del feed en vivo de la cámara pide consentimiento explícito del usuario y registra esta decisión persistentemente en `config.json`.

---

## 📌 

### Arquitectura Dual: YOLOv8 + EfficientNet_B0

El sistema usa una **arquitectura de dos etapas** para máxima precisión:

#### Etapa 1 — Detección de Objetos (YOLOv8 Nano)
- **Modelo:** `yolov8n.pt` (6.5 MB, ultralytics)
- **Función:** Detectar y localizar objetos (frutas) en la imagen
- **Umbral:** Confianza > 60% para detección directa, > 30% para recorte + clasificación
- **Salida:** Bounding boxes con coordenadas (x1, y1, x2, y2)

#### Etapa 2 — Clasificación (EfficientNet_B0)
- **Modelo:** Pre-entrenado en ImageNet (1000 clases)
- **Función:** Clasificar cada recorte detectado por YOLO
- **Proceso:** Softmax → Top 3 probabilidades → Normalización de etiquetas
- **Resolución:** Imágenes redimensionadas a 224×224 px

#### Lógica de Color (Manzanas)
- Análisis de color dominante usando **HSV** en OpenCV
- Si el 8%+ de los píxeles son rojos → `Maçã Vermelha / Manzana Roja`
- Si no → `Maçã Verde / Manzana Verde`

#### Flujo Completo
```
Imagen → [YOLOv8: Detecta objetos] 
            ↓ (si detecta con >60%)
         [Resultado directo]
            ↓ (si detecta con 30-60%)
         [Recorte → EfficientNet: Clasifica]
            ↓ (si YOLO no detecta nada)
         [EfficientNet: Imagen completa → Top 10 → Merge → Top 3]
            ↓
         [Normalización de etiquetas → Traducción PT/ES]
            ↓
         Top 3 Resultados con porcentajes
```

### Frutas Soportadas (20 clases)
| Fruta | PT | ES |
|---|---|---|
| Apple (Red/Green) | Maçã Vermelha / Verde | Manzana Roja / Verde |
| Banana | Banana | Plátano |
| Pineapple | Ananás | Piña |
| Strawberry | Morango | Fresa |
| Orange | Laranja | Naranja |
| Lemon | Limão | Limón |
| Fig | Figo | Higo |
| Pomegranate | Romã | Granada |
| Cucumber | Pepino | Pepino |
| Bell Pepper | Pimento | Pimiento |
| Tomato | Tomate | Tomate |
| Mango | Manga | Mango |
| Pear | Pera | Pera |
| Plum | Ameixa | Ciruela |
| Grape | Uva | Uva |
| Watermelon | Melancia | Sandía |
| Peach | Pêssego | Melocotón |
| Squash | Abóbora | Calabaza |
| Zucchini | Curgete | Calabacín |

---

## 📌 

### Funcionalidad Exclusiva: Detección de Imágenes Generadas por IA

- **Modelo:** `dima806/ai-generated-image-detection` (Hugging Face)
- **Pipeline:** `transformers` (image-classification)
- **Función:** Tras cada análisis de imagen, el sistema evalúa si la imagen fue generada por inteligencia artificial
- **Salida:** Probabilidad de 0% a 100% de ser IA
- **Integración:** El resultado se muestra automáticamente en el chat del asistente

**Ejemplo de mensaje:**
> 🤖 Esta imagen tiene un 23% de probabilidad de ser generada por IA.

---

## 📌 

### Proceso de Fine-Tuning

| Parámetro | Valor |
|---|---|
| **Modelo Base** | MobileNetV2 (pretrained ImageNet) |
| **Dataset** | Fruit-Images-Dataset (Kaggle) |
| **Resolución** | 224 × 224 px |
| **Batch Size** | 32 |
| **Épocas** | 15 |
| **Learning Rate** | 1e-4 (Adam optimizer) |
| **Congelamiento** | Primeras 10 capas congeladas |
| **Pérdida** | CrossEntropyLoss |
| **Checkpoint** | `checkpoint.pth` (~9.8 MB) |

### Data Augmentation
- RandomResizedCrop(224)
- RandomHorizontalFlip
- RandomRotation(20°)
- ColorJitter (brillo ±20%, contraste ±20%)
- Normalización ImageNet `[0.485, 0.456, 0.406]`

### Validación
- Dataset separado (Training/ + Test/)
- Se guarda el modelo con mejor `val_accuracy`
- Salida: `Epoch X: Train=0.XXXX | Val=0.XXXX`

---

## 📌 

### Pipeline de Respuesta Inteligente (8 etapas)

```
Mensaje del Usuario
     ↓
[1] Detección de identidad (¿quién eres?, ¿qué es AetherFlora?)
     ↓
[2] Reemplazo de contexto ("esta fruta" → última fruta analizada)
     ↓
[3] Clasificación de intención (NLP: TF-IDF + Logistic Regression)
     ↓
[4] Manejo de intenciones locales (saludo, estado, imagen)
     ↓
[5] Búsqueda en Base de Conocimiento local (KB offline con 20 frutas × 2 idiomas)
     ↓
[6] Búsqueda en memoria caché (JSON persistente)
     ↓
[7] Fallback inteligente a Pollinations AI → Aprende y guarda
     ↓
[8] Respuesta amigable de "no encontrado"
```

### Intenciones del NLP (6 categorías)

| Intención | Ejemplos de entrada |
|---|---|
| `saludo` | "hola", "buenos días", "olá" |
| `imagen` | "analiza la imagen", "qué hay en la imagen" |
| `estado` | "estado del sistema", "cómo estás" |
| `pregunta_general` | "qué es una manzana", "háblame de..." |
| `beneficios` | "cuáles son los beneficios", "nutrición" |
| `contraindicaciones` | "contraindicaciones de...", "me hace mal" |
| `recetas` | "recetas con plátano", "cómo preparar..." |

### Base de Conocimiento Offline

- **10 frutas** con información completa en **2 idiomas** (PT y ES)
- Cada entrada incluye: emoji, nombre, descripción, beneficios (✅) y contraindicaciones (⚠️)
- **Frutas incluidas:** Maçã, Banana, Laranja, Tomate, Pitahaya, Pera, Morango, Abacaxi, Limão, Manga

### Auto-Aprendizaje
- Cuando Pollinations AI responde exitosamente, la respuesta se guarda en `data/chat_memory.json`
- En consultas futuras idénticas, se usa la respuesta almacenada (0ms de latencia)
- Formato de clave: `{IDIOMA}::{texto_normalizado}`

---

## 📌

### Estética del Sistema

| Propiedad | Valor |
|---|---|
| **Tema** | Modo Oscuro exclusivo (Neon/Hacker) |
| **Color de fondo** | `#080E12` (casi negro) |
| **Color primario** | `#00F5D4` (cyan neón / turquesa) |
| **Color secundario** | `#8B5CF6` (violeta) |
| **Color de éxito** | `#22C55E` (verde) |
| **Color de alerta** | `#F59E0B` (ámbar) |
| **Color de error** | `#EF4444` (rojo) |
| **Texto principal** | `#F5F8F8` (blanco suave) |
| **Texto secundario** | `#94A3B8` (gris azulado) |
| **Fuente título** | Orbitron (futurista) |
| **Framework** | CustomTkinter |
| **Ventana** | 1100×900 px (mínimo 1050×800) |

### 5 Pestañas de Navegación (Sidebar)

| # | Icono | Pestaña | Función |
|---|---|---|---|
| 1 | 🏠 | **Dashboard** | Panel principal con visor de imagen, botones de escaneo, Top 3 resultados, estadísticas rápidas |
| 2 | 🔬 | **Análisis de Frutas** | Vista detallada del último análisis con medallas (🥇🥈🥉) y exportación PDF |
| 3 | 🤖 | **Asistente IA** | Chatbot con burbujas de conversación, chips de acción rápida, barra de entrada |
| 4 | 📂 | **Histórico** | Lista cronológica de todos los análisis realizados (nombre, precisión, hora) |
| 5 | ⚙️ | **Configuración** | Idioma, resolución de cámara, umbral de confianza, auto-guardar, gestión de datos |

### Elementos Visuales Destacados

- **Splash Screen animado** con barra de progreso y logo al iniciar
- **Animación de escaneo láser** (línea cyan que baja por la imagen)
- **Barras de progreso** con colores temáticos para el Top 3
- **Burbujas de chat** estilo ChatGPT (usuario a la derecha, bot a la izquierda con avatar 🤖)
- **Chips de acción rápida** (🍎 Frutas, 🥗 Nutrición, 🌱 Salud, 🍳 Recetas)
- **Toast notifications** animados con autocierre (2.5 segundos)
- **Badge de cámara** que cambia entre "LIVE" (verde) y "CAM OFF" (rojo)
- **Popup de autor** con información del desarrollador y versión

---

## 📌 

### 1. 📷 Escaneo Dual
- **Archivo:** Carga de imagen desde explorador de archivos (PNG, JPG, JPEG, BMP, WebP)
- **Cámara:** Activación de webcam en tiempo real con botón de captura
- Streaming a 60 FPS con thread dedicado

### 2. 🏆 Ranking Top 3 con Probabilidades
- Visualización con medallas (🥇🥈🥉) y barras de progreso
- Porcentajes de confianza calculados por softmax
- Colores diferenciados: Cyan (#00F5D4), Violeta (#8B5CF6), Ámbar (#F59E0B)

### 3. 🤖 Chatbot Inteligente con Auto-Aprendizaje
- Respuestas contextualizadas basadas en la última fruta analizada
- Base de conocimiento offline con 20 entradas (10 frutas × 2 idiomas)
- Fallback a Pollinations AI con persistencia automática en JSON
- Detección de intenciones con Machine Learning (TF-IDF + Logistic Regression)

### 4. 🧠 Detección de Imágenes IA
- Modelo HuggingFace para detectar si la imagen fue generada por IA
- Probabilidad mostrada automáticamente tras cada análisis

### 5. 🌐 Soporte Bilingüe (PT/ES)
- Toda la interfaz traducida dinámicamente
- Sistema de traducción con diccionario de ~50 claves
- Base de conocimiento duplicada en ambos idiomas
- Cambio de idioma en tiempo real sin reiniciar

### 6. 📄 Exportación de Reportes PDF
- Reportes profesionales con los colores del sistema (modo oscuro)
- Incluye: título, objeto principal, Top 3 con porcentajes, fecha/hora
- Formato A4, colores personalizados, tipografía Arial
- Guardado con diálogo de selección de archivo

### 7. ⚙️ Panel de Configuración Avanzada
- Resolución de cámara configurable (640×480, 1280×720, 1920×1080)
- Umbral de confianza ajustable (slider 10%–95%)
- Auto-guardado de reportes (toggle on/off)
- Limpieza de histórico y memoria del chat
- Información de versión y créditos

### 8. 📊 Dashboard con Estadísticas
- Total de análisis realizados
- Modelo IA activo (MobileNetV2)
- Precisión media de todos los análisis
- Idioma actual del sistema

---

## 📌 

### SYSTEM_STATE (Diccionario Python)

```python
SYSTEM_STATE = {
    "mode": "menu",           # menu | image | chat
    "language": "PT",         # PT (Portugués) | ES (Español)
    "last_image": None,       # Nombre de la última fruta detectada
    "last_predictions": [],   # Lista de predicciones Top 3
    "chat_history": [],       # Historial de conversación
    "project_name": "AetherFlora AI"
}
```

- Compartido entre **todos los módulos** (core, vision, nlp, reasoning, interface)
- El idioma afecta: traducciones de UI, etiquetas de frutas, respuestas del chatbot, búsquedas en Wikipedia

---

## 📌 
### Estrategia de Hilos

| Operación | Thread | Razón |
|---|---|---|
| Carga del modelo IA | Thread separado | Evitar bloqueo de UI durante ~3-5 segundos de carga |
| Inferencia de imagen | Thread separado | Procesamiento pesado (CPU/GPU) sin congelar la interfaz |
| Streaming de cámara | Thread separado | Loop continuo a ~60 FPS independiente del UI |
| Respuestas del chatbot | Thread separado | Las consultas a Pollinations/Gemini pueden tardar |
| Escritura de memoria JSON | Thread daemon | Guardar sin afectar la responsividad |

### Sincronización
- `threading.Lock` para acceso concurrente al caché de memoria
- `self.after(0, callback)` para actualizar la UI desde threads secundarios (thread-safe de Tkinter)
- Todos los threads son `daemon=True` (se cierran al cerrar la app)

---

## 📌 

### Archivos de Datos

| Archivo | Ubicación | Función |
|---|---|---|
| `data/chat_memory.json` | /data | Respuestas aprendidas del chatbot (clave: `{IDIOMA}::{texto}`) |
| `core/memory.json` | /core | Memoria persistente del núcleo del sistema |
| `reasoning/chat_memory.json` | /reasoning | Caché local del motor de razonamiento |
| `data/last_snap.png` | /data | Última imagen capturada por la cámara |
| `data/temp_capture.jpg` | /data | Imagen temporal durante procesamiento |

### Estructura de `chat_memory.json`
```json
{
  "ES::cuales son las ventajas de comer manzana": "Ventajas: ...",
  "PT::quais sao os beneficios da banana": "📚 **Wikipedia:** ..."
}
```

---

## 📌 

### Flujo 1: Escaneo de Imagen (Archivo/Cámara → Top 3)

```
1. Usuario selecciona imagen (archivo) o captura (cámara)
2. GUI muestra animación de escaneo (línea láser descendente)
3. Thread separado ejecuta predict_image():
   a. YOLOv8 busca objetos en la imagen
   b. Si detecta con >60% confianza → resultado directo
   c. Si detecta con 30-60% → recorte + EfficientNet clasifica
   d. Si YOLO no detecta → EfficientNet analiza imagen completa
4. Normalización de etiquetas (ej: "granny smith" → "apple")
5. Análisis de color (rojo/verde para manzanas)
6. Traducción al idioma activo (PT/ES)
7. Detector de IA evalúa la imagen
8. GUI actualiza: barras de progreso Top 3 + mensaje en chat
9. Resultado se añade al histórico
```

### Flujo 2: Conversación con el Chatbot

```
1. Usuario escribe mensaje o toca chip de acción rápida
2. GUI muestra burbuja "⏳ A processar..." (estado thinking)
3. Thread separado ejecuta generate_response():
   a. ¿Es pregunta de identidad? → Respuesta predefinida
   b. ¿Contiene palabra de contexto? → Sustituir por última fruta
   c. Detectar intención con modelo NLP
   d. ¿Intención es saludo/estado/imagen? → Respuesta directa
   e. ¿Fruta conocida en KB local? → Devolver info según intención
   f. ¿Existe en caché JSON? → Devolver respuesta guardada
   g. ¿Intención válida? → Consultar Pollinations AI → Guardar en JSON
   h. → Respuesta amigable de "no encontrado"
4. GUI actualiza burbuja de "procesando" con la respuesta real
```

### Flujo 3: Exportación PDF

```
1. Usuario presiona "Exportar PDF" (en Análisis o Configuración)
2. Verificación: ¿existe una última imagen analizada?
3. Diálogo de guardado de archivo (.pdf)
4. Generación con fpdf2:
   - Fondo oscuro (#080E12)
   - Banner de cabecera (#0F171E)
   - Título cyan (#00F5D4)
   - Caja de contenido con resultados
   - Top 3 con porcentajes
   - Fecha y hora del análisis
5. Toast de confirmación: "Relatório exportado: nombre.pdf"
```

---

## 📌

### Implementación

- Diccionario Python `T` con **~50 claves** traducidas en PT y ES
- Función `t(key)` que devuelve el texto en el idioma activo del `SYSTEM_STATE`
- Cambio dinámico sin reiniciar la aplicación

### Ejemplo del Diccionario

```python
T = {
    "dashboard":       {"PT": "Dashboard",        "ES": "Panel"},
    "load_file":       {"PT": "📁 CARREGAR FICHEIRO", "ES": "📁 CARGAR ARCHIVO"},
    "connect_cam":     {"PT": "📷 LIGAR CÂMARA",   "ES": "📷 CONECTAR CÁMARA"},
    "assistant_header":{"PT": "🤖 ASSISTENTE AETHERFLORA", "ES": "🤖 ASISTENTE AETHERFLORA"},
    # ... ~50 claves más
}
```

### Configuración de IA de Respaldo
- Conecta de forma transparente con Pollinations AI para simular un LLM local
- Resultados se cachean con prefijo de idioma (`PT::` o `ES::`)

---

## 📌 

### Principios SSDLC Aplicados

| Fase | Práctica |
|---|---|
| **Diseño** | Arquitectura modular, separación de responsabilidades |
| **Implementación** | Operación 100% local (sin APIs de pago), datos en JSON |
| **Privacidad** | Sin envío de datos a servidores externos (excepto Wikipedia público) |
| **Resiliencia** | Try/except en todas las operaciones de I/O, fallbacks múltiples |
| **Threading** | Threads daemon, locks para recursos compartidos |
| **Entrada de datos** | Normalización de texto, validación de archivos de imagen |

### GDPR / RGPD
- No se recopilan datos personales del usuario
- Las imágenes se procesan localmente y no se envían a ningún servidor
- El usuario puede **limpiar el histórico** y **la memoria del chat** desde Configuración
- Pollinations AI se consulta con prompts seguros y sin recopilar datos del usuario

---

## 📌 

### Código Fuente

| Métrica | Valor |
|---|---|
| Líneas de código total | ~2,100+ líneas Python |
| Archivo más grande | `interface/app.py` — 1,295 líneas |
| Módulos principales | 5 (core, interface, vision, nlp, reasoning) |
| Archivos Python | 9 archivos `.py` |
| Claves de traducción | ~50 (PT + ES) |
| Frutas soportadas | 20 clases con traducción bilingüe |
| Entradas de KB offline | 20 (10 frutas × 2 idiomas) |

### Modelos de IA

| Modelo | Tamaño | Propósito |
|---|---|---|
| EfficientNet_B0 (ImageNet) | ~20 MB (descarga automática) | Clasificación de frutas |
| YOLOv8 Nano | 6.5 MB | Detección de objetos |
| checkpoint.pth (MobileNetV2 fine-tuned) | 9.8 MB | Clasificación personalizada |
| ai-generated-image-detection | ~100 MB (descarga automática) | Detección de imágenes IA |
| TF-IDF + LogisticRegression | < 1 KB (in-memory) | Detección de intención NLP |

### Punto de Entrada
```batch
@echo off
set PYTHONPATH=.
.\venv\Scripts\python.exe interface\app.py
pause
```

---

## 📌

### Sprint 1 — Rediseño UI/UX
- ✅ Migración de Tkinter clásico a CustomTkinter
- ✅ Layout profesional con grid adaptativa (420×860 → 1100×900)
- ✅ Indicadores visuales con barras de progreso para el Top 3
- ✅ Zona de escaneo con aspecto de visor digital

### Sprint 2 — Sistema de Chat
- ✅ Burbujas de chat estilo ChatGPT (usuario ↔ sistema)
- ✅ Chips de acción rápida (Frutas, Nutrición, Salud, Recetas)
- ✅ Integración con Wikipedia (búsqueda autónoma + auto-aprendizaje)

### Sprint 3 — Funcionalidades Premium
- ✅ Cámara en tiempo real con OpenCV
- ✅ Generación de reportes PDF con fpdf2
- ✅ Reloj del sistema y efectos de escaneo visual
- ✅ Persistencia en JSON (sin bases de datos externas)

### Sprint 4 — Visión Avanzada (Actual)
- ✅ Arquitectura dual YOLOv8 + EfficientNet_B0
- ✅ Detección de múltiples frutas por imagen
- ✅ Detector de imágenes generadas por IA
- ✅ Dashboard completo con 5 pestañas
- ✅ Soporte bilingüe completo PT/ES

---

## 📌 

### Próximos Pasos Planeados

| # | Funcionalidad | Prioridad | Descripción |
|---|---|---|---|
| 1 | 🔬 Diagnóstico de Patologías | Alta | Detectar enfermedades o estados de maduración anómalos |
| 2 | 📊 Dashboard de Estadísticas | Media | Panel con resumen de análisis realizados históricamente |
| 3 | 🌐 Modo Offline Completo | Media | Modelo de chat embarcado sin necesidad de Wikipedia |
| 4 | 📱 Interfaz Web/Móvil | Baja | Migración a FastAPI + React para acceso remoto |
| 5 | 🌍 Más Idiomas | Baja | Añadir inglés y francés |

---

## 📌 

### Pasos para la Demo

1. **Inicio:** Ejecutar `run_pap_ai.bat` → Splash Screen con barra de carga
2. **Dashboard:** Mostrar el panel principal con estadísticas vacías
3. **Escaneo por archivo:** Cargar una imagen de fruta → Animación láser → Top 3 resultados
4. **Detección IA:** Observar el mensaje de probabilidad de imagen IA
5. **Chatbot:** Ir al Asistente → Preguntar "qué beneficios tiene esta fruta"
6. **Chips rápidos:** Tocar "🥗 Nutrición" → Respuesta contextualizada
7. **Cámara:** Activar webcam → Capturar → Analizar en tiempo real
8. **Cambio de idioma:** Alternar PT ↔ ES → Toda la UI cambia dinámicamente
9. **PDF:** Exportar reporte → Mostrar el archivo generado
10. **Configuración:** Ajustar umbral de confianza y resolución de cámara

---

## 📌 

### Logros Principales

- ✅ **Sistema funcional 100% local** — No depende de APIs de pago ni conexiones externas obligatorias
- ✅ **Visión Artificial avanzada** — Arquitectura dual (YOLO + EfficientNet) con 20 clases de frutas
- ✅ **Chatbot inteligente con auto-aprendizaje** — NLP local + Wikipedia + persistencia JSON
- ✅ **Detección de imágenes IA** — Funcionalidad innovadora usando modelos de HuggingFace
- ✅ **Interfaz profesional premium** — Diseño Neon/Dark con animaciones y UX moderna
- ✅ **Bilingüe nativo** — Portugués y Español con cambio dinámico sin reinicio
- ✅ **Reportes PDF profesionales** — Exportación con estilo visual del sistema
- ✅ **Multi-threaded** — UI siempre responsiva, sin bloqueos

### Valor Técnico Demostrado

| Área | Competencia |
|---|---|
| Deep Learning | Transfer Learning, Fine-Tuning, Detección de Objetos |
| NLP | Clasificación de intención, TF-IDF, Búsqueda semántica |
| UI/UX | CustomTkinter, Diseño responsivo, Animaciones |
| Ingeniería de Software | Arquitectura modular, Multi-threading, Persistencia |
| Compliance | SSDLC, GDPR, Privacidad por diseño |

---

## 📌 

### Tecnologías Principales
1. **PyTorch** — https://pytorch.org/
2. **Ultralytics YOLOv8** — https://docs.ultralytics.com/
3. **HuggingFace Transformers** — https://huggingface.co/
4. **CustomTkinter** — https://github.com/TomSchimansky/CustomTkinter
5. **scikit-learn** — https://scikit-learn.org/
6. **OpenCV** — https://opencv.org/
7. **Pollinations AI** — https://pollinations.ai/
8. **fpdf2** — https://pyfpdf.github.io/fpdf2/

### Dataset
- **Fruit Images Dataset** — Kaggle (Training + Test splits)

### Autor
- **Gilberto Alejandro Otaño González**
- Portugal, 2026
- Proyecto PAP AI System — AetherFlora AI v4.0 PRO

---

> **Nota:** Este documento contiene toda la información necesaria para construir una presentación PowerPoint completa del proyecto AetherFlora AI en su estado actual. Cada sección "DIAPOSITIVA" corresponde a una slide sugerida. El contenido puede adaptarse, resumirse o expandirse según las necesidades de la presentación.

---

## 📌 ACTUALIZACIÓN FINAL V6.0 (ANTES VS DESPUÉS)

Para la presentación final, el sistema sufrió una reingeniería completa orientada a la estabilidad extrema, usabilidad profesional y cero errores técnicos.

| Característica | Antes (V4.0) | Después (V6.0 Ultimate) |
|---|---|---|
| **Inteligencia Artificial (Chatbot)** | Usaba la librería no oficial `g4f`. Era altamente inestable, sufría alucinaciones constantes (afirmaba llamarse "Aria" u "Opera") y crasheaba sin internet. | Integración nativa con la **API Oficial de Google Gemini**. Respuesta instantánea, razonamiento experto en botánica. Incluye sistema automático de detección de modelo compatible para evitar errores 404 y fallbacks explícitos. |
| **Arquitectura de Motor IA** | No se podía apagar o forzar el comportamiento. | Nuevo **Selector Dual en Interfaz:** Permite alternar con un botón entre "Gemini (Nube)" y "Local (Wikipedia)" para exposiciones sin internet. Incluye guardado físico de la API Key (`api_key.txt`). |
| **Histórico de Escaneos** | Solo mostraba un texto genérico del objeto y su probabilidad. Al cambiar de pestaña se perdía información. | **Galería Dinámica Visual:** Captura, recorta y guarda miniaturas ultra-ligeras de 150x150px de cada objeto analizado en `data/gallery/`. El histórico ahora es totalmente visual. |
| **Manejo de Datos y Reportes** | El PDF generaba errores al intentar crear Códigos QR inservibles y sobreponía texto falso de "generado automáticamente". | **Exportación Dual (PDF + CSV):** Generador PDF purificado de errores. Añadido el sistema de exportación a un archivo CSV (Excel) para Data Science, demostrando la escalabilidad del sistema con un solo clic. |
| **Notificaciones UI** | Alertas silenciosas o bloqueantes. | Sistema de **Toasts Flotantes** estilo Android para confirmar exportaciones, guardado de API y cambios de motor, dándole un acabado 100% premium. |

---

## 📌 ACTUALIZACIÓN FINAL V6.4 (ANTES VS DESPUÉS)

Implementación definitiva de robustez, seguridad y manejo de modelos universales, llevando el sistema de una prueba de concepto a un producto grado-producción.

| Característica | Antes (V6.0) | Después (V6.4 Ultimate Pro) |
|---|---|---|
| **Enrutador de IA Local/Nube** | Dependía de Wikipedia para búsquedas locales y fallaba con Timeouts. | **Integración Limpia Gemini/Pollinations:** Selector UI purificado a "API (Gemini)" y "Local (Pollinations)". Se incrementó el Timeout a 30s eliminando bloqueos 504. El modo local ahora es un LLM completo (Pollinations AI) y responde cualquier pregunta. |
| **Visión Artificial (Color)** | Clasificaba naranjas o limones como "Manzana" simplemente porque el modelo topológico se confundía con la forma esférica. | **Validador Croma-Estructural (HSV):** Implementación de análisis espectral de píxeles (`verify_fruit_color`) para manzanas y naranjas. Si el YOLO dice Naranja pero la imagen no tiene al menos un 5% de color naranja, se penaliza drásticamente el puntaje, logrando cero falsos positivos en color. |
| **Seguridad de I/O** | Si la cámara se desconectaba o la API de IA no respondía, el sistema congelaba la UI y crasheaba la aplicación entera. | **Manejo de Excepciones Global:** Implementación de bloques Try/Except en `_camera_worker`, limites de memoria de 100 imágenes (`data/gallery`), protección de threads de audio y Timeouts de 8 segundos obligatorios en llamadas HTTP externas. |
| **Motor NLP / Base de Conocimiento** | La enciclopedia interna (Fallback offline) dependía de Wikipedia, descargando texto basura y fallando el contexto. | **KB Expandida + LLM de Respaldo:** Ahora cuenta con 20 frutas locales pre-cargadas (ES/PT). Se erradicó por completo Wikipedia en favor de un modelo LLM conversacional gratuito (Pollinations), permitiendo interacción libre sobre cualquier tema. |
| **Generación PDF y UI** | El PDF a veces usaba la imagen incorrecta y no tenía formato de auditoría. La UI de chat no se ajustaba (responsive) haciendo que los textos largos desbordaran. | **Responsive + Auditoría Oficial:** El PDF ahora tiene diseño de *Certificado Oficial de Análisis* e incluye correctamente el estado dinámico (`SYSTEM_STATE['last_image_path']`). El chat ahora implementa un redimensionamiento en vivo del `wraplength` de las burbujas (`bind("<Configure>")`) para una lectura impecable en cualquier pantalla. |
