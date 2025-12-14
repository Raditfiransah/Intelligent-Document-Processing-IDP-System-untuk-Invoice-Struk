import React from 'react';
import './Dashboard.css';

const Dashboard = ({ invoiceData }) => {
  if (!invoiceData) {
    return (
      <div className="dashboard-placeholder">
        <p>Extracted data will appear here once you upload an invoice.</p>
      </div>
    );
  }

  // The actual data might be nested inside `extracted_data` from the ML service response
  const data = invoiceData.extracted_data || invoiceData;

  return (
    <div className="dashboard">
      <h3>Extracted Invoice Details</h3>
      <table className="invoice-table">
        <tbody>
          {Object.entries(data).map(([key, value]) => (
            <tr key={key}>
              <td className="key-cell">{formatKey(key)}</td>
              <td className="value-cell">{formatValue(value)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

// Helper function to format keys for display (e.g., "vendor_name" -> "Vendor Name")
const formatKey = (key) => {
  return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
};

// Helper function to format values (handles nested objects/arrays for display)
const formatValue = (value) => {
  if (typeof value === 'object' && value !== null) {
    return JSON.stringify(value, null, 2);
  }
  return value;
};

export default Dashboard;
