import React, { useState } from 'react';
import { usePortfolio } from '../context/PortfolioContext';
import { PortfolioAPI } from '../api/client';

const ImportPage: React.FC = () => {
    const { portfolioId } = usePortfolio();
    const [file, setFile] = useState<File | null>(null);
    const [uploading, setUploading] = useState(false);
    const [message, setMessage] = useState<string | null>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
        }
    };

    const handleUpload = async () => {
        if (!file || !portfolioId) return;
        setUploading(true);
        setMessage(null);
        try {
            await PortfolioAPI.uploadTransactions(portfolioId, file);
            setMessage("Import Successful!");
            setFile(null);
            // reset file input
        } catch (error: any) {
            setMessage(`Error: ${error.response?.data?.detail || error.message}`);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div style={{ padding: '20px' }}>
            <h2>Import Data</h2>
            <div style={{ marginBottom: '20px' }}>
                <p>Upload Zerodha or Groww reports (CSV/XLSX).</p>
                <input type="file" onChange={handleFileChange} accept=".csv, .xlsx" />
            </div>

            <button
                onClick={handleUpload}
                disabled={!file || uploading}
                style={{ padding: '10px 20px', fontSize: '16px' }}
            >
                {uploading ? 'Importing...' : 'Upload'}
            </button>

            {message && (
                <div style={{ marginTop: '20px', color: message.startsWith('Error') ? 'red' : 'green' }}>
                    {message}
                </div>
            )}
        </div>
    );
};

export default ImportPage;
