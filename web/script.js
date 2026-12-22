// ==========================================
// UTILITÁRIOS
// ==========================================

// Impede o redimensionamento da janela (força a ficar em tamanho maximizado)
window.addEventListener('resize', () => {
    if (window.outerWidth < window.screen.availWidth || window.outerHeight < window.screen.availHeight) {
        window.moveTo(0, 0);
        window.resizeTo(window.screen.availWidth, window.screen.availHeight);
    }
});

function formatCurrency(value) {
    return value.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

let toastTimeout;
function showToast(message, type = 'success', actionText = null, actionCallback = null) {
    const toast = document.getElementById('toast');
    clearTimeout(toastTimeout);
    
    if (actionText && actionCallback) {
        toast.innerHTML = `<span>${message}</span> <button id="toast-action-btn" class="btn btn-gray" style="margin-left: 15px; padding: 5px 10px; font-size: 12px; cursor: pointer;">${actionText}</button>`;
        toast.querySelector('#toast-action-btn').addEventListener('click', () => {
            actionCallback();
            toast.className = 'toast';
        });
    } else {
        toast.textContent = message;
    }
    
    toast.className = `toast show ${type}`;

    let duration = actionText ? 4000 : 3000;
    toastTimeout = setTimeout(() => {
        toast.className = 'toast';
    }, duration);
}

// Submissão de formulários via Enter
document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        const adminModal = document.getElementById('modal-admin-senha');
        if (adminModal && adminModal.open) {
            document.getElementById('btn-confirm-admin-senha').click();
            return;
        }

        const activeScreen = document.querySelector('.screen.active');
        if (!activeScreen) return;
        
        const activeId = activeScreen.id;
        if (activeId === 'tela-lancamentos') {
            if (document.activeElement.id.startsWith('imp-')) {
                document.getElementById('btn-salvar-consumo').click();
            } else if (document.activeElement.id.startsWith('cmd-')) {
                document.getElementById('btn-salvar-comanda').click();
            }
        } else if (activeId === 'tela-configuracoes') {
            if (document.activeElement.id === 'cfg-valor-pagina') {
                document.getElementById('btn-salvar-valor').click();
            } else if (document.activeElement.id.startsWith('cfg-imp-')) {
                document.getElementById('btn-salvar-cfg-imp').click();
            }
        }
    }
});

window.showConfirm = function (title, msg, onConfirm, btnClass = "btn-blue", btnText = "Confirmar") {
    const modal = document.getElementById('modal-confirm');
    document.getElementById('modal-confirm-title').textContent = title;
    document.getElementById('modal-confirm-msg').textContent = msg;

    const btnOk = document.getElementById('btn-ok-confirm-modal');
    btnOk.className = `btn ${btnClass}`;
    btnOk.textContent = btnText;

    const newBtnOk = btnOk.cloneNode(true);
    btnOk.parentNode.replaceChild(newBtnOk, btnOk);

    newBtnOk.addEventListener('click', () => {
        modal.close();
        onConfirm();
    });

    modal.showModal();
}
document.getElementById('btn-close-confirm-modal').addEventListener('click', () => {
    document.getElementById('modal-confirm').close();
});
document.getElementById('btn-cancel-confirm-modal').addEventListener('click', () => {
    document.getElementById('modal-confirm').close();
});

// ==========================================
// MODO ADMINISTRADOR
// ==========================================
window.isAdmin = false;

function updateAdminUI() {
    const btnToggle = document.getElementById('btn-toggle-admin');
    const statusText = document.getElementById('admin-status-text');
    const btnExcluirHistorico = document.getElementById('btn-excluir-mes-historico');
    const btnLimparBanco = document.getElementById('btn-abrir-modal-limpeza');

    if (window.isAdmin) {
        btnToggle.textContent = 'Desativar Modo Admin';
        btnToggle.className = 'btn btn-gray';
        statusText.textContent = 'Ativado. Você possui permissões avançadas.';
        if (btnExcluirHistorico) btnExcluirHistorico.style.display = 'block';
        if (btnLimparBanco) {
            btnLimparBanco.className = 'btn btn-red mt-15';
            btnLimparBanco.disabled = false;
        }
    } else {
        btnToggle.textContent = 'Ativar Modo Admin';
        btnToggle.className = 'btn btn-blue';
        statusText.textContent = 'Desativado. Ative para permissões avançadas.';
        if (btnExcluirHistorico) btnExcluirHistorico.style.display = 'none';
        if (btnLimparBanco) {
            btnLimparBanco.className = 'btn btn-gray mt-15';
            btnLimparBanco.disabled = true;
        }
    }
    // Atualizar tabela se a tela estiver carregada
    if (document.getElementById('tabela-cfg-imp')) {
        carregarTabelaConfigImp();
    }
}

// ==========================================
// NAVEGAÇÃO
// ==========================================

const navBtns = document.querySelectorAll('.nav-btn');
const screens = document.querySelectorAll('.screen');

navBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        // Remover classes ativas
        navBtns.forEach(b => b.classList.remove('active'));
        screens.forEach(s => s.classList.remove('active'));

        // Adicionar classe ativa no alvo
        btn.classList.add('active');
        const targetId = btn.getAttribute('data-target');
        document.getElementById(targetId).classList.add('active');

        // Carregar dados específicos da tela
        if (targetId === 'tela-lancamentos') {
            carregarDadosLancamentos();
        } else if (targetId === 'tela-historico') {
            carregarDadosHistorico();
        } else if (targetId === 'tela-configuracoes') {
            carregarDadosConfiguracoes();
        }
    });
});

// ==========================================
// TELA: LANÇAMENTOS
// ==========================================

const mesLancamentoInput = document.getElementById('mes-lancamento');
const selectImpressora = document.getElementById('select-impressora');

window.rascunhoLancamentos = [];
window.rascunhoBackup = [];
window.nextRascunhoId = 1;
window.editLancamentoId = null;
window.editandoLancamentoAntigo = null;

async function initLancamentos() {
    // Definir o mês atual no input month
    const hoje = new Date();
    const mesAtual = `${hoje.getFullYear()}-${String(hoje.getMonth() + 1).padStart(2, '0')}`;
    mesLancamentoInput.value = mesAtual;

    mesLancamentoInput.addEventListener('change', carregarDadosLancamentos);

    document.getElementById('btn-finalizar-mes').addEventListener('click', () => {
        if (window.rascunhoLancamentos.length === 0) return showToast("Nenhum lançamento para salvar.", "error");

        showConfirm(
            "Salvar Relatório",
            "Tem certeza que deseja salvar este relatório? Os registros serão gravados no banco.",
            async () => {
                let res = await eel.salvar_relatorio_lote(mesLancamentoInput.value, window.rascunhoLancamentos)();
                if (res.sucesso) {
                    showToast("Relatório Salvo!");
                    window.rascunhoLancamentos = [];
                    carregarDadosLancamentos();
                } else {
                    showToast("Erro: " + res.erro, "error");
                }
            },
            "btn-primary", "Salvar Relatório"
        );
    });

    document.getElementById('btn-apagar-mes').addEventListener('click', async () => {
        const mes = mesLancamentoInput.value;
        if (!mes) return;

        if (window.rascunhoLancamentos.length === 0) {
            return showToast("Não há registros lançados neste mês para limpar.", "info");
        }

        // Faz backup
        window.rascunhoBackup = [...window.rascunhoLancamentos];
        window.rascunhoLancamentos = [];

        // Limpa visualmente os formulários
        cancelarEdicaoConsumo();
        cancelarEdicaoComanda();
        
        carregarTabelaLancamentos(mes, false);
        showToast("Registros do mês atual foram limpos.", "info", "Desfazer", () => {
            window.rascunhoLancamentos = [...window.rascunhoBackup];
            carregarTabelaLancamentos(mes, false);
            showToast("Registros restaurados com sucesso!", "success");
        });
    });

    // Salvar Consumo
    document.getElementById('btn-salvar-consumo').addEventListener('click', async () => {
        const impId = selectImpressora.value;
        const leitAnt = document.getElementById('imp-leitura-ant').value;
        const leitAtual = document.getElementById('imp-leitura-atual').value;
        const mes = mesLancamentoInput.value;

        if (!impId || !leitAtual) return showToast("Preencha a impressora e a leitura atual", "error");

        // Verifica se já existe um consumo para esta impressora no rascunho
        let duplicado = window.rascunhoLancamentos.find(l => 
            l.tipo === 'consumo' && 
            l.impressora_id == impId && 
            l.id !== window.editLancamentoId
        );
        if (duplicado) {
            return showToast("Já existe um lançamento de consumo para esta impressora.", "error");
        }

        let res = await eel.calcular_consumo_rascunho(impId, leitAnt, leitAtual)();
        if (res.sucesso) {
            let dados = res.dados;
            dados.tipo = 'consumo';
            dados.impressora_id = impId;
            dados.leitura_anterior = leitAnt;
            dados.leitura_atual = leitAtual;

            if (window.editLancamentoId) {
                let idx = window.rascunhoLancamentos.findIndex(l => l.id === window.editLancamentoId);
                if (idx > -1) {
                    window.rascunhoLancamentos[idx] = { ...dados, id: window.editLancamentoId };
                }
            } else {
                window.rascunhoLancamentos.push({ ...dados, id: window.nextRascunhoId++ });
            }
            showToast("Consumo adicionado ao rascunho!");
            cancelarEdicaoConsumo();
            carregarTabelaLancamentos(mes, false);
        } else {
            showToast(res.erro, "error");
        }
    });

    document.getElementById('btn-cancelar-consumo').addEventListener('click', cancelarEdicaoConsumo);

    // Salvar Comanda
    document.getElementById('btn-salvar-comanda').addEventListener('click', async () => {
        const nome = document.getElementById('cmd-nome').value;
        const tipo = document.getElementById('cmd-tipo').value;
        const setor = document.getElementById('cmd-setor').value;
        const valor = document.getElementById('cmd-valor').value;
        const mes = mesLancamentoInput.value;

        if (!nome || !tipo || !setor || !valor) return showToast("Preencha todos os campos da comanda", "error");

        let valorNum = parseFloat(valor.replace(',', '.'));
        if (isNaN(valorNum)) return showToast("Valor inválido", "error");

        let dados = {
            tipo: 'comanda',
            nome_comanda: nome,
            tipo_consumo: tipo,
            setor: setor,
            valor: valorNum
        };

        if (window.editLancamentoId) {
            let idx = window.rascunhoLancamentos.findIndex(l => l.id === window.editLancamentoId);
            if (idx > -1) {
                window.rascunhoLancamentos[idx] = { ...dados, id: window.editLancamentoId };
            }
        } else {
            window.rascunhoLancamentos.push({ ...dados, id: window.nextRascunhoId++ });
        }
        showToast("Comanda adicionada ao rascunho!");
        cancelarEdicaoComanda();
        carregarTabelaLancamentos(mes, false);
    });

    document.getElementById('btn-cancelar-comanda').addEventListener('click', cancelarEdicaoComanda);

    // Evento de seleção de impressora para auto-preencher
    selectImpressora.addEventListener('change', async function () {
        const selected = this.options[this.selectedIndex];
        if (selected && selected.value) {
            document.getElementById('imp-codigo').value = selected.dataset.codigo;
            document.getElementById('imp-setor').value = selected.dataset.setor;

            // Auto-complete leitura_anterior
            const mesAtual = mesLancamentoInput.value;
            let val = await eel.get_leitura_mes_anterior(mesAtual, selected.value)();
            if (val !== null) {
                document.getElementById('imp-leitura-ant').value = val;
                document.getElementById('imp-leitura-ant').readOnly = true;
                showToast("Leitura anterior recuperada do mês anterior.", "info");
            } else {
                document.getElementById('imp-leitura-ant').value = '';
                document.getElementById('imp-leitura-ant').readOnly = false;
            }
        } else {
            document.getElementById('imp-codigo').value = '';
            document.getElementById('imp-setor').value = '';
            document.getElementById('imp-leitura-ant').value = '';
            document.getElementById('imp-leitura-ant').readOnly = false;
        }
    });

    carregarDadosLancamentos();
}

async function carregarDadosLancamentos() {
    const mes = mesLancamentoInput.value;
    if (!mes) return;

    // Carregar impressoras no select se ainda não estiverem carregadas
    let impressoras = await eel.get_impressoras()();
    selectImpressora.innerHTML = '<option value="">Selecione...</option>';
    impressoras.forEach(imp => {
        let opt = document.createElement('option');
        opt.value = imp.id;
        opt.text = imp.nome;
        opt.dataset.codigo = imp.codigo_serie;
        opt.dataset.setor = imp.setor;
        selectImpressora.appendChild(opt);
    });

    // Atualizar setores na tela de histórico
    let setores = [...new Set(impressoras.map(i => i.setor))].sort();
    const editSetor = document.getElementById('edit-hist-setor');
    if (editSetor) {
        editSetor.innerHTML = '<option value="">Selecione um Setor</option>';
        setores.forEach(s => {
            let opt = document.createElement('option');
            opt.value = s;
            opt.textContent = s;
            editSetor.appendChild(opt);
        });
    }

    // Verificar se o mês está finalizado
    let finalizado = await eel.verificar_mes_finalizado(mes)();
    
    // Se mudou de mês, limpa o rascunho
    if (!window.currentMesLancamento || window.currentMesLancamento !== mes) {
        window.rascunhoLancamentos = [];
        window.currentMesLancamento = mes;
        cancelarEdicaoConsumo();
        cancelarEdicaoComanda();
    }

    const elementsToDisable = [
        'select-impressora', 'imp-leitura-ant', 'imp-leitura-atual', 'btn-salvar-consumo',
        'cmd-nome', 'cmd-tipo', 'cmd-setor', 'cmd-valor', 'btn-salvar-comanda'
    ];

    elementsToDisable.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.disabled = finalizado;
    });

    const listActions = document.querySelector('.list-actions');
    if (listActions) {
        listActions.style.display = finalizado ? 'none' : 'flex';
    }

    carregarTabelaLancamentos(mes, finalizado);
}

function carregarTabelaLancamentos(mes, finalizado) {
    const tbody = document.querySelector('#tabela-lancamentos tbody');
    tbody.innerHTML = '';

    if (finalizado) {
        let tr = document.createElement('tr');
        tr.innerHTML = `<td colspan="6" style="text-align: center;">Mês já finalizado. Consulte a aba Histórico.</td>`;
        tbody.appendChild(tr);
        return;
    }

    let lancamentos = window.rascunhoLancamentos;
    let total = 0;

    lancamentos.forEach(l => {
        // Se estiver sendo editado, não mostra na tabela
        if (window.editLancamentoId === l.id) return;

        total += l.valor || 0;

        let isConsumo = l.tipo === 'consumo';
        let tipoTag = isConsumo
            ? '<span class="tag tag-blue">Consumo</span>'
            : '<span class="tag tag-green">Comanda</span>';

        let descStr = isConsumo ? l.impressora_nome : l.nome_comanda;
        let serie = isConsumo ? (l.codigo_serie || '-') : '-';
        let tipoCons = isConsumo ? '-' : (l.tipo_consumo || '-');
        
        let leitAnt = isConsumo ? (l.leitura_anterior || '-') : '-';
        let leitAtual = isConsumo ? (l.leitura_atual || '-') : '-';
        let consumoStr = isConsumo ? (l.diferenca_paginas || '-') : '-';

        let tr = document.createElement('tr');
        let acoesHtml = `
            <td>
                <button class="btn btn-blue" style="padding: 5px 10px; font-size: 12px; margin-right: 5px;" 
                    onclick="editarLancamento(${l.id})">Editar</button>
                <button class="btn btn-red" style="padding: 5px 10px; font-size: 12px;" onclick="excluirLancamento(${l.id})">Excluir</button>
            </td>
        `;
        tr.innerHTML = `
            <td>${tipoTag}</td>
            <td>${descStr}</td>
            <td>${serie}</td>
            <td>${tipoCons}</td>
            <td>${leitAnt}</td>
            <td>${leitAtual}</td>
            <td>${consumoStr}</td>
            <td style="font-weight: 600;">${formatCurrency(l.valor)}</td>
            ${acoesHtml}
        `;
        tbody.appendChild(tr);
    });
    
    // Atualiza o total
    const totalEl = document.getElementById('total-lancamentos');
    if (totalEl) {
        totalEl.textContent = formatCurrency(total);
    }
}

function cancelarEdicaoConsumo() {
    window.editLancamentoId = null;
    document.getElementById('imp-leitura-ant').value = '';
    document.getElementById('imp-leitura-atual').value = '';
    document.getElementById('btn-cancelar-consumo').style.display = 'none';
    carregarTabelaLancamentos(mesLancamentoInput.value, false);
}

function cancelarEdicaoComanda() {
    window.editLancamentoId = null;
    document.getElementById('cmd-nome').value = '';
    document.getElementById('cmd-tipo').value = '';
    document.getElementById('cmd-setor').value = '';
    document.getElementById('cmd-valor').value = '';
    document.getElementById('btn-cancelar-comanda').style.display = 'none';
    carregarTabelaLancamentos(mesLancamentoInput.value, false);
}

window.editarLancamento = function (id) {
    let l = window.rascunhoLancamentos.find(x => x.id === id);
    if (!l) return;
    
    // Cancela qualquer edição em andamento antes de iniciar outra
    cancelarEdicaoConsumo();
    cancelarEdicaoComanda();

    window.editLancamentoId = l.id;
    carregarTabelaLancamentos(mesLancamentoInput.value, false); // esconde a linha

    if (l.tipo === 'consumo') {
        selectImpressora.value = l.impressora_id;
        document.getElementById('imp-leitura-ant').value = l.leitura_anterior;
        document.getElementById('imp-leitura-atual').value = l.leitura_atual;
        document.getElementById('btn-cancelar-consumo').style.display = 'inline-flex';
        showToast("Formulário de Impressora em modo de edição.", "info");
    } else {
        document.getElementById('cmd-nome').value = l.nome_comanda;
        document.getElementById('cmd-tipo').value = l.tipo_consumo;
        document.getElementById('cmd-setor').value = l.setor;
        document.getElementById('cmd-valor').value = parseFloat(l.valor).toFixed(2).replace('.', ',');
        document.getElementById('btn-cancelar-comanda').style.display = 'inline-flex';
        showToast("Formulário de Comanda em modo de edição.", "info");
    }
}

window.excluirLancamento = function (id) {
    if (confirm("Deseja excluir este lançamento temporário?")) {
        window.rascunhoLancamentos = window.rascunhoLancamentos.filter(x => x.id !== id);
        carregarTabelaLancamentos(mesLancamentoInput.value, false);
        showToast("Excluído com sucesso");
    }
}

// ==========================================
// TELA: HISTÓRICO
// ==========================================

const mesHistoricoInput = document.getElementById('mes-historico');

async function initHistorico() {
    mesHistoricoInput.addEventListener('change', carregarDadosHistorico);

    document.getElementById('btn-export-pdf').addEventListener('click', async () => {
        let mes = mesHistoricoInput.value;
        if (!mes) return showToast("Selecione um mês primeiro.", "error");

        let lancamentos = await eel.carregar_historico_mes(mes)();
        if (!lancamentos || lancamentos.length === 0) {
            return showToast("Não há lançamentos finalizados para este mês.", "error");
        }

        let res = await eel.imprimir_relatorio(mes)();
        if (res.sucesso) {
            showToast("Relatório aberto para impressão!");
        } else {
            showToast("Erro ao imprimir: " + res.erro, "error");
        }
    });

    document.getElementById('btn-export-excel').addEventListener('click', async () => {
        let mes = mesHistoricoInput.value;
        if (!mes) return showToast("Selecione um mês primeiro.", "error");

        let lancamentos = await eel.carregar_historico_mes(mes)();
        if (!lancamentos || lancamentos.length === 0) {
            return showToast("Não há lançamentos finalizados para este mês.", "error");
        }

        let path = await eel.pedir_caminho_salvar('.xlsx', `Relatorio_SRI_${mes}.xlsx`)();
        if (path) {
            let res = await eel.exportar_excel(mes, path)();
            if (res.sucesso) showToast("Excel gerado com sucesso!");
            else showToast("Erro: " + res.erro, "error");
        }
    });
}

async function carregarDadosHistorico() {
    let mes = mesHistoricoInput.value;
    if (!mes) return;

    // Resumo
    let resumo = await eel.get_resumo_mes(mes)();
    document.getElementById('resumo-imp').textContent = formatCurrency(resumo.total_impressoras);
    document.getElementById('resumo-cmd').textContent = formatCurrency(resumo.total_comandas);
    document.getElementById('resumo-pag').textContent = parseInt(resumo.total_paginas);
    document.getElementById('resumo-total').textContent = formatCurrency(resumo.total_geral);

    // Tabela
    let lancamentos = await eel.carregar_historico_mes(mes)();
    const tbody = document.querySelector('#tabela-historico tbody');
    tbody.innerHTML = '';

    lancamentos.forEach(l => {
        let isConsumo = l.tipo === 'consumo';
        let tipoTag = isConsumo
            ? '<span class="tag tag-blue">Consumo</span>'
            : '<span class="tag tag-green">Comanda</span>';

        let descricao = l.tipo === 'consumo' ? (l.impressora_nome || '-') : (l.nome_comanda || '-');
        let tipoConsumo = l.tipo === 'consumo' ? "-" : (l.tipo_consumo || '-');
        let setor = l.setor || '-';
        let serie = l.tipo === 'consumo' ? (l.codigo_serie || '-') : "-";
        let l_ant = l.tipo === 'consumo' ? (l.leitura_anterior || '-') : "-";
        let l_atual = l.tipo === 'consumo' ? (l.leitura_atual || '-') : "-";
        let consumo = l.tipo === 'consumo' ? (l.diferenca_paginas || '-') : "-";
        let custo = formatCurrency(l.valor);

        let tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${tipoTag}</td>
            <td>${descricao}</td>
            <td>${tipoConsumo}</td>
            <td>${setor}</td>
            <td>${serie}</td>
            <td>${l_ant}</td>
            <td>${l_atual}</td>
            <td>${consumo}</td>
            <td style="font-weight: 600;">${custo}</td>
        `;
        tbody.appendChild(tr);
    });
}

document.getElementById('btn-excluir-mes-historico').addEventListener('click', () => {
    let mes = mesHistoricoInput.value;
    if (!mes) return showToast("Selecione um mês", "error");
    
    showConfirm(
        "Excluir Lançamento do Mês",
        "ATENÇÃO: Você está prestes a excluir TODOS os registros deste mês do histórico. Esta ação não pode ser desfeita.",
        async () => {
            let res = await eel.excluir_historico_mes(mes)();
            if (res.sucesso) {
                showToast("Lançamento do mês excluído do histórico com sucesso!");
                carregarDadosHistorico();
                carregarDadosLancamentos();
            } else {
                showToast(res.erro, "error");
            }
        },
        "btn-red", "Excluir Histórico"
    );
});

// ==========================================
// TELA: CONFIGURAÇÕES
// ==========================================

async function initConfiguracoes() {
    // Valor Página
    document.getElementById('btn-salvar-valor').addEventListener('click', async () => {
        let val = document.getElementById('cfg-valor-pagina').value;
        let res = await eel.salvar_valor_pagina(val)();
        if (res.sucesso) showToast("Valor atualizado!");
        else showToast(res.erro, "error");
    });

    // Impressoras
    document.getElementById('btn-salvar-cfg-imp').addEventListener('click', async () => {
        let nome = document.getElementById('cfg-imp-nome').value;
        let codigo = document.getElementById('cfg-imp-codigo').value;
        let setor = document.getElementById('cfg-imp-setor').value;
        let id = document.getElementById('cfg-imp-id').value;

        let res = await eel.salvar_impressora(nome, codigo, setor, id ? parseInt(id) : null)();
        if (res.sucesso) {
            showToast("Impressora salva com sucesso!");
            cancelEditImp();
            carregarTabelaConfigImp();
        } else {
            showToast(res.erro, "error");
        }
    });

    document.getElementById('btn-cancel-cfg-imp').addEventListener('click', cancelEditImp);

    // Limpeza de Banco
    document.getElementById('btn-abrir-modal-limpeza').addEventListener('click', () => {
        if (!window.isAdmin) return; // Fallback
        document.getElementById('modal-confirm-text').value = '';
        document.getElementById('modal-check').checked = false;
        document.getElementById('modal-limpeza').showModal();
    });

    document.getElementById('btn-close-modal').addEventListener('click', () => {
        document.getElementById('modal-limpeza').close();
    });

    document.getElementById('btn-cancel-modal').addEventListener('click', () => {
        document.getElementById('modal-limpeza').close();
    });

    document.getElementById('btn-confirm-limpeza').addEventListener('click', async () => {
        const conf = document.getElementById('modal-confirm-text').value;
        const check = document.getElementById('modal-check').checked;

        if (!check) return showToast("Marque a caixa de confirmação.", "error");

        let res = await eel.limpar_banco(conf)();
        if (res.sucesso) {
            showToast("Banco de dados limpo com sucesso!");
            setTimeout(() => location.reload(), 1500);
        } else {
            showToast(res.erro, "error");
        }
    });
}

window.editImpId = null;

function cancelEditImp() {
    window.editImpId = null;
    document.getElementById('cfg-imp-nome').value = '';
    document.getElementById('cfg-imp-codigo').value = '';
    document.getElementById('cfg-imp-setor').value = '';
    document.getElementById('cfg-imp-id').value = '';
    document.getElementById('btn-cancel-cfg-imp').style.display = 'none';
    carregarTabelaConfigImp();
}

window.editImp = function (id, nome, codigo, setor) {
    cancelEditImp();
    window.editImpId = id;
    document.getElementById('cfg-imp-nome').value = nome;
    document.getElementById('cfg-imp-codigo').value = codigo;
    document.getElementById('cfg-imp-setor').value = setor;
    document.getElementById('cfg-imp-id').value = id;
    document.getElementById('btn-cancel-cfg-imp').style.display = 'inline-flex';
    carregarTabelaConfigImp();
}

window.delImp = async function (id) {
    showConfirm("Excluir Impressora", "Deseja realmente excluir esta impressora?", async () => {
        let res = await eel.excluir_impressora(id)();
        if (res.sucesso) {
            showToast("Impressora excluída com sucesso!", "success");
            carregarTabelaConfigImp();
        } else {
            showToast("Erro: " + res.erro, "error");
        }
    }, "btn-red", "Excluir");
}

async function carregarTabelaConfigImp() {
    let impressoras = await eel.get_impressoras()();
    const tbody = document.querySelector('#tabela-cfg-imp tbody');
    tbody.innerHTML = '';
    let setores = [...new Set(impressoras.map(i => i.setor))].sort();
    
    const editSetor = document.getElementById('edit-hist-setor');
    if (editSetor) {
        editSetor.innerHTML = '<option value="">Selecione um Setor</option>';
        setores.forEach(s => {
            let opt = document.createElement('option');
            opt.value = s;
            opt.textContent = s;
            editSetor.appendChild(opt);
        });
    }

    impressoras.forEach(imp => {
        if (window.editImpId === imp.id) return;
        
        let tr = document.createElement('tr');
        
        let acoesHtml = window.isAdmin ? `
            <button class="btn btn-blue" style="padding: 5px 10px; font-size: 12px; margin-right: 5px;" 
                onclick="editImp(${imp.id}, '${imp.nome}', '${imp.codigo_serie}', '${imp.setor}')">Editar</button>
            <button class="btn btn-red" style="padding: 5px 10px; font-size: 12px;" 
                onclick="delImp(${imp.id})">Excluir</button>
        ` : '<span style="color:#aaa;">Bloqueado</span>';

        tr.innerHTML = `
            <td>${imp.nome}</td>
            <td>${imp.codigo_serie}</td>
            <td>${imp.setor}</td>
            <td>${acoesHtml}</td>
        `;
        tbody.appendChild(tr);
    });
}

async function carregarDadosConfiguracoes() {
    let valor = await eel.get_valor_pagina()();
    document.getElementById('cfg-valor-pagina').value = valor.toFixed(2).replace('.', ',');
    carregarTabelaConfigImp();
    updateAdminUI();
}

// ==========================================
// MODO ADMINISTRADOR - Lógica de UI (Caps Lock / Olho)
// ==========================================
const inputAdminSenha = document.getElementById('input-admin-senha');
const btnToggleSenha = document.getElementById('btn-toggle-senha');
const iconToggleSenha = document.getElementById('icon-toggle-senha');
const capslockWarning = document.getElementById('capslock-warning');

const eyeOpenSVG = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>`;
const eyeClosedSVG = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>`;

// Mostrar/Ocultar Senha
if (btnToggleSenha && inputAdminSenha) {
    btnToggleSenha.addEventListener('click', () => {
        if (inputAdminSenha.type === 'password') {
            inputAdminSenha.type = 'text';
            iconToggleSenha.innerHTML = eyeClosedSVG;
        } else {
            inputAdminSenha.type = 'password';
            iconToggleSenha.innerHTML = eyeOpenSVG;
        }
    });
}

// Verificação de Caps Lock
if (inputAdminSenha && capslockWarning) {
    const checkCapsLock = (e) => {
        if (e.getModifierState && e.getModifierState('CapsLock')) {
            capslockWarning.style.display = 'block';
        } else {
            capslockWarning.style.display = 'none';
        }
    };
    inputAdminSenha.addEventListener('keyup', checkCapsLock);
    inputAdminSenha.addEventListener('keydown', checkCapsLock);
    inputAdminSenha.addEventListener('mousedown', checkCapsLock);
}

// Modal Admin Senha Lógica
document.getElementById('btn-toggle-admin').addEventListener('click', () => {
    if (window.isAdmin) {
        window.isAdmin = false;
        updateAdminUI();
        showToast("Modo Administrador desativado.", "info");
    } else {
        document.getElementById('input-admin-senha').value = '';
        
        // Reseta o input para tipo password e restaura o ícone padrão
        if (inputAdminSenha && iconToggleSenha) {
            inputAdminSenha.type = 'password';
            iconToggleSenha.innerHTML = eyeOpenSVG;
        }
        if (capslockWarning) capslockWarning.style.display = 'none';

        document.getElementById('modal-admin-senha').showModal();
    }
});

document.getElementById('btn-close-admin-senha').addEventListener('click', () => {
    document.getElementById('modal-admin-senha').close();
});
document.getElementById('btn-cancel-admin-senha').addEventListener('click', () => {
    document.getElementById('modal-admin-senha').close();
});
document.getElementById('btn-confirm-admin-senha').addEventListener('click', async () => {
    const pwd = document.getElementById('input-admin-senha').value;
    if (!pwd) return showToast("Digite a senha!", "error");
    
    let res = await eel.verificar_senha(pwd)();
    if (res.valido) {
        window.isAdmin = true;
        updateAdminUI();
        document.getElementById('modal-admin-senha').close();
        showToast("Modo Administrador ativado!", "success");
    } else {
        showToast("Senha incorreta!", "error");
    }
});


// ==========================================
// INICIALIZAÇÃO
// ==========================================
window.onload = () => {
    initLancamentos();
    initHistorico();
    initConfiguracoes();
};
