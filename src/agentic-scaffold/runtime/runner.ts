import { AgentDefinition, LlmClient } from "./types.js";

export function buildPrompt(agent: AgentDefinition, input: string): string {
  const system = agent.systemPrompt.trim();
  const persona = agent.persona ? `\n\nPersona:\n${agent.persona}` : "";
  const examples = agent.examples?.length ? `\n\nExamples:\n${agent.examples.join("\n\n")}` : "";
  return `${system}${persona}${examples}\n\nUser:\n${input}`;
}

export async function runAgent(
  agent: AgentDefinition,
  input: string,
  llm: LlmClient
): Promise<string> {
  const prompt = buildPrompt(agent, input);
  return llm.generate(prompt);
}
