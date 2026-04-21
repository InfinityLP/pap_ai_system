# Documentación del Sprint - PAP AI SYSTEM

## 1. Rediseño de Interfaz de Usuario (UI/UX)
**Objetivo:** Crear una interfaz moderna, inmersiva y que se vea como un producto final (semejante a aplicaciones de análisis modernas).
*   **Migración a CustomTkinter:** Se eliminó la dependencia exclusiva de Tkinter clásico y se incorporó la librería `customtkinter` para añadir componentes modernos con bordes redondeados, soporte para modo oscuro adaptativo y estética "Neon/Hacker".
*   **Layout Profesional:** Se diseñó una cuadrícula (grid) adaptativa que imita un formato vertical u orientado a móvil/tablet (420x860).
*   **Indicadores Visuales y Barras de Progreso:** El análisis de visión (detección de imágenes) ya no se muestra como simple texto plano. Ahora genera un ranking **Top 3 de predicciones** integrando barras de progreso visuales con los colores temáticos y la latencia del escaneo estimada en milisegundos.
*   **Zona de Escaneo (Live Scan):** Se agregó un área con aspecto de mira digital y etiquetas "60 FPS" que actúan visualmente como visor de la cámara o imagen subida.

## 2. Renovación del Sistema de Chat ("Estilo ChatGPT")
**Objetivo:** Darle una sensación de asistente avanzado que responde de forma natural e inteligente.
*   **Burbujas de Chat (Chat Bubbles):** La interfaz divide la conversación en "Tú" y el "Sistema", justificando el texto del usuario a la derecha y las respuestas del sistema a la izquierda.
*   **Chips de Acciones Rápidas (Shortcuts):** Se introdujeron botones inferiores como *Nutrients*, *Harvest Date*, *Soil Info* y *Pest Check*, permitiendo realizar consultas inmediatas de contexto a la AI sobre el último análisis realizado.
*   **Integración a Internet (Búsqueda Autónoma):** Se modificó el sistema para que, si no encuentra una respuesta en memoria, busque en tiempo real en Wikipedia (ES/PT) y aprenda la respuesta para el futuro.

## 3. Nuevas Funcionalidades "Premium" (Sprint Actual)
**Objetivo:** Elevar el valor tecnológico del proyecto sin depender de bases de datos externas complejas.
*   **Soporte de Cámara en Tiempo Real:** Se añadió el botón "CAMERA" que activa la webcam local mediante **OpenCV**. Permite ver el flujo de video en vivo dentro de la propia interfaz y capturar una imagen con el botón dinámico "CAPTURE" para su análisis inmediato.
*   **Generación de Reportes PDF:** Se integró la librería **fpdf2**. Ahora, tras cualquier análisis exitoso, el usuario puede hacer clic en el botón "PDF" para guardar un reporte técnico profesional que incluye la fecha, el objeto detectado y las probabilidades del motor de IA.
*   **Reloj de Sistema y UX Polish:** Se añadió un reloj en tiempo real, efectos de escaneo visual (línea láser) y un botón de información ("ℹ️") para mostrar los créditos del autor.
*   **Gestión de Memoria en JSON:** Se optó por persistir el aprendizaje en archivos `.json` estructurados para mantener la simplicidad exigida, evitando la sobrecarga de configurar servidores de bases de datos, pero manteniendo la persistencia de datos entre sesiones.

## 4. Multi-threading y Rendimiento
*   **Operaciones Asíncronas:** Tanto la carga del modelo como el procesamiento de imágenes y las capturas de cámara corren en hilos separados, garantizando que la interfaz nunca se bloquee ("Not Responding") durante procesamientos pesados.

## Pasos para los siguientes sprints:
1.  **Diagnóstico de Patologías:** Ampliar la capacidad de detección para identificar no solo la especie, sino posibles enfermedades o estados de maduración anómalos.
2.  **Dashboard de Estadísticas:** Crear un mini-panel que resuma cuántos análisis se han hecho desde que se instaló la app (basado en el archivo JSON).
