import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || '/api/v1';

export const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const PortfolioAPI = {
    createPortfolio: async () => {
        const response = await api.post('/portfolio/');
        return response.data;
    },
    getPortfolio: async (portfolioId: string) => {
        const response = await api.get(`/portfolio/${portfolioId}`);
        return response.data;
    },
    uploadTransactions: async (portfolioId: string, file: File) => {
        const formData = new FormData();
        formData.append('portfolio_id', portfolioId);
        formData.append('file', file);
        const response = await api.post('/import/upload', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },
    getAnalytics: async (portfolioId: string) => {
        const response = await api.get(`/analytics/${portfolioId}/summary`);
        return response.data;
    }
};
