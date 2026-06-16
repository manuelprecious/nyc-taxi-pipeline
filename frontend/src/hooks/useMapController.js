import { useEffect, useRef } from 'react';

export default function useMapController(map, mapLoaded, mapMode, demandData, selectedCoords, predictionData) {
  const initialRenderRef = useRef(true);

  // Math utility converting 2D points into physical 3D structural polygon layers
  const compileVolumetricFeatures = (geoJsonData) => {
    if (!geoJsonData || !geoJsonData.features) return { type: 'FeatureCollection', features: [] };

    const extrudedFeatures = geoJsonData.features.map(feature => {
      if (feature.geometry.type !== 'Point') return feature;
      
      const [lng, lat] = feature.geometry.coordinates;
      const intensity = feature.properties.demand_intensity || 1.0;

      // Map mathematical radius limits (approx footprint calculation in degrees)
      const targetRadiusMeters = 160 * intensity;
      const radiusKm = targetRadiusMeters / 1000;
      const latOffset = radiusKm / 111.32;
      const lngOffset = radiusKm / (111.32 * Math.cos(lat * Math.PI / 180));

      // Generate an 8-sided crystal volume boundary geometry
      const ringCoordinates = [];
      for (let i = 0; i < 8; i++) {
        const theta = (i * Math.PI) / 4;
        ringCoordinates.push([
          lng + lngOffset * Math.cos(theta),
          lat + latOffset * Math.sin(theta)
        ]);
      }
      ringCoordinates.push(ringCoordinates[0]); // Complete structural polygon loop

      return {
        type: 'Feature',
        properties: {
          ...feature.properties,
          // Assign physical vertical displacement height (meters) proportional to load intensity
          calculated_height: intensity * 420 
        },
        geometry: {
          type: 'Polygon',
          coordinates: [ringCoordinates]
        }
      };
    });

    return { type: 'FeatureCollection', features: extrudedFeatures };
  };

  const buildTacticalLayers = () => {
    if (!map || !map.isStyleLoaded()) return;

    try {
      // 1. Unconditional Layer Cleanup to prevent WebGL context naming collisions
      if (map.getLayer('spatial-demand-layer')) map.removeLayer('spatial-demand-layer');
      if (map.getSource('spatial-demand-src')) map.removeSource('spatial-demand-src');
      if (map.getLayer('3d-buildings')) map.removeLayer('3d-buildings');
      if (map.getLayer('route-line')) map.removeLayer('route-line');
      if (map.getSource('tactical-route')) map.removeSource('tactical-route');

      // 2. Inject Dynamic Spatial Demand Footprints translated into 3D Volumetric Octagons
      const structural3DData = compileVolumetricFeatures(demandData);

      map.addSource('spatial-demand-src', {
        type: 'geojson',
        data: structural3DData
      });

      const lowColor = mapMode === 'dark' ? '#10b981' : '#0284c7';
      const medColor = mapMode === 'dark' ? '#f59e0b' : '#ea580c';
      const highColor = mapMode === 'dark' ? '#ef4444' : '#dc2626';

      // UPGRADE: Swap type 'circle' to 'fill-extrusion' for physical 3D crystal volumes
      map.addLayer({
        id: 'spatial-demand-layer',
        type: 'fill-extrusion',
        source: 'spatial-demand-src',
        paint: {
          // Dynamic data-driven color scheme mapping
          'fill-extrusion-color': [
            'interpolate', ['linear'], ['get', 'demand_intensity'],
            0.0, lowColor,
            0.8, medColor,
            1.5, highColor
          ],
          
          // Binding extrusion ceiling height directly to calculated values from point translation
          'fill-extrusion-height': ['get', 'calculated_height'],
          
          // Answering ground level coordinates zero line boundary origin points
          'fill-extrusion-base': 0,
          
          // Dynamic zoom opacity to cleanly mix structures with existing map buildings
          'fill-extrusion-opacity': [
            'interpolate',
            ['linear'],
            ['zoom'],
            10, 0.35,
            14, 0.70,
            18, 0.85
          ]
        }
      });

      // 3. Inject Structural 3D Buildings (Preserved & Intact)
      map.addLayer({
        'id': '3d-buildings',
        'source': 'composite',
        'source-layer': 'building',
        'filter': ['==', 'extrude', 'true'],
        'type': 'fill-extrusion',
        'minzoom': 12,
        'paint': {
          'fill-extrusion-color': mapMode === 'dark' ? '#1e293b' : '#cbd5e1',
          'fill-extrusion-height': ['get', 'height'],
          'fill-extrusion-base': ['get', 'min_height'],
          'fill-extrusion-opacity': mapMode === 'dark' ? 0.6 : 0.65
        }
      });

      // 4. Inject Predictive Route Vectors (Preserved & Intact)
      map.addSource('tactical-route', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] }
      });

      map.addLayer({
        id: 'route-line',
        type: 'line',
        source: 'tactical-route',
        paint: {
          'line-color': mapMode === 'dark' ? '#22d3ee' : '#0284c7',
          'line-width': 3,
          'line-opacity': 0.85,
          'line-dasharray': [2, 2]
        }
      });

      if (selectedCoords && predictionData) {
        const routeSource = map.getSource('tactical-route');
        if (routeSource) {
          routeSource.setData({
            type: 'Feature',
            geometry: {
              type: 'LineString',
              coordinates: [
                [selectedCoords.lng, selectedCoords.lat],
                [selectedCoords.lng + 0.008, selectedCoords.lat + 0.005]
              ]
            }
          });
        }
      }
    } catch (layerError) {
      console.warn("[SYSTEM ENG] Layer assembly skipped safely during transition:", layerError.message);
    }
  };

  // Channel 1: Style Switcher Lifecycle (Preserved & Intact)
  useEffect(() => {
    if (!map || !mapLoaded) return;

    if (initialRenderRef.current) {
      initialRenderRef.current = false;
      buildTacticalLayers();
      return;
    }

    const targetStyle = mapMode === 'dark' ? 'mapbox://styles/mapbox/dark-v11' : 'mapbox://styles/mapbox/light-v11';
    map.setStyle(targetStyle);

    const handleStyleLoadComplete = () => {
      if (!map) return;
      map.dragRotate?.enable();
      map.pitchWithRotate?.enable();
      buildTacticalLayers();
    };

    map.once('style.load', handleStyleLoadComplete);
    return () => {
      if (map) map.off('style.load', handleStyleLoadComplete);
    };
  }, [mapMode, mapLoaded, map]);

  // Channel 2: Hot Data Stream Sync
  useEffect(() => {
    if (!map || !mapLoaded || !demandData) return;

    if (map.isStyleLoaded()) {
      const source = map.getSource('spatial-demand-src');
      if (source) {
        const live3DData = compileVolumetricFeatures(demandData);
        source.setData(live3DData);
      } else {
        buildTacticalLayers();
      }
    }
  }, [demandData, map, mapLoaded]);

  // Channel 3: Camera Horizon Tracking (Preserved & Intact)
  useEffect(() => {
    if (!map || !mapLoaded || !selectedCoords) return;

    map.flyTo({
      center: [selectedCoords.lng, selectedCoords.lat],
      zoom: mapMode === 'dark' ? 15.5 : 14.2,
      pitch: mapMode === 'dark' ? 75 : 55,
      bearing: mapMode === 'dark' ? 25 : -10,
      speed: 1.2,
      curve: 1.42,
      essential: true
    });
  }, [selectedCoords, mapMode, map, mapLoaded]);
}