import React, { useState, useEffect } from 'react';

export default function DemandPatternsPanel({ predictionData = null }) {
  // Localized layout coordinates for the drag projection system
  const [position, setPosition] = useState({ x: 415, y: 320 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 });

  // Core 12-hour continuous historical load dataset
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

  // Isolated mouse activity tracking loop
  useEffect(() => {
    const handleMouseMove = (e) => {
      if (!isDragging) return;
      setPosition({
        x: e.clientX - dragOffset.x,
        y: e.clientY - dragOffset.y
      });
    };

    const handleMouseUp = () => {
      setIsDragging(false);
    };

    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
    }

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging, dragOffset]);

  const handleMouseDown = (e) => {
    if (e.button !== 0) return; 
    setIsDragging(true);
    setDragOffset({
      x: e.clientX - position.x,
      y: e.clientY - position.y
    });
    e.stopPropagation();
    e.preventDefault();
  };

  return (
    <div 
      style={{ 
        transform: `translate3d(${position.x}px, ${position.y}px, 0)`,
        width: 'calc(100vw - 440px)', 
        minWidth: '850px' 
      }}
      className="fixed top-0 left-0 h-[370px] bg-white/95 backdrop-blur-md border border-slate-200 rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.12)] p-5 z-40 flex flex-col select-none will-change-transform"
    >
      
      {/* DRAG HEADER TRIGGER */}
      <div 
        onMouseDown={handleMouseDown}
        className="flex items-center justify-between border-b border-slate-100 pb-2 cursor-grab active:cursor-grabbing bg-slate-50 p-2 rounded-lg -mt-1 -mx-1 flex-shrink-0"
      >
        <div className="flex items-center gap-3">
          <div className="flex flex-col gap-0.5">
            <span className="w-5 h-0.5 bg-slate-400 rounded-full" />
            <span className="w-5 h-0.5 bg-slate-400 rounded-full" />
          </div>
          <span className="font-bold text-[10px] tracking-wider text-slate-700 uppercase">
            12-Hour Continuous Spatial Volatility Engine
          </span>
        </div>
        <span className="text-[8px] bg-slate-200/80 px-2 py-0.5 rounded font-bold text-slate-500 tracking-wider uppercase">
          DRAG ANCHOR
        </span>
      </div>

      {/* GRAPH CANVAS BOUNDS */}
      <div className="w-full h-[270px] relative mt-4 block">
        <svg className="w-full h-full overflow-visible font-mono" viewBox="0 0 1250 240" preserveAspectRatio="none">
          
          {/* BACKGROUND GUIDES */}
          <line x1="60" y1="35"  x2="1220" y2="35"  stroke="#f1f5f9" strokeWidth="1.5" />
          <line x1="60" y1="70"  x2="1220" y2="70"  stroke="#f1f5f9" strokeWidth="1" strokeDasharray="4,4" />
          <line x1="60" y1="105" x2="1220" y2="105" stroke="#f1f5f9" strokeWidth="1" strokeDasharray="4,4" />
          <line x1="60" y1="145" x2="1220" y2="145" stroke="#cbd5e1" strokeWidth="1.5" />
          <line x1="60" y1="15"  x2="60"  y2="145" stroke="#94a3b8" strokeWidth="1.5" />

          {/* AXIS SCALE MARKERS */}
          <text x="45" y="39"  textAnchor="end" className="fill-slate-400 font-bold text-[10px]">150 -</text>
          <text x="45" y="74"  textAnchor="end" className="fill-slate-400 font-bold text-[10px]">100 -</text>
          <text x="45" y="109" textAnchor="end" className="fill-slate-400 font-bold text-[10px]">50 -</text>
          <text x="45" y="149" textAnchor="end" className="fill-slate-500 font-bold text-[10px]">0 -</text>

          {/* CORE VECTOR DATA SPLINE */}
          <path
            d="M 80,145 L 180,125 L 280,60 L 380,85 L 480,105 L 580,115 L 680,80 L 770,35 L 870,65 L 970,100 L 1070,120 L 1170,140"
            fill="none"
            stroke="url(#panelSplineGrad)"
            strokeWidth="4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />

          <defs>
            <linearGradient id="panelSplineGrad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#d97706" />
              <stop offset="30%" stopColor="#ef4444" />
              <stop offset="70%" stopColor="#f59e0b" />
              <stop offset="100%" stopColor="#78350f" />
            </linearGradient>
          </defs>

          {/* RENDERING INTERFERENCE DOTS AND TIMELINE METRICS */}
          {twelveHourSeries.map((pt, idx) => (
            <g key={idx}>
              {pt.load > 100 && (
                <circle cx={pt.x} cy={pt.y} r="8" className="fill-rose-500/20 animate-ping" />
              )}
              <circle 
                cx={pt.x} 
                cy={pt.y} 
                r="4.5" 
                className={pt.load > 100 ? 'fill-rose-600' : 'fill-amber-600'} 
                stroke="#ffffff" 
                strokeWidth="2" 
              />
              
              {/* INTERFERENCE COEFFICIENT */}
              <text 
                x={pt.x} 
                y={pt.y - 12} 
                textAnchor="middle" 
                className={`font-sans font-bold text-[10px] ${pt.load > 100 ? 'fill-rose-600 font-black' : 'fill-slate-700'}`}
              >
                {pt.load}
              </text>
              
              {/* RUNTIME TIMESTAMP */}
              <text 
                x={pt.x} 
                y={175} 
                textAnchor="middle" 
                className="fill-slate-800 font-mono font-bold text-[10px]"
              >
                {pt.hour}
              </text>
              
              {/* TARGET SURGE MULTIPLIERS */}
              <text 
                x={pt.x} 
                y={192} 
                textAnchor="middle" 
                className={`font-sans text-[9px] font-bold ${pt.load > 100 ? 'fill-rose-600 font-black' : 'fill-slate-400'}`}
              >
                {pt.surge}
              </text>
            </g>
          ))}
        </svg>
      </div>

    </div>
  );
}