import React from 'react';

export default function TelemetryTab({ systemStatus }) {
  return (
    <div className="space-y-4 animate-in fade-in slide-in-from-left-2 duration-150">
      <div className="border-l-2 border-purple-600 pl-3">
        <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wide">Network Topology Mapping</h2>
        <p className="text-[10px] text-slate-400 mt-0.5">Isolated runtime environment status monitors.</p>
      </div>

      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-3">
        <div className="flex items-center justify-between border-b border-slate-100 pb-2">
          <span className="text-slate-500 text-[10px] uppercase">Express.js API Gateway</span>
          <span className={`px-2 py-0.5 rounded font-bold text-[10px] ${
            systemStatus.gateway === 'ONLINE' ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
          }`}>
            {systemStatus.gateway} (PORT 5000)
          </span>
        </div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2">
          <span className="text-slate-500 text-[10px] uppercase">PostgreSQL / PostGIS Engine</span>
          <span className={`px-2 py-0.5 rounded font-bold text-[10px] ${
            systemStatus.database === 'CONNECTED' ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
          }`}>
            {systemStatus.database} (PORT 5432)
          </span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-slate-500 text-[10px] uppercase">FastAPI ML Subsystem</span>
          <span className="px-2 py-0.5 rounded font-bold text-[10px] bg-cyan-50 text-cyan-700">
            BOUNDED (PORT 8000)
          </span>
        </div>
      </div>
    </div>
  );
}