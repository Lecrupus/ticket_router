from openenv.core.env_client import EnvClient
from openenv.core.client_types import StepResult
from models import TicketAction, TicketObservation, TicketState

class TicketRouterEnv(EnvClient[TicketAction, TicketObservation, TicketState]):
    
    # 1. Action -> Internet
    def _step_payload(self, action: TicketAction) -> dict:
        """Converts the AI's Action into a simple dictionary to send over the web."""
        return {"routed_department": action.routed_department}

    # 2. Internet -> Observation
    def _parse_result(self, payload: dict) -> StepResult:
        """Takes the server's raw web response and turns it back into a clean Observation."""
        obs_data = payload.get("observation", {})
        
        observation = TicketObservation(
            done=payload.get("done", False),
            reward=payload.get("reward"),
            email_text=obs_data.get("email_text", ""),
            tickets_remaining_in_queue=obs_data.get("tickets_remaining_in_queue", 0),
            feedback_message=obs_data.get("feedback_message", "")
        )
        
        return StepResult(
            observation=observation,
            reward=payload.get("reward"),
            done=payload.get("done", False)
        )

    # 3. Internet -> State
    def _parse_state(self, payload: dict) -> TicketState:
        """Takes the server's raw web response and turns it back into the hidden State."""
        return TicketState(
            episode_id=payload.get("episode_id"),
            step_count=payload.get("step_count", 0),
            current_email=payload.get("current_email", ""),
            correct_department=payload.get("correct_department", ""),
            total_tickets=payload.get("total_tickets", 0)
        )