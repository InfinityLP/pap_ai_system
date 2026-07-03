# AetherFlora MR (Market-Ready) - Specifications Document

## 1. Project Overview
**Name:** AetherFlora MR (Fase 2.0)
**Objective:** Evolucionar el MVP académico de AetherFlora a un producto comercial de alto nivel para identificación de plantas, diagnóstico de enfermedades y asistencia botánica por IA.
**Target Platforms:** Android (MVP Inicial), iOS (Fase posterior).
**Business Model:** Freemium (Tier Básico gratuito, Tier Pro mediante suscripción).

---

## 2. Architecture & Technology Stack

### 2.1. Frontend (Mobile App)
*   **Framework:** Flutter (Dart).
*   **Design System:** Material Design 3. Se permite total libertad para modificar, iterar y embellecer la interfaz para lograr la máxima eficiencia y estética posible.
*   **Features:** Cámara AR (Realidad Aumentada) para escaneo rápido, animaciones fluidas, y soporte nativo offline.

### 2.2. Backend & Database
*   **BaaS (Backend as a Service):** Supabase.
*   **Database Engine:** PostgreSQL.
*   **Data Security (SSDLC & RGPD):** 
    *   Uso estricto de *Row Level Security (RLS)*: Los datos (imágenes y escaneos) están aislados por usuario.
    *   Cifrado en tránsito (TLS/SSL) y cifrado en reposo.
    *   Derecho al olvido: Opción de borrado total de cuenta y exportación de datos.

### 2.3. Inteligencia Artificial (Modelo Híbrido)
*   **Modo Online Robusto (Principal):**
    *   **Vision AI:** Modelo alojado en la nube altamente escalable (basado en arquitecturas Open Source 100% libres para uso comercial como YOLOX o EfficientDet) para identificación de especies, plagas, y estados de maduración con precisión de vanguardia.
    *   **LLM (Chatbot):** Conexión a modelos de vanguardia (ej. OpenAI GPT-4o, Google Gemini o Anthropic Claude) a través de API para proporcionar respuestas expertas, detalladas y contextuales.
*   **Modo Offline ("Paquete de Supervivencia Botánica"):**
    *   **Vision AI:** Modelo cuantizado e incrustado (TensorFlow Lite o CoreML) en el dispositivo.
    *   **LLM Local (SLM):** Modelo de lenguaje pequeño cuantizado (ej. Phi-3-mini GGUF o Llama-3-8B) corriendo de forma nativa a través de librerías como `llama.cpp` o `MLC LLM`.

---

## 3. Core Features & Gamification
1.  **Identificación Avanzada:** Especies, patologías (hongos, virus) y maduración de frutos.
2.  **AetherBot Híbrido:** Asistente botánico disponible con o sin internet.
3.  **PlantDex:** Sistema de colección de plantas descubiertas (Gamificación). Otorga medallas por rareza de especie o cantidad descubierta.
4.  **Mi Jardín:** Inventario personal con notificaciones push inteligentes sobre cuándo regar o fertilizar (Solo Online / Premium).
5.  **Multilenguaje (i18n):** Inglés (EN), Francés (FR), Español (ES) de forma nativa.

---

## 4. Licensing & External Tools

Para pasar a un entorno comercial, es crucial respetar las licencias del software de terceros:

### 4.1. Frameworks y Librerías de Código
*   **Flutter & Dart:** Licencia BSD 3-Clause (Permite uso comercial sin restricciones).
*   **Vision AI (YOLOX / EfficientDet):** Licencia Apache 2.0 (Permite uso comercial libre, modificación y distribución sin costo). Estos modelos reemplazarán al actual YOLOv8 (el cual es AGPL-3.0 y requiere pago para uso comercial privado), asegurando así que el núcleo de la IA visual sea totalmente gratuito para tu negocio. Además, arquitecturas como YOLOX igualan o superan la precisión y velocidad de la familia YOLO tradicional.
*   **Supabase:** Licencia Apache 2.0 (Permite uso comercial libre).
*   **TensorFlow Lite / PyTorch Mobile:** Licencia Apache 2.0 / BSD (Uso comercial libre).
*   **llama.cpp:** Licencia MIT (Uso comercial libre).

### 4.2. Modelos de Lenguaje (LLMs)
*   **APIs Cloud (Gemini, OpenAI):** Se pagan por uso (Pay-as-you-go). Sus términos comerciales prohíben usar los outputs para entrenar otros modelos de IA que compitan directamente con ellos, pero su integración en apps está permitida.
*   **LLM Locales (Phi-3, Qwen 2, Mistral):**
    *   *Phi-3-mini (Microsoft):* Licencia MIT (Totalmente libre para comercialización).
    *   *Qwen 2 / Mistral v0.3:* Licencia Apache 2.0 (Modelos extremadamente potentes, precisos y totalmente libres para comercialización sin límites ocultos ni restricciones de usuarios).

### 4.3. Datasets (Fine-Tuning)
*   Las imágenes para re-entrenar los modelos deben provenir de fuentes que permitan el uso comercial (ej. imágenes de dominio público, CC BY 4.0). Datos de *iNaturalist* bajo licencias CC BY-NC (Non-Commercial) **no pueden ser usados** para el modelo comercial a menos que se obtenga permiso de los autores.

---
*Documento generado para la fase Market-Ready de AetherFlora.*
