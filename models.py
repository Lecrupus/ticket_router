from typing import Literal, Optional
from openenv.core.env_server import Action, Observation, State

# Define the allowed departments
Department = Literal["billing", "tech_support", "refunds", "general"]

class TicketAction(Action):
    """What the agent does: routes the ticket to a department."""
    routed_department: Department

class TicketObservation(Observation):
    """What the agent sees: the email and queue status."""
    email_text: str
    tickets_remaining_in_queue: int
    feedback_message: str

class TicketState(State):
    """The hidden reality of the environment."""
    current_email: str = ""
    correct_department: str = ""
    total_tickets: int = 0