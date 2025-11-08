// Використовуємо глобальну конфігурацію або fallback
const getApiBaseUrl = () => window.API_BASE_URL || 'http://localhost:8000';

// Елементи DOM
const tasksList = document.getElementById('tasksList');
const refreshBtn = document.getElementById('refreshBtn');
const filterBtns = document.querySelectorAll('.filter-btn');
const searchInput = document.getElementById('searchInput');

// Стан додатку
let currentFilter = '';
let allTasks = [];

// Ініціалізація
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

function initializeApp() {
    if (sessionStorage.getItem('redirecting') === 'true') {
        return;
    }

    if (typeof authManager === 'undefined' || !authManager.getToken) {
        setTimeout(initializeApp, 100);
        return;
    }

    if (window.location.pathname.includes('login.html')) {
        return;
    }

    if (!authManager.isAuthenticated()) {
        sessionStorage.setItem('redirecting', 'true');
        setTimeout(() => {
            sessionStorage.removeItem('redirecting');
            window.location.replace('login.html');
        }, 50);
        return;
    }

    sessionStorage.removeItem('redirecting');

    updateUserInfo();
    loadTasks();
    loadStats();
    setupEventListeners();
}

function updateUserInfo() {
    const user = authManager.getUser();
    if (user) {
        const userInfo = document.getElementById('userInfo');
        if (userInfo) {
            userInfo.textContent = `Вітаємо, ${user.username}!`;
        }
    }
}

function setupEventListeners() {
    if (refreshBtn) {
        refreshBtn.addEventListener('click', () => {
            loadTasks();
            loadStats();
        });
    }

    // Фільтри
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentFilter = btn.dataset.status || '';
            loadTasks();
        });
    });

    // Пошук з debounce
    if (searchInput) {
        let searchTimeout;
        searchInput.addEventListener('input', () => {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                loadTasks();
            }, 500);
        });
    }

    // Слухаємо події оновлення від інших сторінок
    if (typeof SharedState !== 'undefined') {
        SharedState.onEvent(SharedState.EVENTS.TASK_CREATED, () => {
            loadTasks();
            loadStats();
        });

        SharedState.onEvent(SharedState.EVENTS.TASK_UPDATED, () => {
            loadTasks();
            loadStats();
        });

        SharedState.onEvent(SharedState.EVENTS.TASK_DELETED, () => {
            loadTasks();
            loadStats();
        });
    }
}

// Завантаження задач
async function loadTasks() {
    try {
        if (!authManager.isAuthenticated()) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        const params = new URLSearchParams();
        if (currentFilter && currentFilter.trim() !== '') {
            params.append('status', currentFilter);
        }

        const queryString = params.toString();
        const url = `${getApiBaseUrl()}/api/tasks/todo${queryString ? '?' + queryString : ''}`;

        const response = await fetch(url, {
            headers: authManager.getAuthHeaders()
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        if (!response.ok) {
            const errorText = await response.text();
            console.error('Error response:', response.status, errorText);
            throw new Error('Помилка завантаження задач');
        }

        allTasks = await response.json();

        if (!Array.isArray(allTasks)) {
            console.error('Expected array but got:', typeof allTasks, allTasks);
            allTasks = [];
        }

        // Фільтрація по пошуку на клієнті
        let filteredTasks = allTasks;
        if (searchInput && searchInput.value.trim() !== '') {
            const searchTerm = searchInput.value.trim().toLowerCase();
            filteredTasks = allTasks.filter(task =>
                task.title.toLowerCase().includes(searchTerm) ||
                (task.description && task.description.toLowerCase().includes(searchTerm))
            );
        }

        displayTasks(filteredTasks);
    } catch (error) {
        showError('Не вдалося завантажити задачі.');
        console.error('Error loading tasks:', error);
    }
}

// Завантаження статистики
async function loadStats() {
    try {
        if (!authManager.isAuthenticated()) {
            return;
        }

        const response = await fetch(`${getApiBaseUrl()}/api/tasks/todo`, {
            headers: authManager.getAuthHeaders()
        });

        if (response.status === 401) {
            return;
        }

        if (!response.ok) throw new Error('Помилка завантаження статистики');

        const tasks = await response.json();
        const stats = {
            total: tasks.length,
            by_status: {
                pending: tasks.filter(t => t.status === 'pending').length,
                in_progress: tasks.filter(t => t.status === 'in_progress').length,
                completed: tasks.filter(t => t.status === 'completed').length
            }
        };

        updateStats(stats);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Оновлення статистики
function updateStats(stats) {
    const totalEl = document.getElementById('totalTasks');
    const pendingEl = document.getElementById('pendingTasks');
    const inProgressEl = document.getElementById('inProgressTasks');
    const completedEl = document.getElementById('completedTasks');

    if (totalEl) totalEl.textContent = stats.total;
    if (pendingEl) pendingEl.textContent = stats.by_status.pending;
    if (inProgressEl) inProgressEl.textContent = stats.by_status.in_progress;
    if (completedEl) completedEl.textContent = stats.by_status.completed;
}

// Відображення задач
function displayTasks(tasks) {
    if (!tasksList) {
        console.error('tasksList element not found');
        return;
    }

    if (tasks.length === 0) {
        tasksList.innerHTML = '<div class="empty-state">Немає призначених вам завдань</div>';
        return;
    }

    const tasksHtml = tasks.map(task => createTaskCard(task)).join('');
    tasksList.innerHTML = tasksHtml;

    // Додаємо обробники подій
    tasks.forEach(task => {
        const taskCard = tasksList.querySelector(`[data-task-id="${task.id}"]`);
        if (taskCard) {
            const editBtn = taskCard.querySelector('.btn-edit');
            const deleteBtn = taskCard.querySelector('.btn-delete');

            if (editBtn) {
                editBtn.addEventListener('click', () => openEditModal(task));
            }

            if (deleteBtn) {
                deleteBtn.addEventListener('click', () => handleDeleteTask(task.id));
            }
        }
    });
}

// Створення картки задачі
function createTaskCard(task) {
    const statusLabels = {
        pending: 'Очікує',
        in_progress: 'В роботі',
        completed: 'Завершено'
    };
    const priorityLabels = {
        low: 'Низький',
        medium: 'Середній',
        high: 'Високий'
    };

    const createdDate = new Date(task.created_at).toLocaleDateString('uk-UA');
    const dueDate = task.due_date ? new Date(task.due_date).toLocaleDateString('uk-UA') : null;
    const isOverdue = dueDate && new Date(task.due_date) < new Date() && task.status !== 'completed';
    const overdueClass = isOverdue ? 'overdue' : '';

    const tagsHtml = task.tags && task.tags.length > 0
        ? `<div class="task-tags">${task.tags.map(tag => `<span class="tag">${escapeHtml(tag.name)}</span>`).join('')}</div>`
        : '';

    const categoryBadge = task.category
        ? `<span class="badge badge-category" style="background-color: ${task.category.color}">${escapeHtml(task.category.name)}</span>`
        : '';

    // Інформація про автора
    const ownerName = task.owner?.username || task.owner?.full_name || 'Невідомий';
    const ownerInfo = `<span class="task-author" title="Автор задачі">👤 Автор: ${escapeHtml(ownerName)}</span>`;

    return `
        <div class="task-card ${task.status} ${task.priority}-priority ${overdueClass}" data-task-id="${task.id}">
            <div class="task-header">
                <div class="task-title">${escapeHtml(task.title)}</div>
                <div class="task-actions">
                    <button class="btn btn-primary btn-sm btn-edit">✏️ Редагувати</button>
                    <button class="btn btn-danger btn-sm btn-delete">🗑️ Видалити</button>
                </div>
            </div>
            ${task.description ? `<div class="task-description">${escapeHtml(task.description)}</div>` : ''}
            ${tagsHtml}
            <div class="task-meta">
                <span class="badge badge-status ${task.status}">${statusLabels[task.status]}</span>
                <span class="badge badge-priority ${task.priority}">${priorityLabels[task.priority]}</span>
                ${categoryBadge}
                <span class="task-date">Створено: ${createdDate}</span>
                ${ownerInfo}
                ${dueDate ? `<span class="task-date ${overdueClass}">Термін: ${dueDate}</span>` : ''}
            </div>
        </div>
    `;
}

// Відкриття модального вікна редагування
function openEditModal(task) {
    const modal = document.getElementById('editModal');
    if (!modal) {
        // Створюємо модальне вікно якщо його немає
        createEditModal();
    }

    document.getElementById('editTaskId').value = task.id;
    document.getElementById('editTitle').value = task.title;
    document.getElementById('editDescription').value = task.description || '';
    document.getElementById('editStatus').value = task.status;
    document.getElementById('editPriority').value = task.priority;
    document.getElementById('editDueDate').value = task.due_date ? task.due_date.split('T')[0] : '';
    document.getElementById('editAssignedEmail').value = task.assigned_to_user?.email || '';

    document.getElementById('editModal').style.display = 'block';
}

// Створення модального вікна редагування
function createEditModal() {
    const modal = document.createElement('div');
    modal.id = 'editModal';
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <span class="close">&times;</span>
            <h2>Редагувати задачу</h2>
            <form id="editForm">
                <input type="hidden" id="editTaskId">
                <div class="form-group">
                    <label for="editTitle">Назва *</label>
                    <input type="text" id="editTitle" required maxlength="200">
                </div>
                <div class="form-group">
                    <label for="editDescription">Опис</label>
                    <textarea id="editDescription" rows="3" maxlength="1000"></textarea>
                </div>
                <div class="form-group">
                    <label for="editStatus">Статус</label>
                    <select id="editStatus">
                        <option value="pending">Очікує</option>
                        <option value="in_progress">В роботі</option>
                        <option value="completed">Завершено</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="editPriority">Пріоритет</label>
                    <select id="editPriority">
                        <option value="low">Низький</option>
                        <option value="medium">Середній</option>
                        <option value="high">Високий</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="editDueDate">Термін виконання</label>
                    <input type="date" id="editDueDate">
                </div>
                <div class="form-group">
                    <label for="editAssignedEmail">Призначити користувачу (email)</label>
                    <input type="email" id="editAssignedEmail" placeholder="user@example.com">
                    <small style="color: var(--text-secondary); font-size: 0.875rem;">Введіть email для призначення або залиште порожнім для скасування</small>
                </div>
                <div class="form-actions">
                    <button type="submit" class="btn btn-primary">Зберегти</button>
                    <button type="button" class="btn btn-secondary" id="cancelEdit">Скасувати</button>
                </div>
            </form>
        </div>
    `;
    document.body.appendChild(modal);

    // Обробники подій
    const closeBtn = modal.querySelector('.close');
    const cancelBtn = modal.querySelector('#cancelEdit');
    const editForm = modal.querySelector('#editForm');

    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            modal.style.display = 'none';
        });
    }

    if (cancelBtn) {
        cancelBtn.addEventListener('click', () => {
            modal.style.display = 'none';
        });
    }

    if (editForm) {
        editForm.addEventListener('submit', handleUpdateTask);
    }

    // Закриття при кліку поза модальним вікном
    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
}

// Оновлення задачі
async function handleUpdateTask(e) {
    e.preventDefault();

    const taskId = document.getElementById('editTaskId').value;
    const assignedEmail = document.getElementById('editAssignedEmail').value.trim();

    const taskData = {
        title: document.getElementById('editTitle').value,
        description: document.getElementById('editDescription').value,
        status: document.getElementById('editStatus').value,
        priority: document.getElementById('editPriority').value,
        due_date: document.getElementById('editDueDate').value || null
    };

    if (assignedEmail) {
        taskData.assigned_to_email = assignedEmail;
    } else {
        taskData.assigned_to_email = '';
    }

    try {
        const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}`, {
            method: 'PUT',
            headers: {
                ...authManager.getAuthHeaders(),
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(taskData)
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Помилка оновлення задачі');
        }

        document.getElementById('editModal').style.display = 'none';
        showSuccess('Задачу оновлено успішно!');

        loadTasks();
        loadStats();

        // Повідомляємо інші сторінки про зміни
        if (typeof SharedState !== 'undefined') {
            SharedState.emitEvent(SharedState.EVENTS.TASK_UPDATED, { taskId });
        }
    } catch (error) {
        showError('Не вдалося оновити задачу: ' + error.message);
        console.error('Error updating task:', error);
    }
}

// Видалення задачі
async function handleDeleteTask(taskId) {
    if (!confirm('Ви впевнені, що хочете видалити цю задачу?')) {
        return;
    }

    try {
        const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}`, {
            method: 'DELETE',
            headers: authManager.getAuthHeaders()
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        if (!response.ok) {
            throw new Error('Помилка видалення задачі');
        }

        showSuccess('Задачу видалено успішно!');

        loadTasks();
        loadStats();

        // Повідомляємо інші сторінки про зміни
        if (typeof SharedState !== 'undefined') {
            SharedState.emitEvent(SharedState.EVENTS.TASK_DELETED, { taskId });
        }
    } catch (error) {
        showError('Не вдалося видалити задачу: ' + error.message);
        console.error('Error deleting task:', error);
    }
}

// Утиліти
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showSuccess(message) {
    const messageEl = document.createElement('div');
    messageEl.className = 'message success';
    messageEl.textContent = message;
    messageEl.style.cssText = 'position: fixed; top: 20px; right: 20px; background: #10b981; color: white; padding: 1rem; border-radius: 0.5rem; z-index: 10000;';
    document.body.appendChild(messageEl);
    setTimeout(() => messageEl.remove(), 3000);
}

function showError(message) {
    const messageEl = document.createElement('div');
    messageEl.className = 'message error';
    messageEl.textContent = message;
    messageEl.style.cssText = 'position: fixed; top: 20px; right: 20px; background: #ef4444; color: white; padding: 1rem; border-radius: 0.5rem; z-index: 10000;';
    document.body.appendChild(messageEl);
    setTimeout(() => messageEl.remove(), 5000);
}

// Глобальна функція для оновлення
window.refreshTodoTasks = function () {
    loadTasks();
    loadStats();
};

