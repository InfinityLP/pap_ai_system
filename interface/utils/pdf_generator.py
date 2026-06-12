import os
import datetime
from fpdf import FPDF
from core.system_state import SYSTEM_STATE
from reasoning.smart_response import ask_llm
import matplotlib.pyplot as plt
from collections import Counter
import threading

def create_pie_chart(history_items, filepath):
    if not history_items:
        return False
    names = [item[0] for item in history_items]
    counts = Counter(names)
    
    labels = list(counts.keys())
    sizes = list(counts.values())
    
    # Custom colors matching AetherFlora UI
    colors = ['#00F5D4', '#8B5CF6', '#F15BB5', '#FEE440', '#00BBF9', '#9B5DE5']
    
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor('#080e12')
    ax.set_facecolor('#080e12')
    
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', 
                                      startangle=90, colors=colors)
    
    for text in texts:
        text.set_color('white')
        text.set_fontsize(9)
    for autotext in autotexts:
        autotext.set_color('black')
        autotext.set_weight('bold')
        autotext.set_fontsize(8)
        
    ax.axis('equal')
    lang = SYSTEM_STATE.get('language', 'PT')
    title = 'Distribución de Escaneos' if lang != 'PT' else 'Distribuição de Escaneamentos'
    plt.title(title, color='#00F5D4', pad=15, fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.savefig(filepath, facecolor=fig.get_facecolor(), edgecolor='none', dpi=150)
    plt.close()
    return True

class AetherPDF(FPDF):
    def header(self):
        self.set_fill_color(8, 14, 18)
        self.rect(0, 0, 210, 297, "F")
        self.set_fill_color(15, 23, 30)
        self.rect(0, 0, 210, 40, "F")

def generate_advanced_pdf(app_name, history_items, last_preds, export_mode, file_path):
    pdf = AetherPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    lang = SYSTEM_STATE.get("language", "PT")
    
    pdf.set_y(15)
    pdf.set_font("Arial", "B", 22)
    pdf.set_text_color(0, 245, 212)
    title_str = f"{app_name} - Analytics Pro"
    pdf.cell(0, 10, title_str.encode('latin-1', 'replace').decode('latin-1'), ln=True, align="C")
    
    # Project Summary
    pdf.set_y(30)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(200, 200, 200)
    desc = "Este documento es un reporte generado por AetherFlora AI. Contiene el registro de objetos analizados mediante visión artificial, detallando su nivel de confianza y distribución estadística para un análisis profundo." if lang != "PT" else "Este documento é um relatório gerado pela AetherFlora AI. Contém o registo de objetos analisados por visão artificial, detalhando nível de confiança e distribuição estatística."
    pdf.multi_cell(0, 5, desc.encode('latin-1', 'replace').decode('latin-1'), align="C")
    
    os.makedirs("data", exist_ok=True)
    
    if export_mode == "last" and last_preds:
        pdf.rect(15, 50, 180, 220, "F")
        pdf.set_y(60)
        pdf.set_font("Arial", "B", 16)
        pdf.set_text_color(245, 248, 248)
        title = "RESULTADOS DA ANALISE" if lang == "PT" else "RESULTADOS DEL ANALISIS"
        pdf.cell(0, 10, title.encode('latin-1', 'replace').decode('latin-1'), ln=True, align="C")
        
        main_obj = SYSTEM_STATE.get('last_image', 'Desconocido').upper()
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(139, 92, 246)
        pdf.cell(0, 10, f"Objeto Principal: {main_obj}".encode('latin-1', 'replace').decode('latin-1'), ln=True, align="C")
        
        img_path = "data/last_snap.png"
        y_offset = 90
        if os.path.exists(img_path):
            try:
                pdf.image(img_path, x=65, y=90, w=80)
                y_offset = 180
            except Exception:
                pass
                
        pdf.set_y(y_offset)
        pdf.set_font("Arial", size=12)
        pdf.set_text_color(245, 248, 248)
        for i, (name, score) in enumerate(last_preds[:3]):
            safe_name = name.encode('latin-1', 'replace').decode('latin-1')
            pdf.cell(0, 8, f"Top {i+1}: {safe_name} - {int(score*100)}%", ln=True, align="C")
            
        pdf.ln(5)
        pdf.ln(5)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(0, 245, 212)
        pdf.cell(0, 8, "Insight Técnico:", ln=True, align="C")
        
        insight_text = f"El sistema de visión artificial MobileNetV2 detectó '{main_obj.lower()}' con un nivel de confianza del {int(last_preds[0][1]*100)}%. Este es el resultado más preciso obtenido de las características extraídas de la imagen." if lang != "PT" else f"O sistema de visão artificial detectou '{main_obj.lower()}' com uma confiança de {int(last_preds[0][1]*100)}%. Este é o resultado mais provável."
        pdf.set_font("Arial", size=10)
        pdf.set_text_color(148, 163, 184)
        pdf.multi_cell(0, 5, insight_text.encode('latin-1', 'replace').decode('latin-1'), align="C")
            
    elif export_mode == "all" and history_items:
        chart_path = "data/chart.png"
        has_chart = create_pie_chart(history_items, chart_path)
        if has_chart:
            pdf.image(chart_path, x=25, y=55, w=160)
            
        pdf.set_y(170)
        pdf.set_font("Arial", "B", 14)
        pdf.set_text_color(0, 245, 212)
        title = "HISTORICO DETALHADO" if lang == "PT" else "HISTORIAL DETALLADO"
        pdf.cell(0, 10, title.encode('latin-1', 'replace').decode('latin-1'), ln=True, align="C")
        
        pdf.set_fill_color(22, 32, 42)
        pdf.set_text_color(200, 200, 200)
        pdf.set_font("Arial", size=10)
        
        for item in history_items[:10]:
            name_safe = item[0].encode('latin-1', 'replace').decode('latin-1')
            pdf.set_x(30)
            pdf.cell(30, 8, f"[{item[2]}]", border=1, fill=True, align="C")
            pdf.cell(80, 8, f" {name_safe}", border=1, fill=True, align="L")
            pdf.cell(40, 8, f"{item[1]}", border=1, fill=True, align="C")
            pdf.ln()
            
        pdf.ln(5)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(0, 245, 212)
        pdf.cell(0, 8, "Insight Analítico:" if lang != "PT" else "Análise de Sistema:", ln=True, align="C")
        
        # Hardcoded Smart Insight based on data
        top_item_name = history_items[0][0] if history_items else "Desconocido"
        top_item_count = sum([1 for h in history_items if h[0] == top_item_name])
        pct_top = (top_item_count / len(history_items)) * 100 if history_items else 0
        
        insight_text = f"Basado en {len(history_items)} escaneos registrados, el objeto predominante es '{top_item_name}' ({int(pct_top)}% de las capturas). Esto indica una alta frecuencia de interacción con esta categoría en la sesión actual, validando la estabilidad del modelo de visión artificial (MobileNetV2/EfficientNet) frente a este objetivo." if lang != "PT" else f"Com base em {len(history_items)} análises, o objeto predominante é '{top_item_name}' ({int(pct_top)}% das capturas). Isto indica uma alta frequência de interação com esta categoria, validando a estabilidade do modelo de IA (MobileNetV2) para este alvo."
        
        pdf.set_font("Arial", size=10)
        pdf.set_text_color(148, 163, 184)
        pdf.multi_cell(0, 5, insight_text.encode('latin-1', 'replace').decode('latin-1'), align="C")


    pdf.set_y(275)
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, f"Data: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True, align="C")
    
    pdf.output(file_path)
