import React, { useState } from 'react';
import { uploadInvoice } from '../../api/client';
import './InvoiceUploader.css';

const InvoiceUploader = ({ setInvoiceData, setError }) => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0]);
    setError(null); // Clear previous errors
    setInvoiceData(null); // Clear previous data
    setUploadResult(null);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file first.');
      return;
    }

    setIsUploading(true);
    setError(null);

    // #region agent log
    fetch('http://127.0.0.1:7242/ingest/bc85af8b-1ae2-40a9-9075-af590ac8ada5',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'InvoiceUploader.js:26',message:'Upload attempt starting',data:{fileName:selectedFile.name,fileSize:selectedFile.size,usingApiClient:true,windowLocation:window.location.href},timestamp:Date.now(),sessionId:'debug-session',runId:'post-fix',hypothesisId:'H3'})}).catch(()=>{});
    // #endregion

    try {
      // Use the API client which uses relative URLs that work through nginx proxy
      const responseData = await uploadInvoice(selectedFile);
      
      // #region agent log
      fetch('http://127.0.0.1:7242/ingest/bc85af8b-1ae2-40a9-9075-af590ac8ada5',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'InvoiceUploader.js:31',message:'Upload success',data:{hasData:!!responseData},timestamp:Date.now(),sessionId:'debug-session',runId:'post-fix',hypothesisId:'H1'})}).catch(()=>{});
      // #endregion
      
      // The API client returns the data directly
      console.log("Backend Response:", responseData);
      
      // Handle the response structure - check if it's wrapped in APIResponse format
      const extractedData = responseData.data || responseData;
      setInvoiceData(extractedData);
      setUploadResult(extractedData);

    } catch (err) {
      // #region agent log
      fetch('http://127.0.0.1:7242/ingest/bc85af8b-1ae2-40a9-9075-af590ac8ada5',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'InvoiceUploader.js:36',message:'Upload error caught',data:{errorMessage:err.message,isNetworkError:err.message?.includes('Network Error'),hasResponse:!!err.response,responseStatus:err.response?.status,windowLocation:window.location.href},timestamp:Date.now(),sessionId:'debug-session',runId:'post-fix',hypothesisId:'H1,H2,H3,H4'})}).catch(()=>{});
      // #endregion
      
      console.error('Upload error:', err);
      // The uploadInvoice function throws Error objects with descriptive messages
      const errorMessage = err.message || 'An unexpected error occurred during upload.';
      setError(errorMessage);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="invoice-uploader">
      <h3>Upload Your Invoice</h3>
      <div className="upload-controls">
        <input type="file" onChange={handleFileChange} accept="image/png, image/jpeg, application/pdf" />
        <button onClick={handleUpload} disabled={isUploading}>
          {isUploading ? 'Uploading...' : 'Extract Data'}
        </button>
      </div>
      {selectedFile && <p className="file-info">Selected file: {selectedFile.name}</p>}

      {/* Display results locally */}
      {uploadResult && (
        <div style={{ marginTop: '20px', padding: '15px', border: '1px solid #ddd', borderRadius: '8px', background: '#f8f9fa' }}>
          <h4 style={{ marginTop: 0 }}>Extraction Results:</h4>
          <p><strong>Vendor:</strong> {uploadResult.vendor}</p>
          <p><strong>Date:</strong> {uploadResult.date}</p>
          <p><strong>Total:</strong> {uploadResult.total}</p>
          <details><summary>Raw JSON</summary><pre>{JSON.stringify(uploadResult, null, 2)}</pre></details>
        </div>
      )}
    </div>
  );
};

export default InvoiceUploader;
