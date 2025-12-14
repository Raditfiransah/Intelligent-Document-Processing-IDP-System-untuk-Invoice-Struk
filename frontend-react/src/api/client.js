import axios from 'axios';

// Detect environment: in development (localhost with port 3000), use absolute URL
// In production (Docker with nginx), use relative URL that nginx proxies
const isDevelopment = window.location.hostname === 'localhost' && window.location.port === '3000';
const API_BASE_URL = isDevelopment ? 'http://localhost:8080/api/v1' : '/api/v1';

// Debug logging
console.log('[API Client] Environment detection:', {
  hostname: window.location.hostname,
  port: window.location.port,
  isDevelopment,
  API_BASE_URL
});

/**
 * Creates an Axios instance with a predefined base URL.
 */
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * A specific function for uploading files.
 */
export const uploadInvoice = async (file, onUploadProgress) => {
  const formData = new FormData();
  formData.append('file', file);

  // #region agent log
  const fullUrl = apiClient.defaults.baseURL + '/invoices/upload';
  console.log('[API Client] Starting upload:', { baseURL: apiClient.defaults.baseURL, fullUrl, windowLocation: window.location.href });
  fetch('http://127.0.0.1:7242/ingest/bc85af8b-1ae2-40a9-9075-af590ac8ada5',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'client.js:24',message:'API client upload starting',data:{baseURL:apiClient.defaults.baseURL,fullUrl:fullUrl,windowLocation:window.location.href,isRelative:!fullUrl.startsWith('http')},timestamp:Date.now(),sessionId:'debug-session',runId:'post-fix-v3',hypothesisId:'H3,H4'})}).catch(()=>{});
  // #endregion

  try {
    // The URL is now relative to the base URL, e.g., /api/v1/invoices/upload
    const response = await apiClient.post('/invoices/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress,
    });
    
    // #region agent log
    fetch('http://127.0.0.1:7242/ingest/bc85af8b-1ae2-40a9-9075-af590ac8ada5',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'client.js:33',message:'API client upload success',data:{status:response.status},timestamp:Date.now(),sessionId:'debug-session',runId:'post-fix-v2',hypothesisId:'H1'})}).catch(()=>{});
    // #endregion
    
    return response.data;
  } catch (error) {
    // #region agent log
    const errorDetails = {
      hasResponse: !!error.response,
      hasRequest: !!error.request,
      errorCode: error.code,
      errorMessage: error.message,
      responseStatus: error.response?.status,
      requestUrl: error.config?.url,
      requestBaseURL: error.config?.baseURL,
      fullRequestUrl: error.config ? (error.config.baseURL + error.config.url) : 'unknown'
    };
    console.error('[API Client] Upload error:', errorDetails);
    fetch('http://127.0.0.1:7242/ingest/bc85af8b-1ae2-40a9-9075-af590ac8ada5',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({location:'client.js:65',message:'API client upload error',data:errorDetails,timestamp:Date.now(),sessionId:'debug-session',runId:'post-fix-v3',hypothesisId:'H1,H2,H3,H4'})}).catch(()=>{});
    // #endregion
    
    if (error.response) {
      // Server responded with a status code outside the 2xx range
      console.error('Upload Error - Status:', error.response.status);
      console.error('Upload Error - Data:', error.response.data);
      throw new Error(error.response.data.error || 'Server responded with an error.');
    } else if (error.request) {
      // The request was made but no response was received
      console.error('Upload Error - No Response:', error.request);
      throw new Error('Network Error: Unable to connect to the server. Please check your network connection.');
    } else {
      // Something happened in setting up the request that triggered an Error
      console.error('Upload Error - Request Setup:', error.message);
      throw new Error('An error occurred while setting up the upload request.');
    }
  }
};

export default apiClient;
