# 🚀 Voice Commander - Quick Start Guide

## Problema com Modelos Vosk

Os links oficiais dos modelos Vosk estão temporariamente indisponíveis (erro 404). Aqui estão as soluções:

## ✅ Soluções Disponíveis

### 1. Usar Reconhecimento Online (Recomendado para começar)

Configure o `config.json` para usar reconhecimento online:

```json
{
  "recognition_mode": "online",
  "language": "pt-BR"
}
```

**Vantagens:**
- ✅ Funciona imediatamente
- ✅ Mais preciso
- ✅ Suporte a múltiplos idiomas
- ❌ Requer internet

### 2. Baixar Modelo em Inglês (Disponível)

O modelo em inglês está funcionando:

```bash
# O script já baixou automaticamente
ls models/
# Deve mostrar: vosk-model-small-en-us-0.15

# Configure no config.json:
{
  "recognition_mode": "offline",
  "language": "en-US",
  "model_path": "models/vosk-model-small-en-us-0.15"
}
```

### 3. Baixar Modelo em Português (Manual)

Se você quiser o modelo em português, tente estes links alternativos:

```bash
# Criar diretório
mkdir -p models

# Tentar links alternativos
cd models

# Opção 1: GitHub releases
wget https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-small-pt-br-0.3.zip

# Opção 2: Mirror alternativo
wget https://alphacephei.com/vosk/models/vosk-model-small-pt-br-0.3.zip

# Se funcionar, extrair:
unzip vosk-model-small-pt-br-0.3.zip
```

## 🎯 Como Executar

1. **Instalar dependências:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Executar o aplicativo:**
   ```bash
   python3 run.py
   ```

3. **Acessar interface web:**
   - Abra `http://localhost:5000`
   - Configure comandos de voz
   - Teste o reconhecimento

## 🔧 Configuração Rápida

### Para Reconhecimento Online (Recomendado)
```json
{
  "recognition_mode": "online",
  "language": "pt-BR",
  "listening_mode": "always_on"
}
```

### Para Reconhecimento Offline (Inglês)
```json
{
  "recognition_mode": "offline",
  "language": "en-US",
  "model_path": "models/vosk-model-small-en-us-0.15",
  "listening_mode": "always_on"
}
```

## 🎤 Exemplos de Comandos

```json
{
  "phrase": "copy text",
  "actions": [{"type": "keyboard", "keys": ["ctrl", "c"]}]
},
{
  "phrase": "paste text", 
  "actions": [{"type": "keyboard", "keys": ["ctrl", "v"]}]
},
{
  "phrase": "open terminal",
  "actions": [{"type": "application", "path": "gnome-terminal"}]
}
```

## 🆘 Solução de Problemas

### Erro: "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### Erro: "PortAudio library not found"
```bash
# Ubuntu/Debian
sudo apt-get install portaudio19-dev

# Fedora
sudo dnf install portaudio-devel

# Arch
sudo pacman -S portaudio
```

### Reconhecimento não funciona
1. Verifique se o microfone está funcionando
2. Teste com reconhecimento online primeiro
3. Ajuste o limiar de similaridade (0.7-0.9)

## 📞 Suporte

Se ainda tiver problemas:
1. Execute `python3 test_setup.py` para diagnosticar
2. Verifique os logs em `voice_commander.log`
3. Use reconhecimento online como fallback


