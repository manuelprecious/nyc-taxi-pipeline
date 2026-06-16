const { Pool } = require('pg');

// Initialize the connection pool using standard environment variables
const pool = new Pool({
  user: process.env.DB_USER || 'postgres',
  host: process.env.DB_HOST || '127.0.0.1',
  database: process.env.DB_NAME || 'nyc_taxi_pipeline',
  password: process.env.DB_PASSWORD || 'postgres',
  port: process.env.DB_PORT || 5432,
  // Ensure the pool handles multiple concurrent dashboard queries efficiently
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
});

module.exports = {
  query: (text, params) => pool.query(text, params),
  pool
};