# Project Documentation: AetherFlora AI

## 1. Project Concept
**AetherFlora AI** is a vision-natural language hybrid system. The name combines "Aether" (representing the futuristic, digital space) with "Flora" (evoking the organic, nostalgic connection to nature). It serves as an intelligent diagnostic tool for agricultural and botanical analysis.

## 2. Technology Stack
*   **Primary Language:** Python 3.14
*   **User Interface:** CustomTkinter (Modernized Tkinter with Neon/Dark-mode support).
*   **Computer Vision Engine:** PyTorch & Torchvision (using **MobileNetV2** architecture via Transfer Learning).
*   **Image Processing:** OpenCV (Live Webcam streaming) & PIL (Image manipulation).
*   **Natural Language & Logic:** 
    *   `scikit-learn` (Intent detection).
    *   `wikipedia-api` (Real-time Wikipedia search for knowledge augmentation).
    *   `difflib` (Fuzzy matching for learned response retrieval).
*   **Reporting:** `fpdf2` (Dynamic PDF generation).
*   **Data Persistence:** JSON-based state and memory management (Self-learning database).
*   **Execution:** Multi-threading (Threading module) for non-blocking UI during inference and web searches.

## 3. System Architecture (Modular Design)
*   **Frontend (/interface):** Handles the Reactive UI, camera rendering, and chat bubble systems.
*   **Vision Module (/vision):** Contains the Pytorch model (`checkpoint.pth`), normalization transforms, and the prediction pipeline.
*   **Reasoning Module (/reasoning):** Orchestrates responses. Checks local memory → Checks base responses → Performs Internet Search → Saves to memory.
*   **NLP Module (/nlp):** Pre-processes text and detects user intent.
*   **Core (/core):** Manages the global `SYSTEM_STATE` (Language, project name, last scan data).

## 4. Key Features
1.  **Dual Scanning Mode:** File browse and live webcam capture support.
2.  **Top-3 Inference Ranking:** Visual probability bars with latency monitoring.
3.  **Autonomous Learning Bot:** GPT-style chatbot with real-time Wikipedia search integration.
4.  **Contextual Action Chips:** Dynamic queries (Nutrients, Soil) based on the last scan.
5.  **Multi-regional Support:** Spanish and Portuguese localization.
6.  **PDF Report Export:** Branded technical reports for academic evidence.

## 5. Directory Structure
```text
/pap_ai_system
├── core/                # System state and global parameters (system_state.py)
├── data/                # Chat memory (JSON) and Temp captures
├── datasets/            # Training source data
├── interface/           # CustomTkinter GUI files (app.py)
├── nlp/                 # Text processing and intent models
├── reasoning/           # Response generation logic (smart_response.py)
├── vision/              # PyTorch model and inference scripts
├── run_pap_ai.bat       # Entry point
└── AetherFlora_Specs.md # Perplexity documentation source
```
