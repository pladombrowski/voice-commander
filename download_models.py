#!/usr/bin/env python3
"""
Voice Commander - Model Download Script
Downloads Vosk models for offline speech recognition.
"""

import os
import sys
import requests
import zipfile
from pathlib import Path
from urllib.parse import urlparse

def download_file(url, filename, chunk_size=8192):
    """Download a file with progress bar."""
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"\rDownloading: {percent:.1f}%", end='', flush=True)
        
        print(f"\n✅ Downloaded: {filename}")
        return True
        
    except Exception as e:
        print(f"\n❌ Error downloading {filename}: {e}")
        return False

def extract_zip(zip_path, extract_to):
    """Extract zip file."""
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✅ Extracted: {zip_path}")
        return True
    except Exception as e:
        print(f"❌ Error extracting {zip_path}: {e}")
        return False

def main():
    """Download Vosk models."""
    print("🎤 Voice Commander - Model Downloader")
    print("=" * 40)
    
    # Create models directory
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    # Model options
    models = [
        {
            "name": "vosk-model-small-pt-br-0.3",
            "url": "https://alphacephei.com/vosk/models/vosk-model-small-pt-br-0.3.zip",
            "size": "~50MB",
            "description": "Pequeno modelo em português (rápido, menos preciso)"
        },
        {
            "name": "vosk-model-pt-br-0.3", 
            "url": "https://alphacephei.com/vosk/models/vosk-model-pt-br-0.3.zip",
            "size": "~1.8GB",
            "description": "Modelo completo em português (lento, mais preciso)"
        },
        {
            "name": "vosk-model-small-en-us-0.15",
            "url": "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
            "size": "~40MB", 
            "description": "Pequeno modelo em inglês (rápido, menos preciso)"
        }
    ]
    
    print("Modelos disponíveis:")
    for i, model in enumerate(models, 1):
        print(f"{i}. {model['name']} ({model['size']}) - {model['description']}")
    
    print("\nEscolha uma opção:")
    print("1. Baixar modelo pequeno em português (recomendado para teste)")
    print("2. Baixar modelo completo em português (recomendado para produção)")
    print("3. Baixar modelo pequeno em inglês")
    print("4. Baixar todos os modelos")
    print("0. Sair")
    
    try:
        choice = input("\nDigite sua escolha (0-4): ").strip()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada.")
        return
    
    if choice == "0":
        print("Saindo...")
        return
    elif choice == "4":
        selected_models = models
    elif choice in ["1", "2", "3"]:
        selected_models = [models[int(choice) - 1]]
    else:
        print("Opção inválida!")
        return
    
    print(f"\nBaixando {len(selected_models)} modelo(s)...")
    
    for model in selected_models:
        print(f"\n📦 Baixando {model['name']}...")
        
        # Download file
        zip_filename = f"{model['name']}.zip"
        zip_path = models_dir / zip_filename
        
        if zip_path.exists():
            print(f"⚠️  Arquivo {zip_filename} já existe. Pulando download.")
        else:
            if not download_file(model['url'], zip_path):
                print(f"❌ Falha ao baixar {model['name']}")
                continue
        
        # Extract file
        extract_dir = models_dir / model['name']
        if extract_dir.exists():
            print(f"⚠️  Diretório {model['name']} já existe. Pulando extração.")
        else:
            if not extract_zip(zip_path, models_dir):
                print(f"❌ Falha ao extrair {model['name']}")
                continue
        
        # Clean up zip file
        try:
            zip_path.unlink()
            print(f"🗑️  Removido arquivo ZIP: {zip_filename}")
        except:
            pass
    
    print("\n🎉 Download concluído!")
    print(f"\nModelos salvos em: {models_dir.absolute()}")
    print("\nPara usar os modelos, configure o caminho no config.json:")
    print('"model_path": "models/vosk-model-small-pt-br-0.3"')

if __name__ == "__main__":
    main()


