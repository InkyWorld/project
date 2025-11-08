// Використовуємо глобальну конфігурацію або fallback
const getApiBaseUrl = () => window.API_BASE_URL || 'http://localhost:8000';

// Storage key для подій (використовуємо той самий що і в shared_state.js)
// Не оголошуємо як const, щоб уникнути конфлікту з shared_state.js
const STORAGE_KEY = 'task_manager_events';

// Функція перевірки авторизації
function checkAuthentication() {
    // Перевіряємо чи не вже виконується редирект
    if (sessionStorage.getItem('redirecting') === 'true') {
        return false;
    }

    if (typeof authManager === 'undefined' || !authManager.isAuthenticated()) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        sessionStorage.setItem('redirecting', 'true');
        setTimeout(() => {
            sessionStorage.removeItem('redirecting');
            window.location.replace('login.html');
        }, 50);
        return false;
    }

    // Користувач авторизований - очищаємо флаг редиректу
    sessionStorage.removeItem('redirecting');
    return true;
}

let kanbanTasks = { pending: [], in_progress: [], completed: [] };

document.addEventListener('DOMContentLoaded', () => {
    // Очищаємо флаг редиректу при завантаженні сторінки
    sessionStorage.removeItem('redirecting');

    // Перевіряємо авторизацію після завантаження DOM з невеликою затримкою
    setTimeout(() => {
        if (!checkAuthentication()) {
            return; // Якщо не авторизовано, редирект вже виконано
        }

        updateUserInfo();

        // Функція для оновлення дошки
        const refreshBoard = async () => {
            try {
                await loadKanbanBoard();
                setupDragAndDrop();
            } catch (error) {
                console.error('Error refreshing board:', error);
            }
        };

        // Завантажити дошку при ініціалізації
        refreshBoard();

        // Автоматичне оновлення кожні 5 секунд
        const autoRefreshInterval = setInterval(() => {
            if (authManager.isAuthenticated()) {
                refreshBoard();
            } else {
                clearInterval(autoRefreshInterval);
            }
        }, 5000);

        // Слухаємо події оновлення від інших сторінок
        if (typeof SharedState !== 'undefined') {
            SharedState.onEvent(SharedState.EVENTS.TASK_CREATED, () => {
                refreshBoard();
            });

            SharedState.onEvent(SharedState.EVENTS.TASK_UPDATED, () => {
                refreshBoard();
            });

            SharedState.onEvent(SharedState.EVENTS.TASK_DELETED, () => {
                refreshBoard();
            });

            SharedState.onEvent(SharedState.EVENTS.REFRESH_KANBAN, () => {
                refreshBoard();
            });
        }

        // Додати обробник для storage events (для синхронізації між вкладками)
        window.addEventListener('storage', (e) => {
            if (e.key === STORAGE_KEY || e.key === 'task_manager_events') {
                refreshBoard();
            }
        });

        // Додати періодичну перевірку localStorage для надійності (якщо події не спрацювали)
        let lastRefresh = Date.now();
        const eventCheckInterval = setInterval(() => {
            try {
                const events = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
                if (events.length > 0) {
                    const latestEvent = events[events.length - 1];
                    // Якщо остання подія була менше ніж 10 секунд тому, оновити дошку
                    if (latestEvent.timestamp > lastRefresh - 10000) {
                        lastRefresh = Date.now();
                        refreshBoard();
                    }
                }
            } catch (error) {
                console.error('Error checking events:', error);
            }
        }, 3000); // Перевіряти кожні 3 секунди

        // Зберегти інтервал для можливості очищення
        if (!window._kanbanIntervals) {
            window._kanbanIntervals = [];
        }
        window._kanbanIntervals.push(eventCheckInterval);

        // Експортуємо функцію оновлення для можливості виклику вручну
        window.refreshKanbanBoard = refreshBoard;
    }, 100);
});

function updateUserInfo() {
    const user = authManager.getUser();
    if (user) {
        document.getElementById('userInfo').textContent = `Вітаємо, ${user.username}!`;
    }
}

async function loadKanbanBoard() {
    try {
        const apiUrl = getApiBaseUrl();
        const response = await fetch(`${apiUrl}/api/kanban/board`, {
            headers: authManager.getAuthHeaders()
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.replace('login.html');
            return;
        }

        if (!response.ok) {
            const errorText = await response.text();
            console.error('Error response:', response.status, errorText);
            throw new Error('Помилка завантаження дошки');
        }

        kanbanTasks = await response.json();

        // Приховати індикатор завантаження та показати дошку
        const loadingEl = document.getElementById('kanbanLoading');
        const boardEl = document.getElementById('kanbanBoard');
        if (loadingEl) loadingEl.style.display = 'none';
        if (boardEl) boardEl.style.display = 'grid';

        renderKanbanBoard();
        return Promise.resolve();
    } catch (error) {
        console.error('Error loading kanban board:', error);
        showError('Не вдалося завантажити канбан-дошку: ' + error.message);
        return Promise.reject(error);
    }
}

function renderKanbanBoard() {
    const statusMap = {
        'pending': { containerId: 'pendingTasks', countId: 'pendingCount' },
        'in_progress': { containerId: 'inProgressTasks', countId: 'inProgressCount' },
        'completed': { containerId: 'completedTasks', countId: 'completedCount' }
    };

    Object.entries(statusMap).forEach(([status, ids]) => {
        const container = document.getElementById(ids.containerId);
        const countEl = document.getElementById(ids.countId);

        if (!container) return;

        const tasks = kanbanTasks[status] || [];
        if (countEl) {
            countEl.textContent = tasks.length;
        }

        container.innerHTML = tasks.map(task => createKanbanTask(task)).join('');

        // Add event listeners for task clicks
        tasks.forEach(task => {
            const taskEl = container.querySelector(`[data-task-id="${task.id}"]`);
            if (taskEl) {
                taskEl.addEventListener('click', () => openTaskDetails(task));
                // Зберігаємо початковий статус для drag & drop
                taskEl.dataset.originalStatus = status;
            }
        });
    });
}

function createKanbanTask(task) {
    const priorityLabels = { low: 'Низький', medium: 'Середній', high: 'Високий' };
    const priorityColors = { low: '#10b981', medium: '#f59e0b', high: '#ef4444' };

    const dueDate = task.due_date ? new Date(task.due_date).toLocaleDateString('uk-UA') : null;
    const isOverdue = dueDate && new Date(task.due_date) < new Date() && task.status !== 'completed';

    // Інформація про автора
    const ownerName = task.owner?.username || task.owner?.full_name || 'Невідомий';
    const ownerInfo = task.owner ? `<span title="Автор: ${escapeHtml(ownerName)}" style="font-size: 0.7rem;">👤 ${escapeHtml(ownerName)}</span>` : '';

    // Інформація про призначеного користувача
    const assignedInfo = task.assigned_to_user ?
        `<span title="Призначено: ${escapeHtml(task.assigned_to_user.username || task.assigned_to_user.full_name || 'Невідомий')}" style="font-size: 0.7rem;">✅ ${escapeHtml(task.assigned_to_user.username || task.assigned_to_user.full_name || 'Призначено')}</span>` :
        '';

    return `
        <div class="kanban-task-item ${task.priority}-priority" 
             data-task-id="${task.id}" 
             draggable="true"
             style="border-left-color: ${priorityColors[task.priority]}">
            <div style="font-weight: 600; margin-bottom: 0.5rem;">${escapeHtml(task.title)}</div>
            ${task.description ? `<div style="font-size: 0.875rem; color: var(--text-secondary); margin-bottom: 0.5rem;">${escapeHtml(task.description.substring(0, 100))}${task.description.length > 100 ? '...' : ''}</div>` : ''}
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; font-size: 0.75rem; margin-bottom: 0.5rem;">
                <span class="badge badge-priority ${task.priority}">${priorityLabels[task.priority]}</span>
                ${dueDate ? `<span style="color: ${isOverdue ? '#ef4444' : 'var(--text-secondary)'};">📅 ${dueDate}</span>` : ''}
            </div>
            ${ownerInfo || assignedInfo ? `
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; font-size: 0.7rem; color: var(--text-secondary); border-top: 1px solid var(--border-color); padding-top: 0.5rem; margin-top: 0.5rem;">
                ${ownerInfo}
                ${assignedInfo}
            </div>
            ` : ''}
        </div>
    `;
}

function setupDragAndDrop() {
    // Спочатку очищаємо старі обробники подій
    const columns = document.querySelectorAll('.kanban-column-tasks');

    // Функція для обробки dragover
    const handleDragOver = (e) => {
        e.preventDefault();
        e.stopPropagation();
        const dragging = document.querySelector('.dragging');
        if (dragging && e.currentTarget) {
            const afterElement = getDragAfterElement(e.currentTarget, e.clientY);
            if (afterElement == null) {
                e.currentTarget.appendChild(dragging);
            } else {
                e.currentTarget.insertBefore(dragging, afterElement);
            }
        }
    };

    // Функція для обробки drop
    const handleDrop = async (e) => {
        e.preventDefault();
        e.stopPropagation();
        const taskItem = document.querySelector('.dragging');
        if (!taskItem) return;

        const taskId = taskItem.dataset.taskId;
        const column = e.currentTarget.closest('.kanban-column');
        if (!column) return;

        const newStatus = column.dataset.status;
        const newPosition = Array.from(e.currentTarget.children).indexOf(taskItem);

        // Перевіряємо чи статус змінився (використовуємо збережений originalStatus)
        const oldStatus = taskItem.dataset.originalStatus;
        if (oldStatus === newStatus) {
            taskItem.classList.remove('dragging');
            return;
        }

        try {
            const apiUrl = getApiBaseUrl();
            const response = await fetch(`${apiUrl}/api/kanban/tasks/${taskId}/move?new_status=${newStatus}&new_position=${newPosition}`, {
                method: 'PATCH',
                headers: authManager.getAuthHeaders()
            });

            if (response.status === 401) {
                authManager.logout();
                window.location.replace('login.html');
                return;
            }

            if (!response.ok) {
                const error = await response.json().catch(() => ({ detail: 'Помилка переміщення задачі' }));
                throw new Error(error.detail || 'Помилка переміщення задачі');
            }

            taskItem.classList.remove('dragging');
            // Оновлюємо originalStatus перед перезавантаженням
            taskItem.dataset.originalStatus = newStatus;
            await loadKanbanBoard();
            showSuccess('Задачу успішно переміщено');
        } catch (error) {
            console.error('Error moving task:', error);
            showError(error.message || 'Не вдалося перемістити задачу');
            // Відновлюємо попередній стан
            await loadKanbanBoard();
        }
    };

    // Додаємо обробники подій для колонок
    columns.forEach(column => {
        column.addEventListener('dragover', handleDragOver);
        column.addEventListener('drop', handleDrop);
        column.addEventListener('dragenter', (e) => {
            e.preventDefault();
            e.currentTarget.classList.add('drag-over');
        });
        column.addEventListener('dragleave', (e) => {
            e.currentTarget.classList.remove('drag-over');
        });
    });

    // Обробники для задач
    document.addEventListener('dragstart', (e) => {
        if (e.target.classList.contains('kanban-task-item')) {
            e.target.classList.add('dragging');
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/html', e.target.innerHTML);
        }
    });

    document.addEventListener('dragend', (e) => {
        if (e.target.classList.contains('kanban-task-item')) {
            e.target.classList.remove('dragging');
            // Очищаємо клас drag-over з усіх колонок
            document.querySelectorAll('.kanban-column-tasks').forEach(col => {
                col.classList.remove('drag-over');
            });
        }
    });
}

// Допоміжна функція для визначення позиції після елемента
function getDragAfterElement(container, y) {
    const draggableElements = [...container.querySelectorAll('.kanban-task-item:not(.dragging)')];

    return draggableElements.reduce((closest, child) => {
        const box = child.getBoundingClientRect();
        const offset = y - box.top - box.height / 2;

        if (offset < 0 && offset > closest.offset) {
            return { offset: offset, element: child };
        } else {
            return closest;
        }
    }, { offset: Number.NEGATIVE_INFINITY }).element;
}

function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.className = 'success-message';
    successDiv.textContent = message;
    successDiv.style.cssText = `
        position: fixed;
        top: 1rem;
        right: 1rem;
        background: #10b981;
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;

    document.body.appendChild(successDiv);

    setTimeout(() => {
        successDiv.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => successDiv.remove(), 300);
    }, 3000);
}

function openTaskDetails(task) {
    // Redirect to main page with task opened
    window.location.href = `index.html?task=${task.id}`;
}

function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.textContent = message;
    errorDiv.style.position = 'fixed';
    errorDiv.style.top = '1rem';
    errorDiv.style.left = '50%';
    errorDiv.style.transform = 'translateX(-50%)';
    errorDiv.style.zIndex = '10000';

    document.body.appendChild(errorDiv);

    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

