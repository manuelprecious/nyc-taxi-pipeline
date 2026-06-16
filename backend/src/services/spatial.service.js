const db = require('./db.service');

/**
 * Fetches recent taxi demand features and compiles them into a valid Mapbox GeoJSON FeatureCollection.
 * @param {number} hourLookback - The window of time to look back (ignored if testing historical data).
 * @returns {Promise<Object>} A fully formed GeoJSON payload built directly in PostgreSQL.
 */
const getLiveDemandGeoJSON = async (hourLookback = 3) => {
  // Built to match your precise columns and construct the geometry structure on the fly
  const query = `
    SELECT json_build_object(
      'type', 'FeatureCollection',
      'features', COALESCE(json_agg(
        json_build_object(
          'type', 'Feature',
          'geometry', ST_AsGeoJSON(ST_SetSRID(ST_MakePoint(t.pickup_longitude, t.pickup_latitude), 4326))::json,
          'properties', json_build_object(
            'vendor_id', t."VendorID",
            'lpep_pickup_datetime', t.lpep_pickup_datetime,
            'gmm_cluster', t.gmm_cluster,
            'demand_intensity', t.demand_intensity_index,
            'efficiency_score', t.efficiency_score
          )
        )
      ), '[]'::json)
    ) as geojson
    FROM (
      SELECT 
        "VendorID",
        lpep_pickup_datetime,
        gmm_cluster,
        demand_intensity_index,
        efficiency_score,
        pickup_longitude,
        pickup_latitude
      FROM master_taxi_features
      ORDER BY lpep_pickup_datetime DESC
      LIMIT 100 -- Small limit just to verify data streams instantly to the UI
    ) t;
  `;

  try {
    const res = await db.query(query);
    return res.rows[0].geojson;
  } catch (error) {
    console.error('❌ Spatial Data Compilation Error:', error.message);
    throw new Error(`Failed to retrieve geospatial dashboard layers: ${error.message}`);
  }
};

/**
 * Fetches taxi demand features bounded within a specific map viewport envelope.
 * @param {Object} bounds - Bounding box limits and current map scale.
 * @returns {Promise<Object>} Viewport-filtered GeoJSON FeatureCollection built directly in PostgreSQL.
 */
const getDemandClustersGeoJSON = async ({ minLng, minLat, maxLng, maxLat, zoom }) => {
  // Bounding box filter utilizing numeric inequalities for maximum compatibility and performance
  const query = `
    SELECT json_build_object(
      'type', 'FeatureCollection',
      'features', COALESCE(json_agg(
        json_build_object(
          'type', 'Feature',
          'geometry', ST_AsGeoJSON(ST_SetSRID(ST_MakePoint(t.pickup_longitude, t.pickup_latitude), 4326))::json,
          'properties', json_build_object(
            'vendor_id', t."VendorID",
            'lpep_pickup_datetime', t.lpep_pickup_datetime,
            'gmm_cluster', t.gmm_cluster,
            'demand_intensity', t.demand_intensity_index,
            'efficiency_score', t.efficiency_score
          )
        )
      ), '[]'::json)
    ) as geojson
    FROM (
      SELECT 
        "VendorID",
        lpep_pickup_datetime,
        gmm_cluster,
        demand_intensity_index,
        efficiency_score,
        pickup_longitude,
        pickup_latitude
      FROM master_taxi_features
      WHERE pickup_longitude >= $1 AND pickup_longitude <= $3
        AND pickup_latitude >= $2 AND pickup_latitude <= $4
      ORDER BY lpep_pickup_datetime DESC
      LIMIT 2500 -- Generous cutoff safety margin to handle massive spatial density points seamlessly
    ) t;
  `;

  const values = [minLng, minLat, maxLng, maxLat];

  try {
    const res = await db.query(query, values);
    return res.rows[0].geojson;
  } catch (error) {
    console.error('❌ Spatial Envelope Clustering Compilation Error:', error.message);
    throw new Error(`Failed to filter viewport geospatial layers: ${error.message}`);
  }
};

module.exports = {
  getLiveDemandGeoJSON,
  getDemandClustersGeoJSON
};