/**
 * API Client for Apartman Y�netim Sistemi
 * Handles all API requests to the backend
 */

const API_BASE_URL = 'http://localhost:5001/api/v1';

class API {
    /**
     * Make HTTP request to API
     */
    static async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;

        const config = {
            method: options.method || 'GET',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        };

        // Add auth token if available
        const token = localStorage.getItem('auth_token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }

        // Add body for POST/PUT requests
        if (options.body) {
            config.body = JSON.stringify(options.body);
        }

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                // Handle 401 Unauthorized
                if (response.status === 401) {
                    localStorage.removeItem('auth_token');
                    localStorage.removeItem('user');
                    window.location.href = '/frontend/login.html';
                }
                throw new Error(data.error || data.msg || 'Request failed');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // ==================== AUTH ====================

    static async login(email, password) {
        return this.request('/auth/login', {
            method: 'POST',
            body: { email, password }
        });
    }

    static async logout() {
        return this.request('/auth/logout', {
            method: 'POST'
        });
    }

    static async getCurrentUser() {
        return this.request('/auth/me');
    }

    // ==================== ANNOUNCEMENTS ====================

    static async getAnnouncements(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/announcements?${query}`);
    }

    static async getAnnouncement(id) {
        return this.request(`/announcements/${id}`);
    }

    static async createAnnouncement(data) {
        return this.request('/announcements', {
            method: 'POST',
            body: data
        });
    }

    static async updateAnnouncement(id, data) {
        return this.request(`/announcements/${id}`, {
            method: 'PUT',
            body: data
        });
    }

    static async deleteAnnouncement(id) {
        return this.request(`/announcements/${id}`, {
            method: 'DELETE'
        });
    }

    // ==================== COMPLAINTS ====================

    static async getComplaints(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/complaints?${query}`);
    }

    static async getComplaint(id) {
        return this.request(`/complaints/${id}`);
    }

    static async createComplaint(data) {
        return this.request('/complaints', {
            method: 'POST',
            body: data
        });
    }

    static async updateComplaintStatus(id, status) {
        return this.request(`/complaints/${id}`, {
            method: 'PUT',
            body: { status }
        });
    }

    static async addComplaintResponse(id, response_text) {
        return this.request(`/complaints/${id}/responses`, {
            method: 'POST',
            body: { response_text }
        });
    }

    static async getMyComplaints(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/complaints?${query}`);
    }

    // ==================== PAYMENTS ====================

    static async getPayments(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/payments?${query}`);
    }

    static async createPayment(data) {
        return this.request('/payments', {
            method: 'POST',
            body: data
        });
    }

    static async simulatePayment(id, payment_method = 'credit_card') {
        return this.request(`/payments/${id}/pay`, {
            method: 'POST',
            body: { payment_method }
        });
    }

    static async getMyPayments(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/payments?${query}`);
    }

    static async markPaymentAsPaid(id) {
        return this.request(`/payments/${id}/pay`, {
            method: 'POST',
            body: { payment_method: 'manual' }
        });
    }

    // ==================== EXPENSES ====================

    static async getExpenses(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/expenses?${query}`);
    }

    static async createExpense(formData) {
        const token = localStorage.getItem('auth_token');

        const response = await fetch(`${API_BASE_URL}/expenses`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData // FormData for file upload
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Failed to create expense');
        }

        return data;
    }

    static async analyzeExpense(id) {
        return this.request(`/expenses/${id}/analyze`, {
            method: 'POST'
        });
    }

    static async getAnomalies(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/expenses/anomalies?${query}`);
    }

    static async acknowledgeAnomaly(id, notes) {
        return this.request(`/expenses/anomalies/${id}`, {
            method: 'PUT',
            body: {
                is_acknowledged: true,
                manager_notes: notes
            }
        });
    }

    // ==================== MANAGER ====================

    static async getResidents(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/manager/residents?${query}`);
    }

    static async createResident(data) {
        return this.request('/manager/residents', {
            method: 'POST',
            body: data
        });
    }

    static async addResident(data) {
        return this.createResident(data);
    }

    static async updateResident(id, data) {
        return this.request(`/manager/residents/${id}`, {
            method: 'PUT',
            body: data
        });
    }

    static async deleteResident(id) {
        return this.request(`/manager/residents/${id}`, {
            method: 'DELETE'
        });
    }

    static async getApartments(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/manager/apartments?${query}`);
    }

    static async addApartment(data) {
        return this.request('/manager/apartments', {
            method: 'POST',
            body: data
        });
    }

    static async getDashboardStats() {
        return this.request('/manager/dashboard/stats');
    }

    // ==================== RESIDENT ====================

    static async getResidentProfile() {
        return this.request('/resident/profile');
    }

    static async updateResidentProfile(data) {
        return this.request('/resident/profile', {
            method: 'PUT',
            body: data
        });
    }
}
