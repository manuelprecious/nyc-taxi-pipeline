import React from 'react';

export default function SpatialTab({ demandData }) {
  return (
    <div className="space-y-4 animate-in fade-in slide-in-from-left-2 duration-150">
      <div className="border-l-2 border-emerald-600 pl-3">
        <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wide">PostGIS Analytical Engine</h2>
        <p className="text-[10px] text-slate-400 mt-0.5">Native on-the-fly GeoJSON construction out of master feature tables.</p>
      </div>

      <div className="space-y-3">
        <div className="bg-white p-3 rounded-xl border border-slate-200 shadow-sm flex justify-between items-center">
          <span className="text-slate-500 text-[10px] uppercase">Ingested Core Feature Nodes</span>
          <span className="text-sm text-emerald-600 font-bold">{demandData?.features?.length || 0} Features</span>
        </div>

        {demandData?.features?.length > 0 && (
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-3">
            <h3 className="text-[10px] text-emerald-700 font-bold uppercase tracking-wider">Dynamic Active Features (Sample Row)</h3>
            
            <div className="space-y-2 text-[11px]">
              <div className="flex justify-between border-b border-slate-100 pb-1">
                <span className="text-slate-400">Vendor ID Protocol:</span>
                <span className="text-slate-800">"{demandData.features[0].properties?.vendor_id || 'N/A'}"</span>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-1">
                <span className="text-slate-400">Spatial GMM Bin:</span>
                <span className="text-slate-800">#{demandData.features[0].properties?.gmm_cluster || 'N/A'}</span>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-1">
                <span className="text-slate-400">Demand Intensity Vector:</span>
                <span className="text-slate-800">{demandData.features[0].properties?.demand_intensity || 'N/A'}</span>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-1">
                <span className="text-slate-400">Driver Efficiency Matrix:</span>
                <span className="text-slate-800 text-xs font-sans">
                  {demandData.features[0].properties?.efficiency_score?.toFixed(4) || 'N/A'}
                </span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}