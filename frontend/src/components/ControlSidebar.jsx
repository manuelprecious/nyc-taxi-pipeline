import React, { useState } from 'react';
import InferenceTab from './tabs/InferenceTab';
import SpatialTab from './tabs/SpatialTab';
import AnalyticsTab from './tabs/AnalyticsTab';
import TelemetryTab from './tabs/TelemetryTab';

export default function ControlSidebar({ 
  demandData, 
  predictionData, 
  isPredicting, 
  onCalculateRoute,
  systemStatus,
  // === PASSTHROUGH PROPS ADDED BELOW TO BRIDGE SIDEBAR TO APP.JSX ===
  mapSelectionMode,
  onEnableMapSelection,
  selectedCoords,
  onRouteCoordsChange 
}) {
  const [activeTab, setActiveTab] = useState('routing'); // 'routing' | 'spatial' | 'analytics' | 'telemetry'

  return (
    <div className="absolute top-0 left-0 z-50 h-screen w-96 bg-white border-r border-slate-200 shadow-[5px_0_25px_rgba(0,0,0,0.08)] flex flex-col text-slate-800 font-mono text-xs">
      
      {/* SIDEBAR DASHBOARD HEADER */}
      <div className="p-6 bg-slate-50 border-b border-slate-200">
        <div className="flex items-center gap-2 mb-1">
          <div className="w-2 h-2 rounded-full bg-cyan-600 animate-pulse" />
          <h1 className="text-sm font-bold tracking-wider text-slate-900">NYC TAXI BEHAVIORAL PIPELINE</h1>
        </div>
        <p className="text-[10px] text-slate-400 uppercase tracking-widest font-bold">Predictive Intelligence Gateway</p>
      </div>

      {/* DASHBOARD MASTER MENU SYSTEM */}
      <nav className="grid grid-cols-4 bg-slate-100 border-b border-slate-200 p-1.5 gap-1">
        <button
          onClick={() => setActiveTab('routing')}
          className={`py-2 rounded-lg text-[9px] font-bold tracking-tighter uppercase transition-all text-center ${
            activeTab === 'routing' ? 'bg-cyan-600 text-white shadow-md' : 'text-slate-600 hover:bg-slate-200 hover:text-slate-900'
          }`}
        >
          ML Model
        </button>
        <button
          onClick={() => setActiveTab('spatial')}
          className={`py-2 rounded-lg text-[9px] font-bold tracking-tighter uppercase transition-all text-center ${
            activeTab === 'spatial' ? 'bg-emerald-600 text-white shadow-md' : 'text-slate-600 hover:bg-slate-200 hover:text-slate-900'
          }`}
        >
          PostGIS
        </button>
        <button
          onClick={() => setActiveTab('analytics')}
          className={`py-2 rounded-lg text-[9px] font-bold tracking-tighter uppercase transition-all text-center ${
            activeTab === 'amber' ? 'bg-amber-600 text-white shadow-md' : 'text-slate-600 hover:bg-slate-200 hover:text-slate-900'
          }`}
        >
          Analytics
        </button>
        <button
          onClick={() => setActiveTab('telemetry')}
          className={`py-2 rounded-lg text-[9px] font-bold tracking-tighter uppercase transition-all text-center ${
            activeTab === 'telemetry' ? 'bg-purple-600 text-white shadow-md' : 'text-slate-600 hover:bg-slate-200 hover:text-slate-900'
          }`}
        >
          Nodes
        </button>
      </nav>

      {/* MAIN ROUTED ROUTER VIEWPORT */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/60">
        {activeTab === 'routing' && (
          <InferenceTab 
            predictionData={predictionData} 
            isPredicting={isPredicting} 
            onCalculateRoute={onCalculateRoute} 
            // === DISPATCH LIVE STATE MATRIX DATA UPWARDS ===
            mapSelectionMode={mapSelectionMode}
            onEnableMapSelection={onEnableMapSelection}
            selectedCoords={selectedCoords}
            onRouteCoordsChange={onRouteCoordsChange}
          />
        )}
        {activeTab === 'spatial' && (
          <SpatialTab 
            demandData={demandData} 
          />
        )}
        {activeTab === 'analytics' && (
          <AnalyticsTab />
        )}
        {activeTab === 'telemetry' && (
          <TelemetryTab 
            systemStatus={systemStatus} 
          />
        )}
      </div>

    </div>
  );
}