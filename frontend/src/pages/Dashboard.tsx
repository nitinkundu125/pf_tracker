import React, { useEffect, useState } from 'react';
import { usePortfolio } from '../context/PortfolioContext';
import { PortfolioAPI } from '../api/client';

const Dashboard: React.FC = () => {
    const { portfolioId } = usePortfolio();
    const [data, setData] = useState<any>(null);
    const [loading, setLoading] = useState(false);

    const loadAnalytics = async () => {
        if (!portfolioId) return;
        setLoading(true);
        try {
            const res = await PortfolioAPI.getAnalytics(portfolioId);
            setData(res);
        } catch (error) {
            console.error(error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadAnalytics();
    }, [portfolioId]);

    if (!portfolioId) return <div>Initializing...</div>;
    if (loading && !data) return <div>Loading Analytics...</div>;

    if (!data) return <div onClick={loadAnalytics}>Failed to load. Retry?</div>;

    return (
        <div style={{ padding: '10px', fontFamily: 'sans-serif' }}>
            <h1>Portfolio Summary</h1>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '20px' }}>
                <div style={{ background: '#f0f0f0', padding: '10px', borderRadius: '8px' }}>
                    <div style={{ fontSize: '12px', color: '#666' }}>Current Value</div>
                    <div style={{ fontSize: '20px', fontWeight: 'bold' }}>₹{data.current_value.toLocaleString()}</div>
                </div>
                <div style={{ background: '#f0f0f0', padding: '10px', borderRadius: '8px' }}>
                    <div style={{ fontSize: '12px', color: '#666' }}>Total Invested</div>
                    <div style={{ fontSize: '20px', fontWeight: 'bold' }}>₹{data.total_invested.toLocaleString()}</div>
                </div>
                <div style={{ background: '#e8f5e9', padding: '10px', borderRadius: '8px' }}>
                    <div style={{ fontSize: '12px', color: '#666' }}>P&L</div>
                    <div style={{ fontSize: '20px', fontWeight: 'bold', color: data.total_pnl >= 0 ? 'green' : 'red' }}>
                        ₹{data.total_pnl.toLocaleString()} ({data.pnl_percent.toFixed(2)}%)
                    </div>
                </div>
                <div style={{ background: '#e3f2fd', padding: '10px', borderRadius: '8px' }}>
                    <div style={{ fontSize: '12px', color: '#666' }}>XIRR</div>
                    <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#1565c0' }}>
                        {(data.xirr * 100).toFixed(2)}%
                    </div>
                </div>
            </div>

            <h2>Holdings</h2>
            {data.holdings.length === 0 ? <p>No holdings found.</p> : (
                <div style={{ overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '14px' }}>
                        <thead>
                            <tr style={{ background: '#ddd' }}>
                                <th style={{ padding: '8px', textAlign: 'left' }}>Symbol</th>
                                <th style={{ padding: '8px', textAlign: 'right' }}>Qty</th>
                                <th style={{ padding: '8px', textAlign: 'right' }}>Cur. Price</th>
                                <th style={{ padding: '8px', textAlign: 'right' }}>P&L</th>
                            </tr>
                        </thead>
                        <tbody>
                            {data.holdings.map((h: any) => (
                                <tr key={h.symbol} style={{ borderBottom: '1px solid #eee' }}>
                                    <td style={{ padding: '8px' }}>
                                        <div style={{ fontWeight: 'bold' }}>{h.symbol}</div>
                                        <div style={{ fontSize: '11px', color: '#888' }}>Avg: {parseFloat(h.average_price).toFixed(2)}</div>
                                    </td>
                                    <td style={{ padding: '8px', textAlign: 'right' }}>{h.quantity}</td>
                                    <td style={{ padding: '8px', textAlign: 'right' }}>{parseFloat(h.current_price).toFixed(2)}</td>
                                    <td style={{ padding: '8px', textAlign: 'right', color: h.pnl >= 0 ? 'green' : 'red' }}>
                                        {parseFloat(h.pnl).toFixed(0)} <br />
                                        <small>({parseFloat(h.pnl_percent).toFixed(1)}%)</small>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
};

export default Dashboard;
