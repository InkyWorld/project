// Authentication management
// Використовуємо глобальну конфігурацію або fallback
const API_BASE_URL = window.API_BASE_URL || 'http://localhost:8000';

class AuthManager {
    constructor() {
        this.token = localStorage.getItem('token');
        this.user = JSON.parse(localStorage.getItem('user') || 'null');
    }

    async register(username, email, password, fullName) {
        try {
            const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, email, password, full_name: fullName })
            });

            if (!response.ok) {
                let errorMessage = 'Registration failed';
                try {
                    const error = await response.json();
                    errorMessage = error.detail || error.message || errorMessage;
                } catch (e) {
                    // If response is not JSON, try to get text
                    const errorText = await response.text();
                    errorMessage = errorText || errorMessage;
                }
                throw new Error(errorMessage);
            }

            const user = await response.json();
            return user;
        } catch (error) {
            throw error;
        }
    }

    async login(username, password) {
        try {
            const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Login failed');
            }

            const data = await response.json();
            this.setToken(data.access_token);
            this.setUser(data.user);
            return data;
        } catch (error) {
            throw error;
        }
    }

    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }

    setUser(user) {
        this.user = user;
        localStorage.setItem('user', JSON.stringify(user));
    }

    getToken() {
        return this.token;
    }

    getUser() {
        return this.user;
    }



    isAuthenticated() {
        // Перевіряємо флаг редиректу, щоб уникнути циклів
        if (sessionStorage.getItem('redirecting') === 'true') {
            return false;
        }
        
        if (!this.token) {
            return false;
        }
        
        // Додатково перевіряємо валідність JWT токену
        try {
            const parts = this.token.split('.');
            if (parts.length !== 3) {
                // Невалідний формат JWT
                return false;
            }
            
            // --- ПОЧАТОК ВИПРАВЛЕННЯ ---
            // Правильне декодування Base64URL (замінюємо '-' на '+' і '_' на '/')
            let payloadString = parts[1].replace(/-/g, '+').replace(/_/g, '/');
            
            // Додаємо padding (символ '='), якщо його немає
            while (payloadString.length % 4) {
                payloadString += '=';
            }

            const payload = JSON.parse(atob(payloadString));
            // --- КІНЕЦЬ ВИПРАВЛЕННЯ ---
            
            // Перевіряємо чи токен не прострочений
            if (payload.exp) {
                const expirationTime = payload.exp * 1000; // exp в секундах, Date.now() в мілісекундах
                if (expirationTime <= Date.now()) {
                    return false;
                }
            }
            
            return true;
        } catch (e) {
            return false;
        }
    }

    logout() {
        this.token = null;
        this.user = null;
        localStorage.removeItem('token');
        localStorage.removeItem('user');
    }

    getAuthHeaders() {
        return {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${this.token}`
        };
    }
}

const authManager = new AuthManager();

