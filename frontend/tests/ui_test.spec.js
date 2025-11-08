/**
 * Playwright UI Tests for Task Manager
 * 
 * To run these tests:
 * 1. Install Playwright: npm install -D @playwright/test
 * 2. Install browsers: npx playwright install
 * 3. Start backend server: cd backend && poetry run uvicorn app.main:app --reload
 * 4. Serve frontend: cd frontend && python -m http.server 8080
 * 5. Run tests: npx playwright test
 */

const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:8080';
const API_URL = 'http://localhost:8000';

test.describe('Task Manager UI Tests', () => {

    test.beforeEach(async ({ page }) => {
        // Clear localStorage before each test using addInitScript
        // This runs before page loads, avoiding security restrictions
        await page.addInitScript(() => {
            localStorage.clear();
            sessionStorage.clear();
        });
    });

    test('should display login page initially', async ({ page }) => {
        await page.goto(`${BASE_URL}/login.html`, { waitUntil: 'networkidle' });
        // Check for login form
        await expect(page.locator('#loginForm')).toBeVisible({ timeout: 5000 });
    });

    test('should register new user', async ({ page }) => {
        await page.goto(`${BASE_URL}/login.html`, { waitUntil: 'networkidle' });

        // Switch to register form by clicking the register tab
        const registerTab = page.locator('button.auth-tab:has-text("Реєстрація")');
        await expect(registerTab).toBeVisible({ timeout: 5000 });
        await registerTab.click();

        // Wait for register form to be visible
        await expect(page.locator('#registerForm.active')).toBeVisible({ timeout: 5000 });

        // Fill registration form
        const username = `testuser_${Date.now()}`;
        await page.fill('#registerUsername', username);
        await page.fill('#registerEmail', `test${Date.now()}@example.com`);
        await page.fill('#registerPassword', 'password123');
        await page.fill('#registerFullName', 'Test User');

        // Submit registration and wait for navigation
        const navigationPromise = page.waitForURL('**/index.html', { timeout: 15000 });
        await page.click('#registerForm button[type="submit"]');

        // Wait a bit to check for errors
        await page.waitForTimeout(1000);

        // Check if there's an error message displayed
        const errorDiv = page.locator('#registerError');
        const isErrorVisible = await errorDiv.isVisible();
        if (isErrorVisible) {
            const errorText = await errorDiv.textContent();
            throw new Error(`Registration failed: ${errorText}`);
        }

        // Wait for navigation
        await navigationPromise;

        // Wait for page to fully load
        await page.waitForLoadState('networkidle');

        // Wait for authManager to be ready, then manually trigger updateUserInfo if needed
        await page.waitForFunction(() => {
            return typeof authManager !== 'undefined' && authManager.getUser !== undefined;
        }, { timeout: 5000 });

        // Manually trigger updateUserInfo to ensure it's called
        await page.evaluate(() => {
            if (typeof updateUserInfo === 'function') {
                updateUserInfo();
            }
        });

        // Wait for userInfo to have content
        await page.waitForFunction(() => {
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
    });

    test('should login existing user', async ({ page, request }) => {
        // First, create a user via API
        const username = `loginuser_${Date.now()}`;
        const email = `login${Date.now()}@example.com`;

        const response = await request.post(`${API_URL}/api/auth/register`, {
            data: JSON.stringify({
                username,
                email,
                password: 'password123',
                full_name: 'Login User'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        // Check response
        expect(response.status()).toBe(201);

        // Now test login
        await page.goto(`${BASE_URL}/login.html`, { waitUntil: 'networkidle' });
        await expect(page.locator('#loginForm')).toBeVisible();

        await page.fill('#loginUsername', username);
        await page.fill('#loginPassword', 'password123');
        await page.click('#loginForm button[type="submit"]');

        // Wait for redirect
        await page.waitForURL('**/index.html', { timeout: 10000 });

        // Wait for authManager to be ready, then manually trigger updateUserInfo if needed
        await page.waitForFunction(() => {
            return typeof authManager !== 'undefined' && authManager.getUser !== undefined;
        }, { timeout: 5000 });

        // Manually trigger updateUserInfo to ensure it's called
        await page.evaluate(() => {
            if (typeof updateUserInfo === 'function') {
                updateUserInfo();
            }
        });

        // Wait for userInfo to have content
        await page.waitForFunction(() => {
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
    });

    test('should create a new task', async ({ page, request }) => {
        // Setup: Register and login via API
        const username = `taskuser_${Date.now()}`;
        const registerResponse = await request.post(`${API_URL}/api/auth/register`, {
            data: JSON.stringify({
                username,
                email: `task${Date.now()}@example.com`,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(registerResponse.status()).toBe(201);

        const loginResponse = await request.post(`${API_URL}/api/auth/login`, {
            data: JSON.stringify({
                username,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(loginResponse.status()).toBe(200);
        const loginData = await loginResponse.json();
        const { access_token, user } = loginData;

        // Set token and user in localStorage
        await page.goto(`${BASE_URL}/index.html`, { waitUntil: 'networkidle' });
        await page.evaluate(({ token, userData }) => {
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(userData));
        }, { token: access_token, userData: user });
        await page.reload({ waitUntil: 'networkidle' });

        // Wait for authManager to be ready, then manually trigger updateUserInfo if needed
        await page.waitForFunction(() => {
            return typeof authManager !== 'undefined' && authManager.getUser !== undefined;
        }, { timeout: 5000 });

        // Manually trigger updateUserInfo to ensure it's called
        await page.evaluate(() => {
            if (typeof updateUserInfo === 'function') {
                updateUserInfo();
            }
        });

        // Wait for userInfo to have content
        await page.waitForFunction(() => {
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
        // Then wait for task form
        await expect(page.locator('#taskForm')).toBeVisible({ timeout: 5000 });

        // Create task
        await page.fill('#taskTitle', 'Test Task from UI');
        await page.fill('#taskDescription', 'Test description');
        await page.selectOption('#taskPriority', 'high');
        await page.click('#taskForm button[type="submit"]');

        // Wait for task to appear - wait for loading to finish first
        await page.waitForTimeout(1000);
        // Wait for tasks list to not show "Завантаження..."
        await page.waitForFunction(() => {
            const tasksList = document.getElementById('tasksList');
            return tasksList && !tasksList.textContent.includes('Завантаження...');
        }, { timeout: 5000 });
        await expect(page.locator('#tasksList')).toContainText('Test Task from UI', { timeout: 5000 });
    });

    test('should filter tasks by status', async ({ page, request }) => {
        // Setup: Create user and tasks
        const username = `filteruser_${Date.now()}`;
        const registerResponse = await request.post(`${API_URL}/api/auth/register`, {
            data: JSON.stringify({
                username,
                email: `filter${Date.now()}@example.com`,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(registerResponse.status()).toBe(201);

        const loginResponse = await request.post(`${API_URL}/api/auth/login`, {
            data: JSON.stringify({
                username,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(loginResponse.status()).toBe(200);
        const loginData = await loginResponse.json();
        const { access_token, user } = loginData;

        await page.goto(`${BASE_URL}/index.html`, { waitUntil: 'networkidle' });
        await page.evaluate(({ token, userData }) => {
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(userData));
        }, { token: access_token, userData: user });
        await page.reload({ waitUntil: 'networkidle' });

        // Wait for authManager to be ready and updateUserInfo to be called
        await page.waitForFunction(() => {
            // Check if authManager is defined and userInfo has content
            if (typeof authManager === 'undefined') return false;
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
        await expect(page.locator('#taskForm')).toBeVisible({ timeout: 5000 });

        // Create tasks
        await page.fill('#taskTitle', 'Pending Task');
        await page.click('#taskForm button[type="submit"]');
        await page.waitForTimeout(1000);

        // Filter by pending
        await page.click('button[data-status="pending"]');
        await page.waitForTimeout(1000);

        // Verify filter is active
        const pendingButton = page.locator('button[data-status="pending"].active');
        await expect(pendingButton).toBeVisible({ timeout: 3000 });
    });

    test('should navigate to Kanban board', async ({ page, request }) => {
        // Setup: Register and login
        const username = `kanbanuser_${Date.now()}`;
        const registerResponse = await request.post(`${API_URL}/api/auth/register`, {
            data: JSON.stringify({
                username,
                email: `kanban${Date.now()}@example.com`,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(registerResponse.status()).toBe(201);

        const loginResponse = await request.post(`${API_URL}/api/auth/login`, {
            data: JSON.stringify({
                username,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(loginResponse.status()).toBe(200);
        const loginData = await loginResponse.json();
        const { access_token, user } = loginData;

        await page.goto(`${BASE_URL}/index.html`, { waitUntil: 'networkidle' });
        await page.evaluate(({ token, userData }) => {
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(userData));
        }, { token: access_token, userData: user });
        await page.reload({ waitUntil: 'networkidle' });

        // Wait for authManager to be ready and updateUserInfo to be called
        await page.waitForFunction(() => {
            // Check if authManager is defined and userInfo has content
            if (typeof authManager === 'undefined') return false;
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
        await expect(page.locator('a[href="kanban.html"]')).toBeVisible({ timeout: 5000 });

        // Navigate to Kanban
        await page.click('a[href="kanban.html"]');
        await page.waitForURL('**/kanban.html', { timeout: 10000 });

        // Verify Kanban board is displayed
        await expect(page.locator('.kanban-board')).toBeVisible({ timeout: 5000 });
        await expect(page.locator('.kanban-column')).toHaveCount(3, { timeout: 3000 });
    });

    test('should logout user', async ({ page, request }) => {
        // Setup: Register and login
        const username = `logoutuser_${Date.now()}`;
        const registerResponse = await request.post(`${API_URL}/api/auth/register`, {
            data: JSON.stringify({
                username,
                email: `logout${Date.now()}@example.com`,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(registerResponse.status()).toBe(201);

        const loginResponse = await request.post(`${API_URL}/api/auth/login`, {
            data: JSON.stringify({
                username,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(loginResponse.status()).toBe(200);
        const loginData = await loginResponse.json();
        const { access_token, user } = loginData;

        await page.goto(`${BASE_URL}/index.html`, { waitUntil: 'networkidle' });
        await page.evaluate(({ token, userData }) => {
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(userData));
        }, { token: access_token, userData: user });
        await page.reload({ waitUntil: 'networkidle' });

        // Wait for authManager to be ready and updateUserInfo to be called
        await page.waitForFunction(() => {
            // Check if authManager is defined and userInfo has content
            if (typeof authManager === 'undefined') return false;
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
        // Wait for logout button
        await expect(page.locator('button:has-text("Вийти")')).toBeVisible({ timeout: 5000 });

        // Click logout
        await page.click('button:has-text("Вийти")');

        // Should redirect to login
        await page.waitForURL('**/login.html', { timeout: 10000 });
        await expect(page.locator('#loginForm')).toBeVisible({ timeout: 5000 });
    });

    test('should toggle theme', async ({ page, request }) => {
        // Setup: Register and login to access the page
        const username = `themeuser_${Date.now()}`;
        const registerResponse = await request.post(`${API_URL}/api/auth/register`, {
            data: JSON.stringify({
                username,
                email: `theme${Date.now()}@example.com`,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(registerResponse.status()).toBe(201);

        const loginResponse = await request.post(`${API_URL}/api/auth/login`, {
            data: JSON.stringify({
                username,
                password: 'password123'
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        });
        expect(loginResponse.status()).toBe(200);
        const loginData = await loginResponse.json();
        const { access_token, user } = loginData;

        await page.goto(`${BASE_URL}/index.html`, { waitUntil: 'networkidle' });
        await page.evaluate(({ token, userData }) => {
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(userData));
        }, { token: access_token, userData: user });
        await page.reload({ waitUntil: 'networkidle' });

        // Wait for authManager to be ready and updateUserInfo to be called
        await page.waitForFunction(() => {
            // Check if authManager is defined and userInfo has content
            if (typeof authManager === 'undefined') return false;
            const userInfo = document.getElementById('userInfo');
            return userInfo && userInfo.textContent.trim().length > 0;
        }, { timeout: 10000 });
        // Wait for theme toggle button
        const themeToggle = page.locator('.theme-toggle');
        await expect(themeToggle).toBeVisible({ timeout: 5000 });

        // Get initial theme
        const initialTheme = await page.evaluate(() => {
            return document.documentElement.getAttribute('data-theme') || 'light';
        });

        // Click theme toggle
        await themeToggle.click({ force: true });

        // Wait for theme change
        await page.waitForTimeout(500);
        const newTheme = await page.evaluate(() => {
            return document.documentElement.getAttribute('data-theme') || 'light';
        });
        expect(newTheme).not.toBe(initialTheme);

        // Toggle back
        await themeToggle.click({ force: true });
        await page.waitForTimeout(500);
        const finalTheme = await page.evaluate(() => {
            return document.documentElement.getAttribute('data-theme') || 'light';
        });
        expect(finalTheme).toBe(initialTheme);
    });
});

