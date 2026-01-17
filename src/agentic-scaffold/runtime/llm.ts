import { spawnSync } from "node:child_process";
import { LlmClient } from "./types.js";

export class OpenRouterClient implements LlmClient {
  constructor(
    private apiKey: string,
    private model: string,
    private baseUrl = "https://openrouter.ai/api/v1/chat/completions"
  ) {}

  private buildPayload(prompt: string) {
    return {
      model: this.model,
      messages: [
        { role: "system", content: "You are a helpful assistant." },
        { role: "user", content: prompt }
      ]
    };
  }

  async generate(prompt: string): Promise<string> {
    if (typeof fetch !== "function") {
      throw new Error("Global fetch is not available in this Node runtime.");
    }
    const response = await fetch(this.baseUrl, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${this.apiKey}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify(this.buildPayload(prompt))
    });
    if (!response.ok) {
      const body = await response.text();
      throw new Error(`OpenRouter error ${response.status}: ${body}`);
    }
    const data = (await response.json()) as {
      choices?: { message?: { content?: string } }[];
    };
    return data.choices?.[0]?.message?.content ?? "";
  }
}

export class LlamaCppCliClient implements LlmClient {
  constructor(
    private binaryPath: string,
    private modelPath: string,
    private extraArgs: string[]
  ) {}

  async generate(prompt: string): Promise<string> {
    const args = ["-m", this.modelPath, "-p", prompt, ...this.extraArgs];
    const result = spawnSync(this.binaryPath, args, { encoding: "utf-8" });
    if (result.error) {
      throw result.error;
    }
    if (result.status !== 0) {
      throw new Error(result.stderr || "llama.cpp exited with a non-zero status.");
    }
    return result.stdout.trim();
  }
}

export function getLlmFromEnv(): LlmClient {
  const backend = (process.env.LLM_BACKEND ?? "llama_cpp").toLowerCase();
  if (backend === "openrouter") {
    const apiKey = process.env.OPENROUTER_API_KEY;
    const model = process.env.OPENROUTER_MODEL ?? "openrouter/auto";
    const baseUrl =
      process.env.OPENROUTER_BASE_URL ?? "https://openrouter.ai/api/v1/chat/completions";
    if (!apiKey) {
      throw new Error("OPENROUTER_API_KEY is required for OpenRouter backend.");
    }
    return new OpenRouterClient(apiKey, model, baseUrl);
  }

  if (backend === "llama_cpp") {
    const binaryPath = process.env.LLAMA_CPP_BIN;
    const modelPath = process.env.LLAMA_CPP_MODEL;
    const extra = process.env.LLAMA_CPP_ARGS ?? "";
    const extraArgs = extra.split(/\s+/).filter(Boolean);
    if (!binaryPath || !modelPath) {
      throw new Error("LLAMA_CPP_BIN and LLAMA_CPP_MODEL are required for llama.cpp backend.");
    }
    return new LlamaCppCliClient(binaryPath, modelPath, extraArgs);
  }

  throw new Error(`Unknown LLM_BACKEND: ${backend}`);
}
