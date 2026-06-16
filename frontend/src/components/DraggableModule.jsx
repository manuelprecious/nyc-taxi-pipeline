import React, { useState, useRef } from 'react';

export default function DraggableModule({ title, children, defaultX = 20, defaultY = 20 }) {
  const [position, setPosition] = useState({ x: defaultX, y: defaultY });
  const [isDragging, setIsDragging] = useState(false);
  const dragRef = useRef(null);
  const offset = useRef({ x: 0, y: 0 });

  const handleMouseDown = (e) => {
    if (dragRef.current && dragRef.current.contains(e.target)) {
      setIsDragging(true);
      offset.current = {
        x: e.clientX - position.x,
        y: e.clientY - position.y,
      };
    }
  };

  const handleMouseMove = (e) => {
    if (!isDragging) return;
    setPosition({
      x: e.clientX - offset.current.x,
      y: e.clientY - offset.current.y,
    });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  React.useEffect(() => {
    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
    }
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDragging]);

  return (
    <div
      style={{
        position: 'absolute',
        left: `${position.x}px`,
        top: `${position.y}px`,
        zIndex: isDragging ? 50 : 40,
      }}
      className="w-80 bg-white/95 backdrop-blur-md border border-slate-300 rounded-lg shadow-xl shadow-slate-200/50 overflow-hidden transition-shadow duration-200"
    >
      {/* Light Tactical Header Bar */}
      <div
        ref={dragRef}
        onMouseDown={handleMouseDown}
        className={`px-3 py-2 bg-slate-100 flex justify-between items-center border-b border-slate-200 select-none ${
          isDragging ? 'cursor-grabbing' : 'cursor-grab'
        }`}
      >
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 bg-sky-600 rounded-full animate-pulse" />
          <span className="font-mono text-[11px] font-bold text-slate-700 tracking-wider">
            {title}
          </span>
        </div>
        <div className="flex gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-slate-300 block" />
          <span className="w-1.5 h-1.5 rounded-full bg-slate-400 block" />
        </div>
      </div>

      {/* Module Content Body */}
      <div className="p-3 bg-gradient-to-b from-white to-slate-50/50">
        {children}
      </div>
    </div>
  );
}