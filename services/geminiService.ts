
import { GoogleGenAI, Type } from "@google/genai";

export class GeminiService {
  private ai: GoogleGenAI;

  constructor() {
    this.ai = new GoogleGenAI({ apiKey: process.env.API_KEY || '' });
  }

  async getGameCommentary(score: number, snakeLength: number, boardState: string) {
    try {
      const response = await this.ai.models.generateContent({
        model: 'gemini-3-flash-latest',
        contents: `I am playing a Snake game. Current Score: ${score}, Snake Length: ${snakeLength}. The board is ${boardState}. 
        Give me a very short, witty, and encouraging comment (max 15 words) as an AI game coach. 
        If I just crashed, make it a funny "roast". If I'm doing well, be impressed.`,
        config: {
          temperature: 0.8,
          maxOutputTokens: 50,
        }
      });
      return response.text || "Keep going, champion!";
    } catch (error) {
      console.error("Gemini Commentary Error:", error);
      return "Focus on the next apple!";
    }
  }
}

export const geminiService = new GeminiService();
