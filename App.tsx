
import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Direction, Point, GameStatus } from './types';
import { GRID_SIZE, INITIAL_SPEED, DIRECTIONS, MIN_SPEED, SPEED_INCREMENT } from './constants';
import { SnakeCanvas } from './components/SnakeCanvas';
import { Button } from './components/Button';
import { geminiService } from './services/geminiService';

const App: React.FC = () => {
  const [snake, setSnake] = useState<Point[]>([{ x: 10, y: 10 }, { x: 10, y: 11 }, { x: 10, y: 12 }]);
  const [food, setFood] = useState<Point>({ x: 5, y: 5 });
  const [direction, setDirection] = useState<Direction>(Direction.UP);
  const [status, setStatus] = useState<GameStatus>(GameStatus.IDLE);
  const [score, setScore] = useState(0);
  const [highScore, setHighScore] = useState(0);
  const [speed, setSpeed] = useState(INITIAL_SPEED);
  const [aiMessage, setAiMessage] = useState("Ready for a game?");
  const [isAiLoading, setIsAiLoading] = useState(false);

  const directionRef = useRef<Direction>(Direction.UP);
  const statusRef = useRef<GameStatus>(GameStatus.IDLE);
  const gameLoopRef = useRef<number | null>(null);
  const lastUpdateRef = useRef<number>(0);

  useEffect(() => {
    statusRef.current = status;
  }, [status]);

  const generateFood = useCallback((currentSnake: Point[]): Point => {
    let newFood: Point;
    while (true) {
      newFood = {
        x: Math.floor(Math.random() * GRID_SIZE),
        y: Math.floor(Math.random() * GRID_SIZE),
      };
      if (!currentSnake.some(part => part.x === newFood.x && part.y === newFood.y)) {
        break;
      }
    }
    return newFood;
  }, []);

  const resetGame = () => {
    setSnake([{ x: 10, y: 10 }, { x: 10, y: 11 }, { x: 10, y: 12 }]);
    setFood(generateFood([{ x: 10, y: 10 }]));
    setDirection(Direction.UP);
    directionRef.current = Direction.UP;
    setScore(0);
    setSpeed(INITIAL_SPEED);
    setStatus(GameStatus.PLAYING);
    fetchAiCommentary("Game start! Show me your best moves.");
  };

  const fetchAiCommentary = async (customContext?: string) => {
    setIsAiLoading(true);
    const boardContext = customContext || (statusRef.current === GameStatus.GAME_OVER ? "Snake crashed." : "Game in progress.");
    const msg = await geminiService.getGameCommentary(score, snake.length, boardContext);
    setAiMessage(msg);
    setIsAiLoading(false);
  };

  const gameOver = () => {
    setStatus(GameStatus.GAME_OVER);
    if (score > highScore) setHighScore(score);
    fetchAiCommentary("Collision detected. Session terminated.");
  };

  const moveSnake = useCallback(() => {
    setSnake(prevSnake => {
      const head = prevSnake[0];
      const move = DIRECTIONS[directionRef.current];
      const newHead = {
        x: (head.x + move.x + GRID_SIZE) % GRID_SIZE,
        y: (head.y + move.y + GRID_SIZE) % GRID_SIZE,
      };

      if (prevSnake.some(part => part.x === newHead.x && part.y === newHead.y)) {
        gameOver();
        return prevSnake;
      }

      const newSnake = [newHead, ...prevSnake];

      if (newHead.x === food.x && newHead.y === food.y) {
        setScore(s => s + 10);
        setFood(generateFood(newSnake));
        setSpeed(prev => Math.max(MIN_SPEED, prev - SPEED_INCREMENT));
        if (Math.random() > 0.85) fetchAiCommentary();
      } else {
        newSnake.pop();
      }

      return newSnake;
    });
  }, [food, generateFood, score]);

  const tick = useCallback((time: number) => {
    if (statusRef.current === GameStatus.PLAYING) {
      if (time - lastUpdateRef.current > speed) {
        moveSnake();
        lastUpdateRef.current = time;
      }
    }
    gameLoopRef.current = requestAnimationFrame(tick);
  }, [speed, moveSnake]);

  useEffect(() => {
    gameLoopRef.current = requestAnimationFrame(tick);
    return () => {
      if (gameLoopRef.current) cancelAnimationFrame(gameLoopRef.current);
    };
  }, [tick]);

  const handleInput = useCallback((dir: Direction) => {
    if (statusRef.current !== GameStatus.PLAYING) return;
    const opposites = {
      [Direction.UP]: Direction.DOWN,
      [Direction.DOWN]: Direction.UP,
      [Direction.LEFT]: Direction.RIGHT,
      [Direction.RIGHT]: Direction.LEFT,
    };
    if (dir !== opposites[directionRef.current]) {
      directionRef.current = dir;
      setDirection(dir);
    }
  }, []);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      switch (e.key) {
        case 'ArrowUp': case 'w': handleInput(Direction.UP); break;
        case 'ArrowDown': case 's': handleInput(Direction.DOWN); break;
        case 'ArrowLeft': case 'a': handleInput(Direction.LEFT); break;
        case 'ArrowRight': case 'd': handleInput(Direction.RIGHT); break;
        case ' ':
          if (statusRef.current === GameStatus.PLAYING) setStatus(GameStatus.PAUSED);
          else if (statusRef.current === GameStatus.PAUSED) setStatus(GameStatus.PLAYING);
          break;
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleInput]);

  return (
    <div className="min-h-screen flex flex-col items-center bg-slate-950 text-slate-100 overflow-x-hidden select-none px-4 py-6 md:py-10">
      <header className="mb-6 text-center shrink-0">
        <h1 className="text-4xl md:text-6xl font-orbitron font-bold tracking-tighter text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-purple-500 drop-shadow-[0_0_15px_rgba(34,211,238,0.6)]">
          NEON SNAKE AI
        </h1>
        <p className="text-slate-500 mt-2 font-medium tracking-[0.3em] uppercase text-[10px] md:text-sm italic">Neuro-Arcade Interface v2.5</p>
      </header>

      <main className="flex flex-col lg:flex-row gap-8 items-center lg:items-start justify-center max-w-7xl w-full">
        
        {/* Left Section: AI & Stats */}
        <div className="w-full lg:w-80 flex flex-col gap-6 shrink-0">
          <div className="bg-slate-900/60 border border-slate-800 p-6 rounded-2xl shadow-2xl backdrop-blur-sm">
            <h2 className="text-sm font-orbitron mb-4 text-cyan-400 flex items-center tracking-widest uppercase">
              <span className="w-2 h-2 bg-cyan-400 rounded-full mr-2 animate-pulse shadow-[0_0_8px_cyan]"></span>
              Coach Feedback
            </h2>
            <div className="min-h-[100px] flex items-center justify-center italic text-base md:text-lg leading-snug text-slate-300 text-center">
              {isAiLoading ? (
                <div className="flex gap-2">
                  <div className="w-2 h-2 bg-cyan-500 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-cyan-500 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                  <div className="w-2 h-2 bg-cyan-500 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                </div>
              ) : (
                `“${aiMessage}”`
              )}
            </div>
            <button 
              onClick={() => fetchAiCommentary()}
              className="mt-4 w-full py-1 text-[10px] text-slate-500 hover:text-cyan-400 border-t border-slate-800/50 pt-3 transition-colors uppercase font-bold tracking-widest"
            >
              Analyze Strategy
            </button>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-slate-900/60 border border-slate-800 p-4 rounded-xl text-center shadow-xl">
              <div className="text-[10px] text-slate-500 uppercase font-bold tracking-widest mb-1">Score</div>
              <div className="text-3xl font-orbitron text-cyan-400 drop-shadow-[0_0_5px_cyan]">{score}</div>
            </div>
            <div className="bg-slate-900/60 border border-slate-800 p-4 rounded-xl text-center shadow-xl">
              <div className="text-[10px] text-slate-500 uppercase font-bold tracking-widest mb-1">Record</div>
              <div className="text-3xl font-orbitron text-purple-400 drop-shadow-[0_0_5px_purple]">{highScore}</div>
            </div>
          </div>

          {/* Controls visible on Desktop side as well */}
          <div className="hidden lg:flex flex-col items-center gap-4 bg-slate-900/40 p-6 rounded-2xl border border-slate-800">
            <h3 className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-2">Directional Input</h3>
            <DPad direction={direction} onInput={handleInput} />
          </div>
        </div>

        {/* Center Section: Game Canvas */}
        <div className="flex flex-col items-center gap-6">
          <div className="scale-90 sm:scale-100 transform-gpu transition-transform">
            <SnakeCanvas snake={snake} food={food} status={status} />
          </div>

          <div className="w-full max-w-[400px] flex flex-col gap-4">
            {status === GameStatus.IDLE && (
              <Button onClick={resetGame} className="w-full text-xl py-5 shadow-[0_0_30px_rgba(34,211,238,0.4)] border-2 border-cyan-500/30" variant="primary">INITIALIZE LINK</Button>
            )}
            {status === GameStatus.PLAYING && (
              <Button onClick={() => setStatus(GameStatus.PAUSED)} className="w-full text-lg py-4 border-2 border-purple-500/30" variant="secondary">INTERRUPT FEED</Button>
            )}
            {status === GameStatus.PAUSED && (
              <Button onClick={() => setStatus(GameStatus.PLAYING)} className="w-full text-xl py-5 shadow-[0_0_30px_rgba(34,211,238,0.4)]" variant="primary">RE-ESTABLISH LINK</Button>
            )}
            {status === GameStatus.GAME_OVER && (
              <div className="space-y-4 animate-in fade-in zoom-in duration-300">
                <div className="text-center">
                  <h2 className="text-3xl font-orbitron text-rose-500 font-bold mb-1 tracking-tighter animate-pulse">SYSTEM OVERLOAD</h2>
                  <p className="text-slate-500 text-xs uppercase tracking-widest">Neural Sync Lost // Final Score: {score}</p>
                </div>
                <Button onClick={resetGame} className="w-full text-xl py-5 shadow-[0_0_30px_rgba(244,63,94,0.4)]" variant="danger">REBOOT SESSION</Button>
              </div>
            )}
          </div>

          {/* Mobile D-Pad (Visible on small screens) */}
          <div className="lg:hidden mt-4">
            <DPad direction={direction} onInput={handleInput} />
          </div>
        </div>

        {/* Right Section: Keyboard Shortcuts (Desktop Only) */}
        <div className="hidden xl:flex w-64 flex-col gap-4">
           <div className="bg-slate-900/40 border border-slate-800 p-6 rounded-2xl">
              <h3 className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-4">Tactical Input</h3>
              <div className="space-y-3">
                 <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400">Navigate</span>
                    <span className="px-2 py-1 bg-slate-800 rounded font-mono text-cyan-400 border border-cyan-500/30">WASD</span>
                 </div>
                 <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400">Pause</span>
                    <span className="px-2 py-1 bg-slate-800 rounded font-mono text-purple-400 border border-purple-500/30">SPACE</span>
                 </div>
                 <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-400">Alt Input</span>
                    <span className="px-2 py-1 bg-slate-800 rounded font-mono text-cyan-400 border border-cyan-500/30">ARROWS</span>
                 </div>
              </div>
           </div>
        </div>
      </main>

      <footer className="mt-auto pt-10 pb-4 text-slate-700 text-[10px] font-bold uppercase tracking-[0.4em] text-center">
        Transmission Secure // Neon Snake AI // Protocol v2.5
      </footer>
    </div>
  );
};

// Reusable D-Pad component
const DPad: React.FC<{ direction: Direction, onInput: (dir: Direction) => void }> = ({ direction, onInput }) => (
  <div className="relative w-44 h-44 flex items-center justify-center">
    <div className="absolute w-14 h-14 bg-slate-900 border border-slate-800 rounded-full z-0 shadow-inner"></div>
    {/* Up */}
    <div className="absolute top-0">
      <ControlButton onClick={() => onInput(Direction.UP)} active={direction === Direction.UP}><ArrowUpIcon /></ControlButton>
    </div>
    {/* Down */}
    <div className="absolute bottom-0">
      <ControlButton onClick={() => onInput(Direction.DOWN)} active={direction === Direction.DOWN}><ArrowDownIcon /></ControlButton>
    </div>
    {/* Left */}
    <div className="absolute left-0">
      <ControlButton onClick={() => onInput(Direction.LEFT)} active={direction === Direction.LEFT}><ArrowLeftIcon /></ControlButton>
    </div>
    {/* Right */}
    <div className="absolute right-0">
      <ControlButton onClick={() => onInput(Direction.RIGHT)} active={direction === Direction.RIGHT}><ArrowRightIcon /></ControlButton>
    </div>
  </div>
);

const ControlButton: React.FC<{ onClick: () => void, children: React.ReactNode, active?: boolean }> = ({ onClick, children, active }) => (
  <button 
    onPointerDown={(e) => { e.preventDefault(); onClick(); }}
    className={`w-14 h-14 flex items-center justify-center rounded-xl border-2 transition-all active:scale-90 shadow-lg ${
      active 
        ? 'bg-cyan-500/20 border-cyan-400 text-cyan-400 shadow-[0_0_20px_rgba(34,211,238,0.5)] scale-105' 
        : 'bg-slate-900 border-slate-800 text-slate-500 hover:border-slate-700 hover:text-slate-300'
    }`}
  >
    {children}
  </button>
);

const ArrowUpIcon = () => (
  <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 15l7-7 7 7" /></svg>
);
const ArrowDownIcon = () => (
  <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M19 9l-7 7-7-7" /></svg>
);
const ArrowLeftIcon = () => (
  <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M15 19l-7-7 7-7" /></svg>
);
const ArrowRightIcon = () => (
  <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M9 5l7 7-7 7" /></svg>
);

export default App;
