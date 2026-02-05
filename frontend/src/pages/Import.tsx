import React, { useState } from 'react';
import { usePortfolio } from '../context/PortfolioContext';
import { PortfolioAPI } from '../api/client';

const ImportPage: React.FC = () => {
    const { portfolioId } = usePortfolio();
    const [files, setFiles] = useState<File[]>([]);
    const [uploading, setUploading] = useState(false);
    const [results, setResults] = useState<{ name: string; status: 'pending' | 'success' | 'error'; message: string }[]>([]);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files) {
            const newFiles = Array.from(e.target.files);
            setFiles(newFiles);
            // Reset results when new files selected
            setResults(newFiles.map(f => ({ name: f.name, status: 'pending', message: 'Waiting...' })));
        }
    };

    const handleUpload = async () => {
        if (files.length === 0 || !portfolioId) return;
        setUploading(true);

        const newResults = [...results];

        for (let i = 0; i < files.length; i++) {
            const file = files[i];

            // Update status to uploading
            newResults[i] = { ...newResults[i], message: 'Uploading...' };
            setResults([...newResults]);

            try {
                const res = await PortfolioAPI.uploadTransactions(portfolioId, file);
                newResults[i] = {
                    name: file.name,
                    status: 'success',
                    message: `Success! Imported ${res.count} transactions.`
                };
            } catch (error: any) {
                const errMsg = error.response?.data?.detail || error.message;
                newResults[i] = {
                    name: file.name,
                    status: 'error',
                    message: `Failed: ${errMsg}`
                };
            }
            // Update UI after each file
            setResults([...newResults]);
        }

        setUploading(false);
    };

    return (
        <div style={{ padding: '20px' }}>
            <h2>Import Data</h2>
            <div style={{ marginBottom: '20px' }}>
                <p>Upload Zerodha or Groww reports (CSV/XLSX). You can select multiple files.</p>
                <input
                    type="file"
                    onChange={handleFileChange}
                    accept=".csv, .xlsx"
                    multiple
                />
            </div>

            <button
                onClick={handleUpload}
                disabled={files.length === 0 || uploading}
                style={{ padding: '10px 20px', fontSize: '16px', marginBottom: '20px' }}
            >
                {uploading ? 'Importing...' : 'Upload All'}
            </button>

            {results.length > 0 && (
                <div style={{ marginTop: '20px' }}>
                    <h3>Status:</h3>
                    <ul style={{ listStyle: 'none', padding: 0 }}>
                        {results.map((res, idx) => (
                            <li key={idx} style={{
                                padding: '10px',
                                margin: '5px 0',
                                border: '1px solid #ccc',
                                borderRadius: '4px',
                                backgroundColor: res.status === 'error' ? '#ffeeee' : res.status === 'success' ? '#eeffee' : '#f9f9f9'
                            }}>
                                <strong>{res.name}</strong>: <span style={{
                                    color: res.status === 'error' ? 'red' : res.status === 'success' ? 'green' : 'gray'
                                }}>{res.message}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}
        </div>
    );
};

export default ImportPage;
