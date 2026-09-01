import asyncio
import json
import httpx
from kelan.ai.financial_prompts import build_prompt, SYSTEM_PROMPT

async def main():
    record_context = {
        "Record_ID": "pay_123",
        "Type": "failed_payment",
        "Amount": "2000 INR",
        "Attempt_Count": 2
    }
    policy_bounds = {
        "max_retries": 3,
        "max_discount_percent": 0.0,
        "auto_escalate_over_amount": 50000.0
    }
    proposed_action = {
        "action_type": "execute_refund_adjustment",
        "payload": {
            "payment_id": "pay_123",
            "adjustment_amount": -2000
        }
    }
    
    formatted_prompt = build_prompt(record_context, policy_bounds, proposed_action)
    
    print("Evaluating...")
    async with httpx.AsyncClient(timeout=120.0) as client:
        r = await client.post("http://localhost:11434/api/generate", json={
            "model": "gemma4:latest",
            "prompt": formatted_prompt,
            "system": SYSTEM_PROMPT,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "num_predict": 500
            }
        })
        
        print("\n--- RAW OLLAMA RESPONSE ---")
        print(r.status_code)
        print(r.text)
        print("-------------------------\n")

if __name__ == "__main__":
    asyncio.run(main())
