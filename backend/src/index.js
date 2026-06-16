require('dotenv').config();
const express = require('express');
const cors = require('cors');

// Import versioned route modules
const spatialRoutes = require('./routes/spatial.routes');
const inferenceRoutes = require('./routes/inference.routes');

const app = express();
const PORT = process.env.PORT || 5000;

// Global Middleware Configuration
app.use(cors());
app.use(express.json());

// Real-Time Request/Event Inspection Middleware
app.use((req, res, next) => {
  const startHrTime = process.hrtime();
  
  console.log(`\n==================================================`);
  console.log(`[INCOMING GATEWAY EVENT] ${req.method} -> ${req.originalUrl}`);
  console.log(`==================================================`);
  console.log(`Timestamp : ${new Date().toISOString()}`);
  console.log(`Client IP : ${req.ip || req.connection.remoteAddress}`);
  console.log(`Headers   : \n${JSON.stringify(req.headers, null, 2)}`);
  
  if (req.body && Object.keys(req.body).length > 0) {
    console.log(`Payload   : \n${JSON.stringify(req.body, null, 2)}`);
  } else {
    console.log(`Payload   : EMPTY (No content body passed)`);
  }
  console.log(`--------------------------------------------------`);

  // Intercept the final dispatch stream to log precise response telemetry
  const originalSend = res.send;
  res.send = function (body) {
    const elapsedHrTime = process.hrtime(startHrTime);
    const elapsedTimeInMs = (elapsedHrTime[0] * 1000 + elapsedHrTime[1] / 1e6).toFixed(2);

    console.log(`[OUTBOUND RESPONSE EVENT]`);
    console.log(`HTTP Status : ${res.statusCode}`);
    console.log(`Latency     : ${elapsedTimeInMs}ms`);
    console.log(`==================================================\n`);
    
    return originalSend.apply(res, arguments);
  };

  next();
});

// Mount API Gateway Route Layers
app.use('/api/v1/spatial', spatialRoutes);
app.use('/api/v1/inference', inferenceRoutes);

// Base Gateway Health Check Endpoint
app.get('/health', (req, res) => {
  res.status(200).json({
    status: 'UP',
    timestamp: new Date(),
    service: 'NYC Taxi Gateway API Pipeline'
  });
});

// Catch-all Resource Guard (404 Handler)
app.use((req, res, next) => {
  res.status(404).json({ 
    success: false, 
    error: 'The requested REST endpoint does not exist on this gateway.' 
  });
});

// Final Catch-All Global Error Handling Layer
app.use((err, req, res, next) => {
  console.error('❌ Global Gateway Exception Caught:', err.stack);
  res.status(500).json({
    success: false,
    error: err.message || 'Internal Server Infrastructure Error'
  });
});

// Expose Port and Awaken Service
app.listen(PORT, () => {
  console.log(`🚀 Express REST Gateway fully wired and humming on port ${PORT}`);
});