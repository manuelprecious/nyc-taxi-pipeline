import React from 'react';
import DraggableModule from './DraggableModule';

export default function PredictionTablePanel({ defaultX = 360, defaultY = 480, history = [] }) {
  // Coerce variable fallback mapping structures safely to verify no layout crash states
  const validatedHistory = Array.isArray(history) ? history : [];

  return (
    <DraggableModule defaultX={defaultX} defaultY={defaultY} title="SYS // PIPELINE_EXECUTION_MATRIX">
      <div className="text-[10px] font-mono text-slate-700 w-full">
        {/* Table Headings */}
        <div className="grid grid-cols-3 border-b border-slate-300 pb-1.5 mb-1.5 font-bold text-slate-800 tracking-wider text-[9px]">
          <span>TARGET GRID</span>
          <span className="text-center">SURGE IDX</span>
          <span className="text-right">GMM CLUSTER</span>
        </div>
        
        {/* Scrollable Body List Grid */}
        <div className="flex flex-col gap-1 max-h-32 overflow-y-auto pr-1 scrollbar-thin scrollbar-thumb-slate-200">
          {validatedHistory.length === 0 ? (
            <div className="text-slate-400 text-center py-6 border border-dashed border-slate-200 rounded-md bg-slate-50/50 font-mono tracking-wide">
              [ NO TERMINAL OPERATIONS REGISTERED ]
            </div>
          ) : (
            validatedHistory.map((item, idx) => {
              const safeLng = typeof item?.lng === 'number' ? item.lng.toFixed(3) : '0.000';
              const safeLat = typeof item?.lat === 'number' ? item.lat.toFixed(3) : '0.000';
              const safeIntensity = typeof item?.intensity === 'number' ? item.intensity : 1.0;
              const safeCluster = item?.cluster !== undefined ? item.cluster : '0';

              return (
                <div 
                  key={idx} 
                  className="grid grid-cols-3 font-mono text-slate-600 py-1 px-1 border-b border-slate-100 hover:bg-slate-50 rounded transition-colors"
                >
                  <span className="text-sky-700 font-semibold">
                    {safeLng}, {safeLat}
                  </span>
                  <span className={`text-center font-bold ${
                    safeIntensity > 1.2 ? 'text-red-600' : safeIntensity > 0.7 ? 'text-amber-600' : 'text-emerald-600'
                  }`}>
                    {safeIntensity.toFixed(2)}x
                  </span>
                  <span className="text-right text-slate-400 font-bold uppercase">
                    SIG_{safeCluster}
                  </span>
                </div>
              );
            })
          )}
        </div>
      </div>
    </DraggableModule>
  );
}