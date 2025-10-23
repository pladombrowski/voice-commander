# 🎤 Voice Commander

Um clone do Voice Attack para Linux e Windows, desenvolvido em Python. Permite configurar comandos de voz que executam ações no computador, como pressionar teclas, clicar no mouse, abrir aplicativos e executar comandos do shell.

> **📖 [English Version](README_EN.md) | 🇧🇷 Versão em Português (Padrão)**

## 🎯 Status do Projeto

✅ **100% FUNCIONAL** - Projeto completo e testado!

- ✅ Reconhecimento de voz offline (Vosk) e online (Google)
- ✅ Interface web moderna com seletor de aplicativos
- ✅ Comandos de teclado funcionando (xdotool)
- ✅ Comandos de aplicativo funcionando
- ✅ Sistema tray integrado
- ✅ Configuração dinâmica via web
- ✅ Cross-platform (Linux/Windows)

## ✨ Características

- **🎤 Reconhecimento de Voz**: Suporte para reconhecimento offline (Vosk) e online (Google)
- **🌍 Múltiplos Idiomas**: Português, Inglês, Espanhol, Francês, Alemão e mais
- **⚡ Ações Diversas**: Teclado, mouse, aplicativos e comandos shell
- **🖥️ Interface Web Moderna**: Interface responsiva com seletor de aplicativos
- **📱 Sistema Tray**: Ícone na bandeja do sistema com menu de contexto
- **🎧 Modos de Escuta**: Sempre ativo ou push-to-talk com hotkey
- **🔄 Cross-platform**: Funciona no Linux e Windows
- **🎯 Fuzzy Matching**: Reconhece comandos mesmo com pequenas variações
- **🔧 Seletor de Aplicativos**: Interface intuitiva para escolher aplicativos
- **⌨️ Controle de Teclado**: Suporte a xdotool e pynput
- **🚀 Aplicativos**: Lançamento de programas com interface amigável

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- Microfone configurado
- (Linux) Dependências do sistema:
  ```bash
  sudo apt-get install python3-tk portaudio19-dev xdotool
  ```

### Instalação das Dependências

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/voice-commander.git
cd voice-commander

# Instale as dependências
pip install -r requirements.txt
```

### Modelos de Reconhecimento (Opcional)

Para reconhecimento offline, você pode baixar modelos do Vosk:

#### Opção 1: Script Automático (Recomendado)
```bash
# Baixar modelos automaticamente
python3 download_models_alternative.py
```

#### Opção 2: Download Manual
```bash
# Criar diretório para modelos
mkdir models
cd models

# Baixar modelo em português (pequeno - ~50MB)
# Nota: Os links oficiais podem estar temporariamente indisponíveis
wget https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-small-pt-br-0.3.zip
unzip vosk-model-small-pt-br-0.3.zip

# Ou baixar modelo maior (mais preciso - ~1.8GB)
wget https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-pt-br-0.3.zip
unzip vosk-model-pt-br-0.3.zip
```

#### Opção 3: Usar Reconhecimento Online
Se não conseguir baixar os modelos offline, configure para usar reconhecimento online:
```json
{
  "recognition_mode": "online",
  "language": "pt-BR"
}
```

## 🎯 Como Usar

### Executar o Aplicativo

```bash
python run.py
```

### Configuração Inicial

1. **Interface Web**: Acesse `http://localhost:5000` no seu navegador
2. **Sistema Tray**: Clique no ícone do microfone na bandeja do sistema
3. **Configurações**:
   - Selecione o modo de reconhecimento (offline/online)
   - Escolha o idioma
   - Configure o modo de escuta (sempre ativo ou push-to-talk)
   - Ajuste o limiar de similaridade (0.1 a 1.0)

### Adicionar Comandos

1. Na interface web, clique em "Adicionar Comando"
2. Digite a frase que você quer usar (ex: "copiar")
3. Configure as ações:
   - **Teclado**: Pressionar teclas (ex: ctrl, c) ou digitar texto
   - **Mouse**: Clicar, mover ou rolar
   - **Aplicativo**: 
     - Selecione um aplicativo do dropdown (Terminal, Firefox, etc.)
     - Ou escolha "Caminho personalizado..." para aplicativos específicos
   - **Shell**: Executar comando (ex: ls -la)
4. Salve o comando

### 🎯 Comandos Pré-configurados

O projeto vem com comandos prontos para uso:

- **"copiar"** → Ctrl+C
- **"colar"** → Ctrl+V  
- **"abrir terminal"** → Abre terminal
- **"abrir navegador"** → Abre Firefox
- **"abrir editor"** → Abre editor de texto
- **"abrir explorador"** → Abre explorador de arquivos
- **"fechar aplicativo"** → Alt+F4
- **"minimizar janela"** → Alt+F9

### Exemplos de Comandos

```json
{
  "phrase": "copiar",
  "actions": [{"type": "keyboard", "keys": ["ctrl", "c"]}]
}

{
  "phrase": "abrir terminal",
  "actions": [{"type": "application", "name": "gnome-terminal"}]
}

{
  "phrase": "listar arquivos",
  "actions": [{"type": "shell", "command": "ls -la"}]
}

{
  "phrase": "clicar aqui",
  "actions": [{"type": "mouse", "click": "left"}]
}
```

## ⚙️ Configuração

### Arquivo de Configuração

O arquivo `config.json` contém todas as configurações:

```json
{
  "language": "pt-BR",
  "recognition_mode": "offline",
  "listening_mode": "always_on",
  "hotkey": "ctrl+shift+space",
  "similarity_threshold": 0.8,
  "commands": [...]
}
```

### Variáveis de Ambiente

- `VOICE_COMMANDER_CONFIG`: Caminho para arquivo de configuração personalizado
- `VOICE_COMMANDER_LOG_LEVEL`: Nível de log (DEBUG, INFO, WARNING, ERROR)

## 🔧 Desenvolvimento

### Estrutura do Projeto

```
voice-commander/
├── src/
│   ├── main.py                 # Aplicação principal
│   ├── config_manager.py       # Gerenciador de configuração
│   ├── command_processor.py    # Processador de comandos
│   ├── listening_manager.py    # Gerenciador de modos de escuta
│   ├── system_tray.py         # Integração com sistema tray
│   ├── speech_recognition/    # Módulos de reconhecimento
│   ├── actions/               # Executores de ações
│   └── web_interface/         # Interface web
├── config.json               # Configuração padrão
├── requirements.txt          # Dependências Python
└── run.py                   # Script de execução
```

### Executar em Modo de Desenvolvimento

```bash
# Instalar dependências de desenvolvimento
pip install -r requirements.txt

# Executar com logs detalhados
VOICE_COMMANDER_LOG_LEVEL=DEBUG python run.py
```

## 🐛 Solução de Problemas

### Problemas Comuns

1. **Erro de áudio**: Verifique se o microfone está funcionando e configurado
2. **Reconhecimento offline não funciona**: Baixe e configure um modelo Vosk
3. **Comandos de teclado não funcionam**: 
   - Instale xdotool: `sudo apt install xdotool`
   - O aplicativo usa xdotool como fallback para controle de teclado
4. **Comandos de aplicativo não funcionam**: 
   - Verifique se o tipo de ação está como "application" (não "aplicativo")
   - Use a interface web para corrigir automaticamente
5. **Sistema tray não aparece**: Instale `pystray` e `Pillow`

### Logs

Os logs são exibidos no console em tempo real. Para logs detalhados:
```bash
VOICE_COMMANDER_LOG_LEVEL=DEBUG python run.py
```

### Permissões

- **Linux**: O aplicativo funciona sem sudo usando xdotool
- **Windows**: Execute como administrador se necessário para controle de teclado/mouse

### Interface Web

- **Acesse**: `http://localhost:5000`
- **Seletor de Aplicativos**: Use o dropdown para escolher aplicativos comuns
- **Caminho Personalizado**: Para aplicativos não listados

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

- [Vosk](https://alphacephei.com/vosk/) - Reconhecimento de voz offline
- [Google Speech Recognition](https://cloud.google.com/speech-to-text) - Reconhecimento de voz online
- [pynput](https://github.com/moses-palmer/pynput) - Controle de teclado e mouse
- [Flask](https://flask.palletsprojects.com/) - Framework web
- [pystray](https://github.com/moses-palmer/pystray) - Integração com sistema tray

## 📞 Suporte

Se você encontrar problemas ou tiver sugestões:

1. Verifique a seção de [Solução de Problemas](#-solução-de-problemas)
2. Procure por [Issues existentes](https://github.com/seu-usuario/voice-commander/issues)
3. Crie uma nova issue com detalhes do problema

---

**Desenvolvido com ❤️ para a comunidade open source**