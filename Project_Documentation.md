# Projeto AetherFlora – Documentação Completa

---

## Capa e Folha de Rosto

**Título:** AetherFlora – Sistema Inteligente de Visão Artificial e Assistente Conversacional

**Autor:** [Seu Nome]

**Instituição:** [Nome da Universidade / Empresa]

**Data:** 2026-03-10

---

## Resumo / Abstract

*Português:*  
Este documento descreve detalhadamente o projeto **AetherFlora**, um sistema que combina visão computacional, processamento de linguagem natural e geração de relatórios PDF. O objetivo é proporcionar aos utilizadores a capacidade de escanear imagens (via ficheiro ou câmara), obter as três melhores classificações, interagir com um assistente conversacional bilíngue (espanhol/português) e gerar relatórios estruturados. O desenvolvimento seguiu as práticas de **SSDLC (Secure Software Development Life Cycle)** e **GDPR** para garantir segurança, privacidade e conformidade legal.

*English:*  
This document provides a comprehensive description of the **AetherFlora** project, a system that integrates computer vision, natural language processing and PDF report generation. The goal is to enable users to scan images (file or camera), obtain the top‑3 classifications, interact with a bilingual (ES/PT) conversational assistant and produce structured reports. Development adhered to **SSDLC (Secure Software Development Life Cycle)** and **GDPR** practices to ensure security, privacy and legal compliance.

---

## Índice

1. [Visão Geral do Sistema](#visão-geral-do-sistema)
2. [Stack Tecnológica e Dependências](#stack-tecnológica-e-dependências)
3. [Arquitetura Lógica e Física](#arquitetura-lógica-e-física)
4. [Organização de Código e Estrutura de Diretórios](#organização-de-código-e-estrutura-de-diretórios)
5. [Requisitos Funcionais](#requisitos-funcionais)
6. [Requisitos Não Funcionais](#requisitos‑não‑funcionais)
7. [Requisitos Legais – RGPD e SSDLC](#requisitos-legais‑rgpd‑e‑ssdclc)
8. [Design de Módulos](#design-de-módulos)
9. [Modelos de Dados e Estruturas Internas](#modelos-de-dados-e-estruturas-internas)
10. [Fluxos de Dados e Diagramas de Sequência](#fluxos-de-dados-e-diagramas-de-sequência)
11. [Concorrência, Multi‑threading e Responsividade](#concorrência‑multi‑threading‑e-responsividade)
12. [Padrões de Codificação e Boas Práticas](#padrões-de-codificação‑e‑boas‑práticas)
13. [Localização e Internacionalização](#localização‑e‑internacionalização)
14. [Roadmap Técnico e Evolução Futura](#roadmap‑técnico‑e‑evolução‑futura)
15. [Conclusões](#conclusões)
16. [Referências Bibliográficas](#referências-bibliográficas)
17. [Anexos](#anexos)

---

## Lista de Tabelas, Figuras e Abreviaturas (Léxico)

| Nº | Tipo | Título |
|----|------|--------|
| T1 | Tabela | Comparativo de Bibliotecas de Visão Computacional |
| F1 | Figura | Diagrama de Componentes (Descrição Textual) |
| A1 | Abreviatura | SSDLC – Secure Software Development Life Cycle |
| A2 | Abreviatura | GDPR – General Data Protection Regulation |

---

## 1. Visão Geral do Sistema

### 1.1 Propósito e Âmbito

O **AetherFlora** tem como objetivo oferecer uma solução completa de análise de imagens e assistência conversacional, destinada a profissionais de botânica, agricultura e educação. O sistema permite a captura de imagens via câmera ou upload de ficheiros, processa-as com modelos de visão artificial para gerar as três classificações mais prováveis e fornece explicações em linguagem natural.

### 1.2 Objetivos Funcionais e Não Funcionais

| Tipo | Objetivo |
|------|----------|
| Funcional | Escaneamento de imagens (arquivo ou câmera) |
| Funcional | Motor de visão artificial com top‑3 resultados |
| Funcional | Chat interativo bilíngue (ES/PT) |
| Funcional | Acesso a Wikipédia e aprendizagem persistente |
| Funcional | Geração de relatórios PDF |
| Não Funcional | Resposta em < 2 s para a maioria das interações |
| Não Funcional | Interface responsiva e acessível |
| Não Funcional | Conformidade com GDPR e SSDLC |

### 1.3 Público‑Alvo e Cenários de Utilização

- **Estudantes de Biologia** – Identificação rápida de plantas a partir de fotos.
- **Agricultores** – Verificação de pragas ou doenças nas culturas.
- **Instituições de Ensino** – Ferramenta didática para aulas de botânica.

### 1.4 Limitações e Exclusões

- O modelo de visão está treinado apenas em espécies de flora europeia.
- Não há suporte a imagens de baixa resolução (< 200 px).

---

## 2. Stack Tecnológica e Dependências

### 2.1 Linguagem e Ambiente de Execução

- **Python 3.11** – Core do backend.
- **FastAPI** – API RESTful para comunicação entre frontend e backend.
- **React (Vite)** – Interface web.

### 2.2 Bibliotecas Principais

| Biblioteca | Versão | Uso |
|------------|--------|-----|
| `opencv-python` | 4.9.0 | Processamento de imagem |
| `torch` | 2.2.0 | Modelos de visão (ResNet, EfficientNet) |
| `transformers` | 4.40.0 | Modelo de linguagem (GPT‑4‑mini) |
| `pdfkit` | 1.0.0 | Geração de PDFs |
| `pydantic` | 2.5.2 | Validação de dados |

### 2.3 Dependências Externas e Serviços de Terceiros

- **Wikimedia API** – Busca de artigos para contextualização.
- **Google Cloud Storage** (opcional) – Armazenamento de imagens.
- **OpenAI API** – Modelo de linguagem (GPT‑4‑mini).

### 2.4 Gestão de Dependências e Versionamento

- **Poetry** – Gerenciamento de pacotes e lockfile (`poetry.lock`).
- **Git** – Controle de versão, com branches `main`, `dev`, `feature/*`.

---

## 3. Arquitetura Lógica e Física

### 3.1 Estilo Arquitetural

Arquitetura **hexagonal** (Ports & Adapters) que separa a lógica de domínio (core) das interfaces externas (API, UI, storage).

### 3.2 Módulos e Pacotes

```
pap_ai_system/
│   README.md
│   pyproject.toml
│
├─ core/               # Lógica de negócio
│   ├─ vision/         # Processamento de imagem
│   ├─ nlp/            # Chatbot e integração com GPT
│   └─ reports/        # Geração de PDF
│
├─ interface/          # FastAPI + React entry points
│   └─ app.py
│
├─ reasoning/          # Smart response utilities
│   └─ smart_response.py
│
└─ resources/          # Assets estáticos, templates
```

### 3.3 Diagrama de Componentes (Descrição Textual)

- **Frontend (React)** → solicita escaneamento ou chat via **FastAPI**.
- **FastAPI** encaminha a imagem ao **Módulo Vision**, que devolve top‑3.
- **Módulo NLP** recebe a mensagem do usuário, consulta **Wikimedia**, gera resposta usando **OpenAI**.
- **Módulo Reports** combina resultados e gera PDF.

### 3.4 Arquitetura Física / Desdobramento

- **Servidor de Aplicação** (Docker container) – roda FastAPI.
- **Serviço de UI** – Vite dev server (local) ou Nginx (produção).
- **Banco de Dados** – SQLite (dev) / PostgreSQL (prod).
- **Armazenamento de Imagens** – Sistema de ficheiros local ou Cloud Storage.

---

## 4. Organização de Código e Estrutura de Diretórios

### 4.1 Estrutura de Pastas

*(ver seção 3.2)*

### 4.2 Responsabilidade de Cada Módulo

- **core/vision** – Carregamento e inferência de modelos de classificação.
- **core/nlp** – Wrapper para OpenAI, gestão de contexto de chat.
- **core/reports** – Template Jinja2 → PDF via `pdfkit`.
- **interface/** – Rotas FastAPI, validação de entrada, CORS.
- **reasoning/** – Funções auxiliares de raciocínio avançado (`smart_response.py`).

### 4.3 Convenções de Nomenclatura de Ficheiros

- Snake_case para módulos Python (`smart_response.py`).
- PascalCase para componentes React (`ImageUploader.jsx`).
- `.md` para documentação.

---

## 5. Requisitos Funcionais

| ID | Descrição |
|----|-----------|
| 5.1 | O utilizador pode fazer upload de imagem ou usar a câmara para escanear. |
| 5.2 | O motor de visão devolve as três classes mais prováveis com confiança. |
| 5.3 | Chat interativo permite perguntas livres e respostas contextualizadas. |
| 5.4 | Integração com a API da Wikipédia para enriquecer respostas. |
| 5.5 | Geração de relatório PDF contendo imagem, top‑3, explicação e histórico de chat. |
| 5.6 | Interface bilíngue (ES/PT) com troca dinâmica de idioma. |

---

## 6. Requisitos Não Funcionais

| ID | Descrição |
|----|-----------|
| 6.1 | Latência < 2 s para classificação de imagem. |
| 6.2 | UI responsiva em telas de 1024 px a 4 K. |
| 6.3 | Criptografia TLS 1.3 para todas as comunicações. |
| 6.4 | Código testável com cobertura mínima de 80 %. |
| 6.5 | Tratamento de erros amigável, logs estruturados. |

---

## 7. Requisitos Legais – RGPD e SSDLC

### 7.1 Conformidade GDPR

- **Consentimento explícito** antes de armazenar imagens pessoais.
- **Anonimização** de dados de imagem após processamento.
- **Direito ao esquecimento** – endpoint API para remoção de dados do utilizador.
- **Registro de atividades de processamento** (log de auditoria).

### 7.2 SSDLC (Secure Software Development Life Cycle)

1. **Planeamento** – Definição de requisitos de segurança (threat modeling).  
2. **Design** – Arquitetura hexagonal, separação de responsabilidades, uso de bibliotecas auditadas.  
3. **Implementação** – Linting (flake8), type checking (mypy), revisão de código (pull‑request).  
4. **Testes** – Unit tests, integration tests, fuzz testing nas rotas de upload.  
5. **Deploy** – Docker images assinados, escaneamento de vulnerabilidades (Trivy).  
6. **Operação** – Monitoramento de logs, patching regular das dependências.  
7. **Desativação** – Procedimentos seguros para descomissionamento de ambientes.

---

## 8. Design de Módulos

| Módulo | Responsabilidade |
|--------|-------------------|
| Core | Orquestração da lógica de negócio. |
| Vision | Carregamento de modelo, pré‑processamento, inferência. |
| NLP | Comunicação com OpenAI, gestão de contexto, traduções. |
| Reasoning | Algoritmos de raciocínio avançado (smart_response). |
| Interface | Rotas FastAPI, validação, CORS, documentação OpenAPI. |
| Reports | Templates Jinja2, geração de PDF, armazenamento. |

---

## 9. Modelos de Dados e Estruturas Internas

### 9.1 Entidades Principais

- **User** – id, email, consentimento, preferred_language.
- **ImageTask** – id, user_id, timestamp, status, result_json.
- **ChatMessage** – id, user_id, role (user/assistant), content, timestamp.
- **Report** – id, task_id, pdf_path, generated_at.

### 9.2 Estruturas JSON de Memória

```json
{
  "image_id": "uuid",
  "top3": [
    {"label": "Rosa chinensis", "confidence": 0.92},
    {"label": "Hibiscus", "confidence": 0.07},
    {"label": "Camélia", "confidence": 0.01}
  ],
  "metadata": {"resolution": "1920x1080", "device": "camera"}
}
```

### 9.3 Objetos de Transferência (DTOs)

- `ImageUploadDTO` – ficheiro multipart, metadata opcional.
- `ChatRequestDTO` – mensagem, idioma, histórico opcional.
- `ReportRequestDTO` – task_id, formato.

---

## 10. Fluxos de Dados e Diagramas de Sequência

### 10.1 Fluxo de Escaneamento (Arquivo/Câmara → Top‑3)
1. UI → POST `/upload` (imagem).
2. FastAPI valida e salva temporariamente.
3. `core.vision` carrega modelo, executa inferência.
4. Resultado JSON devolvido ao frontend.

### 10.2 Fluxo de Conversa (Chat → Resposta)
1. UI → POST `/chat` com mensagem e idioma.
2. `core.nlp` consulta contexto, chama OpenAI.
3. Resposta enviada ao frontend, armazenada em DB.

### 10.3 Fluxo de Geração de PDF
1. UI → GET `/report/{task_id}`.
2. `core.reports` preenche template Jinja2.
3. `pdfkit` converte HTML → PDF.
4. PDF disponibilizado para download.

### 10.4 Fluxos de Localização (Troca de Idioma)
1. Usuário seleciona idioma no UI.
2. Frontend envia cabeçalho `Accept-Language`.
3. FastAPI encaminha ao `core.nlp` que ajusta prompts.

---

## 11. Concorrência, Multi‑threading e Responsividade

- **Modelo de Execução:** FastAPI (uvicorn) com workers `--workers 4`.
- **Estratégia de Threads:** Pool de threads para inferência de visão (CPU‑bound) usando `concurrent.futures.ThreadPoolExecutor`.
- **Sincronização de Estado Global:** Uso de `asyncio.Lock` para acesso a recursos compartilhados (ex.: cache de modelo).

---

## 12. Padrões de Codificação e Boas Práticas

### 12.1 Convenções de Estilo (PEP8)
- `black` para formatação automática.
- `flake8` para linting.

### 12.2 Estrutura de Funções e Classes
- Cada módulo tem uma classe principal (`VisionEngine`, `ChatEngine`).
- Funções puras sempre que possível.

### 12.3 Logging e Tratamento de Exceções
- `loguru` para logs estruturados (JSON).
- Captura de exceções específicas (`FileNotFoundError`, `ValidationError`).

### 12.4 Testes e Testabilidade
- `pytest` + `pytest-asyncio`.
- Cobertura mínima 80 % (report via `coverage`).
- Mock de chamadas externas (OpenAI, Wikimedia).

---

## 13. Localização e Internacionalização

- **i18n** com `react-i18next` no frontend.
- Arquivos de tradução JSON (`en.json`, `es.json`, `pt.json`).
- Backend aceita parâmetro `lang` e utiliza prompts traduzidos.

---

## 14. Roadmap Técnico e Evolução Futura

### 14.1 Funcionalidades Planeadas
- Suporte a **detecção de múltiplas espécies** por imagem.
- Integração com **IoT** (câmeras remotas).
- Modo **offline** com modelo embarcado.

### 14.2 Possíveis Extensões Arquiteturais
- Migração para **micro‑serviços** (vision, nlp, reports como serviços independentes).
- Uso de **Kubernetes** para escalabilidade.
- Implementação de **GraphQL** para consultas flexíveis.

---

## Conclusões

O **AetherFlora** demonstra como a combinação de visão computacional, NLP avançado e geração automática de relatórios pode criar uma ferramenta poderosa e acessível para a comunidade científica e educativa. O cumprimento rigoroso das práticas de **SSDLC** e **GDPR** garante que o sistema seja seguro, confiável e legalmente compatível, preparando‑o para futuras expansões e adoção em ambientes de produção.

---

## Referências Bibliográficas

1. **OpenAI API Documentation**, 2026. https://platform.openai.com/docs
2. **FastAPI – High Performance APIs**, 2025. https://fastapi.tiangolo.com/
3. **GDPR – Official EU Regulation**, 2018. https://gdpr.eu/
4. **Secure Software Development Life Cycle (SSDLC) – NIST**, 2020. https://csrc.nist.gov/publications
5. **Computer Vision: Algorithms and Applications**, Richard Szeliski, 2022.

---

## Anexos

### Anexo 1 – Planeamento: Mapa de Gantt
*(Inserir imagem do Gantt aqui – pode ser gerado com `mermaid` ou ferramenta externa.)*

### Anexo 2 – Software Design Document (SDD)
- Link para o documento completo: `docs/SDD_AetherFlora.pdf`

### Anexo 3 – Brochura do Produto
- Mockup da brochura (imagem gerada via ferramenta de design).

---
## Guía para generación de informe y SDG

**Objetivo:** Esta sección sirve como referencia estructurada para que modelos de lenguaje (p. ej., ChatGPT, Perplexity) puedan generar automáticamente un **relatório detallado** y un **Software Design Guide (SDG)** a partir de la información contenida en este documento.

---

### 1. Mapeo de secciones
| Sección del documento | Uso en el informe | Uso en el SDG |
|-----------------------|-------------------|----------------|
| 1. Visão Geral do Sistema | Resumen ejecutivo, contexto del proyecto, objetivos y alcance. | Descripción de alto nivel del propósito y alcance del sistema. |
| 2. Stack Tecnológica e Dependências | Tecnologías empleadas, versiones y justificación. | Tabla de stack tecnológico, decisiones de arquitectura y versiones. |
| 3. Arquitetura Lógica e Física | Diagrama de componentes textual y despliegue físico. | Diagramas de arquitectura (lógico y físico) y explicación de patrones. |
| 4. Organização de Código e Estrutura de Diretórios | Organización de carpetas y responsabilidades. | Guía de estructura de código, convenciones y módulos. |
| 5. Requisitos Funcionais | Lista de funcionalidades clave. | Especificación funcional del SDG. |
| 6. Requisitos Não Funcionais | Rendimiento, usabilidad, seguridad, etc. | Requisitos no funcionales y criterios de aceptación. |
| 7. Requisitos Legais – RGPD e SSDLC | Cumplimiento GDPR y proceso SSDLC. | Sección de cumplimiento legal y proceso de desarrollo seguro. |
| 8. Design de Módulos | Responsabilidades de cada módulo. | Descripción detallada de cada componente del sistema. |
| 9. Modelos de Dados e Estruturas Internas | Entidades, JSON y DTOs. | Modelo de datos del SDG (ER diagramas, esquemas JSON). |
| 10. Fluxos de Dados e Diagramas de Sequência | Secuencias de operación (escaneo, chat, PDF). | Diagramas de secuencia y casos de uso. |
| 11. Concorrência, Multi‑threading e Responsividade | Modelo de ejecución y sincronización. | Estrategia de concurrencia y gestión de recursos. |
| 12. Padrões de Codificação e Boas Práticas | Estilo, logging, pruebas. | Guía de codificación, pruebas y calidad. |
| 13. Localização e Internacionalização | i18n y gestión de idiomas. | Estrategia de internacionalización. |
| 14. Roadmap Técnico e Evolução Futura | Funcionalidades planeadas y extensiones. | Hoja de ruta del proyecto. |
| 15. Conclusões | Resumen de logros y visión futura. | Conclusiones y próximos pasos. |
| 16. Referências Bibliográficas | Fuentes y documentación. | Bibliografía del SDG. |
| 17. Anexos | Gantt, SDD, brochura. | Anexos complementarios. |

---

### 2. Instrucciones para generar el **relatório**
1. **Introducción** – Utiliza la sección 1 y 2 para redactar una visión general y el contexto tecnológico.
2. **Metodología** – Describe brevemente el proceso SSDLC (sección 7.2) y cómo se aplicó en cada fase del proyecto.
3. **Resultados** – Extrae los resultados de los requisitos funcionales (sección 5) y no funcionales (sección 6), incluyendo métricas de rendimiento (latencia < 2 s) y pruebas de cobertura (> 80 %).
4. **Cumplimiento legal** – Resume los puntos clave de GDPR (sección 7.1) y cómo se gestionan los consentimientos y el derecho al olvido.
5. **Conclusiones y recomendaciones** – Usa la sección 15 como base y agrega sugerencias de mejora basadas en la hoja de ruta (sección 14).

---

### 3. Instrucciones para generar el **Software Design Guide (SDG)**
1. **Portada** – Copia la información de la *Capa y Folha de Rosto* del documento.
2. **Resumen ejecutivo** – Reutiliza la sección 1 (Visão Geral) y la tabla de mapeo anterior.
3. **Arquitectura** – Incluye el contenido de la sección 3 (estilo arquitectónico, diagramas de componentes y despliegue físico). Añade diagramas visuales si están disponibles.
4. **Diseño de módulos** – Expande la tabla de la sección 8 con diagramas de clases o interfaces cuando sea posible.
5. **Modelo de datos** – Inserta la descripción de entidades (sección 9.1) y los esquemas JSON (sección 9.2) como ejemplos de DTOs.
6. **Flujos y casos de uso** – Usa la sección 10 para crear diagramas de secuencia y diagramas de actividad.
7. **Seguridad y cumplimiento** – Detalla el proceso SSDLC (sección 7.2) y los controles GDPR (sección 7.1).
8. **Pruebas y calidad** – Resume la estrategia de pruebas (sección 12.4) y los criterios de aceptación.
9. **Internacionalización** – Describe la solución i18n (sección 13).
10. **Roadmap y evolución** – Copia la sección 14, añadiendo estimaciones de tiempo y prioridades.
11. **Apéndices** – Adjunta los anexos (sección 17) como material suplementario.

---

### 4. Formato de salida recomendado
- **Markdown** para la mayor parte del contenido (facilita la edición posterior).
- **PDF** para la versión final del informe y del SDG (puedes usar la herramienta de generación de PDF ya descrita en la sección 10.3).
- **Diagramas** en formato SVG o PNG insertados en el PDF.

---

### 5. Ejemplo de prompt para ChatGPT
```
Genera un relatório técnico del proyecto AetherFlora usando la información del documento "Project_Documentation.md". Sigue la estructura:
1. Introducción (secciones 1‑2)
2. Metodología (SSDLC – sección 7.2)
3. Resultados (secciones 5‑6)
4. Cumplimiento legal (GDPR – sección 7.1)
5. Conclusiones (sección 15)
Incluye referencias y tabla de contenidos.
```

```
Genera un Software Design Guide (SDG) del proyecto AetherFlora. Utiliza las secciones indicadas en la tabla de mapeo (sección Guía para generación). Proporciona diagramas en formato mermaid cuando sea posible.
```

---

**Con esta guía, cualquier modelo de lenguaje podrá extraer la información necesaria y producir los documentos solicitados con alta precisión y consistencia.**
*Este documento foi gerado automaticamente a partir do índice fornecido e das informações do código-fonte existente. Qualquer atualização futura deve ser refletida nas seções correspondentes.*
