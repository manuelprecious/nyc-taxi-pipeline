import React from 'react';
import DraggableModule from './DraggableModule';

export default function MapLegendPanel({ defaultX = 690, defaultY = 20 }) {
  return (
    <DraggableModule defaultX={defaultX} defaultY={defaultY} title="SYS // MATRIX_COLOR_KEY">
      <div className="text-[11px] font-mono text-slate-700 flex flex-col gap-3">
        
        {/* Section 1: Spatial Demand Colors */}
        <div>
          <span className="text-[9px] font-bold text-slate-400 tracking-wide block mb-1.5 uppercase">
            SPATIAL HEAT hotspots
          </span>
          <div className="flex flex-col gap-1.5">
            <div className="flex items-center gap-3">
              <span className="h-3 w-3 rounded-full bg-[#0284c7] opacity-60 border border-sky-600 block shrink-0" />
              <div>
                <span className="font-bold text-sky-700 block leading-tight">LOW SURGE (0.0x - 0.5x)</span>
                <span className="text-[9px] text-slate-400">Stable allocation zone, standard volume</span>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <span className="h-3 w-3 rounded-full bg-[#ea580c] opacity-60 border border-orange-600 block shrink-0" />
              <div>
                <span className="font-bold text-orange-600 block leading-tight">ELEVATED DEMAND (0.6x - 1.2x)</span>
                <span className="text-[9px] text-slate-400">High booking activity density forming</span>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <span className="h-3 w-3 rounded-full bg-[#dc2626] opacity-60 border border-red-600 block shrink-0" />
              <div>
                <span className="font-bold text-red-600 block leading-tight">CRITICAL SURGE (1.3x+)</span>
                <span className="text-[9px] text-slate-400">Severe vehicle shortage, maximum multiplier</span>
              </div>
            </div>
          </div>
        </div>

        {/* Section 2: Vectors & Vectors */}
        <div className="border-t border-slate-200 pt-2">
          <span className="text-[9px] font-bold text-slate-400 tracking-wide block mb-1.5 uppercase">
            VECTOR NETWORKS
          </span>
          <div className="flex flex-col gap-1.5 text-[10px]">
            <div className="flex items-center gap-3">
              <span className="w-5 h-0.5 border-t-2 border-dashed border-sky-600 block shrink-0" />
              <span className="text-slate-500"><strong className="text-slate-700">Projected Route Trail:</strong> Vector path to nearest GMM cluster node</span>
            </div>
            <div className="flex items-center gap-3">
              <span className="w-5 h-0.5 bg-sky-500 block shrink-0" />
              <span className="text-slate-500"><strong className="text-slate-700">Chrono Trend Line:</strong> 24H predictive regression matrix curve</span>
            </div>
          </div>
        </div>

      </div>
    </DraggableModule>
  );
}