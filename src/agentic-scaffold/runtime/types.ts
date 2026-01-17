export type AgentDefinition = {
  name: string;
  systemPrompt: string;
  persona?: string;
  examples?: string[];
  tools?: string[];
};

export type LlmClient = {
  generate(prompt: string): Promise<string>;
};
