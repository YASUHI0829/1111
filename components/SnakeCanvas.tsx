
import React, { useRef, useEffect } from 'react';
import { Point, GameStatus } from '../types';
import { GRID_SIZE } from '../constants';

interface SnakeCanvasProps {
  snake: Point[];
  food: Point;
  status: GameStatus;
}

export const SnakeCanvas: React.FC<SnakeCanvasProps> = ({ snake, food, status }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const size = canvas.width / GRID_SIZE;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw grid lines (subtle)
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
    ctx.lineWidth = 1;
    for (let i = 0; i <= GRID_SIZE; i++) {
      ctx.beginPath();
      ctx.moveTo(i * size, 0);
      ctx.lineTo(i * size, canvas.height);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * size);
      ctx.lineTo(canvas.width, i * size);
      ctx.stroke();
    }

    // Draw Food
    ctx.fillStyle = '#f43f5e';
    ctx.shadowBlur = 15;
    ctx.shadowColor = '#f43f5e';
    ctx.beginPath();
    ctx.arc(
      food.x * size + size / 2,
      food.y * size + size / 2,
      size / 2.5,
      0,
      Math.PI * 2
    );
    ctx.fill();

    // Draw Snake
    snake.forEach((part, index) => {
      const isHead = index === 0;
      ctx.fillStyle = isHead ? '#22d3ee' : '#a855f7';
      ctx.shadowBlur = isHead ? 20 : 10;
      ctx.shadowColor = isHead ? '#22d3ee' : '#a855f7';
      
      const padding = 2;
      ctx.fillRect(
        part.x * size + padding,
        part.y * size + padding,
        size - padding * 2,
        size - padding * 2
      );

      // Add eyes to head
      if (isHead) {
        ctx.fillStyle = 'white';
        ctx.shadowBlur = 0;
        const eyeSize = size / 6;
        ctx.fillRect(part.x * size + size/4, part.y * size + size/4, eyeSize, eyeSize);
        ctx.fillRect(part.x * size + size*0.6, part.y * size + size/4, eyeSize, eyeSize);
      }
    });

    if (status === GameStatus.PAUSED) {
      ctx.fillStyle = 'rgba(15, 23, 42, 0.7)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = 'white';
      ctx.font = 'bold 30px Orbitron';
      ctx.textAlign = 'center';
      ctx.fillText('PAUSED', canvas.width / 2, canvas.height / 2);
    }

  }, [snake, food, status]);

  return (
    <div className="relative p-2 bg-slate-800 rounded-xl border-4 border-slate-700 shadow-2xl overflow-hidden">
      <canvas
        ref={canvasRef}
        width={400}
        height={400}
        className="block bg-slate-900 rounded-lg"
      />
    </div>
  );
};
