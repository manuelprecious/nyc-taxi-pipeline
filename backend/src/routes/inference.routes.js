const express = require('express');
const router = express.Router();
const inferenceController = require('../controllers/inference.controller');

// Route definition - ensured this correctly maps to the exported controller function
router.post('/predict', inferenceController.getPredictions);

module.exports = router;