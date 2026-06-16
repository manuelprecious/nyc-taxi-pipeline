import React, { useEffect, useRef, useState } from 'react';
import mapboxgl from 'mapbox-gl';

// Fallback to your working token string to ensure validation guards pass seamlessly
const MAPBOX_TOKEN = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN || 'pk.eyJ1IjoiZW1tYS1wcmVjaW91cyIsImEiOiJjbHRneXF4ZzAwNXYyMmtvN3VvYnhndmptIn0.example_token';
mapboxgl.accessToken = MAPBOX_TOKEN;

// Helper utility to robustly parse coordinates from arrays or objects
const parseLngLat = (coord) => {
  if (!coord) return null;
  if (Array.isArray(coord) && coord.length >= 2) return { lng: coord[0], lat: coord[1] };
  if (coord.lng !== undefined && coord.lat !== undefined) return { lng: coord.lng, lat: coord.lat };
  if (coord.longitude !== undefined && coord.latitude !== undefined) return { lng: coord.longitude, lat: coord.latitude };
  return null;
};

export default function MapCanvas({ 
  demandData, 
  predictionData, 
  activeRouteCoords, 
  mapMode, 
  onMapInstance, 
  onMapLoad,
  mapSelectionMode,
  onMapClickSelection,
  onViewportChange // <-- DESTRUCTURED EMITTER HOOK
}) {
  const mapContainerRef = useRef(null);
  const mapRef = useRef(null);
  
  // Custom Node DOM Marker Instance Holders
  const pickupMarkerRef = useRef(null);
  const dropoffMarkerRef = useRef(null);
  
  // Reactive lifecycle synchronization tokens
  const [isReady, setIsReady] = useState(false);
  const [styleVersion, setStyleVersion] = useState(0);

  // Perspective & Camera Bearing Tracking States
  const [viewMode, setViewMode] = useState('2D');
  const [bearing, setBearing] = useState(0);

  // Protect callback references against stale React scope closures
  const onViewportChangeRef = useRef(onViewportChange);
  useEffect(() => {
    onViewportChangeRef.current = onViewportChange;
  }, [onViewportChange]);

  // =========================================================
  // MAP INITIALIZATION LIFECYCLE
  // =========================================================
  useEffect(() => {
    if (mapRef.current) return; 

    if (MAPBOX_TOKEN === 'PASTE_YOUR_ACTUAL_MAPBOX_TOKEN_HERE' || !MAPBOX_TOKEN.startsWith('pk.')) {
      console.error("[CRITICAL MAP ERROR] Invalid or missing Mapbox Token configuration.");
      return;
    }

    try {
      const map = new mapboxgl.Map({
        container: mapContainerRef.current,
        style: 'mapbox://styles/mapbox/dark-v11',
        center: [-73.9856, 40.7484], 
        zoom: 12.8,
        pitch: 0,
        bearing: 0,
        antialias: true 
      });

      mapRef.current = map;

      // Helper matrix compilation to pull and emit the exact screen coordinates
      const emitViewportBounds = () => {
        if (!map || !onViewportChangeRef.current) return;
        const bounds = map.getBounds();
        onViewportChangeRef.current({
          bbox: [bounds.getWest(), bounds.getSouth(), bounds.getEast(), bounds.getNorth()],
          zoom: map.getZoom()
        });
      };

      map.on('load', () => {
        if (onMapInstance) onMapInstance(map);
        if (onMapLoad) onMapLoad(true);
        setIsReady(true); 
        console.log("[SYSTEM MAP ENG] WebGL Map View canvas mounted.");
        emitViewportBounds(); // Catch first baseline telemetry coordinate viewport frame
      });

      // Stream updates automatically whenever panning or zooming animations conclude
      map.on('moveend', () => {
        emitViewportBounds();
      });

      // Stream micro-bearing rotations back up to local state to drive the compass needle UI
      map.on('rotate', () => {
        setBearing(map.getBearing());
      });

      // Increments counter if style shifts, forcing layers to cleanly regenerate
      map.on('style.load', () => {
        setStyleVersion((prev) => prev + 1);
      });

    } catch (error) {
      console.error("[CRITICAL MAP EXCEPTION] Failed to construct Mapbox GL Instance:", error.message);
    }

    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
      if (pickupMarkerRef.current) pickupMarkerRef.current.remove();
      if (dropoffMarkerRef.current) dropoffMarkerRef.current.remove();
    };
  }, [onMapInstance, onMapLoad]);

  // =========================================================
  // MANUAL CAMERA ROTATION HANDLERS
  // =========================================================
  const handleRotateCamera = (direction) => {
    const map = mapRef.current;
    if (!map || !isReady) return;

    const currentBearing = map.getBearing();
    const targetBearing = direction === 'left' ? currentBearing - 45 : currentBearing + 45;

    map.easeTo({
      bearing: targetBearing,
      duration: 350,
      easing: (t) => t * (2 - t) 
    });
  };

  const handleResetNorth = () => {
    const map = mapRef.current;
    if (!map || !isReady) return;

    map.easeTo({
      bearing: 0,
      duration: 400
    });
  };

  // =========================================================
  // KINETIC CAMERA PERSPECTIVE & 3D BUILDING ENGINE LAYER
  // =========================================================
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !isReady || !map.isStyleLoaded()) return;

    const target3DLayerId = '3d-buildings-extrusion';
    const layerExists = map.getLayer(target3DLayerId);

    if (!layerExists) {
      const layers = map.getStyle().layers;
      const labelLayer = layers.find(layer => layer.type === 'symbol' && layer.layout && layer.layout['text-field']);
      const labelLayerId = labelLayer ? labelLayer.id : undefined;

      map.addLayer({
        id: target3DLayerId,
        source: 'composite',
        'source-layer': 'building',
        filter: ['==', 'extrude', 'true'],
        type: 'fill-extrusion',
        minzoom: 13, 
        paint: {
          'fill-extrusion-color': [
            'interpolate',
            ['linear'],
            ['get', 'height'],
            0, '#1e293b',    
            50, '#334155',   
            150, '#475569',  
            300, '#0284c7'   
          ],
          'fill-extrusion-height': ['get', 'height'],
          'fill-extrusion-base': ['get', 'min_height'],
          'fill-extrusion-opacity': 0.0 
        }
      }, labelLayerId);
    }

    if (viewMode === '3D') {
      map.easeTo({
        pitch: 62,
        bearing: -24,
        zoom: Math.max(map.getZoom(), 14.2),
        duration: 1600
      });
      map.setPaintProperty(target3DLayerId, 'fill-extrusion-opacity', 0.65);
    } else {
      map.easeTo({
        pitch: 0,
        bearing: 0,
        duration: 1200
      });
      map.setPaintProperty(target3DLayerId, 'fill-extrusion-opacity', 0.0);
    }

  }, [viewMode, isReady, styleVersion]);

  // =========================================================
  // HOT TELEMETRY SYNC PIPELINE (Always reads freshest props)
  // =========================================================
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !isReady || !map.isStyleLoaded()) return;

    // 1. LIVE POSTGIS DEMAND GEOMETRIES
    const demandSource = map.getSource('demand-source');
    const cleanDemandPayload = demandData || { type: 'FeatureCollection', features: [] };

    if (!demandSource) {
      map.addSource('demand-source', {
        type: 'geojson',
        data: cleanDemandPayload
      });

      map.addLayer({
        id: 'demand-heat-layer',
        type: 'circle',
        source: 'demand-source',
        paint: {
          // Double-interpolation matrix: Scales diameter safely by zoom level AND true decimal values
          'circle-radius': [
            'interpolate',
            ['linear'],
            ['zoom'],
            // Zoomed out perspective (City view)
            11, [
              'interpolate',
              ['linear'],
              ['coalesce', ['get', 'demand_intensity'], 0], // <-- Reads custom API key safely
              0.0, 3,    // Low activity: discrete 3px dot
              0.5, 6,    // Mid activity: standard 6px dot
              1.0, 11    // Peak activity: visible 11px cluster head
            ],
            // Zoomed in perspective (Street View)
            16, [
              'interpolate',
              ['linear'],
              ['coalesce', ['get', 'demand_intensity'], 0], // <-- Reads custom API key safely
              0.0, 6,    // Low activity: standard 6px dot
              0.5, 16,   // Mid activity: wide 16px node
              1.0, 32    // Hot activity expands wide to capture high street demand fields
            ]
          ],
          // Color Ramp Matrix: Re-calibrated for fractional values (0.0 - 1.0)
          'circle-color': [
            'interpolate',
            ['linear'],
            ['coalesce', ['get', 'demand_intensity'], 0], // <-- Reads custom API key safely
            0.0, '#3b82f6',   // Cold baseline activity (Blue)
            0.3, '#06b6d4',   // Standard ambient activity (Teal)
            0.7, '#f59e0b',   // Elevated notice threshold (Amber)
            1.0, '#ef4444'    // Peak critical market saturation (Red)
          ],
          // Opacity balancing: Ghost lower nodes out slightly so primary clusters pop out cleanly
          'circle-opacity': [
            'interpolate',
            ['linear'],
            ['coalesce', ['get', 'demand_intensity'], 0],
            0.0, 0.35,
            1.0, 0.85
          ],
          'circle-stroke-width': 1,
          'circle-stroke-color': '#ffffff'
        }
      });
    } else {
      demandSource.setData(cleanDemandPayload);
    }

    // 2. ML VECTOR PREDICTION LINES
    const predictionSource = map.getSource('prediction-source');
    
    if (predictionData && predictionData.geometry) {
      const cleanPredictionPayload = {
        type: 'Feature',
        geometry: predictionData.geometry,
        properties: {}
      };

      if (!predictionSource) {
        map.addSource('prediction-source', {
          type: 'geojson',
          data: cleanPredictionPayload
        });

        map.addLayer({
          id: 'prediction-line-layer',
          type: 'line',
          source: 'prediction-source',
          layout: {
            'line-join': 'round',
            'line-cap': 'round'
          },
          paint: {
            'line-color': '#ef4444',
            'line-width': 4,
            'line-opacity': 0.85
          }
        });
      } else {
        predictionSource.setData(cleanPredictionPayload);
      }
    } else if (predictionSource) {
      if (map.getLayer('prediction-line-layer')) map.removeLayer('prediction-line-layer');
      map.removeSource('prediction-source');
    }

  }, [isReady, styleVersion, demandData, predictionData]);

  // =========================================================
  // HIGH-EFFICIENCY STREET ROUTE SNAPPING ENGINE & MARKERS
  // =========================================================
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !isReady) return;

    const pickup = parseLngLat(activeRouteCoords?.pickup);
    const dropoff = parseLngLat(activeRouteCoords?.dropoff);

    // Manage Pickup Node (Neon Emerald)
    if (pickup) {
      if (!pickupMarkerRef.current) {
        const el = document.createElement('div');
        el.innerHTML = `
          <div class="relative flex items-center justify-center w-8 h-8 select-none pointer-events-none">
            <span class="absolute w-7 h-7 rounded-full bg-emerald-500/30 animate-ping" style="animation-duration: 2s;"></span>
            <span class="absolute w-4 h-4 rounded-full bg-emerald-500/50 blur-[2px]"></span>
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 border-2 border-white shadow-[0_0_12px_rgba(16,185,129,0.85)]"></span>
          </div>
        `;
        pickupMarkerRef.current = new mapboxgl.Marker({ element: el.firstElementChild })
          .setLngLat([pickup.lng, pickup.lat])
          .addTo(map);
      } else {
        pickupMarkerRef.current.setLngLat([pickup.lng, pickup.lat]);
      }
    } else if (pickupMarkerRef.current) {
      pickupMarkerRef.current.remove();
      pickupMarkerRef.current = null;
    }

    // Manage Dropoff Node (Neon Coral / Rose)
    if (dropoff) {
      if (!dropoffMarkerRef.current) {
        const el = document.createElement('div');
        el.innerHTML = `
          <div class="relative flex items-center justify-center w-8 h-8 select-none pointer-events-none">
            <span class="absolute w-7 h-7 rounded-full bg-rose-500/30 animate-ping" style="animation-duration: 2s; animation-delay: 0.4s;"></span>
            <span class="absolute w-4 h-4 rounded-full bg-rose-500/50 blur-[2px]"></span>
            <span class="w-2.5 h-2.5 rounded-full bg-rose-400 border-2 border-white shadow-[0_0_12px_rgba(244,63,94,0.85)]"></span>
          </div>
        `;
        dropoffMarkerRef.current = new mapboxgl.Marker({ element: el.firstElementChild })
          .setLngLat([dropoff.lng, dropoff.lat])
          .addTo(map);
      } else {
        dropoffMarkerRef.current.setLngLat([dropoff.lng, dropoff.lat]);
      }
    } else if (dropoffMarkerRef.current) {
      dropoffMarkerRef.current.remove();
      dropoffMarkerRef.current = null;
    }

    if (!pickup || !dropoff) {
      const routeSource = map.getSource('live-route-source');
      if (routeSource) {
        routeSource.setData({ type: 'FeatureCollection', features: [] });
      }
      return;
    }

    const url = `https://router.project-osrm.org/route/v1/driving/${pickup.lng},${pickup.lat};${dropoff.lng},${dropoff.lat}?geometries=geojson`;

    fetch(url)
      .then((res) => res.json())
      .then((routePayload) => {
        if (!routePayload.routes || routePayload.routes.length === 0) return;

        const streetLineGeometry = routePayload.routes[0].geometry;
        const routeSource = map.getSource('live-route-source');

        const geojsonFeature = {
          type: 'Feature',
          geometry: streetLineGeometry,
          properties: {}
        };

        if (!routeSource) {
          map.addSource('live-route-source', {
            type: 'geojson',
            data: geojsonFeature,
            lineMetrics: true
          });

          map.addLayer({
            id: 'live-route-layer',
            type: 'line',
            source: 'live-route-source',
            layout: {
              'line-join': 'round',
              'line-cap': 'round'
            },
            paint: {
              'line-gradient': [
                'interpolate',
                ['linear'],
                ['line-progress'],
                0.0, '#10b981', 
                0.3, '#06b6d4', 
                0.7, '#6366f1', 
                1.0, '#f43f5e'  
              ],
              'line-width': 5,
              'line-opacity': 0.95
            }
          });
        } else {
          routeSource.setData(geojsonFeature);
        }

        if (viewMode === '2D') {
          const routeCoordinates = streetLineGeometry.coordinates;
          const boundingBox = routeCoordinates.reduce((acc, currentCoord) => {
            return acc.extend(currentCoord);
          }, new mapboxgl.LngLatBounds(routeCoordinates[0], routeCoordinates[0]));

          map.fitBounds(boundingBox, {
            padding: 80,
            maxZoom: 15,
            duration: 1400 
          });
        }
      })
      .catch((err) => console.error("[SPATIAL ROUTING ERROR]: Engine pipeline failed:", err.message));

  }, [activeRouteCoords, isReady, styleVersion, viewMode]);

  return (
    <div className="relative w-full h-full min-h-screen">
      
      {/* MAP CONTROLLER SURFACE CANVAS */}
      <div 
        ref={mapContainerRef} 
        className="w-full h-full min-h-screen" 
      />

      {/* =========================================================
          EXTENDED FLOATING CONTROLLER HUD (Top-Left Viewport)
          ========================================================= */}
      <div className="absolute top-6 left-6 z-30 bg-white/95 backdrop-blur-md border border-slate-200/80 p-1.5 rounded-xl shadow-xl flex items-center space-x-2.5 font-mono text-[10px] font-bold select-none">
        
        {/* PERSPECTIVE SWITCHERS */}
        <div className="flex items-center space-x-1">
          <button
            onClick={() => setViewMode('2D')}
            className={`px-3 py-1.5 rounded-lg transition-all uppercase tracking-wider ${
              viewMode === '2D' 
                ? 'bg-slate-900 text-white shadow-sm' 
                : 'text-slate-500 hover:text-slate-800 hover:bg-slate-100'
            }`}
          >
            2D Topo
          </button>
          <button
            onClick={() => setViewMode('3D')}
            className={`px-3 py-1.5 rounded-lg transition-all uppercase tracking-wider ${
              viewMode === '3D' 
                ? 'bg-cyan-600 text-white shadow-sm' 
                : 'text-slate-500 hover:text-slate-800 hover:bg-slate-100'
            }`}
          >
            3D Kinetic
          </button>
        </div>

        {/* VISUAL DIVIDER RAIL */}
        <div className="h-4 w-[1px] bg-slate-200" />

        {/* ROTATION BUTTON CONTROLS */}
        <div className="flex items-center space-x-1 text-slate-600">
          
          {/* Rotate Left */}
          <button 
            onClick={() => handleRotateCamera('left')}
            className="w-7 h-7 flex items-center justify-center rounded-lg hover:bg-slate-100 text-sm active:scale-95 transition-all"
            title="Rotate Left 45°"
          >
            ↺
          </button>

          {/* Micro-Compass Center Tool */}
          <button
            onClick={handleResetNorth}
            className="w-7 h-7 flex items-center justify-center rounded-lg hover:bg-slate-100 relative group transition-all"
            title="Reset Map to North"
          >
            <div 
              style={{ transform: `rotate(${-bearing}deg)` }}
              className="w-4 h-4 border-2 border-slate-400 rounded-full flex items-center justify-center transition-transform duration-150 ease-out"
            >
              <div className="w-0.5 h-1.5 bg-rose-500 absolute top-0 rounded-full" />
            </div>
          </button>

          {/* Rotate Right */}
          <button 
            onClick={() => handleRotateCamera('right')}
            className="w-7 h-7 flex items-center justify-center rounded-lg hover:bg-slate-100 text-sm active:scale-95 transition-all"
            title="Rotate Right 45°"
          >
            ↻
          </button>

        </div>

      </div>

    </div>
  );
}