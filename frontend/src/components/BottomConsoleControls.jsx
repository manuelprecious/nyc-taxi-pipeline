import React, { useState } from 'react';

export default function BottomConsoleControls({ map, mapLoaded }) {
  const [activeStyle, setActiveStyle] = useState('dark');
  const [activeView, setActiveView] = useState('birdsEye');

  const mapStyles = [
    { id: 'streets', name: '🗺️ Open Streets', uri: 'mapbox://styles/mapbox/streets-v12' },
    { id: 'dark', name: '🕶️ Dark Vector', uri: 'mapbox://styles/mapbox/dark-v11' },
    { id: 'light', name: '☀️ Light Vector', uri: 'mapbox://styles/mapbox/light-v11' },
    { id: 'satellite', name: '🛰️ Satellite Raw', uri: 'mapbox://styles/mapbox/satellite-streets-v12' }
  ];

  const cameraViews = {
    birdsEye: { center: [-73.9856, 40.7484], zoom: 12.8, pitch: 0, bearing: 0 },
    tactical: { center: [-73.9856, 40.7484], zoom: 14.5, pitch: 60, bearing: 30 },
    streetLevel: { center: [-73.9856, 40.7484], zoom: 16.2, pitch: 75, bearing: -20 },
    macroWide: { center: [-73.9500, 40.7500], zoom: 11.0, pitch: 40, bearing: 15 }
  };

  const handleStyleChange = (styleId, styleUri) => {
    if (!map || !mapLoaded) return;
    setActiveStyle(styleId);
    map.setStyle(styleUri);
  };

  const handleCameraSnap = (viewKey) => {
    if (!map || !mapLoaded) return;
    setActiveView(viewKey);
    
    const targetConfig = cameraViews[viewKey];
    if (targetConfig) {
      map.flyTo({
        ...targetConfig,
        speed: 1.2,
        curve: 1.1,
        essential: true
      });
    }
  };

  return (
    <div className="fixed bottom-6 right-6 bg-white border border-slate-200 p-2 rounded-xl shadow-xl flex items-center gap-3.5 z-50 text-slate-800 transition-all duration-300">
      
      {/* SECTION A: BASE MAP SELECTOR */}
      <div className="flex items-center gap-2">
        <div className="pl-1.5 pr-2.5 border-r border-slate-200 flex flex-col justify-center text-left">
          <span className="text-[8px] font-black text-amber-600 uppercase tracking-widest">Base Layer</span>
          <span className="text-[9px] font-mono text-slate-400 font-bold uppercase">Map Style</span>
        </div>

        <div className="flex items-center gap-1 bg-slate-50 p-1 rounded-lg border border-slate-100">
          {mapStyles.map((style) => (
            <button
              key={style.id}
              onClick={() => handleStyleChange(style.id, style.uri)}
              className={`px-3 py-1.5 rounded-md text-[9px] font-bold uppercase tracking-wider transition-all duration-150 active:scale-95 ${
                activeStyle === style.id
                  ? 'bg-slate-900 text-white shadow-sm'
                  : 'bg-transparent text-slate-500 hover:text-slate-800 hover:bg-slate-200/60'
              }`}
            >
              {style.name}
            </button>
          ))}
        </div>
      </div>

      {/* DIVIDER */}
      <div className="h-7 w-[1px] bg-slate-200" />

      {/* SECTION B: VIEWPORT PERSPECTIVES */}
      <div className="flex items-center gap-2">
        <div className="pl-1.5 pr-2.5 border-r border-slate-200 flex flex-col justify-center text-left">
          <span className="text-[8px] font-black text-cyan-600 uppercase tracking-widest">Viewport</span>
          <span className="text-[9px] font-mono text-slate-400 font-bold uppercase">Perspective</span>
        </div>

        <div className="flex items-center gap-1 bg-slate-50 p-1 rounded-lg border border-slate-100">
          <button 
            onClick={() => handleCameraSnap('birdsEye')} 
            className={`px-3 py-1.5 rounded-md text-[9px] font-bold uppercase tracking-wider transition-all duration-150 ${
              activeView === 'birdsEye' ? 'bg-slate-900 text-white shadow-sm' : 'bg-transparent text-slate-500 hover:text-slate-800 hover:bg-slate-200/60'
            }`}
          >
            🗺️ Top-Down
          </button>

          <button 
            onClick={() => handleCameraSnap('tactical')} 
            className={`px-3 py-1.5 rounded-md text-[9px] font-bold uppercase tracking-wider transition-all duration-150 ${
              activeView === 'tactical' ? 'bg-slate-900 text-white shadow-sm' : 'bg-transparent text-slate-500 hover:text-slate-800 hover:bg-slate-200/60'
            }`}
          >
            🛸 3D Horizon
          </button>

          <button 
            onClick={() => handleCameraSnap('streetLevel')} 
            className={`px-3 py-1.5 rounded-md text-[9px] font-bold uppercase tracking-wider transition-all duration-150 ${
              activeView === 'streetLevel' ? 'bg-slate-900 text-white shadow-sm' : 'bg-transparent text-slate-500 hover:text-slate-800 hover:bg-slate-200/60'
            }`}
          >
            🏙️ Street Node
          </button>

          <button 
            onClick={() => handleCameraSnap('macroWide')} 
            className={`px-3 py-1.5 rounded-md text-[9px] font-bold uppercase tracking-wider transition-all duration-150 ${
              activeView === 'macroWide' ? 'bg-slate-900 text-white shadow-sm' : 'bg-transparent text-slate-500 hover:text-slate-800 hover:bg-slate-200/60'
            }`}
          >
            🌐 Macro Array
          </button>
        </div>
      </div>

    </div>
  );
}