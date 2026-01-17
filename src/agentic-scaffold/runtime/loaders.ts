import { readFile, readdir } from "node:fs/promises";
import { AgentDefinition } from "./types.js";

const base = new URL("../", import.meta.url);

export async function listAgents(): Promise<string[]> {
  const agentsDir = new URL("agents/", base);
  const entries = await readdir(agentsDir, { withFileTypes: true });
  return entries
    .filter((entry) => entry.isFile() && entry.name.endsWith(".json"))
    .map((entry) => entry.name.replace(/\.json$/, ""))
    .sort();
}

export async function loadAgent(name: string): Promise<AgentDefinition> {
  const agentPath = new URL(`agents/${name}.json`, base);
  const personaPath = new URL(`personas/${name}.txt`, base);
  const examplesPath = new URL(`examples/${name}.txt`, base);

  const agentRaw = await readFile(agentPath, "utf-8");
  const agent = JSON.parse(agentRaw) as AgentDefinition;

  try {
    agent.persona = await readFile(personaPath, "utf-8");
  } catch {
    agent.persona = "";
  }

  try {
    const examples = await readFile(examplesPath, "utf-8");
    agent.examples = examples.split("\n\n").filter(Boolean);
  } catch {
    agent.examples = [];
  }

  return agent;
}
