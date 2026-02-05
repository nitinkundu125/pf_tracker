import React, { createContext, useContext, useEffect, useState } from 'react';
import { PortfolioAPI } from '../api/client';

interface PortfolioContextType {
    portfolioId: string | null;
    isLoading: boolean;
    error: string | null;
    refresh: () => void;
}

const PortfolioContext = createContext<PortfolioContextType | undefined>(undefined);

export const PortfolioProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [portfolioId, setPortfolioId] = useState<string | null>(null);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const initializePortfolio = async () => {
        setIsLoading(true);
        setError(null);
        try {
            let pid = localStorage.getItem('portfolio_id');
            if (pid) {
                try {
                    await PortfolioAPI.getPortfolio(pid);
                    setPortfolioId(pid);
                } catch (e) {
                    console.warn("Portfolio not found on server, creating new.");
                    const newP = await PortfolioAPI.createPortfolio();
                    const newPid = newP.id;
                    if (newPid) {
                        localStorage.setItem('portfolio_id', newPid);
                        setPortfolioId(newPid);
                        pid = newPid;
                    }
                }
            } else {
                const newP = await PortfolioAPI.createPortfolio();
                pid = newP.id;
                if (pid) {
                    if (pid) {
                        localStorage.setItem('portfolio_id', pid);
                        setPortfolioId(pid);
                    }
                }
            }
        } catch (err: any) {
            setError(err.message || 'Failed to initialize portfolio');
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        initializePortfolio();
    }, []);

    return (
        <PortfolioContext.Provider value={{ portfolioId, isLoading, error, refresh: initializePortfolio }}>
            {children}
        </PortfolioContext.Provider>
    );
};

export const usePortfolio = () => {
    const context = useContext(PortfolioContext);
    if (!context) {
        throw new Error('usePortfolio must be used within a PortfolioProvider');
    }
    return context;
};
