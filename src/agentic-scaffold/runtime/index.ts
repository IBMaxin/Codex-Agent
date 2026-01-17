import { listAgents, loadAgent } from "./loaders.js";
import { getLlmFromEnv } from "./llm.js";
import { runAgent } from "./runner.js";
import { selectAgentName } from "./supervisor.js";

const input = process.argv.slice(2).join(" ") || "Plan a refactor and propose next steps.";

const agents = await listAgents();
const agentName = selectAgentName(input, agents);
const agent = await loadAgent(agentName);
const llm = getLlmFromEnv();
const result = await runAgent(agent, input, llm);
console.log(result);
