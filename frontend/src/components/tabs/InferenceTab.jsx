import React, { useState, useEffect } from 'react';

export default function InferenceTab({
  predictionData,
  isPredicting,
  onCalculateRoute,
  onEnableMapSelection,
  mapSelectionMode,
  selectedCoords,
  onRouteCoordsChange // <-- NEW PROP: Intercepts real-time coordinate shifts
}) {
  const [pickupAddress, setPickupAddress] = useState('Grand Central Terminal');
  const [dropoffAddress, setDropoffAddress] = useState('Times Square');

  const [pickupCoords, setPickupCoords] = useState({ lat: 40.7527, lng: -73.9772 });
  const [dropoffCoords, setDropoffCoords] = useState({ lat: 40.7580, lng: -73.9855 });

  const [suggestions, setSuggestions] = useState({ pickup: [], dropoff: [] });

  const [pickupTime, setPickupTime] = useState('2026-06-16 16:00:00');
  const [passengerCount, setPassengerCount] = useState(1);
  const [tripDistance, setTripDistance] = useState(2.5);

  const [vendorId, setVendorId] = useState(2); 
  const [rateCodeId, setRateCodeId] = useState(1); 
  const [paymentType, setPaymentType] = useState(1); 

  // Financial Parameter Interface States
  const [baseFare, setBaseFare] = useState(12.00);
  const [extra, setExtra] = useState(1.00);
  const [mtaTax, setMtaTax] = useState(0.50);

  const storeAndFwdFlag = 'N';
  const tripType = 1;

  const TOKEN = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN;

  // =========================================================
  // NEW EFFECT: LIVE VIEWPORT GEOMETRY SYNCHRONIZER
  // =========================================================
  // Automatically pushes coordinates up to the map layer whenever they change
  useEffect(() => {
    if (onRouteCoordsChange) {
      onRouteCoordsChange({
        pickup: pickupCoords,
        dropoff: dropoffCoords
      });
    }
  }, [pickupCoords, dropoffCoords, onRouteCoordsChange]);

  // 1. Sync coordinates targeted via interactive Map clicks
  useEffect(() => {
    if (selectedCoords && mapSelectionMode) {
      if (mapSelectionMode === 'pickup') {
        setPickupCoords(selectedCoords);
        setPickupAddress(`${selectedCoords.lat.toFixed(6)}, ${selectedCoords.lng.toFixed(6)}`);
      } else if (mapSelectionMode === 'dropoff') {
        setDropoffCoords(selectedCoords);
        setDropoffAddress(`${selectedCoords.lat.toFixed(6)}, ${selectedCoords.lng.toFixed(6)}`);
      }
    }
  }, [selectedCoords, mapSelectionMode]);

  // 2. Real-time road network routing query engine
  useEffect(() => {
    const fetchExactDrivingDistance = async () => {
      if (!pickupCoords || !dropoffCoords) return;
      if (pickupCoords.lat === 40.7527 && dropoffCoords.lat === 40.7580) return;

      try {
        const coordinateString = `${pickupCoords.lng},${pickupCoords.lat};${dropoffCoords.lng},${dropoffCoords.lat}`;
        const response = await fetch(
          `https://api.mapbox.com/directions/v5/mapbox/driving/${coordinateString}?access_token=${TOKEN}&overview=false`
        );
        const data = await response.json();

        if (data.routes && data.routes.length > 0) {
          const distanceInMeters = data.routes[0].distance;
          const distanceInMiles = distanceInMeters * 0.000621371;
          setTripDistance(parseFloat(distanceInMiles.toFixed(2)));
        }
      } catch (err) {
        console.error("Mapbox Odometer routing payload acquisition failed:", err);
      }
    };

    fetchExactDrivingDistance();
  }, [pickupCoords, dropoffCoords, TOKEN]);

  // 3. LOGGING CHECKPOINT: Intercepts backend payload before layout updates
  useEffect(() => {
    if (predictionData) {
      console.log("==================================================");
      console.log("📊 [BACKEND INFERENCE RESPONSE RECEIVED IN SIDEBAR]");
      console.log("Raw Server Payload Object:", predictionData);
      console.log("==================================================");
    }
  }, [predictionData]);

  const fetchSuggestions = async (query, field) => {
    if (query.length < 3) {
      setSuggestions(prev => ({ ...prev, [field]: [] }));
      return;
    }
    try {
      const response = await fetch(
        `https://api.mapbox.com/geocoding/v5/mapbox.places/${encodeURIComponent(query)}.json?access_token=${TOKEN}&autocomplete=true&limit=5`
      );
      const data = await response.json();
      setSuggestions(prev => ({ ...prev, [field]: data.features || [] }));
    } catch (err) {
      console.error("Autocomplete failed:", err);
    }
  };

  const handleInputChange = (e, field) => {
    const value = e.target.value;
    if (field === 'pickup') {
      setPickupAddress(value);
    } else {
      setDropoffAddress(value);
    }
    fetchSuggestions(value, field);
  };

  const selectSuggestion = (suggestion, field) => {
    const [lng, lat] = suggestion.center;
    if (field === 'pickup') {
      setPickupAddress(suggestion.place_name);
      setPickupCoords({ lat, lng });
    } else {
      setDropoffAddress(suggestion.place_name);
      setDropoffCoords({ lat, lng });
    }
    setSuggestions(prev => ({ ...prev, [field]: [] }));
  };

  const handleSubmitInference = (e) => {
    e.preventDefault();

    const baseDate = new Date(pickupTime.replace(' ', 'T'));
    const computedDropoffDate = new Date(baseDate.getTime() + 15 * 60 * 1000);

    const formatTimestamp = (dateObj) => {
      if (isNaN(dateObj.getTime())) return pickupTime;
      return dateObj.toISOString().replace('T', ' ').substring(0, 19);
    };

    const payload = {
      pickup_latitude: parseFloat(pickupCoords.lat),
      pickup_longitude: parseFloat(pickupCoords.lng),
      dropoff_latitude: parseFloat(dropoffCoords.lat),
      dropoff_longitude: parseFloat(dropoffCoords.lng),
      passenger_count: parseInt(passengerCount) || 1,
      trip_distance: parseFloat(tripDistance) || 0.0,
      lpep_pickup_datetime: formatTimestamp(baseDate),
      lpep_dropoff_datetime: formatTimestamp(computedDropoffDate),
      VendorID: parseInt(vendorId),
      RatecodeID: parseInt(rateCodeId),
      payment_type: parseInt(paymentType),
      store_and_fwd_flag: storeAndFwdFlag,
      trip_type: parseInt(tripType),
      
      fare_amount: parseFloat(baseFare) || 0.0,
      extra: parseFloat(extra) || 0.0,
      mta_tax: parseFloat(mtaTax) || 0.0,
      
      tip_amount: 0.0,
      tolls_amount: 0.0,
      improvement_surcharge: 1.0,
      congestion_surcharge: 0.0,
      total_amount: parseFloat(baseFare) + parseFloat(extra) + parseFloat(mtaTax) + 1.0
    };

    onCalculateRoute(payload);
  };

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-left-2 duration-300">
      <div className="flex items-center justify-between border-b border-slate-200 pb-3">
        <h2 className="text-sm font-black text-slate-800 uppercase tracking-widest">Trip Planner</h2>
        <span className="text-[10px] bg-green-100 text-green-800 px-2 py-0.5 rounded font-bold uppercase">Ready</span>
      </div>

      <form onSubmit={handleSubmitInference} className="space-y-6">
        {/* Section 1: Route Definition */}
        <div className="space-y-4">
          <p className="text-[9px] font-bold text-slate-400 uppercase tracking-widest">1. Route Definition</p>

          <div className="space-y-3">
            <div className="relative">
              <div className="flex justify-between items-center mb-1">
                <label className="text-[10px] font-bold text-slate-600 uppercase">Pickup Location</label>
                <button
                  type="button"
                  onClick={() => onEnableMapSelection('pickup')}
                  className={`text-[9px] px-2 py-0.5 rounded transition-colors ${mapSelectionMode === 'pickup' ? 'bg-green-600 text-white' : 'bg-slate-100 text-slate-500 hover:bg-slate-200'}`}
                >
                  {mapSelectionMode === 'pickup' ? 'Selecting...' : 'Select on Map'}
                </button>
              </div>
              <input
                type="text"
                value={pickupAddress}
                onChange={(e) => handleInputChange(e, 'pickup')}
                className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-xs focus:ring-2 focus:ring-green-500 outline-none"
                placeholder="Type address or use map select"
              />
              {suggestions.pickup.length > 0 && (
                <ul className="absolute z-50 w-full bg-white border border-slate-200 rounded shadow-lg mt-1 max-h-40 overflow-y-auto">
                  {suggestions.pickup.map((s, i) => (
                    <li
                      key={i}
                      onClick={() => selectSuggestion(s, 'pickup')}
                      className="px-3 py-2 text-[11px] hover:bg-slate-100 cursor-pointer border-b last:border-b-0"
                    >
                      {s.place_name}
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="relative">
              <div className="flex justify-between items-center mb-1">
                <label className="text-[10px] font-bold text-slate-600 uppercase">Dropoff Location</label>
                <button
                  type="button"
                  onClick={() => onEnableMapSelection('dropoff')}
                  className={`text-[9px] px-2 py-0.5 rounded transition-colors ${mapSelectionMode === 'dropoff' ? 'bg-green-600 text-white' : 'bg-slate-100 text-slate-500 hover:bg-slate-200'}`}
                >
                  {mapSelectionMode === 'dropoff' ? 'Selecting...' : 'Select on Map'}
                </button>
              </div>
              <input
                type="text"
                value={dropoffAddress}
                onChange={(e) => handleInputChange(e, 'dropoff')}
                className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-xs focus:ring-2 focus:ring-green-500 outline-none"
                placeholder="Type address or use map select"
              />
              {suggestions.dropoff.length > 0 && (
                <ul className="absolute z-50 w-full bg-white border border-slate-200 rounded shadow-lg mt-1 max-h-40 overflow-y-auto">
                  {suggestions.dropoff.map((s, i) => (
                    <li
                      key={i}
                      onClick={() => selectSuggestion(s, 'dropoff')}
                      className="px-3 py-2 text-[11px] hover:bg-slate-100 cursor-pointer border-b last:border-b-0"
                    >
                      {s.place_name}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>

        {/* Temporal Constraints */}
        <div className="space-y-1">
          <label className="text-[10px] font-bold text-slate-600 uppercase">Pickup Timestamp</label>
          <input
            type="text"
            value={pickupTime}
            onChange={(e) => setPickupTime(e.target.value)}
            className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-xs font-mono"
            placeholder="YYYY-MM-DD HH:mm:ss"
          />
        </div>

        {/* Quantities Layout */}
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-1">
            <label className="text-[10px] font-bold text-slate-600 uppercase">Passengers</label>
            <input
              type="number"
              value={passengerCount}
              onChange={(e) => setPassengerCount(e.target.value)}
              className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-xs"
            />
          </div>
          <div className="space-y-1">
            <label className="text-[10px] font-bold text-slate-400 uppercase">Distance (mi)</label>
            <input
              type="number"
              step="0.1"
              value={tripDistance}
              readOnly
              className="w-full bg-slate-100 border border-slate-200 rounded-lg px-3 py-2 text-xs text-slate-500 cursor-not-allowed font-bold font-mono"
            />
          </div>
        </div>

        {/* Section 2 & 3: Advanced Preferences */}
        <div className="bg-slate-50 p-4 rounded-xl border border-slate-100 space-y-4">
          <div>
            <p className="text-[9px] font-bold text-slate-400 uppercase tracking-widest">2. Advanced Preferences</p>
            <div className="grid grid-cols-3 gap-2 mt-2">
              <div className="space-y-1">
                <label className="text-[9px] text-slate-500 uppercase">Vendor</label>
                <select value={vendorId} onChange={(e) => setVendorId(e.target.value)} className="w-full bg-white border border-slate-200 rounded p-1 text-[10px]">
                  <option value="1">Creative</option>
                  <option value="2">VeriFone</option>
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-[9px] text-slate-500 uppercase">Rate ID</label>
                <select value={rateCodeId} onChange={(e) => setRateCodeId(e.target.value)} className="w-full bg-white border border-slate-200 rounded p-1 text-[10px]">
                  <option value="1">Standard</option>
                  <option value="2">JFK</option>
                  <option value="3">Newark</option>
                  <option value="4">Nassau</option>
                  <option value="5">Negotiated</option>
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-[9px] text-slate-500 uppercase">Payment</label>
                <select value={paymentType} onChange={(e) => setPaymentType(e.target.value)} className="w-full bg-white border border-slate-200 rounded p-1 text-[10px]">
                  <option value="1">Credit Card</option>
                  <option value="2">Cash</option>
                </select>
              </div>
            </div>
          </div>

          <div className="border-t border-slate-200 pt-3">
            <p className="text-[9px] font-bold text-slate-400 uppercase tracking-widest">3. Financial Structures</p>
            <div className="grid grid-cols-3 gap-2 mt-2">
              <div className="space-y-1">
                <label className="text-[9px] text-slate-500 uppercase">Base Fare ($)</label>
                <input
                  type="number"
                  step="0.5"
                  value={baseFare}
                  onChange={(e) => setBaseFare(e.target.value)}
                  className="w-full bg-white border border-slate-200 rounded p-1 text-[10px] font-mono"
                />
              </div>
              <div className="space-y-1">
                <label className="text-[9px] text-slate-500 uppercase">Extra ($)</label>
                <input
                  type="number"
                  step="0.5"
                  value={extra}
                  onChange={(e) => setExtra(e.target.value)}
                  className="w-full bg-white border border-slate-200 rounded p-1 text-[10px] font-mono"
                />
              </div>
              <div className="space-y-1">
                <label className="text-[9px] text-slate-500 uppercase">MTA Tax ($)</label>
                <input
                  type="number"
                  step="0.1"
                  value={mtaTax}
                  onChange={(e) => setMtaTax(e.target.value)}
                  className="w-full bg-white border border-slate-200 rounded p-1 text-[10px] font-mono"
                />
              </div>
            </div>
          </div>
        </div>

        <button
          type="submit"
          disabled={isPredicting}
          className="w-full bg-slate-900 hover:bg-green-700 disabled:bg-slate-400 text-white font-bold py-3 rounded-xl text-xs uppercase tracking-widest transition-all shadow-lg"
        >
          {isPredicting ? 'Computing Matrix...' : 'Run Prediction'}
        </button>
      </form>
    </div>
  );
}