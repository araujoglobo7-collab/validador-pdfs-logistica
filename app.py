import streamlit as st
import fitz  # PyMuPDF
import base64
from openai import OpenAI
import io

# Configuração de Layout Industrial
st.set_page_config(page_title="RNEST Bulk Extractor", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stCodeBlock { border: 2px solid #4CAF50 !important; }
    h1, h3 { color: #4CAF50 !important; }
    </style>
    """, unsafe_allow_html=True)

def extrair_zoom(pdf_file):
    doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
    page = doc.load_page(0)
    pix = page.get_pixmap(matrix=fitz.Matrix(4, 4)) 
    return pix.tobytes("jpeg")

def extrair_texto_ia(api_key, img_bytes):
    client = OpenAI(api_key=api_key)
    base64_img = base64.b64encode(img_bytes).decode('utf-8')
    prompt = """
    DIGITE TODOS OS CAMPOS (RÓTULO + VALOR) EM UMA ÚNICA LINHA.
    Padrão: 1 X TODOS 2 [valor]  2 X TODOS 1 [valor]  TODOS X TERRA [valor]  TEMP. AMBIENTE [valor]  UMIDADE [valor]  TENSÃO [valor]  MEGÔMETRO [modelo] [patrimônio] [validade]  TERMO HIGRÔMETRO [modelo] [patrimônio] [validade]  ALICATE [modelo] [patrimônio] [validade]
    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}", "detail": "high"}}
        ]}]
    )
    return response.choices[0].message.content

def main():
    st.title("⚡ RNEST Industrial - Processamento em Lote")
    
    # SENHA DA OPENAI (Na hora, via Sidebar)
    api_key = st.sidebar.text_input("Insira sua OpenAI API Key", type="password")
    st.sidebar.info("A chave não é armazenada. Ela é usada apenas durante esta sessão.")
    
    uploaded_files = st.file_uploader("Arraste todos os PDFs aqui", type=['pdf'], accept_multiple_files=True)

    if uploaded_files:
        if st.button("🚀 PROCESSAR TODOS OS ARQUIVOS AGORA"):
            if not api_key:
                st.error("Por favor, insira a API Key na barra lateral!")
            else:
                progresso = st.progress(0)
                resultado_final = ""
                
                for i, f in enumerate(uploaded_files):
                    with st.spinner(f"Processando {f.name}..."):
                        img = extrair_zoom(f)
                        linha = extrair_texto_ia(api_key, img)
                        resultado_final += f"{f.name}\t{linha}\n"
                    progresso.progress((i + 1) / len(uploaded_files))
                
                st.success("✅ Todos os arquivos foram processados!")
                st.subheader("📋 Resultado Consolidado (Copie tudo abaixo):")
                st.code(resultado_final, language="plaintext")
                
                # Botão para baixar como arquivo TXT
                st.download_button("📥 Baixar Relatório Completo (.txt)", resultado_final, file_name="extracao_rnest.txt")

if __name__ == "__main__":
    main()