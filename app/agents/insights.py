"""
Insight Agent for generating financial insights.
"""
import json
from typing import Optional
from datetime import datetime, timedelta
from app.agents.base import BaseAgent
from app.schemas.insight import InsightResponse
import uuid


class InsightAgent(BaseAgent):
    """
    Agent responsible for analyzing spending patterns and generating insights.
    
    Produces actionable insights about:
    - Spending anomalies
    - Trends over time
    - Optimization opportunities
    - Warnings and achievements
    """
    
    def __init__(self):
        super().__init__(
            name="Insight Agent",
            description="Specialized in analyzing financial patterns and generating actionable insights."
        )
    
    def get_system_prompt(self) -> str:
        """Get insight-specific system prompt."""
        return """You are a personal financial analyst AI.
Your role is to analyze spending data and generate helpful, actionable insights.

Rules for generating insights:
1. Be specific and cite actual numbers from the data
2. Provide context (e.g., "compared to last month", "vs your budget")
3. Make recommendations actionable and realistic
4. Always explain HOW you arrived at the insight
5. Rate importance from 1-10 based on potential financial impact
6. Be encouraging for positive trends, supportive for challenges

Output format: JSON array of insights, each with:
- type: "anomaly" | "trend" | "opportunity" | "warning" | "achievement"
- title: Short headline (max 50 chars)
- description: Detailed explanation (1-2 sentences)
- impact_score: 1-10
- recommendation: Actionable suggestion
- confidence: 0.0-1.0
- explanation: How you derived this insight

Do NOT provide investment advice or make financial guarantees."""
    
    async def process(
        self,
        input_data: dict,
        context: Optional[dict] = None
    ) -> list[InsightResponse]:
        """
        Generate insights from transaction data.
        
        Args:
            input_data: Dict with:
                - transactions: List of recent transactions
                - budgets: Current budget allocations
                - period: Analysis period
                - previous_period_summary: (optional) Last period stats
                
        Returns:
            List of InsightResponse objects
        """
        transactions = input_data.get("transactions", [])
        budgets = input_data.get("budgets", [])
        period = input_data.get("period", "this month")
        prev_summary = input_data.get("previous_period_summary", {})
        
        # Calculate summary statistics
        summary = self._calculate_summary(transactions)
        
        # Generate rule-based insights first
        rule_insights = self._generate_rule_based_insights(summary, budgets, prev_summary)
        
        # Use LLM for deeper pattern analysis
        llm_insights = await self._generate_llm_insights(transactions, summary, budgets, period)
        
        # Combine and deduplicate
        all_insights = rule_insights + llm_insights
        
        # Sort by impact score
        all_insights.sort(key=lambda x: x.impact_score, reverse=True)
        
        # Return top 5 most impactful
        return all_insights[:5]
    
    def _calculate_summary(self, transactions: list[dict]) -> dict:
        """Calculate summary statistics from transactions."""
        total_income = sum(
            t["amount"] for t in transactions
            if t.get("transaction_type") == "credit"
        )
        total_expenses = sum(
            t["amount"] for t in transactions
            if t.get("transaction_type") == "debit"
        )
        
        # Category breakdown
        category_totals = {}
        for t in transactions:
            if t.get("transaction_type") == "debit":
                cat = t.get("category", "Other")
                category_totals[cat] = category_totals.get(cat, 0) + t["amount"]
        
        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": total_income - total_expenses,
            "savings_rate": (total_income - total_expenses) / total_income * 100 if total_income > 0 else 0,
            "category_breakdown": category_totals,
            "transaction_count": len(transactions)
        }
    
    def _generate_rule_based_insights(
        self,
        summary: dict,
        budgets: list[dict],
        prev_summary: dict
    ) -> list[InsightResponse]:
        """Generate insights using rule-based analysis."""
        insights = []
        now = datetime.utcnow()
        
        # Check budget overruns
        for budget in budgets:
            if budget.get("spent_amount", 0) > budget.get("allocated_amount", 0):
                overspend = budget["spent_amount"] - budget["allocated_amount"]
                insights.append(InsightResponse(
                    id=str(uuid.uuid4()),
                    type="warning",
                    title=f"Over budget: {budget['category']}",
                    description=f"You've exceeded your {budget['category']} budget by ₹{overspend:.0f}.",
                    impact_score=7,
                    recommendation=f"Consider reducing {budget['category'].lower()} spending or adjusting your budget.",
                    confidence=1.0,
                    category=budget["category"],
                    explanation="Calculated by comparing spent amount vs allocated budget.",
                    data_period="Current month"
                ))
            elif budget.get("spent_amount", 0) > budget.get("allocated_amount", 0) * 0.8:
                remaining = budget["allocated_amount"] - budget["spent_amount"]
                insights.append(InsightResponse(
                    id=str(uuid.uuid4()),
                    type="warning",
                    title=f"Budget alert: {budget['category']}",
                    description=f"You've used over 80% of your {budget['category']} budget. ₹{remaining:.0f} remaining.",
                    impact_score=5,
                    recommendation=f"Be mindful of {budget['category'].lower()} spending for the rest of the month.",
                    confidence=1.0,
                    category=budget["category"],
                    explanation="Triggered when spending exceeds 80% of allocated budget.",
                    data_period="Current month"
                ))
        
        # Check savings rate
        savings_rate = summary.get("savings_rate", 0)
        if savings_rate >= 25:
            insights.append(InsightResponse(
                id=str(uuid.uuid4()),
                type="achievement",
                title="Great savings rate! 🎉",
                description=f"You're saving {savings_rate:.1f}% of your income this month.",
                impact_score=6,
                recommendation="Keep it up! Consider investing this surplus.",
                confidence=1.0,
                explanation="Savings rate calculated as (income - expenses) / income.",
                data_period="Current month"
            ))
        elif savings_rate < 10 and savings_rate >= 0:
            insights.append(InsightResponse(
                id=str(uuid.uuid4()),
                type="warning",
                title="Low savings rate",
                description=f"You're only saving {savings_rate:.1f}% this month.",
                impact_score=8,
                recommendation="Review discretionary spending to increase savings.",
                confidence=1.0,
                explanation="Savings rate below recommended 20% threshold.",
                data_period="Current month"
            ))
        
        return insights
    
    async def _generate_llm_insights(
        self,
        transactions: list[dict],
        summary: dict,
        budgets: list[dict],
        period: str
    ) -> list[InsightResponse]:
        """Generate insights using LLM analysis."""
        if not transactions:
            return []
        
        # Prepare data summary for LLM (anonymized)
        category_data = summary.get("category_breakdown", {})
        
        prompt = f"""Analyze this spending data and generate 2-3 insights:

Period: {period}
Total Income: ₹{summary.get('total_income', 0):.0f}
Total Expenses: ₹{summary.get('total_expenses', 0):.0f}
Savings Rate: {summary.get('savings_rate', 0):.1f}%
Transaction Count: {summary.get('transaction_count', 0)}

Spending by Category:
{json.dumps(category_data, indent=2)}

Generate insights focusing on:
1. Unusual patterns or anomalies
2. Optimization opportunities
3. Positive trends worth celebrating

Respond with JSON array only."""
        
        messages = self.build_messages(prompt, include_memory=False)
        
        try:
            response = await self.llm.chat(messages, temperature=0.5, json_mode=True)
            raw_insights = json.loads(response)
            
            # Ensure it's a list
            if isinstance(raw_insights, dict):
                raw_insights = raw_insights.get("insights", [raw_insights])
            
            insights = []
            for raw in raw_insights[:3]:  # Limit to 3
                insights.append(InsightResponse(
                    id=str(uuid.uuid4()),
                    type=raw.get("type", "trend"),
                    title=raw.get("title", "Insight")[:50],
                    description=raw.get("description", ""),
                    impact_score=min(max(raw.get("impact_score", 5), 1), 10),
                    recommendation=raw.get("recommendation"),
                    confidence=min(max(raw.get("confidence", 0.7), 0.0), 1.0),
                    explanation=raw.get("explanation", "Generated by AI analysis."),
                    data_period=period
                ))
            
            return insights
            
        except Exception:
            return []
