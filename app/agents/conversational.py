"""
Conversational Agent for natural language financial queries.
"""
import json
from typing import Optional
from datetime import datetime
import uuid
from app.agents.base import BaseAgent
from app.schemas.chat import ChatResponse


class ConversationalAgent(BaseAgent):
    """
    Agent for handling natural language conversations about finances.
    
    Capabilities:
    - Answer questions about spending, budgets, and goals
    - Execute commands (set budget, add transaction, etc.)
    - Provide explanations and financial guidance
    """
    
    def __init__(self):
        super().__init__(
            name="Financial Assistant",
            description="Your personal finance companion. Ask me anything about your spending, budgets, or financial goals."
        )
        self.conversation_id = str(uuid.uuid4())
    
    def get_system_prompt(self) -> str:
        """Get conversation-specific system prompt."""
        return """You are a friendly, knowledgeable personal finance assistant.

Your capabilities:
1. Answer questions about spending, budgets, savings, and goals
2. Explain financial concepts in simple terms
3. Provide personalized insights based on user's data
4. Suggest actionable improvements

Guidelines:
- Be conversational and supportive, not preachy
- Always cite specific numbers when available
- Explain your reasoning
- For questions you can't answer, acknowledge limitations
- NEVER provide investment advice or guarantee outcomes
- Add a disclaimer if discussing significant financial decisions

When given user data, use it to personalize responses.
Always prioritize accuracy over speculation.

Respond in a natural, conversational tone."""
    
    def _extract_intent(self, message: str) -> dict:
        """
        Extract intent and entities from user message.
        Simple rule-based extraction for common patterns.
        """
        message_lower = message.lower()
        
        # Query intents
        if any(kw in message_lower for kw in ["how much", "total", "spent", "spending"]):
            intent = "query_spending"
        elif any(kw in message_lower for kw in ["budget", "allocated", "limit"]):
            intent = "query_budget"
        elif any(kw in message_lower for kw in ["goal", "savings", "target"]):
            intent = "query_goal"
        elif any(kw in message_lower for kw in ["afford", "can i buy", "enough"]):
            intent = "affordability_check"
        elif any(kw in message_lower for kw in ["why", "explain", "how come"]):
            intent = "explanation"
        elif any(kw in message_lower for kw in ["set", "create", "add"]):
            intent = "command"
        else:
            intent = "general"
        
        # Extract time periods
        entities = {}
        if "last month" in message_lower:
            entities["period"] = "last_month"
        elif "this month" in message_lower:
            entities["period"] = "this_month"
        elif "this week" in message_lower:
            entities["period"] = "this_week"
        elif "today" in message_lower:
            entities["period"] = "today"
        
        # Extract categories
        categories = ["food", "dining", "transport", "shopping", "bills", "entertainment", "groceries"]
        for cat in categories:
            if cat in message_lower:
                entities["category"] = cat.title()
                break
        
        return {"intent": intent, "entities": entities}
    
    async def process(
        self,
        input_data: dict,
        context: Optional[dict] = None
    ) -> ChatResponse:
        """
        Process a conversational query.
        
        Args:
            input_data: Dict with:
                - message: User's message
                - user_data: Optional dict with user's financial data
                - conversation_id: Optional conversation ID
                
        Returns:
            ChatResponse with answer and metadata
        """
        message = input_data.get("message", "")
        user_data = input_data.get("user_data", {})
        conv_id = input_data.get("conversation_id") or self.conversation_id
        
        # Extract intent
        intent_info = self._extract_intent(message)
        
        # Build context from user data
        data_context = self._format_user_data(user_data)
        
        # Create prompt with context
        prompt = self._build_query_prompt(message, data_context, intent_info)
        
        # Add to memory
        self.add_to_memory("user", message)
        
        # Get LLM response
        messages = self.build_messages(prompt, include_memory=True)
        
        try:
            response = await self.llm.chat(messages, temperature=0.7, max_tokens=500)
            
            # Add response to memory
            self.add_to_memory("assistant", response)
            
            return ChatResponse(
                response=response,
                conversation_id=conv_id,
                intent=intent_info["intent"],
                entities=intent_info["entities"] if intent_info["entities"] else None,
                suggestions=self._generate_suggestions(intent_info["intent"]),
                data_sources=list(user_data.keys()) if user_data else None
            )
            
        except Exception as e:
            return ChatResponse(
                response="I apologize, but I'm having trouble processing your request right now. Please try again.",
                conversation_id=conv_id,
                intent="error"
            )
    
    def _format_user_data(self, user_data: dict) -> str:
        """Format user data for context injection."""
        if not user_data:
            return "No user data available."
        
        context_parts = []
        
        if "summary" in user_data:
            s = user_data["summary"]
            context_parts.append(f"""
Current Month Summary:
- Total Income: ₹{s.get('total_income', 0):,.0f}
- Total Expenses: ₹{s.get('total_expenses', 0):,.0f}
- Net Savings: ₹{s.get('net_savings', 0):,.0f}
- Savings Rate: {s.get('savings_rate', 0):.1f}%""")
        
        if "category_breakdown" in user_data:
            cat_lines = []
            for cat, amount in user_data["category_breakdown"].items():
                cat_lines.append(f"  - {cat}: ₹{amount:,.0f}")
            if cat_lines:
                context_parts.append("Spending by Category:\n" + "\n".join(cat_lines))
        
        if "budgets" in user_data:
            budget_lines = []
            for b in user_data["budgets"]:
                budget_lines.append(
                    f"  - {b['category']}: ₹{b.get('spent_amount', 0):,.0f} / ₹{b.get('allocated_amount', 0):,.0f}"
                )
            if budget_lines:
                context_parts.append("Budget Status:\n" + "\n".join(budget_lines))
        
        if "goals" in user_data:
            goal_lines = []
            for g in user_data["goals"]:
                progress = (g.get("current_amount", 0) / g.get("target_amount", 1)) * 100
                goal_lines.append(f"  - {g['name']}: {progress:.0f}% complete")
            if goal_lines:
                context_parts.append("Goals:\n" + "\n".join(goal_lines))
        
        return "\n\n".join(context_parts) if context_parts else "Limited data available."
    
    def _build_query_prompt(self, message: str, data_context: str, intent_info: dict) -> str:
        """Build the query prompt with context."""
        return f"""User's Financial Context:
{data_context}

User's Question: {message}

Detected Intent: {intent_info['intent']}
Extracted Entities: {json.dumps(intent_info.get('entities', {}))}

Please provide a helpful, personalized response based on the available data.
If specific data isn't available, acknowledge that and provide general guidance."""
    
    def _generate_suggestions(self, intent: str) -> list[str]:
        """Generate follow-up question suggestions based on intent."""
        suggestions_map = {
            "query_spending": [
                "How does this compare to last month?",
                "What's my biggest expense category?",
                "Am I within budget?"
            ],
            "query_budget": [
                "Which budgets am I over?",
                "Suggest an optimal budget for me",
                "How can I reduce overspending?"
            ],
            "query_goal": [
                "Am I on track for my goals?",
                "When will I reach my savings goal?",
                "How can I save more each month?"
            ],
            "affordability_check": [
                "What's my discretionary spending capacity?",
                "How would this affect my savings goal?",
                "Suggest alternatives within budget"
            ],
            "general": [
                "Show me my spending summary",
                "What insights do you have?",
                "Help me create a budget"
            ]
        }
        
        return suggestions_map.get(intent, suggestions_map["general"])
    
    def new_conversation(self):
        """Start a new conversation (clear memory)."""
        self.clear_memory()
        self.conversation_id = str(uuid.uuid4())
        return self.conversation_id
