import React, { useState } from 'react';
import InvoiceUploader from './features/invoice/InvoiceUploader';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  const [invoiceData, setInvoiceData] = useState(null);
  const [error, setError] = useState(null);

  return (
    <div className="App">
      <header className="App-header">
        <h1>Invoice OCR & Analytics</h1>
        <p>Upload an invoice to extract structured data and see expense analytics.</p>
      </header>
      <main>
        <InvoiceUploader setInvoiceData={setInvoiceData} setError={setError} />
        {error && <div className="error-message">{error}</div>}
        <Dashboard invoiceData={invoiceData} />
      </main>
      <footer className="App-footer">
        <p>Built with React, Go, Python, and Docker</p>
      </footer>
    </div>
  );
}

export default App;
