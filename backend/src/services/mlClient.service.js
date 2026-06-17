const axios = require('axios');

const ML_SERVICE_URL = process.env.ML_SERVICE_URL;

if (!ML_SERVICE_URL) {
  throw new Error('FATAL: ML_SERVICE_URL environment variable is not defined.');
}

const predictFeatures = async (payload) => {
  try {
    const response = await axios.post(ML_SERVICE_URL, payload, {
      headers: { 'Content-Type': 'application/json' },
      timeout: 5000
    });

    // Check if the Python backend reported success
    if (response.data && response.data.status === 'success') {
      // Return only the prediction object inside the 'data' key
      return response.data.data;
    } else {
      throw new Error('Python backend returned an unsuccessful status.');
    }
  } catch (error) {
    console.error('❌ Proxy Communication Error:', error.response?.data || error.message);
    throw new Error('Inference engine communication failed.');
  }
};

module.exports = {
  predictFeatures
};