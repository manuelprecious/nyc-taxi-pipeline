const { Pool } = require('pg');

// 1. Strict Environment Variable Validation
const requiredEnvVars = ['DB_USER', 'DB_HOST', 'DB_NAME', 'DB_PASSWORD', 'DB_PORT'];
const missingEnvVars = requiredEnvVars.filter(varName => !process.env[varName]);

if (missingEnvVars.length > 0) {
  console.error(`❌ CRITICAL CONFIGURATION ERROR: Missing required database environment variables: ${missingEnvVars.join(', ')}`);
  console.error(`💥 The application is crashing intentionally to prevent fallback to localhost.`);
  process.exit(1); // Forcefully crashes the Node process with a failure code
}

// 2. Initialize the connection pool with strict values (no || fallbacks)
const pool = new Pool({
  user: process.env.DB_USER,
  host: process.env.DB_HOST,
  database: process.env.DB_NAME,
  password: process.env.DB_PASSWORD,
  port: parseInt(process.env.DB_PORT, 10),
  max: 20,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000
});

// Test connection on initialization
pool.on('connect', () => {
  console.log('🐘 PostGIS Database pool connected successfully');
});

pool.on('error', (err) => {
  console.error('❌ Unexpected database pool error:', err.message);
  // Optional: If you want it to crash on subsequent unexpected runtime pool losses
  // process.exit(1); 
});

module.exports = {
  query: (text, params) => pool.query(text, params),
  pool
};