import React from 'react';
import DraggableModule from './DraggableModule';

export default function RiderSimulationPanel({ defaultX = 360, defaultY = 20, selectedCoords, onPresetSelect, predictionData, isProcessing }) {
  const presets = [
    { name: 'Times Square Hub', lat: 40.7580, lng: -73.9855 },
    { name: 'JFK Airport Station', lat: 40.6413, lng: -73.7781 },
    { name: 'LaGuardia Air Terminal', lat: 40.7769, lng: -73.8740 }
  ];

  return (
    <DraggableModule defaultX={defaultX} defaultY={defaultY} title="MOCK // VEHICLE_TACTICAL_SIM">
      <div className="font-mono text-[11px] text-slate-700 flex flex-col gap-3">
        
        {/* Preset Targeting Hotkeys */}
        <div>
          <span className="text-[9px] font-bold text-slate-400 tracking-wide block mb-1.5 uppercase">GEOSPATIAL ANCHOR SPOOF</span>
          <div className="flex flex-col gap-1">
            {presets.map((preset, index) => (
              <button
                key={index}
                onClick={() => typeof onPresetSelect === 'function' && onPresetSelect(preset.lng, preset.lat)}
                className="w-full text-left px-2.5 py-1.5 bg-slate-50 hover:bg-sky-50 border border-slate-200 hover:border-sky-300 text-slate-700 hover:text-sky-800 rounded-md transition-all flex justify-between items-center font-medium shadow-sm"
              >
                <span>{preset.name}</span>
                <span className="text-[9px] text-slate-400 font-bold tracking-tight uppercase">LOAD Vector</span>
              </button>
            ))}
          </div>
        </div>

        {/* Selected Coordinates Status */}
        <div className="p-2 bg-slate-50 border border-slate-200 rounded-md shadow-inner">
          <span className="text-[9px] font-bold text-slate-400 tracking-wide block mb-0.5 uppercase">ACTIVE SCAN RETICLE</span>
          {selectedCoords ? (
            <div className="text-sky-700 font-bold">
              LNG: <span className="text-slate-800">{selectedCoords.lng?.toFixed(5)}</span> | 
              LAT: <span className="text-slate-800">{selectedCoords.lat?.toFixed(5)}</span>
            </div>
          ) : (
            <div className="text-amber-600 font-semibold animate-pulse">[ STANDBY: CLICK VIEWPORT GRID ]</div>
          )}
        </div>

        {/* Prediction Results Block */}
        <div className="p-2 bg-slate-50 border border-slate-200 rounded-md min-h-16 flex flex-col justify-center shadow-inner">
          {isProcessing ? (
            <div className="text-center text-sky-600 animate-pulse text-[10px] font-bold">
              CRUNCHING MULTI-VARIABLE INFERENCE MATRICES...
            </div>
          ) : predictionData ? (
            <div className="flex flex-col gap-1">
              <span className="text-[9px] font-bold text-slate-400 tracking-wide block uppercase">INFERENCE CORE RESPONSE</span>
              <div className="flex justify-between">
                <span className="text-slate-500 font-medium">DEMAND PRESSURE Index:</span>
                <span className="text-amber-600 font-bold">{predictionData?.estimated_demand_intensity?.toFixed(2) || '1.00'}x</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500 font-medium">ASSIGNED PICKUP HUB:</span>
                <span className="text-sky-700 font-bold">CLUSTER_{predictionData?.predicted_gmm_cluster ?? 'N/A'}</span>
              </div>
            </div>
          ) : (
            <div className="text-center text-slate-400 text-[10px] font-medium uppercase">
              [ NO PIPELINE RESPONSE IN MEMORY CACHE ]
            </div>
          )}
        </div>

      </div>
    </DraggableModule>
  );
}