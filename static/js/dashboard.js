// Dashboard JavaScript
class Dashboard {
    constructor() {
        this.data = null;
        this.supervisores = [];
        this.departamentos = [];
        this.currentModalData = null;
        this.currentModalType = null;
        this.lastLoadParams = null; // Para controlar quando recarregar
        this.init();
    }

    async init() {
        this.setupEventListeners();
        await this.loadInitialData();
        this.setDefaultDates();
        await this.loadDashboardData();
    }

    setupEventListeners() {
        // Botão de filtrar
        document.getElementById('btnFiltrar').addEventListener('click', () => {
            this.loadDashboardData();
        });

        // Fechar dropdowns ao clicar fora
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.custom-dropdown')) {
                this.closeAllDropdowns();
            }
        });

        // Fechar modal ao clicar fora
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal-overlay')) {
                this.closeModal();
            }
        });

        // Fechar modal com ESC
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeModal();
            }
        });
    }

    async loadInitialData() {
        try {
            // Carregar supervisores
            const supervisoresResponse = await fetch('/api/supervisores');
            this.supervisores = await supervisoresResponse.json();
            this.populateSupervisores();

            // Carregar departamentos
            const departamentosResponse = await fetch('/api/departamentos');
            this.departamentos = await departamentosResponse.json();
            this.populateDepartamentos();

        } catch (error) {
            console.error('Erro ao carregar dados iniciais:', error);
            this.showError('Erro ao carregar dados iniciais');
        }
    }

    populateSupervisores() {
        const optionsContainer = document.getElementById('supervisorOptions');
        optionsContainer.innerHTML = '';
        
        this.supervisores.forEach(supervisor => {
            // Marcar Leandro (código 1) e Leonardo (código 2) como padrão
            const isDefault = supervisor.CODSUPERVISOR === 1 || supervisor.CODSUPERVISOR === 2;
            
            const option = document.createElement('div');
            option.className = 'dropdown-option';
            option.innerHTML = `
                <input type="checkbox" id="supervisor_${supervisor.CODSUPERVISOR}" value="${supervisor.CODSUPERVISOR}" ${isDefault ? 'checked' : ''} onchange="dashboard.updateSupervisorSelection()">
                <label for="supervisor_${supervisor.CODSUPERVISOR}">${supervisor.NOME}</label>
            `;
            optionsContainer.appendChild(option);
        });
        
        // Atualizar tags e seleção após popular
        this.updateSupervisorSelection();
    }

    populateDepartamentos() {
        const optionsContainer = document.getElementById('fornecedorOptions');
        optionsContainer.innerHTML = '';
        
        // Adicionar opção "Todos"
        const allOption = document.createElement('div');
        allOption.className = 'dropdown-option';
        allOption.innerHTML = `
            <input type="radio" name="fornecedor" value="" id="fornecedor_all" checked onchange="dashboard.selectOption('fornecedor', '', 'Todos os fornecedores')">
            <label for="fornecedor_all">Todos os fornecedores</label>
        `;
        optionsContainer.appendChild(allOption);
        
        this.departamentos.forEach(departamento => {
            const option = document.createElement('div');
            option.className = 'dropdown-option';
            option.innerHTML = `
                <input type="radio" name="fornecedor" value="${departamento.CODEPTO}" id="fornecedor_${departamento.CODEPTO}" onchange="dashboard.selectOption('fornecedor', '${departamento.CODEPTO}', '${departamento.DESCRICAO}')">
                <label for="fornecedor_${departamento.CODEPTO}">${departamento.DESCRICAO}</label>
            `;
            optionsContainer.appendChild(option);
        });
    }

    setDefaultDates() {
        // Gerar opções de meses dinamicamente
        this.generateMonthOptions();
        
        // O mês atual já é selecionado por padrão na função generateMonthOptions
    }

    generateMonthOptions() {
        const optionsContainer = document.getElementById('mesAnoOptions');
        const hoje = new Date();
        const meses = [
            'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
            'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
        ];
        
        optionsContainer.innerHTML = '';
        
        // Gerar opções para o ano atual e anterior
        for (let ano = hoje.getFullYear() - 1; ano <= hoje.getFullYear() + 1; ano++) {
            for (let mes = 1; mes <= 12; mes++) {
                const mesAno = `${ano}-${String(mes).padStart(2, '0')}`;
                const nomeMes = meses[mes - 1];
                const isCurrentMonth = ano === hoje.getFullYear() && mes === hoje.getMonth() + 1;
                
                const option = document.createElement('div');
                option.className = `dropdown-option ${isCurrentMonth ? 'selected' : ''}`;
                option.innerHTML = `
                    <input type="radio" name="mesAno" value="${mesAno}" id="mes_${mesAno}" ${isCurrentMonth ? 'checked' : ''} onchange="dashboard.selectOption('mesAno', '${mesAno}', '${nomeMes} ${ano}')">
                    <label for="mes_${mesAno}">${nomeMes} ${ano}</label>
                `;
                optionsContainer.appendChild(option);
            }
        }
        
        // Atualizar o texto do dropdown para mostrar o mês atual
        const mesAtual = `${hoje.getFullYear()}-${String(hoje.getMonth() + 1).padStart(2, '0')}`;
        const nomeMesAtual = meses[hoje.getMonth()];
        document.getElementById('mesAnoText').textContent = `${nomeMesAtual} ${hoje.getFullYear()}`;
        
        // Atualizar período no header
        this.updatePeriodInfo();
    }

    formatDate(date) {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    }

    formatDateBR(dateString) {
        const [year, month, day] = dateString.split('-');
        return `${day}/${month}/${year}`;
    }

    getMonthDates(mesAno) {
        if (!mesAno) return { inicio: '', fim: '' };
        
        const [year, month] = mesAno.split('-');
        const primeiroDia = new Date(year, month - 1, 1);
        const ultimoDia = new Date(year, month, 0); // Último dia do mês
        
        return {
            inicio: this.formatDateBR(this.formatDate(primeiroDia)),
            fim: this.formatDateBR(this.formatDate(ultimoDia))
        };
    }

    getCurrentDateRange() {
        // Obter mês selecionado
        const mesAnoRadio = document.querySelector('input[name="mesAno"]:checked');
        const mesAno = mesAnoRadio ? mesAnoRadio.value : '';
        
        // Converter mês selecionado para datas início/fim
        return this.getMonthDates(mesAno);
    }

    async loadDashboardData() {
        this.showLoading();
        
        try {
            const params = new URLSearchParams();
            
            // Obter mês selecionado
            const mesAnoRadio = document.querySelector('input[name="mesAno"]:checked');
            const mesAno = mesAnoRadio ? mesAnoRadio.value : '';
            
            // Obter supervisores selecionados
            const supervisorCheckboxes = document.querySelectorAll('#supervisorOptions input[type="checkbox"]:checked');
            const supervisorIds = Array.from(supervisorCheckboxes).map(cb => cb.value);
            
            // Obter fornecedor selecionado
            const fornecedorRadio = document.querySelector('input[name="fornecedor"]:checked');
            const departamentoId = fornecedorRadio ? fornecedorRadio.value : '';
            
            // Obter filial selecionada
            const filialRadio = document.querySelector('input[name="filial"]:checked');
            const filialId = filialRadio ? filialRadio.value : '';
            
            // Converter mês selecionado para datas início/fim
            const { inicio, fim } = this.getMonthDates(mesAno);
            
            if (inicio) params.append('data_inicio', inicio);
            if (fim) params.append('data_fim', fim);
            supervisorIds.forEach(id => params.append('supervisor_ids', id));
            if (departamentoId) params.append('departamento_id', departamentoId);
            if (filialId) params.append('filial_id', filialId);
            
            // Verificar se os parâmetros mudaram
            const currentParams = params.toString();
            if (this.lastLoadParams === currentParams && this.data) {
                // Parâmetros iguais, não precisa recarregar
                this.hideLoading();
                return;
            }
            
            // Armazenar parâmetros atuais
            this.lastLoadParams = currentParams;
            
            const response = await fetch(`/api/dashboard?${params.toString()}`);
            
            if (!response.ok) {
                throw new Error(`Erro HTTP: ${response.status}`);
            }
            
            this.data = await response.json();
            this.updateDashboard();
            this.updateLastUpdate();
            
        } catch (error) {
            console.error('Erro ao carregar dados do dashboard:', error);
            this.showError('Erro ao carregar dados do dashboard');
        } finally {
            this.hideLoading();
        }
    }

    updateDashboard() {
        this.updateKPIs();
        this.updateProdutos();
        this.updateFornecedores();
        this.updateVendedores();
    }

    updateKPIs() {
        const kpis = this.data.kpis;
        const comparacao = this.data.comparacao;
        
        document.getElementById('totalVendido').textContent = kpis.total_vendido;
        document.getElementById('ticketMedio').textContent = kpis.ticket_medio;
        document.getElementById('mixProdutos').textContent = kpis.mix_produtos;
        document.getElementById('maiorVendedor').textContent = kpis.maior_vendedor;
        document.getElementById('margemGeral').textContent = kpis.margem_geral;
        
        // Atualizar comparações se disponíveis
        if (comparacao) {
            this.updateComparison('totalVendido', comparacao.total_vendido);
            this.updateComparison('ticketMedio', comparacao.ticket_medio);
            this.updateComparison('mixProdutos', comparacao.mix_produtos);
            this.updateComparison('margemGeral', comparacao.margem_geral);
        }
    }

    updateComparison(kpiId, comparacaoData) {
        const comparisonElement = document.getElementById(`${kpiId}Comparison`);
        const variacaoElement = document.getElementById(`${kpiId}Variacao`);
        const iconElement = document.getElementById(`${kpiId}Icon`);
        
        if (!comparacaoData || !comparacaoData.variacao) {
            comparisonElement.style.display = 'none';
            return;
        }
        
        const variacao = comparacaoData.variacao;
        const variacaoAbsoluta = Math.abs(variacao);
        
        // Determinar classe CSS baseada na variação
        let cssClass, iconClass;
        if (variacao > 0.1) { // Mais de 0.1% de aumento
            cssClass = 'positive';
            iconClass = 'positive';
        } else if (variacao < -0.1) { // Mais de 0.1% de queda
            cssClass = 'negative';
            iconClass = 'negative';
        } else { // Variação neutra (entre -0.1% e +0.1%)
            cssClass = 'neutral';
            iconClass = 'neutral';
        }
        
        // Formatar variação
        const variacaoFormatada = variacao > 0 ? `+${variacao.toFixed(1)}%` : `${variacao.toFixed(1)}%`;
        
        // Atualizar elementos
        variacaoElement.textContent = variacaoFormatada;
        comparisonElement.className = `kpi-comparison ${cssClass}`;
        iconElement.className = `comparison-icon ${iconClass}`;
        comparisonElement.style.display = 'flex';
    }

    updateProdutos() {
        const tbody = document.getElementById('produtosTable');
        tbody.innerHTML = '';
        
        if (this.data.produtos.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="loading">Nenhum produto encontrado</td></tr>';
            return;
        }
        
        this.data.produtos.forEach((produto, index) => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td class="produto-nome" title="${produto.PRODUTO}">${produto.PRODUTO}</td>
                <td class="valor">${this.formatCurrency(produto.FATURAMENTO_BRUTO)}</td>
                <td class="margem">${this.formatPercentage(produto.MARGEM_PERCENTUAL)}</td>
            `;
            row.addEventListener('click', () => {
                this.openModal('produto', produto);
            });
            tbody.appendChild(row);
        });
        
        // Atualizar totais
        const totalFaturamento = this.data.produtos.reduce((sum, p) => sum + p.FATURAMENTO_BRUTO, 0);
        const totalCusto = this.data.produtos.reduce((sum, p) => sum + p.CUSTO_BRUTO, 0);
        const margemTotal = totalFaturamento > 0 ? ((totalFaturamento - totalCusto) / totalFaturamento * 100) : 0;
        
        document.getElementById('totalProdutos').textContent = this.formatCurrency(totalFaturamento);
        document.getElementById('margemTotalProdutos').textContent = this.formatPercentage(margemTotal);
    }

    updateFornecedores() {
        const tbody = document.getElementById('fornecedoresTable');
        tbody.innerHTML = '';
        
        if (this.data.fornecedores.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="loading">Nenhum fornecedor encontrado</td></tr>';
            return;
        }
        
        this.data.fornecedores.forEach((fornecedor, index) => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td class="fornecedor-nome" title="${fornecedor.FORNECEDOR}">${this.truncateText(fornecedor.FORNECEDOR, 25)}</td>
                <td class="valor">${this.formatCurrency(fornecedor.FATURAMENTO_BRUTO)}</td>
                <td class="margem">${this.formatPercentage(fornecedor.MARGEM_PERCENTUAL)}</td>
            `;
            row.addEventListener('click', () => {
                this.openModal('fornecedor', fornecedor);
            });
            tbody.appendChild(row);
        });
    }

    updateVendedores() {
        const tbody = document.getElementById('vendedoresTable');
        tbody.innerHTML = '';
        
        if (this.data.vendedores.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="loading">Nenhum vendedor encontrado</td></tr>';
            return;
        }
        
        this.data.vendedores.forEach((vendedor, index) => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td class="vendedor-nome" title="${vendedor.NOME_VENDEDOR}">${this.truncateText(vendedor.NOME_VENDEDOR, 25)}</td>
                <td class="valor">${this.formatCurrency(vendedor.FATURAMENTO_LIQUIDO)}</td>
                <td class="margem">${this.formatPercentage(vendedor.MARGEM_PERCENTUAL)}</td>
            `;
            row.addEventListener('click', () => {
                this.openModal('vendedor', vendedor);
            });
            tbody.appendChild(row);
        });
    }

    formatCurrency(value) {
        if (typeof value === 'string') return value;
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    }

    // Função para formatar valores monetários com classe CSS apropriada
    formatCurrencyWithClass(value) {
        if (typeof value === 'string') return value;
        const formattedValue = this.formatCurrency(value);
        const isLargeValue = Math.abs(value) >= 100000; // R$ 100.000 ou mais
        const cssClass = isLargeValue ? 'detail-value currency-large' : 'detail-value';
        return { formatted: formattedValue, cssClass };
    }



    formatPercentage(value) {
        if (typeof value === 'string') return value;
        return new Intl.NumberFormat('pt-BR', {
            style: 'percent',
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(value / 100);
    }

    truncateText(text, maxLength) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength) + '...';
    }

    showLoading() {
        document.getElementById('loadingOverlay').classList.add('show');
        document.getElementById('btnFiltrar').disabled = true;
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('show');
        document.getElementById('btnFiltrar').disabled = false;
    }

    showError(message) {
        // Criar notificação de erro
        const notification = document.createElement('div');
        notification.className = 'error-notification';
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-exclamation-triangle"></i>
                <span>${message}</span>
            </div>
        `;
        
        // Adicionar estilos inline para a notificação
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #ef4444;
            color: white;
            padding: 16px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(239, 68, 68, 0.3);
            z-index: 1001;
            display: flex;
            align-items: center;
            gap: 12px;
            animation: slideIn 0.3s ease-out;
        `;
        
        document.body.appendChild(notification);
        
        // Remover após 5 segundos
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 5000);
    }

    updateLastUpdate() {
        const now = new Date();
        const timeString = now.toLocaleTimeString('pt-BR', {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
        document.getElementById('lastUpdate').textContent = timeString;
        
        // Atualizar período no header
        this.updatePeriodInfo();
    }

    updatePeriodInfo() {
        const mesAnoRadio = document.querySelector('input[name="mesAno"]:checked');
        
        if (mesAnoRadio) {
            const label = document.querySelector(`label[for="${mesAnoRadio.id}"]`);
            document.getElementById('currentPeriod').textContent = label.textContent;
        } else {
            document.getElementById('currentPeriod').textContent = 'Não selecionado';
        }
    }

    updateSupervisorTags() {
        const select = document.getElementById('supervisor');
        const container = document.getElementById('selectedSupervisors');
        const selectedOptions = Array.from(select.selectedOptions).filter(option => option.value);
        
        // Limpar container
        container.innerHTML = '';
        
        if (selectedOptions.length === 0) {
            container.innerHTML = '<span class="placeholder">Nenhum supervisor selecionado</span>';
            // Esconder contador no header
            document.getElementById('supervisorInfo').style.display = 'none';
            return;
        }
        
        // Criar tags para cada supervisor selecionado
        selectedOptions.forEach(option => {
            const tag = document.createElement('div');
            tag.className = 'supervisor-tag';
            tag.innerHTML = `
                <span>${option.textContent}</span>
                <button class="remove-btn" onclick="dashboard.removeSupervisor('${option.value}')" title="Remover">×</button>
            `;
            container.appendChild(tag);
        });
        
        // Atualizar contador no header
        document.getElementById('supervisorCount').textContent = selectedOptions.length;
        document.getElementById('supervisorInfo').style.display = 'flex';
    }

    removeSupervisor(supervisorId) {
        const select = document.getElementById('supervisor');
        const option = select.querySelector(`option[value="${supervisorId}"]`);
        
        if (option) {
            option.selected = false;
            this.updateSupervisorTags();
            this.loadDashboardData();
        }
    }

    // Funções para dropdowns customizados
    toggleDropdown(dropdownId) {
        const dropdown = document.getElementById(`${dropdownId}Dropdown`);
        const trigger = dropdown.querySelector('.dropdown-trigger');
        const content = dropdown.querySelector('.dropdown-content');
        
        // Fechar outros dropdowns
        this.closeAllDropdowns();
        
        // Toggle do dropdown atual
        if (content.classList.contains('show')) {
            content.classList.remove('show');
            trigger.classList.remove('active');
        } else {
            content.classList.add('show');
            trigger.classList.add('active');
        }
    }

    closeAllDropdowns() {
        document.querySelectorAll('.dropdown-content').forEach(content => {
            content.classList.remove('show');
        });
        document.querySelectorAll('.dropdown-trigger').forEach(trigger => {
            trigger.classList.remove('active');
        });
    }

    selectOption(dropdownId, value, text) {
        const textElement = document.getElementById(`${dropdownId}Text`);
        textElement.textContent = text;
        
        // Fechar dropdown
        this.closeAllDropdowns();
        
        // Atualizar dados se necessário
        if (dropdownId === 'mesAno') {
            this.updatePeriodInfo();
            this.loadDashboardData();
        } else if (dropdownId === 'fornecedor' || dropdownId === 'filial') {
            this.loadDashboardData();
        }
    }

    updateSupervisorSelection() {
        const checkboxes = document.querySelectorAll('#supervisorOptions input[type="checkbox"]:checked');
        const selectedCount = checkboxes.length;
        const textElement = document.getElementById('supervisorText');
        
        if (selectedCount === 0) {
            textElement.textContent = 'Selecione supervisores...';
        } else if (selectedCount === 1) {
            const label = document.querySelector(`label[for="${checkboxes[0].id}"]`);
            textElement.textContent = label.textContent;
        } else {
            textElement.textContent = `${selectedCount} supervisores selecionados`;
        }
        
        this.updateSupervisorTags();
        this.loadDashboardData();
    }

    selectAll(dropdownId) {
        if (dropdownId === 'supervisor') {
            const checkboxes = document.querySelectorAll('#supervisorOptions input[type="checkbox"]');
            checkboxes.forEach(checkbox => {
                checkbox.checked = true;
            });
            this.updateSupervisorSelection();
        }
    }

    clearAll(dropdownId) {
        if (dropdownId === 'supervisor') {
            const checkboxes = document.querySelectorAll('#supervisorOptions input[type="checkbox"]');
            checkboxes.forEach(checkbox => {
                checkbox.checked = false;
            });
            this.updateSupervisorSelection();
        }
    }

    filterDropdown(dropdownId, searchTerm) {
        const options = document.querySelectorAll(`#${dropdownId}Options .dropdown-option`);
        const term = searchTerm.toLowerCase();
        
        options.forEach(option => {
            const label = option.querySelector('label');
            const text = label.textContent.toLowerCase();
            
            if (text.includes(term)) {
                option.style.display = 'flex';
            } else {
                option.style.display = 'none';
            }
        });
    }

    updateSupervisorTags() {
        const container = document.getElementById('selectedSupervisors');
        const checkboxes = document.querySelectorAll('#supervisorOptions input[type="checkbox"]:checked');
        
        container.innerHTML = '';
        
        if (checkboxes.length === 0) {
            container.innerHTML = '<span class="placeholder">Nenhum supervisor selecionado</span>';
            document.getElementById('supervisorInfo').style.display = 'none';
            return;
        }
        
        checkboxes.forEach(checkbox => {
            const label = document.querySelector(`label[for="${checkbox.id}"]`);
            const tag = document.createElement('div');
            tag.className = 'selected-tag';
            tag.innerHTML = `
                <span>${label.textContent}</span>
                <button class="remove-btn" onclick="dashboard.removeSupervisor('${checkbox.value}')" title="Remover">×</button>
            `;
            container.appendChild(tag);
        });
        
        // Atualizar contador no header
        document.getElementById('supervisorCount').textContent = checkboxes.length;
        document.getElementById('supervisorInfo').style.display = 'flex';
    }

    removeSupervisor(supervisorId) {
        const checkbox = document.getElementById(`supervisor_${supervisorId}`);
        if (checkbox) {
            checkbox.checked = false;
            this.updateSupervisorSelection();
        }
    }

    // Função para filtrar tabelas
    filterTable(tableType, searchTerm) {
        const tbody = document.getElementById(`${tableType}Table`);
        const rows = tbody.querySelectorAll('tr');
        const term = searchTerm.toLowerCase();
        
        rows.forEach(row => {
            // Pular linha de loading ou vazia
            if (row.querySelector('.loading') || row.cells.length === 0) {
                return;
            }
            
            // Buscar na primeira coluna (nome)
            const firstCell = row.cells[0];
            const text = firstCell.textContent.toLowerCase();
            
            if (text.includes(term)) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
        
        // Mostrar mensagem se não houver resultados
        this.updateTableMessage(tableType, searchTerm);
    }

    updateTableMessage(tableType, searchTerm) {
        const tbody = document.getElementById(`${tableType}Table`);
        const visibleRows = tbody.querySelectorAll('tr:not([style*="display: none"])');
        const hasVisibleData = Array.from(visibleRows).some(row => 
            !row.querySelector('.loading') && row.cells.length > 0
        );
        
        // Remover mensagem anterior se existir
        const existingMessage = tbody.querySelector('.no-results');
        if (existingMessage) {
            existingMessage.remove();
        }
        
        // Adicionar mensagem se não houver resultados e houver termo de busca
        if (!hasVisibleData && searchTerm.trim() !== '') {
            const messageRow = document.createElement('tr');
            messageRow.className = 'no-results';
            messageRow.innerHTML = `
                <td colspan="3" class="loading">
                    <i class="fas fa-search"></i>
                    Nenhum resultado encontrado para "${searchTerm}"
                </td>
            `;
            tbody.appendChild(messageRow);
        }
    }

    // Funções do Modal de Detalhes
    openModal(type, data) {
        const modal = document.getElementById('detailsModal');
        const title = document.getElementById('modalTitle');
        
        // Armazenar dados atuais do modal para refresh
        this.currentModalType = type;
        this.currentModalData = data;
        
        // Configurar título baseado no tipo
        let icon, titleText;
        switch(type) {
            case 'produto':
                icon = 'fas fa-box';
                titleText = 'Detalhes do Produto';
                break;
            case 'fornecedor':
                icon = 'fas fa-truck';
                titleText = 'Detalhes do Fornecedor';
                break;
            case 'vendedor':
                icon = 'fas fa-user';
                titleText = 'Detalhes do Vendedor';
                break;
            default:
                icon = 'fas fa-info-circle';
                titleText = 'Detalhes';
        }
        
        title.innerHTML = `<i class="${icon}"></i> ${titleText}`;
        
        // Carregar dados no modal
        this.loadModalData(type, data);
        
        // Mostrar modal
        modal.classList.add('show');
        document.body.style.overflow = 'hidden';
    }

    closeModal() {
        const modal = document.getElementById('detailsModal');
        modal.classList.remove('show');
        document.body.style.overflow = '';
    }

    async refreshModalData() {
        if (!this.currentModalData || !this.currentModalType) {
            return;
        }

        // Mostrar loading no botão
        const refreshBtn = document.querySelector('.btn-refresh');
        const originalIcon = refreshBtn.innerHTML;
        refreshBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        refreshBtn.disabled = true;

        try {
            // Recarregar dados do modal
            this.loadModalData(this.currentModalType, this.currentModalData);
        } catch (error) {
            console.error('Erro ao atualizar dados do modal:', error);
        } finally {
            // Restaurar botão
            setTimeout(() => {
                refreshBtn.innerHTML = originalIcon;
                refreshBtn.disabled = false;
            }, 1000);
        }
    }


    loadModalData(type, data) {
        const generalInfo = document.getElementById('modalGeneralInfo');
        const metrics = document.getElementById('modalMetrics');
        const estoqueSection = document.getElementById('estoqueSection');
        const estoqueGrid = document.getElementById('modalEstoque');
        const produtosVendidosSection = document.getElementById('produtosVendidosSection');
        const produtosVendidosTable = document.getElementById('modalProdutosVendidos');
        
        // Limpar conteúdo anterior
        generalInfo.innerHTML = '';
        metrics.innerHTML = '';
        estoqueGrid.innerHTML = '';
        if (produtosVendidosTable) produtosVendidosTable.innerHTML = '';
        
        // Mostrar/ocultar seções baseado no tipo
        if (type === 'produto') {
            estoqueSection.style.display = 'block';
            if (produtosVendidosSection) produtosVendidosSection.style.display = 'none';
        } else if (type === 'vendedor') {
            estoqueSection.style.display = 'none';
            if (produtosVendidosSection) produtosVendidosSection.style.display = 'block';
        } else {
            estoqueSection.style.display = 'none';
            if (produtosVendidosSection) produtosVendidosSection.style.display = 'none';
        }
        
        // Carregar dados baseado no tipo
        switch(type) {
            case 'produto':
                this.loadProdutoDetails(data, generalInfo, metrics, estoqueGrid);
                break;
            case 'fornecedor':
                this.loadFornecedorDetails(data, generalInfo, metrics);
                break;
            case 'vendedor':
                this.loadVendedorDetails(data, generalInfo, metrics, produtosVendidosTable);
                break;
        }
    }

    async loadProdutoDetails(data, generalInfo, metrics, estoqueGrid) {
        // Carregar dados de estoque
        let estoqueData = null;
        try {
            const response = await fetch(`/api/estoque/${data.CODPROD}`);
            if (response.ok) {
                estoqueData = await response.json();
            }
        } catch (error) {
            console.error('Erro ao carregar estoque:', error);
        }

        // Informações Gerais
        // Preparar dados com formatação
        const faturamentoFormatted = this.formatCurrencyWithClass(data.FATURAMENTO_BRUTO || 0);
        
        generalInfo.innerHTML = `
            <div class="detail-item">
                <div class="detail-label">Nome do Produto</div>
                <div class="detail-value product-name">${data.PRODUTO || 'N/A'}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Código</div>
                <div class="detail-value">${data.CODPROD || 'N/A'}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Faturamento Total</div>
                <div class="${faturamentoFormatted.cssClass}">${faturamentoFormatted.formatted}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Margem de Lucro</div>
                <div class="detail-value">${this.formatPercentage(data.MARGEM_PERCENTUAL || 0)}</div>
            </div>
            ${estoqueData ? `
            <div class="detail-item">
                <div class="detail-label">Estoque Atual (Caixas)</div>
                <div class="detail-value">${estoqueData.estoque_caixas.toLocaleString('pt-BR')} cx</div>
            </div>
            ` : ''}
        `;
        
        // Métricas
        const custoFormatted = this.formatCurrencyWithClass(data.CUSTO_BRUTO || 0);
        
        metrics.innerHTML = `
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-chart-line"></i></div>
                <div class="metric-label">Performance</div>
                <div class="metric-value">${this.formatPercentage(data.MARGEM_PERCENTUAL || 0)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-dollar-sign"></i></div>
                <div class="metric-label">Faturamento</div>
                <div class="metric-value" style="font-size: ${faturamentoFormatted.cssClass.includes('currency-large') ? '12px' : '14px'};">${faturamentoFormatted.formatted}</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-calculator"></i></div>
                <div class="metric-label">Custo</div>
                <div class="metric-value" style="font-size: ${custoFormatted.cssClass.includes('currency-large') ? '12px' : '14px'};">${custoFormatted.formatted}</div>
            </div>
            ${estoqueData ? `
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-cube"></i></div>
                <div class="metric-label">Estoque (Caixas)</div>
                <div class="metric-value">${estoqueData.estoque_caixas.toLocaleString('pt-BR')} cx</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-warehouse"></i></div>
                <div class="metric-label">Unidade/Caixa</div>
                <div class="metric-value">${estoqueData.unidade_por_caixa}</div>
            </div>
            ` : ''}
        `;
        
        
        // Seção de Estoque
        if (estoqueData) {
            estoqueGrid.innerHTML = `
                <div class="detail-item">
                    <div class="detail-label">Estoque Total (Caixas)</div>
                    <div class="detail-value">${estoqueData.estoque_caixas.toLocaleString('pt-BR')} cx</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Unidades por Caixa</div>
                    <div class="detail-value">${estoqueData.unidade_por_caixa}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Última Entrada</div>
                    <div class="detail-value">${estoqueData.ultima_entrada}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Última Saída</div>
                    <div class="detail-value">${estoqueData.ultima_saida}</div>
                </div>
            `;
        }
    }

    loadFornecedorDetails(data, generalInfo, metrics) {
        // Informações Gerais
        generalInfo.innerHTML = `
            <div class="detail-item">
                <div class="detail-label">Nome do Fornecedor</div>
                <div class="detail-value">${data.FORNECEDOR || 'N/A'}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Código</div>
                <div class="detail-value">${data.CODEPTO || 'N/A'}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Faturamento Total</div>
                <div class="detail-value">${this.formatCurrency(data.FATURAMENTO_BRUTO || 0)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Margem de Lucro</div>
                <div class="detail-value">${this.formatPercentage(data.MARGEM_PERCENTUAL || 0)}</div>
            </div>
        `;
        
        // Métricas
        metrics.innerHTML = `
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-chart-line"></i></div>
                <div class="metric-label">Performance</div>
                <div class="metric-value">${this.formatPercentage(data.MARGEM_PERCENTUAL || 0)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-dollar-sign"></i></div>
                <div class="metric-label">Faturamento</div>
                <div class="metric-value">${this.formatCurrency(data.FATURAMENTO_BRUTO || 0)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-calculator"></i></div>
                <div class="metric-label">Custo</div>
                <div class="metric-value">${this.formatCurrency(data.CUSTO_BRUTO || 0)}</div>
            </div>
        `;
        
    }

    loadVendedorDetails(data, generalInfo, metrics, produtosVendidosTable) {
        // Informações Gerais
        generalInfo.innerHTML = `
            <div class="detail-item">
                <div class="detail-label">Nome do Vendedor</div>
                <div class="detail-value">${data.NOME_VENDEDOR || 'N/A'}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Código</div>
                <div class="detail-value">${data.CODUSUR || 'N/A'}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Faturamento Líquido</div>
                <div class="detail-value">${this.formatCurrency(data.FATURAMENTO_LIQUIDO || 0)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Margem de Lucro</div>
                <div class="detail-value">${this.formatPercentage(data.MARGEM_PERCENTUAL || 0)}</div>
            </div>
        `;
        
        // Métricas
        metrics.innerHTML = `
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-chart-line"></i></div>
                <div class="metric-label">Performance</div>
                <div class="metric-value">${this.formatPercentage(data.MARGEM_PERCENTUAL || 0)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-dollar-sign"></i></div>
                <div class="metric-label">Faturamento</div>
                <div class="metric-value">${this.formatCurrency(data.FATURAMENTO_LIQUIDO || 0)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon"><i class="fas fa-shopping-cart"></i></div>
                <div class="metric-label">Pedidos</div>
                <div class="metric-value">${data.TOTAL_PEDIDOS || 0}</div>
            </div>
        `;
        
        // Carregar produtos vendidos pelo vendedor
        this.loadProdutosVendidos(data.CODUSUR, produtosVendidosTable);
    }

    async loadProdutosVendidos(codusur, produtosVendidosTable) {
        if (!produtosVendidosTable) return;
        
        try {
            produtosVendidosTable.innerHTML = '<tr><td colspan="3" class="loading">Carregando produtos vendidos...</td></tr>';
            
            // Pegar os parâmetros de data atuais do dashboard
            const { inicio, fim } = this.getCurrentDateRange();
            const dataInicio = inicio || '01/09/2025';
            const dataFim = fim || '30/09/2025';
            
            const response = await fetch(`/api/produtos-vendedor/${codusur}?data_inicio=${dataInicio}&data_fim=${dataFim}`);
            const result = await response.json();
            
            if (result.error) {
                throw new Error(result.error);
            }
            
            let produtosRows = '';
            if (result.produtos && result.produtos.length > 0) {
                result.produtos.forEach(produto => {
                    produtosRows += `
                        <tr>
                            <td class="produto-nome">${produto.PRODUTO}</td>
                            <td>${this.formatCurrency(produto.FATURAMENTO_LIQUIDO || produto.FATURAMENTO_BRUTO)}</td>
                            <td>${this.formatPercentage(produto.MARGEM_PERCENTUAL)}</td>
                        </tr>
                    `;
                });
            } else {
                produtosRows = '<tr><td colspan="3" class="loading">Nenhum produto vendido no período</td></tr>';
            }
            
            produtosVendidosTable.innerHTML = produtosRows;
            
        } catch (error) {
            console.error('Erro ao carregar produtos vendidos:', error);
            produtosVendidosTable.innerHTML = '<tr><td colspan="3" class="loading">Erro ao carregar produtos</td></tr>';
        }
    }

    exportDetails() {
        // Função para exportar detalhes (implementar futuramente)
        alert('Funcionalidade de exportação será implementada em breve!');
    }
}

// Adicionar estilos CSS para animações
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
    
    .error-notification {
        font-family: 'Inter', sans-serif;
        font-weight: 500;
    }
    
    .notification-content {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .notification-content i {
        font-size: 18px;
    }
`;
document.head.appendChild(style);

// Inicializar dashboard quando a página carregar
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new Dashboard();
});

// Auto-refresh removido - dados só atualizam quando necessário
