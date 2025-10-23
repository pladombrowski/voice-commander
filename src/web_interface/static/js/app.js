// Voice Commander Web Interface JavaScript

class VoiceCommanderApp {
    constructor() {
        this.config = {};
        this.commands = [];
        this.currentCommandIndex = -1;
        this.isListening = false;
        
        this.init();
    }
    
    async init() {
        this.setupEventListeners();
        await this.loadConfig();
        await this.loadCommands();
        this.updateUI();
    }
    
    setupEventListeners() {
        // Configuration
        document.getElementById('save-config').addEventListener('click', () => this.saveConfig());
        document.getElementById('recognition-mode').addEventListener('change', () => this.updateConfig());
        document.getElementById('listening-mode-select').addEventListener('change', () => this.updateConfig());
        document.getElementById('language-select').addEventListener('change', () => this.updateConfig());
        document.getElementById('similarity-threshold').addEventListener('input', (e) => {
            document.getElementById('similarity-value').textContent = e.target.value;
            this.updateConfig();
        });
        
        // Commands
        document.getElementById('add-command').addEventListener('click', () => this.showCommandModal());
        document.getElementById('search-commands').addEventListener('input', (e) => this.searchCommands(e.target.value));
        
        // Status
        document.getElementById('toggle-listening').addEventListener('click', () => this.toggleListening());
        document.getElementById('test-recognition').addEventListener('click', () => this.testRecognition());
        
        // Modal
        document.getElementById('save-command').addEventListener('click', () => this.saveCommand());
        document.getElementById('cancel-command').addEventListener('click', () => this.hideCommandModal());
        document.getElementById('add-action').addEventListener('click', () => this.addAction());
        document.querySelector('.close').addEventListener('click', () => this.hideCommandModal());
        
        // Close modal when clicking outside
        window.addEventListener('click', (e) => {
            const modal = document.getElementById('command-modal');
            if (e.target === modal) {
                this.hideCommandModal();
            }
        });
    }
    
    async loadConfig() {
        try {
            const response = await fetch('/api/config');
            const data = await response.json();
            
            if (data.success) {
                this.config = data.config;
                this.updateConfigUI();
            } else {
                this.showError('Erro ao carregar configurações: ' + data.error);
            }
        } catch (error) {
            this.showError('Erro de conexão: ' + error.message);
        }
    }
    
    async loadCommands() {
        try {
            const response = await fetch('/api/commands');
            const data = await response.json();
            
            if (data.success) {
                this.commands = data.commands;
                this.renderCommands();
            } else {
                this.showError('Erro ao carregar comandos: ' + data.error);
            }
        } catch (error) {
            this.showError('Erro de conexão: ' + error.message);
        }
    }
    
    updateConfigUI() {
        document.getElementById('recognition-mode').value = this.config.recognition_mode || 'offline';
        document.getElementById('listening-mode-select').value = this.config.listening_mode || 'always_on';
        document.getElementById('language-select').value = this.config.language || 'pt-BR';
        document.getElementById('similarity-threshold').value = this.config.similarity_threshold || 0.8;
        document.getElementById('similarity-value').textContent = this.config.similarity_threshold || 0.8;
        
        // Update status display
        document.getElementById('recognition-status').textContent = this.isListening ? 'Conectado' : 'Desconectado';
        document.getElementById('listening-mode').textContent = this.config.listening_mode === 'always_on' ? 'Sempre Ativo' : 'Push-to-Talk';
        document.getElementById('language').textContent = this.config.language || 'pt-BR';
    }
    
    async saveConfig() {
        try {
            const configData = {
                recognition_mode: document.getElementById('recognition-mode').value,
                listening_mode: document.getElementById('listening-mode-select').value,
                language: document.getElementById('language-select').value,
                similarity_threshold: parseFloat(document.getElementById('similarity-threshold').value)
            };
            
            const response = await fetch('/api/config', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(configData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('Configurações salvas com sucesso!');
                await this.loadConfig();
            } else {
                this.showError('Erro ao salvar configurações: ' + data.error);
            }
        } catch (error) {
            this.showError('Erro de conexão: ' + error.message);
        }
    }
    
    updateConfig() {
        // Auto-save configuration changes
        this.saveConfig();
    }
    
    renderCommands() {
        const container = document.getElementById('commands-list');
        container.innerHTML = '';
        
        if (this.commands.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: #718096; padding: 20px;">Nenhum comando configurado</p>';
            return;
        }
        
        this.commands.forEach((command, index) => {
            const commandElement = this.createCommandElement(command, index);
            container.appendChild(commandElement);
        });
    }
    
    createCommandElement(command, index) {
        const div = document.createElement('div');
        div.className = 'command-item';
        div.innerHTML = `
            <div class="command-header">
                <span class="command-phrase">"${command.phrase}"</span>
                <div class="command-actions">
                    <button class="btn btn-secondary btn-small" onclick="app.editCommand(${index})">Editar</button>
                    <button class="btn btn-danger btn-small" onclick="app.deleteCommand(${index})">Excluir</button>
                </div>
            </div>
            <div class="actions-preview">
                ${command.actions.map(action => `<span class="action-tag">${action.type}</span>`).join('')}
            </div>
        `;
        return div;
    }
    
    showCommandModal(commandIndex = -1) {
        this.currentCommandIndex = commandIndex;
        const modal = document.getElementById('command-modal');
        const title = document.getElementById('modal-title');
        const phraseInput = document.getElementById('command-phrase');
        const actionsContainer = document.getElementById('actions-container');
        
        if (commandIndex >= 0) {
            // Edit mode
            title.textContent = 'Editar Comando';
            const command = this.commands[commandIndex];
            phraseInput.value = command.phrase;
            actionsContainer.innerHTML = '';
            command.actions.forEach(action => this.addActionElement(action));
        } else {
            // Add mode
            title.textContent = 'Adicionar Comando';
            phraseInput.value = '';
            actionsContainer.innerHTML = '';
            this.addAction(); // Add one default action
        }
        
        modal.style.display = 'block';
    }
    
    hideCommandModal() {
        document.getElementById('command-modal').style.display = 'none';
        this.currentCommandIndex = -1;
    }
    
    addAction(actionType = 'keyboard') {
        const container = document.getElementById('actions-container');
        const template = document.getElementById(`${actionType}-action-template`);
        const clone = template.content.cloneNode(true);
        
        // Setup remove button
        const removeBtn = clone.querySelector('.remove-action');
        removeBtn.addEventListener('click', () => {
            container.removeChild(removeBtn.closest('.action-item'));
        });
        
        // Setup keyboard type change
        if (actionType === 'keyboard') {
            const typeSelect = clone.querySelector('.keyboard-type');
            const keysInput = clone.querySelector('.keys-input');
            const textInput = clone.querySelector('.text-input');
            
            typeSelect.addEventListener('change', (e) => {
                if (e.target.value === 'keys') {
                    keysInput.style.display = 'block';
                    textInput.style.display = 'none';
                } else {
                    keysInput.style.display = 'none';
                    textInput.style.display = 'block';
                }
            });
        }
        
        container.appendChild(clone);
    }
    
    addActionElement(action) {
        const actionType = action.type;
        const container = document.getElementById('actions-container');
        const template = document.getElementById(`${actionType}-action-template`);
        const clone = template.content.cloneNode(true);
        
        // Setup remove button
        const removeBtn = clone.querySelector('.remove-action');
        removeBtn.addEventListener('click', () => {
            container.removeChild(removeBtn.closest('.action-item'));
        });
        
        // Populate with existing data
        if (actionType === 'keyboard') {
            const typeSelect = clone.querySelector('.keyboard-type');
            const keysInput = clone.querySelector('.keys-input');
            const textInput = clone.querySelector('.text-input');
            const keysValue = clone.querySelector('.keys-value');
            const textValue = clone.querySelector('.text-value');
            
            if (action.keys) {
                typeSelect.value = 'keys';
                keysValue.value = action.keys.join(', ');
                keysInput.style.display = 'block';
                textInput.style.display = 'none';
            } else if (action.text) {
                typeSelect.value = 'text';
                textValue.value = action.text;
                keysInput.style.display = 'none';
                textInput.style.display = 'block';
            }
            
            typeSelect.addEventListener('change', (e) => {
                if (e.target.value === 'keys') {
                    keysInput.style.display = 'block';
                    textInput.style.display = 'none';
                } else {
                    keysInput.style.display = 'none';
                    textInput.style.display = 'block';
                }
            });
        } else if (actionType === 'mouse') {
            const actionTypeSelect = clone.querySelector('.mouse-action-type');
            const buttonSelect = clone.querySelector('.mouse-button');
            
            if (action.click) {
                actionTypeSelect.value = 'click';
                buttonSelect.value = action.click;
            }
        } else if (actionType === 'application') {
            const appSelect = clone.querySelector('.app-select');
            const pathInput = clone.querySelector('.app-path');
            const customContainer = clone.querySelector('.custom-path-container');
            
            if (action.name) {
                // Check if it's a predefined app
                const predefinedApps = ['gnome-terminal', 'firefox', 'gedit', 'nautilus', 'code', 'kate', 'libreoffice', 'gimp', 'vlc'];
                if (predefinedApps.includes(action.name)) {
                    appSelect.value = action.name;
                    customContainer.style.display = 'none';
                } else {
                    appSelect.value = 'custom';
                    customContainer.style.display = 'block';
                    pathInput.value = action.name;
                }
            }
        } else if (actionType === 'shell') {
            const commandInput = clone.querySelector('.shell-command');
            commandInput.value = action.command || '';
        }
        
        container.appendChild(clone);
    }
    
    async saveCommand() {
        const phrase = document.getElementById('command-phrase').value.trim();
        if (!phrase) {
            this.showError('Por favor, insira uma frase para o comando');
            return;
        }
        
        const actions = this.collectActions();
        if (actions.length === 0) {
            this.showError('Por favor, adicione pelo menos uma ação');
            return;
        }
        
        try {
            let response;
            if (this.currentCommandIndex >= 0) {
                // Update existing command
                response = await fetch(`/api/commands/${this.currentCommandIndex}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ phrase, actions })
                });
            } else {
                // Add new command
                response = await fetch('/api/commands', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ phrase, actions })
                });
            }
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('Comando salvo com sucesso!');
                this.hideCommandModal();
                await this.loadCommands();
            } else {
                this.showError('Erro ao salvar comando: ' + data.error);
            }
        } catch (error) {
            this.showError('Erro de conexão: ' + error.message);
        }
    }
    
    collectActions() {
        const actions = [];
        const actionItems = document.querySelectorAll('#actions-container .action-item');
        
        actionItems.forEach(item => {
            const actionType = item.querySelector('.action-type').textContent.toLowerCase();
            let action = { type: actionType };
            
            if (actionType === 'keyboard') {
                const typeSelect = item.querySelector('.keyboard-type');
                if (typeSelect.value === 'keys') {
                    const keysValue = item.querySelector('.keys-value').value;
                    action.keys = keysValue.split(',').map(k => k.trim());
                } else {
                    action.text = item.querySelector('.text-value').value;
                }
            } else if (actionType === 'mouse') {
                const actionTypeSelect = item.querySelector('.mouse-action-type');
                if (actionTypeSelect.value === 'click') {
                    action.click = item.querySelector('.mouse-button').value;
                }
            } else if (actionType === 'application') {
                const appSelect = item.querySelector('.app-select');
                const pathInput = item.querySelector('.app-path');
                
                if (appSelect && appSelect.value && appSelect.value !== 'custom') {
                    action.name = appSelect.value;
                } else if (pathInput && pathInput.value) {
                    action.name = pathInput.value;
                }
            } else if (actionType === 'shell') {
                action.command = item.querySelector('.shell-command').value;
            }
            
            actions.push(action);
        });
        
        return actions;
    }
    
    async deleteCommand(index) {
        if (!confirm('Tem certeza que deseja excluir este comando?')) {
            return;
        }
        
        try {
            const response = await fetch(`/api/commands/${index}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();
            
            if (data.success) {
                this.showSuccess('Comando excluído com sucesso!');
                await this.loadCommands();
            } else {
                this.showError('Erro ao excluir comando: ' + data.error);
            }
        } catch (error) {
            this.showError('Erro de conexão: ' + error.message);
        }
    }
    
    editCommand(index) {
        this.showCommandModal(index);
    }
    
    searchCommands(query) {
        const commandItems = document.querySelectorAll('.command-item');
        
        commandItems.forEach(item => {
            const phrase = item.querySelector('.command-phrase').textContent.toLowerCase();
            const matches = phrase.includes(query.toLowerCase());
            item.style.display = matches ? 'block' : 'none';
        });
    }
    
    async toggleListening() {
        // This would be implemented to communicate with the main application
        this.isListening = !this.isListening;
        const button = document.getElementById('toggle-listening');
        const status = document.getElementById('recognition-status');
        
        if (this.isListening) {
            button.textContent = 'Parar Escuta';
            button.className = 'btn btn-danger';
            status.textContent = 'Conectado';
            status.className = 'status-value listening';
        } else {
            button.textContent = 'Iniciar Escuta';
            button.className = 'btn btn-primary';
            status.textContent = 'Desconectado';
            status.className = 'status-value stopped';
        }
    }
    
    async testRecognition() {
        // This would be implemented to test speech recognition
        this.showInfo('Teste de reconhecimento iniciado. Fale algo...');
    }
    
    updateUI() {
        this.updateConfigUI();
        this.renderCommands();
    }
    
    showSuccess(message) {
        this.showNotification(message, 'success');
    }
    
    showError(message) {
        this.showNotification(message, 'error');
    }
    
    showInfo(message) {
        this.showNotification(message, 'info');
    }
    
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 6px;
            color: white;
            font-weight: 500;
            z-index: 10000;
            animation: slideIn 0.3s ease-out;
        `;
        
        // Set background color based on type
        const colors = {
            success: '#48bb78',
            error: '#f56565',
            info: '#4299e1'
        };
        notification.style.backgroundColor = colors[type] || colors.info;
        
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease-in';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
}

// Add CSS for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Handle application selection
function handleAppSelection(selectElement) {
    const customContainer = selectElement.closest('.action-content').querySelector('.custom-path-container');
    const pathInput = customContainer.querySelector('.app-path');
    
    if (selectElement.value === 'custom') {
        customContainer.style.display = 'block';
        pathInput.focus();
    } else if (selectElement.value) {
        customContainer.style.display = 'none';
        pathInput.value = selectElement.value;
    } else {
        customContainer.style.display = 'none';
        pathInput.value = '';
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new VoiceCommanderApp();
});


