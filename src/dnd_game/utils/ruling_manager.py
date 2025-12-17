"""
Ruling Manager for Challenge 3: The Ruling.
Handles justified rulings with reasoning traces and challenge/re-evaluation logic.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from ..logging.logger import GameLogger


@dataclass
class Ruling:
    """A GM ruling with reasoning trace."""
    id: str
    turn: int
    action: str
    player: str
    outcome: str
    reasoning_trace: Dict[str, Any]
    state_changes: Dict[str, Any]
    challenged: bool = False
    challenge_response: Optional[str] = None
    revised_outcome: Optional[str] = None


class RulingManager:
    """Manages GM rulings, reasoning traces, and challenge resolution."""

    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.3):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.rulings: Dict[str, Ruling] = {}
        self.logger: Optional[GameLogger] = None

    def set_logger(self, logger: GameLogger) -> None:
        """Set the logger for this manager."""
        self.logger = logger

    def evaluate_ruling(self, action: str, player: str, context: Dict[str, Any],
                       turn: int) -> Ruling:
        """
        Evaluate an action and create a ruling with detailed reasoning trace.
        This implements the core of Challenge 3.
        """

        # Create comprehensive ruling prompt
        prompt = ChatPromptTemplate.from_template("""
You are a D&D Game Master making a ruling on a player action. You must provide a complete reasoning trace.

Player Action: {action}
Player: {player}
Context: {context}

Evaluate this action following D&D 5th Edition rules and logic. Provide:

1. **Action Analysis**: What exactly is the player trying to do?
2. **Relevant Factors**: Character abilities, items, environmental factors, difficulty
3. **Rules Application**: Which rules or mechanics apply?
4. **Success Determination**: Clear logic for success/failure
5. **Consequences**: What happens as a result
6. **Consistency Check**: How this fits with previous rulings

Respond in JSON format:
{{
    "action_analysis": "What the player is attempting",
    "relevant_factors": {{
        "character_abilities": ["ability1", "ability2"],
        "items_equipment": ["item1", "item2"],
        "environmental_factors": ["factor1", "factor2"],
        "difficulty_modifiers": ["modifier1", "modifier2"]
    }},
    "rules_application": "Which D&D rules apply and how",
    "success_logic": "Step-by-step success determination",
    "outcome": "SUCCESS" or "FAILURE" or "PARTIAL",
    "consequences": "What happens as a result",
    "narrative_result": "How to describe this to players",
    "state_changes": {{
        "character_updates": {{"hp_change": 0, "inventory_changes": []}},
        "world_updates": {{"items_added": [], "items_removed": []}}
    }}
}}
""")

        chain = prompt | self.llm | JsonOutputParser()
        ruling_data = chain.invoke({
            "action": action,
            "player": player,
            "context": str(context)
        })

        # Create ruling object
        ruling_id = f"ruling_{turn}_{player}"
        ruling = Ruling(
            id=ruling_id,
            turn=turn,
            action=action,
            player=player,
            outcome=ruling_data["outcome"],
            reasoning_trace={
                "action_analysis": ruling_data["action_analysis"],
                "relevant_factors": ruling_data["relevant_factors"],
                "rules_application": ruling_data["rules_application"],
                "success_logic": ruling_data["success_logic"],
                "consequences": ruling_data["consequences"]
            },
            state_changes=ruling_data.get("state_changes", {})
        )

        # Store ruling
        self.rulings[ruling_id] = ruling

        # Log the ruling
        if self.logger:
            self.logger.log_event(
                event_type="ruling_made",
                actor="GM",
                message=f"Ruling on '{action}': {ruling.outcome}",
                context={"ruling_id": ruling_id, "reasoning": ruling.reasoning_trace},
                tags=["ruling", "challenge_3"]
            )

        return ruling

    def challenge_ruling(self, ruling_id: str, challenge_reason: str,
                        challenger: str, context: Dict[str, Any]) -> Tuple[bool, str, Optional[Ruling]]:
        """
        Handle a challenge to a ruling.
        Returns (accepted_challenge, response, revised_ruling)
        """

        if ruling_id not in self.rulings:
            return False, "Ruling not found.", None

        original_ruling = self.rulings[ruling_id]
        original_ruling.challenged = True

        # Create challenge evaluation prompt
        prompt = ChatPromptTemplate.from_template("""
A player is challenging a GM ruling. Evaluate whether the challenge is valid and if the ruling should be revised.

Original Action: {action}
Original Ruling: {outcome}
Original Reasoning: {reasoning}

Challenge by {challenger}: {challenge_reason}

Current Context: {context}

Consider:
1. Does the challenge identify a valid rules oversight?
2. Does the challenge present new relevant information?
3. Should the ruling be upheld, revised, or overturned?
4. What would be a fair resolution?

Respond in JSON format:
{{
    "challenge_valid": boolean,
    "analysis": "Why the challenge is/isn't valid",
    "ruling_upheld": boolean,
    "revised_outcome": "SUCCESS/FAILURE/PARTIAL" (if revising),
    "revised_reasoning": "Updated reasoning if revised",
    "response_to_player": "How to explain the decision"
}}
""")

        chain = prompt | self.llm | JsonOutputParser()
        challenge_result = chain.invoke({
            "action": original_ruling.action,
            "outcome": original_ruling.outcome,
            "reasoning": original_ruling.reasoning_trace,
            "challenger": challenger,
            "challenge_reason": challenge_reason,
            "context": str(context)
        })

        # Update ruling with challenge result
        original_ruling.challenge_response = challenge_result["response_to_player"]

        revised_ruling = None
        if not challenge_result["ruling_upheld"]:
            # Create revised ruling
            revised_ruling = Ruling(
                id=f"{ruling_id}_revised",
                turn=original_ruling.turn,
                action=original_ruling.action,
                player=original_ruling.player,
                outcome=challenge_result["revised_outcome"],
                reasoning_trace={
                    **original_ruling.reasoning_trace,
                    "challenge_analysis": challenge_result["analysis"],
                    "revised_reasoning": challenge_result["revised_reasoning"]
                },
                state_changes=original_ruling.state_changes,  # Could be updated
                challenged=True,
                challenge_response=challenge_result["response_to_player"]
            )
            self.rulings[revised_ruling.id] = revised_ruling

        # Log the challenge resolution
        if self.logger:
            self.logger.log_event(
                event_type="ruling_challenged",
                actor=challenger,
                message=f"Challenged ruling {ruling_id}: {'upheld' if challenge_result['ruling_upheld'] else 'revised'}",
                context={
                    "ruling_id": ruling_id,
                    "challenge_reason": challenge_reason,
                    "challenge_result": challenge_result
                },
                tags=["ruling_challenge", "challenge_3"]
            )

        return challenge_result["challenge_valid"], challenge_result["response_to_player"], revised_ruling

    def get_ruling_history(self, player: Optional[str] = None) -> List[Ruling]:
        """Get ruling history, optionally filtered by player."""
        rulings = list(self.rulings.values())
        if player:
            rulings = [r for r in rulings if r.player == player]
        return sorted(rulings, key=lambda r: r.turn, reverse=True)

    def get_similar_rulings(self, action_type: str) -> List[Ruling]:
        """Get rulings similar to a given action type for consistency checking."""
        # Simple keyword matching - could be enhanced with embeddings
        similar = []
        for ruling in self.rulings.values():
            if action_type.lower() in ruling.action.lower():
                similar.append(ruling)
        return similar
