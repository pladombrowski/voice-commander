#!/usr/bin/env python3
"""
Voice Commander - Alternative Model Download Script
Downloads speech recognition models from alternative sources.
"""

import os
import sys
import requests
import zipfile
import subprocess
from pathlib import Path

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

def download_with_wget(url, filename):
    """Download using wget."""
    try:
        result = subprocess.run(['wget', '-O', filename, url], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Downloaded: {filename}")
            return True
        else:
            print(f"❌ wget error: {result.stderr}")
            return False
    except FileNotFoundError:
        print("❌ wget not found")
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
    """Download alternative models."""
    print("🎤 Voice Commander - Alternative Model Downloader")
    print("=" * 50)
    
    # Create models directory
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    print("Procurando modelos alternativos...")
    
    # Try different sources
    alternative_sources = [
        {
            "name": "vosk-model-small-pt-br-0.3",
            "sources": [
                "https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-small-pt-br-0.3.zip",
                "https://alphacephei.com/vosk/models/vosk-model-small-pt-br-0.3.zip",
                "https://github.com/alphacep/vosk-api/raw/master/python/example/vosk-model-small-pt-br-0.3.zip"
            ],
            "description": "Pequeno modelo em português"
        },
        {
            "name": "vosk-model-small-en-us-0.15",
            "sources": [
                "https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-small-en-us-0.15.zip",
                "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
            ],
            "description": "Pequeno modelo em inglês"
        }
    ]
    
    for model in alternative_sources:
        print(f"\n📦 Tentando baixar {model['name']}...")
        
        zip_filename = f"{model['name']}.zip"
        zip_path = models_dir / zip_filename
        extract_dir = models_dir / model['name']
        
        # Skip if already exists
        if extract_dir.exists():
            print(f"⚠️  {model['name']} já existe. Pulando.")
            continue
        
        success = False
        for source_url in model['sources']:
            print(f"Tentando: {source_url}")
            
            # Try with requests first
            if download_file(source_url, zip_path):
                if extract_zip(zip_path, models_dir):
                    success = True
                    break
                else:
                    zip_path.unlink(missing_ok=True)
            
            # Try with wget
            if download_with_wget(source_url, zip_path):
                if extract_zip(zip_path, models_dir):
                    success = True
                    break
                else:
                    zip_path.unlink(missing_ok=True)
        
        if success:
            # Clean up zip file
            try:
                zip_path.unlink()
                print(f"🗑️  Removido arquivo ZIP: {zip_filename}")
            except:
                pass
        else:
            print(f"❌ Não foi possível baixar {model['name']} de nenhuma fonte")
    
    print("\n🔍 Verificando modelos disponíveis...")
    
    # List available models
    available_models = []
    for item in models_dir.iterdir():
        if item.is_dir() and not item.name.endswith('.zip'):
            # Check if it's a valid Vosk model
            if (item / "am").exists() or (item / "graph").exists():
                available_models.append(item.name)
                print(f"✅ {item.name}")
    
    if available_models:
        print(f"\n🎉 {len(available_models)} modelo(s) disponível(is)!")
        print("\nPara usar os modelos, configure no config.json:")
        for model in available_models:
            print(f'  "model_path": "models/{model}"')
    else:
        print("\n⚠️  Nenhum modelo foi baixado com sucesso.")
        print("\nAlternativas:")
        print("1. Baixe manualmente de: https://alphacephei.com/vosk/models")
        print("2. Use reconhecimento online (Google Speech API)")
        print("3. Use Whisper para reconhecimento offline")
    
    print("\n💡 Dica: Para reconhecimento online, configure:")
    print('  "recognition_mode": "online"')
    print('  "language": "pt-BR"')

if __name__ == "__main__":
    main()


