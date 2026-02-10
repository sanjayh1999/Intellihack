"""
Prediction Agent for spending forecasting and trend analysis.
"""
import json
from typing import Optional
from datetime import datetime
from app.agents.base import BaseAgent
import uuid


class PredictionAgent(BaseAgent):
    """
    Agent responsible for predicting future spending based on historical patterns.
    
    Capabilities:
    - Per-category average spending calculation
    - Trend detection (rising/falling/stable)
    - Next month spending forecast
    - LLM-powered narrative generation
    """
    
    def __init__(self):
        super().__init__(
            name="Prediction Agent",
            description="Specialized in forecasting future expenses based on spending patterns."
        )
    
    def get_system_prompt(self) -> str:
        return """You are a financial forecasting AI assistant.
Your role is to analyze historical spending data and predict future expenses.

Rules:
1. Base predictions on actual data patterns
2. Clearly state your assumptions
3. Identify rising, falling, and stable spending trends
4. Provide actionable advice to manage predicted expenses
5. Never guarantee financial outcomes - use words like "likely", "estimated", "projected"

Output format: JSON with:
- narrative: A 2-3 sentence summary of the forecast
- alerts: List of categories where spending is rising significantly
- tips: List of 2-3 actionable tips based on predictions"""
    
    async def process(
        self,
        input_data: dict,
        context: Optional[dict] = None
    ) -> dict:
        """
        Generate spending predictions from historical transaction data.
        
        Args:
            input_data: Dict with:
                - monthly_data: List of monthly summaries (category breakdowns per month)
                - categories: List of all spending categories
                
        Returns:
            Dict with predictions, trends, and narrative
        """
        monthly_data = input_data.get("monthly_data", [])
        
        if len(monthly_data) < 1:
            return {
                "predictions": {},
                "trends": {},
                "total_predicted": 0,
                "narrative": "Not enough data to make predictions. Add more transactions over multiple months.",
                "alerts": [],
                "tips": ["Start tracking your expenses regularly to get accurate predictions."]
            }
        
        # Calculate per-category predictions
        predictions = self._calculate_predictions(monthly_data)
        
        # Detect trends
        trends = self._detect_trends(monthly_data)
        
        # Calculate total predicted spending
        total_predicted = sum(p["predicted_amount"] for p in predictions.values())
        
        # Generate LLM narrative
        narrative_data = await self._generate_narrative(predictions, trends, total_predicted)
        
        return {
            "predictions": predictions,
            "trends": trends,
            "total_predicted": total_predicted,
            "narrative": narrative_data.get("narrative", ""),
            "alerts": narrative_data.get("alerts", []),
            "tips": narrative_data.get("tips", [])
        }
    
    def _calculate_predictions(self, monthly_data: list[dict]) -> dict:
        """
        Calculate predicted spending per category using weighted average.
        Recent months get higher weight.
        """
        # Collect all categories across months
        all_categories = set()
        for month in monthly_data:
            all_categories.update(month.get("category_breakdown", {}).keys())
        
        predictions = {}
        
        for category in all_categories:
            amounts = []
            for month in monthly_data:
                amount = month.get("category_breakdown", {}).get(category, 0)
                amounts.append(amount)
            
            if not amounts:
                continue
            
            # Weighted average (recent months weighted more)
            if len(amounts) == 1:
                predicted = amounts[0]
            else:
                # Weights: most recent gets highest weight
                weights = list(range(1, len(amounts) + 1))
                total_weight = sum(weights)
                predicted = sum(a * w for a, w in zip(amounts, weights)) / total_weight
            
            # Calculate month-over-month change
            if len(amounts) >= 2 and amounts[-2] > 0:
                change_pct = ((amounts[-1] - amounts[-2]) / amounts[-2]) * 100
            else:
                change_pct = 0
            
            predictions[category] = {
                "predicted_amount": round(predicted, 0),
                "last_month": amounts[-1] if amounts else 0,
                "avg_amount": round(sum(amounts) / len(amounts), 0),
                "change_pct": round(change_pct, 1),
                "data_points": len(amounts)
            }
        
        return predictions
    
    def _detect_trends(self, monthly_data: list[dict]) -> dict:
        """
        Detect spending trends per category.
        Returns: trend direction and strength for each category.
        """
        all_categories = set()
        for month in monthly_data:
            all_categories.update(month.get("category_breakdown", {}).keys())
        
        trends = {}
        
        for category in all_categories:
            amounts = []
            for month in monthly_data:
                amount = month.get("category_breakdown", {}).get(category, 0)
                amounts.append(amount)
            
            if len(amounts) < 2:
                trends[category] = {
                    "direction": "stable",
                    "strength": "insufficient_data",
                    "icon": "➡️"
                }
                continue
            
            # Calculate trend using last 2-3 data points
            recent = amounts[-1]
            previous = amounts[-2]
            
            if previous == 0:
                if recent > 0:
                    direction = "rising"
                    strength = "new"
                else:
                    direction = "stable"
                    strength = "none"
            else:
                pct_change = ((recent - previous) / previous) * 100
                
                if pct_change > 15:
                    direction = "rising"
                    strength = "strong" if pct_change > 30 else "moderate"
                elif pct_change < -15:
                    direction = "falling"
                    strength = "strong" if pct_change < -30 else "moderate"
                else:
                    direction = "stable"
                    strength = "steady"
            
            icon_map = {
                "rising": "📈",
                "falling": "📉",
                "stable": "➡️"
            }
            
            trends[category] = {
                "direction": direction,
                "strength": strength,
                "icon": icon_map.get(direction, "➡️")
            }
        
        return trends
    
    async def _generate_narrative(
        self,
        predictions: dict,
        trends: dict,
        total_predicted: float
    ) -> dict:
        """Generate LLM-powered narrative for predictions."""
        
        # Prepare summary for LLM
        pred_summary = []
        for cat, pred in predictions.items():
            trend = trends.get(cat, {})
            pred_summary.append(
                f"- {cat}: Predicted ₹{pred['predicted_amount']:.0f} "
                f"(trend: {trend.get('direction', 'stable')}, "
                f"change: {pred.get('change_pct', 0):.1f}%)"
            )
        
        rising_categories = [
            cat for cat, t in trends.items() 
            if t.get("direction") == "rising"
        ]
        
        prompt = f"""Based on this spending forecast data, generate a brief analysis:

Total Predicted Next Month: ₹{total_predicted:.0f}

Category Predictions:
{chr(10).join(pred_summary)}

Rising Categories: {', '.join(rising_categories) if rising_categories else 'None'}

Respond in JSON format with:
- "narrative": 2-3 sentence summary of the forecast
- "alerts": list of warning strings for categories with rising trends
- "tips": list of 2-3 actionable saving tips"""

        messages = self.build_messages(prompt, include_memory=False)
        
        try:
            response = await self.llm.chat(messages, temperature=0.5, json_mode=True)
            result = json.loads(response)
            return result
        except Exception:
            # Rule-based fallback
            alerts = [
                f"{cat} spending is trending upward"
                for cat in rising_categories
            ]
            
            return {
                "narrative": f"Based on your spending patterns, you're projected to spend approximately ₹{total_predicted:,.0f} next month. "
                           + (f"Watch out for rising costs in: {', '.join(rising_categories)}." if rising_categories else "Your spending appears stable across categories."),
                "alerts": alerts,
                "tips": [
                    "Review your top spending categories for savings opportunities.",
                    "Set budget limits for categories with rising trends.",
                    "Consider setting aside 20% of income for savings."
                ]
            }
