import React, { useState, useEffect } from 'react';

export default function AnalyticsTab({ predictionData = null }) {
  // Toggle switches governing active visibility of floating windows
  const [showTemporalLine, setShowTemporalLine] = useState(true);
  const [showClusterMatrix, setShowClusterMatrix] = useState(true);

  // Layout positions initialized for top-left layout projection origins
  const [timePos, setTimePos] = useState({ x: 415, y: 520 });
  const [matrixPos, setMatrixPos] = useState({ x: 415, y: 24 });

  // Active mouse state flags for tracking drags
  const [activeDrag, setActiveDrag] = useState(null); 
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });

  // GPU-Optimized mouse coordinator tracking pipeline
  useEffect(() => {
    const handleMouseMove = (e) => {
      if (!activeDrag) return;
      
      if (activeDrag === 'time') {
        setTimePos({
          x: e.clientX - dragOffset.x,
          y: e.clientY - dragOffset.y
        });
      } else if (activeDrag === 'matrix') {
        setMatrixPos({
          x: e.clientX - dragOffset.x,
          y: e.clientY - dragOffset.y
        });
      }
    };

    const handleMouseUp = () => {
      setActiveDrag(null);
    };

    if (activeDrag) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
    }

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [activeDrag, dragOffset]);

  const startDrag = (type, e, currentPos) => {
    if (e.button !== 0) return; 
    setActiveDrag(type);
    setDragOffset({
      x: e.clientX - currentPos.x,
      y: e.clientY - currentPos.y
    });
    e.stopPropagation();
    e.preventDefault();
  };

  const twelveHourSeries = [
    { hour: '04:00 AM', load: 15,  x: 80,  y: 145, surge: '1.0x' },
    { hour: '06:00 AM', load: 35,  x: 180, y: 125, surge: '1.0x' },
    { hour: '08:00 AM', load: 110, x: 280, y: 60,  surge: '1.8x' },
    { hour: '10:00 AM', load: 85,  x: 380, y: 85,  surge: '1.4x' },
    { hour: '12:00 PM', load: 65,  x: 480, y: 105, surge: '1.1x' },
    { hour: '02:00 PM', load: 55,  x: 580, y: 115, surge: '1.0x' },
    { hour: '04:00 PM', load: 90,  x: 680, y: 80,  surge: '1.5x' },
    { hour: '06:00 PM', load: 135, x: 770, y: 35,  surge: '2.2x' },
    { hour: '08:00 PM', load: 105, x: 870, y: 65,  surge: '1.7x' },
    { hour: '10:00 PM', load: 70,  x: 970, y: 100, surge: '1.2x' },
    { hour: '12:00 AM', load: 50,  x: 1070,y: 120, surge: '1.0x' },
    { hour: '02:00 AM', load: 20,  x: 1170,y: 140, surge: '1.0x' }
  ];

  const fallbackMetrics = [
    { label: "Global Model Lambda", value: "0.8423", status: "Nominal" },
    { label: "Mean Absolute Error (MAE)", value: "2.14 min", status: "Optimal" },
    { label: "Active Partition Bounds", value: "EHR-99", status: "Locked" }
  ];

  return (
    <div className="space-y-4 animate-in fade-in slide-in-from-left-2 duration-150">
      
      {/* SIDEBAR CONFIGURATION CONTROLS */}
      <div className="border-l-2 border-amber-600 pl-3">
        <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wide">Pipeline Metrics Engine</h2>
        <p className="text-[10px] text-slate-400 mt-0.5">Control layer for floating viewport instrumentation widgets.</p>
      </div>

      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-3">
        <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider block">Active Viewport Overlays</span>
        
        <button
          onClick={() => setShowTemporalLine(!showTemporalLine)}
          className={`w-full flex items-center justify-between p-3 rounded-lg border font-bold text-[10px] uppercase transition-all ${
            showTemporalLine ? 'bg-amber-50 border-amber-200 text-amber-800 shadow-inner' : 'bg-slate-50 border-slate-200 text-slate-500 hover:bg-slate-100'
          }`}
        >
          <span>12-Hour Volatility Timeline</span>
          <span>{showTemporalLine ? '● ACTIVE (DRAGGABLE)' : '○ HIDDEN'}</span>
        </button>

        <button
          onClick={() => setShowClusterMatrix(!showClusterMatrix)}
          className={`w-full flex items-center justify-between p-3 rounded-lg border font-bold text-[10px] uppercase transition-all ${
            showClusterMatrix ? 'bg-amber-50 border-amber-200 text-amber-800 shadow-inner' : 'bg-slate-50 border-slate-200 text-slate-500 hover:bg-slate-100'
          }`}
        >
          <span>Cluster Desynchronization Array</span>
          <span>{showClusterMatrix ? '● ACTIVE (DRAGGABLE)' : '○ HIDDEN'}</span>
        </button>
      </div>

      {/* FLOATING NODE A: HARDWARE ACCELERATED WIDE 12-HOUR CHRONO OVERLAY */}
      {showTemporalLine && (
        <div 
          style={{ 
            transform: `translate3d(${timePos.x}px, ${timePos.y}px, 0)`,
            width: 'calc(100vw - 440px)', 
            minWidth: '850px' 
          }}
          className="fixed top-0 left-0 h-80 bg-white/95 backdrop-blur-md border border-slate-200 rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.12)] p-5 z-40 flex flex-col justify-between select-none will-change-transform"
        >
          <div 
            onMouseDown={(e) => startDrag('time', e, timePos)}
            className="flex items-center justify-between border-b border-slate-100 pb-2 cursor-grab active:cursor-grabbing bg-slate-50 p-2 rounded-lg -mt-1 -mx-1"
          >
            <div className="flex items-center gap-3">
              <div className="flex flex-col gap-0.5">
                <span className="w-5 h-0.5 bg-slate-400 rounded-full" />
                <span className="w-5 h-0.5 bg-slate-400 rounded-full" />
              </div>
              <span className="font-bold text-[10px] tracking-wider text-slate-700 uppercase">12-Hour Continuous Spatial Volatility Engine</span>
            </div>
            <span className="text-[8px] bg-slate-200/80 px-2 py-0.5 rounded font-bold text-slate-500 tracking-wider uppercase">GPU Accelerated</span>
          </div>

          <div className="flex-1 relative mt-3 h-full">
            <svg className="w-full h-full overflow-visible font-mono" viewBox="0 0 1250 240" preserveAspectRatio="none">
              <line x1="60" y1="35"  x2="1220" y2="35"  stroke="#f1f5f9" strokeWidth="1.5" />
              <line x1="60" y1="70"  x2="1220" y2="70"  stroke="#f1f5f9" strokeWidth="1" strokeDasharray="4,4" />
              <line x1="60" y1="105" x2="1220" y2="105" stroke="#f1f5f9" strokeWidth="1" strokeDasharray="4,4" />
              <line x1="60" y1="145" x2="1220" y2="145" stroke="#cbd5e1" strokeWidth="1.5" />
              <line x1="60" y1="15" x2="60" y2="145" stroke="#94a3b8" strokeWidth="1.5" />

              <text x="45" y="39"  textAnchor="end" className="fill-slate-400 font-bold text-[10px]">150 -</text>
              <text x="45" y="74"  textAnchor="end" className="fill-slate-400 font-bold text-[10px]">100 -</text>
              <text x="45" y="109" textAnchor="end" className="fill-slate-400 font-bold text-[10px]">50 -</text>
              <text x="45" y="149" textAnchor="end" className="fill-slate-500 font-bold text-[10px]">0 -</text>

              <path
                d="M 80,145 L 180,125 L 280,60 L 380,85 L 480,105 L 580,115 L 680,80 L 770,35 L 870,65 L 970,100 L 1070,120 L 1170,140"
                fill="none"
                stroke="url(#amberSplineGrad)"
                strokeWidth="4"
                strokeLinecap="round"
                strokeLinejoin="round"
              />

              <defs>
                <linearGradient id="amberSplineGrad" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#d97706" />
                  <stop offset="30%" stopColor="#ef4444" />
                  <stop offset="70%" stopColor="#f59e0b" />
                  <stop offset="100%" stopColor="#78350f" />
                </linearGradient>
              </defs>

              {twelveHourSeries.map((pt, idx) => (
                <g key={idx}>
                  {pt.load > 100 && (
                    <circle cx={pt.x} cy={pt.y} r="8" className="fill-rose-500/20 animate-ping" />
                  )}
                  <circle cx={pt.x} cy={pt.y} r="4.5" className={pt.load > 100 ? 'fill-rose-600' : 'fill-amber-600'} stroke="#ffffff" strokeWidth="2" />
                  <text x={pt.x} y={pt.y - 12} textAnchor="middle" className={`font-sans font-bold text-[10px] ${pt.load > 100 ? 'fill-rose-600 font-black' : 'fill-slate-700'}`}>
                    {pt.load}
                  </text>
                  <text x={pt.x} y={175} textAnchor="middle" className="fill-slate-800 font-mono font-bold text-[10px]">
                    {pt.hour}
                  </text>
                  <text x={pt.x} y={192} textAnchor="middle" className={`font-sans text-[9px] font-bold ${pt.load > 100 ? 'fill-rose-600 font-black' : 'fill-slate-400'}`}>
                    {pt.surge}
                  </text>
                </g>
              ))}
            </svg>
          </div>
        </div>
      )}

      {/* FLOATING NODE B: AUXILIARY MODEL STATUS RUNTIME MONITOR MATRIX */}
      {showClusterMatrix && (
        <div 
          style={{ transform: `translate3d(${matrixPos.x}px, ${matrixPos.y}px, 0)` }}
          className="fixed top-0 left-0 w-80 bg-white/95 backdrop-blur-md border border-slate-200 rounded-2xl shadow-[0_20px_40px_rgba(0,0,0,0.1)] p-4 z-40 space-y-3.5 select-none will-change-transform"
        >
          <div 
            onMouseDown={(e) => startDrag('matrix', e, matrixPos)}
            className="flex items-center justify-between border-b border-slate-100 pb-2 cursor-grab active:cursor-grabbing bg-slate-50 p-2 rounded-lg -mt-1 -mx-1"
          >
            <div className="flex items-center gap-2">
              <div className="flex flex-col gap-0.5">
                <span className="w-4 h-0.5 bg-slate-400 rounded-full" />
                <span className="w-4 h-0.5 bg-slate-400 rounded-full" />
              </div>
              <span className="font-bold text-[10px] tracking-wider text-slate-700 uppercase">Model Telemetry Metrics</span>
            </div>
            <span className="text-[7px] text-slate-400 uppercase font-mono font-bold">Move</span>
          </div>

          {!predictionData ? (
            <div className="bg-amber-50/70 border border-amber-200/60 p-4 rounded-xl space-y-1.5 text-center">
              <div className="text-amber-700 font-bold text-[10px] uppercase tracking-wider flex items-center justify-center gap-1.5">
                <span className="text-xs">⚠️</span> Inference Standby Mode
              </div>
              <p className="text-[10px] text-slate-500 leading-normal px-1">
                Upstream matrix clusters are running offline. Live map 3D rendering operations remain fully operational.
              </p>
            </div>
          ) : (
            <div className="space-y-2">
              {(predictionData.metrics || fallbackMetrics).map((metric, idx) => (
                <div key={idx} className="bg-slate-50 border border-slate-100 p-2.5 rounded-lg flex items-center justify-between">
                  <div>
                    <span className="text-[8px] text-slate-400 uppercase tracking-wider block font-bold">{metric.label}</span>
                    <span className="text-xs text-slate-800 font-bold tracking-tight font-sans">{metric.value}</span>
                  </div>
                  <span className="text-[8px] px-1.5 py-0.5 bg-emerald-50 text-emerald-700 font-bold rounded border border-emerald-100">
                    {metric.status || "Nominal"}
                  </span>
                </div>
              ))}
            </div>
          )}

          <div className="pt-1 flex items-center justify-between text-[8px] text-slate-400 border-t border-slate-100 font-bold">
            <span>Map Core Engine: Online</span>
            <span className={!predictionData ? "text-amber-600" : "text-emerald-600"}>
              {!predictionData ? "Cluster: 500 Retrying" : "Cluster: Connected"}
            </span>
          </div>
        </div>
      )}

    </div>
  );
}