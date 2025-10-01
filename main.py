import fitz 
from fastapi import FastAPI, UploadFile, File, HTTPException
from typing import Optional, Dict, Any
import os
import shutil

# Cria a instância da aplicação FastAPI
app = FastAPI(
    title="Processador de Artefatos",
    description="API para fazer upload e processar PDFs, vídeos e legendas.",
    version="1.0.0"
)

# --- Lógica de Processamento ---

def process_pdf(file: UploadFile) -> str:
    """
    Lê o conteúdo de um arquivo PDF em memória e extrai todo o texto.
    """
    try:
        # Lê o arquivo em bytes, pois o PyMuPDF trabalha com isso
        pdf_bytes = file.file.read()
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        full_text = ""
        for page in document:
            full_text += page.get_text("text")
        
        document.close()
        return full_text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao processar PDF: {e}")

def process_subtitle(file: UploadFile) -> str:
    """
    Lê o conteúdo de um arquivo de legenda.
    Para este exemplo, vamos apenas retornar o conteúdo como texto.
    """
    try:
        subtitle_bytes = file.file.read()
        # Decodifica os bytes para uma string (assumindo UTF-8)
        return subtitle_bytes.decode('utf-8')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao processar legenda: {e}")

@app.post("/processar/", response_model=Dict[str, Any])
async def processar_artefatos(
    pdf_file: Optional[UploadFile] = File(None, description="Arquivo PDF a ser processado."),
    video_file: Optional[UploadFile] = File(None, description="Arquivo de vídeo."),
    subtitle_file: Optional[UploadFile] = File(None, description="Arquivo de legenda (.srt, .vtt, etc.).")
):
    """
    Recebe arquivos (PDF, vídeo, legenda), processa-os e retorna um JSON com os dados extraídos.
    """
    # Validação inicial: Pelo menos um arquivo deve ser enviado.
    if not pdf_file and not (video_file and subtitle_file):
        raise HTTPException(
            status_code=400, 
            detail="Você deve enviar um PDF ou um conjunto de vídeo + legenda."
        )

    # Dicionário que irá compor nosso JSON final
    resultado_final = {
        "metadata": {},
        "conteudo_extraido": {}
    }

    # Processa o PDF se ele foi enviado
    if pdf_file:
        print(f"Processando PDF: {pdf_file.filename}")
        resultado_final["metadata"]["pdf"] = {
            "nome_arquivo": pdf_file.filename,
            "tipo_conteudo": pdf_file.content_type
        }
        texto_pdf = process_pdf(pdf_file)
        resultado_final["conteudo_extraido"]["texto_pdf"] = texto_pdf

    # Processa o vídeo e legenda se foram enviados
    if video_file:
        print(f"Processando Vídeo: {video_file.filename}")
        resultado_final["metadata"]["video"] = {
            "nome_arquivo": video_file.filename,
            "tipo_conteudo": video_file.content_type
        }
        
    if subtitle_file:
        print(f"Processando Legenda: {subtitle_file.filename}")
        resultado_final["metadata"]["legenda"] = {
            "nome_arquivo": subtitle_file.filename,
            "tipo_conteudo": subtitle_file.content_type
        }
        texto_legenda = process_subtitle(subtitle_file)
        resultado_final["conteudo_extraido"]["texto_legenda"] = texto_legenda

    return resultado_final

@app.get("/")
def read_root():
    return {"message": "Bem-vindo à API de Processamento de Artefatos! Acesse /docs para testar."}