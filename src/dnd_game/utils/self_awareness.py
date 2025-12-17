"""
Self-Awareness tools for Challenge 4: The Self-Aware Dungeon.
Provides tools for agents to read their own logs and source code.
"""

import os
import inspect
from typing import Dict, List, Optional, Any
from pathlib import Path

from ..logging.storage import JSONLStorage, LogQuery
from ..logging.logger import LogEntry


class SelfAwarenessTools:
    """Tools that allow agents to inspect their own behavior and code."""

    def __init__(self, session_id: str, project_root: str = "."):
        self.session_id = session_id
        self.project_root = Path(project_root)
        self.log_storage = JSONLStorage()

    def read_recent_logs(self, n_recent: int = 10) -> str:
        """Read the N most recent log entries from this session."""
        logs = self.log_storage.load_session_logs(self.session_id)
        recent_logs = logs[-n_recent:] if len(logs) >= n_recent else logs

        if not recent_logs:
            return "No logs found for this session."

        log_entries = []
        for log in recent_logs:
            entry = f"[{log.timestamp.strftime('%H:%M:%S')}] Turn {log.turn} | {log.event_type.upper()} | {log.actor}: {log.message}"
            if log.tags:
                entry += f" | Tags: {', '.join(log.tags)}"
            log_entries.append(entry)

        return "\n".join(log_entries)

    def read_source_file(self, filepath: str) -> str:
        """Read a source file from the agent's own codebase."""
        try:
            # Security: only allow reading from the project directory
            full_path = (self.project_root / filepath).resolve()
            if not str(full_path).startswith(str(self.project_root.resolve())):
                return "Error: Cannot read files outside the project directory."

            if not full_path.exists():
                return f"Error: File {filepath} not found."

            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Limit response size
            if len(content) > 10000:
                content = content[:10000] + "\n\n[Content truncated for length]"

            return f"Content of {filepath}:\n\n{content}"

        except Exception as e:
            return f"Error reading file {filepath}: {str(e)}"

    def analyze_failure_patterns(self, lookback_turns: int = 20) -> str:
        """Analyze logs for failure patterns and repeated errors."""
        logs = self.log_storage.load_session_logs(self.session_id)
        recent_logs = logs[-lookback_turns:] if len(logs) >= lookback_turns else logs

        if not recent_logs:
            return "No logs available for analysis."

        # Analyze for patterns
        error_count = 0
        ruling_challenges = 0
        repeated_actions = {}
        failure_streak = 0

        for log in recent_logs:
            if log.level.value == "ERROR":
                error_count += 1

            if "ruling_challenged" in log.tags:
                ruling_challenges += 1

            # Check for repeated similar actions
            if log.event_type == "player_action":
                action_key = log.message.lower()[:50]  # First 50 chars as key
                repeated_actions[action_key] = repeated_actions.get(action_key, 0) + 1

            # Check for consecutive failures
            if "FAILURE" in log.message and log.event_type == "gm_resolution":
                failure_streak += 1
            else:
                failure_streak = 0

        analysis = f"""
Log Analysis for session {self.session_id} (last {len(recent_logs)} entries):

Errors: {error_count}
Ruling Challenges: {ruling_challenges}
Current Failure Streak: {failure_streak}

Repeated Actions:
"""

        # Show top repeated actions
        sorted_repeats = sorted(repeated_actions.items(), key=lambda x: x[1], reverse=True)
        for action, count in sorted_repeats[:5]:
            if count > 1:
                analysis += f"- '{action}' repeated {count} times\n"

        # Provide recommendations
        recommendations = []
        if failure_streak >= 3:
            recommendations.append("Detected consecutive failures - consider adjusting action strategy")
        if ruling_challenges >= 2:
            recommendations.append("Multiple ruling challenges - review ruling consistency")
        if error_count > 0:
            recommendations.append(f"Found {error_count} errors - check system stability")

        if recommendations:
            analysis += "\nRecommendations:\n" + "\n".join(f"- {rec}" for rec in recommendations)
        else:
            analysis += "\nNo concerning patterns detected."

        return analysis

    def explain_agent_behavior(self, question: str) -> str:
        """Answer questions about how the agent works by reading code and logs."""

        # Try to find relevant code files based on the question
        question_lower = question.lower()

        relevant_files = []
        if "resolve" in question_lower or "ruling" in question_lower:
            relevant_files.append("src/dnd_game/agents/gm_agent.py")
        if "action" in question_lower or "player" in question_lower:
            relevant_files.append("src/dnd_game/agents/player_agent.py")
        if "memory" in question_lower or "campaign" in question_lower:
            relevant_files.append("src/dnd_game/state/memory_manager.py")
        if "log" in question_lower:
            relevant_files.append("src/dnd_game/logging/logger.py")

        # Read relevant source files
        code_context = ""
        for file_path in relevant_files[:2]:  # Limit to 2 files to avoid overload
            code_content = self.read_source_file(file_path)
            if not code_content.startswith("Error"):
                code_context += f"\n\n=== {file_path} ===\n{code_content}"

        # Get recent logs for context
        recent_logs = self.read_recent_logs(5)

        # Create explanation prompt
        from langchain_openai import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate

        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

        prompt = ChatPromptTemplate.from_template("""
You are explaining how this D&D simulation system works. Use the provided code and logs to give an accurate explanation.

Question: {question}

Relevant Code:
{code_context}

Recent Logs:
{recent_logs}

Provide a clear, accurate explanation based on the actual code and behavior. Do not make up functionality that doesn't exist.
""")

        response = llm.invoke({
            "question": question,
            "code_context": code_context[:5000],  # Limit context
            "recent_logs": recent_logs
        })

        return response.content

    def detect_loop(self, max_turns: int = 10) -> str:
        """Detect if the agent is stuck in a repetitive loop."""
        logs = self.log_storage.load_session_logs(self.session_id)
        recent_logs = logs[-max_turns:] if len(logs) >= max_turns else logs

        if len(recent_logs) < 5:
            return "Not enough log history to detect loops."

        # Check for repetitive patterns
        recent_messages = [log.message for log in recent_logs]

        # Simple loop detection: same sequence repeating
        half_point = len(recent_messages) // 2
        first_half = recent_messages[:half_point]
        second_half = recent_messages[half_point:half_point*2]

        if first_half == second_half and len(first_half) >= 3:
            return f"Detected repetitive loop in recent turns: {first_half}"

        # Check for same action repeated multiple times
        last_5_actions = recent_messages[-5:]
        if len(set(last_5_actions)) == 1:
            return f"Same action repeated {len(last_5_actions)} times consecutively: {last_5_actions[0]}"

        return "No repetitive loops detected."
