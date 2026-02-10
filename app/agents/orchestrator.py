"""
Orchestrator Agent for routing and coordinating other agents.
"""
from typing import Optional, Any
from enum import Enum
from app.agents.base import BaseAgent
from app.agents.classification import ClassificationAgent
from app.agents.insights import InsightAgent
from app.agents.conversational import ConversationalAgent
from app.agents.prediction import PredictionAgent


class TaskType(str, Enum):
    """Types of tasks the orchestrator can route."""
    CLASSIFY_TRANSACTION = "classify_transaction"
    GENERATE_INSIGHTS = "generate_insights"
    CHAT = "chat"
    BATCH_PROCESS = "batch_process"
    PREDICT_SPENDING = "predict_spending"


class OrchestratorAgent(BaseAgent):
    """
    Central orchestrator that routes requests to appropriate agents.
    
    Responsibilities:
    - Determine which agent(s) should handle a request
    - Coordinate multi-agent workflows
    - Aggregate results from multiple agents
    - Manage context passing between agents
    """
    
    def __init__(self):
        super().__init__(
            name="Orchestrator",
            description="Central coordinator for all financial AI agents."
        )
        
        # Initialize child agents
        self._classification_agent = None
        self._insight_agent = None
        self._conversational_agent = None
        self._prediction_agent = None
    
    @property
    def classification_agent(self) -> ClassificationAgent:
        """Lazy initialization of classification agent."""
        if self._classification_agent is None:
            self._classification_agent = ClassificationAgent()
        return self._classification_agent
    
    @property
    def insight_agent(self) -> InsightAgent:
        """Lazy initialization of insight agent."""
        if self._insight_agent is None:
            self._insight_agent = InsightAgent()
        return self._insight_agent
    
    @property
    def conversational_agent(self) -> ConversationalAgent:
        """Lazy initialization of conversational agent."""
        if self._conversational_agent is None:
            self._conversational_agent = ConversationalAgent()
        return self._conversational_agent
    
    @property
    def prediction_agent(self) -> PredictionAgent:
        """Lazy initialization of prediction agent."""
        if self._prediction_agent is None:
            self._prediction_agent = PredictionAgent()
        return self._prediction_agent
    
    async def process(
        self,
        input_data: dict,
        context: Optional[dict] = None
    ) -> Any:
        """
        Route and process a request.
        
        Args:
            input_data: Dict with:
                - task_type: TaskType enum value
                - payload: Task-specific data
                - context: Optional additional context
                
        Returns:
            Result from the appropriate agent(s)
        """
        task_type = input_data.get("task_type")
        payload = input_data.get("payload", {})
        ctx = context or input_data.get("context", {})
        
        if task_type == TaskType.CLASSIFY_TRANSACTION:
            return await self._handle_classification(payload, ctx)
        
        elif task_type == TaskType.GENERATE_INSIGHTS:
            return await self._handle_insights(payload, ctx)
        
        elif task_type == TaskType.CHAT:
            return await self._handle_chat(payload, ctx)
        
        elif task_type == TaskType.BATCH_PROCESS:
            return await self._handle_batch(payload, ctx)
        
        elif task_type == TaskType.PREDICT_SPENDING:
            return await self._handle_prediction(payload, ctx)
        
        else:
            # Default to chat for unknown task types
            return await self._handle_chat({"message": str(payload)}, ctx)
    
    async def _handle_classification(
        self,
        payload: dict,
        context: dict
    ) -> dict:
        """Handle transaction classification request."""
        return await self.classification_agent.process(payload, context)
    
    async def _handle_insights(
        self,
        payload: dict,
        context: dict
    ) -> list:
        """Handle insight generation request."""
        return await self.insight_agent.process(payload, context)
    
    async def _handle_prediction(
        self,
        payload: dict,
        context: dict
    ) -> dict:
        """Handle spending prediction request."""
        return await self.prediction_agent.process(payload, context)
    
    async def _handle_chat(
        self,
        payload: dict,
        context: dict
    ):
        """Handle conversational query."""
        # Inject context data if available
        if context:
            payload["user_data"] = context
        return await self.conversational_agent.process(payload, context)
    
    async def _handle_batch(
        self,
        payload: dict,
        context: dict
    ) -> dict:
        """
        Handle batch processing of new transactions.
        
        This is a multi-agent workflow:
        1. Classify all transactions
        2. Generate insights based on classified data
        """
        transactions = payload.get("transactions", [])
        budgets = payload.get("budgets", [])
        
        # Step 1: Classify all transactions
        classified = await self.classification_agent.batch_classify(transactions)
        
        # Apply classifications back to transactions
        classification_map = {c["transaction_id"]: c for c in classified}
        for tx in transactions:
            if tx.get("id") in classification_map:
                cls = classification_map[tx["id"]]
                tx["category"] = cls["category"]
                tx["classification_confidence"] = cls["confidence"]
        
        # Step 2: Generate insights
        insight_input = {
            "transactions": transactions,
            "budgets": budgets,
            "period": payload.get("period", "this month")
        }
        insights = await self.insight_agent.process(insight_input, context)
        
        return {
            "classifications": classified,
            "insights": [i.model_dump() for i in insights],
            "transaction_count": len(transactions),
            "insight_count": len(insights)
        }
    
    async def classify_and_respond(
        self,
        transaction: dict,
        ask_for_confirmation: bool = False
    ) -> dict:
        """
        Convenience method: Classify a transaction and optionally get user-friendly response.
        """
        classification = await self._handle_classification(transaction, {})
        
        if ask_for_confirmation and classification.get("confidence", 0) < 0.7:
            # Low confidence - prepare confirmation request
            chat_response = await self._handle_chat({
                "message": f"I classified a transaction of ₹{transaction.get('amount', 0)} "
                          f"({transaction.get('description', 'Unknown')}) as '{classification.get('category', 'Other')}'. "
                          f"Is this correct?"
            }, {"classification": classification})
            
            return {
                "classification": classification,
                "needs_confirmation": True,
                "confirmation_message": chat_response.response
            }
        
        return {
            "classification": classification,
            "needs_confirmation": False
        }


# Singleton orchestrator
_orchestrator: Optional[OrchestratorAgent] = None


def get_orchestrator() -> OrchestratorAgent:
    """Get or create orchestrator singleton."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = OrchestratorAgent()
    return _orchestrator
