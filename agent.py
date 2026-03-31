import asyncio
from client import TicketRouterEnv
from models import TicketAction

def simple_ai_brain(email_text: str) -> str:
    """A very simple keyword-based AI to test our game."""
    text = email_text.lower()
    
    if "card" in text or "charged" in text or "invoice" in text:
        return "billing"
    elif "crash" in text or "error" in text or "app" in text:
        return "tech_support"
    elif "return" in text or "refund" in text or "fit" in text:
        return "refunds"
    else:
        return "general"

async def main():
    print(" Connecting AI Agent to the Environment...")
    
    # Connect to your running local server
    env = TicketRouterEnv(base_url="http://127.0.0.1:8000")
    
    # We AWAIT the reset so the server has time to send the data!
   # We AWAIT the reset, which gives us a StepResult envelope
    reset_result = await env.reset()
    # Now we pull the actual Observation out of the envelope
    obs = reset_result.observation
    
    print(f"\n Game Started! {obs.tickets_remaining_in_queue} tickets in queue.")
    
    done = False
    total_score = 0.0

    while not done:
        print("-" * 50)
        print(f"EMAIL READS: '{obs.email_text}'")
        
        chosen_dept = simple_ai_brain(obs.email_text)
        print(f" AI GUESSES: {chosen_dept}")
        
        action = TicketAction(routed_department=chosen_dept)
        
        # We AWAIT the step for the same reason
        step_result = await env.step(action)
        
        obs = step_result.observation
        reward = step_result.reward
        done = step_result.done
        total_score += reward
        
        print(f"  SERVER SAYS: {obs.feedback_message}")
        print(f" REWARD EARNED: {reward}")

    print("=" * 50)
    print(f" SHIFT OVER! Final AI Score: {total_score}")

if __name__ == "__main__":
    # We use asyncio to run the main loop
    asyncio.run(main())