import uuid
import random
from typing import List, Dict
from openenv.core.env_server import Environment
from models import TicketAction, TicketObservation, TicketState

# 1. THE FAKE DATABASE
# This is our stream of realistic corporate emails.
INBOX_DATA = [
    {"text": "My credit card was charged twice for the same order!", "dept": "billing"},
    {"text": "The app keeps crashing when I try to upload a profile picture.", "dept": "tech_support"},
    {"text": "I want to return my shoes, they don't fit.", "dept": "refunds"},
    {"text": "What are your store hours on Thanksgiving?", "dept": "general"},
    {"text": "I never got my invoice for last month's subscription.", "dept": "billing"},
    {"text": "Error 404 appears on the checkout page.", "dept": "tech_support"}
]

class TicketRouterEnvironment(Environment):
    SUPPORTS_CONCURRENT_SESSIONS = True

    def __init__(self):
        self._state = TicketState()
        self._queue: List[Dict[str, str]] = []

    # 2. STARTING A NEW GAME
    def reset(self, seed=None, episode_id=None, **kwargs) -> TicketObservation:
        """Called at the start of every new episode."""
        if seed is not None:
            random.seed(seed)
            
        # We grab 3 random emails to form a "shift" for the AI
        self._queue = random.sample(INBOX_DATA, 3)
        
        # Pull the first ticket off the pile
        current_ticket = self._queue.pop(0)
        
        # Update the hidden Referee State
        self._state = TicketState(
            episode_id=episode_id or str(uuid.uuid4()),
            step_count=0,
            current_email=current_ticket["text"],
            correct_department=current_ticket["dept"],
            total_tickets=len(self._queue)
        )
        
        # Return what the AI is allowed to see on its screen
        return TicketObservation(
            done=False,
            reward=None,
            email_text=self._state.current_email,
            tickets_remaining_in_queue=self._state.total_tickets,
            feedback_message="Welcome to the support desk. Route the first ticket!"
        )

    # 3. PROCESSING A MOVE
    def step(self, action: TicketAction, timeout_s=None, **kwargs) -> TicketObservation:
        """Called every time the AI submits a guess."""
        self._state.step_count += 1
        
        # Did the AI guess correctly?
        is_correct = action.routed_department == self._state.correct_department
        
        # THE REWARD FUNCTION
        # If they get it right, +1 point. If they misroute a customer, -0.5 points!
        reward = 1.0 if is_correct else -0.5
        
        feedback = f"Correctly routed to {action.routed_department}!" if is_correct else f"Wrong! It should have gone to {self._state.correct_department}."

        # Are there any tickets left?
        done = len(self._queue) == 0
        
        if not done:
            # Load up the next email
            next_ticket = self._queue.pop(0)
            self._state.current_email = next_ticket["text"]
            self._state.correct_department = next_ticket["dept"]
            self._state.total_tickets = len(self._queue)
        else:
            # The shift is over
            self._state.current_email = "INBOX ZERO"
            self._state.correct_department = ""
            self._state.total_tickets = 0
            feedback += " Queue is empty. Great job!"

        # Send the updated screen back to the AI
        return TicketObservation(
            done=done,
            reward=reward,
            email_text=self._state.current_email,
            tickets_remaining_in_queue=self._state.total_tickets,
            feedback_message=feedback
        )

    @property
    def state(self) -> TicketState:
        return self._state