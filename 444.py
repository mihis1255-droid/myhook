from fastapi import FastAPI, Request, HTTPException
import hmac, hashlib, json
from bot_app.storage import update_balance
from bot_app.notify import notify_user

SECRET_KEY = "k0dm7l376CQFexqErCCTegNNht0JOYeTk9VAI2460PBZcVkQjmYgneM2rWp8"  # из кабинета DonatPay

app = FastAPI()

def verify_signature(secret: str, body: bytes, received: str) -> bool:
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received or "")

@app.post("/webhook")
async def webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Signature")

    if not verify_signature(SECRET_KEY, body, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")

    data = json.loads(body.decode("utf-8"))
    amount = int(data.get("amount", 0))
    external_id = str(data.get("external_id") or "")

    if amount <= 0 or not external_id.isdigit():
        return {"status": "ignored"}

    telegram_user_id = int(external_id)
    update_balance(telegram_user_id, amount)

    await notify_user(telegram_user_id, f"✅ Зачислено {amount}₽. Баланс обновлён.")
    return {"status": "ok"}
