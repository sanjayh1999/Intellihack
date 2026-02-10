"""
Classification Agent for categorizing transactions.
"""
import json
from typing import Optional
from app.agents.base import BaseAgent
from app.config import get_settings

settings = get_settings()


class ClassificationAgent(BaseAgent):
    """
    Agent responsible for classifying transactions into categories.
    
    Uses LLM for semantic understanding of transaction descriptions
    and falls back to rule-based classification for known patterns.
    """
    
    def __init__(self):
        super().__init__(
            name="Classification Agent",
            description="Specialized in categorizing financial transactions based on descriptions and patterns."
        )
        self.categories = settings.expense_categories
        self.known_merchants = self._load_known_merchants()
    
    def _load_known_merchants(self) -> dict[str, str]:
        """Load known merchant -> category mappings."""
        return {
            # Food & Dining
            "swiggy": "Food & Dining",
            "zomato": "Food & Dining",
            "dominos": "Food & Dining",
            "mcdonalds": "Food & Dining",
            "starbucks": "Food & Dining",
            "cafe coffee day": "Food & Dining",
            
            # Transport
            "uber": "Transport",
            "ola": "Transport",
            "rapido": "Transport",
            "irctc": "Transport",
            "metro": "Transport",
            "petrol": "Transport",
            "fuel": "Transport",
            
            # Shopping
            "amazon": "Shopping",
            "flipkart": "Shopping",
            "myntra": "Shopping",
            "ajio": "Shopping",
            
            # Bills & Utilities
            "electricity": "Bills & Utilities",
            "water bill": "Bills & Utilities",
            "gas bill": "Bills & Utilities",
            "internet": "Bills & Utilities",
            "broadband": "Bills & Utilities",
            "jio": "Bills & Utilities",
            "airtel": "Bills & Utilities",
            "vodafone": "Bills & Utilities",
            
            # Entertainment
            "netflix": "Entertainment",
            "spotify": "Entertainment",
            "prime video": "Entertainment",
            "hotstar": "Entertainment",
            "pvr": "Entertainment",
            "inox": "Entertainment",
            
            # Groceries
            "bigbasket": "Groceries",
            "blinkit": "Groceries",
            "zepto": "Groceries",
            "dmart": "Groceries",
            "reliance fresh": "Groceries",
            
            # Healthcare
            "pharmacy": "Healthcare",
            "apollo": "Healthcare",
            "medplus": "Healthcare",
            "1mg": "Healthcare",
            "hospital": "Healthcare",
            "clinic": "Healthcare",
        }
    
    def _rule_based_classify(self, description: str) -> Optional[tuple[str, float]]:
        """
        Try to classify using rule-based approach.
        
        Returns:
            Tuple of (category, confidence) or None if no match
        """
        desc_lower = description.lower()
        
        for merchant, category in self.known_merchants.items():
            if merchant in desc_lower:
                return (category, 0.95)  # High confidence for known merchants
        
        # Check for salary/income keywords
        income_keywords = ["salary", "credited", "received", "refund", "cashback"]
        for keyword in income_keywords:
            if keyword in desc_lower:
                return ("Income", 0.85)
        
        # Check for transfer keywords
        transfer_keywords = ["transfer to", "transfer from", "upi", "neft", "imps"]
        for keyword in transfer_keywords:
            if keyword in desc_lower:
                return ("Transfer", 0.7)
        
        return None
    
    def get_system_prompt(self) -> str:
        """Get classification-specific system prompt."""
        categories_list = ", ".join(self.categories)
        
        return f"""You are a financial transaction classification expert.
Your task is to categorize transactions based on their description.

Available categories: {categories_list}

Rules:
1. Always respond with valid JSON containing:
   - "category": The most appropriate category from the list
   - "subcategory": A more specific subcategory (optional)
   - "merchant_name": The merchant/vendor name if identifiable
   - "confidence": Your confidence score from 0.0 to 1.0
   - "reasoning": Brief explanation of your classification

2. If unsure, choose the most likely category and indicate lower confidence.
3. Never make up categories - only use from the provided list.
4. For ambiguous transactions, default to "Other"."""
    
    async def process(
        self,
        input_data: dict,
        context: Optional[dict] = None
    ) -> dict:
        """
        Classify a transaction.
        
        Args:
            input_data: Dict with 'description', 'amount', 'transaction_type'
            context: Optional context from user history
            
        Returns:
            Dict with category, subcategory, merchant_name, confidence
        """
        description = input_data.get("description", "")
        amount = input_data.get("amount", 0)
        tx_type = input_data.get("transaction_type", "debit")
        
        # Try rule-based first for speed and accuracy
        rule_result = self._rule_based_classify(description)
        if rule_result:
            category, confidence = rule_result
            return {
                "category": category,
                "subcategory": None,
                "merchant_name": None,
                "confidence": confidence,
                "reasoning": "Matched known pattern",
                "method": "rule_based"
            }
        
        # Use LLM for unknown patterns
        prompt = f"""Classify this transaction:
Description: {description}
Amount: ₹{amount}
Type: {tx_type}

Respond with JSON only."""
        
        messages = self.build_messages(prompt, include_memory=False)
        
        try:
            response = await self.llm.chat(messages, temperature=0.3, json_mode=True)
            result = json.loads(response)
            
            # Validate category
            if result.get("category") not in self.categories:
                result["category"] = "Other"
                result["confidence"] = min(result.get("confidence", 0.5), 0.5)
            
            result["method"] = "llm"
            return result
            
        except (json.JSONDecodeError, Exception) as e:
            # Fallback to "Other" on error
            return {
                "category": "Other",
                "subcategory": None,
                "merchant_name": None,
                "confidence": 0.3,
                "reasoning": f"Classification failed: {str(e)}",
                "method": "fallback"
            }
    
    async def batch_classify(self, transactions: list[dict]) -> list[dict]:
        """Classify multiple transactions."""
        results = []
        for tx in transactions:
            result = await self.process(tx)
            result["transaction_id"] = tx.get("id")
            results.append(result)
        return results
