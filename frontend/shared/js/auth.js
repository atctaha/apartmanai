/**
 * Authentication Helper
 * Handles user authentication and session management
 */

class Auth {
    /**
     * Login user
     */
    static async login(email, password) {
        try {
            const response = await API.login(email, password);

            if (response.success) {
                // Store token and user data
                localStorage.setItem('auth_token', response.data.token);
                localStorage.setItem('refresh_token', response.data.refresh_token);
                localStorage.setItem('user', JSON.stringify(response.data.user));

                return response.data.user;
            }
        } catch (error) {
            throw new Error(error.message || 'Login failed');
        }
    }

    /**
     * Logout user
     */
    static logout() {
        try {
            // Clear local storage
            localStorage.removeItem('auth_token');
            localStorage.removeItem('refresh_token');
            localStorage.removeItem('user');

            // Redirect to login
            window.location.href = '/frontend/login.html';
        } catch (error) {
            console.error('Logout error:', error);
        }
    }

    /**
     * Check if user is logged in
     */
    static isLoggedIn() {
        return !!localStorage.getItem('auth_token');
    }

    /**
     * Get current user
     */
    static getUser() {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    }

    /**
     * Check if user is manager
     */
    static isManager() {
        const user = this.getUser();
        return user && user.role === 'manager';
    }

    /**
     * Check if user is resident
     */
    static isResident() {
        const user = this.getUser();
        return user && user.role === 'resident';
    }

    /**
     * Require authentication
     * Redirect to login if not authenticated
     */
    static requireAuth() {
        if (!this.isLoggedIn()) {
            window.location.href = '/frontend/login.html';
        }
    }

    /**
     * Require manager role
     */
    static requireManager() {
        this.requireAuth();
        if (!this.isManager()) {
            alert('Bu sayfaya erişim yetkiniz yok!');
            window.location.href = '/frontend/resident/dashboard.html';
        }
    }

    /**
     * Require resident role
     */
    static requireResident() {
        this.requireAuth();
        if (!this.isResident()) {
            alert('Bu sayfaya erişim yetkiniz yok!');
            window.location.href = '/frontend/manager/dashboard.html';
        }
    }
}

/**
 * Show loading overlay
 */
function showLoading() {
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.id = 'loading-overlay';
    overlay.innerHTML = '<div class="spinner"></div>';
    document.body.appendChild(overlay);
}

/**
 * Hide loading overlay
 */
function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.remove();
    }
}

/**
 * Show error message
 */
function showError(message) {
    alert(`Hata: ${message}`);
}

/**
 * Show success message
 */
function showSuccess(message) {
    alert(`Başarılı: ${message}`);
}

/**
 * Format currency
 */
function formatCurrency(amount) {
    return new Intl.NumberFormat('tr-TR', {
        style: 'currency',
        currency: 'TRY'
    }).format(amount);
}

/**
 * Format date
 */
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('tr-TR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(date);
}

/**
 * Format datetime
 */
function formatDateTime(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('tr-TR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    }).format(date);
}

/**
 * Get status badge HTML
 */
function getStatusBadge(status) {
    const badges = {
        'pending': '<span class="badge badge-warning"><span class="badge-dot"></span> Beklemede</span>',
        'in_progress': '<span class="badge badge-info"><span class="badge-dot"></span> İşleniyor</span>',
        'insprogress': '<span class="badge badge-info"><span class="badge-dot"></span> İşleniyor</span>',
        'resolved': '<span class="badge badge-success"><span class="badge-dot"></span> Çözüldü</span>',
        'rejected': '<span class="badge badge-danger"><span class="badge-dot"></span> Reddedildi</span>',
        'paid': '<span class="badge badge-success"><span class="badge-dot"></span> Ödendi</span>',
        'overdue': '<span class="badge badge-danger"><span class="badge-dot"></span> Gecikmiş</span>',
        'active': '<span class="badge badge-success"><span class="badge-dot"></span> Aktif</span>',
        'inactive': '<span class="badge badge-danger"><span class="badge-dot"></span> Pasif</span>'
    };

    return badges[status] || `<span class="badge">${status}</span>`;
}

/**
 * Get priority badge HTML
 */
function getPriorityBadge(priority) {
    const badges = {
        'low': '<span class="badge badge-info">Düşük</span>',
        'medium': '<span class="badge badge-warning">Orta</span>',
        'high': '<span class="badge badge-danger">Yüksek</span>',
        'urgent': '<span class="badge" style="background: #dc2626; color: white;">Acil</span>'
    };

    return badges[priority] || `<span class="badge">${priority}</span>`;
}
