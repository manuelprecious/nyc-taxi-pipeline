const mlClient = require('../services/mlClient.service');

const getPredictions = async (req, res, next) => {
  try {
    // Exact payload object extraction structural check
    const { 
      pickup_longitude, 
      pickup_latitude, 
      dropoff_longitude, 
      dropoff_latitude, 
      lpep_pickup_datetime, 
      lpep_dropoff_datetime, 
      passenger_count, 
      trip_distance,
      VendorID,
      store_and_fwd_flag,
      RatecodeID,
      payment_type,
      trip_type
    } = req.body;
    
    console.log("Forwarding raw payload from React frontend to FastAPI:", req.body);

    // Hardened gatekeeper constraint mapping block
    if (
      pickup_longitude === undefined || 
      pickup_latitude === undefined || 
      dropoff_longitude === undefined ||
      dropoff_latitude === undefined ||
      !lpep_pickup_datetime || 
      !lpep_dropoff_datetime ||
      passenger_count === undefined || 
      trip_distance === undefined ||
      VendorID === undefined ||
      !store_and_fwd_flag ||
      RatecodeID === undefined ||
      payment_type === undefined ||
      trip_type === undefined
    ) {
      return res.status(400).json({ 
        success: false, 
        error: 'Validation failed: React frontend omitted required structural metadata or spatial fields.' 
      });
    }

    // Explicit transparent standard contract serialization pipeline map
    const payload = {
      pickup_latitude: parseFloat(pickup_latitude),
      pickup_longitude: parseFloat(pickup_longitude),
      dropoff_latitude: parseFloat(dropoff_latitude),
      dropoff_longitude: parseFloat(dropoff_longitude),
      passenger_count: parseInt(passenger_count),
      trip_distance: parseFloat(trip_distance),
      lpep_pickup_datetime: lpep_pickup_datetime.toString().replace('T', ' ').substring(0, 19),
      lpep_dropoff_datetime: lpep_dropoff_datetime.toString().replace('T', ' ').substring(0, 19),
      VendorID: parseInt(VendorID),
      store_and_fwd_flag: store_and_fwd_flag.toString(),
      RatecodeID: parseInt(RatecodeID),
      payment_type: parseInt(payment_type),
      trip_type: parseInt(trip_type)
    };

    // Execute direct proxy across HTTP translation client interface block
    const predictionResults = await mlClient.predictFeatures(payload);

    return res.status(200).json({ 
      success: true, 
      data: predictionResults 
    });
  } catch (error) {
    next(error);
  }
};

module.exports = {
  getPredictions
};