# WhatsApp message templates

Create each of these in Meta's WhatsApp Manager (Message templates, Create template). Category: **Utility**. Language: **English** (code `en`).
Copy the name and body exactly; `{{1}}`, `{{2}}` are filled in by DocDabba. Meta must approve each one before it can be sent.

After approval, add to `backend/.env` and restart the backend:

```
WHATSAPP_TOKEN=your permanent access token
WHATSAPP_PHONE_NUMBER_ID=the phone number ID from WhatsApp Manager
```

Until then, every message waits in the dashboard's Messages tab for you to send with one click.

## docdabba_plan_received

```
Hello {{1}}, we have received your DocDabba booking {{2}}. A dietitian is checking it. We will message you when your 7-day plan is ready.
```

## docdabba_plan_approved

```
Hello {{1}}, your DocDabba 7-day plan {{2}} is ready. Amount: Rs {{3}}. See your menu and pay at {{4}} with your booking reference and this number. Cooking starts after we confirm your payment.
```

## docdabba_payment_received

```
Hello {{1}}, we have received Rs {{2}} for {{3}}. Your first boxes arrive on {{4}}, at 8 AM and 7 PM. You can skip a day or change dishes at {{5}} until 8 PM the evening before.
```

## docdabba_payment_not_received

```
Hello {{1}}, we could not match your payment for {{2}}: {{3}}. Please check it and enter it again at {{4}}.
```

## docdabba_day_skipped

```
Hello {{1}}, {{2}} is skipped for booking {{3}}, as you asked. Your plan now ends on {{4}}.
```

## docdabba_box_missed

```
Hello {{1}}, we are sorry. Your {{2}} box on {{3}} for booking {{4}} could not be delivered: {{5}}. We will call you.
```

## docdabba_cancelled

```
Hello {{1}}, your DocDabba booking {{2}} is cancelled.
```

## docdabba_cancelled_refund

```
Hello {{1}}, your DocDabba booking {{2}} is cancelled. We will return Rs {{3}} to you for the days not served.
```

## docdabba_refund_sent

```
Hello {{1}}, we have returned Rs {{2}} for booking {{3}}. Payment reference: {{4}}.
```

## docdabba_plan_complete

```
Hello {{1}}, your 7 days with DocDabba ({{2}}) are complete. We hope you are feeling stronger. Reply with a few words about the food; it helps us a lot.
```

## docdabba_taste_requested

```
Hello {{1}}, we have your taste box request {{2}} for {{3}}, {{4}}. We will call you to confirm before we cook.
```

## docdabba_taste_confirmed

```
Hello {{1}}, your taste box {{2}} is confirmed for {{3}}, {{4}}. Price: {{5}}, paid at the door.
```

## docdabba_taste_cancelled

```
Hello {{1}}, your taste box {{2}} is cancelled.
```

## docdabba_taste_delivered

```
Hello {{1}}, thank you for trying DocDabba ({{2}}). If someone you know is recovering, see our 7-day plans at {{3}}.
```

## docdabba_cooking_video

```
Hello {{1}}, this is how your {{2}} box for {{3}} was cooked today, at home, by our cook: {{4}}
```

Sent once per delivered box, after the kitchen adds the day's video link on the Kitchen sheet.

## docdabba_item_requested

```
Hello {{1}}, we have your order {{2}} for {{3}}, {{4}}. We will call you to confirm before we cook.
```

## docdabba_item_confirmed

```
Hello {{1}}, your order {{2}} is confirmed for {{3}}, {{4}}. Price: {{5}}, paid at the door.
```

## docdabba_item_cancelled

```
Hello {{1}}, your order {{2}} is cancelled.
```
