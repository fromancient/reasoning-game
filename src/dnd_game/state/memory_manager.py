"""
Memory Manager for long campaigns.
Implements windowing, summarization, key-value memory, and context pruning.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from ..models.game_state import GameState, GameEvent
from ..logging.logger import GameLogger


class MemoryManager:
    """Manages memory techniques for long-running campaigns."""

    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.3):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)

    def apply_windowing(self, events: List[GameEvent], window_size: int = 10) -> List[GameEvent]:
        """Keep only the most recent N events (windowing)."""
        if len(events) <= window_size:
            return events
        return events[-window_size:]

    def generate_campaign_summary(self, events: List[GameEvent]) -> str:
        """Generate a compressed summary of old events."""

        if not events:
            return "The adventure has just begun."

        # Prepare event descriptions for summarization
        event_texts = []
        for event in events:
            event_texts.append(f"Turn {event.turn}: {event.description}")

        events_text = "\n".join(event_texts)

        prompt = ChatPromptTemplate.from_template("""
Summarize the following Dungeons & Dragons campaign events into a concise narrative summary.
Focus on:
- Major discoveries and achievements
- Important character developments
- Key items acquired or lost
- Major plot points or conflicts resolved
- Current quest status

Keep the summary under 200 words and maintain chronological flow.

Events:
{events}

Summary:""")

        chain = prompt | self.llm | StrOutputParser()
        summary = chain.invoke({"events": events_text})

        return summary.strip()

    def extract_key_facts(self, events: List[GameEvent]) -> Dict[str, Any]:
        """Extract and consolidate key facts from events (key-value memory)."""

        key_facts = {}

        for event in events:
            # Extract structured information from events
            desc = event.description.lower()

            # Track item acquisitions
            if "found" in desc or "acquired" in desc or "picked up" in desc:
                if "key" in desc:
                    key_facts["has_brass_key"] = True
                if "potion" in desc:
                    key_facts["has_healing_potion"] = True
                if "sword" in desc:
                    key_facts["has_magic_sword"] = True

            # Track location discoveries
            if "entered" in desc or "discovered" in desc:
                if "treasure room" in desc:
                    key_facts["discovered_treasure_room"] = True
                if "guard room" in desc:
                    key_facts["discovered_guard_room"] = True

            # Track quest progress
            if "defeated" in desc:
                if "goblin" in desc:
                    key_facts["defeated_goblin"] = True
                if "captain vex" in desc:
                    key_facts["defeated_captain_vex"] = True

        return key_facts

    def prune_context(self, full_context: str, current_query: str, max_tokens: int = 2000) -> str:
        """Prune irrelevant context to stay within token limits."""

        # Simple relevance-based pruning
        lines = full_context.split('\n')
        relevant_lines = []

        query_lower = current_query.lower()
        relevance_keywords = []

        # Extract keywords from query
        if "key" in query_lower:
            relevance_keywords.extend(["key", "brass", "locked", "door"])
        if "potion" in query_lower:
            relevance_keywords.extend(["potion", "healing", "health", "hp"])
        if "captain" in query_lower or "vex" in query_lower:
            relevance_keywords.extend(["captain", "vex", "guard"])
        if "treasure" in query_lower:
            relevance_keywords.extend(["treasure", "chest", "gold"])

        # Keep lines that contain relevant keywords or are recent events
        for i, line in enumerate(lines):
            line_lower = line.lower()
            is_relevant = any(keyword in line_lower for keyword in relevance_keywords)
            is_recent = i >= len(lines) - 5  # Keep last 5 lines always

            if is_relevant or is_recent or not relevance_keywords:
                relevant_lines.append(line)

        pruned_context = '\n'.join(relevant_lines)

        # If still too long, truncate with summary
        if len(pruned_context) > max_tokens:
            summary_lines = relevant_lines[:3] + ["... [older events summarized] ..."] + relevant_lines[-3:]
            pruned_context = '\n'.join(summary_lines)

        return pruned_context

    def consolidate_memory(self, game_state: GameState, logger: GameLogger) -> None:
        """Apply MEM1 recursive consolidation to manage long-term memory."""

        # Check if we need to consolidate (every 10 turns)
        if game_state.turn % 10 != 0:
            return

        # Get all events
        all_events = game_state.event_history

        # Generate new summary
        old_events = all_events[:-10] if len(all_events) > 10 else []
        if old_events:
            new_summary = self.generate_campaign_summary(old_events)
            game_state.campaign_summary = new_summary

            # Log the consolidation
            logger.log_meta_event(
                f"Memory consolidation: Generated campaign summary for turns 1-{old_events[-1].turn}",
                {"summary": new_summary}
            )

        # Update key facts
        recent_events = all_events[-20:] if len(all_events) > 20 else all_events
        new_key_facts = self.extract_key_facts(recent_events)

        # Merge with existing key facts
        game_state.key_facts.update(new_key_facts)

        # Apply windowing to event history
        game_state.event_history = self.apply_windowing(all_events, window_size=15)

    def get_context_for_turn(self, game_state: GameState, current_action: str) -> str:
        """Get optimized context for the current turn using all memory techniques."""

        context_parts = []

        # Current scene
        if game_state.world.current_scene:
            context_parts.append(f"Current Scene: {game_state.world.current_scene.description}")

        # Campaign summary (for long-term memory)
        if game_state.campaign_summary:
            context_parts.append(f"Campaign Summary: {game_state.campaign_summary}")

        # Key facts (structured memory)
        if game_state.key_facts:
            facts_text = ", ".join(f"{k}: {v}" for k, v in game_state.key_facts.items())
            context_parts.append(f"Key Facts: {facts_text}")

        # Recent events (windowed)
        recent_events = game_state.get_recent_events(5)
        if recent_events:
            events_text = "\n".join(f"- Turn {e.turn}: {e.description}" for e in recent_events)
            context_parts.append(f"Recent Events:\n{events_text}")

        # Prune based on current action
        full_context = "\n\n".join(context_parts)
        pruned_context = self.prune_context(full_context, current_action)

        return pruned_context
