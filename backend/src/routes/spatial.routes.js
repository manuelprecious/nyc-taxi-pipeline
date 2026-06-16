const express = require('express');
const router = express.Router();
const spatialController = require('../controllers/spatial.controller');

// GET route for fetching live demand features formatted as GeoJSON
router.get('/demand', spatialController.getDemandMap);

// NEW: Spatial Viewport-Bounded Box Query for 130+ Clusters
router.get('/demand-clusters', spatialController.getDemandClusters);

module.exports = router;