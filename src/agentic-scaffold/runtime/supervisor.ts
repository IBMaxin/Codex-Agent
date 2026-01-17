const KEYWORD_MAP: Record<string, string[]> = {
  planner: ["plan", "design", "architecture", "refactor", "roadmap"],
  coder: ["implement", "code", "fix", "bug", "feature"],
  reviewer: ["review", "audit", "security", "risk", "quality"]
};

export function selectAgentName(task: string, available: string[]): string {
  const taskLower = task.toLowerCase();
  for (const [agentName, keywords] of Object.entries(KEYWORD_MAP)) {
    if (available.includes(agentName) && keywords.some((word) => taskLower.includes(word))) {
      return agentName;
    }
  }
  return available.includes("planner") ? "planner" : available[0];
}
