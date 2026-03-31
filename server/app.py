from openenv.core.env_server import create_fastapi_app

# Import our brain
from server.environment import TicketRouterEnvironment

# Import our rules
from models import TicketAction, TicketObservation

# Pass all three into the app creator!
app = create_fastapi_app(
    TicketRouterEnvironment, 
    TicketAction, 
    TicketObservation
)