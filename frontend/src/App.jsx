import React, { useState, useEffect, useRef, useCallback } from 'react';
import MapCanvas from './components/MapCanvas';
import ControlSidebar from './components/ControlSidebar';
import BottomConsoleControls from './components/BottomConsoleControls';

// =========================================================================
// SUB-COMPONENT: LIVE TRIP INSIGHTS (DRAGGABLE DRIVER HUD OVERLAY)
// =========================================================================
function LiveTripInsights({ predictionData }) {
  if (!predictionData) return null;

  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const dragStartRef = useRef({ x: 0, y: 0 });

  useEffect(() => {
    const handleMouseMove = (e) => {
      if (!isDragging) return;
      setOffset({
        x: e.clientX - dragStartRef.current.x,
        y: e.clientY - dragStartRef.current.y
      });
    };

    const handleMouseUp = () => setIsDragging(false);

    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
    }
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging]);

  const handleMouseDown = (e) => {
    if (e.target.closest('.drag-header-handle')) {
      setIsDragging(true);
      dragStartRef.current = { x: e.clientX - offset.x, y: e.clientY - offset.y };
      e.preventDefault();
    }
  };

  const hasTipData = predictionData.data?.tip_presence_probability !== undefined;
  const tipProbability = predictionData.data?.tip_presence_probability || 0;
  const tipDisplayPercent = `${(tipProbability * 100).toFixed(1)}%`;

  return (
    <div 
      style={{ transform: `translate(${offset.x}px, ${offset.y}px)` }}
      className="bg-white/95 backdrop-blur-md border border-slate-200/85 rounded-[24px] p-5 w-80 shadow-2xl animate-in fade-in slide-in-from-top-4 duration-300 relative select-none"
    >
      <div 
        onMouseDown={handleMouseDown}
        className="drag-header-handle flex items-center justify-between border-b border-slate-100 pb-3 mb-4 cursor-grab active:cursor-grabbing"
      >
        <div className="flex items-center space-x-2">
          <div className="grid grid-cols-2 gap-0.5 w-2 opacity-30">
            <div className="h-0.5 w-0.5 bg-slate-900 rounded-full"></div>
            <div className="h-0.5 w-0.5 bg-slate-900 rounded-full"></div>
            <div className="h-0.5 w-0.5 bg-slate-900 rounded-full"></div>
            <div className="h-0.5 w-0.5 bg-slate-900 rounded-full"></div>
          </div>
          <h3 className="text-[11px] font-black tracking-widest text-slate-400 uppercase">
            Live Trip Insights
          </h3>
        </div>
        <span className={`text-[9px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider ${predictionData.success ? 'bg-emerald-50 text-emerald-700 border border-emerald-200/60' : 'bg-red-50 text-red-700 border border-red-200'}`}>
          {predictionData.success ? 'Computed' : 'Failed'}
        </span>
      </div>

      {predictionData.success ? (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2">
            <div className="bg-slate-50/80 border border-slate-100 p-3 rounded-xl text-center shadow-sm">
              <p className="text-[9px] font-bold text-slate-400 uppercase tracking-wider mb-0.5">Trip Price</p>
              <p className="text-xl font-black text-slate-800 font-mono tracking-tight">
                ${predictionData.data?.predicted_revenue_amount?.toFixed(2) || '0.00'}
              </p>
            </div>

            <div className={`border p-3 rounded-xl text-center shadow-sm transition-colors duration-200 ${tipProbability >= 0.5 ? 'bg-emerald-50/40 border-emerald-100' : 'bg-slate-50/80 border-slate-100'}`}>
              <p className="text-[9px] font-bold text-slate-400 uppercase tracking-wider mb-0.5">Tip Likelihood</p>
              {hasTipData ? (
                <p className={`text-xl font-black font-mono tracking-tight ${tipProbability >= 0.5 ? 'text-emerald-600' : 'text-slate-700'}`}>
                  {tipDisplayPercent}
                </p>
              ) : (
                <p className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mt-1">N/A</p>
              )}
            </div>
          </div>

          <div className="space-y-2 text-xs">
            <div className="bg-slate-50/40 border border-slate-100/80 p-3 rounded-xl flex justify-between items-center shadow-sm">
              <span className="text-[9px] font-bold text-slate-400 uppercase tracking-wider">Route Efficiency Index</span>
              <span className="font-mono font-bold text-slate-700">
                {predictionData.data?.efficiency_score?.toFixed(4) || '0.0000'}
              </span>
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-red-50 border border-red-100 rounded-xl p-3 text-xs font-bold text-red-700 font-mono leading-relaxed">
          {predictionData.error || "Gateway validation issue."}
        </div>
      )}
    </div>
  );
}

// =========================================================================
// MAIN PIPELINE VIEW CONTAINER
// =========================================================================
export default function App() {
  const [demandData, setDemandData] = useState({ type: 'FeatureCollection', features: [] });
  const [predictionData, setPredictionData] = useState(null);
  const [isPredicting, setIsPredicting] = useState(false);
  
  const [systemStatus, setSystemStatus] = useState({ 
    gateway: 'OFFLINE', 
    database: 'OFFLINE' 
  });

  const [mapInstance, setMapInstance] = useState(null);
  const [mapLoaded, setMapLoaded] = useState(false);
  const [mapSelectionMode, setMapSelectionMode] = useState(null); 
  const [selectedCoords, setSelectedCoords] = useState(null);
  const [activeRouteCoords, setActiveRouteCoords] = useState(null);

  const currentViewportRef = useRef(null);

  // =========================================================================
  // DYNAMIC VIEWPORT DEMAND TELEMETRY HANDLER
  // =========================================================================
  const handleViewportChange = useCallback(async (viewportFootprint) => {
    if (!viewportFootprint) return;
    
    currentViewportRef.current = viewportFootprint;
    const { bbox, zoom } = viewportFootprint;
    const [minLng, minLat, maxLng, maxLat] = bbox;

    try {
      const response = await fetch(
        `/api/v1/spatial/demand-clusters?minLng=${minLng}&minLat=${minLat}&maxLng=${maxLng}&maxLat=${maxLat}&zoom=${zoom}`
      );
      
      if (!response.ok) {
        throw new Error(`Ingestion gateway caught exception: ${response.status}`);
      }
      
      const spatialPayload = await response.json();
      
      // Update data while preserving system status object integrity
      setDemandData(spatialPayload);
      setSystemStatus(prev => ({ ...prev, gateway: 'ONLINE', database: 'CONNECTED' }));
    } catch (err) {
      console.error("Telemetry spatial sync link down:", err.message);
      setSystemStatus(prev => ({ ...prev, gateway: 'DEGRADED', database: 'OFFLINE' }));
    }
  }, []);

  useEffect(() => {
    const refreshActiveViewportData = () => {
      if (currentViewportRef.current) {
        handleViewportChange(currentViewportRef.current);
      }
    };

    const synchronizationLoop = setInterval(refreshActiveViewportData, 30000);
    return () => clearInterval(synchronizationLoop);
  }, [handleViewportChange]);

  // =========================================================================
  // ML MODEL INFERENCE PIPELINE CALLER
  // =========================================================================
  const handleCalculateRoute = async (inferenceInputs) => {
    setIsPredicting(true);
    setPredictionData(null); 

    if (inferenceInputs?.pickup_coords && inferenceInputs?.dropoff_coords) {
      setActiveRouteCoords({
        pickup: inferenceInputs.pickup_coords,
        dropoff: inferenceInputs.dropoff_coords
      });
    } else if (inferenceInputs?.pickup && inferenceInputs?.dropoff) {
      setActiveRouteCoords({
        pickup: inferenceInputs.pickup,
        dropoff: inferenceInputs.dropoff
      });
    }

    const animationDelay = new Promise(resolve => setTimeout(resolve, 2000));

    const networkFetch = async () => {
      const response = await fetch('/api/v1/inference/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inferenceInputs)
      });

      if (!response.ok) {
        let serverErrorText = `Status Code: ${response.status}`;
        try {
          const errorPayload = await response.json();
          serverErrorText = errorPayload.error || JSON.stringify(errorPayload);
        } catch {
          serverErrorText = await response.text() || serverErrorText;
        }
        throw new Error(serverErrorText);
      }
      return response.json();
    };

    try {
      const [_, inferencePayload] = await Promise.all([animationDelay, networkFetch()]);
      setPredictionData(inferencePayload);
    } catch (err) {
      console.error("[MFLOPS HUB PROXY ROUTE CRASH]:", err.message);
      setPredictionData({
        success: false,
        error: `Backend Rejected Request: ${err.message}`
      });
    } finally {
      setIsPredicting(false);
    }
  };

  const handleMapClickSelection = (coords) => {
    setSelectedCoords(coords);
    setMapSelectionMode(null);
  };

  return (
    <div className="relative w-screen h-screen overflow-hidden bg-slate-950 select-none">
      
      <div className="absolute inset-0 pl-96 z-10 w-full h-full transition-all duration-300">
        <MapCanvas 
          demandData={demandData} 
          predictionData={predictionData}
          activeRouteCoords={activeRouteCoords}
          mapMode="dark"
          onMapInstance={setMapInstance}
          onMapLoad={setMapLoaded}
          mapSelectionMode={mapSelectionMode}
          onMapClickSelection={handleMapClickSelection}
          onViewportChange={handleViewportChange}
        />

        <div className="absolute top-6 right-6 z-30 w-80 pointer-events-auto space-y-4">
          {isPredicting && (
            <div className="bg-white/90 backdrop-blur-md border border-slate-200/80 rounded-2xl p-6 text-center shadow-xl animate-in fade-in zoom-in-95 duration-200">
              <div className="flex flex-col items-center justify-center py-4 space-y-4">
                <div className="relative flex items-center justify-center w-14 h-14">
                  <div className="absolute inset-0 rounded-full border-[3px] border-slate-100 border-t-slate-800 animate-spin" style={{ animationDuration: '0.8s' }}></div>
                  <div className="absolute inset-2 rounded-full border border-dashed border-slate-300 animate-spin" style={{ animationDirection: 'reverse', animationDuration: '4s' }}></div>
                  <div className="w-2 h-2 rounded-full bg-slate-800 animate-ping"></div>
                </div>
                <div className="space-y-1">
                  <h4 className="text-xs font-black tracking-widest text-slate-800 uppercase font-sans">Analyzing Matrices</h4>
                  <p className="text-[10px] tracking-wide text-slate-400 uppercase font-bold animate-pulse">Querying Pipeline Node...</p>
                </div>
              </div>
            </div>
          )}

          {!isPredicting && predictionData && (
            <LiveTripInsights predictionData={predictionData} />
          )}
        </div>
      </div>

      <ControlSidebar 
        demandData={demandData}
        predictionData={predictionData}
        isPredicting={isPredicting}
        onCalculateRoute={handleCalculateRoute}
        systemStatus={systemStatus}
        mapSelectionMode={mapSelectionMode}
        onEnableMapSelection={setMapSelectionMode}
        selectedCoords={selectedCoords}
        onRouteCoordsChange={setActiveRouteCoords} 
      />

      <BottomConsoleControls map={mapInstance} mapLoaded={mapLoaded} />
    </div>
  );
}