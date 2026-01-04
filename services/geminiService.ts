
import { GoogleGenAI } from "@google/genai";

export class GeminiService {
  async getGameCommentary(score: number, snakeLength: number, boardState: string) {
    try {
      // 动态获取 API KEY，避免初始化时的 ReferenceError
      const apiKey = typeof process !== 'undefined' ? process.env.API_KEY : '';
      if (!apiKey) {
        return "System standby. Connect to AI for strategy.";
      }

      const ai = new GoogleGenAI({ apiKey });
      const response = await ai.models.generateContent({
        model: 'gemini-3-flash-preview',
        contents: `I am playing a Snake game. Current Score: ${score}, Snake Length: ${snakeLength}. The board is ${boardState}. 
        Give me a very short, witty, and encouraging comment (max 15 words) as an AI game coach. 
        If I just crashed, make it a funny "roast". If I'm doing well, be impressed.`,
        config: {
          temperature: 0.8,
          maxOutputTokens: 50,
        }
      });
      return response.text || "Keep your eyes on the data segments!";
    } catch (error) {
      console.error("Gemini Commentary Error:", error);
      return "Focus on the signal, ignore the noise.";
    }
  }
}

export const geminiService = new GeminiService();
