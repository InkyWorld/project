// frontend/app.js

// Функція для отримання API URL (використовує глобальну змінну з config.js)
const getApiBaseUrl = () => window.API_BASE_URL || 'http://localhost:8000';

// Елементи DOM
const taskForm = document.getElementById('taskForm');
const tasksList = document.getElementById('tasksList');
const editModal = document.getElementById('editModal');
const editForm = document.getElementById('editForm');
const refreshBtn = document.getElementById('refreshBtn');
const filterBtns = document.querySelectorAll('.filter-btn');
const searchInput = document.getElementById('searchInput');
const sortSelect = document.getElementById('sortSelect');

// Стан додатку
let currentFilter = '';
let allTasks = [];
let categories = [];
let tags = [];

// Ініціалізація
document.addEventListener('DOMContentLoaded', () => {
    // Викликаємо ініціалізацію програми
    initializeApp();
});

/**
 * Головна функція ініціалізації.
 * Вона рекурсивно чекає, поки authManager не буде готовий,
 * а потім перевіряє автентифікацію.
 */
function initializeApp() {
    // Перевіряємо чи не вже виконується редирект
    if (sessionStorage.getItem('redirecting') === 'true') {
        return;
    }
    
    if (typeof authManager === 'undefined' || !authManager.getToken) {
        setTimeout(initializeApp, 100);
        return;
    }

    // Якщо користувач уже на login.html — не редіректимо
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

    // Користувач авторизований - очищаємо флаг редиректу якщо він був
    sessionStorage.removeItem('redirecting');
    
    updateUserInfo();
    loadCategories();
    loadTags();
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
    if (taskForm) {
        taskForm.addEventListener('submit', handleCreateTask);
    }
    if (editForm) {
        editForm.addEventListener('submit', handleUpdateTask);
    }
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

    // Пошук
    if (searchInput) {
        searchInput.addEventListener('input', debounce(() => {
            loadTasks();
        }, 500));
    }

    // Сортування
    if (sortSelect) {
        sortSelect.addEventListener('change', () => {
            loadTasks();
        });
    }

    // Модальне вікно
    const closeBtn = document.querySelector('.close');
    const cancelBtn = document.getElementById('cancelEdit');
    if (closeBtn) {
        closeBtn.addEventListener('click', closeModal);
    }
    if (cancelBtn) {
        cancelBtn.addEventListener('click', closeModal);
    }
    window.addEventListener('click', (e) => {
        if (editModal && e.target === editModal) {
            closeModal();
        }
    });
}

// Debounce для пошуку
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Завантаження категорій
async function loadCategories() {
    try {
        if (!authManager.isAuthenticated()) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }
        const response = await fetch(`${getApiBaseUrl()}/api/categories`, {
            headers: authManager.getAuthHeaders()
        });
        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }
        if (response.ok) {
            categories = await response.json();
            updateCategorySelects();
        }
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

// Завантаження тегів
async function loadTags() {
    try {
        if (!authManager.isAuthenticated()) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }
        const response = await fetch(`${getApiBaseUrl()}/api/tags`, {
            headers: authManager.getAuthHeaders()
        });
        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }
        if (response.ok) {
            tags = await response.json();
        }
    } catch (error) {
        console.error('Error loading tags:', error);
    }
}

function updateCategorySelects() {
    const selects = document.querySelectorAll('.category-select');
    selects.forEach(select => {
        const currentValue = select.value;
        select.innerHTML = '<option value="">Без категорії</option>';
        categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat.id;
            option.textContent = cat.name;
            if (currentValue === cat.id) {
                option.selected = true;
            }
            select.appendChild(option);
        });
    });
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
        if (searchInput?.value && searchInput.value.trim() !== '') {
            params.append('search', searchInput.value.trim());
        }
        if (sortSelect?.value && sortSelect.value.trim() !== '') {
            const [sortBy, order] = sortSelect.value.split('_');
            if (sortBy && order) {
                params.append('sort_by', sortBy);
                params.append('sort_order', order);
            }
        }

        const queryString = params.toString();
        const url = `${getApiBaseUrl()}/api/tasks${queryString ? '?' + queryString : ''}`;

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
        displayTasks(allTasks);
    } catch (error) {
        showError('Не вдалося завантажити задачі.');
        console.error('Error loading tasks:', error);
    }
}

// Завантаження статистики
async function loadStats() {
    try {
        if (!authManager.isAuthenticated()) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }
        const response = await fetch(`${getApiBaseUrl()}/api/tasks/stats/summary`, {
            headers: authManager.getAuthHeaders()
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        if (!response.ok) throw new Error('Помилка завантаження статистики');

        const stats = await response.json();
        updateStats(stats);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Оновлення статистики
function updateStats(stats) {
    document.getElementById('totalTasks').textContent = stats.total;
    document.getElementById('pendingTasks').textContent = stats.by_status.pending;
    document.getElementById('inProgressTasks').textContent = stats.by_status.in_progress;
    document.getElementById('completedTasks').textContent = stats.by_status.completed;

    if (stats.overdue !== undefined) {
        const overdueEl = document.getElementById('overdueTasks');
        if (overdueEl) {
            overdueEl.textContent = stats.overdue;
        }
    }
}

// Відображення задач
function displayTasks(tasks) {
    if (tasksList) {
        if (tasks.length === 0) {
            tasksList.innerHTML = '<div class="empty-state">Немає задач</div>';
            return;
        }

        tasksList.innerHTML = tasks.map(task => createTaskCard(task)).join('');

        // Додаємо обробники подій
        tasks.forEach(task => {
            const card = document.querySelector(`[data-task-id="${task.id}"]`);
            if (card) {
                card.querySelector('.btn-edit')?.addEventListener('click', () => openEditModal(task));
                card.querySelector('.btn-delete')?.addEventListener('click', () => handleDeleteTask(task.id));
            }
        });
    }
}

// Створення картки задачі
function createTaskCard(task) {
    const createdDate = new Date(task.created_at).toLocaleDateString('uk-UA');
    const dueDate = task.due_date ? new Date(task.due_date).toLocaleDateString('uk-UA') : null;
    const statusLabels = {
        'pending': 'Очікує',
        'in_progress': 'В роботі',
        'completed': 'Завершено'
    };
    const priorityLabels = {
        'low': 'Низький',
        'medium': 'Середній',
        'high': 'Високий'
    };

    const categoryBadge = task.category
        ? `<span class="badge badge-category" style="background: ${task.category.color}20; color: ${task.category.color};">${escapeHtml(task.category.name)}</span>`
        : '';

    const tagsHtml = task.tags && task.tags.length > 0
        ? `<div class="task-tags">${task.tags.map(tag => `<span class="badge badge-tag">${escapeHtml(tag.name)}</span>`).join('')}</div>`
        : '';

    const overdueClass = dueDate && new Date(task.due_date) < new Date() && task.status !== 'completed' ? 'overdue' : '';

    // Інформація про автора
    const ownerName = task.owner?.username || task.owner?.full_name || 'Невідомий';
    const ownerInfo = `<span class="task-author" title="Автор задачі">👤 Автор: ${escapeHtml(ownerName)}</span>`;
    
    // Інформація про призначеного користувача
    const assignedInfo = task.assigned_to_user ? 
        `<span class="task-assigned" title="Призначено користувачу">✅ Призначено: ${escapeHtml(task.assigned_to_user.username || task.assigned_to_user.full_name || 'Невідомий')}</span>` : 
        '';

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
                ${assignedInfo}
                ${dueDate ? `<span class="task-date ${overdueClass}">Термін: ${dueDate}</span>` : ''}
            </div>
        </div>
    `;
}

// Створення задачі
async function handleCreateTask(e) {
    if (!authManager.isAuthenticated()) {
        authManager.logout();
        window.location.href = 'login.html';
        return;
    }
    e.preventDefault();

    const formData = new FormData(e.target);
    const categoryValue = formData.get('category');

    const taskData = {
        title: formData.get('title'),
        description: formData.get('description') || null,
        priority: formData.get('priority') || 'medium',
        category_id: (categoryValue && categoryValue.trim() !== '') ? categoryValue : null
    };

    if (formData.get('due_date')) {
        taskData.due_date = new Date(formData.get('due_date')).toISOString();
    }

    // Додаємо призначення за email якщо вказано
    const assignedEmail = formData.get('assigned_to_email');
    if (assignedEmail && assignedEmail.trim() !== '') {
        taskData.assigned_to_email = assignedEmail.trim();
    }

    try {
        const response = await fetch(`${getApiBaseUrl()}/api/tasks`, {
            method: 'POST',
            headers: authManager.getAuthHeaders(),
            body: JSON.stringify(taskData)
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Помилка створення задачі');
        }

        const createdTask = await response.json();

        taskForm.reset();

        // Очистити фільтр, щоб нова задача відобразилась
        if (currentFilter) {
            filterBtns.forEach(b => b.classList.remove('active'));
            const allBtn = Array.from(filterBtns).find(b => b.dataset.status === '');
            if (allBtn) {
                allBtn.classList.add('active');
                currentFilter = '';
            }
        }

        // Завантажити задачі заново
        await loadTasks();
        await loadStats();

        // Повідомити інші сторінки про створення задачі
        if (typeof SharedState !== 'undefined') {
            SharedState.emitEvent(SharedState.EVENTS.TASK_CREATED, { task: createdTask });
            SharedState.emitEvent(SharedState.EVENTS.REFRESH_KANBAN);
        }

        // Показати успішне повідомлення
        showSuccess('Задачу успішно створено!');
    } catch (error) {
        showError(error.message);
        console.error('Error creating task:', error);
    }
}

// Відкриття модального вікна редагування
function openEditModal(task) {
    document.getElementById('editTaskId').value = task.id;
    document.getElementById('editTitle').value = task.title;
    document.getElementById('editDescription').value = task.description || '';
    document.getElementById('editStatus').value = task.status;
    document.getElementById('editPriority').value = task.priority;
    if (document.getElementById('editCategory')) {
        document.getElementById('editCategory').value = task.category?.id || '';
    }
    if (document.getElementById('editDueDate')) {
        document.getElementById('editDueDate').value = task.due_date ? new Date(task.due_date).toISOString().split('T')[0] : '';
    }
    if (document.getElementById('editAssignedEmail')) {
        document.getElementById('editAssignedEmail').value = task.assigned_to_user?.email || '';
    }
    editModal.style.display = 'block';
}

// Закриття модального вікна
function closeModal() {
    editModal.style.display = 'none';
    editForm.reset();
}

// Оновлення задачі
async function handleUpdateTask(e) {
    if (!authManager.isAuthenticated()) {
        authManager.logout();
        window.location.href = 'login.html';
        return;
    }
    e.preventDefault();

    const taskId = document.getElementById('editTaskId').value;
    const updateData = {
        title: document.getElementById('editTitle').value,
        description: document.getElementById('editDescription').value || null,
        status: document.getElementById('editStatus').value,
        priority: document.getElementById('editPriority').value
    };

    if (document.getElementById('editCategory')) {
        updateData.category_id = document.getElementById('editCategory').value || null;
    }

    if (document.getElementById('editDueDate')?.value) {
        updateData.due_date = new Date(document.getElementById('editDueDate').value).toISOString();
    }

    // Додаємо призначення за email якщо вказано
    const assignedEmailEl = document.getElementById('editAssignedEmail');
    if (assignedEmailEl) {
        const assignedEmail = assignedEmailEl.value.trim();
        if (assignedEmail) {
            updateData.assigned_to_email = assignedEmail;
        } else {
            // Якщо поле порожнє, скасовуємо призначення
            updateData.assigned_to_email = '';
        }
    }

    try {
        const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}`, {
            method: 'PUT',
            headers: authManager.getAuthHeaders(),
            body: JSON.stringify(updateData)
        });

        if (response.status === 401) {
            authManager.logout();
            window.location.href = 'login.html';
            return;
        }

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Помилка оновлення задачі');
        }

        const updatedTask = await response.json();

        closeModal();
        await loadTasks();
        await loadStats();

        // Повідомити інші сторінки про оновлення задачі
        if (typeof SharedState !== 'undefined') {
            SharedState.emitEvent(SharedState.EVENTS.TASK_UPDATED, { task: updatedTask });
            SharedState.emitEvent(SharedState.EVENTS.REFRESH_KANBAN);
        }

        showSuccess('Задачу успішно оновлено!');
    } catch (error) {
        showError(error.message);
        console.error('Error updating task:', error);
    }
}

// Видалення задачі
async function handleDeleteTask(taskId) {
    if (!authManager.isAuthenticated()) {
        authManager.logout();
        window.location.href = 'login.html';
        return;
    }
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

        await loadTasks();
        await loadStats();

        // Повідомити інші сторінки про видалення задачі
        if (typeof SharedState !== 'undefined') {
            SharedState.emitEvent(SharedState.EVENTS.TASK_DELETED, { taskId: taskId });
            SharedState.emitEvent(SharedState.EVENTS.REFRESH_KANBAN);
        }

        showSuccess('Задачу успішно видалено!');
    } catch (error) {
        showError(error.message);
        console.error('Error deleting task:', error);
    }
}

// Показ помилки
function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.textContent = message;

    const container = document.querySelector('.container');
    container.insertBefore(errorDiv, container.firstChild);

    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}

// Показ успішного повідомлення
function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.className = 'success';
    successDiv.style.cssText = 'background: #10b981; color: white; padding: 1rem; border-radius: 0.375rem; margin-bottom: 1rem; text-align: center;';
    successDiv.textContent = message;

    const container = document.querySelector('.container');
    container.insertBefore(successDiv, container.firstChild);

    setTimeout(() => {
        successDiv.remove();
    }, 3000);
}

// Екранування HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}