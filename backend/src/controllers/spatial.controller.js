const spatialService = require('../services/spatial.service');

/**
 * Handles requests for real-time demand coordinate layers to render Mapbox heatmaps.
 */
const getDemandMap = async (req, res, next) => {
  try {
    // Allow the dashboard to pass a custom hour lookback, defaulting to 3 hours
    const lookback = parseInt(req.query.lookback, 10) || 3;

    if (isNaN(lookback) || lookback <= 0) {
      return res.status(400).json({
        success: false,
        error: 'Invalid lookback window. Must be a positive integer representing hours.'
      });
    }

    const geojson = await spatialService.getLiveDemandGeoJSON(lookback);

    // Send the direct GeoJSON payload back to the frontend
    return res.status(200).json(geojson);
  } catch (error) {
    // Forward unexpected failures to the global Express error handler
    next(error);
  }
};

/**
 * Handles dynamic bounding-box viewport queries for spatial demand clusters.
 */
const getDemandClusters = async (req, res, next) => {
  try {
    const minLng = parseFloat(req.query.minLng);
    const minLat = parseFloat(req.query.minLat);
    const maxLng = parseFloat(req.query.maxLng);
    const maxLat = parseFloat(req.query.maxLat);
    const zoom = parseFloat(req.query.zoom);

    // Guard matrix checking to validate client telemetry parameters
    if (isNaN(minLng) || isNaN(minLat) || isNaN(maxLng) || isNaN(maxLat)) {
      return res.status(400).json({
        success: false,
        error: 'Missing or invalid bounding box coordinate thresholds (minLng, minLat, maxLng, maxLat).'
      });
    }

    // Pass structured boundary data matrix into the spatial query service layer
    const geojson = await spatialService.getDemandClustersGeoJSON({
      minLng,
      minLat,
      maxLng,
      maxLat,
      zoom: isNaN(zoom) ? 12 : zoom
    });

    return res.status(200).json(geojson);
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getDemandMap,
  getDemandClusters
};