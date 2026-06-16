import React from 'react';
import DraggableModule from './DraggableModule';

export default function PerformanceMetricsPanel({ defaultX = 20, defaultY = 510 }) {
  return (
    <DraggableModule defaultX={defaultX} defaultY={defaultY} title="SYS // METRIC_TELEMETRY">
      <div className="text-[11px] font-mono text-slate-800 flex flex-col gap-3">
        
        {/* Metric Progress Tracker 1 */}
        <div>
          <div className="flex justify-between text-[10px] mb-1">
            <span className="text-slate-500 font-medium tracking-wide">FLEET DENSITY EFFICIENCY</span>
            <span className="text-sky-600 font-bold">91.6%</span>
          </div>
          <div className="w-full bg-slate-100 h-2 rounded border border-slate-200 overflow-hidden p-[1px]">
            <div className="bg-sky-500 h-full transition-all duration-500 rounded-sm" style={{ width: '91.6%' }} />
          </div>
        </div>

        {/* Metric Progress Tracker 2 */}
        <div>
          <div className="flex justify-between text-[10px] mb-1">
            <span className="text-slate-500 font-medium tracking-wide">GMM BINDING CONFIDENCE RATIO</span>
            <span className="text-emerald-600 font-bold">84.2%</span>
          </div>
          <div className="w-full bg-slate-100 h-2 rounded border border-slate-200 overflow-hidden p-[1px]">
            <div className="bg-emerald-500 h-full transition-all duration-500 rounded-sm" style={{ width: '84.2%' }} />
          </div>
        </div>

        {/* Metric Progress Tracker 3 */}
        <div>
          <div className="flex justify-between text-[10px] mb-1">
            <span className="text-slate-500 font-medium tracking-wide">SURGE PREDICT PENALTY DECAY</span>
            <span className="text-amber-600 font-bold">39.1%</span>
          </div>
          <div className="w-full bg-slate-100 h-2 rounded border border-slate-200 overflow-hidden p-[1px]">
            <div className="bg-amber-500 h-full transition-all duration-500 rounded-sm" style={{ width: '39.1%' }} />
          </div>
        </div>

        <div className="border-t border-slate-200 pt-2 flex justify-between text-[9px] text-slate-400 font-semibold">
          <div>NODE STATE: <span className="text-emerald-600">ONLINE</span></div>
          <div>STREAM LOGS: <span className="text-sky-600">NOMINAL</span></div>
        </div>
      </div>
    </DraggableModule>
  );
}