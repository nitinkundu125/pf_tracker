export type AssetType = "EQUITY" | "MF" | "ETF" | "GOLD" | "US_EQUITY";

export type TransactionType = "BUY" | "SELL";

export interface Portfolio {
    id: string; // UUID
    created_at: string; // ISO Date string
}

export interface Transaction {
    id?: number;
    portfolio_id: string;
    symbol: string;
    exchange: string;
    asset_type: AssetType;
    transaction_type: TransactionType;
    quantity: number;
    price: number;
    currency: string;
    trade_date: string; // YYYY-MM-DD
    broker: string;
    raw_file_reference?: string;
}
